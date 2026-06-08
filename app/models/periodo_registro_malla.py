"""Modelo PeriodoRegistroMalla — períodos habilitados para importar malla curricular."""
from datetime import date, datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, Boolean, Date, DateTime, Identity, Text, func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.malla_curricular import MallaCurricular


class PeriodoRegistroMalla(Base):
    """Período temporal en que se permite importar o actualizar la malla curricular."""

    __tablename__ = "periodos_registro_malla"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    descripcion: Mapped[str] = mapped_column(Text, nullable=False)
    fecha_inicio: Mapped[date] = mapped_column(Date, nullable=False)
    fecha_fin: Mapped[date] = mapped_column(Date, nullable=False)
    activa: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default=text("false")
    )
    creada_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    mallas_importadas: Mapped[list["MallaCurricular"]] = relationship(
        "MallaCurricular", back_populates="periodo"
    )
