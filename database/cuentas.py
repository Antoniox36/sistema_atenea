from contextlib import contextmanager
from mysql.connector import Error
from database.conexion import conectar_bd
from security.sesion_activa import obtener_sesion
from security.claves import codificar


PERFILES = {"pupilo": ("pupilos", "id_pupilo", "carnet"),
            "tutor": ("tutores", "id_tutor", "codigo_tutor")}


@contextmanager
def administracion():
    sesion = obtener_sesion()
    if sesion.get("rol") != "admin":
        raise ValueError("Esta operación requiere una cuenta administradora.")
    cn = conectar_bd()
    if cn is None:
        raise ValueError("No se pudo conectar con MySQL.")
    try:
        with cn.cursor(dictionary=True) as cur:
            cur.execute("SELECT id_usuario FROM usuarios WHERE id_usuario=%s AND activo=1 AND rol='admin' FOR UPDATE",
                        (sesion["id_usuario"],))
            if not cur.fetchone():
                raise ValueError("La cuenta administradora ya no está activa.")
            yield cur
        cn.commit()
    except Error as exc:
        cn.rollback()
        if exc.errno == 1062:
            raise ValueError("El usuario, carnet o código ya existe. Si el perfil ya existe, selecciónalo en la lista.") from exc
        raise ValueError("MySQL no completó el alta. Revisa los permisos de la conexión y la migración 007.") from exc
    except ValueError:
        cn.rollback()
        raise
    finally:
        cn.close()


def pendientes(rol):
    tabla, ident, codigo = PERFILES[rol]
    with administracion() as cur:
        cur.execute(f"SELECT {ident} AS id,nombre,{codigo} AS codigo FROM {tabla} "
                    "WHERE id_usuario IS NULL ORDER BY nombre")
        return cur.fetchall()


def crear(rol, usuario, clave, existente, nombre, codigo, area, ciclo, correo):
    if rol not in PERFILES or not usuario.strip() or len(usuario.strip()) > 50 or not clave.strip():
        raise ValueError("Indica un rol válido, un usuario de hasta 50 caracteres y una contraseña.")
    tabla, ident, _ = PERFILES[rol]
    if existente is None:
        if not nombre or not codigo or not area or (rol == "tutor" and not correo):
            raise ValueError("Completa los datos del perfil. El correo del tutor es obligatorio.")
        if len(nombre)>120 or len(codigo)>20 or len(area)>120 or len(correo)>120 or not 1 <= ciclo <= 12:
            raise ValueError("Revisa la longitud de los datos y el ciclo.")
    with administracion() as cur:
        cur.execute("INSERT INTO usuarios(username,password_hash,rol,activo) VALUES(%s,%s,%s,1)",
                    (usuario.strip(), codificar(clave), rol))
        cuenta = cur.lastrowid
        if existente is not None:
            cur.execute(f"UPDATE {tabla} SET id_usuario=%s WHERE {ident}=%s AND id_usuario IS NULL",
                        (cuenta, existente))
            if cur.rowcount != 1:
                raise ValueError("Este perfil ya tiene cuenta o dejó de existir.")
        elif rol == "tutor":
            cur.execute("INSERT INTO tutores(id_usuario,nombre,codigo_tutor,especialidad,correo) VALUES(%s,%s,%s,%s,%s)",
                        (cuenta,nombre,codigo,area,correo))
        else:
            cur.execute("INSERT INTO pupilos(id_usuario,nombre,carnet,carrera,ciclo,correo) VALUES(%s,%s,%s,%s,%s,%s)",
                        (cuenta,nombre,codigo,area,ciclo,correo or None))
