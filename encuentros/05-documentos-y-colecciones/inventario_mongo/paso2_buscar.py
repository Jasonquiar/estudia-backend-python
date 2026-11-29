"""find con filtro y proyección: lo que escribirías en mongosh, como diccionarios de Python."""
from conexion import get_db

db = get_db()

# mongosh:  db.products.find({existencias: {$lte: 3}}, {_id: 0, sku: 1, existencias: 1}).sort({existencias: 1})
for doc in db.products.find({"existencias": {"$lte": 3}}, {"_id": 0, "sku": 1, "existencias": 1}).sort("existencias", 1):
    print(doc)

print("---")
print("uno solo:", db.products.find_one({"sku": "panela-1kg"}, {"_id": 0, "nombre": 1, "existencias": 1}))
print("sin coincidencia:", db.products.find_one({"sku": "no-existe"}))
