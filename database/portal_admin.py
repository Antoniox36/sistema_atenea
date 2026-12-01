from database.cuentas import administracion, PERFILES
from database.inicio import leer_inicio


def perfiles(rol):
    tabla, ident, codigo = PERFILES[rol]
    area = "especialidad" if rol == "tutor" else "carrera"
    with administracion() as cur:
        cur.execute(f"SELECT p.{ident} AS id,p.nombre,p.{codigo} AS codigo,p.{area} AS area "
                    f"FROM {tabla} p JOIN usuarios u ON p.id_usuario=u.id_usuario "
                    "WHERE u.activo=1 AND u.rol=%s ORDER BY p.nombre,p.id_usuario", (rol,))
        return cur.fetchall()


def inicio_perfil(rol, ident):
    tabla, clave, _ = PERFILES[rol]
    with administracion() as cur:
        cur.execute(f"SELECT p.{clave} FROM {tabla} p JOIN usuarios u ON p.id_usuario=u.id_usuario "
                    f"WHERE p.{clave}=%s AND u.activo=1 AND u.rol=%s", (ident, rol))
        if not cur.fetchone():
            raise ValueError("El perfil ya no está disponible.")
        cur.execute("SET time_zone='-06:00'")
        datos = leer_inicio(cur, rol, ident)
        sql = ("SELECT s.inicio,s.fin,s.tema,a.nombre_agora FROM sesiones_refuerzo s "
               "JOIN agoras a ON a.id_agora=s.id_agora ")
        if rol == "pupilo":
            sql += "JOIN inscripciones_agora i ON i.id_agora=a.id_agora WHERE i.id_pupilo=%s "
        else:
            sql += "WHERE a.id_tutor=%s "
        cur.execute(sql + "AND a.activa=1 AND s.inicio>=NOW() ORDER BY s.inicio,s.id_sesion LIMIT 1", (ident,))
        return datos, cur.fetchone()
