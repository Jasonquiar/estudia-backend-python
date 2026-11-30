"""El mismo contrato probado contra los dos repositorios.
Los casos de MongoDB se saltan, con su motivo, si falta MONGO_URI o si la URI no conecta.
Con MONGO_REQUIRED=1 un MongoDB inaccesible es un fallo (modo de integración)."""
import os

import pytest
from pymongo import MongoClient
from pymongo.errors import PyMongoError

from repositorio import InMemoryProductRepository, MongoProductRepository


def mongo_collection():
    """Devuelve la colección de prueba o salta el caso con el bloqueo explícito."""
    uri = os.environ.get("MONGO_URI")
    if not uri:
        pytest.skip("sin MONGO_URI: no se probó MongoDB")
    client = MongoClient(uri, serverSelectionTimeoutMS=1000)
    try:
        client.admin.command("ping")
    except PyMongoError as exc:
        message = f"MONGO_URI no conecta ({type(exc).__name__}): no se probó MongoDB"
        if os.environ.get("MONGO_REQUIRED") == "1":
            pytest.fail(message)
        pytest.skip(message)
    collection = client["contract_dev"]["products"]
    collection.delete_many({})
    return collection


@pytest.fixture(params=["memory", "mongo"])
def repo(request):
    if request.param == "memory":
        yield InMemoryProductRepository()
        return
    collection = mongo_collection()
    yield MongoProductRepository(collection)
    collection.delete_many({})


def test_saved_product_can_be_read_by_id(repo):
    product_id = repo.add({"sku": "panela-1kg", "nombre": "Panela de Barbosa 1 kg", "existencias": 2})
    assert repo.get(product_id)["sku"] == "panela-1kg"


def test_low_stock_lists_only_products_at_or_below_the_limit(repo):
    repo.add({"sku": "a", "nombre": "A", "existencias": 2})
    repo.add({"sku": "b", "nombre": "B", "existencias": 30})
    assert repo.low_stock(3) == [{"sku": "a", "existencias": 2}]
