"""V1 · tareas de inventario con PyMongo. set_stock es el ejemplo guiado; completa restock y delete.
Cada método devuelve lo que devolvió el driver (UpdateResult / DeleteResult) y usa ObjectId."""
from bson import ObjectId


class StockTasks:
    def __init__(self, collection):
        self.collection = collection

    def set_stock(self, product_id, existencias):
        # ejemplo resuelto: fija las existencias y devuelve el UpdateResult
        return self.collection.update_one({"_id": ObjectId(product_id)}, {"$set": {"existencias": existencias}})

    def restock(self, product_id, cantidad):
        # TODO: suma `cantidad` a las existencias con $inc (no con $set) y devuelve el UpdateResult
        raise NotImplementedError("TODO: restock")

    def delete(self, product_id):
        # TODO: borra el producto con ese _id (ObjectId) y devuelve el DeleteResult
        raise NotImplementedError("TODO: delete")
