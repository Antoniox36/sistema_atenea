from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton, QScrollArea,
    QSizePolicy, QVBoxLayout, QWidget,
)


MESES = "ENE FEB MAR ABR MAY JUN JUL AGO SEP OCT NOV DIC".split()
COLORES = ("#5277ab", "#328578", "#aa8132", "#806699")


def texto(valor, estilo):
    widget = QLabel()
    widget.setTextFormat(Qt.TextFormat.PlainText)
    widget.setWordWrap(True)
    widget.setObjectName(estilo)
    widget.setText(valor)
    return widget


def tarjeta(nombre, margen=15):
    caja = QFrame()
    caja.setObjectName(nombre)
    columna = QVBoxLayout(caja)
    columna.setContentsMargins(margen, margen, margen, margen)
    columna.setSpacing(6)
    return caja, columna


ESTILO = """
QLabel { background: transparent; border: none; }
QLabel#tituloInicio { color: #152d47; font-size: 26px; font-weight: bold; }
QLabel#seccionInicio { color: #193650; font-size: 17px; font-weight: bold; }
QLabel#tituloFicha { color: #193650; font-size: 15px; font-weight: bold; }
QLabel#detalleInicio { color: #475c71; font-size: 13px; }
QLabel#horarioInicio { color: #255078; font-size: 13px; font-weight: bold; }
QLabel#fechaInicio { color: #775316; background: #fbefd4; border: 1px solid #e8d09c;
    border-radius: 9px; font-size: 13px; font-weight: bold; padding: 7px; }
QFrame#entregaInicio, QFrame#avisoInicio, QFrame#vacioInicio {
    background: white; border: 1px solid #d5dfeb; border-radius: 12px; }
QFrame#avisoInicio { border-left: 4px solid #358479; }
QLabel#errorInicio { color: #84391d; background: #fff0e4; padding: 12px; border-radius: 8px; }
QPushButton#actualizarInicio { background: #edc76c; color: #1b3046; border: 1px solid #ccaa54;
    border-radius: 9px; padding: 9px 18px; font-size: 13px; font-weight: bold; }
QPushButton#actualizarInicio:hover { background: #f3d789; }
QPushButton#actualizarInicio:focus { border: 2px solid #325a7e; }
"""


