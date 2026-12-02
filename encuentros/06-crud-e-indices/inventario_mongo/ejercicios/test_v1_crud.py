"""V1 · pruebas de restock y delete contra MongoDB real. Sin MONGO_URI salen skipped, no passed."""
import os

import pytest
from bson import ObjectId
from bson.errors import InvalidId

from inventory_tasks import StockTasks

pytestmark = pytest.mark.skipif(
    not os.environ.get("MONGO_URI"),
    reason="MONGO_URI no está definida: sin MongoDB, las pruebas de integración no se ejecutan",
)

COFFEE = {"sku": "CAFE-500", "nombre": "Café de Fredonia 500 g", "existencias": 10}


@pytest.fixture
def tasks(isolated_db):
    return StockTasks(isolated_db["products"])


def new_id(tasks):
    return str(tasks.collection.insert_one(dict(COFFEE)).inserted_id)


def test_restock_adds_and_reports(tasks):
    product_id = new_id(tasks)
    result = tasks.restock(product_id, 5)
    assert (result.matched_count, result.modified_count) == (1, 1)
    assert tasks.collection.find_one({"_id": ObjectId(product_id)})["existencias"] == 15


def test_restock_unknown_id_matches_nothing(tasks):
    result = tasks.restock(str(ObjectId()), 5)
    assert (result.matched_count, result.modified_count) == (0, 0)


def test_delete_once_then_nothing(tasks):
    product_id = new_id(tasks)
    assert tasks.delete(product_id).deleted_count == 1
    assert tasks.delete(product_id).deleted_count == 0


def test_restock_malformed_id_raises(tasks):
    with pytest.raises(InvalidId):
        tasks.restock("no-es-un-id", 5)


def test_delete_malformed_id_raises(tasks):
    with pytest.raises(InvalidId):
        tasks.delete("no-es-un-id")
