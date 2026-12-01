"""Análisis de Atenea. Las dependencias de cada informe se cargan al abrirlo."""
from importlib import import_module


_MODULOS = {
    "grafico_pupilos_por_carrera": "graficos_progreso",
    "grafico_pupilos_por_ciclo": "graficos_progreso",
    "grafico_estado_asistencias": "graficos_progreso",
    "grafico_ocupacion_agoras": "graficos_progreso",
    "obtener_resumen_general": "exportar_oraculo",
    "exportar_reporte_csv": "exportar_oraculo",
    "generar_paquete_graficos": "exportar_oraculo",
}
__all__ = list(_MODULOS)


def __getattr__(nombre):
    if nombre not in _MODULOS:
        raise AttributeError(nombre)
    return getattr(import_module(f".{_MODULOS[nombre]}", __name__), nombre)
