from fastapi.testclient import TestClient
import pytest
from database import conexion_con_base_de_datos
import main


@pytest.fixture
def Client(tmp_path, monkeypatch):
    # Conecta con la base de datos temporal aislada
    db_temporal = conexion_con_base_de_datos(base_de_datos=str(tmp_path / "test_tareas.db"))
    db_temporal.iniciar_la_base_de_datos()
    monkeypatch.setattr(main, "instancia", db_temporal)
    with TestClient(main.app) as cliente:
        yield cliente


def registrar_y_loguear(
    #Registra un usuario generico.    
    Client,
    nombre_usuario="messiteamo",
    contraseña_usuario="contraseñasegura123",
    fecha_de_creacion="2026-11-28",
):
    response = Client.post(
        "/usuarios",
        json={
            "nombre_usuario": nombre_usuario,
            "contraseña_usuario": contraseña_usuario,
            "fecha_de_creacion": fecha_de_creacion,
        },
    )
    assert response.status_code == 201

    response = Client.post(
        "/login",
        json={
            "nombre_usuario": nombre_usuario,
            "contraseña_usuario": contraseña_usuario,
        },
    )
    assert response.status_code == 200

    datos = response.json()
    assert "access_token" in datos and len(datos["access_token"]) > 0
    assert datos.get("token_type") == "bearer"
    return datos["access_token"]


@pytest.fixture
def token(Client):
    return registrar_y_loguear(Client)


def test_registro_y_duplicado(Client):
    # Chequea que se puede registrar y que no se pueda volver a registrar con los mismos datos.
    response = Client.post(
        "/usuarios",
        json={
            "nombre_usuario": "messiteamo",
            "contraseña_usuario": "contraseñasegura123",
            "fecha_de_creacion": "2026-11-28",
        },
    )
    assert response.status_code == 201
    # Comprueba que se puede crear un usuario con dichos datos.

    response = Client.post(
        "/usuarios",
        json={
            "nombre_usuario": "messiteamo",
            "contraseña_usuario": "contraseñasegura123",
            "fecha_de_creacion": "2026-11-28",
        },
    )
    assert response.status_code == 409
    # Comprueba que no se pueda crear un usuario con los mismos datos.


def test_login_y_token(Client):
    # Chequea que se pueda loguear.
    registrar_y_loguear(Client)


def test_error_de_autenticacion(Client):
    # Verifica que credenciales inválidas devuelvan 401
    response = Client.post(
        "/usuarios",
        json={
            "nombre_usuario": "messiteamo",
            "contraseña_usuario": "contraseñasegura123",
            "fecha_de_creacion": "2026-11-28",
        },
    )
    assert response.status_code == 201

    response = Client.post(
        "/login",
        json={
            "nombre_usuario": "messiteamo",
            "contraseña_usuario": "contraseña_incorrecta",
        },
    )
    assert response.status_code == 401


