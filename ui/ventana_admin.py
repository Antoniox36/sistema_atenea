from ui.marco_atenea import MarcoAtenea, MenuLateral, aclarar_paginas, preparar_ventana
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (QComboBox, QFormLayout, QFrame, QHBoxLayout, QLabel, QLineEdit,
                               QPushButton, QScrollArea, QSpinBox, QStackedWidget, QVBoxLayout, QWidget)
from ui.oraculo import Oraculo
from ui.inicio import Inicio
from ui.supervision import Supervision
from ui.tema_partenon import TEMA


def etiqueta(texto, tipo=""):
    campo = QLabel(texto)
    campo.setTextFormat(Qt.TextFormat.PlainText)
    campo.setWordWrap(True)
    campo.setObjectName(tipo)
    return campo


def tarjeta():
    widget = QFrame()
    widget.setObjectName("marmol")
    columna = QVBoxLayout(widget)
    columna.setContentsMargins(20, 16, 20, 16)
    columna.setSpacing(10)
    return widget, columna


class VentanaAdmin(QWidget):
    def __init__(self):
        super().__init__()
        preparar_ventana(self)
        self.setWindowTitle("Atenea · Administración")
        self.resize(1060, 720)
        self.setMinimumSize(760, 540)
        self.setStyleSheet(TEMA + """
            QWidget {color:#1c3249;background:#f5f6f7;font-size:14px;}
            QLabel {background:transparent;}
            QFrame#lateral {background:#172c43;border-radius:10px;}
            QLabel#marca {color:#f4d889;font: bold 22px Georgia;}
            QLabel#rol {color:#e4eaf0;}
            QLabel#titulo {color:#18334b;font:bold 24px Georgia;}
            QLabel#subtitulo {color:#1a354b;font-size:17px;font-weight:bold;}
            QFrame#marmol {background:#fffefb;border:1px solid #d6dce0;border-top:3px solid #b28b43;border-radius:10px;}
            QPushButton {background:#e8c672;color:#182f45;border-radius:7px;padding:9px 14px;font-weight:bold;}
            QPushButton#nav {background:#203950;color:white;text-align:left;}
            QPushButton#nav:checked {background:#f0d696;color:#19334b;}
            QComboBox,QLineEdit,QSpinBox {background:white;color:#183149;padding:5px;border:1px solid #b9c8d1;border-radius:5px;}
            QComboBox QAbstractItemView {background:white;color:#183149;selection-background-color:#193650;selection-color:white;}
        """)
        raiz = QHBoxLayout(self)
        lateral = QFrame()
        lateral.setObjectName("lateral")
        lateral.setFixedWidth(202)
        menu = QVBoxLayout(lateral)
        logo = QLabel()
        imagen = QPixmap(str(Path(__file__).parent / "assets" / "atenea.png"))
        if not imagen.isNull():
            logo.setPixmap(imagen.scaled(60,60,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation))
        menu.addWidget(logo)
        menu.addWidget(etiqueta("ATENEA", "marca"))
        menu.addWidget(etiqueta("Administración", "rol"))
        self.paginas = QStackedWidget()
        self.botones = []
        for i, nombre in enumerate(("Inicio", "Cuentas", "Vista por perfil", "Oráculo", "Supervisión de grupos")):
            boton = QPushButton(nombre)
            boton.setObjectName("nav")
            boton.setCheckable(True)
            boton.clicked.connect(lambda _, indice=i: self.ir(indice))
            self.botones.append(boton)
        for boton in sorted(self.botones,key=lambda b:b.text().casefold()):
            menu.addWidget(boton)
        menu.addStretch()
        self.salir = QPushButton("Cerrar sesión")
        self.salir.setObjectName("logoutButton")
        raiz.addWidget(lateral)
        contenido = QVBoxLayout()
        barra = QHBoxLayout()
        menu_boton = QPushButton("≡  Menú")
        menu_boton.setObjectName("toggleButton")

        self.titulo_pagina = etiqueta("Inicio", "pageTitle")
        cabecera = QFrame()
        cabecera.setObjectName("topbar")

        barra.addWidget(self.titulo_pagina, 1)
        barra.addWidget(self.salir)
        cabecera.setLayout(barra)
        contenido.addWidget(cabecera)
        contenido.addWidget(self.paginas, 1)
        raiz.addLayout(contenido, 1)
        inicio = QWidget()
        col = QVBoxLayout(inicio)
        col.addWidget(etiqueta("El Partenón", "titulo"))
        for indice, titulo, detalle, accion in (
            (1,"Dar acceso a Atenea","Crea una cuenta o vincula a una persona que ya participa en un refuerzo.","Gestionar cuentas"),
            (2,"Consultar un perfil","Revisa las materias, los horarios, las entregas y los anuncios que ve esa persona al entrar.","Elegir perfil"),
        ):
            panel, bloque = tarjeta()
            bloque.addWidget(etiqueta(titulo,"subtitulo"))
            bloque.addWidget(etiqueta(detalle))
            boton = QPushButton(accion)
            boton.clicked.connect(lambda _, i=indice:self.ir(i))
            bloque.addWidget(boton,0,Qt.AlignmentFlag.AlignLeft)
            col.addWidget(panel)
        col.addStretch()
        self.paginas.addWidget(inicio)
        self._crear_cuentas()
        self._crear_consulta()
        self.oraculo = Oraculo()
        self.paginas.addWidget(self.oraculo)
        self.supervision = Supervision()
        self.paginas.addWidget(self.supervision)
        self.marco = MarcoAtenea(self, cabecera, barra)
        self.menu_animado = MenuLateral(lateral, menu_boton, cabecera)
        aclarar_paginas(self)
        self.ir(0)

    def ir(self, indice):
        self.paginas.setCurrentIndex(indice)
        self.titulo_pagina.setText(self.botones[indice].text())
        for i, boton in enumerate(self.botones):
            boton.setChecked(i == indice)

    def _crear_cuentas(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        pagina = QWidget()
        col = QVBoxLayout(pagina)
        col.addWidget(etiqueta("Cuentas de acceso","titulo"))
        panel, bloque = tarjeta()
        form = QFormLayout()
        self.rol, self.perfil = QComboBox(), QComboBox()
        self.rol.addItems(["Pupilo","Tutor"])
        form.addRow("Tipo de cuenta",self.rol)
        form.addRow("Perfil académico",self.perfil)
        self.campos, self.rotulos = {}, {}
        for clave, largo in (("nombre",120),("codigo",20),("area",120),("correo",120)):
            entrada = QLineEdit()
            entrada.setMaxLength(largo)
            self.campos[clave] = entrada
            self.rotulos[clave] = etiqueta("")
            form.addRow(self.rotulos[clave],entrada)
        self.ciclo = QSpinBox()
        self.ciclo.setRange(1,12)
        self.rotulo_ciclo = etiqueta("Ciclo")
        form.addRow(self.rotulo_ciclo,self.ciclo)
        self.usuario, self.clave, self.confirmar = QLineEdit(), QLineEdit(), QLineEdit()
        self.usuario.setMaxLength(50)
        for campo in (self.clave,self.confirmar):
            campo.setEchoMode(QLineEdit.EchoMode.Password)
        form.addRow("Usuario de acceso", self.usuario)
        form.addRow("Contraseña", self.clave)
        form.addRow("Confirmar contraseña",self.confirmar)
        bloque.addLayout(form)
        self.guardar = QPushButton("Crear cuenta")
        bloque.addWidget(self.guardar)
        self.estado = etiqueta("")
        bloque.addWidget(self.estado)
        col.addWidget(panel)
        col.addStretch()
        scroll.setWidget(pagina)
        self.paginas.addWidget(scroll)

    def _crear_consulta(self):
        pagina = QWidget()
        col = QVBoxLayout(pagina)
        col.addWidget(etiqueta("Vista por perfil · Solo lectura","titulo"))
        fila = QHBoxLayout()
        self.tipo_consulta, self.persona = QComboBox(), QComboBox()
        self.tipo_consulta.addItems(["Tutor","Pupilo"])
        fila.addWidget(self.tipo_consulta)
        fila.addWidget(self.persona,1)
        self.refrescar = QPushButton("Actualizar")
        fila.addWidget(self.refrescar)
        col.addLayout(fila)
        self.contexto = etiqueta("")
        col.addWidget(self.contexto)
        self.paneles = QStackedWidget()
        for tutor in (True, False):
            panel = Inicio(tutor)
            panel.actualizar.hide()
            panel.calendario.hide()
            self.paneles.addWidget(panel)
        col.addWidget(self.paneles,1)
        self.paginas.addWidget(pagina)
