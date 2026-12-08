from fastapi import HTTPException
from modelos import ActualizarTarea, CrearTarea, RespuestaTarea


def crear_tarea_servicio(
    tarea: CrearTarea, el_cursor, usuario_id: int
) -> RespuestaTarea:
    # Crea una tarea asociada al usuario autenticado.
    el_cursor.execute(
        "INSERT INTO tareas(descripcion,fecha_de_creacion,estado,id_usuario) VALUES (?,?,?,?)",
        (
            tarea.descripcion,
            tarea.fecha_de_creacion.isoformat(),
            tarea.estado.value,
            usuario_id,
        ),
    )
    el_cursor.connection.commit()
    nuevo_id = el_cursor.lastrowid
    return RespuestaTarea(
        id_tarea=nuevo_id,
        descripcion=tarea.descripcion,
        fecha_de_creacion=tarea.fecha_de_creacion,
        estado=tarea.estado,
    )


def listar_tareas_servicio(
    el_cursor, usuario_id: int, limit: int = 10, offset: int = 0
    ) -> list[RespuestaTarea]:
    # Devuelve las tareas del usuario aplicando paginación.
    el_cursor.execute(
        """
        SELECT descripcion, fecha_de_creacion, estado, id_tarea
        FROM tareas
        WHERE id_usuario = ?
        ORDER BY id_tarea DESC
        LIMIT ? OFFSET ?
        """,
        (usuario_id, limit, offset),
    )
    filas = el_cursor.fetchall()
    return [
        RespuestaTarea(
            descripcion=fila[0],
            fecha_de_creacion=fila[1],
            estado=fila[2],
            id_tarea=fila[3],
        )
        for fila in filas
    ]


def actualizar_tarea_servicio(
    id_tarea: int, nuevo_dato: ActualizarTarea, el_cursor, usuario_id: int
) -> RespuestaTarea:
    # Actualiza una tarea existente si pertenece al usuario.
    el_cursor.execute(
        "SELECT descripcion, estado, fecha_de_creacion FROM tareas WHERE id_tarea = ? AND id_usuario = ?",
        (id_tarea, usuario_id),
    )
    fila = el_cursor.fetchone()

    if fila is None:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")

    descripcion_final = (
        nuevo_dato.descripcion
        if nuevo_dato.descripcion is not None
        else fila[0]
    )
    estado_final = (
        nuevo_dato.estado.value if nuevo_dato.estado is not None else fila[1]
    )

    el_cursor.execute(
        "UPDATE tareas SET descripcion = ?, estado = ? WHERE id_tarea = ? AND id_usuario = ?",
        (descripcion_final, estado_final, id_tarea, usuario_id),
    )
    el_cursor.connection.commit()

    return RespuestaTarea(
        id_tarea=id_tarea,
        descripcion=descripcion_final,
        fecha_de_creacion=fila[2],
        estado=estado_final,
    )


def eliminar_tarea_servicio(id_tarea: int, el_cursor, usuario_id: int) -> dict:
    # Elimina una tarea del usuario y verifica que existiera.
    el_cursor.execute(
        "DELETE FROM tareas WHERE id_tarea = ? AND id_usuario = ?",
        (id_tarea, usuario_id),
    )

    if el_cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")

    el_cursor.connection.commit()

    return {"mensaje": f"Tarea {id_tarea} eliminada correctamente"}