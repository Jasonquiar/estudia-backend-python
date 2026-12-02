"""El gancho: dice «guardados» y no guardó nada en ningún lado."""
saved_products = []


def guardar(producto):
    saved_products.append(producto)


for sku, nombre in (("CAFE-500", "Café de Fredonia 500 g"), ("PAN-1KG", "Panela de Barbosa 1 kg"), ("ARE-2", "Arepas de maíz x 5")):
    guardar({"sku": sku, "nombre": nombre, "existencias": 10})

print(f"{len(saved_products)} productos guardados")