class Inicio(QScrollArea):
    def __init__(self, tutor):
        super().__init__()
        self.tutor = tutor
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setWidgetResizable(True)
        self.setStyleSheet(ESTILO)
        contenido = QWidget()
        self.setWidget(contenido)
        layout = QVBoxLayout(contenido)
        layout.setContentsMargins(14, 14, 14, 18)
        layout.setSpacing(14)
        cabecera = QHBoxLayout()
        cabecera.addWidget(texto("Mis tutorías" if tutor else "Mis refuerzos", "tituloInicio"), 1)
        self.actualizar = QPushButton("Actualizar")
        self.actualizar.setObjectName("actualizarInicio")
        self.calendario = QPushButton("Calendario")
        self.calendario.setObjectName("actualizarInicio")
        cabecera.addWidget(self.calendario)
        cabecera.addWidget(self.actualizar)
        layout.addLayout(cabecera)
        proxima, bloque = tarjeta("avisoInicio")
        bloque.addWidget(texto("Próxima sesión", "tituloFicha"))
        self.proxima = texto("", "detalleInicio")
        bloque.addWidget(self.proxima)
        layout.addWidget(proxima)
        self.error = texto("", "errorInicio")
        self.error.hide()
        layout.addWidget(self.error)
        self.paneles = {}
        self.cuerpos = {}
        for clave, titulo in (("grupos", "Grupos y horarios"), ("entregas", "Próximas entregas"),
                              ("avisos", "Anuncios del docente")):
            panel, columna = tarjeta("seccion", 0)
            columna.addWidget(texto(titulo, "seccionInicio"))
            cuerpo = QGridLayout()
            cuerpo.setSpacing(10)
            columna.addLayout(cuerpo)
            self.paneles[clave] = panel
            self.cuerpos[clave] = cuerpo
        layout.addWidget(self.paneles["grupos"])
        self.inferior = QGridLayout()
        self.inferior.setSpacing(16)
        layout.addLayout(self.inferior)
        layout.addStretch()
        self.columnas = 0
        self.fichas = []
        self._distribuir()

    def resizeEvent(self, evento):
        super().resizeEvent(evento)
        if hasattr(self, "fichas"):
            self._distribuir()

    def _distribuir(self):
        ancho = self.viewport().width()
        columnas = 3 if ancho >= 1200 else 2 if ancho >= 780 else 1
        if columnas == self.columnas:
            return
        self.columnas = columnas
        grupos = self.cuerpos["grupos"]
        for ficha in self.fichas:
            grupos.removeWidget(ficha)
        for i, ficha in enumerate(self.fichas):
            grupos.addWidget(ficha, i // columnas, i % columnas)
        for i in range(3):
            grupos.setColumnStretch(i, int(i < min(columnas, len(self.fichas))))
        for clave in ("entregas", "avisos"):
            self.inferior.removeWidget(self.paneles[clave])
        self.inferior.addWidget(self.paneles["entregas"], 0, 0, Qt.AlignmentFlag.AlignTop)
        lado = columnas > 1
        self.inferior.addWidget(self.paneles["avisos"], int(not lado), int(lado), Qt.AlignmentFlag.AlignTop)
        self.inferior.setColumnStretch(0, 1)
        self.inferior.setColumnStretch(1, int(lado))

    def _grupo(self, fila, indice):
        caja, columna = tarjeta("grupoInicio")
        color = COLORES[indice % len(COLORES)]
        caja.setStyleSheet(f"QFrame#grupoInicio {{background: white; border: 1px solid #d4deea;"
                           f"border-top: 4px solid {color}; border-radius: 12px;}}")
        columna.addWidget(texto(fila["materia"], "tituloFicha"))
        columna.addWidget(texto(fila["nombre_agora"], "detalleInicio"))
        detalles = [fila["tema"], fila["nivel"]]
        if any(detalles):
            columna.addWidget(texto(" · ".join(filter(None, detalles)), "detalleInicio"))
        if not self.tutor:
            columna.addWidget(texto(f"Docente: {fila['tutor']}", "detalleInicio"))
        columna.addStretch()
        columna.addWidget(texto(fila["horario"], "horarioInicio"))
        return caja

    def _entrega(self, fila):
        caja, columna = tarjeta("entregaInicio")
        linea = QHBoxLayout()
        fecha = fila["fecha_limite"]
        calendario = texto(f"{fecha:%d}\n{MESES[fecha.month - 1]}", "fechaInicio")
        calendario.setAlignment(Qt.AlignmentFlag.AlignCenter)
        calendario.setWordWrap(False)
        calendario.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        linea.addWidget(calendario, 0, Qt.AlignmentFlag.AlignTop)
        info = QVBoxLayout()
        info.addWidget(texto(fila["titulo"], "tituloFicha"))
        info.addWidget(texto(f"{fila['nombre_agora']} · {fecha:%d/%m/%Y %H:%M}", "detalleInicio"))
        if self.tutor:
            progreso = f"Entregas recibidas: {fila['recibidas']} de {fila['inscritos']}"
            if not fila["buzon_abierto"]:
                progreso += " · Buzón cerrado"
            info.addWidget(texto(progreso, "horarioInicio"))
        linea.addLayout(info, 1)
        columna.addLayout(linea)
        return caja

    def _aviso(self, fila):
        caja, columna = tarjeta("avisoInicio")
        columna.addWidget(texto(fila["titulo"], "tituloFicha"))
        columna.addWidget(texto(f"{fila['nombre_agora']} · {fila['autor']} · "
                                f"{fila['fecha_publicacion']:%d/%m/%Y %H:%M}", "detalleInicio"))
        columna.addWidget(texto(fila["mensaje"], "detalleInicio"))
        return caja

    def mostrar(self, datos, error=""):
        self.error.setText(error)
        self.error.setVisible(bool(error))
        vacios = {"grupos": "Aún no tienes grupos de refuerzo activos.",
                  "entregas": "No hay próximas entregas.", "avisos": "Todavía no hay anuncios."}
        self.fichas = []
        for clave, cuerpo in self.cuerpos.items():
            while cuerpo.count():
                viejo = cuerpo.takeAt(0).widget()
                viejo.hide()
                viejo.deleteLater()
            self.paneles[clave].setVisible(not error)
            if error:
                continue
            for i, fila in enumerate(datos[clave]):
                if clave == "grupos":
                    self.fichas.append(self._grupo(fila, i))
                else:
                    ficha = self._entrega(fila) if clave == "entregas" else self._aviso(fila)
                    cuerpo.addWidget(ficha, i, 0)
            if not datos[clave]:
                ficha, columna = tarjeta("vacioInicio")
                columna.addWidget(texto(vacios[clave], "detalleInicio"))
                if clave == "grupos":
                    self.fichas.append(ficha)
                else:
                    cuerpo.addWidget(ficha, 0, 0)
        self.columnas = 0
        self._distribuir()
