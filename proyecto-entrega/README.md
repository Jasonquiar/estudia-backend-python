# Café La Ladera · API + página publicadas

> 📝 **Proyecto de entrega del Encuentro 9 (Capas, patrones y despliegue).** Nació como copia de `plantilla-proyecto/` y reúne lo que se presenta: la **API del curso de backend** (FastAPI + MongoDB Atlas) y la **página del curso de frontend**, conectadas y publicadas en **Vercel**.
> Lo que hicimos en clase sigue en `encuentros/`; aquí solo está lo que se entrega.

| | Enlace |
|---|---|
| Documentación de la API (lo que pide el profesor) | <https://cata-de-cafe-api.vercel.app/docs> |
| Página del café | <https://cata-de-cafe.vercel.app> |
| Código | este repositorio, rama `proyecto-final`, carpeta `proyecto-entrega/` |
| Explicación sin tecnicismos | [EXPLICACION.md](EXPLICACION.md) |

---

## En pocas palabras

**Qué es:** el sistema de reservas de un café. Un cliente entra a la página, ve qué tazas quedan hoy, crea su cuenta y reserva hasta 2 tazas o un cupo en la cata del sábado. La barista entra con su cuenta y ve todas las reservas.

**Tres piezas, cada una en un lugar distinto:**

| Pieza | Carpeta | Qué hace | Dónde vive publicada |
|---|---|---|---|
| **La vista** (lo que se ve) | `web/` | HTML, CSS y JavaScript. No guarda nada: le pide todo a la API | Vercel, proyecto 2 (estático) |
| **La lógica** (las reglas) | `api/` | Python con FastAPI. Recibe pedidos, revisa las reglas y responde JSON | Vercel, proyecto 1 (función) |
| **Los datos** (la memoria) | ninguna | MongoDB Atlas, base `cafe_entrega_dev`: preparaciones, usuarios y reservas | Atlas, proyecto Estud_IA |

📝 La conexión a Atlas **no está escrita en el código**. La API la lee de la variable `MONGO_URI`: en tu computador sale de `api/.env` (que no se sube a GitHub), y en Vercel de **Environment Variables**. Así el repositorio puede ser público sin mostrar la clave.

### Cómo se usa

| Quién | Por dónde | Qué puede hacer |
|---|---|---|
| Cualquier persona | La **página** | Ver la carta, crear cuenta, reservar, cambiar o cancelar sus reservas |
| Quien quiera probar la API sin página | **`/docs`** de la API | Cada ruta tiene un botón **Try it out**. Para las rutas con candado: **Authorize** con tu correo y clave |
| El profesor o una prueba automática | La terminal | `python scripts/smoke.py <url-api>` recorre registro → token → reserva → regla 409 → cancelar |

### El recorrido de una reserva (en qué orden pasan los archivos)

Cuando alguien pulsa **Reservar** en la página:

```text
web/app.js            ① toma lo que escribió la persona (preparación, tazas, celular)
web/api.js            ② lo envía por fetch a POST /reservations, con el token de la sesión
──────────── Internet ────────────
api/src/main.py       ③ la ruta: ¿hay token? (si no, 401) · ¿los datos tienen la forma de schemas.py? (si no, 422)
api/src/service.py    ④ el servicio: aplica las reglas del café
api/src/policies.py   ⑤ la regla según el tipo: taza normal (máx. 2 por celular) o cata (1 cupo) → 409 si no cumple
api/src/*_repo.py     ⑥ el repositorio: guarda en MongoDB y descuenta tazas, en una sola operación
──────────── Atlas ───────────────
main.py → api.js      ⑦ responde 201 con la reserva en JSON · app.js la pinta en "Mis reservas"
```

Las demás carpetas apoyan a estas: `api/tests/` comprueba cada paso sin abrir la página, `api/src/seed.py` llena la base con datos de ejemplo, y `api/scripts/smoke.py` prueba la API ya publicada.

---

## Ficha del proyecto

**Ámbito y quién usaría el servicio:** Café La Ladera, un café de especialidad en Belén (Medellín). Lo usan los **clientes**, que ven la carta y reservan tazas o un cupo en la cata, y la **barista**, que ve todas las reservas del día.

**Necesidad 1:** consultar la carta de hoy con las tazas que quedan (`GET /preparations`).

**Necesidad 2:** reservar, cambiar y cancelar tazas o un cupo de la cata, con una cuenta (`POST /token`, `POST /register`, `/reservations`).

