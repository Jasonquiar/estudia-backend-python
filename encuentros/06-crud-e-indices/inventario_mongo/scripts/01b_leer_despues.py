"""Un proceso nuevo, un cliente nuevo: ¿qué hay en la base?"""
import _path  # noqa: F401
from connection import get_db

SKUS = ["CAFE-500", "PAN-1KG", "ARE-2"]
hook_products = get_db()["hook_products"]
print(f"En la base hay {hook_products.count_documents({'sku': {'$in': SKUS}})} de los 3 productos")
