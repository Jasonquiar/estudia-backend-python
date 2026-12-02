"""matched_count, modified_count, deleted_count, id inexistente e id mal formado.
Las líneas 1 a 7 son las mismas, en el mismo orden, del ejercicio del material (doble en memoria)."""
# 📝 MIS NOTAS (Encuentro 6 · Apartado 2: lo que devuelve cada operación · 2 dic 2026)
#
# 🎯 La tabla de "recibos". Mi tabla (predicción = resultado):
#    1. cambia 10 a 7          → matched 1 · modified 1   (lo encontró y cambió)
#    2. repite el mismo 7      → matched 1 · modified 0   (lo encontró, ya era 7)
#    3. id que no existe       → matched 0 · modified 0   (sin error)
#    4. buscar con id texto    → None                     (texto ≠ ObjectId, Encuentro 5)
#    5. ObjectId('abc123')     → InvalidId                (no tiene forma de id)
#    6. delete                 → deleted 1
#    7. delete otra vez        → deleted 0                (ya no estaba)
#    a. get(id que no existe)  → None · b. get(texto del id) → CAFE-500 (get convierte)
#    c. get('abc123')          → InvalidId
# 💡 matched ≠ modified: "lo encontré" no es lo mismo que "lo cambié".
import _path  # noqa: F401
from bson import ObjectId
from bson.errors import InvalidId

from connection import get_db
from products_repo import ProductRepository

db = get_db()
db.drop_collection("crud_demo")
repo = ProductRepository(db["crud_demo"])
creado = repo.create({"sku": "CAFE-500", "nombre": "Café de Fredonia 500 g", "existencias": 10})
pid = str(creado.inserted_id)

r = repo.set_stock(pid, 7)
print("1. cambia 10 a 7         ->", r.matched_count, r.modified_count)
r = repo.set_stock(pid, 7)
print("2. repite el mismo 7     ->", r.matched_count, r.modified_count)
r = repo.set_stock(str(ObjectId()), 7)
print("3. id que no existe      ->", r.matched_count, r.modified_count)
print("4. buscar con el id como texto ->", db["crud_demo"].find_one({"_id": pid}))
try:
    ObjectId("abc123")
except InvalidId:
    print("5. ObjectId('abc123')    -> InvalidId")
print("6. delete                ->", repo.delete(pid).deleted_count)
print("7. delete otra vez       ->", repo.delete(pid).deleted_count)
# Extras de la tabla de la práctica (no están en el ejercicio del material)
creado = repo.create({"sku": "CAFE-500", "nombre": "Café de Fredonia 500 g", "existencias": 10})
print("a. get(id que no existe) ->", repo.get(str(ObjectId())))
print("b. get(texto del id)     ->", repo.get(str(creado.inserted_id))["sku"])
try:
    repo.get("abc123")
except InvalidId as error:
    print("c. get('abc123')         -> InvalidId:", error)
db.drop_collection("crud_demo")
