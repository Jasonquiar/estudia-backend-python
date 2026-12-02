"""Reservas de salas de un coworking en Laureles: las del encuentro anterior (sala, miembro, fecha y horario).
Completa los tres métodos marcados con TODO."""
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
        raise NotImplementedError

    def set_slot(self, booking_id, slot):
        # TODO 2: cambia el horario (slot) y devuelve el resultado de la operación
        raise NotImplementedError

    def cancel(self, booking_id):
        # TODO 3: elimina la reserva y devuelve el resultado de la operación
        raise NotImplementedError
