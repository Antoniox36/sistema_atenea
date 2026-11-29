
"""Módulo analítico del Sistema Atenea."""

from .graficos_progreso import (
    grafico_pupilos_por_carrera,
    grafico_pupilos_por_ciclo,
    grafico_estado_asistencias,
    grafico_ocupacion_agoras
)

from .exportar_oraculo import (
    obtener_resumen_general,
    exportar_reporte_csv,
    generar_paquete_graficos
)

__all__ = [
    "grafico_pupilos_por_carrera",
    "grafico_pupilos_por_ciclo",
    "grafico_estado_asistencias",
    "grafico_ocupacion_agoras",
    "obtener_resumen_general",
    "exportar_reporte_csv",
    "generar_paquete_graficos"
]
