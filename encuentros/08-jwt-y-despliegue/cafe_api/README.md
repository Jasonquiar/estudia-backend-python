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