**Regla de negocio:** nadie reserva más de **2 tazas al día** (la persona se reconoce por su celular). Entre todas las preparaciones hay **50 tazas** con reserva, y la prensa francesa no se reserva. La **cata del sábado** tiene **8 cupos, 1 por persona**, y no gasta tazas.

| Caso | Entrada | Resultado esperado | Motivo |
|---|---|---|---|
| Aceptación | Cliente con sesión reserva 2 tazas de V60 con el celular 3001234567 | **201** y quedan 2 tazas menos de V60 | Cumple las reglas |
| Rechazo por regla | El mismo celular pide 1 taza más (de cualquier preparación) | **409** · "Máximo 2 tazas por persona al día" | Pasaría de 2 tazas |
| Rechazo por dato inválido | `cups: 0`, celular `123` o `kind: "delivery"` | **422** con el campo que falla | No cumple el contrato (`schemas.py`) |
| Sin sesión | Reservar sin token | **401** · "Falta el token" | No se sabe quién es |
| Sin permiso | Un cliente pide la lista completa | **403** · "Solo la barista ve la lista de reservas" | Dato personal |

**Qué dejo fuera por ahora:** pagos, varios días (todo es "hoy"), recuperar la clave, hacer barista a alguien desde la página y la atomicidad del último cupo de la cata (ver [DECISIONES.md](api/DECISIONES.md), 1).

---

## Cómo se conecta todo

```text
 Tú (navegador)                          GitHub (rama proyecto-final)
      │                                        │ git push
      ▼                                        ▼
 ┌──────────────────────┐  fetch + token  ┌──────────────────────────┐  pymongo  ┌─────────────────────┐
 │ web/ · página        │ ──────────────▶ │ api/ · FastAPI           │ ────────▶ │ MongoDB Atlas (M0)  │
 │ HTML + CSS + JS      │ ◀────────────── │ función de Vercel        │ ◀──────── │ cafe_entrega_dev    │
 │ Vercel (estática)    │   JSON + código │ /docs · /health · …      │           │ products·users·res. │
 └──────────────────────┘                 └──────────────────────────┘           └─────────────────────┘
        CORS: la API solo responde al navegador si el origen es la URL de la página (ALLOWED_ORIGINS)
```

```text
proyecto-entrega/
├── README.md                 ← este archivo
├── compose.yaml              ← MongoDB local (viene de la plantilla)
├── .devcontainer/            ← Codespaces (viene de la plantilla)
├── api/                      ← Proyecto 1 de Vercel (Python)
│   ├── src/                  ← capas: main.py → service.py + policies.py → *_repo.py
│   ├── tests/                ← 57 pruebas (42 del E8 + 15 de la entrega)
│   ├── scripts/smoke.py      ← prueba de humo contra la URL publicada
│   ├── requirements.txt      ← solo lo que Vercel instala
│   ├── requirements-dev.txt  ← + uvicorn, pytest, ruff (tu computador)
│   ├── .python-version       ← 3.12 (la misma de Vercel)
│   ├── .vercelignore         ← lo que NO se sube a Vercel
│   ├── .env.example          ← las variables, sin valores
│   ├── DECISIONES.md         ← criterio 4
│   └── DESPLIEGUE.md         ← ficha: ejecutado / simulado / pendiente
└── web/                      ← Proyecto 2 de Vercel (estático)
    ├── index.html  styles.css  cafe.svg   ← diseño del curso de frontend
    ├── logic.js    ← funciones pequeñas (sin tocar la página)
    ├── api.js      ← la ÚNICA puerta hacia la API (URL + token + registro de llamadas)
    ├── app.js      ← cada sección llama a una ruta y pinta la respuesta
    └── visits.js   ← las visitas (repo del profesor, sin cambios)
```

---

## Paso a paso: qué es el Encuentro 9 y dónde está en este proyecto

### Paso 1 · Las capas: cada archivo tiene un solo trabajo

| Capa | Archivo | Qué decide | Su código de error |
|---|---|---|---|
| **Ruta** (la puerta HTTP) | `main.py`, `schemas.py` | ¿El pedido tiene la forma correcta? ¿Quién eres? | **422**, **401** |
| **Servicio** (las reglas del café) | `service.py`, `policies.py` | ¿Se puede? ¿Te toca? | **409**, **403**, **404** |
| **Repositorio** (MongoDB) | `products_repo.py`, `reservations_repo.py`, `users_repo.py` | ¿Cómo se guarda y se lee, en una sola operación? | — |

📝 Para ubicar un error: un **422** nunca llega al servicio, y un **409** nunca sale de `main.py`. Mira el código y sabrás en qué capa buscar.

