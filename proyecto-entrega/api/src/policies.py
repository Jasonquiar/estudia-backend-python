"""Patrón Strategy (E9): cada tipo de reserva (`kind`) trae su propia regla.
El servicio no pregunta "¿si es cata haz esto, si no aquello?": pide policy_for(kind) y usa lo que la política sabe hacer.
Agregar un tipo nuevo = una clase nueva registrada en POLICIES; el servicio no se toca."""
# 📝 Resumen: regular = hasta 2 tazas por persona, gasta tazas · tasting = cata del sábado, 8 cupos, 1 por persona, no gasta tazas.
from errors import BusinessRuleError


class RegularReservation:
    """La reserva de siempre: tazas de una preparación de la carta."""

    kind = "regular"
    uses_stock = True  # descuenta cups_available de la preparación (las 50 tazas del día)
    MAX_PER_PERSON = 2

    def check(self, reservations, phone, cups, exclude_id=None):
        already = reservations.cups_by_phone(phone, kind=self.kind, exclude_id=exclude_id)
        if already + cups > self.MAX_PER_PERSON:
            raise BusinessRuleError(f"Máximo {self.MAX_PER_PERSON} tazas por persona al día")


class TastingReservation:
    """La cata del sábado: cupos propios, no tazas de la carta."""

    kind = "tasting"
    uses_stock = False  # la cata no gasta las 50 tazas del día
    SEATS = 8
    MAX_PER_PERSON = 1
    PRICE = 45000

    def check(self, reservations, phone, cups, exclude_id=None):
        if cups > self.MAX_PER_PERSON:
            raise BusinessRuleError(f"En la cata hay máximo {self.MAX_PER_PERSON} cupo por persona")
        if reservations.cups_by_phone(phone, kind=self.kind, exclude_id=exclude_id) + cups > self.MAX_PER_PERSON:
            raise BusinessRuleError("Ese celular ya tiene su cupo en la cata")
        if reservations.cups_of_kind(self.kind, exclude_id=exclude_id) + cups > self.SEATS:
            raise BusinessRuleError("Ya no quedan cupos para la cata del sábado")

    def status(self, reservations):
        taken = reservations.cups_of_kind(self.kind)
        return {"seats": self.SEATS, "taken": taken, "left": max(self.SEATS - taken, 0), "price": self.PRICE,
                "max_per_person": self.MAX_PER_PERSON}


POLICIES = {policy.kind: policy for policy in (RegularReservation(), TastingReservation())}
KINDS = tuple(POLICIES)


def policy_for(kind):
    """La estrategia de ese tipo. Un kind desconocido no llega aquí: schemas.py lo frena antes con 422."""
    return POLICIES[kind or "regular"]  # reservas viejas (sin kind) son regulares
