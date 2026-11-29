"""Las tres consultas del modelo sobre la base sembrada: una orden con su proveedor, productos por reponer, total de una orden."""
from conexion import get_db

db = get_db()

# 1. Mostrar la orden con su proveedor: dos viajes (la orden guarda supplier_id y una copia del nombre)
order = db.purchase_orders.find_one({"supplier_name": "Café Alto de Andes"}, sort=[("ordered_at", 1)])
supplier = db.suppliers.find_one({"_id": order["supplier_id"]}, {"_id": 0, "name": 1, "phone": 1})
print("Orden del", order["ordered_at"].date(), "→", supplier["name"], supplier["phone"])
for line in order["lines"]:
    print("  ", line["quantity"], "×", line["nombre"], "a", line["unit_price"])

# 2. Productos por reponer de un proveedor
q = {"existencias": {"$lte": 5}, "supplier_id": order["supplier_id"]}
print("por reponer:", [p["sku"] for p in db.products.find(q, {"sku": 1})])

# 3. Total de una orden: sale de sus propias líneas, sin consultar nada más
print("total:", sum(l["quantity"] * l["unit_price"] for l in order["lines"]))