### Paso 2 · Los patrones: nombres para cosas que ya estábamos haciendo

| Patrón | Para qué | Dónde está |
|---|---|---|
| **Singleton** (crear) | Una sola conexión a MongoDB por proceso | `main.py` → `_database()` con `@lru_cache` |
| **Adapter / Repository** (conectar) | Traducir "tazas de este celular" a una consulta de MongoDB | `reservations_repo.py` → `cups_by_phone`, `cups_of_kind` |
| **Strategy** (comportarse) | Cada tipo de reserva con su propia regla | `policies.py` → `RegularReservation`, `TastingReservation`, `policy_for(kind)` |
| **Puertos y adaptadores** | Cambiar la base real por otra en las pruebas | `get_service()` / `get_users()` + `app.dependency_overrides` en `tests/conftest.py` |
| **MVC aplicado a una API** | Separar entrada, reglas y salida | ruta = controlador · servicio + repos = modelo · JSON = vista |

📝 La Strategy es lo nuevo de la entrega. Antes, la regla de 2 tazas estaba escrita dentro de `service.py`. Ahora `create_reservation` hace esto:

```python
policy = policy_for(data.kind)                         # ① ¿qué tipo es? → su estrategia
policy.check(self.reservations, data.phone, data.cups) # ② su regla (409 si no cumple)
if policy.uses_stock: ...                              # ③ solo la regular gasta tazas
```

Agregar un tipo nuevo (por ejemplo `delivery`) es crear una clase y registrarla en `POLICIES`. El servicio no se toca.

### Paso 3 · Del computador a una URL pública

| En mi computador | En Vercel |
|---|---|
| `uvicorn main:app --app-dir src` | Vercel encuentra `app` en `src/main.py` y la corre como **función** (serverless) |
| `import settings` funciona porque `--app-dir src` | Hace falta `sys.path.insert(0, …)` al inicio de `main.py` (si no: `ModuleNotFoundError: settings`) |
| `pip install -r requirements-dev.txt` | Vercel instala solo `requirements.txt` (sin pytest ni uvicorn) |
| Las variables salen del `.env` | Salen de **Settings → Environment Variables** |
| MongoDB local | **MongoDB Atlas**, que debe aceptar cualquier IP (`0.0.0.0/0`): Vercel no tiene IP fija |
| Siempre encendida | Se duerme: la primera llamada tarda 1 a 3 s (**arranque en frío**) |
| `/health` | Primera comprobación: si da 200, Vercel encontró la app y las importaciones funcionan |

### Paso 4 · La página: el curso de frontend hablando con el de backend

La página del profesor guardaba todo en arreglos de JavaScript ("es un ensayo: queda en tu navegador"). Ahora cada sección es una llamada a la API:

| Sección | Llamada | Qué se ve |
|---|---|---|
| Arriba (insignia verde) | `GET /health` | "API en línea · respondió en N ms" |
| Nuestra carta | `GET /preparations` | Las tazas que quedan, en vivo |
| Tu cuenta | `POST /register` → `POST /token` → `GET /me` | El token y su contenido (`sub`, `role`, `exp`), leído **sin clave**: firmado no es cifrado |
| Reserva | `POST /reservations` | 201, o 409 / 422 / 401 con el mensaje de la API |
| Mis reservas | `GET /reservations/mine` · `PATCH` · `DELETE` | Cambiar tazas y cancelar (204) |
| Cata del sábado | `GET /tasting` · `POST /reservations` con `kind: "tasting"` | Cupos en vivo; el segundo intento da 409 |
| Panel de la barista | `GET /reservations` | Cliente → **403**; sin sesión → **401**; barista → la tabla |
| **Detrás de escena** | todas | Cada llamada con método, ruta, código (con color) y milisegundos: la pestaña Red de F12, dentro de la página |

📝 La sección **Detrás de escena** es para estudiar. Haz algo en la página y mira qué código devolvió la API y por qué.

---

## Cómo ejecutarlo en tu computador

```bash
cd proyecto-entrega/api
python3.12 -m venv .venv               # Python 3.12, la misma versión de Vercel
source .venv/bin/activate               # (si tu terminal tiene otro .venv activo: deactivate primero)
pip install -r requirements-dev.txt
cp .env.example .env                    # y llénalo (MONGO_URI, JWT_SECRET, SEED_PASSWORD)
python src/seed.py                      # BORRA y siembra la base MONGO_DB (cafe_entrega_dev)
uvicorn main:app --app-dir src --port 8000 --reload
#   → http://127.0.0.1:8000/docs

python -m pytest                        # 57 passed (necesita MONGO_URI; usa bases test_<uuid> que se borran solas)
python scripts/smoke.py http://127.0.0.1:8000
```

