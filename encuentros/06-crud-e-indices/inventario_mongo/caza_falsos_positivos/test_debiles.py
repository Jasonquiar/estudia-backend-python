"""Cuatro pruebas que pasan sin probar nada. ¿Por qué pasan aunque el repositorio esté roto?"""
# 📝 MIS NOTAS (Encuentro 6 · Apartado 7: caza de falsos positivos · 2 dic 2026)
#
# 🎯 Un FALSO POSITIVO es una prueba que pasa (verde) aunque el código esté roto.
#    cazar.sh corre estas 4 pruebas con el repositorio bueno y con uno ROTO
#    (broken_repo.py: create no guarda, set_stock escribe "existencia" sin s, get con NameError).
# ✅ Mi salida: bueno → 4 passed · ROTO → 4 passed 😱 · test_fuertes con el roto → 5 failed, 2 passed
#
# 🔎 Por qué pasa cada una aunque el repositorio esté roto:
#    a) Revisa una LISTA de Python (created), no la base: create() "devolvió algo" y ya.
#    b) modified_count == 1 se cumple igual: el roto modifica OTRO campo ("existencia").
#       Nunca lee el valor real de "existencias".
#    c) count >= 1 en una base COMPARTIDA: ya había cafés de la corrida anterior.
#       El "verde" viene de datos viejos, no de este create().
#    d) pytest.raises(Exception) acepta CUALQUIER error, incluido un NameError (un typo).
#       Debería esperar InvalidId específicamente.
# 💡 Cómo son las fuertes (test_fuertes.py): base aislada test_<uuid> que empieza vacía,
#    leen con un cliente NUEVO, comparan el valor exacto y esperan la excepción exacta.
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
