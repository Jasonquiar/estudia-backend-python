> **📝 MIS NOTAS** · Encuentro 6 · CRUD, índices y acceso mediante ODM · 2 dic 2026
> Este bloque lo escribí yo para estudiar. Debajo de la línea está el material original del profesor, sin cambios.

## 📝 ¿De qué trata este curso? (explicado para alguien nuevo)

Cuando usas una app (pedir un domicilio, reservar una cita, comprar en línea) ves botones y pantallas. Eso es el **frontend**. Detrás hay un programa que recibe tus pedidos, decide si se pueden hacer y guarda la información. Eso es el **backend**, y es lo que aprendemos a construir en este curso, usando **Python**.

Al final del curso cada persona tiene **su propio proyecto**: una API pequeña con **reglas de negocio**, **pruebas automáticas**, **integración continua** y una **base de datos** (MongoDB), ordenada en capas que puedas explicar.

## 📝 ¿Qué enseña este Encuentro 6?

**La pregunta del día:** *¿cómo sabes que se guardó, y qué te dijo cada operación que hizo?*

En el Encuentro 5 aprendimos a **dar forma** a los documentos. Ahora hacemos las cuatro operaciones básicas, **CRUD**: **C**reate (crear), **R**ead (leer), **U**pdate (actualizar) y **D**elete (borrar). Y aprendemos a **no creerle a un `print("guardado")`**: cada operación de MongoDB devuelve un **recibo**, y la única prueba honesta es **leer la base con otra conexión**.

🧾 **Analogía:** cuando pagas en una tienda, no basta con que el cajero diga "listo". Pides el **recibo**, y el recibo dice exactamente qué se cobró. En MongoDB los recibos son `InsertOneResult`, `UpdateResult` y `DeleteResult`.

| Idea | Qué significa | Dónde |
|---|---|---|
| 🧾 **El recibo** | `matched_count` (¿lo encontró?), `modified_count` (¿lo cambió?), `deleted_count` (¿lo borró?) | `scripts/03_resultados.py` |
| 🤥 **"Guardado" sin evidencia** | Un `print` no prueba nada. Un update con un id equivocado **no da error**: devuelve `matched 0` | `scripts/01*`, `02` |
| 🆔 **Id inexistente vs. mal formado** | Inexistente → `None` o `matched 0`, sin error. Mal formado (`"abc123"`) → `InvalidId` antes de llegar a la base | `03_resultados.py` |
| 📇 **Índice y `explain()`** | El índice es como el índice de un libro. `explain()` dice si MongoDB recorrió todo (`COLLSCAN`) o usó el índice (`IXSCAN`) | `scripts/04_explain.py` |
| 🧩 **Driver vs. ODM** | **PyMongo** (driver): hablas directo con la base, sin validación. **MongoEngine** (ODM): una clase declara los campos y **valida antes de guardar** | `05_odm.py`, `products_odm.py` |
| 🧪 **Base aislada** | Cada prueba usa su propia base `test_<uuid>` que empieza vacía y se borra al final | `tests/conftest.py` |
| 🟢❌ **Falso positivo** | Una prueba que pasa aunque el código esté roto | `caza_falsos_positivos/` |

## 🖥️ Mi entorno

Igual que en el Encuentro 5: uso el **MongoDB 9 de Windows** (no el contenedor del curso), así que **no** hace falta `docker compose`. En cada terminal nueva:
```sh
cd ~/proyectos/EstudIA/estudia-backend-python/encuentros/06-crud-e-indices
source .venv/bin/activate                    # el .venv de ESTE encuentro (PyMongo, MongoEngine, pytest, ruff)
export MONGO_URI=mongodb://localhost:27017
```
💡 Si VS Code marca `Cannot find module "bson"`, es porque el editor usa otro Python. Se arregla con **Ctrl+Shift+P → "Python: Select Interpreter"** y eligiendo `encuentros/06-crud-e-indices/.venv`.

## ✅ Paso a paso: cómo lo fuimos resolviendo (2 dic 2026)

Para cada paso: **1)** lee qué hace, **2)** escribe tu predicción, **3)** ejecuta y **4)** compara. Cada script tiene comentarios `# 📝` con la explicación y la salida que obtuve.

### Paso 0 · Preparar el entorno (una sola vez)
```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r inventario_mongo/requirements.txt ruff
```