En otra terminal, la página:

```bash
cd proyecto-entrega/web
python3 -m http.server 5500             # → http://127.0.0.1:5500 (el puerto 5500 ya está permitido en CORS)
```

📝 Si abres `index.html` con doble clic (`file://`), CORS no la deja hablar con la API. Siempre usa el servidor en el puerto 5500.

---

## Cómo publicarlo (Atlas + GitHub + Vercel)

### 1 · MongoDB Atlas (el cluster que ya usas con Compass)

1. **Network Access → Add IP Address → Allow access from anywhere** (`0.0.0.0/0`). Es necesario porque Vercel cambia de IP; tu usuario y tu clave siguen protegiendo la base.
2. **Database Access:** usa el usuario de base de datos de Compass, o crea uno solo para la entrega (recomendado, con permiso *readWrite*).
3. Copia la cadena de Compass (`mongodb+srv://<usuario>:<clave>@<cluster>.mongodb.net/`) en `api/.env`:
   ```bash
   MONGO_URI=mongodb+srv://<usuario>:<clave>@<cluster>.mongodb.net/
   MONGO_DB=cafe_entrega_dev
   ```
4. ⚠️ Tu terminal ya trae `MONGO_URI=mongodb://localhost:27017` (del contenedor), y `load_dotenv()` **no la pisa**: sin este paso, todo va al MongoDB local aunque el `.env` diga Atlas.
   ```bash
   unset MONGO_URI                                      # solo en esta terminal: ahora manda el .env
   ```
5. Siembra Atlas y comprueba:
   ```bash
   python src/seed.py                                   # → Base cafe_entrega_dev: 4 preparaciones, 8 usuarios y 6 reservas
   uvicorn main:app --app-dir src --port 8000           # tu API local, pero leyendo Atlas
   python scripts/smoke.py http://127.0.0.1:8000        # 8/8
   ```
   En Compass debe aparecer `cafe_entrega_dev`.

### 2 · Subir el código a GitHub

```bash
git push origin proyecto-final
```

### 3 · Vercel: proyecto de la API

1. En vercel.com → **Add New → Project** → importa `jasonquiar/estudia-backend-python`.
2. **Root Directory:** `proyecto-entrega/api` · **Framework Preset:** FastAPI (o Other). No hace falta build command.
3. **Environment Variables** (la lista completa está en [DESPLIEGUE.md](api/DESPLIEGUE.md)): `MONGO_URI`, `MONGO_DB=cafe_entrega_dev` y un `JWT_SECRET` nuevo. `ALLOWED_ORIGINS` se pone en el paso 5.
4. **Settings → Git → Production Branch:** `proyecto-final` (la rama de desarrollo; `main` es del profesor y `mis-notas` son las notas del curso).
5. Deploy → en el log debe salir Python 3.12 → `curl -i https://cata-de-cafe-api.vercel.app/health` → 200 → abre `/docs`.

### 4 · Vercel: proyecto de la página

1. **Add New → Project** → el mismo repositorio, **Root Directory:** `proyecto-entrega/web`, **Framework Preset:** Other.
2. Antes del deploy, pon la URL real de tu API en `web/api.js`:
   ```js
   const PUBLISHED_API = "https://cata-de-cafe-api.vercel.app";
   ```
   Haz commit y push; Vercel vuelve a publicar solo.

### 5 · Unir las dos con CORS

En el proyecto de la **API** → Environment Variables → `ALLOWED_ORIGINS=https://cata-de-cafe.vercel.app` (sin `/` al final) → **Redeploy**: CORS se lee al arrancar. Después:

```bash
python scripts/smoke.py https://cata-de-cafe-api.vercel.app https://cata-de-cafe.vercel.app     # todo ✅
```

Pega la salida en [DESPLIEGUE.md](api/DESPLIEGUE.md) y cambia cada pieza a **ejecutado**.

---

## Vercel con Claude

- **CLI** (para que Claude pueda publicar y poner variables desde la terminal): en tu terminal corre `npx vercel login` una vez. Después, desde `proyecto-entrega/api`, se puede usar `npx vercel link`, `npx vercel env add`, `npx vercel deploy --prod` y `npx vercel logs`.
- **MCP de Vercel** (para que Claude lea proyectos, deploys y logs): está declarado en `.mcp.json`, en la raíz del repo. En Claude Code escribe `/mcp`, elige **vercel** y autoriza con tu cuenta.

