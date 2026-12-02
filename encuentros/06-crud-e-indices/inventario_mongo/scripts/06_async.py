"""PyMongo Async (AsyncMongoClient): la API oficial que reemplaza a Motor."""
# 📝 MIS NOTAS (Encuentro 6 · Apartado 4: driver asíncrono · 2 dic 2026)
#
# 🎯 La misma operación, pero ASÍNCRONA: con async/await el programa puede atender
#    otras cosas mientras espera la respuesta de MongoDB (útil en una API con muchos
#    usuarios a la vez). AsyncMongoClient es el oficial; Motor (el viejo) está deprecado.
#    Las reglas son las mismas: el recibo trae matched_count y modified_count.
# ✅ Salida: matched_count = 1 · modified_count = 1
#           leído: {'sku': 'CAFE-500', 'existencias': 7}
import asyncio

import _path  # noqa: F401
from pymongo import AsyncMongoClient

from connection import db_name, get_uri


async def main():
    client = AsyncMongoClient(get_uri(), serverSelectionTimeoutMS=3000)
    async_products = client[db_name()]["async_products"]
    await async_products.delete_many({})
    creado = await async_products.insert_one({"sku": "CAFE-500", "existencias": 10})
    resultado = await async_products.update_one({"_id": creado.inserted_id}, {"$set": {"existencias": 7}})
    print("matched_count =", resultado.matched_count, "· modified_count =", resultado.modified_count)
    print("leído:", await async_products.find_one({"sku": "CAFE-500"}, {"_id": 0}))
    await async_products.drop()
    await client.close()


asyncio.run(main())
