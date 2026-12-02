"""Arma N productos a partir de una lista base pequeña (generada con un modelo local y revisada a mano)."""
import json
import random
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent / "data" / "base_products.json"


def build_products(n, seed=2026):
    rng = random.Random(seed)
    base = json.loads(BASE.read_text(encoding="utf-8"))
    products = []
    for k in range(n):
        item = rng.choice(base)
        products.append({
            "sku": f"SKU-{k + 1:05d}",
            "nombre": item["nombre"],
            "categoria": item["categoria"],
            "precio": item["precio"] + rng.choice((0, 0, 100, 200, 500)),
            "existencias": rng.randint(0, 120),
            "proveedor": f"prov-{rng.randint(1, 12):02d}",
        })
    return products
