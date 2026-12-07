from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import conexion_con_base_de_datos
from routers import auth_router, tareas_router


app = FastAPI()

origenes_permitidos = [
    "http://127.0.0.1:5500",
    "http://localhost:5500",
    "http://127.0.0.1:3000",
    "http://localhost:3000",
    "null",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origenes_permitidos,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

instancia = conexion_con_base_de_datos()
instancia.iniciar_la_base_de_datos()


def obtener_db():
    conexion = instancia.obtener_conexion()
    el_cursor = conexion.cursor()
    try:
        yield el_cursor
    finally:
        conexion.close()


app.include_router(auth_router.router)
app.include_router(tareas_router.router)