"""Los contratos de entrada y de salida. Los de entrada (`*In`, `*Patch`)
se validan antes de entrar a la ruta; los de salida (`*Out`) comprueban la respuesta después de ejecutarla.
Las claves son las mismas que ya usa la página del café."""
# 📝 Resumen: contratos de entrada y salida. Nuevo en el E8: owner en ReservationOut y TokenOut.
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class PreparationOut(BaseModel):
    sku: str
    name: str
    description: str
    price: int
    reservable: bool
    cups_available: int


class ReservationIn(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    phone: str = Field(pattern=r"^3\d{9}$", description="Celular colombiano de 10 dígitos")
    sku: str = Field(min_length=1)
    cups: int = Field(strict=True, ge=1, description="Entero de 1 en adelante")


class ReservationOut(BaseModel):
    id: str
    name: str
    phone: str
    sku: str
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
