# Decisiones · API del Café La Ladera

Cada decisión con el mismo formato: **Contexto**, **Opciones**, **Decidí** y **Cómo lo compruebo**. La primera es la que pide el criterio 4 de la entrega. Las otras explican por qué la publicación quedó así.

---

## 1. La cata del sábado con el patrón Strategy

**Contexto.** La página del café tiene una cata los sábados: 8 cupos a $45.000. Hasta el E8 la API solo conocía una clase de reserva, con la regla "máximo 2 tazas por persona" escrita dentro de `service.py`. La cata tiene otra regla: 8 cupos en total, 1 por persona, y **no gasta** las 50 tazas de la carta.

**Opciones.**
1. Un `if kind == "tasting": … else: …` dentro de `create_reservation`, `update_cups` y `cancel_reservation`.
2. Una colección y unas rutas aparte para la cata (`/tastings`).
3. **Strategy:** un campo `kind` en la reserva y una clase por tipo (`RegularReservation`, `TastingReservation`) en `policies.py`. Cada clase sabe su regla (`check`) y si gasta tazas (`uses_stock`), y el servicio solo pide `policy_for(kind)`.

**Decidí** la opción 3.
- Con la 1, cada tipo nuevo obliga a tocar varios `if` repartidos por el servicio, y es fácil olvidar uno. Por ejemplo, devolver tazas al cancelar una cata, que nunca las gastó.
- La 2 duplica rutas, permisos y pruebas que ya funcionan (crear, leer, cancelar, `owner`, 401 y 403).
- Con la 3, la cata usa **las mismas rutas** y la misma autorización del E8, y agregar un tipo es agregar una clase a `POLICIES`.

Un tipo desconocido se frena en `schemas.py` con `Literal["regular", "tasting"]` (**422**). La regla que no se cumple sale del servicio como **409**, igual que en el E7.

Límite que acepto: el conteo de cupos de la cata es "leer y luego insertar". Si dos personas apartan el último cupo **en el mismo milisegundo**, podrían quedar 9. Con 8 cupos y una página de clase, lo acepto y lo dejo escrito. La solución atómica sería un contador con `$inc` y un filtro `$lt: 8`, como hace `products_repo.reserve` con las tazas.

**Cómo lo compruebo.**
- `python -m pytest tests/test_entrega.py`: hay pruebas para la cata, que no gasta tazas (`test_tasting_does_not_spend_cups`), 1 cupo por persona, solo 8 cupos, un `kind` inválido (422) y los límites separados de cada tipo.
- Las 42 pruebas del E8 siguen pasando sin cambios: la reserva regular se comporta igual que antes.
- En la página: sección **Cata del sábado** → "Apartar mi cupo" dos veces con el mismo celular → la segunda vez sale **409 · Ese celular ya tiene su cupo en la cata**.

---

## 2. La base en producción se llama `cafe_entrega_dev`

**Contexto.** `connection.py` (desde el E6) solo deja escribir y borrar en bases que terminan en `_dev` o `test_<uuid>`. Es una protección para no borrar datos reales por error. En Atlas uso el mismo cluster con el que me conecto desde Compass, y ahí puede haber bases de otros encuentros. Además, `seed.py` **borra y vuelve a crear** sus colecciones.

**Opciones.** (a) Quitar la protección y usar `cafe_prod`. (b) Usar `cafe_dev`, que quizá ya exista en mi cluster. (c) Usar una base nueva, solo de la entrega, que termine en `_dev`.

**Decidí** la (c): `MONGO_DB=cafe_entrega_dev` en Vercel y en mi `.env` de Atlas. No toco la protección del curso, y sembrar esta base no pisa nada de lo que ya tenía en Atlas. El nombre `_dev` es honesto: esto es una publicación de práctica, no un café real.

**Cómo lo compruebo.** En Compass aparece `cafe_entrega_dev`, con `products`, `users` y `reservations`, al lado de mis otras bases, que siguen intactas. Si alguien pone `MONGO_DB=cafe_prod` en Vercel, `/health` sigue en 200, pero `/preparations` responde **503** con el mensaje "Solo se escribe y se borra en bases <proyecto>_dev…".

---

## 3. Dos proyectos de Vercel (API y página) unidos por CORS

**Contexto.** Entrego la API (con su `/docs`) y también la página del café, para ver todo lo del curso de forma gráfica.

**Opciones.** (a) Un solo proyecto: la API sirve también los archivos de la página. (b) **Dos proyectos** del mismo repositorio: `api/` (Python) y `web/` (estática), cada uno con su URL.

**Decidí** la (b).
- Es como se separan en la vida real el backend y el frontend, y cada uno se publica sin tocar el otro.
- Me obliga a usar lo que aprendí de CORS en el E8: la API solo acepta llamadas del navegador que vengan de la URL de la página (`ALLOWED_ORIGINS`).
- El costo es una variable más que configurar, y que la primera llamada tiene un preflight (`OPTIONS`).

**Cómo lo compruebo.** `python scripts/smoke.py <url-api> <url-web>` revisa que la API devuelva `access-control-allow-origin` con la URL de la página. En la página, la sección **Detrás de escena** muestra cada llamada. Si CORS falla, aparece "— Sin respuesta" (status 0), y en F12 → Consola, el error de CORS.

---

## 4. Crear cuenta desde la página, siempre como cliente

**Contexto.** En el E8 los usuarios solo existían si los sembraba `seed.py` con la clave del profesor (`SEED_PASSWORD`). Esa clave no se publica, así que una persona que visite la página no tendría con qué entrar.

**Decidí** agregar `POST /register`. Crea la cuenta **siempre con rol `customer`**, y la barista solo se siembra. El contrato `RegisterIn` tiene `extra="forbid"`: si alguien manda `"role": "barista"`, recibe **422**, no una cuenta de barista. Se guarda el hash de la clave, nunca la clave (argon2, como en el E8). Un correo repetido da **409**.

**Cómo lo compruebo.** `test_register_rejects_duplicates_and_roles` y `test_register_then_login_as_customer`. El script de humo crea una cuenta nueva en cada corrida, así que no necesita ninguna clave mía.
