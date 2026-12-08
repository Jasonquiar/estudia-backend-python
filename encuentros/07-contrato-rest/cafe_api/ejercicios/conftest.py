"""Fixtures: una base test_<uuid> por prueba (sin MONGO_URI o sin servidor, la prueba sale skipped con su motivo)
y `api`, el cliente HTTP de la API real sobre esa base. Cada prueba lee `db` para comparar con el estado persistido."""
# 📝 MIS NOTAS (Encuentro 7 · 7 dic 2026)
#
# 🎯 Copia exacta de tests/conftest.py. Dos fixtures (Encuentro 3) que usan TODAS las pruebas de esta carpeta:
#    db  → una base nueva test_<uuid> para cada prueba; se borra al terminar (lo de después del yield).
#    api → un cliente HTTP que llama a la API REAL, pero apuntando a esa base de prueba.
#          Pide "db" como parámetro: por eso db siempre se crea primero.
#
# 💡 "yield from" entrega lo que entrega el generador de support.py (crear → usar → borrar).
# ⏭️ Sin MONGO_URI o sin servidor, la prueba sale SKIPPED con su motivo (no FAILED, no PASSED).
#
# ❓ ¿Cómo encuentra "import support" si support.py está en tests/? → pytest.ini: pythonpath = src tests.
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
