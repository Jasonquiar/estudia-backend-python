"""Las dos formas de decir que no, sin HTTP: el servicio lanza estas excepciones y main.py las traduce a 404 y 409."""
# 📝 Resumen: 404, 409 y (nuevo) 403. El 401 no está aquí: lo decide main.py con el token.


class NotFoundError(Exception):
    """El recurso no existe (sku o reserva desconocidos): 404."""


class BusinessRuleError(Exception):
    """Los datos son válidos pero una regla del café los rechaza: 409."""


class ForbiddenError(Exception):
    """La persona está identificada, pero la regla no le permite esto (E8): 403."""
