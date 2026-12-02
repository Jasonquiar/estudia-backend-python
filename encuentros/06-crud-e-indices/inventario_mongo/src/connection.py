"""Conexión a MongoDB con el mismo contrato del encuentro anterior: la URI vive en una variable de entorno,
la base se elige con MONGO_DB (por defecto tienda_dev) y solo se escribe o se borra en bases _dev o test_<uuid>.
Todo el código de hoy pasa por aquí antes de escribir o borrar."""
import os
import re
import sys

from pymongo import MongoClient
from pymongo.errors import PyMongoError

TEST_NAME = re.compile(r"^test_[0-9a-f]{12}$")


def get_uri():
    uri = os.environ.get("MONGO_URI")
    if not uri:
        sys.exit("Falta la variable MONGO_URI. Docker local: export MONGO_URI=mongodb://localhost:27017")
    return uri


def is_safe_name(name):
    """Una base donde se puede escribir y borrar: <proyecto>_dev o test_<12 hexadecimales>."""
    return bool(name) and (name.endswith("_dev") or bool(TEST_NAME.match(name)))


def check_name(name):
    if not is_safe_name(name):
        sys.exit(f"Solo se escribe y se borra en bases <proyecto>_dev o test_<uuid>; recibí {name!r}.")
    return name


def db_name():
    return check_name(os.environ.get("MONGO_DB", "tienda_dev"))


def new_client(uri=None):
    # serverSelectionTimeoutMS: falla en pocos segundos si nadie escucha
    return MongoClient(uri or get_uri(), serverSelectionTimeoutMS=3000)


def get_db(name=None):
    """Devuelve la base validada, después de comprobar que el servidor responde."""
    name = check_name(name) if name else db_name()
    client = new_client()
    try:
        client.admin.command("ping")
    except PyMongoError as exc:
        sys.exit(f"No conecta con MongoDB ({type(exc).__name__}). Registra el bloqueo y usa la contingencia rotulada.")
    return client[name]




def connect_odm():
    """MongoEngine toma la base de la URI si la URI trae una. Se comprueba la base efectiva antes de usarla."""
    from mongoengine import connect
    from mongoengine.connection import get_db as engine_db

    connect(db=db_name(), host=get_uri(), alias="default", serverSelectionTimeoutMS=3000)
    effective = engine_db().name
    check_name(effective)
    return effective
