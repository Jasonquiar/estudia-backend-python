"""Fixtures de los ejercicios: la API real sobre una base test_<uuid> que se borra al final.
Sin MONGO_URI o sin servidor, las pruebas salen skipped con su motivo. Las claves se generan en cada corrida."""
# 📝 Resumen: cada prueba siembra una base test_<uuid> con claves inventadas; act_as se hace pasar por alguien (V3).
import os
import secrets
import uuid

import pytest
from fastapi.testclient import TestClient
from pymongo.errors import PyMongoError

os.environ["JWT_SECRET"] = secrets.token_hex(32)
os.environ["JWT_EXPIRE_MINUTES"] = "30"
os.environ.pop("ALLOWED_ORIGINS", None)

from connection import check_name, new_client  # noqa: E402
from main import app, current_user, get_service, get_users  # noqa: E402
from products_repo import ProductsRepo  # noqa: E402
from reservations_repo import ReservationsRepo  # noqa: E402
from seed import seed  # noqa: E402
from service import ReservationService  # noqa: E402
from users_repo import UsersRepo  # noqa: E402


@pytest.fixture(scope="session")
def password():
    """La clave de los usuarios de práctica de esta corrida."""
    return secrets.token_urlsafe(12)


@pytest.fixture
def db(password):
    if not os.environ.get("MONGO_URI"):
        pytest.skip("MONGO_URI no está definida: sin MongoDB, esta prueba no se ejecuta")
    client = new_client(os.environ["MONGO_URI"])
    try:
        client.admin.command("ping")
    except PyMongoError as exc:
        client.close()
        pytest.skip(f"MongoDB no responde en MONGO_URI ({type(exc).__name__}): esta prueba no se ejecuta")
    name = check_name(f"test_{uuid.uuid4().hex[:12]}")
    seed(client[name], password)
    try:
        yield client[name]
    finally:
        client.drop_database(name)
        client.close()


@pytest.fixture
def client(db):
    service = ReservationService(ProductsRepo(db["products"]), ReservationsRepo(db["reservations"]))
    app.dependency_overrides[get_service] = lambda: service
    app.dependency_overrides[get_users] = lambda: UsersRepo(db["users"])
    yield TestClient(app, raise_server_exceptions=False)
    app.dependency_overrides.clear()


@pytest.fixture
def stock(db):
    return lambda sku: ProductsRepo(db["products"]).find_by_sku(sku)["cups_available"]


@pytest.fixture
def act_as(client):
    """Hace que la API trate la petición como de esa persona, sin pasar por el token (aísla la regla de permisos)."""
    def _act_as(email, role):
        app.dependency_overrides[current_user] = lambda: {"email": email, "role": role}
    return _act_as