### Paso 1 · ¿Se guardó? (`inventario_mongo/scripts/`)
```sh
cd inventario_mongo/scripts
python 00_preparar_gancho.py && python 01_guardado_en_lista.py && python 01b_leer_despues.py
```
🤔 **Predicción:** si dice "3 productos guardados", ¿cuántos hay en la base?
```text
3 productos guardados
En la base hay 0 de los 3 productos      ← ¡se guardaron en una lista de Python, no en MongoDB!
```
Con `01c_guardado_en_mongo.py` (`insert_many`) el testigo ya encuentra **3 de 3**.

```sh
python 02_update_id_equivocado.py
```
```text
actualizado                                  ← mentira: nadie leyó el recibo
matched_count = 0 · modified_count = 0       ← el recibo dice la verdad
existencias reales: 10
```
💡 **Lección 1:** un update con un id que no existe **no da error**. Hay que leer `matched_count`.

### Paso 2 · La tabla de recibos
```sh
python 03_resultados.py
```

| Operación | Recibo |
|---|---|
| cambiar 10 → 7 | matched **1** · modified **1** |
| repetir 7 | matched **1** · modified **0** (lo encontró, pero ya era 7) |
| id que no existe | matched **0** · modified **0** (sin error) |
| buscar con el id como texto | `None` |
| `ObjectId("abc123")` | `InvalidId` |
| delete / delete otra vez | deleted **1** / deleted **0** |

### Paso 3 · Índices con `explain()`
```sh
python 04_explain.py
```
```text
5000 productos: sin índice ('COLLSCAN', 5000 examinados) · con índice ('IXSCAN', 1 examinado)
20 productos:   sin índice ('COLLSCAN', 20 examinados)   · con índice ('IXSCAN', 1 examinado)
```
💡 **Lección 2:** mira `totalDocsExamined` y no los milisegundos, porque el tiempo cambia en cada corrida. Con 20 documentos el índice no se nota.

### Paso 4 · Driver vs. ODM
```sh
python 05_odm.py    # MongoEngine: ValidationError ANTES de tocar la base si existencias = -3
python 06_async.py  # PyMongo asíncrono: mismo recibo, con async/await
```
⚠️ En el ODM, `update_one` devuelve cuántos **coincidieron**, no cuántos **cambiaron**. Para ver `modified` hay que pedir `full_result=True`.

### Paso 5 · Pruebas de integración con base aislada
```sh
cd ..                       # inventario_mongo/
python -m pytest -v -rs     # → 7 passed (contra MongoDB real)
```
Sin `MONGO_URI` saldrían **skipped**. Un *skipped* **no** es un *passed*: esa prueba no se ejecutó.

### Paso 6 · 🫵 Ejercicios por vueltas (desde `inventario_mongo/`)

**V1 · `restock` y `delete`** en [inventario_mongo/ejercicios/inventory_tasks.py](inventario_mongo/ejercicios/inventory_tasks.py)
```python
def restock(self, product_id, cantidad):
    return self.collection.update_one({"_id": ObjectId(product_id)}, {"$inc": {"existencias": cantidad}})

def delete(self, product_id):
    return self.collection.delete_one({"_id": ObjectId(product_id)})
```
- `$inc` **suma** (10 + 5 = 15) y `$set` **reemplaza**. Para "llegaron 5 cajas" se usa `$inc`: la suma la hace la base, y así dos reabastecimientos al mismo tiempo no se pisan.
- Se **devuelve** el recibo para que quien llama pueda comprobarlo.
- `python -m pytest ejercicios/test_v1_crud.py -v -rs` → **5 passed**.

**V2 · persistencia** en [inventario_mongo/ejercicios/test_v2_persistencia.py](inventario_mongo/ejercicios/test_v2_persistencia.py)
1. Crear un producto con 10 existencias (`insert_one`) y guardar su `_id`.
2. `restock(5)` y comprobar el recibo: `(1, 1)`.
3. Abrir **otra conexión** (`new_client`) y leer el producto desde ahí, dentro de `try/finally` para cerrarla siempre.
4. Comprobar que dice **15**.
- Corrida 1: **1 passed** · corrida 2: **1 passed**. Pasa dos veces seguidas porque cada corrida usa una base nueva.

**V3 · ¿índice en `existencias`?** (`python ejercicios/indice_existencias.py`)

| | Sin índice | Con índice | Devueltos |
|---|---|---|---|
| 5.000 productos | COLLSCAN · **5.000** examinados | IXSCAN · **157** examinados | 157 |
| 20 productos | COLLSCAN · **20** examinados | IXSCAN · **1** examinado | 1 |

