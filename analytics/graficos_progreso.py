
"""Generación de gráficos estadísticos del Sistema Atenea."""

from pathlib import Path

import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # type: ignore[reportMissingModuleSource]
from matplotlib.ticker import MaxNLocator  # type: ignore[reportMissingModuleSource]

from database.conexion import conectar_bd
from database.crud_pupilos import obtener_pupilos
from database.crud_agoras import obtener_agoras


# Paleta institucional
AZUL = "#14243A"
DORADO = "#D7B45A"
BLANCO = "#F5F7FA"
VERDE = "#438A72"
ROJO = "#C65D57"
GRIS = "#64748B"


def crear_figura(titulo, figsize=(12, 7)):
    """Configura la apariencia institucional."""

    fig, ax = plt.subplots(figsize=figsize)

    fig.patch.set_facecolor(AZUL)
    ax.set_facecolor(AZUL)

    ax.set_title(
        titulo,
        color=DORADO,
        fontsize=18,
        fontweight="bold",
        pad=20
    )

    ax.tick_params(colors=BLANCO)

    for borde in ax.spines.values():
        borde.set_visible(False)

    return fig, ax


def guardar_grafico(fig, ruta_salida):
    """Guarda el gráfico como imagen PNG."""

    ruta = Path(ruta_salida)
    ruta.parent.mkdir(parents=True, exist_ok=True)

    try:
        fig.tight_layout()

        fig.savefig(
            ruta,
            dpi=200,
            bbox_inches="tight",
            facecolor=AZUL
        )

        print(f"Gráfico generado: {ruta}")

        return str(ruta)

    finally:
        plt.close(fig)


def grafico_pupilos_por_carrera(
    ruta_salida: str = "docs/img/pupilos_carrera.png"
) -> str | None:
    """Genera un gráfico horizontal de pupilos por carrera."""

    datos = obtener_pupilos()
    df = pd.DataFrame(datos)

    if df.empty:
        return None

    conteo = (
        df["carrera"]
        .fillna("Sin especificar")
        .value_counts()
    )

    fig, ax = crear_figura(
        "Distribución de pupilos por carrera"
    )

    barras = ax.barh(
        conteo.index,
        conteo.values,
        color=DORADO
    )

    ax.invert_yaxis()

    ax.bar_label(
        barras,
        padding=5,
        color=BLANCO
    )

    ax.set_xlabel(
        "Cantidad de pupilos",
        color=BLANCO
    )

    ax.set_xlim(0, max(conteo.values) * 1.20 + 1)

    ax.xaxis.set_major_locator(
        MaxNLocator(integer=True)
    )

    ax.grid(axis="x", alpha=0.15)
    ax.set_axisbelow(True)

    return guardar_grafico(fig, ruta_salida)


def grafico_pupilos_por_ciclo(
    ruta_salida: str = "docs/img/pupilos_ciclo.png"
) -> str | None:
    """Genera un gráfico vertical de pupilos por ciclo."""

    datos = obtener_pupilos()
    df = pd.DataFrame(datos)

    if df.empty:
        return None

    ciclos = pd.to_numeric(
        df["ciclo"],
        errors="coerce"
    )

    conteo = ciclos.value_counts().reindex(
        range(1, 10),
        fill_value=0
    )

    if conteo.sum() == 0:
        return None

    fig, ax = crear_figura(
        "Distribución de pupilos por ciclo"
    )

    barras = ax.bar(
        conteo.index.astype(str),
        conteo.values,
        color=DORADO,
        width=0.65
    )

    ax.bar_label(
        barras,
        padding=5,
        color=BLANCO
    )

    ax.set_xlabel("Ciclo académico", color=BLANCO)
    ax.set_ylabel("Cantidad de pupilos", color=BLANCO)

    ax.set_ylim(0, max(conteo.values) * 1.20 + 1)

    ax.yaxis.set_major_locator(
        MaxNLocator(integer=True)
    )

    ax.grid(axis="y", alpha=0.15)
    ax.set_axisbelow(True)

    return guardar_grafico(fig, ruta_salida)


