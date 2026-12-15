"""Colección reservations: {_id, kind, name, phone, sku, cups, owner}. Solo guarda y lee; las reglas viven en el servicio."""
# 📝 Resumen: E8 + kind (regular | tasting). Una reserva sin kind (las viejas) cuenta como regular.
from bson import ObjectId
from bson.errors import InvalidId
from pymongo import ReturnDocument


def to_object_id(reservation_id):
    """Un id mal formado no es un error del servidor: es una reserva que no existe (None)."""
    try:
        return ObjectId(reservation_id)
    except (InvalidId, TypeError):
        return None


def kind_filter(kind):
    """regular incluye las reservas viejas que no tienen kind ($in con None también encuentra el campo ausente)."""
    return {"kind": {"$in": [None, "regular"]}} if kind == "regular" else {"kind": kind}


class ReservationsRepo:
    def __init__(self, collection):
        self.collection = collection

    def create(self, data):
        doc = dict(data)
        doc["_id"] = self.collection.insert_one(doc).inserted_id
        return doc

    def list_all(self):
        return list(self.collection.find({}))

    def list_by_owner(self, email):
        """Las reservas de una persona (su correo): lo que ve en «Mis reservas»."""
        return list(self.collection.find({"owner": email}))

    def get(self, reservation_id):
        oid = to_object_id(reservation_id)
        if oid is None:
            return None
        return self.collection.find_one({"_id": oid})

    def cups_by_phone(self, phone, kind="regular", exclude_id=None):
        """Tazas (o cupos) de ese tipo ya reservados por ese teléfono (la persona se identifica por su celular)."""
        return self._sum_cups({"phone": phone, **kind_filter(kind)}, exclude_id)

    def cups_of_kind(self, kind, exclude_id=None):
        """Todo lo reservado de ese tipo, de todas las personas (por ejemplo, los cupos ocupados de la cata)."""
        return self._sum_cups(kind_filter(kind), exclude_id)

    def _sum_cups(self, query, exclude_id=None):
        if exclude_id is not None:
            query = {**query, "_id": {"$ne": exclude_id}}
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
