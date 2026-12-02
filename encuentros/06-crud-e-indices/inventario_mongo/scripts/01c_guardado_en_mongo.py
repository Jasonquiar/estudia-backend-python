"""Lo mismo, pero con insert_many: el resultado dice cuántos ids se crearon."""
# 📝 MIS NOTAS (Encuentro 6 · Apartado 1: ahora sí · 2 dic 2026)
#
# 🎯 Lo mismo pero con insert_many: los 3 van a MongoDB. El RESULTADO (recibo)
#    trae inserted_ids, la lista de ids que creó la base → len(...) == 3 es evidencia.
#    delete_many({}) = borrar todos los documentos de la colección (filtro vacío = todos).
# ✅ Salida: 3 productos guardados   (y 01b ahora encuentra 3 de 3)
import _path  # noqa: F401
from connection import get_db

hook_products = get_db()["hook_products"]
hook_products.delete_many({})
resultado = hook_products.insert_many([
    {"sku": "CAFE-500", "nombre": "Café de Fredonia 500 g", "existencias": 10},
    {"sku": "PAN-1KG", "nombre": "Panela de Barbosa 1 kg", "existencias": 10},
    {"sku": "ARE-2", "nombre": "Arepas de maíz x 5", "existencias": 10},
])
print(f"{len(resultado.inserted_ids)} productos guardados")
