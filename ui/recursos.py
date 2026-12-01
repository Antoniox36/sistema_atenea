from pathlib import Path
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (QComboBox, QFrame, QHBoxLayout, QLabel, QListView, QListWidget,
                               QPushButton, QVBoxLayout, QWidget)
from ui.calendario import POPUP


class Recursos(QWidget):
    ver = Signal(int)
    bajar = Signal(int)

    def __init__(self, tutor):
        super().__init__()
        columna = QVBoxLayout(self)
        fila = QHBoxLayout()
        titulo = QLabel("Recursos del grupo")
        titulo.setObjectName("sectionHeading")
        fila.addWidget(titulo, 1)
        self.actualizar = QPushButton("Actualizar")
        self.actualizar.setObjectName("secondaryButton")
        fila.addWidget(self.actualizar)
        columna.addLayout(fila)
        tarjeta = QFrame()
        tarjeta.setObjectName("surfaceCard")
        lista = QVBoxLayout(tarjeta)
        etiqueta = QLabel("Grupo de refuerzo")
        etiqueta.setObjectName("fieldLabel")
        lista.addWidget(etiqueta)
        self.grupo = QComboBox()
        self.grupo.setView(QListView())
        self.grupo.view().setStyleSheet(POPUP)
        lista.addWidget(self.grupo)
        self.estado = QLabel()
        self.estado.setObjectName("fieldLabel")
        self.estado.setWordWrap(True)
        lista.addWidget(self.estado)
        self.tarjetas = QVBoxLayout()
        lista.addLayout(self.tarjetas)
        botones = QHBoxLayout()
        self.subir = QPushButton("Subir archivo", tarjeta)
        self.subir.setObjectName("primaryButton")
        self.subir.setVisible(tutor)
        botones.addWidget(self.subir)
        botones.addStretch()
        lista.addLayout(botones)
        columna.addWidget(tarjeta)
        columna.addStretch()

    def limpiar(self):
        while self.tarjetas.count():
            tarjeta = self.tarjetas.takeAt(0).widget()
            tarjeta.hide()
            tarjeta.deleteLater()

    def agregar(self, fila):
        nombre = fila["nombre"]
        ext = Path(nombre).suffix.lower().lstrip(".")
        colores = {"pdf": "#ad3e40", "doc": "#2759a1", "docx": "#2759a1",
                   "csv": "#236950", "xlsx": "#236950", "xls": "#236950",
                   "pptx": "#a95728", "ppt": "#a95728", "txt": "#515f70",
                   "jpg": "#694d89", "png": "#694d89"}
        tarjeta = QFrame()
        tarjeta.setObjectName("archivoRecurso")
        tarjeta.setStyleSheet("QFrame#archivoRecurso {background: white; border: 1px solid #cfdde6; border-radius: 9px;}")
        linea = QHBoxLayout(tarjeta)
        insignia = QLabel((ext or "FILE")[:5].upper())
        insignia.setTextFormat(Qt.TextFormat.PlainText)
        insignia.setAlignment(Qt.AlignmentFlag.AlignCenter)
        insignia.setFixedSize(54, 40)
        color = colores.get(ext, "#475c74")
        insignia.setStyleSheet(f"background: {color}; color: white; font-weight: bold; border-radius: 6px;")
        linea.addWidget(insignia)
        detalles = QVBoxLayout()
        titulo = QLabel()
        titulo.setObjectName("cardTitle")
        titulo.setTextFormat(Qt.TextFormat.PlainText)
        titulo.setText(nombre)
        titulo.setWordWrap(True)
        detalles.addWidget(titulo)
        meta = QLabel(f"{fila['tamano']/1024:.1f} KiB · {fila['publicado']:%d/%m/%Y %H:%M}")
        meta.setObjectName("fieldLabel")
        detalles.addWidget(meta)
        linea.addLayout(detalles, 1)
        formatos = {"pdf", "docx", "csv", "txt", "md", "log", "png", "jpg", "jpeg", "bmp", "gif", "webp"}
        if ext in formatos:
            ver = QPushButton("Vista previa")
            ver.setObjectName("secondaryButton")
            ver.clicked.connect(lambda: self.ver.emit(fila["id_recurso"]))
            linea.addWidget(ver)
        boton = QPushButton()
        boton.setObjectName("secondaryButton")
        boton.setIcon(QIcon(str(Path(__file__).parent / "assets" / "descargar.svg")))
        boton.setAccessibleName("Descargar " + nombre)
        boton.setToolTip("Descargar " + nombre)
        boton.clicked.connect(lambda: self.bajar.emit(fila["id_recurso"]))
        linea.addWidget(boton)
        self.tarjetas.addWidget(tarjeta)
