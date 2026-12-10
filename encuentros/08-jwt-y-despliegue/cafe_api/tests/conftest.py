# 📝 Resumen: las pruebas completas · python -m pytest → 42 passed. Sin MONGO_URI salen skipped (no cuentan).
import os
import secrets
import uuid

import pytest
from fastapi.testclient import TestClient
from pymongo.errors import PyMongoError

# claves de prueba generadas en el momento: no hay ninguna escrita en el repositorio
os.environ["JWT_SECRET"] = secrets.token_hex(32)
os.environ["JWT_EXPIRE_MINUTES"] = "30"
TEST_PASSWORD = secrets.token_urlsafe(12)

from connection import check_name, new_client  # noqa: E402
from main import app, get_service, get_users  # noqa: E402
from products_repo import ProductsRepo  # noqa: E402
from reservations_repo import ReservationsRepo  # noqa: E402
from seed import seed  # noqa: E402
from service import ReservationService  # noqa: E402
from users_repo import UsersRepo  # noqa: E402

MONGO_URI = os.environ.get("MONGO_URI")


@pytest.fixture
def isolated_db():
    """Una base que existe solo para esta prueba: test_<uuid>, que se borra al final.
    Si el servidor no responde, la prueba se omite con su motivo."""
    if not MONGO_URI:
        pytest.skip("MONGO_URI no está definida: sin MongoDB, las pruebas de integración no se ejecutan")
    client = new_client(MONGO_URI)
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


@pytest.fixture
def db(isolated_db):
    seed(isolated_db, TEST_PASSWORD)
    return isolated_db


@pytest.fixture
def client(db):
    service = ReservationService(ProductsRepo(db["products"]), ReservationsRepo(db["reservations"]))
    app.dependency_overrides[get_service] = lambda: service
    app.dependency_overrides[get_users] = lambda: UsersRepo(db["users"])
    yield TestClient(app, raise_server_exceptions=False)
    app.dependency_overrides.clear()


@pytest.fixture
def stock(db):
    """Existencias de hoy por sku, leídas de la base (no de la respuesta de la API)."""
    return lambda sku: ProductsRepo(db["products"]).find_by_sku(sku)["cups_available"]


def login(client, email, password=None):
    r = client.post("/token", data={"username": email, "password": password or TEST_PASSWORD})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture
def barista(client):
    return login(client, "juandavid.garcia@cafeladera.co")


@pytest.fixture
def sofia(client):
    return login(client, "sofia.gomez@gmail.com")  # dueño de la primera reserva sembrada


@pytest.fixture
def andres(client):
    return login(client, "andres.restrepo@hotmail.com")
