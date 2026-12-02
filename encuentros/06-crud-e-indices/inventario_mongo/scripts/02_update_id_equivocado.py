"""El gemelo del gancho: un update con un _id equivocado no lanza error."""
# 📝 MIS NOTAS (Encuentro 6 · Apartado 1: el gemelo del gancho · 2 dic 2026)
#
# 🎯 ObjectId() SIN argumentos crea un id NUEVO, que no es de ningún producto.
#    update_one con ese id NO lanza error: simplemente no encuentra a nadie.
#    Primera versión: imprime "actualizado" sin mirar el recibo → MIENTE.
#    Segunda versión: lee matched_count (0) y avisa → DICE LA VERDAD.
# ✅ Salida:
#    actualizado                                 ← mentira
#    matched_count = 0 · modified_count = 0
#    No existe ese producto: no se actualizó nada
#    existencias reales: 10                      ← el producto sigue igual
import _path  # noqa: F401
from bson import ObjectId

from connection import get_db

hook_products = get_db()["hook_products"]
hook_products.delete_many({})
creado = hook_products.insert_one({"sku": "CAFE-500", "nombre": "Café de Fredonia 500 g", "existencias": 10})

# Primera versión
hook_products.update_one({"_id": ObjectId()}, {"$set": {"existencias": 7}})
print("actualizado")

# Segunda versión
resultado = hook_products.update_one({"_id": ObjectId()}, {"$set": {"existencias": 7}})
print("matched_count =", resultado.matched_count, "· modified_count =", resultado.modified_count)
if resultado.matched_count == 0:
    print("No existe ese producto: no se actualizó nada")

print("existencias reales:", hook_products.find_one({"_id": creado.inserted_id})["existencias"])
