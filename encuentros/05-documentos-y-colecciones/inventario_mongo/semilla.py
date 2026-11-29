"""Crea la base de práctica desde cero: proveedores, productos (con validador) y órdenes de reabastecimiento."""
import json
from datetime import datetime, timezone
from pathlib import Path

from conexion import get_db

DATOS = Path(__file__).parent / "datos"
PRECIOS = {  # precio pactado por unidad, en pesos, para las líneas de las órdenes
    "panela-1kg": 7800, "cafe-andes-500g": 21500, "arepa-paquete-10": 6200, "aguacate-jerico-2kg": 17900,
    "bocadillo-veleno-250g": 4300, "cafe-colombiano-200g": 12400, "arepa-pequena-100g": 3100, "bocadillo-mango-300g": 5200,
}

PRODUCT_VALIDATOR = {"$jsonSchema": {
    "bsonType": "object",
    "required": ["sku", "nombre", "existencias"],
    "properties": {
        "sku": {"bsonType": "string"},
        "nombre": {"bsonType": "string"},
        "existencias": {"bsonType": "int", "minimum": 0},
    },
}}


def main():
    db = get_db()
    for name in ("suppliers", "products", "purchase_orders"):
        db.drop_collection(name)
    db.create_collection("products", validator=PRODUCT_VALIDATOR)

    suppliers = json.loads((DATOS / "proveedores.json").read_text(encoding="utf-8"))
    ids = {s["name"]: i for s, i in zip(suppliers, db.suppliers.insert_many(suppliers).inserted_ids)}

    products = json.loads((DATOS / "productos.json").read_text(encoding="utf-8"))
    for p in products:
        p["supplier_id"] = ids[p.pop("proveedor")]
    db.products.insert_many(products)
    db.products.create_index("sku", unique=True)

    by_sku = {p["sku"]: p for p in products}
    orders = []
    for month, supplier, skus in [(10, "Café Alto de Andes", ["cafe-andes-500g", "cafe-colombiano-200g"]),
                                  (10, "Agroempaques Oriente", ["aguacate-jerico-2kg", "arepa-pequena-100g"]),
                                  (11, "Café Alto de Andes", ["cafe-colombiano-200g"]),
                                  (11, "Dulces del Valle", ["bocadillo-mango-300g", "bocadillo-veleno-250g"])]:
        orders.append({
            "ordered_at": datetime(2026, month, 3 if month == 10 else 6, 9, 30, tzinfo=timezone.utc),
            "status": "received",
            "supplier_id": ids[supplier],
            "supplier_name": supplier,
            "lines": [{"sku": s, "nombre": by_sku[s]["nombre"], "quantity": 12, "unit_price": PRECIOS[s]} for s in skus],
        })
    db.purchase_orders.insert_many(orders)
    print(f"Base {db.name}: {db.suppliers.count_documents({})} proveedores, "
          f"{db.products.count_documents({})} productos, {db.purchase_orders.count_documents({})} órdenes")


if __name__ == "__main__":
    main()
