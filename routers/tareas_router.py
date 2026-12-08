from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.security import OAuth2PasswordBearer
import jwt

from config import ALGORITHM, SECRET_KEY
from modelos import ActualizarTarea, CrearTarea, RespuestaTarea
from services.tareas_services import (
    actualizar_tarea_servicio,
    crear_tarea_servicio,
    eliminar_tarea_servicio,
    listar_tareas_servicio,
)


router = APIRouter(prefix="/tareas", tags=["Tareas"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


def obtener_db_dep():
    import main

    yield from main.obtener_db()


def obtener_usuario_actual(token: str = Depends(oauth2_scheme)) -> int:
    try:
        datos = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="El token expiro")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="El token es invalido")

    id_usuario = datos.get("sub")
    if id_usuario is None:
        raise HTTPException(status_code=401, detail="Token inválido o sin sujeto")

    try:
        return int(id_usuario)
    except (ValueError, TypeError):
        raise HTTPException(status_code=401, detail="Token inválido o sin sujeto")


@router.post("", response_model=RespuestaTarea, status_code=201)
def crear_tarea(
    tarea: CrearTarea,
    el_cursor=Depends(obtener_db_dep),
    usuario_id: int = Depends(obtener_usuario_actual),
):
    return crear_tarea_servicio(tarea, el_cursor, usuario_id)


@router.get("", response_model=list[RespuestaTarea])
def revisar_tareas(
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    el_cursor=Depends(obtener_db_dep),
    usuario_id: int = Depends(obtener_usuario_actual),
):
    return listar_tareas_servicio(el_cursor, usuario_id, limit=limit, offset=offset)


@router.patch("/{id_tarea}", response_model=RespuestaTarea)
def actualizar_datos(
    id_tarea: int,
    nuevo_dato: ActualizarTarea,
    el_cursor=Depends(obtener_db_dep),
    usuario_id: int = Depends(obtener_usuario_actual),
):
    return actualizar_tarea_servicio(id_tarea, nuevo_dato, el_cursor, usuario_id)


@router.delete("/{id_tarea}")
def eliminar_tarea(
    id_tarea: int,
    el_cursor=Depends(obtener_db_dep),
    usuario_id: int = Depends(obtener_usuario_actual),
):
    return eliminar_tarea_servicio(id_tarea, el_cursor, usuario_id)