---

## Entrega (Encuentro 10, miércoles hasta las 8 p. m.)

| Criterio | Evidencia |
|---|---|
| 1 · Publicado | `curl -i https://cata-de-cafe-api.vercel.app/health` → 200 · `/preparations` en el navegador |
| 2 · Tarea completa en la URL | `python scripts/smoke.py <url-api>` → registro 201 · token 200 · reserva 201 · regla 409 · borrar 204 |
| 3 · Sin secretos en el repo | `git ls-files -- '*.env' '.env'` no imprime nada · las variables están solo en Vercel |
| 4 · Una decisión escrita | [api/DECISIONES.md](api/DECISIONES.md) (Strategy para la cata, y tres más) |

## Estado

| Parte | Estado | Evidencia |
|---|---|---|
| API en local con MongoDB | **ejecutado** | 57 passed · smoke 8/8 (ver DESPLIEGUE.md) |
| Página en local contra la API | **ejecutado** (sin navegador) | Llamadas reales de `api.js` con 200, 201, 204, 401, 403, 409 y 422 · CORS 5500 ✅ |
| Atlas (proyecto Estud_IA) | **ejecutado** | `cafe_entrega_dev` sembrada · smoke local contra Atlas 8/8 |
| Vercel API + página + CORS | **ejecutado** | `python scripts/smoke.py https://cata-de-cafe-api.vercel.app https://cata-de-cafe.vercel.app` → **10/10** (15 dic 2026) |

## Bitácora de decisiones

| Fecha | Decisión | Por qué |
|---|---|---|
| 15 dic 2026 | Rama `proyecto-final` desde la `main` del profesor | Tres ramas, un propósito cada una: `main` = profesor · `mis-notas` = leer el curso · `proyecto-final` = desarrollar y publicar (Vercel publica solo esta) |
| 15 dic 2026 | Separar la entrega en `proyecto-entrega/` (copia de la plantilla) | Lo de clase (`encuentros/`) no se mezcla con lo que se presenta, y no choca con la carpeta `09-…` que subirá el profesor |
| 15 dic 2026 | Partir de mi cafe_api del E8 ya resuelta | Los criterios de la entrega son de esa API (regla de 2 tazas → 409) |
| 15 dic 2026 | La cata con Strategy (`policies.py`) | [DECISIONES.md](api/DECISIONES.md), 1 |
| 15 dic 2026 | Base `cafe_entrega_dev` en Atlas | No pisar mis otras bases; respetar la protección `_dev` (DECISIONES.md, 2) |
| 15 dic 2026 | Dos proyectos de Vercel + CORS | Backend y frontend separados (DECISIONES.md, 3) |
| 15 dic 2026 | `POST /register` solo crea clientes | Quien visite la página puede entrar sin la clave del profesor (DECISIONES.md, 4) |
| 15 dic 2026 | Página del profesor (curso de frontend) como base | Mantener su diseño y su accesibilidad, y conectarla a la API |

---

## Si algo falla

| Síntoma | Causa probable | Arreglo |
|---|---|---|
| Vercel construye, pero da 500 o `ModuleNotFoundError: settings` | Falta `sys.path.insert` | Ya está en `main.py`: revisa que Root Directory sea `proyecto-entrega/api` |
| 404 en todas las rutas | Root Directory mal | Debe ser `proyecto-entrega/api` |
| `/health` 200 pero `/preparations` 503 | No llega a Atlas | `MONGO_URI` (clave codificada), Network Access `0.0.0.0/0`, `MONGO_DB` termina en `_dev` → Redeploy |
| `POST /token` 401 con un usuario sembrado | Esa base no se sembró, o `SEED_PASSWORD` era otra | `python src/seed.py` con la URI de Atlas |
| La página dice "Sin respuesta" (status 0) | CORS o URL | `ALLOWED_ORIGINS` = URL exacta de la página (sin `/`) + Redeploy · `PUBLISHED_API` en `web/api.js` |
| En local, Compass no muestra lo que sembraste en Atlas | La terminal trae `MONGO_URI` local y gana sobre el `.env` | `unset MONGO_URI` (o `env -u MONGO_URI …`) y vuelve a correr |
| El primer clic tarda | Arranque en frío | Normal en el plan gratis |
| Subiste un `.env` por error | — | Cambia **ya** la clave del usuario en Atlas y el `JWT_SECRET`; borrar el archivo no basta, porque queda en el historial |
