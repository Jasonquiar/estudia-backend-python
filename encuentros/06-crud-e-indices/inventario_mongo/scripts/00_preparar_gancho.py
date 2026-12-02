"""Prepara la colección exclusiva del gancho (hook_products): la deja vacía. No toca products."""
import _path  # noqa: F401
from connection import get_db

db = get_db()
db.drop_collection("hook_products")
print(f"Colección hook_products lista en la base {db.name}")
