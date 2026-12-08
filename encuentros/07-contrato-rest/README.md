> **📝 MIS NOTAS** · Encuentro 7 · Contrato REST, validación y flujo HTTP · 7 dic 2026
> Estas notas las escribí yo para estudiar. Debajo de la línea final está el material original del profesor, sin cambios.
> **Estado:** ✅ las 4 vueltas resueltas (`37 passed`, Ruff limpio) · ✅ los 4 retos "Para después" resueltos o investigados (`14 passed` más).

## 📑 Índice

1. [🎯 Lo que el profesor quiso enseñar (la idea grande)](#-lo-que-el-profesor-quiso-enseñar-la-idea-grande)
2. [🧭 El viaje de un pedido por las capas](#-el-viaje-de-un-pedido-por-las-capas)
3. [🔢 La chuleta de los códigos](#-la-chuleta-de-los-códigos)
4. [🎓 Cómo es la clase y glosario de la dinámica](#-cómo-es-la-clase-la-dinámica-del-profesor)
5. [🖥️ Mi entorno](#️-mi-entorno-igual-que-en-los-encuentros-5-y-6)
6. [✅ Paso a paso: cómo hice el encuentro](#-paso-a-paso-cómo-hice-este-encuentro-7-dic-2026)
7. [📊 Estado de cada pieza](#-estado-de-cada-pieza-lo-que-pide-el-profesor)
8. [🧠 Preguntas de comprobación (con respuesta)](#-preguntas-de-comprobación-con-respuesta)
9. [🚀 Para después: los retos resueltos](#-para-después-los-retos-resueltos)
10. [🗺️ Ruta por los archivos · 📏 Salidas esperadas · 📖 Palabras clave](#️-ruta-sugerida-por-los-archivos-todo-dentro-de-cafe_api)

---

## 🎯 Lo que el profesor quiso enseñar (la idea grande)

**La pregunta del día:** *si la regla vive solo en la página, ¿qué pasa cuando alguien le escribe directo al servidor?*

**Mi respuesta, después de hacer el encuentro:** la regla **no protege nada**. La página es solo una de las muchas formas de hablarle al servidor. Con `curl`, con Postman o con otro programa, cualquiera se salta la página. Por eso **el servidor tiene que revisar todo por su cuenta** y responder con un **código que diga exactamente qué pasó**.

☕ **La analogía:** la página es el **menú impreso** que dice "máximo 2 tazas por persona". Si alguien llama directo a la barra y pide 3, el menú no lo detiene: lo detiene el **barista**. La API es la ventanilla del barista. Tiene un **contrato** (qué se puede pedir y cómo) y siempre responde con un **código** (201, 404, 409, 422…).

Hasta el Encuentro 6, nuestro código se usaba **desde Python** (scripts y pruebas). En el Encuentro 7 lo abrimos al mundo como una **API web**. El profesor lo enseña en **5 lecciones**, y cada vuelta practica una:

| # | Lección | Cómo la viví (antes → después) | Vuelta |
|---|---|---|---|
| 1 | 🎣 **La página no protege: el servidor sí.** | El "servidor ingenuo" del gancho acepta 3 tazas y hasta `"cups": "muchas"` con **201**. | Gancho |
| 2 | 📜 **Un contrato claro: cada ruta dice qué responde.** | `GET /preparations/V60` daba `404 Not Found` (la ruta no existía) y un sku desconocido daba **500**. Ahora responde **200** y **404 en español**, y sale en `/docs`. | V1 |
| 3 | 🧾 **La forma del dato se revisa en la puerta (422).** | `name: "A"` y `phone: "12345"` se guardaban con 201. Ahora Pydantic los frena con **422** antes de entrar a la ruta. | V2 |
| 4 | 🧠 **Las reglas del negocio viven en UN lugar: el servicio (409).** | Reservar PRENSA daba 201 y dejaba sus tazas en **−1** 😱. Ahora responde **409** y la base queda igual. El descuento es **atómico** (`$gte` + `$inc` en una sola operación). | V3 |
| 5 | 🔍 **Un 2xx no basta: se revisa lo que quedó en la base.** | La prueba del DELETE no revisaba nada. Ahora comprueba el **204**, el cuerpo vacío, que las tazas **volvieron** a 20, que la colección quedó vacía y que un GET posterior da **404**. Además, el PATCH rechaza campos de más (`extra="forbid"`). | V4 |

**Las 5 frases para llevarme:**

- 🚪 **La regla que solo vive en la página no protege nada.**
- 🔢 **Cada código dice algo distinto.** 422 = "tu dato vino mal hecho" · 404 = "eso no existe" · 409 = "tu dato está bien, pero una regla del café dice que no".
- 🧠 **Las reglas, en un solo lugar (el servicio).** Las rutas son delgadas: reciben, llaman y traducen. Así las reglas no se repiten y se pueden probar.
- 🧾 **Error = nada cambió.** Si la API responde 4xx, la base debe quedar **exactamente** como estaba. Por eso se revisan las reglas **antes** de descontar y guardar.
- ⏭️ **Omitida no es aprobada.** Sin `MONGO_URI` las pruebas salen *skipped*: no corrieron, así que no prueban nada.

### 📚 Lo que el profesor explica en clase (está en su material web, no en el código)

- **🪜 La escalera de madurez de Richardson** (qué tan "REST" es una API):

  | Nivel | Cómo es | En el café |
  |---|---|---|
  | 0 | Una sola URL para todo; siempre responde 200. | `POST /api` con `{"accion": "reservar"}` |
  | 1 | Una URL por **recurso**. | `/preparations`, `/reservations` |
  | 2 | **Verbos** HTTP (GET, POST, PATCH, DELETE) y **códigos** con significado. | ⬅️ **Aquí llegamos hoy** |
  | 3 | HATEOAS: la respuesta trae **enlaces** a lo que puedes hacer después. | Queda para después |

- **🏷️ Versionar el contrato.** El frontend no se actualiza al mismo tiempo que el backend, así que:
  - **Agregar** un campo **no rompe** a nadie.
  - **Quitar**, **renombrar** o **cambiar el tipo** de un campo **sí rompe**. En ese caso se crea una **v2** (por ejemplo `/v1/...` y `/v2/...` con un `APIRouter` por prefijo).
  - Antes de apagar la v1 se avisa con las cabeceras `Deprecation` y `Sunset`.
  - La versión se puede indicar en la ruta, en una cabecera o en la query.

---

## 🧭 El viaje de un pedido por las capas

```
 curl / página / /docs
        │  POST /reservations  {"name":..., "phone":..., "sku":"V60", "cups":3}
        ▼
 ┌─────────────┐  ¿tiene la FORMA correcta?  ── no ──► 422  (Pydantic, schemas.py)        ← Vuelta 2 y 4
 │  main.py    │  (ruta delgada)
 └─────┬───────┘
       ▼
 ┌─────────────┐  1. ¿existe el sku?          ── no ──► NotFoundError     ──► 404           ← Vuelta 1
 │ service.py  │  2. ¿máximo 2 tazas?         ── no ──► BusinessRuleError ──► 409
 │             │  3. ¿se reserva?             ── no ──► BusinessRuleError ──► 409           ← Vuelta 3
 └─────┬───────┘
       ▼
 ┌─────────────┐  4. descontar SOLO SI quedan tazas (una sola operación) ── no ──► 409    ← Vuelta 3
 │ repos       │  5. guardar la reserva en MongoDB
 └─────┬───────┘
       ▼
     201 Created  {"id": "...", ...}          y la prueba revisa la BASE, no solo el 201  ← Vuelta 4
```

| Capa | Archivo | Qué hace | Qué NO hace |
|---|---|---|---|
| 🧾 Esquemas | `src/schemas.py` | Dice la **forma** del dato (tipos, largo, patrón, campos permitidos). | No conoce las reglas del café. |
| 🪶 Rutas | `src/main.py` | Recibe, llama al servicio y **traduce** las excepciones a 404 y 409. | No decide nada, no toca Mongo (una prueba lo vigila). |
| 🧠 Servicio | `src/service.py` | **Todas** las reglas del café. Lanza `NotFoundError` o `BusinessRuleError`. | No sabe nada de HTTP. |
| 🗄️ Repositorios | `src/*_repo.py` | Los únicos que hablan con MongoDB. | No deciden reglas. |

---

## 🔢 La chuleta de los códigos

| Código | Significa | Quién lo decide | Ejemplos de hoy |
|---|---|---|---|
| **200** OK | Aquí está lo que pediste. | La ruta | `GET /preparations`, PATCH correcto |
| **201** Created | Lo creé. | `status_code=201` | Reserva nueva |
| **204** No Content | Hecho, y no hay nada que mostrar (cuerpo **vacío**). | `status_code=204` | DELETE |
| **404** Not Found | Eso **no existe**. | Servicio → `NotFoundError` | sku `CHEMEX`, reserva borrada, id mal formado |
| **409** Conflict | El dato está bien, pero **una regla dice que no**. | Servicio → `BusinessRuleError` | 3 tazas, PRENSA, sin tazas, sin cupos en la cata |
| **422** Unprocessable | El dato **vino mal hecho** (forma). | Pydantic, **antes** de la ruta | `"cups": "dos"`, teléfono `12345`, campo `price` de más |
| **500** Server Error | **Nosotros** fallamos. Nunca debería salir. | Nadie (es un bug) | El sku `CHEMEX` antes de la V1 |

🧠 **Para decidir entre 422, 404 y 409, pregúntate en este orden:**
1. ¿El dato tiene la forma correcta? Si no → **422**.
2. ¿Existe lo que pide? Si no → **404**.
3. ¿Cumple las reglas del café? Si no → **409**.

---

## 🎓 Cómo es la clase (la dinámica del profesor)

| Momento | Qué pasa | Qué hago yo |
|---|---|---|
| 🎣 **1. El gancho** | Muestra `servidor_ingenuo.py` y envía con `curl` el pedido de **3 tazas** que la página rechazaría. El servidor responde 201 y lo guarda. | Predecir antes: ¿lo acepta o lo rechaza? |
| ❓ **2. La pregunta del día** | "Si la regla vive solo en la página…" | Pensar dónde debería vivir la regla. |
| 📜 **3. El contrato** | Recorre la tabla de rutas y códigos, la escalera de Richardson y el versionado. | Tener la tabla a mano: es la referencia de toda la clase. |
| 🧭 **4. Ejemplos guiados** | `python -m pytest tests`: **8 pruebas ya resueltas** que pasan desde el inicio. | Leerlas: son el modelo de lo que voy a escribir. |
| 🔄 **5. Las 4 vueltas** | En cada vuelta: explica una pieza → **mi turno** (completar el `# TODO`) → correr la prueba de `ejercicios/` hasta pasar de 🔴 a 🟢. | Ir vuelta por vuelta, sin saltarme. |
| 🧠 **6. Preguntas de comprobación** | Preguntas de opción múltiple ("¿Qué debe pasar?", "¿Cuántas existencias?"). | Responder **antes** de ejecutar y luego comprobar. |
| 📊 **7. Estado de cada pieza** | La tabla "ejecutado / simulado / pendiente". | Ser honesto: si no corrió, no es "ejecutado". |
| 🚀 **8. Para después** | Retos opcionales: PUT, cata del sábado, transacciones y CI con Mongo. | Tarea extra. |

### 📝 Glosario de la dinámica de aprendizaje

- **🎣 Gancho:** la demostración del inicio. Muestra un **problema real** antes de la solución, para que se entienda *por qué* importa.
- **❓ Pregunta del día:** guía toda la clase. Al final debo poder responderla con mis palabras (la mía está arriba).
- **🔮 Predecir antes de ejecutar:** antes de correr algo, escribo qué espero. Si me equivoco, encontré algo que aún no entiendo.
- **🧭 Ejemplos guiados (`tests/`):** pruebas **ya resueltas** que muestran el patrón.
- **🔄 Vuelta (V1…V4):** una ronda corta de *explicación → práctica → comprobación*. Cada vuelta agrega **una pieza**.
- **🫵 Tu turno / `# TODO`:** marca **dónde** me toca escribir. Las pistas vienen en el mismo comentario.
- **🔴→🟢 Pruebas que fallan a propósito (`ejercicios/`):** fallan hasta que completo el TODO. Al empezar: **14 fallan y 15 pasan**.
- **⏭️ Omitida no es aprobada:** una prueba *skipped* **no se ejecutó**. No cuenta como verde.
- **🧪 Base aislada `test_<uuid>`:** cada prueba crea su propia base vacía y la borra al terminar.
- **🛟 Contingencia rotulada:** si MongoDB no conecta, **no se inventa** que funcionó. Se anota el bloqueo y se rotula como **simulado**.
- **📊 Ejecutado / simulado / pendiente:** **ejecutado** = corrió contra MongoDB de verdad · **simulado** = corrió sin la base real · **pendiente** = todavía no está.
- **🖥️ Dos terminales:** en una corre el **servidor** (queda "ocupada"); en la otra hago `curl` y `pytest`.
- **📖 `/docs`:** la página que FastAPI arma sola (Swagger) en `http://127.0.0.1:8000/docs`, para ver y probar el contrato.
- **🌐 Material web y Codespaces:** el material está en `live.maikoldiaz.dev` y hay un Codespace por si mi equipo falla.

---

## 🖥️ Mi entorno (igual que en los Encuentros 5 y 6)

Uso el **MongoDB de Windows** (versión 9.0.8, en `localhost:27017`); no necesito Docker. En **cada terminal nueva**:
```sh
cd ~/proyectos/EstudIA/estudia-backend-python/encuentros/07-contrato-rest/cafe_api
source .venv/bin/activate
export MONGO_URI=mongodb://localhost:27017
which python          # debe decir …/07-contrato-rest/cafe_api/.venv/bin/python
```
- ⚠️ VS Code abre las terminales con el entorno del **Encuentro 4** (lo dice `.vscode/settings.json`). Por eso siempre hago el `source` y reviso con `which python`.
- 💡 Si VS Code marca `Import "fastapi" could not be resolved`: **Ctrl+Shift+P → "Python: Select Interpreter"** y elijo `encuentros/07-contrato-rest/cafe_api/.venv`.

---

## ✅ Paso a paso: cómo hice este encuentro (7 dic 2026)

Para cada paso: **1)** leo qué hace, **2)** escribo mi predicción, **3)** ejecuto y **4)** comparo.

### 📊 Mi avance

| Paso | Qué es | Estado | Pruebas |
|---|---|---|---|
| 0 | Preparar el entorno (una sola vez) | ✅ hecho | |
| 1 | Encender el servidor (cada sesión) | ✅ hecho | |
| 2 | El gancho: el servidor ingenuo | ⬜ opcional | |
| 3 | Explorar `/docs` | ✅ hecho | |
| 4 | Ejemplos guiados (`tests/`) | ✅ hecho | 8 passed |
| 5 | **Vuelta 1** · `GET /preparations/{sku}` y su 404 | ✅ hecho | `test_v1`: 4/4 🟢 |
| 6 | **Vuelta 2** · validar `name` y `phone` (422) | ✅ hecho | `test_v2`: 12/12 🟢 |
| 7 | **Vuelta 3** · reglas en el servicio (409) | ✅ hecho | `test_v3`: 6/6 🟢 |
| 8 | **Vuelta 4** · PATCH solo `cups` y prueba del DELETE | ✅ hecho | `test_v4`: 7/7 🟢 |
| 9 | Cierre: todo verde, Ruff y estado | ✅ hecho | **37 passed** · Ruff ✅ |
| 10 | 🚀 Retos "Para después" | ✅ hecho | `retos`: 14/14 🟢 |
| 11 | Commit y push (los hago yo) | ⬜ pendiente | |

Cómo fue subiendo el contador de `python -m pytest`:

| Momento | Resultado |
|---|---|
| Al empezar | 23 passed, 14 failed |
| Después de V1 | 28 passed, 9 failed |
| Después de V2 | 32 passed, 5 failed |
| Después de V3 | 35 passed, 2 failed |
| Después de V4 | **37 passed** 🎉 |

### Paso 0 · Preparar el entorno (una sola vez)

```sh
cd ~/proyectos/EstudIA/estudia-backend-python/encuentros/07-contrato-rest/cafe_api
pwd                                   # debe terminar en /07-contrato-rest/cafe_api
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt ruff
```
⚠️ **Lo que me pasó:** creé el `.venv` un nivel más arriba y pip dijo `Could not open requirements file`. El `requirements.txt` está **dentro de `cafe_api/`**: siempre hago `pwd` antes.

### Paso 1 · Encender el servidor (cada vez que empiezo)

| Terminal 1 · el servidor (queda ocupada) | Terminal 2 · pedidos y pruebas |
|---|---|
| `cd …/cafe_api` + `source .venv/bin/activate` + `export MONGO_URI=…` | lo mismo |
| `python src/seed.py --solo-carta` (solo si quiero la base limpia) | `curl -s localhost:8000/preparations` |
| `uvicorn main:app --app-dir src --reload` | `python -m pytest` |

- La Terminal 1 debe mostrar `Uvicorn running on http://127.0.0.1:8000` y **no se toca más**. `Ctrl+C` la apaga.
- Con `--reload`, cada vez que guardo un archivo de `src/` el servidor se reinicia solo.
- `GET / 404 Not Found` en la Terminal 1 es **normal**: abrí la raíz, que no tiene ruta. Hay que abrir `/docs`.

### Paso 2 · El gancho (opcional, es la demo del profesor)

Con la API real **apagada**:
```sh
uvicorn servidor_ingenuo:app --app-dir gancho --port 8000     # Terminal 1
bash gancho/pedido_3_tazas.sh                                 # Terminal 2 → 201 {"saved":true,"cups":3} 🤥
```
Después: `Ctrl+C`, `python src/seed.py --solo-carta` (el ingenuo ensucia `cafe_dev`) y vuelvo a encender la API real.

### Paso 3 · Explorar `/docs`

http://127.0.0.1:8000/docs → una franja por ruta (azul GET, verde POST, verde-agua PATCH, naranja PUT, rojo DELETE). En cada ruta: **Try it out → llenar → Execute**, y abajo se ven el **Code** y el **Response body**.

🧪 **Recorrido que hice para ver la V4 en acción:**

| # | Ruta | Body | Resultado |
|---|---|---|---|
| 1 | `POST /reservations` | `{"name": "Jason Prueba", "phone": "3001112233", "sku": "V60", "cups": 2}` | **201** · copio el `id` |
| 2 | `GET /preparations/{sku}` | `V60` | `cups_available` bajó 2 |
| 3 | `PATCH /reservations/{id}` | `{"cups": 1, "price": 1}` | **422** `Extra inputs are not permitted` |
| 4 | `PATCH /reservations/{id}` | `{"cups": 1}` | **200** |
| 5 | `DELETE /reservations/{id}` | | **204**, cuerpo vacío |
| 6 | `GET /reservations/{id}` | | **404** |

⚠️ Lo que creo en `/docs` **se queda** en `cafe_dev`. Para limpiar: `python src/seed.py --solo-carta`. Si sale `409 Máximo 2 tazas`, ya usé ese teléfono: cambio el número.

### Paso 4 · Ejemplos guiados (`tests/`)

`python -m pytest tests -v` → **8 passed**. `tests/test_demo_carta_y_pedido.py` es el **modelo**: cada prueba hace el pedido, revisa el **código** y luego revisa **la base** (`count_documents`, `stock`).

### Paso 5 · ✅ Vuelta 1 · `GET /preparations/{sku}` con su 404

**Problema:** la ruta no existía y un sku desconocido en el POST daba **500**.

`src/service.py` → `get_preparation`: si el repositorio devuelve `None`, lanza `NotFoundError`.
```python
        preparation = self.products.find_by_sku(sku)
        if preparation is None:
            raise NotFoundError(f"No existe la preparación '{sku}'")
        return preparation
```
`src/main.py`: la ruta delgada, con la misma forma que `read_reservation`.
```python
@app.get("/preparations/{sku}", response_model=PreparationOut, responses=NOT_FOUND, summary="Una preparación")
def read_preparation(sku: str, service: ReservationService = Depends(get_service)):
    return service.get_preparation(sku)
```
🧠 **Lo que aprendí:** el servicio no dice "404"; dice "no existe" (`NotFoundError`), y `main.py` lo **traduce** a 404 con un `exception_handler`.
⚠️ **Lo que me pasó:** `IndentationError: unindent does not match…`. Una línea tenía **9 espacios** en vez de 8. **View → Render Whitespace** muestra cada espacio.

### Paso 6 · ✅ Vuelta 2 · Validar `name` y `phone` (422)

**Problema:** `name: "A"` y `phone: "12345"` se aceptaban con 201. **Dónde:** `src/schemas.py` → `ReservationIn`.
```python
    name: str = Field(min_length=2, max_length=80)
    phone: str = Field(pattern=r"^3\d{9}$")
```
| Parte | Qué significa |
|---|---|
| `min_length=2, max_length=80` | Entre 2 y 80 caracteres. |
| `pattern=r"^3\d{9}$"` | `^` inicio · `3` un tres · `\d{9}` nueve dígitos · `$` fin = celular de 10 dígitos que empieza por 3. |
| `r"..."` | "Texto crudo": Python no interpreta la barra `\`. |

🧠 **Lo que aprendí:** 422 = **forma**. Pydantic lo detiene antes de la ruta; el servicio ni se entera.
⚠️ **Lo que me pasó:** escribí `phone: phone: str = …` (repetido) y después `SyntaxError: '(' was never closed`. Todo `(` necesita su `)`.

### Paso 7 · ✅ Vuelta 3 · Las reglas en el servicio (409)

**Problema:** reservar PRENSA daba 201 y dejaba sus tazas en −1, y pedir más tazas de las que quedan también daba 201.

**7a · `src/products_repo.py` → `reserve`:** revisar y descontar **en una sola operación**.
```python
        result = self.collection.update_one(
            {"sku": sku, "reservable": True, "cups_available": {"$gte": cups}},
            {"$inc": {"cups_available": -cups}},
        )
        return result.matched_count == 1
```
**7b · `src/service.py` → `create_reservation`:**
```python
        if not preparation["reservable"]:
            raise BusinessRuleError(f"La preparación {preparation['name']} no se reserva")
```
**7c · `src/service.py` → `_reserve_or_fail`:**
```python
        if not self.products.reserve(preparation["sku"], cups):
            raise BusinessRuleError(f"No quedan tazas de {preparation['name']} para {cups} taza(s)")
```
🧠 **Lo que aprendí:**
- ⚛️ Si primero leo "quedan 1" y **después** descuento, dos pedidos al mismo tiempo pueden llevarse la misma última taza. Con el filtro `$gte` dentro del `update_one`, Mongo revisa y descuenta **de una sola vez**. `matched_count` es el recibo: 1 = descontó, 0 = no.
- 🪶 Una prueba **lee el texto de `main.py`** y falla si encuentra `$inc`, `MAX_CUPS` o `find_one`: las reglas no pueden estar en las rutas.

### Paso 8 · ✅ Vuelta 4 · PATCH solo acepta `cups`, y la prueba del DELETE

**8a · `src/schemas.py`:**
```python
from pydantic import BaseModel, ConfigDict, Field     # arriba, en el import
...
class ReservationPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")         # "campos extra: prohibidos" → 422
    cups: int = Field(strict=True, ge=1)
```
**8b · `ejercicios/test_v4_estado_http.py`:** aquí **yo escribí la prueba**.
```python
    assert response.status_code == 204                                   # "hecho, sin contenido"
    assert response.content == b""                                       # cuerpo vacío (cero bytes)
    assert stock(db) == 20                                               # las 2 tazas volvieron (18 + 2)
    assert db["reservations"].count_documents({}) == 0                   # la reserva ya no está
    assert api.get(f"/reservations/{created['id']}").status_code == 404  # pedirla después: no existe
```
🧠 **Lo que aprendí:** una prueba solo sirve si **falla cuando el código está mal**. Para comprobarlo, se comenta la línea `release` de `cancel_reservation`: la prueba debe fallar en `stock(db) == 20`. Después se restaura.
⚠️ **Lo que me pasó:** olvidé el `)` de `ConfigDict(extra="forbid")` y el import de `ConfigDict`.

### Paso 9 · ✅ Cierre

```sh
python -m pytest              # → 37 passed   (tests + ejercicios: la meta del profesor)
python -m pytest retos -v     # → 14 passed   (mis retos "Para después")
python -m ruff check .        # → All checks passed!
```

### Paso 11 · ⬜ Commit y push (los hago yo)

```sh
cd ~/proyectos/EstudIA/estudia-backend-python
git status                                    # revisar qué cambió
git add encuentros/07-contrato-rest
git commit -m "Mis notas: Encuentro 7 · Contrato REST, vueltas 1 a 4 y retos"
git push origin mis-notas
```

### 🆘 Problemas que tuve y cómo los resolví

| Mensaje | Causa | Arreglo |
|---|---|---|
| `Could not open requirements file` / `file or directory not found` | Estaba en otra carpeta. | `cd …/cafe_api` y comprobar con `pwd`. |
| `No module named 'fastapi'` | VS Code activó el entorno del Encuentro 4. | `source .venv/bin/activate` y `which python`. |
| `curl` sin respuesta / `/docs` no carga | El servidor estaba apagado. | Volver a correr `uvicorn …` en la Terminal 1 y no tocarla. |
| `"GET / HTTP/1.1" 404 Not Found` | Abrí la raíz `/`, que no existe. | Abrir `/docs`. Es normal. |
| No veo `GET /preparations/{sku}` | Era el TODO de la Vuelta 1. | Paso 5. |
| `IndentationError: unindent does not match…` | Un espacio de más al inicio de una línea. | Alinear con las líneas vecinas. |
| `SyntaxError: '(' was never closed` | Faltó un `)`. | Cerrar el paréntesis. |
| Ruff: `Undefined name 'ConfigDict'` (y `NameError` al correr) | Usé algo que no importé. | Agregarlo al `from pydantic import …`. |

---

## 📊 Estado de cada pieza (lo que pide el profesor)

Todo corrió contra **MongoDB 9.0.8 real** (bases `test_<uuid>`), así que es **ejecutado**.

| Pieza | Estado | Evidencia |
| --- | --- | --- |
| GET de la carta con 404 | ✅ **ejecutado** | `test_v1` 4/4 · `/docs`: V60 → 200, CHEMEX → 404 |
| POST con 422 | ✅ **ejecutado** | `test_v2` 12/12 · `/docs`: teléfono `12345` → 422 |
| Reglas en el servicio, 409 | ✅ **ejecutado** | `test_v3` 6/6 · PRENSA → 409 y sus tazas siguen en 0 |
| PATCH, DELETE y pruebas de estado | ✅ **ejecutado** | `test_v4` 7/7 · `/docs`: PATCH con `price` → 422, DELETE → 204, GET → 404 |
| 🚀 PUT frente a PATCH | ✅ **ejecutado** | `retos/test_reto_put.py` 8/8 |
| 🚀 La cata del sábado | ✅ **ejecutado** | `retos/test_reto_catas.py` 6/6 |
| 🚀 Transacciones | 📖 **investigado** (no ejecutado) | Mi MongoDB no es un conjunto de réplicas (`setName: None`), así que no admite transacciones. |
| 🚀 `ci.yml` con servicio mongo | 📝 **plantilla lista** (pendiente de activar) | `cafe_api/plantilla_ci/ci.yml`. No corrió en GitHub: no es "ejecutado". |

---

## 🧠 Preguntas de comprobación (con respuesta)

**1. ¿Qué debe pasar? · PATCH con price.** `PATCH /reservations/{id}` con `{"cups": 1, "price": 1}`:
- ✅ **422, porque el contrato no admite ese campo.** `ReservationPatch` tiene `extra="forbid"`.
- ❌ *200 y se ignora el campo:* es la **trampa**. Eso pasaba **antes** de la V4, porque Pydantic ignora en silencio lo que no conoce. El cliente cree que cambió el precio y no cambió nada.
- ❌ *200 y cambia el precio:* el PATCH no conoce `price`, y el precio lo pone el café.
- ❌ *409:* el 409 es para reglas del negocio. Esto es un problema de **forma** → 422.

**2. ¿Cuántas existencias? · Tras el 409.** V60 tenía 20. Un pedido de 3 tazas responde 409:
- ✅ **20.** La regla "máximo 2 por persona" falla **antes** de descontar. **Error = nada cambió.**
- ❌ *17:* sería descontar aunque la respuesta fue error (el bug del servidor ingenuo).
- ❌ *18:* confunde con el pedido normal de 2 tazas.
- ❌ *23:* solo el DELETE devuelve tazas.

**Más preguntas para repasar** (cada archivo de `src/` tiene las suyas al final):

| Pregunta | Respuesta corta |
|---|---|
| ¿Por qué 3 tazas no es 422? | El dato tiene buena forma (un entero ≥ 1). Lo que falla es una **regla** → 409. |
| ¿Por qué `"cups": "2"` da 422? | Por `strict=True`: un texto no es un entero, aunque parezca un número. |
| ¿Por qué el servicio lanza excepciones y no devuelve 404/409? | Para no saber nada de HTTP. Así se puede usar y probar sin la API. |
| ¿Por qué `"no-es-un-id"` da 404 y no 500? | `to_object_id` convierte un id mal formado en `None` = "no existe". |
| ¿Para qué exige `set_cups` que las tazas sigan siendo `previous_cups`? | Si alguien cambió la reserva entremedio, no la pisa: responde 409 "La reserva cambió". |
| ¿Qué hace `Depends(get_service)`? | La ruta **pide** el servicio y FastAPI se lo entrega. En las pruebas se reemplaza por uno con base de prueba. |

---

## 🚀 Para después: los retos resueltos

Todo lo nuevo está marcado en el código con `# 🚀 RETO`. Las pruebas de los retos van en `cafe_api/retos/`, **aparte**, para que la meta del profesor siga siendo `37 passed`.

```sh
python -m pytest retos -v      # → 14 passed
python src/seed.py --solo-carta   # para tener la cata en cafe_dev y probarla en /docs (también reinicia la carta)
```

### 1. PUT frente a PATCH · `PUT /reservations/{id}`

**La pregunta del profesor:** *¿qué campos debe exigir? ¿Y qué pasa con las existencias?*

| | PATCH | PUT |
|---|---|---|
| Significa | "Cambia **solo esto**." | "Deja la reserva **exactamente así**." |
| Cuerpo | Solo `cups` | **Todo**: `name`, `phone`, `sku`, `cups` (si falta uno → 422) |
| Campos de más | 422 (`extra="forbid"`) | 422 (`extra="forbid"`) |

**¿Qué pasa con las existencias?** Depende de si cambia el sku:

| Caso | Ejemplo | Qué se hace con las tazas |
|---|---|---|
| **Mismo sku** | 1 V60 → 2 V60 | Solo se descuenta la **diferencia** (1 más). |
| **Otro sku** | 2 V60 → 1 KYOTO | Se toma 1 de KYOTO y se **devuelven** 2 a V60. |
| **Falla una regla** | → PRENSA o KYOTO sin tazas | **409** y **nada cambia** (la reserva sigue en V60 con sus tazas). |

📂 **Dónde:** `schemas.py` (`ReservationPut`) · `service.py` (`replace_reservation`, `_cups_to_move`) · `reservations_repo.py` (`replace`) · `main.py` (`@app.put`).
🧠 **El orden importa:** primero se descuenta lo nuevo (si falla → 409 sin tocar nada), luego se reemplaza, y **solo al final** se devuelve lo viejo.

### 2. La cata del sábado como recurso · `/tastings`

**La pregunta del profesor:** *¿qué códigos devuelve cuando ya no quedan cupos?* → **409.** El pedido tiene buena forma (no es 422) y la cata existe (no es 404): es una **regla** ("solo 8 cupos") la que dice que no. Es lo mismo que "No quedan tazas".

| Método y ruta | Éxito | Errores |
|---|---|---|
| `GET /tastings` | 200 con la lista | |
| `GET /tastings/{code}` | 200 | 404 cata desconocida |
| `POST /tastings/{code}/registrations` | 201 con `id` | 422 datos inválidos o campo de más · 404 cata desconocida · **409 sin cupos** · 409 teléfono ya inscrito |
| `GET /tastings/{code}/registrations/{id}` | 200 | 404 |
| `DELETE /tastings/{code}/registrations/{id}` | 204 (devuelve el cupo) | 404 |

La cata sembrada: `SABADO` · "Cata del sábado" · $45.000 · **8 cupos**.
📂 **Dónde:** `tastings_repo.py` y `tasting_service.py` (archivos nuevos, con las mismas capas) · `schemas.py` · `main.py` · `seed.py` (`seed_tastings`).
🧠 **Lo que repetí del encuentro:**
- **Cupo atómico:** `$gte: 1` + `$inc: -1` en una sola operación, como las tazas. Así nunca baja de 0.
- **Índice único (cata, teléfono):** la base misma impide inscribirse dos veces, aunque lleguen dos pedidos a la vez. Si el índice frena el segundo, se devuelve el cupo.

### 3. Transacciones (investigado)

**Los dos problemas que señala el profesor:**
1. **Límite de 2 tazas con pedidos simultáneos.** Dos pedidos de la misma persona llegan al mismo tiempo. Los dos leen "lleva 0 tazas", los dos pasan la regla y la persona termina con 4.
2. **Descuento sin reserva.** Se descuentan las tazas y **después** falla el `insert` (por ejemplo, se cae la conexión): las tazas quedan descontadas sin ninguna reserva.

**Qué es una transacción:** agrupa varias operaciones en un "todo o nada". Si algo falla, **se deshace todo** (*rollback*); si todo sale bien, se confirma de una vez (*commit*).
```python
with client.start_session() as session:
    with session.start_transaction():
        ...  # descontar tazas y guardar la reserva, ambas con session=session
    # si algo lanzó una excepción dentro del with → rollback automático
```
- **Problema 2 (descuento sin reserva): la transacción lo resuelve directo.** Si el `insert` falla, el descuento se deshace solo.
- **Problema 1 (límite de 2 con pedidos simultáneos): la transacción sola NO basta.** Cada transacción trabaja sobre una "foto" de la base. Las dos ven "0 tazas", y cada una inserta **un documento distinto**, así que MongoDB no ve choque. Para que lo vea, las dos deben **escribir el mismo documento**, por ejemplo un contador por teléfono (`{"phone": ..., "cups": 0}`) que se actualiza con `$inc` y un filtro `{"cups": {"$lte": 2 - pedidas}}`. Entonces una de las dos choca (`WriteConflict`), se reintenta y esta vez ve el límite.

**Qué necesita el servidor:** un **conjunto de réplicas** (*replica set*), es decir, varios servidores Mongo que se copian entre sí; también puede ser **uno solo** configurado como réplica. Un MongoDB **suelto** (*standalone*) no admite transacciones.
🔎 **Lo comprobé en mi equipo:** `client.admin.command("hello")` devuelve `setName: None` → mi MongoDB es standalone. Atlas M0 sí es un replica set.
🛠️ **Lo que el código ya hace sin transacciones:** el `$gte` atómico evita pasarse de las tazas, y `update_cups` y `replace_reservation` **deshacen a mano** el descuento si el guardado falla.

### 4. `ci.yml` con servicio mongo

📂 `cafe_api/plantilla_ci/ci.yml`, basado en la plantilla del Encuentro 6:
- Levanta `mongo:8` como **servicio**, así las pruebas **corren** en GitHub en vez de salir *skipped*.
- Usa `working-directory` para correr todo dentro de `cafe_api`.
- Pasa por **Ruff** y luego por `pytest tests ejercicios retos`.
- **Falla si alguna prueba sale *skipped*** (omitida no es aprobada).

Para activarlo hay que copiarlo a la **raíz** del repositorio (GitHub solo lee `.github/workflows/` en la raíz):
```sh
mkdir -p .github/workflows && cp encuentros/07-contrato-rest/cafe_api/plantilla_ci/ci.yml .github/workflows/ci.yml
```

---

## 🗺️ Ruta sugerida por los archivos (todo dentro de `cafe_api/`)

| Orden | Archivo | Qué vas a ver |
|---|---|---|
| 0 | `requirements.txt`, `pytest.ini`, `.gitignore` | FastAPI, uvicorn, httpx, pymongo y pytest. `pythonpath = src tests`. |
| 1 | `gancho/servidor_ingenuo.py` + `pedido_3_tazas.sh` | 🎣 El servidor sin reglas acepta 3 tazas. |
| 2 | `src/connection.py` | La conexión del Encuentro 6, con el candado `_dev` / `test_<uuid>`. |
| 3 | `src/seed.py` | La carta de hoy: V60 20, KYOTO 15, SIPHON 15, PRENSA 0 (+ 🚀 la cata). |
| 4 | `src/schemas.py` | Los contratos de entrada y salida (Pydantic). 🫵 V2 y V4. |
| 5 | `src/errors.py` | Las dos formas de decir que no: `NotFoundError` y `BusinessRuleError`. |
| 6 | `src/products_repo.py`, `src/reservations_repo.py` | Los que hablan con MongoDB. 🫵 V3 (`reserve`). |
| 7 | `src/service.py` | Las reglas del café. 🫵 V1 y V3. |
| 8 | `src/main.py` | Las rutas delgadas y la traducción a 404 y 409. 🫵 V1. |
| 9 | `tests/` | 🧭 Los ejemplos guiados (8 pruebas). |
| 10 | `ejercicios/test_v1…v4` | 🔴→🟢 Las pruebas de cada vuelta. |
| 11 | 🚀 `src/tastings_repo.py`, `src/tasting_service.py`, `retos/`, `plantilla_ci/` | Los retos "Para después". |

## 📏 Salidas esperadas (verificadas el 7 dic 2026)

Con Python 3.12, FastAPI, pytest 9.2 y MongoDB 9.0.8.

| Comando (desde `cafe_api/`) | Antes de los TODO | Después (mi solución) |
|---|---|---|
| `python -m pytest tests` | `8 passed` | `8 passed` |
| `python -m pytest ejercicios` | `14 failed, 15 passed` | `29 passed` |
| `python -m pytest` | `14 failed, 23 passed` | **`37 passed`** |
| `python -m pytest retos` | (no existía) | `14 passed` |
| `python -m pytest` **sin** `MONGO_URI` | `skipped` ⏭️ | `skipped` ⏭️ (no cuentan como aprobadas) |
| `python -m ruff check .` | `All checks passed!` | `All checks passed!` |

Con la API real sobre la carta recién sembrada:

| Pedido | Antes de los TODO | Después |
|---|---|---|
| `GET /preparations/V60` | 404 `Not Found` (no hay ruta) ❌ | **200** ✅ |
| `POST` sku `CHEMEX` | **500** ❌ | **404** `No existe la preparación 'CHEMEX'` ✅ |
| `POST` `"phone": "12345"` | 201 ❌ | **422** ✅ |
| `POST` 1 taza de PRENSA | 201 y tazas en −1 😱 | **409** `no se reserva` ✅ |
| `POST` 3 tazas de V60 | 409 ✅ (ya venía) | 409 ✅ |
| `PATCH` `{"cups": 1, "price": 1}` | 200 (ignora `price`) ❌ | **422** ✅ |
| `DELETE` una reserva | 204 ✅ | 204 ✅ (y ahora **probado** con el estado) |

## 📖 Palabras clave

- **API:** la "ventanilla" de un programa: recibe pedidos de otros programas y responde.
- **HTTP:** el idioma de la web. Cada pedido tiene **método**, **ruta**, a veces **cuerpo** (JSON), y la respuesta trae un **código de estado**.
- **REST:** organizar la API alrededor de **recursos** (`/preparations`, `/reservations`, `/tastings`) y usar los métodos HTTP sobre ellos.
- **Métodos:** `GET` leer · `POST` crear · `PATCH` cambiar una parte · `PUT` reemplazar todo · `DELETE` borrar.
- **Contrato:** el acuerdo de qué se envía y qué se responde. Si cambia de forma incompatible, se rompen quienes usan la API → **versionar**.
- **Escalera de Richardson:** niveles 0 a 3 de madurez REST. Hoy llegamos al **nivel 2** (verbos + códigos).
- **Pydantic / `BaseModel` / `Field`:** clases que describen y **validan** la forma de un dato. `extra="forbid"` prohíbe campos de más.
- **`response_model`:** el esquema de **salida**: FastAPI filtra y comprueba lo que devuelve la ruta.
- **`Depends` / `dependency_overrides`:** la ruta **pide** el servicio; en las pruebas se reemplaza (como el mock del Encuentro 3).
- **`exception_handler`:** convierte una excepción de Python en una respuesta HTTP (`NotFoundError` → 404, `BusinessRuleError` → 409).
- **Servicio / Repositorio / Ruta delgada:** reglas / guardar y leer / recibir y traducir.
- **Operación atómica:** una sola operación que revisa **y** cambia, sin que otro pedido se meta en medio (`$gte` + `$inc`).
- **`matched_count`:** el "recibo": cuántos documentos cumplieron el filtro. 0 = no se descontó nada.
- **Índice único:** la base impide dos documentos con el mismo valor (sku, o cata + teléfono).
- **Transacción:** varias operaciones como "todo o nada". En MongoDB necesita un **replica set**.
- **`find_one_and_update` / `_replace` / `_delete`:** leen y cambian (o reemplazan, o borran) en **una sola** operación.
- **`ObjectId`:** el `_id` de MongoDB. En la API viaja como texto (`"id"`).
- **`TestClient`:** cliente HTTP de prueba que llama a la API **sin** levantar uvicorn.
- **Persistido:** lo que **quedó guardado** en la base, no lo que dice la respuesta.
- **`curl`:** pedidos HTTP desde la terminal. `-X` método · `-H` encabezado · `-d` cuerpo · `-i` muestra el código · `-s` silencioso.
- **CI (GitHub Actions):** un robot que corre Ruff y las pruebas en cada `push`. Con `services: mongo` las pruebas de base de datos sí corren.

---

# Encuentro 7 · Contrato REST, validación y flujo HTTP

**Pregunta del día:** si la regla vive solo en la página, ¿qué pasa cuando alguien le escribe directo al servidor?

También puedes ver el material en el navegador: https://live.maikoldiaz.dev/backend-python/07/material/

Continuamos con el inventario del encuentro 6, ahora como la carta del Café La Ladera: la colección `products`, el `sku` y las `existencias` (tazas de hoy). Python 3.11 o posterior.

| Carpeta | Uso |
| --- | --- |
| `cafe_api/` | La API del café con FastAPI: rutas, esquemas, servicio con las reglas, repositorios y pruebas HTTP. Su `README.md` explica cómo prepararla y qué completar |

Los comandos se ejecutan **desde dentro de `cafe_api/`**. Necesitas MongoDB y la variable `MONGO_URI`, igual que en el encuentro anterior (Docker, Atlas M0 o Codespaces: https://codespaces.new/maikoldiaz/estudia-backend-python?quickstart=1).