**Decisión:** el índice **se justifica cuando hay miles** de productos: examina 157 en vez de 5.000, solo los que devuelve. Con 20 productos no vale la pena, porque recorrer 20 es instantáneo y cada índice ocupa espacio y hace más lentas las escrituras.

**V4 · driver u ODM** (`python ejercicios/odm_gemelo.py`): el mismo producto con nombre de 1 letra:
```text
ODM: ValidationError antes de tocar la base: ['nombre']   → 0 documentos
PyMongo: se guardó                                       → 1 documento (¡dato inválido en la base!)
```

### Paso 7 · 🫵 La práctica: reservas del coworking (`practica_coworking/`)
Completamos `get`, `set_slot` y `cancel` en [practica_coworking/bookings_repo.py](practica_coworking/bookings_repo.py), copiando el patrón de `src/products_repo.py`:

| Método | Operación de MongoDB | Devuelve |
|---|---|---|
| `get(id)` | `find_one({"_id": ObjectId(id)})` | la reserva o `None` (`InvalidId` si el id está mal formado) |
| `set_slot(id, slot)` | `update_one(..., {"$set": {"slot": slot}})` | el `UpdateResult` |
| `cancel(id)` | `delete_one(...)` | el `DeleteResult` |

```sh
cd ../practica_coworking
python -m pytest -q                      # con MONGO_URI → 7 passed (MongoDB real)
env -u MONGO_URI python -m pytest -q     # sin MONGO_URI → 7 passed (doble en memoria)
python dos_accesos.py
```
`dos_accesos.py` compara la misma reserva con PyMongo y con MongoEngine:
```text
Horario «mañana»   → PyMongo: se guarda           · MongoEngine: ValidationError en ['slot']
Mismo horario      → PyMongo: matched 1 modified 0 · MongoEngine: devuelve 1 (solo coincidencias)
Reserva repetida   → PyMongo: DuplicateKeyError   · MongoEngine: NotUniqueError
```

### Paso 8 · Caza de falsos positivos
```sh
cd ../inventario_mongo/caza_falsos_positivos
bash cazar.sh
```
```text
1. repositorio correcto → 4 passed
2. repositorio ROTO     → 4 passed   😱 las pruebas débiles no detectan nada
3. pruebas fuertes con el ROTO → 5 failed, 2 passed   ✅ sí lo detectan
```
Por qué pasa cada prueba débil (explicado en [test_debiles.py](inventario_mongo/caza_falsos_positivos/test_debiles.py)):
- **(a)** revisa una lista de Python y no la base.
- **(b)** mira `modified_count` pero nunca el valor real.
- **(c)** cuenta en una base compartida que ya tenía datos viejos.
- **(d)** `pytest.raises(Exception)` acepta cualquier error, incluso un typo.

## 📦 Mi entregable (la plantilla `ejercicios/README_plantilla.md`, llena)

### Las 4 piezas
- **V1 · `restock` y `delete`:** `restock` devuelve un `UpdateResult`: **(1, 1)** si el id existe, **(0, 0)** si no existe (sin error) e `InvalidId` si el id está mal formado. `delete` devuelve un `DeleteResult`: `deleted_count` **1** la primera vez y **0** la segunda, e `InvalidId` si el id está mal formado.
- **V2 · persistencia:** después del `restock` abrí **otro cliente** con `new_client(MONGO_URI)`, leí el producto en la base aislada `test_<uuid>` y comprobé `existencias == 15`. Cerré el cliente en un `finally`. Pasa dos veces seguidas.
- **V3 · índice en `existencias`:** con 5.000 productos, 5.000 → 157 documentos examinados; con 20 productos, 20 → 1. **Decisión:** lo crearía solo si el inventario crece a miles de productos; con muestras pequeñas no se justifica.
- **V4 · driver u ODM:** con el nombre de 1 letra, el ODM lanzó `ValidationError` y no guardó nada; PyMongo guardó el dato inválido.

### Decisión driver / ODM
Elijo: **MongoEngine** (ODM).
Motivo: valida los campos antes de tocar la base, así que un dato inválido nunca llega a guardarse. Lo que esconde (`update_one` devuelve solo coincidencias) lo compenso usando `full_result=True` cuando necesito saber si algo cambió.

