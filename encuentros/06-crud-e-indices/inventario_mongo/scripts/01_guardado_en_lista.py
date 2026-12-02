"""El gancho: dice «guardados» y no guardó nada en ningún lado."""
# 📝 MIS NOTAS (Encuentro 6 · Apartado 1: ¿se guardó? · el gancho · 2 dic 2026)
#
# 🎯 Dice "3 productos guardados"… pero solo los metió en una LISTA de Python.
#    La lista vive en la memoria del programa: cuando el programa termina, desaparece.
# 🏪 Analogía: anotar los pedidos en una servilleta y botarla al cerrar la tienda.
# ✅ Salida: 3 productos guardados
#    Y luego 01b_leer_despues.py dice: "En la base hay 0 de los 3 productos". 😬
# 💡 Lección: un print que dice "guardado" no es evidencia. Lo es leer la base después.
saved_products = []


def guardar(producto):
    saved_products.append(producto)


for sku, nombre in (("CAFE-500", "Café de Fredonia 500 g"), ("PAN-1KG", "Panela de Barbosa 1 kg"), ("ARE-2", "Arepas de maíz x 5")):
    guardar({"sku": sku, "nombre": nombre, "existencias": 10})

print(f"{len(saved_products)} productos guardados")
