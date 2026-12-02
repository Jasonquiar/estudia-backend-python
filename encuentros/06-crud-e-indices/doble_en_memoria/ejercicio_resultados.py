# Doble en memoria: imita los resultados de PyMongo, no es MongoDB.
# Antes de ejecutar, escribe qué imprimirá cada línea numerada.
try:
    from fake_mongo import Collection, InvalidId, ObjectId
except ImportError:  # en el navegador, los archivos están dentro de doble_en_memoria/
    from doble_en_memoria.fake_mongo import Collection, InvalidId, ObjectId

products = Collection()
creado = products.insert_one({"sku": "CAFE-500", "nombre": "Café de Fredonia 500 g", "existencias": 10})
pid = creado.inserted_id

r = products.update_one({"_id": pid}, {"$set": {"existencias": 7}})
print("1. cambia 10 a 7         ->", r.matched_count, r.modified_count)
r = products.update_one({"_id": pid}, {"$set": {"existencias": 7}})
print("2. repite el mismo 7     ->", r.matched_count, r.modified_count)
r = products.update_one({"_id": ObjectId()}, {"$set": {"existencias": 7}})
print("3. id que no existe      ->", r.matched_count, r.modified_count)
print("4. buscar con el id como texto ->", products.find_one({"_id": str(pid)}))
try:
    ObjectId("abc123")
except InvalidId:
    print("5. ObjectId('abc123')    -> InvalidId")
print("6. delete                ->", products.delete_one({"_id": pid}).deleted_count)
print("7. delete otra vez       ->", products.delete_one({"_id": pid}).deleted_count)
