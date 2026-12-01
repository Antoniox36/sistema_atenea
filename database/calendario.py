from contextlib import contextmanager

from mysql.connector import Error
from database.conexion import conectar_bd
from security.sesion_activa import obtener_sesion


@contextmanager
def consulta():
    sesion = obtener_sesion()
    rol, perfil = sesion.get("rol"), sesion.get("id_perfil")
    if rol not in ("tutor", "pupilo") or perfil is None:
        raise ValueError("Inicia sesión con un perfil vinculado.")
    conexion = conectar_bd()
    if not conexion:
        raise ValueError("No se pudo conectar con MySQL.")
    try:
        with conexion.cursor(dictionary=True) as cursor:
            cursor.execute("SET time_zone='-06:00'")
            yield cursor, rol, perfil
        conexion.commit()
    except Error as error:
        conexion.rollback()
        raise ValueError("No se pudo consultar o guardar el calendario. Revisa la conexión y la migración 003.") from error
    finally:
        conexion.close()


def sesiones(desde=None, hasta=None):
    with consulta() as (cursor, rol, perfil):
        sql = """SELECT s.id_sesion,s.tema,s.inicio,s.fin,a.nombre_agora,t.nombre AS docente
                 FROM sesiones_refuerzo s JOIN agoras a ON a.id_agora=s.id_agora
                 JOIN tutores t ON t.id_tutor=a.id_tutor """
        if rol == "pupilo":
            sql += "JOIN inscripciones_agora i ON i.id_agora=a.id_agora WHERE i.id_pupilo=%s "
        else:
            sql += "WHERE a.id_tutor=%s "
        sql += "AND a.activa=1 "
        if desde is None:
            cursor.execute(sql + "AND s.inicio>=NOW() ORDER BY s.inicio,s.id_sesion LIMIT 1", (perfil,))
        else:
            cursor.execute(sql + "AND s.inicio>=%s AND s.inicio<%s ORDER BY s.inicio,s.id_sesion",
                           (perfil, desde, hasta))
        return cursor.fetchall()


def grupos():
    with consulta() as (cursor, rol, perfil):
        if rol != "tutor":
            return []
        cursor.execute("SELECT id_agora,nombre_agora FROM agoras WHERE activa=1 AND id_tutor=%s "
                       "ORDER BY nombre_agora,id_agora", (perfil,))
        return cursor.fetchall()


def programar(grupo, tema, inicio, fin):
    tema = tema.strip()
    if not tema or len(tema) > 160 or fin <= inicio or fin.date() != inicio.date():
        raise ValueError("Escribe un tema y elige una hora final posterior dentro del mismo día.")
    with consulta() as (cursor, rol, perfil):
        if rol != "tutor":
            raise ValueError("Solo el tutor puede programar sesiones.")
        cursor.execute("SELECT id_tutor FROM tutores WHERE id_tutor=%s FOR UPDATE", (perfil,))
        cursor.fetchone()
        cursor.execute("SELECT id_agora,NOW() AS ahora FROM agoras WHERE id_agora=%s "
                       "AND id_tutor=%s AND activa=1 FOR UPDATE", (grupo, perfil))
        fila = cursor.fetchone()
        if not fila or inicio <= fila["ahora"]:
            raise ValueError("Selecciona un grupo propio y una hora de inicio futura.")
        cursor.execute("SELECT s.id_sesion FROM sesiones_refuerzo s JOIN agoras a ON a.id_agora=s.id_agora "
                       "WHERE a.id_tutor=%s AND a.activa=1 AND s.inicio<%s AND s.fin>%s LIMIT 1",
                       (perfil, fin, inicio))
        if cursor.fetchone():
            raise ValueError("Ya tienes otra sesión en ese horario.")
        cursor.execute("INSERT INTO sesiones_refuerzo(id_agora,tema,inicio,fin) VALUES(%s,%s,%s,%s)",
                       (grupo, tema, inicio, fin))


def cancelar(ident):
    with consulta() as (cursor, rol, perfil):
        if rol != "tutor":
            raise ValueError("Solo el tutor puede cancelar una sesión.")
        cursor.execute("DELETE s FROM sesiones_refuerzo s JOIN agoras a ON a.id_agora=s.id_agora "
                       "WHERE s.id_sesion=%s AND a.id_tutor=%s AND a.activa=1 AND s.inicio>NOW()", (ident, perfil))
        if cursor.rowcount != 1:
            raise ValueError("La sesión ya comenzó o ya no está disponible.")
