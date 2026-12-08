"""Colección reservations: {_id, name, phone, sku, cups}. Solo guarda y lee; las reglas viven en el servicio."""
# 📝 MIS NOTAS (Encuentro 7 · 7 dic 2026)
#
# 🎯 El repositorio de las reservas: guarda, lee, cambia y borra. NO decide reglas (eso es el servicio).
#    Aquí no hay TODO: está completo. Vale la pena leerlo por dos ideas:
#    🆔 Un id mal formado ("no-es-un-id") no hace explotar el servidor: se trata como "no existe" (None → 404).
#    ⚛️ set_cups y delete leen y escriben en UNA sola operación (find_one_and_update / find_one_and_delete).
from bson import ObjectId
from bson.errors import InvalidId
from pymongo import ReturnDocument


def to_object_id(reservation_id):
    """Un id mal formado no es un error del servidor: es una reserva que no existe (None)."""
    try:
        return ObjectId(reservation_id)
    except (InvalidId, TypeError):
        return None


class ReservationsRepo:
    def __init__(self, collection):
        self.collection = collection

    def create(self, data):
        doc = dict(data)
        doc["_id"] = self.collection.insert_one(doc).inserted_id
        return doc

    def get(self, reservation_id):
        oid = to_object_id(reservation_id)
        if oid is None:
            return None
        return self.collection.find_one({"_id": oid})

    def cups_by_phone(self, phone, exclude_id=None):
        """Tazas ya reservadas por ese teléfono (la persona se identifica por su celular)."""
        query = {"phone": phone}
        if exclude_id is not None:
            query["_id"] = {"$ne": exclude_id}
        return sum(doc["cups"] for doc in self.collection.find(query, {"cups": 1}))
        # 📝 Suma las tazas de TODAS las reservas de ese teléfono. Así se cumple "2 por persona al día"
        #    aunque la persona haga dos pedidos (por ejemplo, 1 PRENSA y luego 2 V60 → 3 → 409).
        #    exclude_id: en un PATCH no se cuenta la propia reserva que se está cambiando.

    def set_cups(self, reservation_id, previous_cups, cups):
        """Cambia las tazas solo si siguen siendo `previous_cups` (el valor que leyó quien llama).
        Devuelve la reserva actualizada o None: ya no existe o cambió mientras tanto."""
        return self.collection.find_one_and_update(
            {"_id": to_object_id(reservation_id), "cups": previous_cups},
            # 📝 El truco: el filtro exige que las tazas SIGAN siendo las que el servicio leyó.
            #    Si alguien las cambió entre medio, no encuentra el documento → devuelve None (y el servicio responde 409).
            {"$set": {"cups": cups}},
            return_document=ReturnDocument.AFTER,
        )

    def delete(self, reservation_id):
        """Lee y borra en una sola operación: devuelve el documento eliminado o None si no había nada que borrar."""
        return self.collection.find_one_and_delete({"_id": to_object_id(reservation_id)})

    def replace(self, current, data):
        """🚀 RETO PUT: reemplaza la reserva completa solo si sigue igual a `current` (lo que leyó el servicio).
        Devuelve la reserva nueva o None: ya no existe o alguien la cambió mientras tanto."""
        unchanged = {key: current[key] for key in ("_id", "name", "phone", "sku", "cups")}
        return self.collection.find_one_and_replace(unchanged, dict(data), return_document=ReturnDocument.AFTER)
        # 📝 Mismo truco que set_cups (control optimista), pero con todos los campos en el filtro.
        #    El _id se conserva: find_one_and_replace cambia el contenido, no la identidad.

# ❓ PREGUNTAS DE REPASO (responde sin mirar arriba)
# 1. ¿Por qué "no-es-un-id" debe dar 404 y no 500?
# 2. ¿Para qué sirve exigir "cups": previous_cups en el filtro de set_cups?
