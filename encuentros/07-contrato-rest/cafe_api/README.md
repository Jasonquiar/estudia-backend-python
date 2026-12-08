> **📝 MIS NOTAS** · Encuentro 7 · 7 dic 2026
> Mis notas completas (qué enseña, la dinámica de la clase, la ruta por los archivos, las salidas esperadas y el glosario) están en el README de la carpeta de arriba: `../README.md`.
> Aquí solo dejo el **orden de trabajo** y lo que hace cada código de estado. Debajo de la línea, el material del profesor sin cambios.

### 📝 Mi orden de trabajo en clase

1. **Terminal 1** (el servidor; se queda ocupada):
   ```sh
   source .venv/bin/activate && export MONGO_URI=mongodb://localhost:27017
   python src/seed.py --solo-carta          # → Base cafe_dev: 4 preparaciones y 0 reservas
   uvicorn main:app --app-dir src --reload  # → Uvicorn running on http://127.0.0.1:8000
   ```
2. **Terminal 2** (curl y pruebas; mismo `source` y `export`):
   ```sh
   curl -s localhost:8000/preparations      # → lista de 4 (PRENSA, V60, KYOTO, SIPHON: por precio)
   python -m pytest tests                   # → 8 passed
   python -m pytest ejercicios -v           # → 14 failed, 15 passed al empezar
   ```
3. **Una vuelta a la vez:** `python -m pytest ejercicios/test_v1_contrato_get.py -v` → completar los `# TODO (V1)` → repetir hasta 🟢. Luego V2, V3, V4.
4. Al final: `python -m pytest tests ejercicios` (todo verde) y `python -m ruff check .`
5. ✅ **Hecho el 7 dic 2026:** `37 passed` y Ruff limpio. La tabla "Estado de cada pieza" está llena en `../README.md`.

### 📝 🚀 Mis retos "Para después" (marcados con `# 🚀 RETO` en el código)

| Reto | Dónde | Cómo probarlo |
|---|---|---|
| PUT frente a PATCH | `PUT /reservations/{id}` en `src/main.py`, `service.replace_reservation` | `python -m pytest retos/test_reto_put.py -v` |
| La cata del sábado | `/tastings` · `src/tastings_repo.py`, `src/tasting_service.py` | `python -m pytest retos/test_reto_catas.py -v` (en `/docs`, antes `python src/seed.py --solo-carta`) |
| Transacciones | Explicado en `../README.md` (mi Mongo es standalone: no las admite) | Investigado, no ejecutado |
| `ci.yml` con mongo | `plantilla_ci/ci.yml` | Copiarlo a `.github/workflows/` en la raíz |

Las pruebas de los retos van **aparte** (`python -m pytest retos` → `14 passed`), para que `python -m pytest` siga dando la meta del profesor: `37 passed`.

### 📝 Chuleta de códigos

| Código | Quién lo decide | Ejemplo de hoy |
|---|---|---|
| **422** | Pydantic (`schemas.py`), **antes** de la ruta | `"cups": "dos"`, teléfono `12345` |
| **404** | El servicio lanza `NotFoundError` | sku `CHEMEX`, reserva que no existe |
| **409** | El servicio lanza `BusinessRuleError` | 3 tazas, PRENSA, sin tazas |
| **201 / 200 / 204** | La ruta (`status_code=`) | crear / leer o cambiar / borrar |

---

# cafe_api · el contrato REST del Café La Ladera

**Pregunta del día:** si la regla vive solo en la página, ¿qué pasa cuando alguien le escribe directo al servidor?

Desde hoy el inventario de la tienda es **la carta del café**: la misma colección `products`, el mismo `sku`, y lo que en el encuentro anterior era `existencias` ahora es `cups_available`: las **tazas disponibles hoy** (el mismo `$inc`). La API recibe reservas y responde con un código que significa algo.

## La carta y las reglas

| sku | Preparación | Precio | ¿Se reserva? (`reservable`) | Tazas de hoy (`cups_available`) |
| --- | --- | --- | --- | --- |
| `V60` | V60 | $9.000 | sí | 20 |
| `KYOTO` | Kyoto drip | $12.000 | sí | 15 |
| `SIPHON` | Siphon | $14.000 | sí | 15 |
| `PRENSA` | Prensa francesa | $5.000 | no | 0 |

Máximo **2 tazas por persona** al día (se suman por teléfono) y **50 tazas** al día entre las preparaciones que se reservan. Las claves del JSON (`name`, `description`, `price`, `reservable`; en las reservas, `name`, `phone`, `cups`) están en inglés y son las mismas que usa la página del café.

## El contrato

| Método y ruta | Éxito | Errores |
| --- | --- | --- |
| `GET /preparations` | 200 con la lista | |
| `GET /preparations/{sku}` | 200 | 404 sku desconocido |
| `POST /reservations` | 201 con `id` | 422 datos inválidos · 404 sku desconocido · 409 regla del café |
| `GET /reservations/{id}` | 200 | 404 (también si el id está mal formado) |
| `PATCH /reservations/{id}` | 200 | 422 si trae un campo que no es `cups` · 404 reserva inexistente o id mal formado · 409 si rompe una regla o la reserva cambió |
| `DELETE /reservations/{id}` | 204 | 404 |

