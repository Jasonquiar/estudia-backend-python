"""V2 · ¿quedó guardado de verdad? Se comprueba con un cliente nuevo, no con el mismo objeto."""
# 📝 MIS NOTAS (Encuentro 6 · Vuelta 2: persistencia · 2 dic 2026)
#
# 🎯 Idea central:
#    Leer con el MISMO objeto que escribió no prueba que se guardó: podría estar
#    devolviendo algo que tiene en memoria (como 01_guardado_en_lista.py, que
#    decía "3 productos guardados" y en la base había 0).
#    La prueba honesta: abrir OTRA conexión (cliente nuevo) y leer desde ahí.
#
# 🏪 Analogía: no basta con que el cajero diga "ya lo anoté". Le pides a OTRA
#    persona que abra el libro de inventario y lea qué dice.
#
# ✅ RESUELTO (2 dic 2026): pasa, y pasa dos veces seguidas (cada corrida usa una
#    base test_<uuid> nueva que se borra al final: no depende de la anterior).
import os

import pytest

from connection import new_client
from inventory_tasks import StockTasks

pytestmark = pytest.mark.skipif(
    not os.environ.get("MONGO_URI"),
    reason="MONGO_URI no está definida: sin MongoDB, las pruebas de integración no se ejecutan",
)


def test_restock_persists_for_a_new_client(isolated_db):
    tasks = StockTasks(isolated_db["products"])
    # TODO 1: crea un producto con 10 existencias (insert_one) y guarda su _id
    # ✅ (Arrange) se crea directo con insert_one, sin pasar por StockTasks.
    product_id = tasks.collection.insert_one(
        {"sku": "CAFE-500", "nombre": "Café de Fredonia 500 g", "existencias": 10}
    ).inserted_id

    # TODO 2: haz restock de 5 con tasks.restock y comprueba matched_count y modified_count
    # ✅ (Act + primer Assert) el recibo dice: lo encontró (1) y lo cambió (1).
    result = tasks.restock(str(product_id), 5)
    assert (result.matched_count, result.modified_count) == (1, 1)

    # TODO 3: abre un cliente nuevo con new_client(os.environ["MONGO_URI"]) y lee el producto de isolated_db.name
    # TODO 5: cierra el cliente nuevo (try/finally)
    # ✅ Otra conexión, que no comparte nada con `tasks`. El try/finally garantiza
    #    que se cierre aunque la lectura falle (no dejar conexiones abiertas).
    other_client = new_client(os.environ["MONGO_URI"])
    try:
        stored = other_client[isolated_db.name]["products"].find_one({"_id": product_id})
    finally:
        other_client.close()

    # TODO 4: assert de que las existencias leídas son 15
    # ✅ (Assert final) 10 + 5 = 15, leído por alguien que no escribió.
    assert stored is not None
    assert stored["existencias"] == 15
