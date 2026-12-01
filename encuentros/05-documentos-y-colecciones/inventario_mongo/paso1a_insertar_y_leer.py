"""insert_one devuelve el _id; leerlo por _id. El documento se queda guardado para el paso siguiente."""
# 📝 MIS NOTAS (Encuentro 5 · Apartado 1: guardar y leer por _id · 30 nov 2026)
#
# 🎯 Qué hace este programa por nosotros:
#    Es el "hola mundo" de MongoDB: guarda UN producto y lo vuelve a leer.
#    Con eso vemos el ciclo completo: conectarse → guardar → recibir el _id → buscar por _id.
#
# 🧑‍🏫 Cómo lo presenta el profesor (por qué el paso 1 viene partido en 1a, 1b y 1c):
#    1a (este archivo) → el camino feliz: guardar y leer funciona.
#    1b                → la trampa: buscar el MISMO _id escrito como texto. Antes de
#                        ejecutarlo hay que PREDECIR qué imprime (no lo resuelvo aquí).
#    1c                → limpiar: borrar la colección de práctica.
#    Por eso 1a NO borra al final: deja la panela guardada para que 1b la use.
#    Patrón de clase: primero ver que funciona, después ver cómo falla sin avisar.
#
# 🗂️ Vocabulario nuevo (comparado con lo que ya conocemos):
#    base de datos  = la tienda completa                 → tienda_dev
#    colección      = un cajón con cosas parecidas       → practice (aquí), products, suppliers...
#    documento      = una ficha dentro del cajón; en Python es un diccionario tal cual
#    _id            = la "cédula" del documento: única dentro de su colección
#    ObjectId       = el TIPO de esa cédula cuando la pone MongoDB. Se ve como texto
#                     ("6b0e0cd7...") pero NO es un str.
#
# 🔗 Conexión con encuentros anteriores:
#    Es el mismo Producto del Encuentro 2 (sku, nombre, existencias), pero ahora vive
#    en una base de datos y no solo en memoria: si cierras Python, la panela sigue ahí.
#
# ▶️ Cómo ejecutarlo (desde inventario_mongo/):
#    export MONGO_URI=mongodb://localhost:27017
#    ../.venv/bin/python paso1a_insertar_y_leer.py
#
# ✅ Salida que obtuve (el _id cambia en cada ejecución: lo genera MongoDB):
#    inserted_id: 6b0e0cd79b148f78a8923fcc ObjectId
#    por _id (ObjectId): {'_id': ObjectId('6b0e0cd79b148f78a8923fcc'), 'sku': 'panela-1kg',
#                         'nombre': 'Panela de Barbosa 1 kg', 'existencias': 45}
#
# 🖥️ Mi entorno: uso el MongoDB 9 que ya tenía instalado en Windows (servicio automático)
#    en lugar del contenedor mongo:8 del curso; ocupaba la misma puerta 27017.
#    Por eso no necesito "docker compose up -d", solo el export.
from conexion import get_db

# 📝 get_db() (en conexion.py) trae dos seguros que el profesor puso a propósito:
#    🔐 la dirección de MongoDB sale de la variable MONGO_URI, nunca del código
#       (así una clave de Atlas jamás termina subida a GitHub);
#    🛡️ se niega a usar una base que no termine en "_dev" (protege bases reales,
#       como la de otro proyecto que tenga en el mismo MongoDB).
#    Si MongoDB no responde, se detiene con un mensaje claro en vez de un error largo.
db = get_db()
# 📝 drop() = vaciar el cajón "practice" para que cada ejecución empiece igual.
#    Solo toca esta colección de práctica; products, suppliers, etc. no se tocan.
db.practice.drop()  # solo la colección de práctica de este paso

# 📝 El diccionario NO trae _id. PyMongo le asigna un ObjectId ANTES de enviarlo
#    (como el hotel que te asigna número de habitación al llegar).
#    result.inserted_id nos devuelve ese número para poder usarlo.
# Sin _id en el diccionario, PyMongo añade un ObjectId antes de enviarlo; inserted_id lo devuelve.
result = db.practice.insert_one({"sku": "panela-1kg", "nombre": "Panela de Barbosa 1 kg", "existencias": 45})
# 📝 type(...).__name__ imprime el NOMBRE del tipo: el profesor lo muestra para que
#    veamos con nuestros ojos que dice "ObjectId" y no "str". Esa es la pista para 1b.
print("inserted_id:", result.inserted_id, type(result.inserted_id).__name__)
# 📝 find_one({filtro}) = "tráeme la PRIMERA ficha que cumpla esto" (o None si no hay).
#    Aquí buscamos con el ObjectId tal cual nos lo dieron → lo encuentra.
print("por _id (ObjectId):", db.practice.find_one({"_id": result.inserted_id}))

# 📝 Preguntas de repaso:
#    1. ¿Qué pasa si ejecuto este archivo dos veces? ¿Quedan dos panelas o una? ¿Por qué?
#       (pista: mira la línea del drop)
#    2. ¿Por qué el profesor NO borra la colección al final de este paso?
#    3. ¿Cuál es la diferencia entre el _id y el sku? Los dos parecen "identificar" el producto.
#    4. Si el _id se imprime como "6b0e0cd7...", ¿por qué no basta con decir que es un texto?
