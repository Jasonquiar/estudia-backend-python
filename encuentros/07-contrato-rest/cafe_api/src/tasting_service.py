"""🚀 RETO "La cata del sábado como recurso" (Para después): las reglas de la cata.
Mismo patrón que service.py: no sabe nada de HTTP, lanza NotFoundError (→ 404) o BusinessRuleError (→ 409).

Pregunta del profesor: «¿qué códigos devuelve cuando ya no quedan cupos?»
Respuesta: 409. El pedido tiene la forma correcta (no es 422) y la cata existe (no es 404):
es una REGLA del negocio ("solo 8 cupos") la que dice que no. Lo mismo que "No quedan tazas"."""

from errors import BusinessRuleError, NotFoundError


def public_registration(doc):
    return {"id": str(doc["_id"]), "code": doc["code"], "name": doc["name"], "phone": doc["phone"]}


class TastingService:
    def __init__(self, tastings, registrations):
        self.tastings = tastings
        self.registrations = registrations

    def list_tastings(self):
        return self.tastings.list_all()

    def get_tasting(self, code):
        tasting = self.tastings.find_by_code(code)
        if tasting is None:
            raise NotFoundError(f"No existe la cata '{code}'")
        return tasting

    def register(self, code, data):
        tasting = self.get_tasting(code)  # 1. ¿existe la cata?      → 404
        if self.registrations.is_registered(code, data.phone):  # 2. ¿ya está inscrito?    → 409
            raise BusinessRuleError(f"El teléfono {data.phone} ya está inscrito en {tasting['name']}")
        if not self.tastings.take_seat(code):  # 3. ¿quedan cupos?        → 409
            raise BusinessRuleError(f"No quedan cupos en {tasting['name']}")
        created = self.registrations.create({"code": code, **data.model_dump()})  # 4. guardar
        if created is None:  # otro pedido igual se coló entre el paso 2 y el 4: el índice único lo frenó
            self.tastings.give_seat_back(code)  # devolver el cupo: la base queda igual
            raise BusinessRuleError(f"El teléfono {data.phone} ya está inscrito en {tasting['name']}")
        return public_registration(created)

    def read_registration(self, code, registration_id):
        doc = self.registrations.get(registration_id)
        if doc is None or doc["code"] != code:
            raise NotFoundError(f"No existe la inscripción '{registration_id}'")
        return public_registration(doc)

    def cancel_registration(self, code, registration_id):
        deleted = self.registrations.delete(code, registration_id)
        if deleted is None:
            raise NotFoundError(f"No existe la inscripción '{registration_id}'")
        self.tastings.give_seat_back(code)  # cancelar = borrar la inscripción Y devolver el cupo (como el DELETE de V4)


# ❓ PREGUNTAS DE REPASO
# 1. ¿Por qué "no quedan cupos" es 409 y no 404 ni 422?
# 2. Si dos personas piden el último cupo al mismo tiempo, ¿qué evita que ambas lo obtengan?
# 3. ¿Para qué sirve el índice único (code, phone) si ya revisamos is_registered en el paso 2?
