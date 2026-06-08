"""Endpoints de gestiones académicas."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.endpoints.auth import get_current_user
from app.core.database import get_db
from app.models import GestionAcademica, Usuario
from app.schemas.gestion_academica import (
    GestionAcademicaCreate,
    GestionAcademicaItem,
    GestionAcademicaListResponse,
    GestionAcademicaUpdateVentana,
)

router = APIRouter(prefix="/gestiones", tags=["gestiones"])


def _to_item(g: GestionAcademica) -> GestionAcademicaItem:
    return GestionAcademicaItem(
        id=g.id,
        nombre=g.nombre,
        fecha_inicio=g.fecha_inicio,
        fecha_fin=g.fecha_fin,
        activa=g.activa,
        fecha_inicio_registro_estudiantes=g.fecha_inicio_registro_estudiantes,
        fecha_fin_registro_estudiantes=g.fecha_fin_registro_estudiantes,
    )


@router.get(
    "",
    response_model=GestionAcademicaListResponse,
    summary="Listar gestiones académicas",
)
async def listar_gestiones(
    db: AsyncSession = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    q = select(GestionAcademica).order_by(GestionAcademica.activa.desc(), GestionAcademica.id.desc())
    result = await db.execute(q)
    gestiones = result.scalars().all()
    return GestionAcademicaListResponse(gestiones=[_to_item(g) for g in gestiones])


@router.post(
    "",
    response_model=GestionAcademicaItem,
    status_code=status.HTTP_201_CREATED,
    summary="Crear gestión académica",
)
async def crear_gestion(
    body: GestionAcademicaCreate,
    db: AsyncSession = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    existing = await db.execute(
        select(GestionAcademica).where(GestionAcademica.nombre == body.nombre)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail=f"Ya existe una gestión con nombre '{body.nombre}'")

    gestion = GestionAcademica(
        nombre=body.nombre,
        fecha_inicio=body.fecha_inicio,
        fecha_fin=body.fecha_fin,
        activa=False,
        fecha_inicio_registro_estudiantes=body.fecha_inicio_registro_estudiantes,
        fecha_fin_registro_estudiantes=body.fecha_fin_registro_estudiantes,
    )
    db.add(gestion)
    await db.flush()
    return _to_item(gestion)


@router.patch(
    "/{gestion_id}/activar",
    response_model=GestionAcademicaItem,
    summary="Activar gestión académica",
    description="Activa una gestión y desactiva la anterior automáticamente.",
)
async def activar_gestion(
    gestion_id: int,
    db: AsyncSession = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    q = select(GestionAcademica).where(GestionAcademica.id == gestion_id)
    result = await db.execute(q)
    gestion = result.scalar_one_or_none()
    if not gestion:
        raise HTTPException(status_code=404, detail="Gestión no encontrada")

    await db.execute(
        update(GestionAcademica)
        .where(GestionAcademica.activa == True)
        .values(activa=False)
    )
    gestion.activa = True
    return _to_item(gestion)


@router.patch(
    "/{gestion_id}/ventana",
    response_model=GestionAcademicaItem,
    summary="Actualizar ventana de registro de estudiantes",
    description="Configura las fechas en que se permite importar estudiantes para esta gestión.",
)
async def actualizar_ventana(
    gestion_id: int,
    body: GestionAcademicaUpdateVentana,
    db: AsyncSession = Depends(get_db),
    _: Usuario = Depends(get_current_user),
):
    q = select(GestionAcademica).where(GestionAcademica.id == gestion_id)
    result = await db.execute(q)
    gestion = result.scalar_one_or_none()
    if not gestion:
        raise HTTPException(status_code=404, detail="Gestión no encontrada")

    gestion.fecha_inicio_registro_estudiantes = body.fecha_inicio_registro_estudiantes
    gestion.fecha_fin_registro_estudiantes = body.fecha_fin_registro_estudiantes
    return _to_item(gestion)
