"""Un repositorio con tres defectos realistas. Las pruebas buenas deben fallar con él."""
from types import SimpleNamespace

from bson import ObjectId

from products_repo import ProductRepository


class BrokenRepository(ProductRepository):
    def create(self, product):
        # defecto 1: arma el resultado pero nunca inserta
        return SimpleNamespace(inserted_id=ObjectId())

    def set_stock(self, product_id, existencias):
        # defecto 2: error de escritura en el nombre del campo; el campo real no se toca
        return self.collection.update_one({"_id": ObjectId(product_id)}, {"$set": {"existencia": existencias}})

    def get(self, product_id):
        # defecto 3: error de escritura en el nombre (NameError)
        return self.collection.find_one({"_id": ObjectID(product_id)})  # noqa: F821
