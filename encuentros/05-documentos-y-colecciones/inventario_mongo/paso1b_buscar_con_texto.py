"""Sobre el documento que dejó paso1a: buscar con el _id como texto y con el _id como ObjectId."""
from bson import ObjectId

from conexion import get_db

db = get_db()
stored = db.practice.find_one({"sku": "panela-1kg"})
if stored is None:
    raise SystemExit("No hay documento: ejecuta primero paso1a_insertar_y_leer.py")

as_text = str(stored["_id"])
print("por _id (texto):   ", db.practice.find_one({"_id": as_text}))
print("convertido:        ", db.practice.find_one({"_id": ObjectId(as_text)}))
