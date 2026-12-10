> **📝 MIS NOTAS** · Esta ficha es un **entregable de la Vuelta 4**: la lleno yo, pieza por pieza, con honestidad.
> - **ejecutado** = lo hice y lo vi (pego la salida). **simulado** = lo imité y digo cómo. **pendiente** = no lo hice y digo qué falta.
> - Las 4 primeras filas se pueden hacer **en mi computador** (WSL + MongoDB de Windows). Las 3 últimas necesitan un servicio en la nube (Render y Atlas): si piden tarjeta o algo de pago, quedan **pendiente**, y eso es válido.
> - Debajo, la ficha original del profesor.

---

# Ficha de despliegue · API del café

Prepara la API para correr **fuera de tu máquina**. Cada pieza lleva su estado; empieza todas en «por comprobar» y cámbialas solo cuando hayas hecho la comprobación.

## Estado (llénalo tú)

| Pieza | Estado | Cómo lo comprobé |
|---|---|---|
| API con `uvicorn` y `.env` en mi máquina | **ejecutado** | 9 dic 2026 · WSL + MongoDB 9.0.8 de Windows · `uvicorn main:app --app-dir src --port 8000` → `GET /preparations` 200 · `.env` fuera de git (`git status` no lo muestra) |
| Pruebas con MongoDB real, dos veces seguidas | **ejecutado** | `python -m pytest` → `42 passed` y otra vez `42 passed` · `python -m pytest ejercicios` → `20 passed` |
| Llamada con `curl` y token (200, 401, 403) | **ejecutado** | `GET /reservations`: sin token **401** · token de Sofía **403** · token de la barista **200** |
| Preflight CORS con `curl` (origen permitido y no permitido) | **ejecutado** | `OPTIONS` con `Origin: http://127.0.0.1:5500` → **200** + `access-control-allow-origin` · `Origin: https://otro-sitio.example` → **400** sin la cabecera |
| `fetch` desde la página en el navegador | **pendiente** | Falta abrir `consumo/` en el puerto 5500, iniciar sesión y "Ver todas las reservas" |
| API en un servicio de alojamiento (remoto) | **pendiente** | No desplegué en Render; antes hay que revisar hoy si el plan gratis pide tarjeta |
| MongoDB en la nube (remoto) | **pendiente** | No creé el cluster en Atlas (usuario de base, IP permitida y `seed.py` con su URI) |

Valores posibles: **ejecutado** (lo hice y lo vi), **simulado** (lo imité, y digo cómo) o **pendiente** (no lo hice, y digo qué falta).

## Antes de empezar: verifica las condiciones vigentes

Los planes gratuitos cambian. **No supongas que lo gratuito dura para siempre**: antes de crear nada, abre la página de precios del servicio y comprueba hoy:

- si existe un plan gratuito para servicios web y qué límites tiene (horas al mes, memoria, si el servicio se duerme tras unos minutos sin tráfico);
- si pide tarjeta para activarlo;
- si ofrece MongoDB (normalmente no: se usa Atlas con su propia lista de IP permitidas).

Si algo exige una cuenta de pago, **no sigas**: deja el estado «pendiente» y anota qué faltó. Es un resultado válido.

## Configuración (la misma local y remota)

Lo que cambia entre tu máquina y el servidor son **variables de entorno**; nunca van en el código ni en el repositorio.

| Variable | Qué es | Local | Remoto |
|---|---|---|---|
| `MONGO_URI` | cadena de conexión | `.env` | variable del panel del servicio |
| `MONGO_DB` | base (termina en `_dev`) | `.env` | variable del panel |
| `JWT_SECRET` | clave de firma | `.env` | variable del panel (secreta, **distinta** de la local) |
| `JWT_EXPIRE_MINUTES` | vida del token | `.env` | variable del panel |
| `ALLOWED_ORIGINS` | orígenes del navegador permitidos | `.env` | dirección real de la página |

## Receta para un servicio web de Python (Render)

1. Sube el código a un repositorio propio, sin `.env`.
2. Crea un **Web Service** conectado a ese repositorio, con raíz en `cafe_api`.
3. Construcción: `pip install -r requirements.txt`
4. Arranque: `uvicorn main:app --app-dir src --host 0.0.0.0 --port $PORT`
5. En el apartado de variables de entorno crea las cinco de la tabla (`JWT_SECRET` nueva para el servidor).
6. Cuando esté en línea abre `/docs` en su dirección pública y prueba `GET /preparations` (no pide token).
7. Cambia `ALLOWED_ORIGINS` por la dirección real de tu página y vuelve a desplegar.

## Inicializar la base remota (Atlas)

Una base nueva está vacía: sin carta no hay qué reservar y sin usuarios nadie puede iniciar sesión. Siembra **desde tu máquina**, apuntando a la base de práctica del cluster:

1. En Atlas: crea un usuario de base de datos y agrega tu IP a la lista de acceso; copia la cadena de conexión.
2. En tu `.env` (o en variables solo para este comando): `MONGO_URI` de Atlas, `MONGO_DB=cafe_dev`, `SEED_PASSWORD` con una clave de práctica.
3. `python src/seed.py`.

**Advertencia:** `seed.py` **borra** y recrea `products`, `users` y `reservations`. Úsalo solo en una base de práctica, nunca donde haya datos que quieras conservar.
4. Cuando termines, quita `SEED_PASSWORD` de tu `.env` y de cualquier variable del servidor: el servicio no la necesita.

## Qué comprobar después (remoto)

- `GET /preparations` responde 200 sin token.
- `GET /reservations` sin token responde 401 y, con un token de cliente, 403.
- El primer acceso tras un rato sin uso puede tardar: verifica si hoy el servicio gratuito se duerme.
- Los registros del servicio no muestran claves ni tokens.

## Si algo falla

- **No conecta con MongoDB:** revisa la lista de IP del cluster y el usuario de base de datos.
- **Error 500 al iniciar sesión:** falta `JWT_SECRET` en las variables del servicio.
- **El navegador bloquea la llamada:** el origen de tu página no está en `ALLOWED_ORIGINS` (o falta un método o cabecera); `curl` no se queja porque no aplica CORS.
