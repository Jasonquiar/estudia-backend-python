"""Colección products = la carta de hoy. Mismo sku único y mismo $inc del encuentro anterior;
`cups_available` (antes `existencias`) son las tazas disponibles hoy y `reservable` dice si la preparación se puede reservar."""
from pymongo import ASCENDING

LIST_FIELDS = {"_id": 0}


class ProductsRepo:
    def __init__(self, collection):
        self.collection = collection

    def ensure_indexes(self):
        # regla de negocio en la base: dos preparaciones no comparten sku
        self.collection.create_index([("sku", ASCENDING)], unique=True, name="sku_unique")

    def list_all(self):
        return list(self.collection.find({}, LIST_FIELDS).sort("price", ASCENDING))

    def find_by_sku(self, sku):
        return self.collection.find_one({"sku": sku}, LIST_FIELDS)

    def reserve(self, sku, cups):
        """Descuenta tazas solo si la preparación se reserva y quedan suficientes. Devuelve True si descontó.
        El filtro y el $inc van en una sola operación: dos pedidos a la vez no pueden pasarse de las existencias."""
        # TODO (V3): agrega al filtro "reservable": True y "cups_available": {"$gte": cups};
        #            devuelve True solo si matched_count == 1
        self.collection.update_one({"sku": sku}, {"$inc": {"cups_available": -cups}})
        return True

    def release(self, sku, cups):
        """Devuelve tazas a la carta: el mismo $inc, con signo positivo."""
        return self.collection.update_one({"sku": sku}, {"$inc": {"cups_available": cups}})
