"""CRUD de productos con PyMongo. Cada método devuelve lo que devolvió el driver,
para que quien llama compruebe el efecto en vez de suponerlo."""
from bson import ObjectId
from pymongo import ASCENDING


class ProductRepository:
    def __init__(self, collection):
        self.collection = collection

    def ensure_indexes(self):
        # regla de negocio en la base: dos productos no comparten sku
        self.collection.create_index([("sku", ASCENDING)], unique=True, name="sku_unique")

    def create(self, product):
        return self.collection.insert_one(dict(product))

    def get(self, product_id):
        # ObjectId("...") lanza bson.errors.InvalidId si el texto no es un id válido
        return self.collection.find_one({"_id": ObjectId(product_id)})

    def find_by_sku(self, sku):
        return self.collection.find_one({"sku": sku})

    def set_stock(self, product_id, existencias):
        return self.collection.update_one({"_id": ObjectId(product_id)}, {"$set": {"existencias": existencias}})

    def delete(self, product_id):
        return self.collection.delete_one({"_id": ObjectId(product_id)})

    def low_stock(self, threshold=3):
        return list(self.collection.find({"existencias": {"$lte": threshold}}, {"_id": 0, "sku": 1, "existencias": 1}))
