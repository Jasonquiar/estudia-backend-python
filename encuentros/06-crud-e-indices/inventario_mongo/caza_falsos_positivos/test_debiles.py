"""Cuatro pruebas que pasan sin probar nada. ¿Por qué pasan aunque el repositorio esté roto?"""
import os

import pytest

COFFEE = {"sku": "CAFE-500", "nombre": "Café de Fredonia 500 g", "existencias": 10}

pytestmark = pytest.mark.skipif(not os.environ.get("MONGO_URI"), reason="MONGO_URI no está definida")


def test_a_create_adds_a_product(shared_repo):
    created = []
    created.append(shared_repo.create(COFFEE))
    assert len(created) == 1


def test_b_set_stock_updates(shared_repo):
    product_id = str(shared_repo.collection.insert_one(dict(COFFEE)).inserted_id)
    result = shared_repo.set_stock(product_id, 7)
    assert result.modified_count == 1


def test_c_product_is_in_the_database(shared_repo):
    shared_repo.create(COFFEE)
    assert shared_repo.collection.count_documents({"sku": "CAFE-500"}) >= 1


def test_d_malformed_id_fails(shared_repo):
    with pytest.raises(Exception):
        shared_repo.get("abc123")