### Estado
| Pieza | Estado | Evidencia |
| --- | --- | --- |
| V1 | ejecutado | `pytest ejercicios/test_v1_crud.py` → 5 passed (MongoDB 9 local) |
| V2 | ejecutado | `pytest ejercicios/test_v2_persistencia.py` → 1 passed, dos corridas seguidas |
| V3 | ejecutado | `indice_existencias.py` → 5000→157 y 20→1 documentos examinados |
| V4 | ejecutado | `odm_gemelo.py` → ODM: 0 documentos · PyMongo: 1 documento |

### ⬜ Pendiente (me toca a mí): **Tu proyecto**
El CRUD de **mi** entidad con cada efecto comprobado, `tests/test_integracion.py` con base aislada y lectura con un cliente nuevo, un índice justificado con `explain()` y el estado en el README de mi repositorio. Para la CI, `plantilla_ci/ci.yml` trae un servicio `mongo` listo para copiar.

## 📝 Palabras clave

- **CRUD:** Create, Read, Update, Delete. En PyMongo: `insert_one`, `find_one`, `update_one` y `delete_one`.
- **`$set` / `$inc`:** `$set` pone un valor (reemplaza); `$inc` suma una cantidad (o resta, si es negativa).
- **`matched_count` / `modified_count` / `deleted_count`:** cuántos encontró, cuántos cambió y cuántos borró.
- **`InvalidId`:** el error que lanza `ObjectId("texto")` cuando el texto no tiene forma de id.
- **Índice:** una estructura que permite encontrar documentos sin recorrerlos todos. **`COLLSCAN`** = recorrió toda la colección; **`IXSCAN`** = usó un índice.
- **`explain()`:** pide a MongoDB el plan de una consulta. `totalDocsExamined` = cuántos documentos miró.
- **Driver:** la librería que habla directo con la base (PyMongo). **ODM:** una capa encima que mapea documentos a clases y valida (MongoEngine).
- **Síncrono / asíncrono:** el síncrono espera cada respuesta; el asíncrono (`async`/`await`) puede atender otras cosas mientras espera.
- **Base aislada:** una base `test_<uuid>` propia de cada prueba, que empieza vacía y se borra al terminar.
- **Doble en memoria (fake):** un objeto que imita la API de PyMongo sin ser MongoDB. Sirve para practicar, pero **no prueba persistencia**.
- **Falso positivo:** una prueba en verde que no detecta un error real.

---

# Encuentro 6 · CRUD, índices y acceso mediante ODM

**Pregunta del día:** ¿cómo sabes que se guardó, y qué te dijo cada operación que hizo?

También puedes ver el material en el navegador, con las salidas preparadas: https://live.maikoldiaz.dev/backend-python/06/material/

Continuamos con el inventario del encuentro 5: la base `tienda_dev`, la colección `products` y los campos `sku`, `nombre` y `existencias`. Python 3.11 o posterior.

| Carpeta | Uso |
| --- | --- |
| `inventario_mongo/` | CRUD con PyMongo (`src/products_repo.py`), la misma entidad con MongoEngine (`src/products_odm.py`), scripts de cada paso y `tests/test_integracion.py` con una base aislada |
| `inventario_mongo/caza_falsos_positivos/` | Cuatro pruebas que pasan aunque el repositorio esté roto, y las que sí lo detectan |
| `inventario_mongo/ejercicios/` | Los ejercicios por vueltas: `inventory_tasks.py` (restock y delete por completar), pruebas V1 y V2, `indice_existencias.py`, `odm_gemelo.py` y `README_plantilla.md` para tu entregable |
| `practica_coworking/` | La práctica: las reservas del coworking del encuentro 5, con tres métodos por completar y 7 pruebas |
| `doble_en_memoria/` | Un doble que imita los resultados de PyMongo para practicar en el navegador. **No es MongoDB** |
| `plantilla_ci/` | `ci.yml` con un servicio `mongo` para copiar a tu repositorio, y la versión sin servicio |

Cada carpeta funciona sola. Los comandos se ejecutan **desde dentro de la carpeta** que se indica.

## Preparar el entorno

Necesitas un MongoDB. Opción A, Docker, desde la **raíz del repositorio** (donde está `compose.yaml`; si ya lo encendiste en el encuentro 5, sigue ahí con sus datos):

```sh
docker compose up -d
export MONGO_URI=mongodb://localhost:27017
```

Opción B, Atlas M0 (lista de IP y usuario de base de datos con datos de prueba): copia la cadena de conexión en `MONGO_URI`. **Nunca pongas una URI con contraseña dentro del repositorio.**

En PowerShell: `$env:MONGO_URI = "mongodb://localhost:27017"`.

