import re
from datetime import datetime


def validar_pupilo(
    carnet: str, nombre: str, carrera: str, ciclo: int, correo: str = ""
) -> tuple[bool, str]:
    """Valida los datos de registro de un pupilo (incluye correo opcional válido)."""
    if not carnet or not carnet.strip():
        return False, "El carnet es obligatorio."
    if not re.match(r"^[A-Za-z0-9\-]{4,20}$", carnet.strip()):
        return False, "El formato del carnet no es válido (4 a 20 caracteres alfanuméricos o guiones)."
    if not nombre or len(nombre.strip()) < 3:
        return False, "El nombre debe tener al menos 3 caracteres."
    if not carrera or not carrera.strip():
        return False, "La carrera es obligatoria."
    if not isinstance(ciclo, int) or not (1 <= ciclo <= 12):
        return False, "El ciclo debe estar entre 1 y 12."
    if correo and correo.strip():
        patron_correo = r"^[\w\.\+\-]+@[\w\-]+\.[a-zA-Z]{2,}$"
        if not re.match(patron_correo, correo.strip()):
            return False, "El formato del correo electrónico no es válido."
    return True, "Datos válidos."


def validar_agora(
    nombre_agora: str, materia: str, horario: str, cupo: int
) -> tuple[bool, str]:
    """Valida los campos para crear un Ágora."""
    if not nombre_agora or not nombre_agora.strip():
        return False, "El nombre del Ágora no puede estar vacío."
    if not materia or not materia.strip():
        return False, "Debe seleccionar o escribir una materia."
    if not horario or not horario.strip():
        return False, "El horario no puede estar vacío."
    if not isinstance(cupo, int) or not (1 <= cupo <= 500):
        return False, "El cupo debe ser un número entre 1 y 500."
    return True, "Ágora válida."


def validar_desafio(
    titulo: str, descripcion: str, fecha_limite: str
) -> tuple[bool, str]:
    """Valida título, descripción y fecha límite en formato YYYY-MM-DD HH:MM:SS."""
    if not titulo or not titulo.strip():
        return False, "El título del desafío no puede estar vacío."
    if not descripcion or not descripcion.strip():
        return False, "La descripción del desafío no puede estar vacía."
    if not fecha_limite or not fecha_limite.strip():
        return False, "La fecha límite es obligatoria."

    try:
        datetime.strptime(fecha_limite.strip(), "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return False, "La fecha límite debe cumplir estrictamente el formato YYYY-MM-DD HH:MM:SS."

    return True, "Desafío válido."


def validar_entrega(contenido: str, enlace: str) -> tuple[bool, str]:
    """Valida que la entrega tenga contenido y, si hay enlace, inicie con http:// o https://."""
    if not contenido or not contenido.strip():
        return False, "El contenido o respuesta de la entrega no puede estar vacío."

    enlace_limpio = enlace.strip() if enlace else ""
    if enlace_limpio and not (
        enlace_limpio.startswith("http://") or enlace_limpio.startswith("https://")
    ):
        return False, "El enlace de recurso debe iniciar con http:// o https://."

    return True, "Entrega válida."


def validar_asistencia(fecha_sesion: str, estado: str) -> tuple[bool, str]:
    """Valida fecha YYYY-MM-DD y estado permitido ('Presente', 'Ausente', 'Tardanza')."""
    if not fecha_sesion or not fecha_sesion.strip():
        return False, "La fecha de sesión es obligatoria."

    try:
        datetime.strptime(fecha_sesion.strip(), "%Y-%m-%d")
    except ValueError:
        return False, "La fecha de sesión debe tener el formato YYYY-MM-DD."

    estados_validos = {"Presente", "Ausente", "Tardanza"}
    if estado not in estados_validos:
        return False, "El estado debe ser 'Presente', 'Ausente' o 'Tardanza'."

    return True, "Asistencia válida."


def validar_edicto(titulo: str, mensaje: str) -> tuple[bool, str]:
    """Valida que ni el título ni el mensaje del edicto estén vacíos."""
    if not titulo or not titulo.strip():
        return False, "El título del edicto no puede estar vacío."
    if not mensaje or not mensaje.strip():
        return False, "El mensaje del edicto no puede estar vacío."
    return True, "Edicto válido."