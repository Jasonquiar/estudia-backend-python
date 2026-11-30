# Encuentro 5 · Documentos, colecciones y diseño de persistencia

**Pregunta del día:** si el proveedor cambia de teléfono, ¿qué debe decir la orden de hace un mes?

También puedes ver el material en el navegador, con las salidas preparadas: https://live.maikoldiaz.dev/backend-python/05/material/

Continuamos con el inventario de la tienda (Producto con `sku`, `nombre` y `existencias`, que ya traes del encuentro 2). Los nombres de ese dominio se conservan; lo nuevo (proveedores, órdenes, campos) va en inglés. Python 3.11 o posterior.

| Carpeta | Uso |
| --- | --- |
| `inventario_mongo/` | PyMongo paso a paso: guardar y leer por `_id` (pasos 1a, 1b y 1c), `find` con filtro y proyección, validador `$jsonSchema`, misma lectura y mismo cambio en dos formas, y la semilla de la tienda |
| `practica_coworking/` | La práctica: reservas de un coworking en tres formas, con un almacén simulado que cuenta lecturas y escrituras (corre en el navegador, no es MongoDB) |
| `relacional/` | El mismo dato en tablas (SQLite) y en un documento |
| `contingencia/` | Si MongoDB no conecta: la misma interfaz con un repositorio en memoria **rotulado como simulado** y pruebas del mismo contrato |
| `plantilla_proyecto/` | Para tu repositorio: `docs/modelo_documental.md`, un script de semilla, `.env.example`, `.gitignore` y el estado de la persistencia para tu README |

Cada carpeta funciona sola. Los comandos se ejecutan **desde dentro de la carpeta** que se indica.

## Preparar el entorno

```sh
python3 -m venv .venv
```

En macOS/Linux: `source .venv/bin/activate`. En PowerShell: `.venv\Scripts\Activate.ps1` (si la política lo impide, usa `.venv\Scripts\python.exe` en lugar de `python`).

```sh
python -m pip install -r inventario_mongo/requirements.txt pytest
```

## Cuatro maneras de tener MongoDB

**A · Docker (recomendada):**

Desde la **raíz del repositorio** (donde está `compose.yaml`):

```sh
docker compose up -d
export MONGO_URI=mongodb://localhost:27017        # PowerShell: $env:MONGO_URI = "mongodb://localhost:27017"
```

`docker compose stop` lo apaga y conserva los datos; `docker compose down -v` lo borra con sus datos. Es el mismo MongoDB para todos los encuentros.

**B · Atlas M0 (gratis):** crea un clúster M0; en **Network Access** agrega tu dirección IP; en **Database Access** crea un usuario de base de datos con su clave; en **Connect → Drivers** copia la cadena y úsala como `MONGO_URI`. La cadena lleva tu clave: va solo en la variable de entorno, **nunca** en un archivo del repositorio.

**Sin instalar nada · GitHub Codespaces:** abre https://codespaces.new/maikoldiaz/estudia-backend-python?quickstart=1 con tu cuenta de GitHub. En unos 2 minutos tienes VS Code en el navegador con Python, PyMongo y MongoDB 8 real; `MONGO_URI` ya está definida. Sáltate «Preparar el entorno» y empieza en el apartado 1. Detén el codespace al terminar.

**C · Contingencia:** si nada conecta hoy, usa `contingencia/` y escribe en tu README que la persistencia es **simulada** (memoria, no MongoDB) y qué bloqueo encontraste.

Trabaja siempre en una base separada que termine en `_dev` (`tienda_dev` aquí, `<tu proyecto>_dev` en el tuyo). Los scripts se niegan a usar otra.

Parte de la raíz de este encuentro (la carpeta `05-documentos-y-colecciones/`). Los apartados 1 a 4 se ejecutan dentro de `inventario_mongo/` (el `cd` está en el apartado 1) y el 4 termina con `cd ..`; los apartados 5 y 6 parten otra vez de la raíz y vuelven a ella.

## 1. Guardar y leer por `_id`

```sh
cd inventario_mongo
python semilla.py                    # crea tienda_dev: proveedores, productos y órdenes
python paso1a_insertar_y_leer.py     # guarda un producto y lo lee por _id; el documento queda guardado
```

Antes de ejecutar el siguiente, escribe qué imprimirá cada línea. La primera no lanza ninguna excepción: ¿por qué?

```sh
python paso1b_buscar_con_texto.py    # busca con el _id como texto y como ObjectId
python paso1c_limpiar.py             # borra la colección de práctica
```

Si omites `_id`, PyMongo añade un `ObjectId` antes de enviar el documento; `inserted_id` devuelve ese identificador.

## 2. De mongosh a PyMongo

```sh
python paso2_buscar.py
```

Traduce a mano `db.suppliers.find({city: "Rionegro"}, {name: 1, phone: 1, _id: 0}).sort({name: 1})`.

## 3. Flexible no es sin reglas

```sh
python paso3_validador.py
```

Predice qué pasa con cada inserción. Después piensa dónde vive esa regla en tu proyecto: en el objeto, en la base o en las dos.

## 4. Misma lectura, dos formas

```sh
python paso4_dos_formas.py
python paso5_consultas_del_modelo.py
cd ..
```

`paso4` cuenta los comandos que de verdad viajan a MongoDB; en este ejemplo la referencia se resuelve con dos `find_one` (también podría resolverse con `$lookup` o por lotes, que son otra decisión). `paso5` ejecuta las tres consultas del modelo de la tienda.

## 5. La práctica

```sh
cd practica_coworking
python variantes.py                  # o en el material con «▶ Ejecutar aquí»
cd ..
python relacional/comparacion.py     # el mismo dato en tablas
```

Antes de ejecutar, predice: ¿qué variante necesita dos lecturas? ¿en cuál cambiar el piso modifica 40 documentos? En C, si solo renombras la sala, ¿qué nombre ve la reserva? Completa `rename_C` y elige una variante con su motivo.

## 6. Si MongoDB no conecta

```sh
cd contingencia
python demo_contingencia.py          # sin MONGO_URI usa memoria y lo dice
python -m pytest -v -rs              # las pruebas contra MongoDB se saltan con su motivo
cd ..
```

Se saltan si falta `MONGO_URI` **o** si la URI no conecta. Un «skipped» no es un «passed»: esa prueba no probó MongoDB. (Con `MONGO_REQUIRED=1`, un MongoDB inaccesible es un fallo.)

## 7. Tu proyecto

Copia `plantilla_proyecto/docs/modelo_documental.md` a tu repositorio y complétalo: tres consultas, la forma del documento, embebido o referencia con su motivo y una regla de validación. Con `semilla_plantilla.py` como punto de partida crea y consulta registros de prueba en `<tu proyecto>_dev`. En tu README agrega el estado (`README_estado.md`): **ejecutado**, **simulado** o **pendiente**. Comprueba con `git status` que `.env` no entra al repositorio.
