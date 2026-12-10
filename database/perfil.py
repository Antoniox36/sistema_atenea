"""Lee el perfil propio y almacena su fotografía sin modificar los datos académicos."""
from contextlib import contextmanager
from mysql.connector import Error
from database.conexion import conectar_bd
from security.sesion_activa import obtener_sesion

MAX_FOTO = 1024 * 1024


@contextmanager
def acceso():
    sesion = obtener_sesion()
    if sesion.get("rol") != "pupilo" or sesion.get("id_usuario") is None:
        raise ValueError("Abre Mi perfil desde una cuenta de pupilo.")
    cn = conectar_bd()
    if cn is None:
        raise ValueError("No se pudo conectar con MySQL.")
    try:
        with cn.cursor(dictionary=True) as cur:
            cur.execute("""SELECT p.id_pupilo,p.nombre,p.carnet,p.carrera,p.ciclo,p.correo
                           FROM pupilos p JOIN usuarios u ON u.id_usuario=p.id_usuario
                           WHERE u.id_usuario=%s AND u.activo=1 AND u.rol='pupilo' FOR UPDATE""",
                        (sesion["id_usuario"],))
            datos = cur.fetchone()
            if not datos or datos["id_pupilo"] != sesion.get("id_perfil"):
                raise ValueError("Tu cuenta o perfil cambió. Vuelve a iniciar sesión.")
            yield cur, datos
        cn.commit()
    except Error as exc:
        cn.rollback()
        raise ValueError("No se pudo completar la operación. Revisa la conexión y la migración 009 de Mi perfil.") from exc
    except ValueError:
        cn.rollback()
        raise
    finally:
        cn.close()


def consultar():
    with acceso() as (cur, datos):
        cur.execute("SELECT imagen FROM fotos_pupilo WHERE id_pupilo=%s", (datos["id_pupilo"],))
        foto = cur.fetchone()
        return datos, foto["imagen"] if foto else None


def guardar(imagen):
    if not isinstance(imagen, bytes) or not imagen.startswith(b"\x89PNG\r\n\x1a\n") or len(imagen) > MAX_FOTO:
        raise ValueError("La fotografía procesada debe ser PNG y no superar 1 MiB.")
    with acceso() as (cur, datos):
        cur.execute("""INSERT INTO fotos_pupilo(id_pupilo,imagen) VALUES (%s,%s)
                       ON DUPLICATE KEY UPDATE imagen=%s""", (datos["id_pupilo"], imagen, imagen))


def eliminar():
    with acceso() as (cur, datos):
        cur.execute("DELETE FROM fotos_pupilo WHERE id_pupilo=%s", (datos["id_pupilo"],))
