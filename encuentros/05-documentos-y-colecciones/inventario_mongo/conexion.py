"""Conexión a MongoDB: la URI vive en una variable de entorno, nunca en el código."""
import os
import sys

from pymongo import MongoClient
from pymongo.errors import PyMongoError


def get_client():
    uri = os.environ.get("MONGO_URI")
    if not uri:
        sys.exit("Falta la variable MONGO_URI. Docker local: export MONGO_URI=mongodb://localhost:27017")
    return MongoClient(uri, serverSelectionTimeoutMS=3000)


def get_db():
    """Devuelve la base de práctica. Se niega a trabajar con una base que no termine en _dev."""
    name = os.environ.get("MONGO_DB", "tienda_dev")
    if not name.endswith("_dev"):
        sys.exit(f"La base de práctica debe llamarse como <proyecto>_dev; recibí {name!r}.")
    client = get_client()
    try:
        client.admin.command("ping")
    except PyMongoError as exc:
        sys.exit(f"No conecta con MongoDB ({type(exc).__name__}). Registra el bloqueo y usa la contingencia rotulada.")
    return client[name]
