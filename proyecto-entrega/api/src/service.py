"""ReservationService: TODAS las reglas de negocio del café. No sabe nada de HTTP: lanza NotFoundError, BusinessRuleError o ForbiddenError
y main.py decide el código. Tampoco toca MongoDB directamente: pasa por los repositorios."""
# 📝 Resumen: reglas del café + identidad (E8) + Strategy (entrega): la regla de cada tipo vive en policies.py.
from errors import BusinessRuleError, ForbiddenError, NotFoundError
from policies import RegularReservation, TastingReservation, policy_for

MAX_CUPS_PER_PERSON = RegularReservation.MAX_PER_PERSON  # se conserva el nombre del E8


def public(doc):
    """El documento de Mongo hacia el contrato: _id (ObjectId) se vuelve id (texto)."""
    return {"id": str(doc["_id"]), "kind": doc.get("kind") or "regular", "name": doc["name"], "phone": doc["phone"],
            "sku": doc.get("sku"), "cups": doc["cups"], "owner": doc.get("owner")}


def is_barista(user):
    return user["role"] == "barista"


def authorize(user, reservation):
    """Autorización: la barista toca cualquier reserva; un cliente, solo las suyas. Si no, 403."""
    # ✅ V3 resuelta · ANTES: solo el raise (nadie tocaba ninguna reserva)
    if is_barista(user):  # la barista puede con todo
        return
    if reservation.get("owner") == user["email"]:  # el cliente, solo lo suyo
        return
    raise ForbiddenError("Esa reserva no es tuya")  # cualquier otro → 403


class ReservationService:
    def __init__(self, products, reservations):
        self.products = products
        self.reservations = reservations

    # ---- la carta ----
    def list_preparations(self):
        return self.products.list_all()

    def get_preparation(self, sku):
        preparation = self.products.find_by_sku(sku)
        if preparation is None:
            raise NotFoundError(f"No existe la preparación '{sku}'")
        return preparation

    # ---- las reservas ----
    def create_reservation(self, data, owner=None):
        policy = policy_for(data.kind)  # ① ¿qué tipo de reserva es? → su estrategia
        preparation = self.get_preparation(data.sku) if policy.uses_stock else None  # la cata no es de la carta
        policy.check(self.reservations, data.phone, data.cups)  # ② la regla de ESE tipo (409 si no cumple)
        if policy.uses_stock:
            if not preparation["reservable"]:
                raise BusinessRuleError(f"{preparation['name']} no se reserva: se pide en el mostrador")
            self._reserve_or_fail(preparation, data.cups)  # ③ solo la regular gasta tazas
        created = self.reservations.create({**data.model_dump(), "owner": owner})
        return public(created)

    def tasting_status(self):
        """Cupos de la cata: público, sin datos personales."""
        return TastingReservation().status(self.reservations)

    def get_reservation(self, reservation_id):
        doc = self.reservations.get(reservation_id)
        if doc is None:
            raise NotFoundError(f"No existe la reserva '{reservation_id}'")
        return doc

    def list_reservations(self, user):
        """Lista con nombres y teléfonos: dato personal, solo para la barista."""
        if not is_barista(user):  # ① ¿eres barista?
            raise ForbiddenError("Solo la barista ve la lista de reservas")  # no → 403
        return [public(doc) for doc in self.reservations.list_all()]  # ② sí → trae todas · ③ public: formato del contrato

    def list_mine(self, user):
        """Las reservas de quien inició sesión: cualquier rol puede ver las suyas."""
        return [public(doc) for doc in self.reservations.list_by_owner(user["email"])]

    def read_reservation(self, reservation_id, user):
        doc = self.get_reservation(reservation_id)
        authorize(user, doc)
        return public(doc)

    def update_cups(self, reservation_id, cups, user):
        current = self.get_reservation(reservation_id)
        authorize(user, current)
        policy = policy_for(current.get("kind"))
        policy.check(self.reservations, current["phone"], cups, exclude_id=current["_id"])
        delta = cups - current["cups"] if policy.uses_stock else 0  # la cata no mueve tazas de la carta
        if delta > 0:
            self._reserve_or_fail(self.get_preparation(current["sku"]), delta)
        updated = self.reservations.set_cups(reservation_id, current["cups"], cups)
        if updated is None:
            # la reserva cambió o se borró entre la lectura y la escritura: se devuelve lo descontado y se avisa
            if delta > 0:
                self.products.release(current["sku"], delta)
            self.get_reservation(reservation_id)  # si ya no existe, lanza NotFoundError (404)
            raise BusinessRuleError("La reserva cambió, vuelve a leerla")
        if delta < 0:
            self.products.release(current["sku"], -delta)
        return public(updated)

    def cancel_reservation(self, reservation_id, user):
        authorize(user, self.get_reservation(reservation_id))  # primero la regla; después el borrado atómico
        deleted = self.reservations.delete(reservation_id)
        if deleted is None:
            raise NotFoundError(f"No existe la reserva '{reservation_id}'")
        if policy_for(deleted.get("kind")).uses_stock:  # devolver tazas solo si las había gastado
            self.products.release(deleted["sku"], deleted["cups"])

    # ---- reglas ----

    def _reserve_or_fail(self, preparation, cups):
        if not self.products.reserve(preparation["sku"], cups):
            raise BusinessRuleError(f"No quedan tazas de {preparation['name']}")
