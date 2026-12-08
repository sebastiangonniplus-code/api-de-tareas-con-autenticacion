from datetime import date
from pydantic import BaseModel, Field
from enum import Enum

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class EstadoTarea(str, Enum):
     #Modela los estados que puede tener una tarea
     PENDIENTE = "Pendiente"
     EN_PROGRESO = "En progreso"
     COMPLETO = "Completo"

class CrearTarea(BaseModel):
    # Modela una tarea
    descripcion: str = Field(..., min_length=1)
    fecha_de_creacion: date = Field(default_factory=date.today)
    estado: EstadoTarea = EstadoTarea.PENDIENTE


class RespuestaTarea(BaseModel):
    # Modela una respuesta a la tarea.
    id_tarea: int
    descripcion: str
    fecha_de_creacion: date
    estado: EstadoTarea


class ActualizarTarea(BaseModel):
    # Modela una tarea actualizada
    descripcion: str | None = None
    estado: EstadoTarea | None = None


class CrearUsuario(BaseModel):
    # Modela la creacion de un usuario del sistema.
    nombre_usuario: str = Field(..., min_length=8)
    contraseña_usuario: str = Field(..., min_length=8)
    fecha_de_creacion: date = Field(default_factory=date.today)


class RespuestaUsuario(BaseModel):
    # Modela como se ve el usuario en el sistema.
    nombre_usuario: str
    fecha_de_creacion: date
    id_usuario: int


class LoguearUsuario(BaseModel):
    # Modela el logueo del usuario.
    nombre_usuario: str
    contraseña_usuario: str

