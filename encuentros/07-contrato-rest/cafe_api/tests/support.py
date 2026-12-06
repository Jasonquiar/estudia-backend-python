"""Lo común de las pruebas: una base test_<uuid> propia, la carta de hoy sembrada y un cliente HTTP que usa esa base."""
import os
import uuid

import pytest
from fastapi.testclient import TestClient

from connection import check_name, new_client
from main import app, get_service
from products_repo import ProductsRepo
from reservations_repo import ReservationsRepo
from seed import seed_menu
from service import ReservationService


def isolated_database():
    """Generador: crea test_<uuid>, la entrega y la borra al final. Sin servidor, la prueba se omite con su motivo."""
    from pymongo.errors import PyMongoError

    if not os.environ.get("MONGO_URI"):
        pytest.skip("MONGO_URI no está definida: sin MongoDB, las pruebas de integración no se ejecutan")
    client = new_client(os.environ["MONGO_URI"])
    try:
        client.admin.command("ping")
    except PyMongoError as exc:
        client.close()
        pytest.skip(f"MongoDB no responde en MONGO_URI ({type(exc).__name__}): las pruebas de integración no se ejecutan")
    name = check_name(f"test_{uuid.uuid4().hex[:12]}")
    try:
        yield client[name]
    finally:
        client.drop_database(name)
        client.close()


def http_client(db):
    """TestClient con get_service reemplazado: la API real, pero sobre la base de prueba."""
    seed_menu(db["products"])
    service = ReservationService(ProductsRepo(db["products"]), ReservationsRepo(db["reservations"]))
    app.dependency_overrides[get_service] = lambda: service
    # raise_server_exceptions=False: un fallo del servidor llega como 500, no como excepción dentro de la prueba
    client = TestClient(app, raise_server_exceptions=False)
    return client


def clear_overrides():
    app.dependency_overrides.clear()
