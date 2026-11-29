"""Un esquema flexible no significa ausencia de reglas: sin validador pasa cualquier cosa."""
from pymongo.errors import WriteError

from conexion import get_db

db = get_db()
for name in ("free_products", "checked_products"):
    db.drop_collection(name)

db.create_collection("free_products")
db.free_products.insert_one({"sku": "panela-1kg", "existencias": "cinco"})
print("sin validador: insertó", db.free_products.find_one({}, {"_id": 0}))

db.create_collection("checked_products", validator={"$jsonSchema": {
    "bsonType": "object",
    "required": ["sku", "existencias"],
    "properties": {"sku": {"bsonType": "string"}, "existencias": {"bsonType": "int", "minimum": 0}},
}})
for doc in ({"sku": "panela-1kg", "existencias": "cinco"}, {"sku": 123, "existencias": 5}, {"sku": "panela-1kg", "existencias": -2},
            {"sku": "panela-1kg", "existencias": 5}):
    try:
        db.checked_products.insert_one(dict(doc))
        print("con validador: insertó", doc)
    except WriteError as exc:
        print("con validador: rechazó", doc, "->", type(exc).__name__, exc.code)
for name in ("free_products", "checked_products"):
    db.drop_collection(name)
