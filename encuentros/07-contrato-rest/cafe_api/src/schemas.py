"""Los contratos de entrada y de salida. Los de entrada (`*In`, `*Patch`)
se validan antes de entrar a la ruta; los de salida (`*Out`) comprueban la respuesta después de ejecutarla.
Las claves van en español porque son las mismas que ya usa la página del café."""
from pydantic import BaseModel, Field


class PreparationOut(BaseModel):
    sku: str
    name: str
    description: str
    price: int
    reservable: bool
    cups_available: int


class ReservationIn(BaseModel):
    # TODO (V2): name con min_length=2 y max_length=80
    name: str
    # TODO (V2): phone con pattern r"^3\d{9}$" (celular de 10 dígitos que empieza por 3)
    phone: str
    sku: str = Field(min_length=1)
    cups: int = Field(strict=True, ge=1, description="Entero de 1 en adelante")


class ReservationOut(BaseModel):
    id: str
    name: str
    phone: str
    sku: str
    cups: int


class ReservationPatch(BaseModel):
    # TODO (V4): importa ConfigDict y agrega model_config = ConfigDict(extra="forbid"): un campo no previsto debe ser 422
    cups: int = Field(strict=True, ge=1)


class ErrorOut(BaseModel):
    detail: str
