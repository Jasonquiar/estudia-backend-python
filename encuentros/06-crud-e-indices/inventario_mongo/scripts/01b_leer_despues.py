"""Un proceso nuevo, un cliente nuevo: ¿qué hay en la base?"""
# 📝 MIS NOTAS (Encuentro 6 · Apartado 1: el testigo · 2 dic 2026)
#
# 🎯 Es un programa NUEVO con un cliente NUEVO: no comparte memoria con el que escribió.
#    Por eso es el testigo honesto: solo puede ver lo que de verdad quedó en MongoDB.
#    count_documents({"sku": {"$in": SKUS}}) cuenta cuántos de esos 3 sku existen.
#    ($in = "que el sku esté en esta lista").
# ✅ Después de 01 (lista)  → En la base hay 0 de los 3 productos
# ✅ Después de 01c (mongo) → En la base hay 3 de los 3 productos
import _path  # noqa: F401
from connection import get_db

SKUS = ["CAFE-500", "PAN-1KG", "ARE-2"]
hook_products = get_db()["hook_products"]
print(f"En la base hay {hook_products.count_documents({'sku': {'$in': SKUS}})} de los 3 productos")
