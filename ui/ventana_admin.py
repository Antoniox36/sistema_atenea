from PySide6.QtWidgets import (QComboBox, QFormLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
                               QSpinBox, QVBoxLayout, QWidget)


class VentanaAdmin(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Atenea · Administración de cuentas")
        self.resize(740, 580)
        self.setStyleSheet("""
            QWidget {background:#f5f7fa;color:#183149;font-size:14px;}
            QComboBox,QLineEdit,QSpinBox {background:white;color:#183149;padding:6px;border:1px solid #bbcbd8;border-radius:5px;}
            QComboBox QAbstractItemView {background:white;color:#183149;selection-background-color:#193650;selection-color:white;}
            QPushButton {background:#e4bd60;color:#183149;padding:9px;border-radius:6px;}
        """)
        col = QVBoxLayout(self)
        barra = QHBoxLayout()
        barra.addWidget(QLabel("<h2>Administración de cuentas</h2>"), 1)
        self.salir = QPushButton("Cerrar sesión")
        barra.addWidget(self.salir)
        col.addLayout(barra)
        form = QFormLayout()
        self.rol = QComboBox()
        self.rol.addItems(["Pupilo","Tutor"])
        self.perfil = QComboBox()
        form.addRow("Tipo de cuenta", self.rol)
        form.addRow("Perfil académico", self.perfil)
        self.campos = {}
        for campo in ("Nombre completo", "Carnet o código", "Carrera o especialidad", "Correo"):
            entrada = QLineEdit()
            entrada.setMaxLength(20 if campo == "Carnet o código" else 120)
            self.campos[campo] = entrada
            form.addRow(campo, entrada)
        self.ciclo = QSpinBox()
        self.ciclo.setRange(1,12)
        form.addRow("Ciclo del pupilo", self.ciclo)
        self.usuario = QLineEdit()
        self.usuario.setMaxLength(50)
        self.clave = QLineEdit()
        self.confirmar = QLineEdit()
        for campo in (self.clave,self.confirmar):
            campo.setEchoMode(QLineEdit.EchoMode.Password)
        form.addRow("Usuario de acceso", self.usuario)
        form.addRow("Contraseña", self.clave)
        form.addRow("Confirmar contraseña", self.confirmar)
        col.addLayout(form)
        self.guardar = QPushButton("Crear cuenta y vincular perfil")
        col.addWidget(self.guardar)
        self.estado = QLabel()
        self.estado.setWordWrap(True)
        col.addWidget(self.estado)
        col.addStretch()
