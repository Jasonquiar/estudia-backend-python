"""DOBLE EN MEMORIA: imita los objetos de resultado de PyMongo para practicar en el navegador.
No es MongoDB: no guarda nada fuera de este programa y solo entiende filtros de igualdad y $set."""
import itertools

_counter = itertools.count(1)


class InvalidId(Exception):
    pass


class ObjectId:
    def __init__(self, value=None):
        if value is None:
            value = format(next(_counter), "024x")
        if isinstance(value, ObjectId):
            value = value.value
        if not isinstance(value, str) or len(value) != 24 or any(c not in "0123456789abcdef" for c in value.lower()):
            raise InvalidId(f"{value!r} is not a valid ObjectId, it must be a 12-byte input or a 24-character hex string")
        self.value = value.lower()

    def __eq__(self, other):
        return isinstance(other, ObjectId) and self.value == other.value

    def __hash__(self):
        return hash(self.value)

    def __str__(self):
        return self.value

    def __repr__(self):
        return f"ObjectId('{self.value}')"


class InsertOneResult:
    def __init__(self, inserted_id):
        self.inserted_id = inserted_id


class UpdateResult:
    def __init__(self, matched_count, modified_count):
        self.matched_count = matched_count
        self.modified_count = modified_count


class DeleteResult:
    def __init__(self, deleted_count):
        self.deleted_count = deleted_count


class Collection:
    def __init__(self):
        self._docs = []

    @staticmethod
    def _matches(doc, flt):
        return all(key in doc and doc[key] == value for key, value in flt.items())

    def insert_one(self, doc):
        doc = dict(doc)
        doc.setdefault("_id", ObjectId())
        self._docs.append(doc)
        return InsertOneResult(doc["_id"])

    def find_one(self, flt=None):
        for doc in self._docs:
            if self._matches(doc, flt or {}):
                return dict(doc)
        return None

    def count_documents(self, flt=None):
        return sum(1 for doc in self._docs if self._matches(doc, flt or {}))

    def update_one(self, flt, update):
        for doc in self._docs:
            if self._matches(doc, flt):
                changes = update["$set"]
                modified = any(doc.get(k) != v for k, v in changes.items())
                doc.update(changes)
                return UpdateResult(1, 1 if modified else 0)
        return UpdateResult(0, 0)

    def delete_one(self, flt):
        for k, doc in enumerate(self._docs):
            if self._matches(doc, flt):
                del self._docs[k]
                return DeleteResult(1)
        return DeleteResult(0)
