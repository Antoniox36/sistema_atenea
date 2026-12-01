from PySide6.QtCore import QEasingCurve, QEvent, QObject, Qt, QVariantAnimation
from PySide6.QtGui import QColor, QPalette, QKeySequence, QShortcut
from PySide6.QtWidgets import (QAbstractButton, QPushButton, QScrollArea,
                               QSizeGrip, QWidget, QVBoxLayout, QFrame)


def preparar_ventana(ventana):
    ventana.setWindowFlag(Qt.WindowType.FramelessWindowHint, True)
    paleta = ventana.palette()
    for rol, color in (("Window", "#f5f6f7"), ("Base", "#ffffff"), ("AlternateBase", "#edf2f6"),
                       ("Text", "#20364c"), ("WindowText", "#20364c"), ("ButtonText", "#20364c"),
                       ("Button", "#edf2f6"), ("Highlight", "#284b69"), ("HighlightedText", "#ffffff")):
        paleta.setColor(getattr(QPalette.ColorRole, rol), QColor(color))
    ventana.setPalette(paleta)


def aclarar_paginas(ventana):
    for scroll in ventana.findChildren(QScrollArea):
        for zona in (scroll.viewport(), scroll.widget()):
            if zona is None:
                continue
            paleta = zona.palette()
            for rol in (QPalette.ColorRole.Window, QPalette.ColorRole.Base):
                paleta.setColor(rol, QColor("#f5f6f7"))
            zona.setPalette(paleta)
            zona.setBackgroundRole(QPalette.ColorRole.Window)
            zona.setAutoFillBackground(True)


class MenuLateral(QObject):
    """Cajón superpuesto que deja toda la página disponible al plegarse."""
    def __init__(self, lateral, boton, cabecera):
        padre = lateral.parentWidget()
        super().__init__(padre)
        self.padre = padre
        padre.layout().removeWidget(lateral)
        self.panel = QFrame(padre)
        self.panel.setObjectName("cajonAtenea")
        self.panel.setStyleSheet("QFrame#cajonAtenea{background:#172c43;border-radius:8px;}")
        self.ancho = lateral.width() + 28
        self.panel.setFixedWidth(self.ancho)
        self.panel.move(-self.ancho, 0)
        columna = QVBoxLayout(self.panel)
        columna.setContentsMargins(8, 8, 8, 8)
        self.boton = boton
        self.cabecera = cabecera.layout()
        self.columna = columna
        boton.setFixedSize(44, 36)
        boton.setStyleSheet("QPushButton{background:#28455a;color:white;border-radius:6px;padding:0;font-size:19px;}")
        self.scroll = QScrollArea()
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll.setWidget(lateral)
        columna.addWidget(self.scroll, 1)
        self.panel.hide()
        self.abierto = False
        self.animacion = QVariantAnimation(self)
        self.animacion.setDuration(180)
        self.animacion.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.animacion.valueChanged.connect(lambda x: self.panel.move(int(x), 0))
        self.animacion.finished.connect(self.terminar)
        self.colocar_boton(False)
        boton.clicked.connect(self.alternar)
        for opcion in lateral.findChildren(QPushButton):
            opcion.clicked.connect(self.cerrar)
        padre.installEventFilter(self)
        self.escape = QShortcut(QKeySequence("Esc"), self.panel)
        self.escape.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
        self.escape.activated.connect(self.cerrar)

    def colocar_boton(self, dentro):
        destino = self.columna if dentro else self.cabecera
        destino.insertWidget(0, self.boton, 0, Qt.AlignmentFlag.AlignLeft)
        nombre = "Cerrar menú" if dentro else "Abrir menú"
        self.boton.setText("‹" if dentro else "☰")
        self.boton.setAccessibleName(nombre)
        self.boton.setToolTip(nombre)
        self.boton.show()

    def cerrar(self):
        if self.abierto:
            self.alternar()

    def alternar(self):
        self.animacion.stop()
        self.abierto = not self.abierto
        if self.abierto:
            self.panel.setFixedHeight(self.padre.height())
            self.panel.show()
            self.panel.raise_()
            self.colocar_boton(True)
            self.boton.setFocus()
        self.animacion.setStartValue(self.panel.x())
        self.animacion.setEndValue(0 if self.abierto else -self.ancho)
        self.animacion.start()

    def terminar(self):
        if not self.abierto:
            self.colocar_boton(False)
            self.panel.hide()
            self.boton.setFocus()

    def eventFilter(self, objeto, evento):
        if objeto is self.padre and evento.type() == QEvent.Type.Resize:
            self.panel.setFixedHeight(self.padre.height())
        return False


class MarcoAtenea(QObject):
    def __init__(self, ventana, zona, layout, ampliable=True):
        super().__init__(ventana)
        self.ventana = ventana
        self.ampliable = ampliable
        self.origen = None
        self.maximo = None
        self.grip = None
        zona.installEventFilter(self)
        for hijo in zona.findChildren(QWidget):
            if not isinstance(hijo, QAbstractButton):
                hijo.installEventFilter(self)
        for simbolo, nombre, accion in (("−", "Minimizar", ventana.showMinimized),
                                        ("□", "Maximizar", self.alternar),
                                        ("×", "Cerrar", ventana.close)):
            if nombre == "Maximizar" and not ampliable:
                continue
            b = QPushButton(simbolo)
            b.setFixedSize(30, 28)
            b.setToolTip(nombre)
            b.setAccessibleName(nombre)
            b.setStyleSheet("QPushButton{background:#243d54;color:white;border:0;border-radius:4px;"
                            "padding:0;font-size:17px;} QPushButton:hover{background:#486079;}")
            b.clicked.connect(accion)
            layout.addWidget(b)
            if nombre == "Maximizar":
                self.maximo = b
        if ampliable:
            self.grip = QSizeGrip(ventana)
            self.grip.setFixedSize(14,14)
            ventana.installEventFilter(self)

    def alternar(self):
        if self.ventana.isMaximized():
            self.ventana.showNormal()
        else:
            self.ventana.showMaximized()

    def eventFilter(self, objeto, evento):
        tipo = evento.type()
        if objeto is self.ventana:
            if self.grip and tipo in (QEvent.Type.Resize, QEvent.Type.Show, QEvent.Type.WindowStateChange):
                v = self.ventana
                self.grip.move(v.width()-14, v.height()-14)
                self.grip.setVisible(not v.isMaximized())
                self.grip.raise_()
                nombre = "Restaurar" if v.isMaximized() else "Maximizar"
                self.maximo.setToolTip(nombre)
                self.maximo.setAccessibleName(nombre)
                self.maximo.setText("❐" if v.isMaximized() else "□")
            return False
        if tipo == QEvent.Type.MouseButtonDblClick and evento.button() == Qt.MouseButton.LeftButton:
            if self.ampliable:
                self.alternar()
            return True
        if tipo == QEvent.Type.MouseButtonPress and evento.button() == Qt.MouseButton.LeftButton:
            handle = self.ventana.windowHandle()
            self.origen = None
            if handle and handle.startSystemMove():
                return True
            self.origen = evento.globalPosition().toPoint() - self.ventana.pos()
            return True
        if tipo == QEvent.Type.MouseMove and self.origen is not None and evento.buttons() & Qt.MouseButton.LeftButton:
            self.ventana.move(evento.globalPosition().toPoint() - self.origen)
            return True
        if tipo == QEvent.Type.MouseButtonRelease:
            self.origen = None
        return False
