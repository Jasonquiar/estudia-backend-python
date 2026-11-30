"""insert_one devuelve el _id; leerlo por _id. El documento se queda guardado para el paso siguiente."""
from conexion import get_db

db = get_db()
db.practice.drop()  # solo la colección de práctica de este paso

# Sin _id en el diccionario, PyMongo añade un ObjectId antes de enviarlo; inserted_id lo devuelve.
result = db.practice.insert_one({"sku": "panela-1kg", "nombre": "Panela de Barbosa 1 kg", "existencias": 45})
print("inserted_id:", result.inserted_id, type(result.inserted_id).__name__)
print("por _id (ObjectId):", db.practice.find_one({"_id": result.inserted_id}))
