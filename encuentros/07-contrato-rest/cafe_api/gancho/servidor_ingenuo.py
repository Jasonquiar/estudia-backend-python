"""El servidor del gancho: guarda lo que le llegue. Sin validación y sin reglas: la regla de las 2 tazas
solo existía en la página. Se ejecuta desde la carpeta cafe_api:  uvicorn servidor_ingenuo:app --app-dir gancho --port 8000"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from fastapi import FastAPI, Request  # noqa: E402

from connection import get_db  # noqa: E402

app = FastAPI(title="Servidor ingenuo")
db = get_db()


@app.post("/reservations", status_code=201)
async def create_reservation(request: Request):
    body = await request.json()
    db["reservations"].insert_one(dict(body))
    return {"saved": True, "cups": body.get("cups")}


@app.get("/reservations")
def list_reservations():
    return [{"name": r.get("name"), "cups": r.get("cups")} for r in db["reservations"].find()]
