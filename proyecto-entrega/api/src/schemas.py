"""Los contratos de entrada y de salida. Los de entrada (`*In`, `*Patch`)
se validan antes de entrar a la ruta; los de salida (`*Out`) comprueban la respuesta después de ejecutarla.
Las claves son las mismas que ya usa la página del café."""
# 📝 Resumen: contratos de entrada y salida. E8: owner y TokenOut · Entrega: kind (Strategy), RegisterIn, UserOut, TastingOut, HealthOut.
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator

Kind = Literal["regular", "tasting"]  # otro valor → 422 antes de llegar a la ruta


class PreparationOut(BaseModel):
    sku: str
    name: str
    description: str
    price: int
    reservable: bool
    cups_available: int


class ReservationIn(BaseModel):
    kind: Kind = Field("regular", description="regular = tazas de la carta · tasting = cupo en la cata del sábado")
    name: str = Field(min_length=2, max_length=80)
    phone: str = Field(pattern=r"^3\d{9}$", description="Celular colombiano de 10 dígitos")
    sku: Optional[str] = Field(None, min_length=1, description="Obligatorio en regular; en tasting no se usa")
    cups: int = Field(strict=True, ge=1, description="Tazas (regular) o cupos (tasting): entero de 1 en adelante")

    @model_validator(mode="after")
    def sku_only_for_regular(self):
        if self.kind == "regular" and not self.sku:
            raise ValueError("sku es obligatorio para una reserva regular")
        if self.kind == "tasting":
            self.sku = None  # la cata no es una preparación de la carta
        return self


class ReservationOut(BaseModel):
    id: str
    kind: Kind = "regular"
    name: str
    phone: str
    sku: Optional[str] = None
    cups: int
    owner: Optional[str] = None  # correo de quien reservó (E8)


class ReservationPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    cups: int = Field(strict=True, ge=1)


class ErrorOut(BaseModel):
    detail: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class RegisterIn(BaseModel):
    """Crear cuenta desde la página: siempre como cliente (customer). Las baristas solo se siembran."""
    model_config = ConfigDict(extra="forbid")
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", max_length=120)
    password: str = Field(min_length=8, max_length=72)


class UserOut(BaseModel):
    email: str
    role: str


class TastingOut(BaseModel):
    seats: int
    taken: int
    left: int
    price: int
    max_per_person: int


class HealthOut(BaseModel):
    status: str
