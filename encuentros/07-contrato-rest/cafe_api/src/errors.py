"""Las dos formas de decir que no, sin HTTP: el servicio lanza estas excepciones y main.py las traduce a 404 y 409."""

# 📝 MIS NOTAS (Encuentro 7 · 7 dic 2026)
#
# 🎯 Idea central:
#    El servicio NO conoce HTTP: no sabe qué es un 404. Solo dice "no existe" o "la regla no lo permite"
#    lanzando una de estas dos excepciones. main.py las traduce a códigos.
#
# ☕ Analogía: el barista dice "no tenemos Chemex" o "solo 2 tazas por persona".
#    El que lo traduce al "formulario" (el código HTTP) es la ventanilla (main.py).
#
# 💡 Ventaja: si mañana la regla se usa desde un bot de WhatsApp en vez de HTTP, el servicio no cambia.
#    Y se puede probar sin levantar ningún servidor.


class NotFoundError(Exception):
    """El recurso no existe (sku o reserva desconocidos): 404."""


class BusinessRuleError(Exception):
    """Los datos son válidos pero una regla del café los rechaza: 409."""

# ❓ PREGUNTAS DE REPASO (responde sin mirar arriba)
# 1. ¿Qué diferencia hay entre "no existe" (404) y "no se permite" (409)? Da un ejemplo de cada uno.
# 2. ¿Por qué estas clases están vacías? ¿Qué heredan de Exception?
