> **📝 MIS NOTAS** · Encuentro 8 · JWT, configuración y consumo · 9 dic 2026
> Estas notas las escribí yo para estudiar. Debajo de la línea final está el README original del profesor, sin cambios.
> **Estado:** ✅ las 4 vueltas están **resueltas en el código**. En cada TODO dejé comentado **cómo estaba (ANTES)** y **cómo queda funcionando (AHORA)**.
> **Mi trabajo:** probar y entender. Resultado verificado: `python -m pytest` → **42 passed** · `python -m pytest ejercicios` → **20 passed** · Ruff ✅.

## 📑 Índice

1. [🎯 Lo que el profesor quiere enseñar](#-lo-que-el-profesor-quiere-enseñar)
2. [🧭 El viaje de un pedido con token](#-el-viaje-de-un-pedido-con-token)
3. [🖥️ Preparar mi entorno (una sola vez)](#️-preparar-mi-entorno-una-sola-vez)
4. [🔄 La clase en 4 pasos: antes → ahora → cómo lo pruebo](#-la-clase-en-4-pasos-antes--ahora--cómo-lo-pruebo)
5. [❌ Los errores, según el profesor](#-los-errores-según-el-profesor)
6. [🧪 Pruebas a mano para entender](#-pruebas-a-mano-para-entender-con-la-api-encendida)
7. [📊 Estado de cada pieza · 🚀 Para después · 👥 Revisión del compañero](#-estado-de-cada-pieza-despliegue)
8. [📖 Palabras del día](#-palabras-del-día)

---

## 🎯 Lo que el profesor quiere enseñar

**Pregunta del día:** *¿Cómo sabe tu API quién eres y qué te toca, sin guardar tu clave ni confiar en lo que dice el token?*

**Mi respuesta:**
- **Quién eres:** inicias sesión **una vez** con correo y clave. La API compara tu clave con su **hash** (nunca guarda la clave) y te entrega un **token firmado**, el JWT. En cada pedido muestras ese token.
- **Sin confiar en el token:** la API **verifica la firma**, el algoritmo y el vencimiento. Además, saca tu rol **de la base**, no del token.
- **Qué te toca:** lo decide el **servicio**, con una regla: la barista puede con todo; un cliente, solo con lo suyo.

☕ **Analogía:** el token es la **manilla de un concierto**. En la entrada (`POST /token`) muestras tu cédula (correo + clave) y te ponen la manilla.
- Adentro nadie vuelve a pedirte la cédula: miran la manilla.
- Si no tienes manilla, o es falsa, o es de ayer → **401** ("no sé quién eres; vuelve a la entrada").
- Si tu manilla es buena pero de **general** y quieres entrar al camerino (zona de la barista) → **403** ("sé quién eres, pero aquí no puedes").

**Las 6 ideas para llevarme:**

| # | Idea | En una frase |
|---|---|---|
| 1 | 🔑 **Autenticación ≠ autorización** | Primero "¿quién eres?" (**401** si no se sabe), después "¿te toca?" (**403** si no). |
| 2 | 🧂 **La clave, solo como hash** | La base guarda `$argon2id$…`, nunca la clave. El mismo texto da hashes distintos (la **sal**). |
| 3 | 🪪 **El token se verifica siempre** | Firma, algoritmo **explícito** y `exp` obligatorio. Un token alterado, de otra clave o vencido es **401**. |
| 4 | 👀 **Firmado no es cifrado** | El payload (correo, rol, vencimiento) **se lee sin clave**. Nunca pongas secretos ahí. |
| 5 | 🌐 **CORS lo aplica el navegador** | `curl` no pregunta nada. La página del café solo puede leer la API si su origen está en `ALLOWED_ORIGINS`. |
| 6 | ⚙️ **La configuración vive en el entorno** | `MONGO_URI`, `JWT_SECRET`, `ALLOWED_ORIGINS`… van en el `.env` (que **no** se sube) o en el panel del servidor. |

📚 **Lo que el profesor explica en clase pero no se programa hoy:** **OAuth / OpenID Connect**, el "Entrar con Google".
1. La app te manda a Google.
2. Inicias sesión allá.
3. Google devuelve un `code`.
4. La app cambia ese `code` por tokens: un `access_token` (permiso para llamar APIs) y un `id_token` (un JWT que dice quién eres).

Hoy nuestra API es **su propio servidor de tokens**, con `POST /token`.

---

## 🧭 El viaje de un pedido con token

```
 1. POST /token  (formulario: username + password)
        │   auth.authenticate_user  ── correo o clave mal ──► 401 "Correo o clave incorrectos"      ← VUELTA 1
        ▼
    200 {"access_token": "eyJ...", "token_type": "bearer"}       (security.create_access_token)

 2. DELETE /reservations/{id}    con la cabecera  Authorization: Bearer eyJ...
        │   main.current_user → security.decode_token                                              ← VUELTA 2
        │        ├─ sin token ─────────► 401 "Falta el token"
        │        ├─ firma/alg/formato ─► 401 "Token inválido"
        │        └─ vencido ───────────► 401 "El token venció: inicia sesión de nuevo"
        ▼   válido → busca al usuario EN LA BASE (el rol sale de ahí)
    service.cancel_reservation
        │   ¿existe la reserva? ── no ──► 404
        │   service.authorize ── ni barista ni dueña ──► 403 "Esa reserva no es tuya"            ← VUELTA 3
        ▼
    204 (borrada y tazas devueltas)

 3. Desde el NAVEGADOR (consumo/index.html en el puerto 5500): antes de todo, un OPTIONS (preflight)
        │   settings.allowed_origins ── origen no permitido ──► sin access-control-allow-origin   ← VUELTA 4
        ▼                                                         (el navegador bloquea la lectura)
    el navegador deja que la página lea la respuesta
```

| Estado del token | Ejemplo | Código | Mensaje |
|---|---|---|---|
| **Ausente** | sin cabecera `Authorization` | 401 | `Falta el token` |
| **Inválido** | `esto-no-es-un-token`, una letra cambiada, firmado con otra clave, HS512, alg `none`, sin `exp` | 401 | `Token inválido` |
| **Vencido** | emitido hace más de 30 min (`JWT_EXPIRE_MINUTES`) | 401 | `El token venció: inicia sesión de nuevo` |
| **Válido sin permiso** | Sofía (cliente) pide la lista, o Andrés cancela la de Sofía | **403** | `Solo la barista ve…` / `Esa reserva no es tuya` |
| **Válido con permiso** | la barista pide la lista | 200 | la lista |

---

## 🖥️ Preparar y encender mi entorno

En **WSL**, con el **MongoDB de Windows** (red `mirrored`). Si dudo de dónde estoy: `python3 mis-herramientas/donde_estoy.py` desde la raíz del repo.

### ✅ Ya está hecho (no repetir)

El `.venv` y el `.env` de esta carpeta **ya existen y están llenos**:

| Variable del `.env` | Valor |
|---|---|
| `MONGO_URI` | `mongodb://localhost:27017` |
| `JWT_SECRET` | 64 caracteres secretos (generados con `secrets.token_hex(32)`) |
| `SEED_PASSWORD` | `practica123`, la clave de los 8 usuarios |
| `MONGO_DB` | `cafe_e8_dev`, para no borrar la base del Encuentro 7 |

⚠️ **No vuelvas a correr `cp .env.example .env`:** reemplaza tu `.env` por la plantilla **vacía**.
⚠️ **El contenido del `.env` no se pega en la terminal:** se escribe **dentro del archivo** (en VS Code: `cafe_api/.env`). Pegado en la terminal da `syntax error near unexpected token 'newline'`.

### ▶️ Cada vez que empiezo: dos terminales

En **cada terminal nueva**, primero estas dos líneas (VS Code abre las terminales en la raíz del repo y con el entorno del Encuentro 4):
```sh
cd ~/proyectos/EstudIA/estudia-backend-python/encuentros/08-jwt-y-despliegue/cafe_api
source .venv/bin/activate
```

| Terminal 1 · la API (queda ocupada) | Terminal 2 · pruebas y `curl` |
|---|---|
| `python src/seed.py` (solo si quiero la base limpia) → `Base cafe_e8_dev: 4 preparaciones, 8 usuarios y 6 reservas` | `python -m pytest ejercicios -v` → `20 passed` |
| `uvicorn main:app --app-dir src --port 8000` → `Uvicorn running on http://127.0.0.1:8000` | `python -m pytest` → `42 passed` |

- 🌐 Abro **http://127.0.0.1:8000/docs**. La raíz `http://127.0.0.1:8000/` da `404 Not Found`, y es normal: esa ruta no existe.
- No hace falta `export MONGO_URI`: la API, `seed.py` y las pruebas leen el `.env` solos (`load_dotenv`).
- ⚠️ La Terminal 1 **no** tiene `--reload`: si cambio el `.env` o el código, hago `Ctrl+C` y vuelvo a correr `uvicorn`.

### 🆘 Problemas que tuve y cómo los resolví

| Mensaje | Causa | Arreglo |
|---|---|---|
| `Could not import module "main"` | La terminal no estaba en `cafe_api/`. | Las dos líneas de arriba (`cd …` y `source …`). |
| `Define SEED_PASSWORD…` | El `.env` estaba vacío (por repetir `cp .env.example .env`). | Llenar el `.env` (tabla de arriba). |
| `syntax error near unexpected token 'newline'` | Pegué el contenido del `.env` en la terminal. | Ese texto va **dentro** del archivo `.env`. |
| `404 Not Found` en el navegador | Abrí la raíz `/`. | Abrir `/docs`. |
| `ModuleNotFoundError: jwt` (o `fastapi`) | Usé otro entorno (el del Encuentro 4, o el `uvicorn` del sistema). | `source .venv/bin/activate`, o directamente `.venv/bin/uvicorn main:app --app-dir src --port 8000`. |

### 🧰 Si algún día tengo que crear todo desde cero (otro computador)

```sh
cd ~/proyectos/EstudIA/estudia-backend-python/encuentros/08-jwt-y-despliegue/cafe_api
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env                                          # SOLO la primera vez
python -c "import secrets; print(secrets.token_hex(32))"      # copio el resultado
```
Después abro `cafe_api/.env` **en VS Code** y escribo los valores de la tabla de arriba. En `JWT_SECRET` pego lo que imprimió el último comando.

---

## 🔄 La clase en 4 pasos: antes → ahora → cómo lo pruebo

El profesor arma la clase en **4 vueltas**. La regla del encuentro es que, mientras un TODO esté sin completar, **la API no deja entrar a nadie**: el TODO es lo que la protege. Abajo está, para cada vuelta, cómo estaba, cómo quedó y cómo lo compruebo.

### Paso 1 · ✅ Vuelta 1 · Contraseñas con hash y `POST /token` · [src/auth.py](src/auth.py)

**El problema (ANTES):** `authenticate_user` devolvía `None` a todos, así que **nadie podía iniciar sesión** (`POST /token` → 401 siempre).
```python
    return None
```
**La solución (AHORA):**
```python
    user = users.get_by_email(email)
    if user is None:
        verify_password(password, _DUMMY_HASH)   # gasta el mismo tiempo que una verificación real
        return None                              # y responde igual que con clave mala
    if not verify_password(password, user["password_hash"]):
        return None
    return user
```
**Cómo lo pruebo:**
```sh
python -m pytest ejercicios/test_v1_login.py -v    # antes: 2 failed, 3 passed → ahora: 5 passed
python scripts/hash_demo.py
```
Salida esperada de `hash_demo.py`:
```
hash: $argon2id$v=19$m=65536,t=3,p=4$...
¿mismo hash dos veces? False
verify (clave buena): True
verify (clave mala): False
```
🧠 **Lo que entendí:**
- `$argon2id$v=19$m=65536,t=3,p=4$…` dice el algoritmo, la memoria (64 MB), las vueltas (3) y los hilos (4), seguidos de la **sal** y la huella.
- Correo inexistente y clave mala responden **igual y tardan igual**. Así nadie puede averiguar qué correos están registrados.

### Paso 2 · ✅ Vuelta 2 · El token y sus 4 estados · [src/security.py](src/security.py)

**El problema (ANTES):** `decode_token` lanzaba siempre `TokenInvalid`. **Ningún token servía**, ni el de la barista recién emitido.
```python
    raise TokenInvalid()
```
**La solución (AHORA):**
```python
    if not token:
        raise TokenAbsent()                                   # ausente
    try:
        return jwt.decode(token, settings.jwt_secret(),
                          algorithms=[ALGORITHM],             # algoritmo explícito (solo HS256)
                          options={"require": ["exp", "sub"]})  # exp y sub obligatorios
    except jwt.ExpiredSignatureError:                         # vencido (PRIMERO: es un caso particular)
        raise TokenExpired()
    except jwt.InvalidTokenError:                             # inválido (cualquier otro fallo)
        raise TokenInvalid()
```
**Cómo lo pruebo:**
```sh
python -m pytest ejercicios/test_v2_estados.py -v   # antes: 4 failed, 2 passed → ahora: 6 passed
python scripts/estados.py
```
Salida esperada de `estados.py`:
```
sin token            -> absent
token bueno          -> valid
token alterado       -> invalid
vencido hace 1 min   -> expired
```
🧠 **Lo que entendí:**
- `ExpiredSignatureError` **es un tipo de** `InvalidTokenError` (hereda de él). Si el `except` general va primero, se traga a los vencidos.
- `algorithms=[...]` es una **lista blanca**. Sin ella, alguien podría mandar un token con `alg: "none"` (sin firma) o con otro algoritmo.

### Paso 3 · ✅ Vuelta 3 · Quién puede qué · [src/service.py](src/service.py) → `authorize`

**El problema (ANTES):** `authorize` lanzaba **siempre** el 403, así que **nadie podía leer, cambiar ni cancelar ninguna reserva**, ni siquiera la barista.
```python
    raise ForbiddenError("Esa reserva no es tuya")
```
**La solución (AHORA):**
```python
    if is_barista(user):
        return                                         # la barista puede con todo
    if reservation.get("owner") == user["email"]:
        return                                         # el cliente, solo con lo suyo
    raise ForbiddenError("Esa reserva no es tuya")     # cualquier otro → 403
```
**Cómo lo pruebo:**
```sh
python -m pytest ejercicios/test_v3_permisos.py -v   # antes: 2 failed, 3 passed → ahora: 5 passed
```
Con la API encendida, el bloque de `curl` de la sección 🧪 da:
```
Andrés cancela la de Sofía: 403
Sofía cancela la suya:      204
Sofía la cancela otra vez:  404
```
🧠 **Lo que entendí:**
- El `owner` de cada reserva sale **del token** de quien la crea, no del JSON. El cliente no puede decir "esta reserva es de Sofía".
- Después del 403, la prueba revisa que la base quedó **igual**. Es la lección del Encuentro 7: **error = nada cambió**.

### Paso 4 · ✅ Vuelta 4 · Configuración y consumo · [src/settings.py](src/settings.py) → `allowed_origins`

**El problema (ANTES):** la lista de orígenes estaba vacía, así que **ningún navegador podía leer la API** y la página del café fallaba por CORS.
```python
    return []
```
**La solución (AHORA):**
```python
    raw = os.environ.get("ALLOWED_ORIGINS") or DEFAULT_ORIGINS
    return [origin.strip() for origin in raw.split(",") if origin.strip()]
```
**Cómo lo pruebo:**
```sh
python -m pytest ejercicios/test_v4_cors.py -v     # antes: 3 failed, 1 passed → ahora: 4 passed
```
**Los entregables de la vuelta 4**, que hago yo:
1. `.env.example` **sin valores**: ya viene así; solo comprobar que no le puse nada.
2. Llenar [DESPLIEGUE.md](DESPLIEGUE.md) con el estado de cada pieza. Ver la sección 📊.

🧠 **Lo que entendí:**
- `" a , ,b"` → `["a", "b"]`: se quitan los espacios y los vacíos.
- `main.py` lee la lista **una vez al arrancar**, así que, si cambio `ALLOWED_ORIGINS`, debo reiniciar `uvicorn`.

### 🏁 Cierre

```sh
python -m pytest              # → 42 passed  (tests/: las pruebas completas)
python -m pytest ejercicios   # → 20 passed  (las 4 vueltas)
python -m ruff check .        # → All checks passed!
```

| Momento | `python -m pytest` (tests/) | `python -m pytest ejercicios` |
|---|---|---|
| Antes de las 4 vueltas | 7 failed, 19 passed, 16 errors | 11 failed, 9 passed |
| Después | **42 passed** | **20 passed** |
| Sin `MONGO_URI` | 29 skipped ⏭️ (no cuentan) | skipped ⏭️ |

---

## ❌ Los errores, según el profesor

### 1. Los errores que tenía el código (lo que dejaba la API cerrada)

| Vuelta | Dónde | El error | Lo que causaba | El arreglo |
|---|---|---|---|---|
| 1 | `auth.authenticate_user` | `return None` para todos | Nadie inicia sesión: 401 siempre | Buscar el usuario y verificar la clave contra el hash |
| 2 | `security.decode_token` | `raise TokenInvalid()` siempre | Ningún token sirve, ni el bueno | `jwt.decode` con clave, algoritmo explícito y `exp`/`sub` obligatorios, un `except` por estado |
| 3 | `service.authorize` | `raise ForbiddenError` siempre | Nadie toca ninguna reserva: 403 | La barista pasa; el cliente, solo si es el `owner` |
| 4 | `settings.allowed_origins` | `return []` | El navegador bloquea la página del café | Leer `ALLOWED_ORIGINS` (o los 2 orígenes locales) |

🧠 **Fíjate en el patrón:** los 4 TODO venían **"cerrados por defecto"**: decían que **no** a todo. Es a propósito. Si olvidas una pieza de seguridad, es mejor que la API no deje entrar a nadie a que deje entrar a todos.

### 2. Los errores comunes que el profesor advierte

| ❌ Error | Por qué está mal | ✅ Lo correcto |
|---|---|---|
| Guardar la clave tal cual en la base | Si roban la base, roban todas las claves. | Guardar solo el **hash** (argon2 con sal). |
| Decir "ese correo no existe" o "la clave está mala" | Le enseña a un atacante qué correos existen. | Siempre `401 "Correo o clave incorrectos"` y el mismo tiempo de respuesta (`_DUMMY_HASH`). |
| Poner secretos en el payload del JWT | **Firmado no es cifrado**: cualquiera lo lee con `scripts/leer_payload.py` o en jwt.io. | Solo `sub`, `role`, `iat`, `exp`. No pegar tokens reales en jwt.io. |
| Leer el token sin verificar (`verify_signature: False`) | Lee, pero **no valida**: un token falsificado "dice" ser barista. | Siempre `decode_token`: firma + algoritmo + `exp`. |
| No fijar el algoritmo, o no exigir `exp` | Se cuelan `alg: "none"` (sin firma) y tokens que nunca vencen. | `algorithms=["HS256"]` y `options={"require": ["exp", "sub"]}`. |
| Poner el `except InvalidTokenError` antes del de vencido | Los vencidos salen como "inválido" y la persona no sabe que debe volver a iniciar sesión. | Primero `ExpiredSignatureError`, después `InvalidTokenError`. |
| Confiar en el rol que trae el token | Si a alguien le quitan el rol de barista, su token viejo lo seguiría diciendo. | `current_user` saca el rol **de la base**. |
| Confundir 401 con 403 | Un token vencido **no** es "no tienes permiso": es "no sé quién eres". | 401 = autenticación (ausente, inválido, vencido) · 403 = autorización (válido sin permiso). |
| Subir el `.env` a GitHub | `JWT_SECRET` filtrado = cualquiera fabrica tokens de barista. | `.env` en `.gitignore`. **Si una clave llegó al historial, se cambia** (borrarla del archivo no basta). |
| Escribir `JWT_SECRET` en el código | Igual que subir el `.env`. | Leerla del entorno (`settings.jwt_secret()`). Si falta, el login da **500** (lo advierte `DESPLIEGUE.md`). |
| "Con `curl` funciona, así que CORS está bien" | `curl` **no aplica CORS**; solo el navegador lo hace. | Probar el *preflight* (`OPTIONS` con `Origin`) o la página real. |
| Culpar a CORS de todo | Muchas veces la API está **apagada** o el puerto está mal. | Primero: ¿la API está encendida? ¿la URL y el puerto son correctos? Después, CORS. |
| Cambiar el `.env` y no reiniciar `uvicorn` | `allowed_origins()` se lee una vez al arrancar. | `Ctrl+C` y volver a arrancar. |
| Creer que *skipped* es aprobado | Sin `MONGO_URI`, las pruebas no corren. | Correrlas con MongoDB, **dos veces**: ¿pasan o salen *skipped*? |
| Correr `seed.py` en una base con datos que importan | **Borra** y recrea `products`, `users` y `reservations`. | Solo en bases `_dev` de práctica. Quitar `SEED_PASSWORD` del `.env` cuando ya no se necesite. |
| Usar la misma `JWT_SECRET` en local y en el servidor | Un token de mi computador serviría en producción. | Una `JWT_SECRET` **distinta** por entorno. |
| Suponer que el plan gratis de Render o Atlas dura para siempre | Los planes cambian. | Revisar las condiciones **hoy**. Si piden pago, la pieza queda **pendiente**, y eso es válido. |

---

## 🧪 Pruebas a mano para entender (con la API encendida)

### A. En `/docs`, con el candado 🔒

1. Abro http://127.0.0.1:8000/docs → botón **Authorize** 🔒 (arriba a la derecha).
2. `username`: `sofia.gomez@gmail.com` · `password`: mi `SEED_PASSWORD` → **Authorize**.
3. `GET /reservations` → **403** `Solo la barista ve la lista de reservas`.
4. **Logout** → Authorize con `juandavid.garcia@cafeladera.co` → `GET /reservations` → **200** con la lista. Cada reserva trae su `owner`.
5. **Logout** y `GET /reservations` sin sesión → **401** `Falta el token`.

### B. El bloque de `curl` del profesor (Terminal 2)

```sh
API=http://127.0.0.1:8000
read -rsp "Clave de práctica: " PASS; echo          # escribe tu SEED_PASSWORD (no se ve en pantalla)
login() { curl -s -X POST $API/token -d "username=$1" -d "password=$PASS" | python -c "import sys,json; print(json.load(sys.stdin)['access_token'])"; }
BARISTA=$(login juandavid.garcia@cafeladera.co)
SOFIA=$(login sofia.gomez@gmail.com)
ANDRES=$(login andres.restrepo@hotmail.com)
ID=$(curl -s -H "Authorization: Bearer $BARISTA" $API/reservations | python -c "import sys,json; print(next(r['id'] for r in json.load(sys.stdin) if r['owner']=='sofia.gomez@gmail.com'))")
echo "reserva: $ID"
echo "Andrés cancela la de Sofía: $(curl -s -o /dev/null -w '%{http_code}' -X DELETE -H "Authorization: Bearer $ANDRES" $API/reservations/$ID)"
echo "Sofía cancela la suya:      $(curl -s -o /dev/null -w '%{http_code}' -X DELETE -H "Authorization: Bearer $SOFIA" $API/reservations/$ID)"
echo "Sofía la cancela otra vez:  $(curl -s -o /dev/null -w '%{http_code}' -X DELETE -H "Authorization: Bearer $SOFIA" $API/reservations/$ID)"
```
**Lo que salió** (verificado el 9 dic 2026 en una base de prueba):
```
Andrés cancela la de Sofía: 403
Sofía cancela la suya:      204
Sofía la cancela otra vez:  404
```
Si repito el bloque, ya no hay reserva de Sofía. Vuelvo a sembrar con `python src/seed.py` en la Terminal 1, con la API apagada.

### C. Los estados del token con `curl` (con las mismas variables)

| Comando | Respuesta |
|---|---|
| `curl -s $API/reservations` | `401 {"detail":"Falta el token"}` |
| `curl -s -H "Authorization: Bearer esto-no-es-un-token" $API/reservations` | `401 {"detail":"Token inválido"}` |
| `curl -s -H "Authorization: Bearer $SOFIA" $API/reservations` | `403 {"detail":"Solo la barista ve la lista de reservas"}` |
| `curl -s -H "Authorization: Bearer $BARISTA" $API/reservations` | `200` con la lista |
| `curl -si -X POST $API/token -d "username=sofia.gomez@gmail.com" -d "password=mala"` | `401 {"detail":"Correo o clave incorrectos"}` |

💡 Para ver el código de respuesta, agrego `-w "  %{http_code}\n"` al final de cada `curl`.

### D. Firmado no es cifrado

```sh
echo "$SOFIA" | python scripts/leer_payload.py
# {"sub": "sofia.gomez@gmail.com", "role": "customer", "iat": 1796859308, "exp": 1796861108}
```
Leí el correo y el rol **sin la clave**. `exp − iat = 1800` segundos = **30 minutos** de vida.

### E. CORS: el preflight que hace el navegador

```sh
curl -si -X OPTIONS $API/reservations -H "Origin: http://127.0.0.1:5500" \
  -H "Access-Control-Request-Method: GET" -H "Access-Control-Request-Headers: authorization"
# HTTP/1.1 200 OK  +  access-control-allow-origin: http://127.0.0.1:5500     ✅ permitido

curl -si -X OPTIONS $API/reservations -H "Origin: https://otro-sitio.example" \
  -H "Access-Control-Request-Method: GET" -H "Access-Control-Request-Headers: authorization"
# HTTP/1.1 400 Bad Request  (sin access-control-allow-origin)               ❌ el navegador bloquea
```

### F. La página del café en el navegador

En una **Terminal 3**, dentro de `cafe_api/`:
```sh
python -m http.server 5500 --bind 127.0.0.1 --directory consumo
```
Abro http://127.0.0.1:5500 → **Ver la carta** (200, sin sesión) → iniciar sesión como Sofía → **Ver todas las reservas** (403) → como la barista (200).
🔬 **Experimento de CORS:**
1. En el `.env` pongo `ALLOWED_ORIGINS=http://localhost:5500`, reinicio `uvicorn` y uso la página desde http://127.0.0.1:5500.
2. Ahora dice "No se pudo completar la llamada…" (en el navegador, F12 → Console muestra el error de CORS). Con `curl` seguiría funcionando.
3. Al terminar, borro esa línea del `.env` y reinicio `uvicorn`.

---

## 📊 Estado de cada pieza (DESPLIEGUE)

La ficha [DESPLIEGUE.md](DESPLIEGUE.md) **la lleno yo** cuando haga cada comprobación. Lo que **ya se comprobó** (lo hizo Claude el 9 dic 2026 en una base de prueba, `demo8_dev`, que luego se borró):

| Pieza | Estado sugerido | Evidencia |
|---|---|---|
| API con `uvicorn` y `.env` en mi máquina | ejecutado (cuando yo lo corra) | `/docs` abre y `POST /token` da 200 |
| Pruebas con MongoDB real, dos veces seguidas | ejecutado | `42 passed` y `20 passed` |
| `curl` con token (200, 401, 403) | ejecutado | Secciones 🧪 B y C |
| Preflight CORS con `curl` | ejecutado | Sección 🧪 E: 200 con permiso y 400 sin permiso |
| `fetch` desde la página en el navegador | **pendiente** hasta que yo lo haga | Sección 🧪 F |
| API en un alojamiento remoto (Render) | pendiente | Revisar el plan gratis hoy; si pide tarjeta, queda pendiente |
| MongoDB en la nube (Atlas) | pendiente | Usuario de base, IP permitida y `python src/seed.py` con la URI de Atlas |

### 🚀 Para después (retos opcionales del profesor)

- **La misma regla en `GET` y `PATCH /reservations/{id}`:** ya viene en el código (usa `authorize`). Leer `tests/test_permissions_http.py`.
- **`fetch` con token** desde `consumo/` en el puerto 5500.
- **Cambiar `JWT_SECRET`** y ver qué pasa con los tokens ya emitidos. Spoiler: todos quedan **inválidos** (401), porque la firma ya no coincide.
- Un **cliente en Python con `httpx`** que inicie sesión y llame a la API.
- **"Entrar con Google"** (OpenID Connect) en la app del café.

### 👥 Revisión del compañero (la pide el profesor)

- **Como revisor:**
  - ¿`python -m pytest ejercicios` pasa **dos veces** o sale *skipped*?
  - `git grep -n JWT_SECRET`: ¿hay algún valor escrito?
  - ¿Un token vencido da 401 o 403?
  - ¿Qué dice su `DESPLIEGUE.md` que está ejecutado y qué pendiente?
- **Como autor:** elijo una observación, la corrijo (o anoto lo que solo se simuló) y explico qué cambió.

---

## 📖 Palabras del día

- **Autenticación:** comprobar **quién eres** (login, token). Si falla → **401**.
- **Autorización:** decidir **qué puedes hacer** (rol, dueño). Si falla → **403**.
- **Hash:** huella de la clave. Sirve para **comprobarla**, no para recuperarla.
- **Argon2 (argon2id):** el algoritmo de hash recomendado. Es lento **a propósito** y usa memoria, para frenar a quien prueba millones de claves.
- **Sal:** un valor aleatorio dentro de cada hash. La misma clave da hashes distintos.
- **JWT (JSON Web Token):** texto `cabecera.payload.firma` que dice quién eres y hasta cuándo vale.
- **Payload:** la parte del JWT con los datos: `sub` (correo), `role`, `iat` (cuándo se emitió), `exp` (cuándo vence). Se lee sin clave.
- **Firma (HS256):** sello hecho con `JWT_SECRET`. Si cambia una letra del payload, la firma ya no coincide.
- **Bearer:** la forma de enviar el token, en la cabecera `Authorization: Bearer <token>`. "Bearer" = "quien lo porta".
- **`OAuth2PasswordBearer` / `OAuth2PasswordRequestForm`:** las piezas de FastAPI que leen el token de la cabecera y el formulario de login (lo que activa el botón **Authorize** en `/docs`).
- **CORS:** la regla del **navegador** para que una página de un origen lea respuestas de otro origen.
- **Origen:** esquema + dominio + puerto (`http://127.0.0.1:5500`).
- **Preflight:** el `OPTIONS` que el navegador envía **antes** del pedido real, para preguntar si puede.
- **`fetch`:** la función de JavaScript para hacer pedidos desde una página. **`curl`:** lo mismo desde la terminal (sin CORS).
- **Variables de entorno / `.env`:** la configuración fuera del código. El `.env` no se sube; el `.env.example` sí, sin valores.
- **OAuth 2.0 / OpenID Connect:** el `access_token` da **permiso** para llamar APIs; el `id_token` (un JWT) dice **quién eres**. Es lo que usa "Entrar con Google".
- **Despliegue:** correr la API **fuera de mi máquina** (Render), con la base en la nube (Atlas).

**Lecturas opcionales del profesor:** [cómo funciona OpenID Connect](https://openid.net/developers/how-connect-works/) · [Seguridad en FastAPI](https://fastapi.tiangolo.com/tutorial/security/) · jwt.io (para ver un payload; nunca pegues tokens de sistemas reales).

---

### 💾 Mis commits (los hago yo)

```sh
cd ~/proyectos/EstudIA/estudia-backend-python
git push origin mis-notas                     # 1. sube el "Traer del profesor: Encuentro 8…" que ya está hecho
git status                                    # 2. revisar: deben salir los archivos del encuentro 8 (y NO el .env)
git add encuentros/08-jwt-y-despliegue
git commit -m "Mis notas: Encuentro 8 · JWT, permisos por rol, CORS y despliegue"
git push origin mis-notas
```

---

# API del café · JWT, configuración y consumo

La API de reservas del Café La Ladera, ahora **con identidad**: quien reserva inicia sesión, la barista ve la lista y cada cliente cancela lo suyo. Parte de la API del encuentro anterior; las piezas nuevas están en `src/` con un `# TODO` que completas tú. Mientras no las completes, la API no deja entrar a nadie: el TODO es lo que la protege.

## Preparar (una sola vez)

Desde la raíz del repositorio:

```bash
cd encuentros/08-jwt-y-despliegue/cafe_api
python -m venv .venv && source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env     # completa MONGO_URI, JWT_SECRET y SEED_PASSWORD (instrucciones dentro del archivo)
```

## Dos terminales, las dos dentro de `cafe_api/` y con el entorno activado

**Terminal 1 · la API** (puerto 8000; `/docs` en el navegador):

```bash
python src/seed.py                                 # BORRA y recrea la carta, los usuarios y las reservas de la base _dev
uvicorn main:app --app-dir src --port 8000
```

**Terminal 2 · pruebas y consumo:**

```bash
python -m pytest ejercicios/test_v1_login.py       # un archivo por vuelta
python -m pytest                                   # las pruebas completas, con MONGO_URI definida
```

## Las cuatro piezas con TODO

| Vuelta | Dónde | Qué completas | Prueba |
|---|---|---|---|
| 1 | `src/auth.py` · `authenticate_user` | correo y clave contra el hash; `None` si falla | `ejercicios/test_v1_login.py` |
| 2 | `src/security.py` · `decode_token` | algoritmo explícito, `exp` exigido y un error por estado | `ejercicios/test_v2_estados.py` |
| 3 | `src/service.py` · `authorize` | la barista puede con todo; un cliente, solo lo suyo | `ejercicios/test_v3_permisos.py` |
| 4 | `src/settings.py` · `allowed_origins` | orígenes permitidos desde el entorno | `ejercicios/test_v4_cors.py` |

Las funciones que ya vienen resueltas (`hash_password`, `verify_password`, `create_access_token`, `register_user`, `is_barista`, `jwt_secret`…) son los ejemplos que se muestran en clase.

## Rutas

| Ruta | Quién | Respuestas |
|---|---|---|
| `POST /token` (formulario `username`, `password`) | cualquiera | 200 `{access_token, token_type}` · 401 |
| `GET /preparations`, `GET /preparations/{sku}` | cualquiera | 200 · 404 |
| `POST /reservations` | con token | 201 · 401 · 404 · 409 · 422 |
| `GET /reservations` | solo barista | 200 · 401 · 403 |
| `GET`, `PATCH`, `DELETE /reservations/{id}` | la dueña o la barista | 200/204 · 401 · 403 · 404 |

Estados del token: **ausente** → 401 · **inválido** → 401 · **vencido** → 401 · **válido sin permiso** → 403.
Las claves del JSON son las que ya usa la página del café: `sku`, `name`, `description`, `price`, `reservable`, `cups_available` en la carta y `name`, `phone`, `sku`, `cups` en la reserva.

## Consumo desde fuera

- `curl` con token: la secuencia completa (login, token, id real, cancelar) está en el material de la clase.
- Página del café: `cd cafe_api && python -m http.server 5500 --bind 127.0.0.1 --directory consumo` y abre `http://127.0.0.1:5500`.
- Codespaces: el puerto 8000 y el 5500 se reenvían con URLs `https://<codespace>-8000.app.github.dev` y `-5500`; pon la URL de la API en la página y, en tu `.env`, `ALLOWED_ORIGINS=https://<codespace>-5500.app.github.dev`. Después reinicia `uvicorn`.

## Carpetas

`src/` (API) · `tests/` (pruebas completas contra MongoDB real; sin `MONGO_URI` salen *skipped*, no *passed*) · `ejercicios/` (una prueba por vuelta) · `scripts/` (demos) · `consumo/` (página de prueba) · `DESPLIEGUE.md` (ficha para correrla fuera de tu máquina).