- **422**: el dato no tiene la forma del contrato (Pydantic lo detiene antes de la ruta).
- **404**: el recurso no existe.
- **409**: el dato es válido, pero una regla del café lo rechaza (3 tazas, prensa francesa, sin tazas).
- Los 404 y 409 llevan `{"detail": "..."}` en español.

## Cómo está organizado

```
src/connection.py          MONGO_URI y MONGO_DB (por defecto cafe_dev); solo escribe en bases _dev o test_<uuid>
src/products_repo.py       la carta: find_by_sku, reserve (con $inc) y release
src/reservations_repo.py   las reservas: guardar y leer
src/service.py             ReservationService: TODAS las reglas del café; lanza NotFoundError o BusinessRuleError
src/schemas.py             Pydantic: ReservationIn, ReservationOut, PreparationOut, ReservationPatch
src/main.py                FastAPI: rutas delgadas que traducen las excepciones a 404 y 409
src/seed.py                siembra la carta de hoy y unas reservas de ejemplo
tests/                     los ejemplos guiados, con la API real y una base test_<uuid>
ejercicios/                tu turno de cada vuelta (busca los # TODO en src/ y en ejercicios/)
gancho/                    el servidor «ingenuo» de la apertura (sin reglas) y el pedido de 3 tazas
```

## Preparar el entorno

Necesitas MongoDB (Docker `mongo:8` o Atlas M0; en Codespaces ya está). Desde la carpeta `cafe_api`:

```sh
export MONGO_URI=mongodb://localhost:27017      # PowerShell: $env:MONGO_URI = "mongodb://localhost:27017"
python3 -m venv .venv
source .venv/bin/activate                        # PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python src/seed.py --solo-carta                  # la carta de hoy en la base cafe_dev (V60 20, KYOTO 15, SIPHON 15, PRENSA 0)
uvicorn main:app --app-dir src --reload          # http://127.0.0.1:8000/docs
```

Abre una **segunda terminal, también dentro de `cafe_api`** (y con el entorno activado), para `curl` y `pytest`. Comprueba que todo funciona:

```sh
curl -s localhost:8000/preparations              # una lista con 4 preparaciones
```

(`python src/seed.py` sin opciones agrega además 6 reservas de ejemplo y descuenta sus tazas.)

En Codespaces, el puerto 8000 se abre con el aviso de puertos y `/docs` se ve en el navegador.

## Las pruebas

```sh
python -m pytest tests            # los ejemplos guiados: pasan desde el inicio
python -m pytest ejercicios       # los de tu turno: fallan hasta que completes cada # TODO
python -m ruff check .
```

Sin `MONGO_URI` las pruebas salen *skipped* con su motivo: **omitida no es aprobada**. Cada prueba crea su base `test_<uuid>` y la borra al final, así que puedes correrlas dos veces seguidas.

## Las cuatro piezas de hoy

1. **Vuelta 1.** `GET /preparations/{sku}` con 404 y los esquemas en `/docs` (`ejercicios/test_v1_contrato_get.py`).
2. **Vuelta 2.** `ReservationIn` con `name` y `phone` validados (`ejercicios/test_v2_validacion_post.py`).
3. **Vuelta 3.** La prensa que no se reserva y los `cups_available` con `matched_count` en el servicio, con las rutas delgadas (`ejercicios/test_v3_reglas_409.py`).
4. **Vuelta 4.** `ReservationPatch` con `extra="forbid"` y la prueba del `DELETE` que compara respuesta y estado persistido (`ejercicios/test_v4_estado_http.py`).

## Para después

- **PUT frente a PATCH.** Haz un `PUT /reservations/{id}` que reemplace la reserva completa. ¿Qué campos debe exigir? ¿Y qué pasa con las existencias?
- **La cata del sábado como recurso.** `/tastings` con 8 cupos y $45.000 por persona: ¿qué códigos devuelve cuando ya no quedan cupos?
- **Transacciones.** Dos pedidos simultáneos de la misma persona podrían pasar el límite de 2 tazas, y si falla el `insert` después de descontar quedan tazas descontadas sin reserva. Averigua por qué una transacción de MongoDB lo resolvería y qué necesita el servidor para admitirlas (un conjunto de réplicas).
- **`ci.yml` con servicio `mongo`**, como el del encuentro anterior, para que GitHub Actions corra estas pruebas (y que no queden *skipped*).

## Estado de cada pieza (cópialo a tu README)

| Pieza | Estado (ejecutado / simulado / pendiente) |
| --- | --- |
| GET de la carta con 404 | |
| POST con 422 | |
| Reglas en el servicio, 409 | |
| PATCH, DELETE y pruebas de estado | |
