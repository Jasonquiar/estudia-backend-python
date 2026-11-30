"""El mismo dato en el modelo relacional (SQLite) y en un documento: la misma lectura, una consulta con dos JOIN frente a un documento."""
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE suppliers (id INTEGER PRIMARY KEY, name TEXT, phone TEXT);
CREATE TABLE purchase_orders (id INTEGER PRIMARY KEY, supplier_id INTEGER REFERENCES suppliers(id), ordered_at TEXT);
CREATE TABLE order_lines (order_id INTEGER REFERENCES purchase_orders(id), sku TEXT, quantity INTEGER, unit_price INTEGER);
INSERT INTO suppliers VALUES (1, 'Café Alto de Andes', '+57 320 715 3398');
INSERT INTO purchase_orders VALUES (1, 1, '2026-10-03');
INSERT INTO order_lines VALUES (1, 'cafe-andes-500g', 12, 21500), (1, 'cafe-colombiano-200g', 12, 12400);
""")

rows = db.execute("""
SELECT o.ordered_at, s.name, s.phone, l.sku, l.quantity, l.unit_price
FROM purchase_orders o JOIN suppliers s ON s.id = o.supplier_id JOIN order_lines l ON l.order_id = o.id
WHERE o.id = 1""").fetchall()
print("Relacional: 3 tablas, 1 consulta con 2 JOIN,", len(rows), "filas para una sola orden")
for row in rows:
    print("  ", row)

document = {"ordered_at": "2026-10-03", "supplier_id": 1, "supplier_name": "Café Alto de Andes",
            "lines": [{"sku": "cafe-andes-500g", "quantity": 12, "unit_price": 21500},
                      {"sku": "cafe-colombiano-200g", "quantity": 12, "unit_price": 12400}]}
print("Documento: 1 documento con sus líneas dentro; el teléfono se pide aparte por supplier_id")
print("  ", document)
