"""La misma entidad con MongoEngine, un ODM (mapeador de documentos a clases): la clase declara los campos y valida antes de guardar."""
from mongoengine import Document, IntField, StringField


class ProductDoc(Document):
    sku = StringField(required=True, unique=True)
    nombre = StringField(required=True, min_length=2)
    existencias = IntField(required=True, min_value=0)

    meta = {"collection": "odm_products"}
