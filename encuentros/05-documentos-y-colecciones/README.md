> **📝 MIS NOTAS** · Encuentro 5 · Documentos, colecciones y diseño de persistencia · 30 nov 2026
> Este bloque lo escribí yo para estudiar. Debajo de la línea está el material original del profesor, sin cambios.

## 📝 ¿De qué trata este curso? (explicado para alguien nuevo)

Cuando usas una app (pedir un domicilio, reservar una cita, comprar en línea) ves botones y pantallas. Eso es el **frontend**. Detrás hay un programa que recibe tus pedidos, decide si se pueden hacer y guarda la información. Eso es el **backend**, y es lo que aprendemos a construir en este curso, usando **Python**.

Al final del curso cada persona tiene **su propio proyecto**: una API pequeña con **reglas de negocio**, **pruebas automáticas**, **integración continua** y una **base de datos** (MongoDB), ordenada en capas que puedas explicar.

## 📝 ¿Qué enseña este Encuentro 5?

**La pregunta del día:** *si el proveedor cambia de teléfono, ¿qué debe decir la orden de hace un mes?*

Hasta el Encuentro 4 los datos vivían **en memoria**: al cerrar Python se perdían. Ahora se guardan en **MongoDB**, una base de datos de **documentos**. La pregunta grande ya no es solo "¿cómo guardo?", sino **"¿qué forma le doy a lo que guardo?"**.

🗄️ **Analogía:** MongoDB es un **archivador**. La **base de datos** es el archivador completo (`tienda_dev`), cada **colección** es un cajón (`products`, `suppliers`, `purchase_orders`), cada **documento** es una ficha dentro del cajón (un diccionario de Python) y el **`_id`** es la cédula de la ficha.

| Idea | Qué significa | Dónde |
|---|---|---|
| 🆔 **`_id` y `ObjectId`** | MongoDB le pone una cédula a cada documento. Parece texto, pero **no es un `str`**: buscarla como texto da `None` sin ningún error. | `paso1a`, `paso1b`, `paso1c` |
| 🔎 **Filtro, proyección y orden** | Filtro: *¿cuáles?* Proyección: *¿qué campos?* `sort`: *¿en qué orden?* | `paso2_buscar.py` |
| 🚪 **Validador `$jsonSchema`** | "Flexible" no es "sin reglas": se le puede poner un portero a la colección. | `paso3_validador.py` |
| 📎🔗 **Embebido o referencia** | Copiar el dato dentro del documento (1 lectura, muchos cambios) o apuntar a él (2 lecturas, 1 cambio). | `paso4_dos_formas.py`, `practica_coworking/` |
| 📸 **Foto histórica** | Hay datos que **deben** quedarse como estaban ese día (el precio pagado), aunque el original cambie. | `paso4`, `variantes.py` |
| 🧪 **Contingencia** | La misma interfaz con un repositorio en memoria **rotulado como simulado**, con las mismas pruebas de contrato. | `contingencia/` |

## 🖥️ Mi entorno (diferente al del profesor)

- Uso el **MongoDB 9 que ya tenía instalado en Windows**, como servicio que arranca solo, en `localhost:27017`. No uso el contenedor `mongo:8` del curso: los dos querían la misma puerta (27017).
- Por eso **no necesito** `docker compose up -d`. Solo hace falta, en cada terminal nueva:
  ```sh
  cd ~/proyectos/EstudIA/estudia-backend-python/encuentros/05-documentos-y-colecciones
  source .venv/bin/activate
  export MONGO_URI=mongodb://localhost:27017
  ```
- Para comprobar la conexión, desde la raíz del repo: `python .devcontainer/comprobar.py` → `✔ MongoDB 9.0.8 listo`.
- Los scripts solo trabajan en `tienda_dev` (se niegan a usar una base que no termine en `_dev`), así que no tocan las bases de mis otros proyectos.

## ✅ Paso a paso: cómo lo resolvimos (30 nov 2026)

### 0. Preparar
Creamos el entorno (`python3 -m venv .venv` e instalamos PyMongo y pytest) y sembramos la tienda:
```text
$ python semilla.py
Base tienda_dev: 4 proveedores, 12 productos, 4 órdenes
```

### 1. Guardar y leer por `_id` (dentro de `inventario_mongo/`)
- **1a:** `insert_one` guarda un producto **sin** `_id`; PyMongo le pone un `ObjectId` y lo devuelve en `inserted_id`. Al buscarlo con ese `ObjectId`, lo encuentra.
- **1b:** la trampa. Buscar el mismo `_id` **como texto** devuelve `None`, **sin error**. Convertido con `ObjectId(texto)`, sí lo encuentra.
  ```text
  por _id (texto):    None
  convertido:         {'_id': ObjectId('...'), 'sku': 'panela-1kg', ...}
  ```
  💡 Cuando un `_id` llega como texto (por ejemplo, desde una URL de la API), hay que convertirlo antes de buscar.
- **1c:** borra la colección de práctica.

### 2. De mongosh a PyMongo
Tres reglas para traducir: **(1)** los campos van entre comillas, **(2)** los operadores con `$` también, **(3)** `.sort({campo: 1})` se escribe `.sort("campo", 1)`.
```python
# mongosh: db.suppliers.find({city: "Rionegro"}, {name: 1, phone: 1, _id: 0}).sort({name: 1})
db.suppliers.find({"city": "Rionegro"}, {"name": 1, "phone": 1, "_id": 0}).sort("name", 1)
# → {'name': 'Agroempaques Oriente', 'phone': '+57 300 264 9185'}
```

