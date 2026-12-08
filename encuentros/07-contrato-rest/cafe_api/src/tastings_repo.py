"""🚀 RETO "La cata del sábado como recurso" (Para después): los repositorios de la cata.
Colección tastings: {code, name, price, seats_available} · colección tasting_registrations: {_id, code, name, phone}.
Igual que products_repo y reservations_repo: solo guardan y leen; las reglas viven en tasting_service.py."""

from pymongo import ASCENDING
from pymongo.errors import DuplicateKeyError

from reservations_repo import to_object_id

PUBLIC_FIELDS = {"_id": 0}


class TastingsRepo:
    def __init__(self, collection):
        self.collection = collection

    def ensure_indexes(self):
        self.collection.create_index([("code", ASCENDING)], unique=True, name="code_unique")

    def list_all(self):
        return list(self.collection.find({}, PUBLIC_FIELDS).sort("code", ASCENDING))

    def find_by_code(self, code):
        return self.collection.find_one({"code": code}, PUBLIC_FIELDS)

    def take_seat(self, code):
        """Toma 1 cupo solo si queda alguno. Filtro + $inc en una sola operación (la misma idea de products_repo.reserve)."""
        result = self.collection.update_one({"code": code, "seats_available": {"$gte": 1}}, {"$inc": {"seats_available": -1}})
        return result.matched_count == 1

    def give_seat_back(self, code):
        self.collection.update_one({"code": code}, {"$inc": {"seats_available": 1}})


class RegistrationsRepo:
    def __init__(self, collection):
        self.collection = collection

    def ensure_indexes(self):
        # 📝 Un índice ÚNICO por (cata, teléfono): la base misma impide que una persona se inscriba dos veces,
        #    aunque lleguen dos pedidos al mismo tiempo. Es una regla "atómica" gratis.
        self.collection.create_index([("code", ASCENDING), ("phone", ASCENDING)], unique=True, name="one_seat_per_phone")

    def is_registered(self, code, phone):
        return self.collection.count_documents({"code": code, "phone": phone}, limit=1) == 1

    def create(self, data):
        """Guarda la inscripción. Devuelve el documento, o None si ese teléfono ya estaba inscrito (índice único)."""
        doc = dict(data)
        try:
            doc["_id"] = self.collection.insert_one(doc).inserted_id
        except DuplicateKeyError:
            return None
        return doc

    def get(self, registration_id):
        oid = to_object_id(registration_id)
        return None if oid is None else self.collection.find_one({"_id": oid})

    def delete(self, code, registration_id):
        return self.collection.find_one_and_delete({"_id": to_object_id(registration_id), "code": code})
