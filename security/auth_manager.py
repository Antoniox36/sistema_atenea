"""
Módulo de Seguridad y Autenticación - Sistema Atenea
=====================================================
Gestiona la verificación de credenciales contra la base de datos MySQL.
- Genera resúmenes criptográficos SHA-256 para contraseñas.
- Consulta la tabla `usuarios` para validar usuario + hash de contraseña.
- Identifica el rol (tutor / pupilo) y carga el perfil vinculado.
- Registra la sesión activa en memoria a través de sesion_activa.
"""

import hashlib
import hmac

from database.conexion import conectar_bd
from database.crud_agoras import obtener_tutor_por_usuario
from database.crud_pupilos import obtener_pupilo_por_usuario
from security.sesion_activa import (
    cerrar_sesion,
    hay_sesion_activa,
    iniciar_sesion_usuario,
)


def hashear_contrasena(contrasena: str) -> str:
    """
    Aplica SHA-256 a la contraseña en texto plano y retorna su hexdigest.

    Args:
        contrasena (str): Contraseña en texto plano.

    Returns:
        str: Cadena hexadecimal de 64 caracteres (SHA-256).
             Cadena vacía si la entrada es inválida.
    """
    if not contrasena or not isinstance(contrasena, str):
        return ""
    bytes_contrasena = contrasena.encode("utf-8")
    return hashlib.sha256(bytes_contrasena).hexdigest()


# Alias en inglés para compatibilidad
hash_password = hashear_contrasena


def verificar_credenciales(usuario: str, contrasena: str) -> dict | None:
    """
    Verifica las credenciales contra la tabla `usuarios` de MySQL.

    Pasos:
    1. Valida que las entradas no estén vacías.
    2. Consulta la tabla usuarios filtrando por username y activo=1.
    3. Compara el hash SHA-256 de la contraseña ingresada con el almacenado.
    4. Si coincide, carga el perfil de tutor o pupilo según el rol.
    5. Registra la sesión activa en memoria.
    6. Retorna un diccionario con los datos del usuario autenticado.

    Args:
        usuario (str): Nombre de usuario.
        contrasena (str): Contraseña en texto plano.

    Returns:
        dict | None: Datos del usuario si las credenciales son válidas; None en caso contrario.
                     Claves: id_usuario, username, rol, id_perfil, nombre, detalle.
    """
    if not usuario or not contrasena:
        return None

    usuario_limpio = usuario.strip()
    contrasena_limpia = contrasena.strip()

    # --- Consulta a la base de datos ---
    conexion = conectar_bd()
    if not conexion:
        print("[AUTH ERROR] No se pudo conectar a la base de datos.")
        return None

    cursor = None
    try:
        cursor = conexion.cursor(dictionary=True)
        cursor.execute(
            "SELECT id_usuario, username, password_hash, rol "
            "FROM usuarios WHERE username = %s AND activo = 1",
            (usuario_limpio,),
        )
        fila = cursor.fetchone()
    except Exception as e:
        print(f"[AUTH ERROR] Error al consultar usuarios: {e}")
        return None
    finally:
        if cursor:
            cursor.close()
        conexion.close()

    if not fila:
        return None  # Usuario no existe o está inactivo

    # --- Verificación segura de contraseña (anti timing-attack) ---
    hash_calculado = hashear_contrasena(contrasena_limpia)
    if not hmac.compare_digest(fila["password_hash"], hash_calculado):
        return None

    id_usuario: int = fila["id_usuario"]
    rol: str = fila["rol"]
    username: str = fila["username"]

    # --- Carga del perfil vinculado ---
    id_perfil: int | None = None
    nombre: str = username
    detalle: str = ""

    if rol == "tutor":
        perfil = obtener_tutor_por_usuario(id_usuario)
        if perfil:
            id_perfil = perfil.get("id_tutor")
            nombre = perfil.get("nombre") or username
            detalle = perfil.get("especialidad") or ""

    elif rol == "pupilo":
        perfil = obtener_pupilo_por_usuario(id_usuario)
        if perfil:
            id_perfil = perfil.get("id_pupilo")
            nombre = perfil.get("nombre") or username
            detalle = perfil.get("carnet") or ""

    # --- Registrar sesión activa en memoria ---
    iniciar_sesion_usuario(id_usuario, username, rol, id_perfil, nombre, detalle)

    return {
        "id_usuario": id_usuario,
        "username": username,
        "rol": rol,
        "id_perfil": id_perfil,
        "nombre": nombre,
        "detalle": detalle,
    }


# Alias alternativos para compatibilidad con otros módulos
verificar_login = verificar_credenciales
check_credentials = verificar_credenciales


if __name__ == "__main__":
    print("=" * 60)
    print("Pruebas del Módulo de Seguridad (security/auth_manager.py)")
    print("=" * 60)

    # 1. Login tutor válido
    resultado_tutor = verificar_credenciales("samuel", "1234")
    print(f"\n[1] Login tutor válido ('samuel'/'1234'): {resultado_tutor}")
    assert resultado_tutor is not None, "Debería retornar un dict, no None"
    assert resultado_tutor["rol"] == "tutor", f"Rol esperado 'tutor', obtenido '{resultado_tutor['rol']}'"
    print("    ✓ ROL CORRECTO:", resultado_tutor["rol"])

    # Cerrar sesión antes del siguiente test
    cerrar_sesion()

    # 2. Login pupilo válido
    resultado_pupilo = verificar_credenciales("pupilo", "1234")
    print(f"\n[2] Login pupilo válido ('pupilo'/'1234'): {resultado_pupilo}")
    assert resultado_pupilo is not None, "Debería retornar un dict, no None"
    assert resultado_pupilo["rol"] == "pupilo", f"Rol esperado 'pupilo', obtenido '{resultado_pupilo['rol']}'"
    assert resultado_pupilo["id_perfil"] == 1, f"id_perfil esperado 1, obtenido {resultado_pupilo['id_perfil']}"
    print("    ✓ ROL CORRECTO:", resultado_pupilo["rol"])
    print("    ✓ ID_PERFIL:", resultado_pupilo["id_perfil"])

    # Cerrar sesión
    cerrar_sesion()

    # 3. Contraseña incorrecta
    resultado_mal = verificar_credenciales("samuel", "0000")
    print(f"\n[3] Contraseña incorrecta ('samuel'/'0000'): {resultado_mal}")
    assert resultado_mal is None, "Contraseña incorrecta debe retornar None"
    print("    ✓ Retornó None correctamente")

    # 4. Cierre de sesión
    verificar_credenciales("samuel", "1234")  # Iniciar sesión para luego cerrar
    cerrar_sesion()
    activa = hay_sesion_activa()
    print(f"\n[4] hay_sesion_activa() tras cerrar_sesion(): {activa}")
    assert activa is False, "Tras cerrar sesión debe retornar False"
    print("    ✓ Sesión cerrada correctamente")

    print("\n" + "=" * 60)
    print("[OK] Todas las pruebas pasaron correctamente.")
    print("=" * 60)