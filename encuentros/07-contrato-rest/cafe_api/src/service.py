"""ReservationService: TODAS las reglas de negocio del café. No sabe nada de HTTP: lanza NotFoundError o BusinessRuleError
y main.py decide el código. Tampoco toca MongoDB directamente: pasa por los repositorios."""

# 📝 MIS NOTAS (Encuentro 7 · 7 dic 2026)
#
# 🎯 Idea central:
#    🧠 El cerebro del café: TODAS las reglas viven aquí, y solo aquí.
#    - No sabe de HTTP (lanza excepciones, no códigos).
#    - No toca MongoDB directo (usa self.products y self.reservations, los repositorios).
#
# 📋 Las reglas del café:
#    ✅ la preparación debe existir                 → si no, NotFoundError (404)      🫵 V1
#    ✅ máximo 2 tazas por persona (por teléfono)  → si no, BusinessRuleError (409)  (ya está)
#    ✅ la preparación debe ser reservable          → si no, BusinessRuleError (409)  🫵 V3
#    ✅ deben quedar tazas suficientes             → si no, BusinessRuleError (409)  🫵 V3
#
# 🔗 Se crea en main.py (get_service) con los dos repositorios: es la inyección de dependencias del Encuentro 3.
from errors import BusinessRuleError, NotFoundError

MAX_CUPS_PER_PERSON = 2


def public(doc):
    """El documento de Mongo hacia el contrato: _id (ObjectId) se vuelve id (texto)."""
    return {"id": str(doc["_id"]), "name": doc["name"], "phone": doc["phone"], "sku": doc["sku"], "cups": doc["cups"]}
    # 📝 Traduce el documento de Mongo al contrato ReservationOut: _id (ObjectId) → "id" (texto).


class ReservationService:
    def __init__(self, products, reservations):
        self.products = products
        self.reservations = reservations

    # ---- la carta ----
    def list_preparations(self):
        return self.products.list_all()

    def get_preparation(self, sku):
        # TODO (V1): si el repositorio no encuentra el sku, lanza NotFoundError(f"No existe la preparación '{sku}'")
        preparation = self.products.find_by_sku(sku)
        if preparation is None:
            raise NotFoundError(f"No existe la preparación '{sku}'")
        return preparation
        # 📝 ⚠️ HOY, si el sku no existe, devuelve None… y create_reservation sigue con None.
        #    Lo comprobé: POST con sku CHEMEX → 500 (error interno). El servidor "explota" en vez de decir 404.
        # 📝 🫵 Pista V1: guarda lo que devuelve el repositorio, pregunta si es None y, si lo es, lanza la excepción.
        #    Mira get_reservation (más abajo): hace exactamente lo mismo con las reservas.

    # ---- las reservas ----
    def create_reservation(self, data):
        preparation = self.get_preparation(data.sku)  # 1. ¿existe?            → si no, 404
        self._check_cups_per_person(data.phone, data.cups)  # 2. ¿máximo 2 tazas?    → si no, 409
        # TODO (V3): si preparation["reservable"] es False, lanza BusinessRuleError("... no se reserva ...")
        # 📝 El ORDEN de las reglas importa: primero ¿existe? (404), luego las reglas (409),
        #    y solo al final se descuenta y se guarda. Si una regla falla, la base queda igual.
        #    🫵 Pista V3: la prueba busca el texto "no se reserva" en el mensaje (match por texto).
        if not preparation["reservable"]:  # 3. ¿se reserva?        → si no, 409  ← NUEVO
            raise BusinessRuleError(f"La preparación {preparation['name']} no se reserva")
        self._reserve_or_fail(preparation, data.cups)  # 4. ¿quedan tazas?      → si no, 409
        created = self.reservations.create(data.model_dump())  # 5. guardar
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
        # 📝 delta = cuántas tazas MÁS (positivo) o MENOS (negativo) pide ahora.
        #    De 2 a 1 → delta -1 → se devuelve 1 taza a la carta. De 1 a 2 → delta +1 → se reserva 1 más.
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
        # 📝 Cancelar = borrar la reserva Y devolver sus tazas. Es lo que revisa el TODO de test_v4 (DELETE).

    def replace_reservation(self, reservation_id, data):
        """🚀 RETO PUT: reemplaza la reserva completa. Mismas reglas que al crear; las tazas se mueven así:
        - mismo sku:   solo se descuenta (o devuelve) la DIFERENCIA de tazas.
        - otro sku:    se descuentan todas las tazas nuevas del sku nuevo y se devuelven las viejas al sku viejo."""
        current = self.get_reservation(reservation_id)  # 1. ¿existe la reserva?   → 404
        preparation = self.get_preparation(data.sku)  # 2. ¿existe el sku nuevo? → 404
        self._check_cups_per_person(data.phone, data.cups, exclude_id=current["_id"])  # 3. máx. 2 → 409
        if not preparation["reservable"]:  # 4. ¿se reserva?          → 409
            raise BusinessRuleError(f"La preparación {preparation['name']} no se reserva")
        take, give_back = self._cups_to_move(current, data)
        if take:
            self._reserve_or_fail(preparation, take)  # 5. ¿quedan tazas?        → 409
        replaced = self.reservations.replace(current, data.model_dump())  # 6. reemplazar
        if replaced is None:  # alguien la borró o la cambió entre la lectura y el reemplazo
            if take:
                self.products.release(data.sku, take)  # deshacer el descuento: la base queda igual
            self.get_reservation(reservation_id)  # si ya no existe → 404
            raise BusinessRuleError("La reserva cambió, vuelve a leerla")
        if give_back:
            self.products.release(current["sku"], give_back)  # 7. devolver lo que sobró
        return public(replaced)

    @staticmethod
    def _cups_to_move(current, data):
        """(tazas a descontar del sku nuevo, tazas a devolver al sku viejo)."""
        if data.sku != current["sku"]:
            return data.cups, current["cups"]
        delta = data.cups - current["cups"]
        return max(delta, 0), max(-delta, 0)
        # 📝 Ejemplo: tenía 2 V60 y el PUT pide 1 V60 → (0, 1): no se descuenta nada y se devuelve 1.
        #    Tenía 2 V60 y pide 1 KYOTO → (1, 2): se toma 1 de KYOTO y se devuelven 2 a V60.

    # ---- reglas ----
    def _check_cups_per_person(self, phone, cups, exclude_id=None):
        already = self.reservations.cups_by_phone(phone, exclude_id)
        if already + cups > MAX_CUPS_PER_PERSON:
            raise BusinessRuleError(f"Máximo {MAX_CUPS_PER_PERSON} tazas por persona al día")

    def _reserve_or_fail(self, preparation, cups):
        # TODO (V3): si products.reserve(...) devuelve False, lanza BusinessRuleError("No quedan tazas de ...")
        if not self.products.reserve(preparation["sku"], cups):
            raise BusinessRuleError(f"No quedan tazas de {preparation['name']} para {cups} taza(s)")
        # 📝 🫵 Pista V3: hoy se ignora lo que devuelve reserve(). Úsalo en un if.
        #    Ojo: esto solo sirve cuando products_repo.reserve devuelva False de verdad (el otro TODO de V3).
        #    La prueba busca el texto "No quedan tazas" en el mensaje.


# ❓ PREGUNTAS DE REPASO (responde sin mirar arriba)
# 1. ¿Por qué el servicio lanza excepciones en vez de devolver directamente 404 o 409?
# 2. Si una persona ya reservó 1 PRENSA (cuando todavía se podía) y pide 2 V60, ¿qué responde y por qué?
# 3. ¿Por qué primero se revisan las reglas y al final se descuenta y se guarda?
