import os
import uuid

import pytest
from pymongo.errors import PyMongoError

from connection import check_name, new_client
from products_repo import ProductRepository

MONGO_URI = os.environ.get("MONGO_URI")


@pytest.fixture
def isolated_db():
    """Una base que existe solo para esta prueba: test_<uuid>, que se borra al final.
    Si el servidor no responde, la prueba se omite con su motivo (no falla ni deja errores de limpieza)."""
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
def repo(isolated_db):
    repository = ProductRepository(isolated_db["products"])
    repository.ensure_indexes()
    return repository
