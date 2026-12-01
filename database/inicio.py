from mysql.connector import Error
from database.conexion import conectar_bd


def consultar_inicio(rol, perfil):
    if perfil is None or rol not in ("tutor", "pupilo"):
        raise ValueError("Esta cuenta necesita un perfil de tutor o pupilo vinculado.")

    conexion = conectar_bd()
    if conexion is None:
        raise ValueError("No se pudo conectar con MySQL. Vuelve a pulsar Actualizar.")
    try:
        with conexion.cursor(dictionary=True) as cursor:
            cursor.execute("SET time_zone = '-06:00'")
            return leer_inicio(cursor, rol, perfil)
    except Error as error:
        raise ValueError("No se pudo cargar el inicio. Revisa la conexión y la migración 001.") from error
    finally:
        conexion.close()


def leer_inicio(cursor, rol, perfil):
    grupos = " FROM agoras a "
    condiciones = " WHERE a.activa = 1 AND a.id_tutor = %s "
    if rol == "pupilo":
        grupos += " JOIN inscripciones_agora i ON i.id_agora = a.id_agora "
        condiciones = " WHERE a.activa = 1 AND i.id_pupilo = %s "

    consulta_grupos = (
        "SELECT a.nombre_agora, m.nombre AS materia, a.tema, a.nivel, a.horario, t.nombre AS tutor"
        + grupos + " JOIN materias m ON m.id_materia=a.id_materia "
        "JOIN tutores t ON t.id_tutor=a.id_tutor " + condiciones + " ORDER BY m.nombre, a.nombre_agora"
    )
    entregas = """
        SELECT d.titulo, d.fecha_limite, a.nombre_agora, d.buzon_abierto,
               (SELECT COUNT(*) FROM inscripciones_agora x WHERE x.id_agora=a.id_agora) AS inscritos,
               (SELECT COUNT(*) FROM entregas_desafios e JOIN inscripciones_agora x
                   ON x.id_pupilo=e.id_pupilo AND x.id_agora=a.id_agora
                 WHERE e.id_desafio=d.id_desafio) AS recibidas
    """ if rol == "tutor" else "SELECT d.titulo, d.fecha_limite, a.nombre_agora "
    consulta_entregas = (entregas + grupos + " JOIN desafios d ON d.id_agora=a.id_agora "
                         + condiciones + " AND d.fecha_limite >= CURRENT_TIMESTAMP ")
    if rol == "pupilo":
        consulta_entregas += """
            AND d.buzon_abierto=1 AND NOT EXISTS (
                SELECT 1 FROM entregas_desafios e WHERE e.id_desafio=d.id_desafio
                AND e.id_pupilo=i.id_pupilo)
        """
    consulta_entregas += " ORDER BY d.fecha_limite, d.id_desafio LIMIT 5"
    consulta_avisos = (
        "SELECT e.titulo, e.mensaje, e.fecha_publicacion, a.nombre_agora, t.nombre AS autor"
        + grupos + " JOIN edictos e ON e.id_agora=a.id_agora JOIN tutores t ON t.id_tutor=e.id_tutor "
        + condiciones + " ORDER BY e.fecha_publicacion DESC, e.id_edicto DESC LIMIT 5"
    )

    resultados = {}
    for clave, consulta in (("grupos", consulta_grupos), ("entregas", consulta_entregas),
                            ("avisos", consulta_avisos)):
        cursor.execute(consulta, (perfil,))
        resultados[clave] = cursor.fetchall()
    return resultados
