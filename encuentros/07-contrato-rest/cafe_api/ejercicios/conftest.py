"""Fixtures: una base test_<uuid> por prueba (sin MONGO_URI o sin servidor, la prueba sale skipped con su motivo)
y `api`, el cliente HTTP de la API real sobre esa base. Cada prueba lee `db` para comparar con el estado persistido."""
import pytest

import support


@pytest.fixture
def db():
    yield from support.isolated_database()


@pytest.fixture
def api(db):
    client = support.http_client(db)
    yield client
    support.clear_overrides()
