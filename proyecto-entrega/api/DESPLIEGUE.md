# Ficha de despliegue · Café La Ladera (API + página)

Cada pieza tiene su estado:
- **ejecutado:** lo hice y lo vi; pego la evidencia.
- **simulado:** lo imité, y digo cómo.
- **pendiente:** no lo hice todavía, y digo qué falta.

Ninguna pieza cambia de estado sin su comprobación.

| Pieza | Estado | Cómo lo comprobé |
|---|---|---|
| API con `uvicorn` y `.env` en mi máquina | **ejecutado** | 15 dic 2026 · Python 3.12 + MongoDB local · `uvicorn main:app --app-dir src --port 8000` → `/health` 200, `/docs` 200 · `git check-ignore` confirma que `.env` está ignorado |
| Pruebas con MongoDB real | **ejecutado** | `python -m pytest` → **57 passed** (42 del E8 + 15 de la entrega) · `ruff check .` → All checks passed |
| Prueba de humo en local (criterio 2) | **ejecutado** | `python scripts/smoke.py http://127.0.0.1:8000` → **8/8**: health 200 · docs 200 · carta 200 · registro 201 · token 200 · reserva 201 · otra taza 409 "Máximo 2 tazas por persona al día" · borrar 204 |
| Página local llamando a la API (CORS) | **ejecutado** | Página en `http://127.0.0.1:5500` · preflight `OPTIONS` desde `127.0.0.1:5500` y `localhost:5500` → 200 con `access-control-allow-origin` · `logic.js` + `api.js` recorrieron 200, 201, 204, 401, 403, 409 y 422 contra la API · barista → `GET /reservations` 200 (6 reservas) |
| La página vista en un navegador | **pendiente** | No hay navegador en el contenedor. Falta abrir `http://127.0.0.1:5500` en Chrome (puerto reenviado por VS Code) y recorrerla |
| MongoDB Atlas sembrado | **ejecutado** | 15 dic 2026 · cluster M0 (Free) · usuario de base propio para la entrega (readWriteAnyDatabase; nombre y clave solo en `.env` y en Vercel) · Network Access `0.0.0.0/0` activo · `env -u MONGO_URI python src/seed.py` → 4 preparaciones, 8 usuarios, 6 reservas, **contados directo en Atlas** · mis otras bases (`tienda_dev`, `sample_mflix`) intactas |
| API local leyendo Atlas + página (criterio 2 contra Atlas) | **ejecutado** | `python scripts/smoke.py http://127.0.0.1:8000 http://127.0.0.1:5500` → **10/10** (la carta tardó 1332 ms: viaje a Atlas) · el usuario `humo-…` quedó guardado en Atlas |
| API en Vercel (criterio 1) | **ejecutado** | 15 dic 2026 · <https://cata-de-cafe-api.vercel.app> · Root Directory `proyecto-entrega/api` · rama `proyecto-final` · variables `MONGO_URI`, `MONGO_DB=cafe_entrega_dev`, `JWT_SECRET` (distinto del local) y `ALLOWED_ORIGINS` en Production and Preview · `/health` 200 · `/docs` 200 |
| Página en Vercel | **ejecutado** | 15 dic 2026 · <https://cata-de-cafe.vercel.app> · Root Directory `proyecto-entrega/web` · `PUBLISHED_API` = `https://cata-de-cafe-api.vercel.app` · CORS: `allow-origin=https://cata-de-cafe.vercel.app` |
| Criterio 2 en la URL pública | **ejecutado** | `python scripts/smoke.py https://cata-de-cafe-api.vercel.app https://cata-de-cafe.vercel.app` → **10/10**: health 200 · docs 200 · carta 200 · registro 201 · token 200 · reserva 201 · otra taza 409 · borrar 204 · página 200 · CORS ✅ |
| Criterio 3: sin secretos en el repo | **ejecutado** (repetido tras el push del 15 dic) | `git ls-files -- '*.env' '.env'` no imprime nada · `git grep -n -i -E "mongodb\+srv://[^<]\|JWT_SECRET=[0-9a-f]"` no encuentra nada. Repetir después de cada push |

> ⚠️ **Mi terminal ya trae `MONGO_URI=mongodb://localhost:27017`** (viene del contenedor). `load_dotenv()` no pisa una variable que ya existe, así que en esta terminal el `.env` con Atlas **se ignora**. Para usar Atlas en local: `env -u MONGO_URI python src/seed.py` (o `unset MONGO_URI` una vez en esa terminal). En Vercel no pasa: solo existen las variables del panel.

## Variables en Vercel (proyecto de la API)

Se ponen en Settings → Environment Variables. Ninguna va en el repositorio.

| Variable | Production | Preview | Nota |
|---|---|---|---|
| `MONGO_URI` | URI de Atlas | la misma | Si la clave tiene `@ : / + & %`, va codificada (`quote_plus`) |
| `MONGO_DB` | `cafe_entrega_dev` | `cafe_entrega_preview_dev` | Tiene que terminar en `_dev` (ver DECISIONES.md, 2) |
| `JWT_SECRET` | una nueva | otra distinta | `python -c "import secrets; print(secrets.token_hex(32))"` |
| `ALLOWED_ORIGINS` | URL de la página en Vercel | — | Sin `/` al final |
| `ALLOWED_ORIGIN_REGEX` | — | `^https://<proyecto-web>-[a-z0-9-]+\.vercel\.app$` | Opcional: para las URL de Preview |
| `SEED_PASSWORD` | **no va** | **no va** | Solo en mi `.env`, para sembrar |

## Evidencia remota (se llena al publicar)

```text
API:    https://…vercel.app
Página: https://…vercel.app

$ curl -i https://…/health
(pegar aquí)

$ python scripts/smoke.py https://… https://…
(pegar aquí)
```