```sh
python3 -m venv .venv
source .venv/bin/activate      # PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r inventario_mongo/requirements.txt
```

Para detener MongoDB al terminar: `docker stop mongo-clase`.

## 1. ¿Se guardó?

```sh
cd inventario_mongo/scripts
python 00_preparar_gancho.py       # deja vacía la colección hook_products (no toca products)
python 01_guardado_en_lista.py     # 3 productos guardados... ¿dónde?
python 01b_leer_despues.py         # un proceso y un cliente nuevos: ¿qué hay en la base?
python 00_preparar_gancho.py
python 01c_guardado_en_mongo.py
python 01b_leer_despues.py
python 02_update_id_equivocado.py  # dice «actualizado»: ¿se actualizó?
```

Antes de ejecutar cada uno, escribe qué esperas ver. Todo se hace en la base `tienda_dev` (o la que elijas con `MONGO_DB`, siempre terminada en `_dev`) y en colecciones propias del encuentro (`hook_products`, `crud_demo`, `explain_5000`, `explain_20`, `odm_products`, `async_products`); `products` no se toca. La conexión y la validación de la base están en `src/connection.py`: exige `MONGO_URI`, respeta `MONGO_DB`, comprueba la conexión y solo escribe o borra en bases `<proyecto>_dev` o `test_<uuid>` (también con MongoEngine, que toma la base de la URI si la trae).

## 2. Lo que devuelve cada operación

```sh
python 03_resultados.py
```

`matched_count`, `modified_count`, `deleted_count`, un id que no existe (`None`) y un id mal formado (`InvalidId`). Completa tu tabla antes de ver la salida.

## 3. Índices y `explain()`

```sh
python 04_explain.py
```

Siembra 5.000 y luego 20 productos (`src/seed_data.py`) y muestra el plan y los documentos examinados sin índice y con índice. Con 20 documentos no hay una mejora que se pueda medir. El tiempo varía de una corrida a otra; `totalDocsExamined`, no.

## 4. Driver y ODM

```sh
python 05_odm.py        # MongoEngine
python 06_async.py      # PyMongo Async (AsyncMongoClient)
```

Motor es un driver asíncrono y MongoEngine es un ODM. Motor está deprecado a favor de PyMongo Async.

## 5. Prueba de integración con datos aislados

```sh
cd ..                   # inventario_mongo/
python -m pytest -v -rs
```

Con `MONGO_URI` definida corren las 7 pruebas contra una base `test_<uuid>` que se borra al final. Sin `MONGO_URI` salen **skipped**, no **passed**: no se ejecutaron.

## 6. Práctica: reservas de un coworking

```sh
cd ../practica_coworking
python -m pytest -q     # con el esqueleto: 7 fallan
```

Completa `get`, `set_slot` y `cancel` en `bookings_repo.py`. Después, `python dos_accesos.py` (con `MONGO_URI`) compara la misma reserva con PyMongo directo y con MongoEngine. Sin `MONGO_URI` las pruebas usan el doble en memoria (no prueba persistencia); con `MONGO_URI`, MongoDB real.

## 7. Caza de falsos positivos

```sh
cd ../inventario_mongo/caza_falsos_positivos
bash cazar.sh
```

## Ejercicios por vueltas

Desde dentro de `inventario_mongo/`, con `MONGO_URI` definida:

```sh
python -m pytest ejercicios/test_v1_crud.py -v -rs          # V1: completa restock y delete en ejercicios/inventory_tasks.py
python -m pytest ejercicios/test_v2_persistencia.py -v -rs  # V2: completa la prueba (debe pasar dos veces seguidas)
python ejercicios/indice_existencias.py                     # V3: lee totalDocsExamined y decide en tu README
python ejercicios/odm_gemelo.py                             # V4: el mismo producto inválido con ODM y con PyMongo
```

Con el esqueleto las pruebas fallan; sin `MONGO_URI` salen **skipped**. `ejercicios/README_plantilla.md` es la sección que copias a tu README (4 piezas, decisión driver/ODM y estado).

Sin instalar nada: abre el repositorio en Codespaces, https://codespaces.new/maikoldiaz/estudia-backend-python?quickstart=1

## Tu proyecto

CRUD de tu entidad con cada efecto comprobado, `tests/test_integracion.py` con base aislada y lectura con un cliente nuevo, un índice justificado con `explain()` (o la razón de por qué tu muestra no alcanza) y, en tu README, qué está ejecutado, qué simulado y qué pendiente.
