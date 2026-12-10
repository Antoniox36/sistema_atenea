"""Perfil del pupilo: identidad académica y vista previa de su fotografía."""
from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter, QPainterPath, QPixmap
from PySide6.QtWidgets import (
    QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget,
)


ESTILO_PERFIL = """
QWidget#perfilAtenea {background:transparent;color:#20364c;}
QFrame#perfilTarjeta {background:white;border:1px solid #d7e0e6;border-radius:16px;}
QFrame#perfilCabecera {background:#193449;border:0;border-top:4px solid #d6b364;border-radius:13px;}
QLabel {background:transparent;color:#20364c;font-size:13px;}
QLabel#perfilTitulo {color:#193449;font:bold 25px Georgia;}
QLabel#perfilNombre {color:white;font-size:22px;font-weight:bold;}
QLabel#perfilDescripcion {color:#c6d6e1;font-size:13px;}
QLabel#perfilInsignia {background:#e9d5a3;color:#263d4c;border-radius:10px;padding:5px 12px;font-weight:bold;}
QLabel#perfilSeccion {color:#193449;font-size:16px;font-weight:bold;}
QFrame#perfilDato {background:#f4f7fa;border:1px solid #e1e8ed;border-radius:9px;}
QLabel#perfilEtiqueta {color:#526b7b;font-size:12px;}
QLabel#perfilValor {color:#203b4e;font-size:14px;font-weight:bold;}
QLabel#perfilAyuda {color:#526b7b;}
QLabel#perfilEstado {background:#edf4f7;color:#2d5265;border-radius:7px;padding:10px;}
QPushButton {background:#edf2f6;color:#203b4e;border:1px solid #c7d5df;border-radius:7px;padding:9px 14px;}
QPushButton:hover {background:#dfeaf0;}
QPushButton:focus {border:2px solid #62859d;}
QPushButton#guardarPerfil {background:#d7b45a;color:#172f43;border:1px solid #c6a24b;font-weight:bold;}
QPushButton#guardarPerfil:hover {background:#e4c574;}
QPushButton:disabled, QPushButton#guardarPerfil:disabled {background:#edf0f2;color:#7c8d98;border-color:#dce3e8;}
"""


def etiqueta(texto="", nombre=""):
    widget = QLabel(texto)
    widget.setObjectName(nombre)
    widget.setTextFormat(Qt.TextFormat.PlainText)
    widget.setWordWrap(True)
    return widget


