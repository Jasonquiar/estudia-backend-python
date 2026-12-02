import os
import sys
import uuid
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from broken_repo import BrokenRepository  # noqa: E402
from connection import check_name, new_client  # noqa: E402
from products_repo import ProductRepository  # noqa: E402
from pymongo.errors import PyMongoError  # noqa: E402

pytestmark = pytest.mark.skipif(not os.environ.get("MONGO_URI"), reason="MONGO_URI no está definida")


def _repository_class():
    return BrokenRepository if os.environ.get("REPO_VARIANT") == "broken" else ProductRepository


def _connect():
    client = new_client(os.environ.get("MONGO_URI"))
    try:
        client.admin.command("ping")
    except PyMongoError as exc:
        client.close()
        pytest.skip(f"MongoDB no responde en MONGO_URI ({type(exc).__name__})")
    return client


@pytest.fixture
def shared_repo():
    """Una base compartida entre corridas (la elige cazar.sh con CAZA_DB = test_<uuid>): nada se limpia entre ellas."""
    name = os.environ.get("CAZA_DB")
    if not name:
        pytest.skip("CAZA_DB no está definida: usa cazar.sh")
    client = _connect()
    try:
        yield _repository_class()(client[check_name(name)]["products"])
    finally:
        client.close()


@pytest.fixture
def isolated_db():
    client = _connect()
    name = check_name(f"test_{uuid.uuid4().hex[:12]}")
    try:
        yield client[name]
    finally:
        client.drop_database(name)
        client.close()


@pytest.fixture
def repo(isolated_db):
    repository = _repository_class()(isolated_db["products"])
    repository.ensure_indexes()
    return repository
