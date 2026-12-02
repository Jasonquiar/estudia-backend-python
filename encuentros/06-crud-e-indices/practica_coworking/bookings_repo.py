"""Reservas de salas de un coworking en Laureles: las del encuentro anterior (sala, miembro, fecha y horario).
Completa los tres métodos marcados con TODO."""
# 📝 MIS NOTAS (Encuentro 6 · La práctica: reservas del coworking · 2 dic 2026)
#
# 🎯 Idea central:
#    Un REPOSITORIO es la clase que sabe hablar con la base de datos. El resto del
#    programa le pide "dame la reserva", "cámbiale el horario", "cancélala", sin
#    saber nada de MongoDB. Es el mismo patrón de src/products_repo.py.
#
# 🔀 Truco del profe (el if de abajo): si hay MONGO_URI se usan ObjectId/InvalidId
#    reales de bson; si no, los de fake_mongo.py (un DOBLE en memoria que imita a
#    PyMongo). Así las mismas pruebas corren en el navegador o contra MongoDB real.
#    ⚠️ El doble NO prueba persistencia: solo que el código usa bien la API.
#
# ✅ RESUELTO (2 dic 2026): las 7 pruebas pasan con el doble Y con MongoDB real.
#    Los tres métodos son copias del patrón de products_repo.py:
#    get → find_one · set_slot → update_one + $set · cancel → delete_one.
import os

if os.environ.get("MONGO_URI"):
    from bson import ObjectId
    from bson.errors import InvalidId  # noqa: F401
else:  # sin MongoDB (por ejemplo, en el navegador): doble en memoria
    try:
        from fake_mongo import InvalidId, ObjectId  # noqa: F401
    except ImportError:  # si se ejecuta este archivo suelto desde fuera de su carpeta
        from practica_coworking.fake_mongo import InvalidId, ObjectId  # noqa: F401


class BookingRepository:
    def __init__(self, collection):
        self.collection = collection

    def create(self, booking):
        return self.collection.insert_one(dict(booking))

    def get(self, booking_id):
        # TODO 1: devuelve la reserva con ese id (texto) o None si no existe
        # ✅ RESUELTO
        # 📝 El id llega como TEXTO (por ejemplo, desde una URL). Hay que convertirlo
        #    con ObjectId(...): buscar el texto tal cual devolvería None (Encuentro 5, paso 1b).
        #    "abc123" no tiene forma de id → ObjectId lanza InvalidId (lo pide una prueba).
        #    find_one devuelve el documento, o None si no hay ninguno.
        return self.collection.find_one({"_id": ObjectId(booking_id)})

    def set_slot(self, booking_id, slot):
        # TODO 2: cambia el horario (slot) y devuelve el resultado de la operación
        # ✅ RESUELTO
        # 📝 Se DEVUELVE el UpdateResult (el recibo) para que quien llama sepa qué pasó:
        #    horario nuevo         → matched 1 · modified 1
        #    mismo horario de antes → matched 1 · modified 0 (lo encontró, no había nada que cambiar)
        #    id que no existe      → matched 0 (¡sin error!)
        return self.collection.update_one({"_id": ObjectId(booking_id)}, {"$set": {"slot": slot}})

    def cancel(self, booking_id):
        # TODO 3: elimina la reserva y devuelve el resultado de la operación
        # ✅ RESUELTO
        # 📝 Primera vez → deleted_count 1 · segunda vez → deleted_count 0 (ya no estaba).
        return self.collection.delete_one({"_id": ObjectId(booking_id)})