class AvatarPerfil(QLabel):
    """Recorta la vista a un círculo; conserva la foto original en la base."""
    def __init__(self):
        super().__init__()
        self.setFixedSize(96, 96)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setStyleSheet("background:#e9d5a3;color:#193449;border:3px solid #f5e9c9;border-radius:48px;font-size:29px;font-weight:bold;")

    def mostrar(self, nombre, imagen):
        self.clear()
        self.setAccessibleName(f"Foto de {nombre}" if nombre else "Foto de perfil")
        foto = QPixmap()
        if imagen:
            foto.loadFromData(bytes(imagen))
        if foto.isNull():
            self.setText("".join(p[0] for p in nombre.split()[:2]).upper() or "A")
            return
        lado = 88
        foto = foto.scaled(lado, lado, Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                           Qt.TransformationMode.SmoothTransformation)
        salida = QPixmap(lado, lado)
        salida.fill(Qt.GlobalColor.transparent)
        pintor = QPainter(salida)
        pintor.setRenderHint(QPainter.RenderHint.Antialiasing)
        circulo = QPainterPath()
        circulo.addEllipse(0, 0, lado, lado)
        pintor.setClipPath(circulo)
        pintor.drawPixmap((lado-foto.width())//2, (lado-foto.height())//2, foto)
        pintor.end()
        self.setPixmap(salida)


class Perfil(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("perfilAtenea")
        self.setStyleSheet(ESTILO_PERFIL)
        col = QVBoxLayout(self)
        col.setContentsMargins(10, 8, 10, 16)
        col.setSpacing(14)
        col.setAlignment(Qt.AlignmentFlag.AlignTop)
        panel = QWidget()
        panel.setMaximumWidth(870)
        contenido = QVBoxLayout(panel)
        contenido.setContentsMargins(0, 0, 0, 0)
        contenido.setSpacing(14)
        cabecera = QHBoxLayout()
        cabecera.addWidget(etiqueta("Mi perfil", "perfilTitulo"), 1)
        self.actualizar = QPushButton("Actualizar")
        cabecera.addWidget(self.actualizar)
        contenido.addLayout(cabecera)
        contenido.addWidget(etiqueta("Tu identidad en la comunidad de refuerzo de Atenea.", "perfilAyuda"))
        tarjeta = QFrame()
        tarjeta.setObjectName("perfilTarjeta")
        bloque = QVBoxLayout(tarjeta)
        bloque.setContentsMargins(18, 18, 18, 18)
        bloque.setSpacing(12)
        hero = QFrame()
        hero.setObjectName("perfilCabecera")
        fila = QHBoxLayout(hero)
        fila.setContentsMargins(18, 16, 18, 16)
        fila.setSpacing(22)
        self.foto = AvatarPerfil()
        fila.addWidget(self.foto, 0, Qt.AlignmentFlag.AlignTop)
        identidad = QVBoxLayout()
        identidad.setSpacing(9)
        self.nombre = etiqueta("Cargando tu perfil…", "perfilNombre")
        identidad.addWidget(self.nombre)
        self.resumen = etiqueta("", "perfilDescripcion")
        identidad.addWidget(self.resumen)
        insignia = etiqueta("PUPILO · ATENEA", "perfilInsignia")
        identidad.addWidget(insignia, 0, Qt.AlignmentFlag.AlignLeft)
        fila.addLayout(identidad, 1)
        bloque.addWidget(hero)
        bloque.addWidget(etiqueta("Información académica", "perfilSeccion"))
        cuadricula = QGridLayout()
        cuadricula.setSpacing(10)
        self.campos = {"nombre": self.nombre}
        for i, (clave, titulo) in enumerate((("carnet", "Carnet"), ("ciclo", "Ciclo académico"),
                                            ("carrera", "Carrera"), ("correo", "Correo de contacto"))):
            dato = QFrame()
            dato.setObjectName("perfilDato")
            celda = QVBoxLayout(dato)
            celda.setContentsMargins(14, 11, 14, 11)
            celda.addWidget(etiqueta(titulo, "perfilEtiqueta"))
            valor = etiqueta("—", "perfilValor")
            valor.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            self.campos[clave] = valor
            celda.addWidget(valor)
            cuadricula.addWidget(dato, i//2, i%2)
        cuadricula.setColumnStretch(0, 1)
        cuadricula.setColumnStretch(1, 1)
        bloque.addLayout(cuadricula)
        bloque.addWidget(etiqueta("Fotografía de perfil", "perfilSeccion"))
        bloque.addWidget(etiqueta("Elige una imagen PNG o JPEG. Revisa cómo se ve y pulsa Guardar foto para confirmar.", "perfilAyuda"))
        acciones = QHBoxLayout()
        self.cambiar = QPushButton("Elegir foto")
        self.quitar = QPushButton("Quitar foto")
        acciones.addWidget(self.cambiar)
        acciones.addWidget(self.quitar)
        acciones.addStretch()
        self.descartar = QPushButton("Descartar")
        self.guardar = QPushButton("Guardar foto")
        self.guardar.setObjectName("guardarPerfil")
        acciones.addWidget(self.descartar)
        acciones.addWidget(self.guardar)
        bloque.addLayout(acciones)
        self.estado = etiqueta("Abre tu perfil para consultar tus datos.", "perfilEstado")
        self.estado.setAccessibleName("Estado del perfil")
        bloque.addWidget(self.estado)
        contenido.addWidget(tarjeta)
        contenido.addWidget(etiqueta("Los datos académicos corresponden a tu registro en Atenea. Si necesitan una corrección, comunícala a la administración.", "perfilAyuda"))
        col.addWidget(panel)
        col.addStretch()
        self.habilitar(False)

    def mostrar(self, datos, imagen):
        for clave, campo in self.campos.items():
            valor = datos.get(clave)
            campo.setText(str(valor) if valor is not None and valor != "" else "—")
        carrera = datos.get("carrera") or "Carrera por registrar"
        ciclo = datos.get("ciclo")
        self.resumen.setText(f"{carrera} · Ciclo {ciclo}" if ciclo else carrera)
        self.foto.mostrar(datos.get("nombre") or "", imagen)

    def habilitar(self, disponible, pendiente=False, con_foto=False):
        self.cambiar.setEnabled(disponible)
        self.quitar.setEnabled(disponible and con_foto)
        self.guardar.setEnabled(disponible and pendiente)
        self.descartar.setEnabled(disponible and pendiente)
