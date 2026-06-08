"""Endpoints para gestión de períodos de importación de malla curricular."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.endpoints.auth import get_current_user
from app.core.database import get_db
from app.models import Usuario
from app.models.periodo_registro_malla import PeriodoRegistroMalla
from app.schemas.periodo_registro_malla import (
    PeriodoRegistroMallaCreate,
    PeriodoRegistroMallaItem,
    PeriodoRegistroMallaListResponse,
)

router = APIRouter(prefix="/periodos-registro-malla", tags=["periodos-registro-malla"])


def _to_item(p: PeriodoRegistroMalla) -> PeriodoRegistroMallaItem:
    mallas = p.mallas_importadas or []
    nombres_distintos = sorted({m.nombre_malla for m in mallas if m.nombre_malla})
    return PeriodoRegistroMallaItem(
        id=p.id,
        descripcion=p.descripcion,
        fecha_inicio=p.fecha_inicio,
        fecha_fin=p.fecha_fin,
        activa=p.activa,
        creada_en=p.creada_en,
        total_importados=len(mallas),
        mallas_importadas=nombres_distintos,
    )


def _q_con_mallas():
    return (
        select(PeriodoRegistroMalla)
        .options(selectinload(PeriodoRegistroMalla.mallas_importadas))
    )


@router.get(
    "",
    response_model=PeriodoRegistroMallaListResponse,
    summary="Listar períodos de importación de malla",
)
async def listar_periodos(
    db: AsyncSession = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    q = _q_con_mallas().order_by(PeriodoRegistroMalla.id.desc())
    result = await db.execute(q)
    periodos = result.scalars().all()
    return PeriodoRegistroMallaListResponse(periodos=[_to_item(p) for p in periodos])


@router.post(
    "",
    response_model=PeriodoRegistroMallaItem,
    status_code=status.HTTP_201_CREATED,
    summary="Crear período de importación de malla",
)
async def crear_periodo(
    body: PeriodoRegistroMallaCreate,
    db: AsyncSession = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    periodo = PeriodoRegistroMalla(
        descripcion=body.descripcion,
        fecha_inicio=body.fecha_inicio,
        fecha_fin=body.fecha_fin,
        activa=False,
    )
    db.add(periodo)
    await db.flush()
    await db.refresh(periodo, ["mallas_importadas"])
    return _to_item(periodo)


@router.patch(
    "/{periodo_id}/activar",
    response_model=PeriodoRegistroMallaItem,
    summary="Activar período (desactiva el anterior)",
)
async def activar_periodo(
    periodo_id: int,
    db: AsyncSession = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    q = _q_con_mallas().where(PeriodoRegistroMalla.id == periodo_id)
    result = await db.execute(q)
    periodo = result.scalar_one_or_none()
    if not periodo:
        raise HTTPException(status_code=404, detail="Período no encontrado")

    await db.execute(
        update(PeriodoRegistroMalla).where(PeriodoRegistroMalla.activa == True).values(activa=False)
    )
    periodo.activa = True
    return _to_item(periodo)


@router.patch(
    "/{periodo_id}/desactivar",
    response_model=PeriodoRegistroMallaItem,
    summary="Cerrar manualmente un período activo",
)
async def desactivar_periodo(
    periodo_id: int,
    db: AsyncSession = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    q = _q_con_mallas().where(PeriodoRegistroMalla.id == periodo_id)
    result = await db.execute(q)
    periodo = result.scalar_one_or_none()
    if not periodo:
        raise HTTPException(status_code=404, detail="Período no encontrado")

    periodo.activa = False
    return _to_item(periodo)
