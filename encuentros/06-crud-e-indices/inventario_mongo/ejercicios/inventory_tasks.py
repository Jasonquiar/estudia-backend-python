"""V1 · tareas de inventario con PyMongo. set_stock es el ejemplo guiado; completa restock y delete.
Cada método devuelve lo que devolvió el driver (UpdateResult / DeleteResult) y usa ObjectId."""
# 📝 MIS NOTAS (Encuentro 6 · Vuelta 1: restock y delete · 2 dic 2026)
#
# 🎯 Idea central:
#    Cada operación de MongoDB devuelve un "recibo" (UpdateResult, DeleteResult).
#    El recibo dice QUÉ PASÓ DE VERDAD. Si no lo devolvemos, quien llama no tiene
#    cómo saber si se guardó (esa es la pregunta del día).
#
# 🧾 Los recibos:
#    UpdateResult.matched_count  → cuántos documentos cumplieron el filtro (¿lo encontró?)
#    UpdateResult.modified_count → cuántos cambiaron de verdad (¿cambió algo?)
#    DeleteResult.deleted_count  → cuántos se borraron
#
# 🆔 ObjectId(texto): convierte el id que llega como texto al tipo real de MongoDB.
#    Si el texto no tiene forma de id ("no-es-un-id") lanza InvalidId ANTES de
#    hablar con la base. Por eso las pruebas de "id mal formado" esperan InvalidId.
#
# ✅ RESUELTO (2 dic 2026): las 5 pruebas de test_v1_crud.py pasan contra MongoDB real.
from bson import ObjectId


class StockTasks:
    def __init__(self, collection):
        self.collection = collection
        # 📝 Recibe la colección desde afuera (inyección, como en el Encuentro 3):
        #    en las pruebas llega una colección de una base aislada test_<uuid>.

    def set_stock(self, product_id, existencias):
        # ejemplo resuelto: fija las existencias y devuelve el UpdateResult
        return self.collection.update_one({"_id": ObjectId(product_id)}, {"$set": {"existencias": existencias}})
        # 📝 $set = "pon este valor" (reemplaza: 10 → 7).

    def restock(self, product_id, cantidad):
        # TODO: suma `cantidad` a las existencias con $inc (no con $set) y devuelve el UpdateResult
        # ✅ RESUELTO
        # 📝 $inc = "súmale esta cantidad" (10 + 5 = 15). La SUMA la hace MongoDB.
        #    ¿Por qué no leer, sumar en Python y guardar con $set?
        #    Porque si dos personas reabastecen al mismo tiempo, las dos leen 10,
        #    las dos guardan 15 y se pierde un reabastecimiento. Con $inc la base
        #    suma una y luego la otra: 10 → 15 → 20. ✅
        return self.collection.update_one(
            {"_id": ObjectId(product_id)},   # filtro: ¿a QUIÉN? (InvalidId si el texto no sirve)
            {"$inc": {"existencias": cantidad}},  # cambio: ¿QUÉ le hago?
        )
        # 📝 Resultados posibles:
        #    id que existe     → matched 1 · modified 1
        #    id que no existe  → matched 0 · modified 0   (¡sin error! hay que leer el recibo)
        #    id mal formado    → InvalidId (no llega a la base)

    def delete(self, product_id):
        # TODO: borra el producto con ese _id (ObjectId) y devuelve el DeleteResult
        # ✅ RESUELTO
        return self.collection.delete_one({"_id": ObjectId(product_id)})
        # 📝 Primera vez → deleted_count 1 · segunda vez → deleted_count 0
        #    (ya no existe; borrar algo que no está NO da error, el recibo lo dice).

# ❓ PREGUNTAS DE REPASO
# 1. ¿Qué diferencia hay entre $set y $inc? ¿Cuál usarías para "llegaron 5 cajas"?
# 2. Un update con un id que no existe, ¿lanza error? ¿Cómo te enteras?
# 3. ¿Por qué ObjectId("no-es-un-id") falla antes de llegar a MongoDB?
#
# ✅ RESPUESTAS
# 1. $set reemplaza el valor; $inc lo suma. "Llegaron 5 cajas" es $inc (sumar 5),
#    porque no sabes ni te importa cuántas había: la base hace la suma.
# 2. No lanza error. Te enteras leyendo el recibo: matched_count == 0.
# 3. Porque ObjectId() solo acepta 24 caracteres hexadecimales (o 12 bytes);
#    la conversión ocurre en Python antes de enviar el filtro.
