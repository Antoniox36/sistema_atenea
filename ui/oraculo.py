from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QComboBox, QFrame, QGridLayout, QHBoxLayout, QLabel,
                               QListView, QProgressBar, QPushButton, QVBoxLayout, QWidget)
from PySide6.QtWidgets import QScrollArea, QTabWidget
from ui.galeria_oraculo import GaleriaOraculo
from ui.calendario import POPUP


class Grafica(QFrame):
    def __init__(self, titulo, categorias):
        super().__init__()
        self.setObjectName("surfaceCard")
        col = QVBoxLayout(self)
        encabezado = QLabel(titulo)
        encabezado.setObjectName("cardTitle")
        col.addWidget(encabezado)
        self.resumen = QLabel()
        self.resumen.setObjectName("fieldLabel")
        self.resumen.setWordWrap(True)
        col.addWidget(self.resumen)
        grid = QGridLayout()
        grid.setColumnStretch(1, 1)
        col.addLayout(grid)
        self.filas = []
        for indice, (nombre,color) in enumerate(categorias):
            grid.addWidget(QLabel(nombre),indice,0)
            barra = QProgressBar()
            barra.setAccessibleName(nombre)
            barra.setRange(0,1000)
            barra.setTextVisible(False)
            barra.setFixedHeight(16)
            barra.setStyleSheet("QProgressBar{background:#e9edf1;border:none;border-radius:6px;}"
                                f"QProgressBar::chunk{{background:{color};border-radius:6px;}}")
            grid.addWidget(barra,indice,1)
            valor = QLabel()
            valor.setMinimumWidth(98)
            valor.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            grid.addWidget(valor,indice,2)
            self.filas.append((barra,valor))

    def mostrar(self, valores, resumen):
        self.resumen.setText(resumen)
        total = sum(valores)
        for cantidad, (barra, etiqueta) in zip(valores, self.filas):
            proporcion = cantidad / total if total else 0
            barra.setValue(round(proporcion * 1000))
            etiqueta.setText(f"{cantidad} · {proporcion:.0%}" if total else "—")


class Oraculo(QWidget):
    def __init__(self):
        super().__init__()
        col = QVBoxLayout(self)
        titulo = QLabel("Oráculo · Seguimiento de los refuerzos")
        titulo.setObjectName("sectionHeading")
        col.addWidget(titulo)
        fila = QHBoxLayout()
        fila.addWidget(QLabel("Grupo"))
        self.grupo = QComboBox()
        self.grupo.setView(QListView())
        self.grupo.view().setStyleSheet(POPUP)
        fila.addWidget(self.grupo,1)
        self.actualizar = QPushButton("Actualizar")
        self.actualizar.setObjectName("primaryButton")
        fila.addWidget(self.actualizar)
        col.addLayout(fila)
        self.estado = QLabel()
        self.estado.setWordWrap(True)
        col.addWidget(self.estado)
        self.asistencia = Grafica("Asistencia registrada", [
            ("Presente","#36816f"),("Tardanza","#ae8135"),("Ausente","#a45452")])
        self.entregas = Grafica("Entregas de los inscritos actuales", [
            ("Recibidas","#436889"),("Por entregar","#ae8135")])
        pestanas = QTabWidget()
        resumen = QWidget()
        contenido = QVBoxLayout(resumen)
        contenido.addWidget(self.asistencia)
        contenido.addWidget(self.entregas)
        contenido.addStretch()
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(resumen)
        pestanas.addTab(scroll, "Resumen")
        self.galeria = GaleriaOraculo()
        pestanas.addTab(self.galeria, "Gráficos")
        col.addWidget(pestanas, 1)
