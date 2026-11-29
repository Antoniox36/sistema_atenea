"""Métricas consolidadas y exportación de reportes."""

import csv
from pathlib import Path

from database.conexion import conectar_bd

from .graficos_progreso import (
    grafico_pupilos_por_carrera,
    grafico_pupilos_por_ciclo,
    grafico_estado_asistencias,
    grafico_ocupacion_agoras,
)


def obtener_resumen_general() -> dict:
    """Obtiene las métricas globales del Sistema Atenea."""

    conexion = conectar_bd()

    if conexion is None:
        raise ConnectionError("No se pudo conectar a MySQL.")

    cursor = None

    try:
        cursor = conexion.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                (SELECT COUNT(*) FROM pupilos)
                    AS total_pupilos,

                (SELECT COUNT(*) FROM tutores)
                    AS total_tutores,

                (SELECT COUNT(*) FROM agoras WHERE activa = 1)
                    AS total_agoras,

                (SELECT COUNT(*) FROM desafios)
                    AS total_desafios,

                (SELECT COUNT(*) FROM entregas_desafios)
                    AS total_entregas,

                (SELECT COALESCE(AVG(calificacion), 0)
                 FROM entregas_desafios)
                    AS promedio_calificacion,

                (SELECT COALESCE(
                    100.0 * SUM(
                        CASE
                            WHEN estado IN ('Presente', 'Tardanza')
                            THEN 1
                            ELSE 0
                        END
                    ) / NULLIF(COUNT(*), 0), 0
                 )
                 FROM asistencias)
                    AS porcentaje_asistencia
        """)

        resumen = cursor.fetchone()

        resumen["promedio_calificacion"] = round(
            float(resumen["promedio_calificacion"]), 2
        )

        resumen["porcentaje_asistencia"] = round(
            float(resumen["porcentaje_asistencia"]), 2
        )

        return resumen

    finally:
        if cursor is not None:
            cursor.close()

        conexion.close()


def exportar_reporte_csv(
    ruta_csv: str = "docs/reporte_atenea.csv"
) -> tuple[bool, str]:
    """Exporta el rendimiento consolidado por Ágora."""

    conexion = None
    cursor = None

    try:
        conexion = conectar_bd()

        if conexion is None:
            return False, "No se pudo conectar a MySQL."

        cursor = conexion.cursor(dictionary=True)

        consulta = """
            SELECT
                a.nombre_agora,
                m.nombre AS materia,
                t.nombre AS tutor,

                (
                    SELECT COUNT(DISTINCT ia.id_pupilo)
                    FROM inscripciones_agora ia
                    WHERE ia.id_agora = a.id_agora
                ) AS total_pupilos,

                a.cupo_maximo,

                (
                    SELECT COUNT(*)
                    FROM desafios d
                    WHERE d.id_agora = a.id_agora
                ) AS cantidad_desafios,

                (
                    SELECT COUNT(*)
                    FROM entregas_desafios ed
                    INNER JOIN desafios d
                        ON ed.id_desafio = d.id_desafio
                    WHERE d.id_agora = a.id_agora
                ) AS entregas_recibidas,

                (
                    SELECT COALESCE(
                        ROUND(AVG(ed.calificacion), 2), 0
                    )
                    FROM entregas_desafios ed
                    INNER JOIN desafios d
                        ON ed.id_desafio = d.id_desafio
                    WHERE d.id_agora = a.id_agora
                ) AS promedio_calificacion

            FROM agoras a

            INNER JOIN materias m
                ON a.id_materia = m.id_materia

            LEFT JOIN tutores t
                ON a.id_tutor = t.id_tutor

            WHERE a.activa = 1
            ORDER BY a.nombre_agora
        """

        cursor.execute(consulta)
        datos = cursor.fetchall()

        ruta = Path(ruta_csv)
        ruta.parent.mkdir(parents=True, exist_ok=True)

        columnas = [
            "nombre_agora",
            "materia",
            "tutor",
            "total_pupilos",
            "cupo_maximo",
            "cantidad_desafios",
            "entregas_recibidas",
            "promedio_calificacion",
        ]

        with open(
            ruta,
            mode="w",
            encoding="utf-8-sig",
            newline="",
        ) as archivo:
            escritor = csv.DictWriter(
                archivo,
                fieldnames=columnas,
            )
            escritor.writeheader()
            escritor.writerows(datos)

        return True, str(ruta)

    except Exception as error:
        return False, str(error)

    finally:
        if cursor is not None:
            cursor.close()

        if conexion is not None:
            conexion.close()


def generar_paquete_graficos(
    carpeta_destino: str = "docs/img"
) -> list[str]:
    """Genera el paquete completo de gráficos estadísticos."""

    carpeta = Path(carpeta_destino)
    carpeta.mkdir(parents=True, exist_ok=True)

    funciones = [
        (grafico_pupilos_por_carrera, "pupilos_carrera.png"),
        (grafico_pupilos_por_ciclo, "pupilos_ciclo.png"),
        (grafico_estado_asistencias, "asistencias_estado.png"),
        (grafico_ocupacion_agoras, "ocupacion_agoras.png"),
    ]

    rutas = []

    for funcion, nombre in funciones:
        ruta = funcion(str(carpeta / nombre))
        if ruta is not None:
            rutas.append(ruta)

    return rutas


if __name__ == "__main__":
    print("\nRESUMEN GENERAL DEL SISTEMA ATENEA")
    resumen = obtener_resumen_general()
    for clave, valor in resumen.items():
        print(f"{clave}: {valor}")

    print("\nEXPORTACIÓN CSV")
    exito, resultado = exportar_reporte_csv()
    if exito:
        print(f"Reporte generado: {resultado}")
    else:
        print(f"Error: {resultado}")

    print("\nGENERACIÓN DE GRÁFICOS")
    rutas = generar_paquete_graficos()
    for ruta in rutas:
        print(ruta)