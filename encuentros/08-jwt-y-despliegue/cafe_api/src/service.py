"""ReservationService: TODAS las reglas de negocio del café. No sabe nada de HTTP: lanza NotFoundError, BusinessRuleError o ForbiddenError
y main.py decide el código. Tampoco toca MongoDB directamente: pasa por los repositorios."""
# 📝 Resumen: reglas del café + identidad. Cada reserva tiene owner; 403 = sé quién eres, pero no te toca. Vuelta 3: authorize.
from errors import BusinessRuleError, ForbiddenError, NotFoundError

MAX_CUPS_PER_PERSON = 2


def public(doc):
    """El documento de Mongo hacia el contrato: _id (ObjectId) se vuelve id (texto)."""
    return {"id": str(doc["_id"]), "name": doc["name"], "phone": doc["phone"], "sku": doc["sku"], "cups": doc["cups"],
            "owner": doc.get("owner")}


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
        preparation = self.get_preparation(data.sku)
        self._check_cups_per_person(data.phone, data.cups)
        if not preparation["reservable"]:
            raise BusinessRuleError(f"{preparation['name']} no se reserva: se pide en el mostrador")
        self._reserve_or_fail(preparation, data.cups)
        created = self.reservations.create({**data.model_dump(), "owner": owner})
        return public(created)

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

    def read_reservation(self, reservation_id, user):
        doc = self.get_reservation(reservation_id)
        authorize(user, doc)
        return public(doc)

    def update_cups(self, reservation_id, cups, user):
        current = self.get_reservation(reservation_id)
        authorize(user, current)
        self._check_cups_per_person(current["phone"], cups, exclude_id=current["_id"])
        delta = cups - current["cups"]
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
        self.products.release(deleted["sku"], deleted["cups"])

    # ---- reglas ----
    def _check_cups_per_person(self, phone, cups, exclude_id=None):
        already = self.reservations.cups_by_phone(phone, exclude_id)
        if already + cups > MAX_CUPS_PER_PERSON:
            raise BusinessRuleError(f"Máximo {MAX_CUPS_PER_PERSON} tazas por persona al día")

    def _reserve_or_fail(self, preparation, cups):
        if not self.products.reserve(preparation["sku"], cups):
            raise BusinessRuleError(f"No quedan tazas de {preparation['name']}")
