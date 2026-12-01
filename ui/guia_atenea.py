from pathlib import Path
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (QGridLayout, QHBoxLayout, QLabel,
                               QListWidget, QListWidgetItem, QPushButton, QVBoxLayout, QWidget)


SECCIONES = {
    "tarea": ("Tareas pendientes", "#50749a", "Ir a mis desafíos"),
    "sesion": ("Sesiones próximas", "#318273", "Abrir calendario"),
    "aviso": ("Anuncios por revisar", "#9a752c", "Abrir edictos"),
    "recurso": ("Recursos por revisar", "#796491", "Abrir recursos"),
    "mensaje": ("Mensajes por revisar", "#a26050", "Abrir mensajes"),
}


def icono():
    return QIcon(str(Path(__file__).parent / "assets" / "buho_atenea.svg"))


class GuiaAtenea(QWidget):
    abrir = Signal(str)
    revisar = Signal(str, int)

    def __init__(self):
        super().__init__()
        self.datos = {}
        self.tipo = "tarea"
        col = QVBoxLayout(self)
        fila = QHBoxLayout()
        insignia = QLabel()
        insignia.setPixmap(icono().pixmap(48,48))
        fila.addWidget(insignia)
        titulo = QLabel("Atenea · Tu agenda de refuerzo")
        titulo.setObjectName("sectionHeading")
        fila.addWidget(titulo,1)
        self.actualizar = QPushButton("Actualizar")
        fila.addWidget(self.actualizar)
        col.addLayout(fila)
        grid = QGridLayout()
        self.tarjetas = {}
        for i,(tipo,(nombre,color,_)) in enumerate(SECCIONES.items()):
            b = QPushButton(nombre)
            b.setCheckable(True)
            b.setStyleSheet(f"QPushButton{{background:white;color:#1e364b;text-align:left;border:1px solid #d0dbe3;"
                            f"border-left:5px solid {color};border-radius:8px;padding:10px;}}"
                            "QPushButton:checked{background:#f6e8c5;color:#172d41;}")
            b.clicked.connect(lambda _, t=tipo:self.seleccionar(t))
            self.tarjetas[tipo] = b
            grid.addWidget(b,i//3,i%3)
        col.addLayout(grid)
        self.estado = QLabel()
        self.estado.setWordWrap(True)
        col.addWidget(self.estado)
        self.lista = QListWidget()
        self.lista.setWordWrap(True)
        self.lista.setMinimumHeight(170)
        self.lista.setStyleSheet("background:white;color:#20374b;selection-background-color:#294b64;selection-color:white;")
        col.addWidget(self.lista,1)
        fila = QHBoxLayout()
        self.ir = QPushButton()
        self.ir.setObjectName("primaryButton")
        self.ir.clicked.connect(lambda:self.abrir.emit(self.tipo))
        self.visto = QPushButton("Marcar como revisado")
        self.visto.clicked.connect(self.marcar)
        self.lista.currentRowChanged.connect(lambda i:self.visto.setEnabled(i>=0))
        fila.addWidget(self.ir)
        fila.addWidget(self.visto)
        fila.addStretch()
        col.addLayout(fila)

    def mostrar(self, datos, error=""):
        self.datos = datos
        self.error = error
        for t,(nombre,_,_) in SECCIONES.items():
            cantidad = "—" if error else str(len(datos[t]))
            self.tarjetas[t].setText(f"{nombre}\n{cantidad}")
        self.seleccionar(self.tipo)

    def seleccionar(self, tipo):
        self.tipo = tipo
        self.lista.clear()
        for t,b in self.tarjetas.items():
            b.setChecked(t == tipo)
        for f in self.datos.get(tipo, []):
            item = QListWidgetItem(f"{f['titulo']}\n{f['grupo']} · {f['fecha']:%d/%m/%Y %H:%M}", self.lista)
            item.setData(Qt.ItemDataRole.UserRole,f["id"])
        self.ir.setText(SECCIONES[tipo][2])
        self.visto.setVisible(tipo in ("aviso","recurso","mensaje"))
        self.visto.setEnabled(False)
        self.estado.setText(getattr(self,"error","") or (SECCIONES[tipo][0] if self.lista.count() else "No hay elementos en esta categoría."))

    def marcar(self):
        item = self.lista.currentItem()
        if item:
            self.revisar.emit(self.tipo,item.data(Qt.ItemDataRole.UserRole))
