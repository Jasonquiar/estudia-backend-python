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
