"""explain() con 5.000 y con 20 productos: COLLSCAN contra IXSCAN, sin prometer mejora universal."""
import time

import _path  # noqa: F401
from connection import get_db
from seed_data import build_products

db = get_db()


def resumen(collection, sku):
    plan = collection.find({"sku": sku}).explain()
    stats = plan["executionStats"]
    stage = plan["queryPlanner"]["winningPlan"]
    while "inputStage" in stage:
        stage = stage["inputStage"]
    return stage["stage"], stats["totalDocsExamined"], stats["executionTimeMillis"]


def milisegundos_por_100_busquedas(collection, sku):
    inicio = time.perf_counter()
    for _ in range(100):
        collection.find_one({"sku": sku})
    return round((time.perf_counter() - inicio) * 1000)


for n in (5000, 20):
    products = db[f"explain_{n}"]
    products.drop()
    products.insert_many(build_products(n))
    objetivo = f"SKU-{n - 5:05d}"  # casi al final de la colección
    print(f"--- {n} productos, buscando {objetivo}")
    print("sin índice :", resumen(products, objetivo), "· 100 búsquedas:", milisegundos_por_100_busquedas(products, objetivo), "ms")
    products.create_index("sku")
    print("con índice :", resumen(products, objetivo), "· 100 búsquedas:", milisegundos_por_100_busquedas(products, objetivo), "ms")
    products.drop()
