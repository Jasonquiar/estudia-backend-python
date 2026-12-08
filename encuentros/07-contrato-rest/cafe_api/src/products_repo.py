"""Colección products = la carta de hoy. Mismo sku único y mismo $inc del encuentro anterior;
`cups_available` (antes `existencias`) son las tazas disponibles hoy y `reservable` dice si la preparación se puede reservar."""

# 📝 MIS NOTAS (Encuentro 7 · 7 dic 2026)
#
# 🎯 El repositorio de la carta: el ÚNICO que habla con la colección products.
#    Es el inventario del Encuentro 6 con otro nombre: existencias → cups_available.
#
# 📋 Métodos:
#    list_all()           → toda la carta, ordenada por precio (por eso PRENSA, $5.000, sale primero)
#    find_by_sku(sku)     → una preparación o None
#    reserve(sku, cups)   → descuenta tazas (🫵 V3)
#    release(sku, cups)   → devuelve tazas (al cancelar o al bajar tazas en un PATCH)
from pymongo import ASCENDING

LIST_FIELDS = {"_id": 0}
# 📝 Proyección: "no me traigas el _id". La carta se identifica por sku, y el ObjectId no se puede enviar como JSON.


class ProductsRepo:
    def __init__(self, collection):
        self.collection = collection

    def ensure_indexes(self):
        # regla de negocio en la base: dos preparaciones no comparten sku
        self.collection.create_index([("sku", ASCENDING)], unique=True, name="sku_unique")

    def list_all(self):
        return list(self.collection.find({}, LIST_FIELDS).sort("price", ASCENDING))

    def find_by_sku(self, sku):
        return self.collection.find_one({"sku": sku}, LIST_FIELDS)

    def reserve(self, sku, cups):
        """Descuenta tazas solo si la preparación se reserva y quedan suficientes. Devuelve True si descontó.
        El filtro y el $inc van en una sola operación: dos pedidos a la vez no pueden pasarse de las existencias."""
        # TODO (V3): agrega al filtro "reservable": True y "cups_available": {"$gte": cups};
        #            devuelve True solo si matched_count == 1
        result = self.collection.update_one(
            {"sku": sku, "reservable": True, "cups_available": {"$gte": cups}},
            {"$inc": {"cups_available": -cups}},
        )
        return result.matched_count == 1
        # 📝 ⚠️ HOY está roto a propósito: descuenta SIEMPRE y dice True siempre.
        #    Lo comprobé: reservar 1 PRENSA da 201 y deja sus tazas en -1. 😱
        #
        # 📝 🫵 Pista V3 (la idea, no el código):
        #    - El FILTRO (primer diccionario de update_one) es la pregunta "¿a quién le aplico el cambio?".
        #      Si agregas condiciones ("que se pueda reservar" y "que queden al menos cups"), un pedido que
        #      no las cumple no encuentra a nadie → no descuenta nada.
        #    - $gte = "greater than or equal" (>=).
        #    - El "recibo" de update_one (Encuentro 6) trae matched_count: 1 si encontró, 0 si no.
        #    ⚛️ ¿Por qué todo en UNA operación y no "leer, comparar en Python y luego descontar"?
        #       Porque entre leer y descontar otro pedido podría llevarse la última taza.

    def release(self, sku, cups):
        """Devuelve tazas a la carta: el mismo $inc, con signo positivo."""
        return self.collection.update_one({"sku": sku}, {"$inc": {"cups_available": cups}})
        # 📝 El mismo $inc con signo positivo: +cups.


# ❓ PREGUNTAS DE REPASO (responde sin mirar arriba)
# 1. Con 1 taza de KYOTO y dos pedidos de 1 taza al mismo tiempo, ¿qué evita que ambos la descuenten?
# 2. ¿Qué devuelve matched_count si el sku existe pero no quedan tazas suficientes (con el filtro completo)?
