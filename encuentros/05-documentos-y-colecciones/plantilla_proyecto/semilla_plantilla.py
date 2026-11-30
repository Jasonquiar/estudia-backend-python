"""Plantilla: crea y consulta registros de prueba en una base SEPARADA (<proyecto>_dev).
La URI viene de la variable de entorno MONGO_URI; nunca la escribas aquí."""
import os
import sys

from pymongo import MongoClient
from pymongo.errors import PyMongoError

PROJECT = "mi_proyecto"  # cambia por el nombre de tu proyecto: la base será mi_proyecto_dev
COLLECTION = "items"     # cambia por tu colección principal

uri = os.environ.get("MONGO_URI")
if not uri:
    sys.exit("Falta MONGO_URI (ver .env.example). Sin MongoDB, anota 'pendiente' o 'simulado' en el README.")

client = MongoClient(uri, serverSelectionTimeoutMS=3000)
try:
    client.admin.command("ping")
except PyMongoError as exc:
    sys.exit(f"No conecta ({type(exc).__name__}). Registra el bloqueo en el README.")

collection = client[f"{PROJECT}_dev"][COLLECTION]
collection.delete_many({})

# 1. Registros de prueba: reemplaza por documentos con la forma de tu modelo
collection.insert_many([
    {"example": 1},
    {"example": 2},
])

# 2. Una de tus tres consultas
for doc in collection.find({"example": {"$gte": 1}}, {"_id": 0}):
    print(doc)
