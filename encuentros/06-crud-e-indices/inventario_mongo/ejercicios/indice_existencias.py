"""V3 · explain() de existencias <= 3 sin índice y con índice, con 5.000 y con 20 productos.
Aquí no hay código por completar: ejecuta, lee la salida y decide en tu README si el índice se justifica."""
import _path  # noqa: F401
from connection import get_db
from seed_data import build_products

db = get_db()
FILTER = {"existencias": {"$lte": 3}}


def plan_summary(collection):
    plan = collection.find(FILTER).explain()
    stage = plan["queryPlanner"]["winningPlan"]
    while "inputStage" in stage:
        stage = stage["inputStage"]
    stats = plan["executionStats"]
    return stage["stage"], stats["totalDocsExamined"], stats["nReturned"]


for n in (5000, 20):
    products = db[f"idx_stock_{n}"]
    products.drop()
    products.insert_many(build_products(n))
    print(f"--- {n} productos, filtro {FILTER}")
    stage, examined, returned = plan_summary(products)
    print(f"sin índice: plan={stage} totalDocsExamined={examined} devueltos={returned}")
    products.create_index("existencias")
    stage, examined, returned = plan_summary(products)
    print(f"con índice: plan={stage} totalDocsExamined={examined} devueltos={returned}")
    products.drop()
