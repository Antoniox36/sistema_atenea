from io import BytesIO
from textwrap import fill

from matplotlib.figure import Figure  # pyright: ignore[reportMissingModuleSource]
from matplotlib.ticker import MaxNLocator  # pyright: ignore[reportMissingModuleSource]


def generar_png(tipo, grupo, filas, pagina, paginas):
    fig = Figure(figsize=(8, 4.6), dpi=125, layout="constrained", facecolor="#fffcf6")
    ax = fig.subplots()
    ax.set_facecolor("#fffcf6")
    sufijo = f" · {pagina}/{paginas}" if paginas > 1 else ""
    fig.suptitle(fill(f"{tipo} · {grupo}{sufijo}", 68), color="#19334b", fontsize=13)
    nombres = [fill(str(f[0]), 28, max_lines=2, placeholder="…") for f in filas]
    cantidades = [int(f[1]) for f in filas]
    indices = list(range(len(filas)))
    if tipo == "Asistencia":
        colores = ["#367d73", "#b18232", "#a75652"]
    else:
        colores = "#427392"
    if tipo == "Ocupación":
        ax.barh(indices, [f[2] for f in filas], height=.74, color="#ddcfad", label="Cupo")
        barras = ax.barh(indices, cantidades, height=.38, color=colores, label="Inscritos")
        ax.legend(loc="lower right", bbox_to_anchor=(1, 1), ncol=2, frameon=False)
    else:
        barras = ax.barh(indices, cantidades, color=colores, height=.56)
    ax.bar_label(barras, padding=4)
    ax.set_yticks(indices, nombres)
    ax.invert_yaxis()
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    ax.set_xlim(0, max([1, *cantidades, *([f[2] for f in filas] if tipo == "Ocupación" else [])]) * 1.18)
    ax.set_xlabel({"Carreras":"Pupilos distintos", "Ciclos":"Pupilos distintos",
                   "Asistencia":"Registros", "Entregas":"Entregas", "Ocupación":"Plazas"}.get(tipo))
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis="x", alpha=.18)
    destino = BytesIO()
    fig.savefig(destino, format="png", dpi=150)
    return destino.getvalue()
