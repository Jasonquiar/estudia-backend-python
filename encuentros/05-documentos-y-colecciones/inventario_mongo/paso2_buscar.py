"""find con filtro y proyección: lo que escribirías en mongosh, como diccionarios de Python."""
from conexion import get_db

db = get_db()

# mongosh:  db.products.find({existencias: {$lte: 3}}, {_id: 0, sku: 1, existencias: 1}).sort({existencias: 1})
for doc in db.products.find({"existencias": {"$lte": 3}}, {"_id": 0, "sku": 1, "existencias": 1}).sort("existencias", 1):
    print(doc)

print("---")
print("uno solo:", db.products.find_one({"sku": "panela-1kg"}, {"_id": 0, "nombre": 1, "existencias": 1}))
print("sin coincidencia:", db.products.find_one({"sku": "no-existe"}))


# 📝 MIS NOTAS (Encuentro 5 · Apartado 2: de mongosh a PyMongo · 30 nov 2026)
#
# 🔁 Tres reglas para traducir de mongosh a PyMongo:
#    1) los nombres de campo van entre comillas: city → "city"
#    2) los operadores también: $lte → "$lte"
#    3) .sort({campo: 1}) se escribe .sort("campo", 1)
#
# ✅ Ejercicio resuelto · traducir a mano:
#    mongosh: db.suppliers.find({city: "Rionegro"}, {name: 1, phone: 1, _id: 0}).sort({name: 1})
#    PyMongo:
#        for doc in db.suppliers.find({"city": "Rionegro"}, {"name": 1, "phone": 1, "_id": 0}).sort("name", 1):
#            print(doc)
#    Salida: {'name': 'Agroempaques Oriente', 'phone': '+57 300 264 9185'}
#
# 🧩 filtro = ¿cuáles documentos? · proyección = ¿qué campos? (1 muestra, 0 oculta;
#    _id sale siempre salvo "_id": 0) · sort = ¿en qué orden? (1 ascendente, -1 descendente)
#    find → varios (se recorren con for) · find_one → uno solo, o None si no hay.
