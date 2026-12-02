"""V4 · el gemelo del ejemplo guiado: el mismo producto inválido con el ODM y con PyMongo."""
import _path  # noqa: F401
from mongoengine import ValidationError

from connection import connect_odm, get_db
from products_odm import ProductDoc

PRODUCT = {"sku": "SAL-1KG", "nombre": "A", "existencias": 5}  # nombre de 1 letra: el ODM exige min_length=2

connect_odm()
ProductDoc.drop_collection()
try:
    ProductDoc(**PRODUCT).save()
    print("ODM: se guardó")
except ValidationError as error:
    print("ODM: ValidationError antes de tocar la base:", list(error.errors))
print("ODM: documentos en la colección:", ProductDoc.objects.count())

plain = get_db()["twin_plain"]  # colección sin validador
plain.drop()
inserted = plain.insert_one(dict(PRODUCT))
print("PyMongo: se guardó, _id =", inserted.inserted_id)
print("PyMongo: documentos en la colección:", plain.count_documents({}))
plain.drop()
ProductDoc.drop_collection()