### 3. Flexible no es sin reglas
Sin validador, MongoDB acepta `"existencias": "cinco"` (texto donde iba un número). Con el validador (`sku` texto, `existencias` entero ≥ 0), el portero rechaza tres de cuatro:

| Ficha | Sin validador | Con validador |
|---|---|---|
| `existencias: "cinco"` | ✅ insertó | ❌ rechazó (`WriteError 121`) |
| `sku: 123` | | ❌ rechazó (el sku no es texto) |
| `existencias: -2` | | ❌ rechazó (menor que 0) |
| `existencias: 5` | | ✅ insertó |

**¿Dónde vive la regla "existencias no negativas" en mi proyecto?** En **las dos partes**: en el objeto (`@property`, como en el Encuentro 2), para dar un mensaje claro de negocio, y en la base (validador), como última defensa si alguien escribe por otro camino.

### 4. Misma lectura, dos formas
30 órdenes del mismo proveedor, guardadas de dos maneras:
```text
Lectura de una orden con su proveedor →  embebido: 1 comando   · referencia: 2 comandos
Cambiar el teléfono del proveedor     →  embebido: 30 documentos · referencia: 1 documento
Precio pactado de las líneas          →  21500 en las dos (no cambia)
```
**Respuesta a la pregunta del día:** depende de para qué sirve el dato. Para **llamar hoy** al proveedor, la orden debe mostrar el teléfono **actual** (referencia). Para el **registro histórico**, lo pactado ese día (el precio) debe quedarse como **foto** dentro de la orden.

### 5. La práctica: reservas del coworking ([practica_coworking/variantes.py](practica_coworking/variantes.py))
40 reservas de la "Sala Alpujarra" guardadas de tres formas: **A** embebida, **B** solo `room_id`, **C** `room_id` + copia de `room_name`.

**Predicciones:** dos lecturas → **B**; cambiar el piso toca 40 → **A**; en C, si solo se renombra la sala, la reserva ve el **nombre viejo**.

**Completamos `rename_C`** agregando un segundo `update_many` que actualiza la copia en las reservas:
```python
rooms = store.update_many("rooms", "id", 3, {"name": "Sala Pilarica"})
bookings = store.update_many("bookings", "room_id", 3, {"room_name": "Sala Pilarica"})
return rooms + bookings
```
```text
variante | lecturas | docs al cambiar piso | docs al renombrar | nombre viejo
   A     |    1     |          40          |        40         |      0
   B     |    2     |           1          |         1         |      0
   C     |    1     |           1          |        41         |      0
La variante C quedó consistente.
```
**Mi elección: C.** La lista de reservas (lo que más se usa) solo necesita el nombre y sale con 1 lectura. El piso no está copiado, así que remodelar cuesta 1 documento. El precio es que renombrar toca 41 documentos y hay que acordarse de actualizar la copia, pero renombrar una sala casi nunca pasa.

**Comparación relacional** (`python relacional/comparacion.py`): en tablas (SQLite), la misma orden ocupa **3 tablas** y se lee con **1 consulta con 2 JOIN**, que devuelve 2 filas repitiendo el proveedor. En documento es **1 documento** con sus líneas adentro.

### 6. Contingencia (`contingencia/`)
Mi MongoDB sí conecta, así que el demo dice `Repositorio: MongoDB` y las pruebas de contrato corren **contra los dos** repositorios, memoria y MongoDB: `4 passed`. Sin `MONGO_URI`, las de MongoDB saldrían como *skipped*. Un *skipped* **no** es un *passed*: esa prueba no probó MongoDB.

### 7. Tu proyecto
⬜ **Pendiente, me toca a mí.** Copiar `plantilla_proyecto/docs/modelo_documental.md` a mi repositorio y llenarlo con mis tres consultas, la forma del documento, la decisión de embebido o referencia con su motivo y una regla de validación. Agregar el estado de la persistencia al README (**ejecutado**, **simulado** o **pendiente**) y revisar con `git status` que `.env` no entre al repositorio.

💡 **Lo que me llevo:** no hay una forma "correcta" de guardar un dato. Lo que se **lee mucho y cambia poco** se puede copiar (embeber). Lo que **cambia y se comparte** conviene referenciarlo. Y lo que debe recordar **cómo era ese día** se guarda como foto.

## 📝 Palabras clave

- **MongoDB:** base de datos de documentos. No usa tablas con columnas fijas: guarda fichas parecidas a diccionarios de Python.
- **PyMongo:** la librería para hablar con MongoDB desde Python. **mongosh** es la terminal propia de MongoDB.
- **`MONGO_URI`:** la dirección de MongoDB. Va en una variable de entorno, **nunca** en el código ni en el repositorio, porque en Atlas lleva tu clave.
- **`insert_one` / `find` / `find_one` / `update_many` / `drop`:** guardar uno / buscar varios / buscar uno (o `None`) / cambiar todos los que cumplan el filtro / vaciar una colección.
- **`$lte`, `$set`:** operadores de MongoDB. `$lte` significa "menor o igual que" y `$set` "cambia este campo a este valor".
- **Embebido:** el dato se copia **dentro** del documento. **Referencia:** el documento guarda solo el `_id` del otro.
- **Desnormalizar:** copiar a propósito un dato (como `room_name`) para leer más rápido, aceptando que hay que mantener la copia al día.

---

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
