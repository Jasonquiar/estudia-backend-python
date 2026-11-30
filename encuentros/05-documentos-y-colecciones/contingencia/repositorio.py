"""La interfaz que tu aplicación usa no cambia si MongoDB no conecta: cambia quién la implementa.
El repositorio en memoria es un doble de prueba: sirve para seguir programando, no prueba la persistencia."""
import itertools

from bson import ObjectId


class MongoProductRepository:
    label = "MongoDB"

    def __init__(self, collection):
        self.collection = collection

    def add(self, product):
        return self.collection.insert_one(dict(product)).inserted_id

    def get(self, product_id):
        return self.collection.find_one({"_id": product_id})

    def low_stock(self, maximum):
        return list(self.collection.find({"existencias": {"$lte": maximum}}, {"_id": 0, "sku": 1, "existencias": 1}))


class InMemoryProductRepository:
    label = "MEMORIA (simulado): no es MongoDB, nada de esto se conserva al cerrar el programa"

    def __init__(self):
        self._items = {}

    def add(self, product):
        product_id = ObjectId()
        self._items[product_id] = dict(product, _id=product_id)
        return product_id

    def get(self, product_id):
        return self._items.get(product_id)

    def low_stock(self, maximum):
        return [{"sku": p["sku"], "existencias": p["existencias"]} for p in self._items.values() if p["existencias"] <= maximum]
