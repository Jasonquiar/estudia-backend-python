"""ReservationService: TODAS las reglas de negocio del café. No sabe nada de HTTP: lanza NotFoundError o BusinessRuleError
y main.py decide el código. Tampoco toca MongoDB directamente: pasa por los repositorios."""
from errors import BusinessRuleError, NotFoundError

MAX_CUPS_PER_PERSON = 2


def public(doc):
    """El documento de Mongo hacia el contrato: _id (ObjectId) se vuelve id (texto)."""
    return {"id": str(doc["_id"]), "name": doc["name"], "phone": doc["phone"], "sku": doc["sku"], "cups": doc["cups"]}


class ReservationService:
    def __init__(self, products, reservations):
        self.products = products
        self.reservations = reservations

    # ---- la carta ----
    def list_preparations(self):
        return self.products.list_all()

    def get_preparation(self, sku):
        # TODO (V1): si el repositorio no encuentra el sku, lanza NotFoundError(f"No existe la preparación '{sku}'")
        return self.products.find_by_sku(sku)

    # ---- las reservas ----
    def create_reservation(self, data):
        preparation = self.get_preparation(data.sku)
        self._check_cups_per_person(data.phone, data.cups)
        # TODO (V3): si preparation["reservable"] es False, lanza BusinessRuleError("... no se reserva ...")
        self._reserve_or_fail(preparation, data.cups)
        created = self.reservations.create(data.model_dump())
        return public(created)

    def get_reservation(self, reservation_id):
        doc = self.reservations.get(reservation_id)
        if doc is None:
            raise NotFoundError(f"No existe la reserva '{reservation_id}'")
        return doc

    def read_reservation(self, reservation_id):
        return public(self.get_reservation(reservation_id))

    def update_cups(self, reservation_id, cups):
        current = self.get_reservation(reservation_id)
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

    def cancel_reservation(self, reservation_id):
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
        # TODO (V3): si products.reserve(...) devuelve False, lanza BusinessRuleError("No quedan tazas de ...")
        self.products.reserve(preparation["sku"], cups)
