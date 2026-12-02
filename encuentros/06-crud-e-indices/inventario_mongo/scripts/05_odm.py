"""La misma entidad con MongoEngine: qué escribes, qué valida, qué queda oculto."""
# 📝 MIS NOTAS (Encuentro 6 · Apartado 4: ODM (MongoEngine) · 2 dic 2026)
#
# 🎯 Un ODM (Object-Document Mapper) convierte documentos en objetos de una clase
#    (ProductDoc en src/products_odm.py). La clase DECLARA los campos y sus reglas,
#    y valida ANTES de enviar a la base. PyMongo directo ("driver") no valida nada.
# ✅ Mi salida:
#    1. guardado, total: 1
#    2. ValidationError antes de tocar la base: ['existencias']   ← -3 viola min_value=0
#    3. NotUniqueError                                            ← sku repetido (unique=True)
#    4. update 10 -> 7 → 1       5. repetir el mismo 7 → 1 (coincidió 1)   ⚠️
#    6. con full_result=True → 1 0                               7. sku que no existe → 0
# ⚠️ Lo que el ODM ESCONDE: update_one devuelve solo cuántos COINCIDIERON (1),
#    aunque no haya cambiado nada. Para ver modified hay que pedir full_result=True.
import _path  # noqa: F401
from mongoengine import NotUniqueError, ValidationError
from pymongo import MongoClient

from connection import connect_odm, get_uri
from products_odm import ProductDoc

db_name = connect_odm()  # comprueba la base efectiva (MongoEngine toma la de la URI si la trae) antes de escribir
ProductDoc.drop_collection()

ProductDoc(sku="CAFE-500", nombre="Café de Fredonia 500 g", existencias=10).save()
print("1. guardado, total:", ProductDoc.objects.count())

try:
    ProductDoc(sku="PAN-1KG", nombre="Panela de Barbosa 1 kg", existencias=-3).save()
except ValidationError as error:
    print("2. ValidationError antes de tocar la base:", list(error.errors))

try:
    ProductDoc(sku="CAFE-500", nombre="Otro café", existencias=1).save()
except NotUniqueError as error:
    print("3. NotUniqueError:", type(error).__name__)

# update: por defecto el ODM devuelve cuántos documentos COINCIDIERON, no cuántos cambiaron
print("4. update 10 -> 7              ->", ProductDoc.objects(sku="CAFE-500").update_one(set__existencias=7))
print("5. repetir el mismo 7          ->", ProductDoc.objects(sku="CAFE-500").update_one(set__existencias=7), "(coincidió 1)")
result = ProductDoc.objects(sku="CAFE-500").update_one(set__existencias=7, full_result=True)
print("6. con full_result=True        ->", result.matched_count, result.modified_count)
print("7. sku que no existe           ->", ProductDoc.objects(sku="NOPE").update_one(set__existencias=7))
raw = MongoClient(get_uri())[db_name]["odm_products"].find_one({"sku": "CAFE-500"}, {"_id": 0})
print("8. lo que hay en la base:", raw)
ProductDoc.drop_collection()
