"""El servidor del gancho: guarda lo que le llegue. Sin validación y sin reglas: la regla de las 2 tazas
solo existía en la página. Se ejecuta desde la carpeta cafe_api:  uvicorn servidor_ingenuo:app --app-dir gancho --port 8000"""
# 📝 MIS NOTAS (Encuentro 7 · El gancho · 7 dic 2026)
#
# 🎯 Idea central:
#    🎣 El "antes": una API que guarda TODO lo que le llega. No valida la forma (no hay Pydantic)
#    ni revisa reglas (no hay servicio). La regla de 2 tazas solo existía en la página.
#
# ▶️ Terminal 1:  uvicorn servidor_ingenuo:app --app-dir gancho --port 8000
#    Terminal 2:  bash gancho/pedido_3_tazas.sh          → 201 · {"saved":true,"cups":3}
#    Y hasta basura:  curl -s -X POST localhost:8000/reservations -H "Content-Type: application/json" \
#                       -d '{"cups": "muchas", "hola": 1}'  → 201 · {"saved":true,"cups":"muchas"}
#    curl -s localhost:8000/reservations → [{"name":"Camila Rojas","cups":3},{"name":null,"cups":"muchas"}]
#
# ⚠️ Escribe en tu base cafe_dev: después corre  python src/seed.py --solo-carta  para dejarla limpia.
#    Y apágalo (Ctrl+C) antes de levantar la API real: las dos usan el puerto 8000.
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
# 📝 Agrega src/ a donde Python busca los import, para reusar connection.py.
#    Por eso los import de abajo terminan con un comentario noqa (regla E402): le dicen a Ruff
#    "sé que este import no está al inicio del archivo, es a propósito".

from fastapi import FastAPI, Request  # noqa: E402

from connection import get_db  # noqa: E402

app = FastAPI(title="Servidor ingenuo")
db = get_db()


@app.post("/reservations", status_code=201)
async def create_reservation(request: Request):
    body = await request.json()
    db["reservations"].insert_one(dict(body))
    # 📝 ⚠️ El problema entero está en estas dos líneas: lee el JSON tal cual y lo guarda tal cual.
    #    Nadie pregunta si cups es un número, si es <= 2 o si el sku existe.
    #    🆚 La API real recibe "data: ReservationIn" (Pydantic) y llama al servicio con las reglas.
    return {"saved": True, "cups": body.get("cups")}


@app.get("/reservations")
def list_reservations():
    return [{"name": r.get("name"), "cups": r.get("cups")} for r in db["reservations"].find()]

# ❓ PREGUNTAS DE REPASO (responde sin mirar arriba)
# 1. ¿Por qué no basta con que la página del café impida pedir 3 tazas?
# 2. ¿Qué dos cosas le faltan a este servidor? (Pista: una para la FORMA del dato y otra para las REGLAS.)
# 3. ¿Qué código debería devolver la API para "cups": "muchas"? ¿Y para "cups": 3?