def test_acceso_a_una_ruta_protegida(Client, token):
    # Testea como se comporta el programa cuando se quiere acceder a una ruta con y sin JWT.
    response = Client.get("/tareas")
    assert response.status_code == 401
    # Pido una ruta sin token.

    response = Client.get("/tareas", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200


def test_crear_y_listar_tareas(Client, token):
    # Comprueba que se puedan crear y listar tareas correctamente.
    response = Client.get("/tareas", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    # Pido la lista de tareas.

    response = Client.post(
        "/tareas",
        headers={"Authorization": f"Bearer {token}"},
        json={"descripcion": "Esta es una tarea de prueba"},
    )
    assert response.status_code == 201
    # Creo una tarea

    response = Client.get("/tareas", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    # Pido la lista de tareas.

    tareas = response.json()
    assert len(tareas) == 1
    assert tareas[0].get("descripcion") == "Esta es una tarea de prueba"


def test_modificar_tarea(Client, token):
    # Testea que se pueda modificar una tarea correctamente.
    response = Client.post(
        "/tareas",
        headers={"Authorization": f"Bearer {token}"},
        json={"descripcion": "Esta es una tarea de prueba"},
    )
    assert response.status_code == 201
    # Creo una tarea

    response = Client.get("/tareas", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    # Solicito la lista de tareas

    tareas = response.json()
    assert len(tareas) == 1
    # Chequeo que haya una tarea.

    id_tarea = tareas[0]["id_tarea"]  # Obtengo el id de la tarea que creamos.

    response = Client.patch(
        f"/tareas/{id_tarea}",
        headers={"Authorization": f"Bearer {token}"},
        json={"descripcion": "Esta es una tarea re modificado amigo"},
    )
    assert response.status_code == 200
    # Modifico la tarea

    response = Client.get("/tareas", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    # Solicito la lista de tareas nuevamente
    tareas = response.json()
    assert tareas[0].get("descripcion") == "Esta es una tarea re modificado amigo"
    # Compruebo que efectivamente se haya modificado la descripcion


def test_eliminar_tarea(Client, token):
    # Comprueba que se puede eliminar una tarea de la lista.
    response = Client.post(
        "/tareas",
        headers={"Authorization": f"Bearer {token}"},
        json={"descripcion": "Esta es una tarea de prueba"},
    )
    assert response.status_code == 201
    # Creo una tarea

    response = Client.get("/tareas", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    # Solicito la lista de tareas

    tareas = response.json()
    assert len(tareas) == 1
    # Chequeo que haya una tarea.

    id_tarea = tareas[0]["id_tarea"]  # Obtengo el id de la tarea que creamos.

    response = Client.delete(
        f"/tareas/{id_tarea}", headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    # Elimino la tarea.

    response = Client.get("/tareas", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    # Solicito la lista de tareas nuevamente
    tareas = response.json()
    assert len(tareas) == 0
    # Compruebo que efectivamente se haya borrado la tarea.


def test_tarea_inexistente(Client, token):
    # Comprueba que si no hay una tarea existente devuelva error en las operaciones de CRUD.
    id_tarea = 99999
    response = Client.patch(
        f"/tareas/{id_tarea}",
        headers={"Authorization": f"Bearer {token}"},
        json={"descripcion": "ankara messi"},
    )
    assert response.status_code == 404
    # Intento modificar una tarea.

    response = Client.delete(
        f"/tareas/{id_tarea}", headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 404
    # Intento Eliminar una tarea


def test_aislamiento_entre_cuentas(Client):
    # Comprueba que funcione correctamente el aislamiento entre usuarios.
    token1 = registrar_y_loguear(Client, nombre_usuario="usuario1")
    token2 = registrar_y_loguear(Client, nombre_usuario="usuario2")

    response = Client.post(
        "/tareas",
        headers={"Authorization": f"Bearer {token1}"},
        json={
            "descripcion": "Esta es una tarea creada por el usuario 1",
            "estado": "Completo",
        },
    )
    assert response.status_code == 201
    # El usuario 1 crea una tarea

    response = Client.get("/tareas", headers={"Authorization": f"Bearer {token2}"})
    assert response.status_code == 200
    assert len(response.json()) == 0
    # Intento obtener la lista con usuario 2 compobando que en su lista no hay ninguna tarea


def test_token_invalido(Client, token):
    # Comprueba que el programa de error al ingresar un token invalido.
    _ = token
    token_invalido = 676767
    response = Client.get(
        "/tareas", headers={"Authorization": f"Bearer {token_invalido}"}
    )
    assert response.status_code == 401
    # Intento pedir la lista de tareas.


def test_validacion_de_datos_invalidos(Client, token):
    # Comprueba que pydantic devuelva 422 al no completar los campos requeridos para crear una tarea o usuario.
    response = Client.post("/tareas", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 422
    # Intento crear tarea sin cuerpo.

    response = Client.post(
        "/usuarios",
        json={
            "contraseña_usuario": "contraseñasegura123",
            "fecha_de_creacion": "2026-11-28",
        },
    )
    assert response.status_code == 422
    # Intento crear un usuario sin nombre de usuario

def test_estado_invalido(Client):
    #Testea que el programa devuelva error al enviar un estado incorrecto.    
    token = registrar_y_loguear(Client)
    response = Client.post("/tareas", headers={"Authorization": f"Bearer {token}"}, json={"descripcion":"Tarea invalida", "estado": "Estado Incorrecto."})
    assert response.status_code == 422

def test_paginacion_tareas(Client, token):
    # Crea 3 tareas para probar limit, offset y rangos inválidos
    for i in range(1, 4):
        response = Client.post(
            "/tareas",
            headers={"Authorization": f"Bearer {token}"},
            json={"descripcion": f"Tarea {i}"},
        )
        assert response.status_code == 201

    # Primera página: 2 elementos
    resp_pag_1 = Client.get(
        "/tareas?limit=2&offset=0",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp_pag_1.status_code == 200
    tareas_pag_1 = resp_pag_1.json()
    assert len(tareas_pag_1) == 2

    # Segunda página: 1 elemento restante sin repetir IDs
    resp_pag_2 = Client.get(
        "/tareas?limit=2&offset=2",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp_pag_2.status_code == 200
    tareas_pag_2 = resp_pag_2.json()
    assert len(tareas_pag_2) == 1

    ids_pag_1 = {t["id_tarea"] for t in tareas_pag_1}
    ids_pag_2 = {t["id_tarea"] for t in tareas_pag_2}
    assert ids_pag_1.isdisjoint(ids_pag_2)

    # Parámetros fuera de rango devuelven 422
    resp_limit_invalido = Client.get(
        "/tareas?limit=0&offset=0",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp_limit_invalido.status_code == 422

    resp_offset_invalido = Client.get(
        "/tareas?limit=10&offset=-1",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp_offset_invalido.status_code == 422    