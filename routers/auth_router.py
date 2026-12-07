from fastapi import APIRouter, HTTPException, Depends
from pwdlib import PasswordHash
import sqlite3

from modelos import CrearUsuario, RespuestaUsuario, LoguearUsuario, Token
from services.auth_service import crear_access_token


router = APIRouter(tags=["Autenticación y Usuarios"])
password_hash = PasswordHash.recommended()


def get_obtener_db():
    import main
    return main.obtener_db


def obtener_db_dep():
    import main
    yield from main.obtener_db()


@router.post("/usuarios", response_model=RespuestaUsuario, status_code=201)
def crear_usuario(usuario: CrearUsuario, el_cursor=Depends(obtener_db_dep)):
    contraseña_hasheada = password_hash.hash(usuario.contraseña_usuario)
    try:
        el_cursor.execute(
            "INSERT INTO usuarios(nombre_usuario,contraseña_usuario,fecha_de_creacion) VALUES (?,?,?)",
            (
                usuario.nombre_usuario,
                contraseña_hasheada,
                usuario.fecha_de_creacion.isoformat(),
            ),
        )
        el_cursor.connection.commit()
    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=409, detail="El nombre de usuario ya existe"
        )

    nuevo_id = el_cursor.lastrowid
    return RespuestaUsuario(
        nombre_usuario=usuario.nombre_usuario,
        fecha_de_creacion=usuario.fecha_de_creacion,
        id_usuario=nuevo_id,
    )


@router.post("/login", response_model=Token, status_code=200)
def loguear_usuario(loguear: LoguearUsuario, el_cursor=Depends(obtener_db_dep)):
    el_cursor.execute(
        "SELECT id_usuario, contraseña_usuario FROM usuarios WHERE nombre_usuario = ?",
        (loguear.nombre_usuario,),
    )
    fila = el_cursor.fetchone()

    if fila is None or not password_hash.verify(
        loguear.contraseña_usuario, fila["contraseña_usuario"]
    ):
        raise HTTPException(status_code=401, detail="Credenciales inválidas")

    token = crear_access_token({"sub": str(fila["id_usuario"])})
    return Token(access_token=token, token_type="bearer")