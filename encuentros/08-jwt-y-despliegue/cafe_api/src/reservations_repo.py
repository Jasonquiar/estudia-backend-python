"""Colección reservations: {_id, name, phone, sku, cups, owner}. Solo guarda y lee; las reglas viven en el servicio."""
# 📝 Resumen: igual que el E7 + owner en cada reserva y list_all (solo la usa la barista).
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

    def list_all(self):
        return list(self.collection.find({}))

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

    def set_cups(self, reservation_id, previous_cups, cups):
        """Cambia las tazas solo si siguen siendo `previous_cups` (el valor que leyó quien llama).
        Devuelve la reserva actualizada o None: ya no existe o cambió mientras tanto."""
        return self.collection.find_one_and_update(
            {"_id": to_object_id(reservation_id), "cups": previous_cups},
            {"$set": {"cups": cups}},
            return_document=ReturnDocument.AFTER,
        )

    def delete(self, reservation_id):
        """Lee y borra en una sola operación: devuelve el documento eliminado o None si no había nada que borrar."""
        return self.collection.find_one_and_delete({"_id": to_object_id(reservation_id)})
