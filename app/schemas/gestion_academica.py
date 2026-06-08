"""Esquemas para gestiones académicas."""
from datetime import date
from typing import Optional

from pydantic import BaseModel, Field, model_validator


class GestionAcademicaCreate(BaseModel):
    """Request para crear una gestión académica."""
    nombre: str = Field(description="Nombre de la gestión (ej. I-2026)")
    fecha_inicio: date = Field(description="Fecha de inicio del período")
    fecha_fin: date = Field(description="Fecha de fin del período")
    fecha_inicio_registro_estudiantes: Optional[date] = Field(None, description="Inicio ventana de registro de estudiantes")
    fecha_fin_registro_estudiantes: Optional[date] = Field(None, description="Fin ventana de registro de estudiantes")

    @model_validator(mode='after')
    def validar_rangos(self) -> 'GestionAcademicaCreate':
        if self.fecha_fin < self.fecha_inicio:
            raise ValueError('fecha_fin debe ser mayor o igual a fecha_inicio')
        ini_r = self.fecha_inicio_registro_estudiantes
        fin_r = self.fecha_fin_registro_estudiantes
        if (ini_r is None) != (fin_r is None):
            raise ValueError('Debe proveer ambas fechas de registro de estudiantes o ninguna')
        if ini_r is not None and fin_r < ini_r:
            raise ValueError('fecha_fin_registro_estudiantes debe ser mayor o igual a fecha_inicio_registro_estudiantes')
        return self


class GestionAcademicaUpdateVentana(BaseModel):
    """Request para actualizar la ventana de registro de estudiantes de una gestión."""
    fecha_inicio_registro_estudiantes: Optional[date] = Field(None, description="Inicio ventana de registro de estudiantes")
    fecha_fin_registro_estudiantes: Optional[date] = Field(None, description="Fin ventana de registro de estudiantes")

    @model_validator(mode='after')
    def validar_ventana(self) -> 'GestionAcademicaUpdateVentana':
        ini = self.fecha_inicio_registro_estudiantes
        fin = self.fecha_fin_registro_estudiantes
        if (ini is None) != (fin is None):
            raise ValueError('Debe proveer ambas fechas o ninguna')
        if ini is not None and fin < ini:
            raise ValueError('fecha_fin_registro_estudiantes debe ser mayor o igual a fecha_inicio_registro_estudiantes')
        return self


class GestionAcademicaItem(BaseModel):
    """Fila de la lista de gestiones."""
    id: int
    nombre: str
    fecha_inicio: date
    fecha_fin: date
    activa: bool
    fecha_inicio_registro_estudiantes: Optional[date] = None
    fecha_fin_registro_estudiantes: Optional[date] = None


class GestionAcademicaListResponse(BaseModel):
    """Lista de gestiones académicas."""
    gestiones: list[GestionAcademicaItem]
