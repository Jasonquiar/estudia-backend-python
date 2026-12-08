"""Siembra la carta de hoy y unas reservas de ejemplo en la base MONGO_DB (por defecto cafe_dev).
  python src/seed.py                 la carta y 6 reservas de ejemplo (las existencias ya descuentan esas tazas)
  python src/seed.py --solo-carta    solo la carta, con las tazas de hoy completas (20 + 15 + 15 = 50)
Borra y vuelve a crear products y reservations: solo se puede correr en una base _dev."""
# 📝 MIS NOTAS (Encuentro 7 · 7 dic 2026)
#
# 🎯 Siembra la carta de hoy en MongoDB. ⚠️ BORRA y vuelve a crear products y reservations.
#
# ▶️ python src/seed.py --solo-carta   → Base cafe_dev: 4 preparaciones y 0 reservas
#    python src/seed.py                → Base cafe_dev: 4 preparaciones y 6 reservas
#      (con reservas: V60 queda en 17, KYOTO en 12, SIPHON en 12)
#
# 💡 Úsalo para "volver a empezar" cuando la base quede sucia (por ejemplo, después del servidor ingenuo).
#    Las pruebas también usan seed_menu(), pero en su propia base test_<uuid>.
import sys

from connection import get_db
from products_repo import ProductsRepo
from tastings_repo import RegistrationsRepo, TastingsRepo

MENU = [
    {"sku": "V60", "name": "V60", "description": "Método de vertido manual que resalta notas florales y acidez vibrante.",
     "price": 9000, "reservable": True, "cups_available": 20},
    {"sku": "KYOTO", "name": "Kyoto drip", "description": "Goteo lento en frío, ideal para perfiles suaves y notas dulces profundas.",
     "price": 12000, "reservable": True, "cups_available": 15},
    {"sku": "SIPHON", "name": "Siphon", "description": "Preparación elegante que ofrece una extracción limpia y cuerpo equilibrado.",
     "price": 14000, "reservable": True, "cups_available": 15},
    {"sku": "PRENSA", "name": "Prensa francesa", "description": "Infusión directa en prensa que muestra la textura completa del grano.",
     "price": 5000, "reservable": False, "cups_available": 0},
]

EXAMPLE_RESERVATIONS = [
    {"name": "Sofía Gómez", "phone": "3101234567", "sku": "V60", "cups": 2},
    {"name": "Andrés Restrepo", "phone": "3009876543", "sku": "KYOTO", "cups": 1},
    {"name": "Valentina Vargas", "phone": "3155551212", "sku": "SIPHON", "cups": 2},
    {"name": "Santiago Moreno", "phone": "3001122334", "sku": "V60", "cups": 1},
    {"name": "Isabella Castro", "phone": "3108899001", "sku": "KYOTO", "cups": 2},
    {"name": "Sebastián López", "phone": "3152233445", "sku": "SIPHON", "cups": 1},
]


def seed_menu(products_collection):
    products_collection.drop()
    ProductsRepo(products_collection).ensure_indexes()
    # 📝 drop() borra la colección; luego se crea el índice único de sku (Encuentro 6) y se inserta la carta.
    products_collection.insert_many([dict(item) for item in MENU])


def seed_reservations(db):
    db["reservations"].drop()
    db["reservations"].insert_many([dict(item) for item in EXAMPLE_RESERVATIONS])
    for item in EXAMPLE_RESERVATIONS:
        db["products"].update_one({"sku": item["sku"]}, {"$inc": {"cups_available": -item["cups"]}})


# 🚀 RETO "La cata del sábado": 8 cupos a $45.000 por persona.
TASTINGS = [{"code": "SABADO", "name": "Cata del sábado", "price": 45000, "seats_available": 8}]


def seed_tastings(db):
    """Borra y vuelve a crear las catas (con todos sus cupos) y sus inscripciones."""
    db["tastings"].drop()
    db["tasting_registrations"].drop()
    TastingsRepo(db["tastings"]).ensure_indexes()
    RegistrationsRepo(db["tasting_registrations"]).ensure_indexes()
    db["tastings"].insert_many([dict(item) for item in TASTINGS])


def main():
    db = get_db()
    seed_menu(db["products"])
    db["reservations"].drop()
    seed_tastings(db)  # 🚀 RETO cata
    if "--solo-carta" not in sys.argv:
        seed_reservations(db)
    print(f"Base {db.name}: {db['products'].count_documents({})} preparaciones y {db['reservations'].count_documents({})} reservas")


if __name__ == "__main__":
    main()

# ❓ PREGUNTAS DE REPASO (responde sin mirar arriba)
# 1. ¿Por qué este script solo puede correr en una base que termina en _dev?
# 2. Con las reservas de ejemplo, ¿cuántas tazas más puede reservar Sofía Gómez (3101234567)? ¿Qué código daría si pide 1?
