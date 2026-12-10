"""Siembra la carta de hoy, los usuarios de práctica y unas reservas de ejemplo en la base MONGO_DB (por defecto cafe_dev).
  SEED_PASSWORD=… python src/seed.py                 la carta y 6 reservas de ejemplo (las existencias ya descuentan esas tazas)
  python src/seed.py --solo-carta    solo la carta, con las tazas de hoy completas (20 + 15 + 15 = 50)
La clave de los usuarios no está en el repositorio: la define quien siembra (SEED_PASSWORD, en tu .env).
Borra y vuelve a crear products, reservations y users: solo se puede correr en una base _dev."""
# 📝 Resumen: siembra carta + 8 usuarios (clave = SEED_PASSWORD del .env) + 6 reservas con owner. BORRA lo anterior.
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

from auth import register_user
from connection import get_db
from products_repo import ProductsRepo
from users_repo import UsersRepo

USERS = json.loads((Path(__file__).parent.parent / "data" / "seed_users.json").read_text(encoding="utf-8"))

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
    products_collection.insert_many([dict(item) for item in MENU])


def seed_reservations(db):
    owners = {u["name"]: u["email"] for u in USERS}  # cada reserva de ejemplo es de un usuario
    docs = [{**item, "owner": owners.get(item["name"])} for item in EXAMPLE_RESERVATIONS]
    db["reservations"].drop()
    db["reservations"].insert_many(docs)
    for item in EXAMPLE_RESERVATIONS:
        db["products"].update_one({"sku": item["sku"]}, {"$inc": {"cups_available": -item["cups"]}})


def seed_users(db, password):
    """Usuarios de práctica: se guarda el hash de la clave, nunca la clave."""
    db["users"].drop()
    repo = UsersRepo(db["users"])
    repo.ensure_indexes()
    for user in USERS:
        register_user(repo, user["email"], password, user["role"])


def seed(db, password):
    seed_menu(db["products"])
    seed_users(db, password)
    seed_reservations(db)


def main():
    load_dotenv()
    password = os.environ.get("SEED_PASSWORD")
    if not password:
        sys.exit("Define SEED_PASSWORD (en tu .env o en el comando) con la clave de práctica que te dio el profesor")
    db = get_db()
    if "--solo-carta" in sys.argv:
        seed_menu(db["products"])
        db["reservations"].drop()
    else:
        seed(db, password)
    print(f"Base {db.name}: {db['products'].count_documents({})} preparaciones, {db['users'].count_documents({})} usuarios "
          f"y {db['reservations'].count_documents({})} reservas")


if __name__ == "__main__":
    main()
