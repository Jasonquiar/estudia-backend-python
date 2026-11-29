"""Misma lectura y mismo cambio sobre dos formas del documento. Se cuentan los comandos que de verdad viajan a MongoDB."""
from datetime import datetime, timezone

from pymongo import monitoring

from conexion import get_db


class Trips(monitoring.CommandListener):
    def __init__(self):
        self.names = []

    def started(self, event):
        if event.command_name in ("find", "update", "aggregate"):
            self.names.append(event.command_name)

    def succeeded(self, event): pass
    def failed(self, event): pass


listener = Trips()
monitoring.register(listener)  # antes de crear el cliente
db = get_db()
for name in ("orders_embedded", "orders_by_ref", "tmp_suppliers"):
    db.drop_collection(name)

supplier = {"name": "Café Alto de Andes", "phone": "+57 320 715 3398", "city": "Santa Elena"}
supplier_id = db.tmp_suppliers.insert_one(dict(supplier)).inserted_id
N = 30
db.orders_embedded.insert_many([{
    "n": i, "ordered_at": datetime(2026, 10, 1 + i % 28, tzinfo=timezone.utc),
    "supplier": dict(supplier),
    "lines": [{"sku": "cafe-andes-500g", "quantity": 12, "unit_price": 21500}]} for i in range(N)])
db.orders_by_ref.insert_many([{
    "n": i, "ordered_at": datetime(2026, 10, 1 + i % 28, tzinfo=timezone.utc),
    "supplier_id": supplier_id,
    "lines": [{"sku": "cafe-andes-500g", "quantity": 12, "unit_price": 21500}]} for i in range(N)])


def trips(label, fn):
    listener.names.clear()
    value = fn()
    print(f"{label:<44} comandos: {len(listener.names)} {listener.names}")
    return value


print("== Lectura: la orden 7 con el teléfono de su proveedor ==")
trips("embebido", lambda: db.orders_embedded.find_one({"n": 7}))
def by_ref():
    order = db.orders_by_ref.find_one({"n": 7})
    return order, db.tmp_suppliers.find_one({"_id": order["supplier_id"]})
trips("referencia", by_ref)

print("== Cambio: el proveedor cambia de teléfono ==")
r1 = db.orders_embedded.update_many({"supplier.name": "Café Alto de Andes"}, {"$set": {"supplier.phone": "+57 320 000 0001"}})
print(f"embebido: matched={r1.matched_count} modified={r1.modified_count}")
r2 = db.tmp_suppliers.update_one({"_id": supplier_id}, {"$set": {"phone": "+57 320 000 0001"}})
print(f"referencia: matched={r2.matched_count} modified={r2.modified_count}")

print("== El precio pactado de las líneas NO cambia en ninguna de las dos ==")
print(db.orders_embedded.find_one({"n": 7})["lines"][0]["unit_price"], db.orders_by_ref.find_one({"n": 7})["lines"][0]["unit_price"])
for name in ("orders_embedded", "orders_by_ref", "tmp_suppliers"):
    db.drop_collection(name)
