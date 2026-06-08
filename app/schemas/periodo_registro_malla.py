"""Esquemas Pydantic para períodos de registro de malla curricular."""
from datetime import date, datetime

from pydantic import BaseModel, Field, model_validator


class PeriodoRegistroMallaCreate(BaseModel):
    descripcion: str = Field(description="Descripción del período (ej. 'Plan Curricular 2024-2028')")
    fecha_inicio: date = Field(description="Inicio de la ventana de importación")
    fecha_fin: date = Field(description="Fin de la ventana de importación")

    @model_validator(mode='after')
    def validar_rango(self) -> 'PeriodoRegistroMallaCreate':
        if self.fecha_fin < self.fecha_inicio:
            raise ValueError('fecha_fin debe ser mayor o igual a fecha_inicio')
        return self


class PeriodoRegistroMallaItem(BaseModel):
    id: int
    descripcion: str
    fecha_inicio: date
    fecha_fin: date
    activa: bool
    creada_en: datetime
    total_importados: int = 0
    mallas_importadas: list[str] = []


class PeriodoRegistroMallaListResponse(BaseModel):
    periodos: list[PeriodoRegistroMallaItem]
