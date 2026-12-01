"""
Gestión de Asistencias por sesión de tutoría y Edictos (Comunicados) en MySQL.
"""

from mysql.connector import Error
from database.conexion import conectar_bd


def registrar_asistencia(id_agora: int, id_pupilo: int, fecha_sesion: str, estado: str, observacion: str = "") -> bool:
    """
    Registra o actualiza la asistencia de un pupilo en una fecha de sesión específica.
    Estados válidos: 'Presente', 'Ausente', 'Tardanza'.
    """
    conexion = conectar_bd()
    if not conexion:
        return False

    cursor = None
    try:
        cursor = conexion.cursor()
        consulta = """
            INSERT INTO asistencias (id_agora, id_pupilo, fecha_sesion, estado, observacion)
            VALUES (%s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                estado = VALUES(estado),
                observacion = VALUES(observacion)
        """
        cursor.execute(consulta, (id_agora, id_pupilo, fecha_sesion, estado, observacion or None))
        conexion.commit()
        return True
    except Error as e:
        print(f"[DB ERROR] Error al registrar asistencia: {e}")
        return False
    finally:
        if cursor:
            cursor.close()
        conexion.close()


def obtener_asistencias_agora(id_agora: int) -> list[dict]:
    """Obtiene el historial de asistencias de un Ágora."""
    conexion = conectar_bd()
    if not conexion:
        return []

    cursor = None
    try:
        cursor = conexion.cursor(dictionary=True)
        consulta = """
            SELECT
                ast.id_asistencia,
                ast.fecha_sesion, s.tema AS tema_sesion, s.inicio AS inicio_sesion,
                p.carnet,
                p.nombre AS pupilo,
                p.carrera,
                ast.estado,
                ast.observacion
            FROM asistencias ast
            LEFT JOIN sesiones_refuerzo s ON s.id_sesion=ast.id_sesion
            INNER JOIN pupilos p ON ast.id_pupilo = p.id_pupilo
            WHERE ast.id_agora = %s
            ORDER BY ast.fecha_sesion DESC, s.inicio DESC, p.nombre ASC
        """
        cursor.execute(consulta, (id_agora,))
        return cursor.fetchall()
    except Error as e:
        print(f"[DB ERROR] Error al obtener asistencias: {e}")
        return []
    finally:
        if cursor:
            cursor.close()
        conexion.close()


def publicar_edicto(id_agora: int, id_tutor: int, titulo: str, mensaje: str) -> bool:
    """Permite al tutor publicar un comunicado (Edicto) para su Ágora."""
    conexion = conectar_bd()
    if not conexion:
        return False

    cursor = None
    try:
        cursor = conexion.cursor()
        consulta = """
            INSERT INTO edictos (id_agora, id_tutor, titulo, mensaje)
            SELECT a.id_agora,a.id_tutor,%s,%s FROM agoras a
            WHERE a.id_agora=%s AND a.id_tutor=%s AND a.activa=1
        """
        cursor.execute(consulta, (titulo, mensaje, id_agora, id_tutor))
        if cursor.rowcount != 1:
            return False
        conexion.commit()
        return True
    except Error as e:
        print(f"[DB ERROR] Error al publicar edicto: {e}")
        return False
    finally:
        if cursor:
            cursor.close()
        conexion.close()


def obtener_edictos_tutor(id_tutor):
    if id_tutor is None:
        return []
    conexion = conectar_bd()
    if not conexion:
        return []
    try:
        with conexion.cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT e.id_edicto, a.nombre_agora, t.nombre AS tutor,
                       e.titulo, e.mensaje, e.fecha_publicacion
                FROM edictos e
                JOIN agoras a ON a.id_agora=e.id_agora
                JOIN tutores t ON t.id_tutor=e.id_tutor
                WHERE a.id_tutor=%s AND e.id_tutor=a.id_tutor
                ORDER BY e.fecha_publicacion DESC,e.id_edicto DESC
            """, (id_tutor,))
            return cursor.fetchall()
    except Error as exc:
        raise ValueError("No se pudieron cargar los anuncios del tutor.") from exc
    finally:
        conexion.close()


def obtener_edictos_pupilo(id_pupilo: int) -> list[dict]:
    """Obtiene los comunicados de todas las Ágoras donde el pupilo está inscrito."""
    conexion = conectar_bd()
    if not conexion:
        return []

    cursor = None
    try:
        cursor = conexion.cursor(dictionary=True)
        consulta = """
            SELECT
                e.id_edicto,
                a.nombre_agora,
                t.nombre AS tutor,
                e.titulo,
                e.mensaje,
                e.fecha_publicacion
            FROM inscripciones_agora ia
            INNER JOIN edictos e ON ia.id_agora = e.id_agora
            INNER JOIN agoras a ON e.id_agora = a.id_agora
            INNER JOIN tutores t ON e.id_tutor = t.id_tutor
            WHERE ia.id_pupilo = %s
            ORDER BY e.fecha_publicacion DESC
        """
        cursor.execute(consulta, (id_pupilo,))
        return cursor.fetchall()
    except Error as e:
        print(f"[DB ERROR] Error al obtener edictos del pupilo: {e}")
        return []
    finally:
        if cursor:
            cursor.close()
        conexion.close()