def grafico_estado_asistencias(
    ruta_salida: str = "docs/img/asistencias_estado.png"
) -> str | None:
    """Genera un gráfico de dona sobre las asistencias."""

    conexion = conectar_bd()

    if conexion is None:
        raise ConnectionError("No se pudo conectar a MySQL.")

    cursor = None

    try:
        cursor = conexion.cursor(dictionary=True)

        cursor.execute("""
            SELECT estado, COUNT(*) AS cantidad
            FROM asistencias
            GROUP BY estado
        """)

        datos = cursor.fetchall()

    finally:
        if cursor is not None:
            cursor.close()

        conexion.close()

    df = pd.DataFrame(datos)

    if df.empty:
        return None

    df["estado"] = (
        df["estado"]
        .fillna("Sin especificar")
        .str.strip()
        .str.capitalize()
    )

    conteo = df.groupby("estado")["cantidad"].sum()

    total = conteo.sum()

    if total == 0:
        return None

    colores_estado = {
        "Presente": VERDE,
        "Ausente": ROJO,
        "Tardanza": DORADO
    }

    colores = [
        colores_estado.get(estado, GRIS)
        for estado in conteo.index
    ]

    fig, ax = crear_figura(
        "Estado general de asistencias"
    )

    etiquetas = [
        f"{estado} ({cantidad})"
        for estado, cantidad in conteo.items()
    ]

    ax.pie(
        conteo.values,
        labels=etiquetas,
        colors=colores,
        autopct="%1.1f%%",
        startangle=90,
        pctdistance=0.78,
        wedgeprops={
            "width": 0.45,
            "edgecolor": AZUL
        },
        textprops={
            "color": BLANCO,
            "fontsize": 11
        }
    )

    ax.text(
        0, 0,
        f"{total}\nAsistencias",
        ha="center",
        va="center",
        color=BLANCO,
        fontsize=15,
        fontweight="bold"
    )

    ax.set_aspect("equal")

    return guardar_grafico(fig, ruta_salida)


def grafico_ocupacion_agoras(
    ruta_salida: str = "docs/img/ocupacion_agoras.png"
) -> str | None:
    """Compara los cupos ocupados y máximos de cada Ágora."""

    datos = obtener_agoras()
    df = pd.DataFrame(datos)

    if df.empty:
        return None

    df["total_pupilos"] = pd.to_numeric(
        df["total_pupilos"],
        errors="coerce"
    ).fillna(0)

    df["cupo_maximo"] = pd.to_numeric(
        df["cupo_maximo"],
        errors="coerce"
    ).fillna(0)

    fig, ax = crear_figura(
        "Ocupación de Ágoras",
        figsize=(14, 8)
    )

    posiciones = list(range(len(df)))

    ax.barh(
        posiciones,
        df["cupo_maximo"],
        color=GRIS,
        label="Cupo máximo"
    )

    barras = ax.barh(
        posiciones,
        df["total_pupilos"],
        color=DORADO,
        height=0.45,
        label="Pupilos inscritos"
    )

    ax.set_yticks(posiciones)
    ax.set_yticklabels(df["nombre_agora"])
    ax.invert_yaxis()

    ax.bar_label(
        barras,
        padding=5,
        color=BLANCO
    )

    ax.set_xlabel("Cantidad de pupilos", color=BLANCO)

    maximo = max(
        df["cupo_maximo"].max(),
        df["total_pupilos"].max()
    )

    ax.set_xlim(0, maximo * 1.20 + 1)

    ax.legend(
        facecolor=AZUL,
        labelcolor=BLANCO,
        edgecolor=GRIS
    )

    ax.grid(axis="x", alpha=0.15)
    ax.set_axisbelow(True)

    return guardar_grafico(fig, ruta_salida)


if __name__ == "__main__":

    grafico_pupilos_por_carrera()
    grafico_pupilos_por_ciclo()
    grafico_estado_asistencias()
    grafico_ocupacion_agoras()
