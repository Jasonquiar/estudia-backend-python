# Encuentro 7 · Contrato REST, validación y flujo HTTP

**Pregunta del día:** si la regla vive solo en la página, ¿qué pasa cuando alguien le escribe directo al servidor?

También puedes ver el material en el navegador: https://live.maikoldiaz.dev/backend-python/07/material/

Continuamos con el inventario del encuentro 6, ahora como la carta del Café La Ladera: la colección `products`, el `sku` y las `existencias` (tazas de hoy). Python 3.11 o posterior.

| Carpeta | Uso |
| --- | --- |
| `cafe_api/` | La API del café con FastAPI: rutas, esquemas, servicio con las reglas, repositorios y pruebas HTTP. Su `README.md` explica cómo prepararla y qué completar |

Los comandos se ejecutan **desde dentro de `cafe_api/`**. Necesitas MongoDB y la variable `MONGO_URI`, igual que en el encuentro anterior (Docker, Atlas M0 o Codespaces: https://codespaces.new/maikoldiaz/estudia-backend-python?quickstart=1).
