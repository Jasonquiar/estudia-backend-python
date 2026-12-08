"""Conexión a MongoDB con el mismo contrato del encuentro anterior: la URI vive en una variable de entorno,
la base se elige con MONGO_DB (hoy, por defecto, cafe_dev) y solo se escribe o se borra en bases _dev o test_<uuid>.
Todo el código de hoy pasa por aquí antes de escribir o borrar."""
# 📝 MIS NOTAS (Encuentro 7 · 7 dic 2026)
#
# 🎯 La misma conexión del Encuentro 6, sin cambios de fondo. Tres cosas:
#    1. La URI viene de la variable MONGO_URI (nunca escrita en el código).
#    2. La base viene de MONGO_DB; si no la defines, es cafe_dev.
#    3. 🔒 Candado: solo deja escribir y borrar en bases que terminan en _dev o se llaman test_<12 hex>.
#       Así seed.py (que BORRA colecciones) nunca puede tocar una base de producción por error.
#
# ⚠️ Si falta MONGO_URI → "Falta la variable MONGO_URI..." y el programa se detiene (sys.exit).
#    Si Mongo no responde en 3 s → "No conecta con MongoDB (...). Registra el bloqueo y usa la contingencia rotulada."
#    👉 Esa frase es la "contingencia" de la clase: anotar el bloqueo, no fingir que funcionó.
import os
import re
import sys

from pymongo import MongoClient
from pymongo.errors import PyMongoError

TEST_NAME = re.compile(r"^test_[0-9a-f]{12}$")
# 📝 Expresión regular: "test_" + exactamente 12 caracteres hexadecimales (0-9, a-f). Ej.: test_a1b2c3d4e5f6.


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
    return check_name(os.environ.get("MONGO_DB", "cafe_dev"))


def new_client(uri=None):
    # serverSelectionTimeoutMS: falla en pocos segundos si nadie escucha
    return MongoClient(uri or get_uri(), serverSelectionTimeoutMS=3000)


def get_db(name=None):
    """Devuelve la base validada, después de comprobar que el servidor responde."""
    name = check_name(name) if name else db_name()
    client = new_client()
    try:
        client.admin.command("ping")
        # 📝 "ping" = ¿hay alguien ahí? Comprueba la conexión ANTES de devolver la base.
    except PyMongoError as exc:
        sys.exit(f"No conecta con MongoDB ({type(exc).__name__}). Registra el bloqueo y usa la contingencia rotulada.")
    return client[name]

# ❓ PREGUNTAS DE REPASO (responde sin mirar arriba)
# 1. ¿Qué pasa si ejecutas seed.py con MONGO_DB=cafe? ¿Por qué el candado es una buena idea?
# 2. ¿Por qué la URI va en una variable de entorno y no escrita en el código?
