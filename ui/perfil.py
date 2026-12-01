from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QFormLayout, QFrame, QLabel, QPushButton, QVBoxLayout, QWidget


class Perfil(QWidget):
    def __init__(self):
        super().__init__()
        col = QVBoxLayout(self)
        tarjeta = QFrame()
        tarjeta.setObjectName("surfaceCard")
        col.addWidget(tarjeta)
        bloque = QVBoxLayout(tarjeta)
        self.foto = QLabel()
        self.foto.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.foto.setFixedSize(120, 120)
        self.foto.setStyleSheet("background:#e5edf1;color:#213b51;border-radius:12px;font-size:32px;")
        bloque.addWidget(self.foto)
        self.cambiar = QPushButton("Cambiar foto")
        self.cambiar.setObjectName("primaryButton")
        bloque.addWidget(self.cambiar, 0, Qt.AlignmentFlag.AlignLeft)
        campos = QFormLayout()
        bloque.addLayout(campos)
        self.campos = {}
        for clave, titulo in (("nombre","Nombre"), ("carnet","Carnet"), ("carrera","Carrera"), ("ciclo","Ciclo")):
            etiqueta = QLabel()
            etiqueta.setTextFormat(Qt.TextFormat.PlainText)
            campos.addRow(titulo, etiqueta)
            self.campos[clave] = etiqueta
        self.estado = QLabel()
        bloque.addWidget(self.estado)
        col.addStretch()

    def mostrar(self, datos, imagen):
        for clave, etiqueta in self.campos.items():
            etiqueta.setText(str(datos.get(clave) or "—"))
        pix = QPixmap()
        if imagen and pix.loadFromData(bytes(imagen)):
            self.foto.setPixmap(pix.scaled(120, 120, Qt.AspectRatioMode.KeepAspectRatio,
                                          Qt.TransformationMode.SmoothTransformation))
        else:
            self.foto.setText("".join(p[0] for p in (datos.get("nombre") or "").split()[:2]))
