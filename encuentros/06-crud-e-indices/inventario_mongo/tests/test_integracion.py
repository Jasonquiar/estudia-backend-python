"""Pruebas de integración: necesitan un MongoDB real. Sin MONGO_URI salen como omitidas (skipped), no como pasadas."""
import os

import pytest
from bson import ObjectId
from bson.errors import InvalidId
from pymongo.errors import DuplicateKeyError

from connection import new_client
from products_repo import ProductRepository

pytestmark = pytest.mark.skipif(
    not os.environ.get("MONGO_URI"),
    reason="MONGO_URI no está definida: sin MongoDB, las pruebas de integración no se ejecutan",
)

COFFEE = {"sku": "CAFE-500", "nombre": "Café de Fredonia 500 g", "existencias": 10}


def test_create_persists_for_a_new_client(repo, isolated_db):
    created = repo.create(COFFEE)
    other_client = new_client(os.environ["MONGO_URI"])  # otra conexión: no comparte nada con repo
    try:
        stored = other_client[isolated_db.name]["products"].find_one({"_id": created.inserted_id})
    finally:
        other_client.close()
    assert stored is not None
    assert stored["sku"] == "CAFE-500"
    assert stored["existencias"] == 10


def test_set_stock_reports_matched_and_modified(repo):
    product_id = str(repo.create(COFFEE).inserted_id)
    first = repo.set_stock(product_id, 7)
    assert (first.matched_count, first.modified_count) == (1, 1)
    again = repo.set_stock(product_id, 7)
    assert (again.matched_count, again.modified_count) == (1, 0)
    assert repo.get(product_id)["existencias"] == 7


def test_set_stock_with_unknown_id_matches_nothing(repo):
    result = repo.set_stock(str(ObjectId()), 7)
    assert result.matched_count == 0


def test_delete_reports_deleted_count_and_removes(repo):
    product_id = str(repo.create(COFFEE).inserted_id)
    assert repo.delete(product_id).deleted_count == 1
    assert repo.get(product_id) is None
    assert repo.delete(product_id).deleted_count == 0


def test_unknown_id_is_none_and_malformed_id_raises(repo):
    assert repo.get(str(ObjectId())) is None
    with pytest.raises(InvalidId):
        repo.get("abc123")


def test_unique_sku_is_enforced_by_the_database(repo):
    repo.create(COFFEE)
    with pytest.raises(DuplicateKeyError):
        repo.create({**COFFEE, "nombre": "Otro café"})


def test_database_starts_empty_every_time(isolated_db):
    assert ProductRepository(isolated_db["products"]).collection.count_documents({}) == 0
