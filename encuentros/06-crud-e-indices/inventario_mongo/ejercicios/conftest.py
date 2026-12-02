"""Fixtures de los ejercicios: la misma base aislada test_<uuid> de tests/conftest.py.
Sin MONGO_URI (o si el servidor no responde) las pruebas salen skipped con su motivo."""
import os
import uuid

import pytest
from pymongo.errors import PyMongoError

from connection import check_name, new_client


@pytest.fixture
def isolated_db():
    client = new_client(os.environ.get("MONGO_URI"))
    try:
        client.admin.command("ping")
    except PyMongoError as exc:
        client.close()
        pytest.skip(f"MongoDB no responde en MONGO_URI ({type(exc).__name__}): la prueba no se ejecuta")
    name = check_name(f"test_{uuid.uuid4().hex[:12]}")
    try:
        yield client[name]
    finally:
        client.drop_database(name)
        client.close()
