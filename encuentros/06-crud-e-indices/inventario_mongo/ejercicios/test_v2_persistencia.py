"""V2 · ¿quedó guardado de verdad? Se comprueba con un cliente nuevo, no con el mismo objeto."""
import os

import pytest

from connection import new_client  # noqa: F401 (lo usas en el TODO 3)
from inventory_tasks import StockTasks

pytestmark = pytest.mark.skipif(
    not os.environ.get("MONGO_URI"),
    reason="MONGO_URI no está definida: sin MongoDB, las pruebas de integración no se ejecutan",
)


def test_restock_persists_for_a_new_client(isolated_db):
    tasks = StockTasks(isolated_db["products"])  # noqa: F841 (lo usas en el TODO 2)
    # TODO 1: crea un producto con 10 existencias (insert_one) y guarda su _id
    # TODO 2: haz restock de 5 con tasks.restock y comprueba matched_count y modified_count
    # TODO 3: abre un cliente nuevo con new_client(os.environ["MONGO_URI"]) y lee el producto de isolated_db.name
    # TODO 4: assert de que las existencias leídas son 15
    # TODO 5: cierra el cliente nuevo (try/finally)
    pytest.fail("TODO: completa la prueba")
