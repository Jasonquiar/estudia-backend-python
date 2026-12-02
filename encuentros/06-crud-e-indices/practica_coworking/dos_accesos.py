"""La misma reserva con PyMongo directo y con MongoEngine: qué valida y qué devuelve cada uno.
Necesita MongoDB real (MONGO_URI). Trabaja en una base propia test_<uuid> y la borra al final."""
import os
import re
import sys
import uuid

from mongoengine import Document, IntField, NotUniqueError, StringField, ValidationError, connect, disconnect
from mongoengine.connection import get_db as engine_db
from pymongo import MongoClient
from pymongo.errors import DuplicateKeyError

uri = os.environ.get("MONGO_URI")
if not uri:
    sys.exit("Falta MONGO_URI")
name = f"test_{uuid.uuid4().hex[:12]}"


class BookingDoc(Document):
    room_id = IntField(required=True)
    member = StringField(required=True, min_length=2)
    date = StringField(required=True)
    slot = StringField(required=True, regex=r"^\d\d:\d\d-\d\d:\d\d$")
    meta = {"collection": "bookings", "indexes": [{"fields": ["room_id", "date", "slot"], "unique": True}]}


connect(db=name, host=uri, alias="default")
assert re.fullmatch(r"test_[0-9a-f]{12}", engine_db().name), "MongoEngine tomó otra base"  # solo se escribe en la propia
client = MongoClient(uri)
direct = client[name]["bookings"]
direct.create_index([("room_id", 1), ("date", 1), ("slot", 1)], unique=True)
BOOKING = {"room_id": 3, "member": "Valentina Ríos", "date": "2026-12-04", "slot": "10:00-11:00"}

try:
    print("== Horario «mañana» (no es un rango)")
    direct.insert_one({**BOOKING, "date": "2026-12-05", "slot": "mañana"})
    print("PyMongo directo : se guarda")
    try:
        BookingDoc(**{**BOOKING, "date": "2026-12-06", "slot": "mañana"}).save()
    except ValidationError as error:
        print("MongoEngine     : ValidationError en", list(error.errors))

    print("== Cambiar al mismo horario que ya tenía")
    BookingDoc(**BOOKING).save()
    r = direct.update_one(BOOKING, {"$set": {"slot": "10:00-11:00"}})
    print("PyMongo directo : matched, modified =", r.matched_count, r.modified_count)
    n = BookingDoc.objects(**BOOKING).update_one(set__slot="10:00-11:00")
    print("MongoEngine     : devuelve", n, "(documentos que coincidieron)")
    full = BookingDoc.objects(**BOOKING).update_one(set__slot="10:00-11:00", full_result=True)
    print("con full_result : matched, modified =", full.matched_count, full.modified_count)

    print("== La misma sala, fecha y horario otra vez")
    try:
        direct.insert_one(dict(BOOKING))
    except DuplicateKeyError:
        print("PyMongo directo : DuplicateKeyError")
    try:
        BookingDoc(**BOOKING).save()
    except NotUniqueError:
        print("MongoEngine     : NotUniqueError")
finally:
    client.drop_database(name)
    client.close()
    disconnect()
