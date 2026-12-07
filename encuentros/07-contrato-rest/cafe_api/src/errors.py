"""Las dos formas de decir que no, sin HTTP: el servicio lanza estas excepciones y main.py las traduce a 404 y 409."""


class NotFoundError(Exception):
    """El recurso no existe (sku o reserva desconocidos): 404."""


class BusinessRuleError(Exception):
    """Los datos son válidos pero una regla del café los rechaza: 409."""
