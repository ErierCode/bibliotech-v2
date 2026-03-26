from typing import Any

from pydantic import BaseModel, Field


class ErrorBody(BaseModel):
    """Cuerpo JSON homogéneo para errores de negocio y 404."""

    error: str = Field(..., examples=["El libro no está disponible"])


class ValidationErrorBody(BaseModel):
    """Respuesta de validación (422)."""

    error: str = Field(default="Error de validación")
    detail: list[Any] = Field(default_factory=list)
