"""
Gestión de sesión activa en memoria - Sistema Atenea
=====================================================
Almacena los datos del usuario autenticado mientras la aplicación está abierta.
Los datos se reinician a None al cerrar sesión o al iniciar la aplicación.
"""

# Estructura interna de la sesión activa (nunca exponer directamente)
_sesion: dict = {
    "id_usuario": None,
    "username": None,
    "rol": None,          # 'tutor' | 'pupilo' | None
    "id_perfil": None,    # id_tutor o id_pupilo según el rol
    "nombre": None,       # nombre completo del perfil vinculado
    "detalle": None,      # especialidad (tutor) | carnet (pupilo)
}


def iniciar_sesion_usuario(
    id_usuario: int,
    username: str,
    rol: str,
    id_perfil: int | None,
    nombre: str,
    detalle: str = "",
) -> None:
    """
    Guarda los datos del usuario autenticado en la sesión activa.

    Args:
        id_usuario: Clave primaria de la tabla `usuarios`.
        username:   Nombre de usuario con el que inició sesión.
        rol:        'tutor' o 'pupilo'.
        id_perfil:  id_tutor o id_pupilo (None si no tiene perfil vinculado).
        nombre:     Nombre completo del perfil (tabla tutores / pupilos).
        detalle:    Especialidad si es tutor; carnet si es pupilo.
    """
    _sesion["id_usuario"] = id_usuario
    _sesion["username"] = username
    _sesion["rol"] = rol
    _sesion["id_perfil"] = id_perfil
    _sesion["nombre"] = nombre
    _sesion["detalle"] = detalle


def obtener_sesion() -> dict:
    """Devuelve una copia del diccionario con todos los datos de la sesión actual."""
    return dict(_sesion)


def obtener_rol() -> str | None:
    """Devuelve el rol del usuario activo ('tutor', 'pupilo' o None)."""
    return _sesion["rol"]


def obtener_id_perfil() -> int | None:
    """Devuelve el id_tutor o id_pupilo del usuario activo (None si no hay sesión)."""
    return _sesion["id_perfil"]


def hay_sesion_activa() -> bool:
    """Retorna True si hay un usuario autenticado con rol asignado."""
    return _sesion["id_usuario"] is not None and _sesion["rol"] is not None


def cerrar_sesion() -> None:
    """Elimina los datos de la sesión activa (resetea todo a None)."""
    for clave in _sesion:
        _sesion[clave] = None