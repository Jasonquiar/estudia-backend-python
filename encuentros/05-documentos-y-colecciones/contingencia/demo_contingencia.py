"""Intenta MongoDB; si no conecta, sigue con el repositorio en memoria y lo dice en cada salida."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "inventario_mongo"))

from pymongo import MongoClient
from pymongo.errors import PyMongoError

from repositorio import InMemoryProductRepository, MongoProductRepository


def build_repository():
    uri = os.environ.get("MONGO_URI")
    if uri:
        db_name = os.environ.get("MONGO_DB", "tienda_dev")
        if not db_name.endswith("_dev"):
            sys.exit(f"La base de práctica debe llamarse como <proyecto>_dev; recibí {db_name!r}.")
        try:
            client = MongoClient(uri, serverSelectionTimeoutMS=2000)
            client.admin.command("ping")
            return MongoProductRepository(client[db_name]["practice_products"])
        except PyMongoError as exc:
            print(f"Bloqueo registrado: no conecta con MongoDB ({type(exc).__name__}).")
    else:
        print("Bloqueo registrado: falta MONGO_URI.")
    return InMemoryProductRepository()


repo = build_repository()
print("Repositorio:", repo.label)
new_id = repo.add({"sku": "panela-1kg", "nombre": "Panela de Barbosa 1 kg", "existencias": 2})
print("guardado con id", new_id, "->", repo.get(new_id)["sku"])
print("por reponer:", repo.low_stock(3))
if isinstance(repo, MongoProductRepository):
    repo.collection.delete_one({"_id": new_id})  # solo el documento de esta ejecución
