from contextlib import contextmanager

from mysql.connector import Error
from database.conexion import conectar_bd
from security.sesion_activa import obtener_sesion


@contextmanager
def acceso():
    sesion = obtener_sesion()
    if sesion.get("rol") != "pupilo":
        raise ValueError("Abre Mi perfil desde una cuenta de pupilo.")
    cn = conectar_bd()
    if cn is None:
        raise ValueError("No se pudo conectar con MySQL.")
    try:
        with cn.cursor(dictionary=True) as cur:
            cur.execute("""SELECT p.id_pupilo,p.nombre,p.carnet,p.carrera,p.ciclo
                           FROM pupilos p JOIN usuarios u ON u.id_usuario=p.id_usuario
                           WHERE u.id_usuario=%s AND u.activo=1 AND u.rol='pupilo'""",
                        (sesion["id_usuario"],))
            perfil = cur.fetchone()
            if not perfil:
                raise ValueError("La cuenta no tiene un perfil de pupilo activo.")
            yield cur, perfil
        cn.commit()
    except Error as exc:
        raise ValueError("Revisa la conexión y la migración 009 de Mi perfil.") from exc
    finally:
        cn.close()


def consultar():
    with acceso() as (cur, perfil):
        cur.execute("SELECT imagen FROM fotos_pupilo WHERE id_pupilo=%s", (perfil["id_pupilo"],))
        foto = cur.fetchone()
        return perfil, foto["imagen"] if foto else None


def guardar(imagen):
    with acceso() as (cur, perfil):
        cur.execute("""INSERT INTO fotos_pupilo(id_pupilo,imagen) VALUES (%s,%s)
                       ON DUPLICATE KEY UPDATE imagen=%s""", (perfil["id_pupilo"], imagen, imagen))
