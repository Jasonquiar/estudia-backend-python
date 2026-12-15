"""Comprueba que el codespace puede hablar con MongoDB. Ejecútalo cuando quieras: python .devcontainer/comprobar.py"""
import os
import time

from pymongo import MongoClient
from pymongo.errors import PyMongoError

uri = os.environ.get("MONGO_URI", "mongodb://localhost:27017")
for intento in range(15):
    try:
        version = MongoClient(uri, serverSelectionTimeoutMS=2000).server_info()["version"]
        print(f"✔ MongoDB {version} listo en {uri}")
        break
    except PyMongoError:
        time.sleep(2)
else:
    print(f"✘ MongoDB no responde en {uri}. Reconstruye el contenedor: Ctrl+Shift+P → «Codespaces: Rebuild Container».")
