import sys
from pathlib import Path
from typing import Mapping

from ui.mensajes import Mensajes
from ui.recursos import Recursos
from ui.calendario import Calendario
from ui.inicio import Inicio

from PySide6.QtCore import QEvent, QPoint, Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QTableWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)


class VentanaAgoraPupilo(QMainWindow):
    def __init__(self, usuario: Mapping[str, object] | None = None) -> None:
        super().__init__()
        self.setWindowTitle("Atenea | Ágora del Pupilo")
        self.setMinimumSize(980, 680)
        self.resize(1280, 820)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Window)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self._drag_position = QPoint()
        self._ventana_login = None
        self._controlador_login = None

        logo_path = Path(__file__).parent / "assets" / "atenea.png"
        if logo_path.is_file():
            self.setWindowIcon(QIcon(str(logo_path)))

        central = QWidget()
        central.setObjectName("mainWindow")
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(0)

        self.app_container = QFrame()
        self.app_container.setObjectName("appContainer")
        app_layout = QHBoxLayout(self.app_container)
        app_layout.setContentsMargins(0, 0, 0, 0)
        app_layout.setSpacing(0)
        root.addWidget(self.app_container)

        self._crear_barra_lateral(app_layout)
        self._crear_contenido(app_layout, usuario)
        self._aplicar_estilos()
        self.centrar_en_pantalla()

    def _crear_barra_lateral(self, app_layout: QHBoxLayout) -> None:
        self.sidebar = QFrame()
        self.sidebar.setObjectName("sidebar")
        self.sidebar.setFixedWidth(238)
        layout = QVBoxLayout(self.sidebar)
        layout.setContentsMargins(20, 24, 20, 22)
        layout.setSpacing(10)

        logo_path = Path(__file__).parent / "assets" / "atenea.png"
        self.lbl_logo = QLabel()
        self.lbl_logo.setObjectName("sidebarLogo")
        self.lbl_logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_logo.setFixedSize(56, 56)
        if logo_path.is_file():
            self.lbl_logo.setPixmap(QIcon(str(logo_path)).pixmap(48, 48))
        else:
            self.lbl_logo.setText("A")
        brand = QLabel("ATENEA")
        brand.setObjectName("sidebarBrand")
        caption = QLabel("ESPACIO ACADÉMICO")
        caption.setObjectName("sidebarCaption")
        nav_heading = QLabel("MI ÁGORA")
        nav_heading.setObjectName("navHeading")
        layout.addWidget(self.lbl_logo, alignment=Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(brand)
        layout.addWidget(caption)
        layout.addSpacing(24)
        layout.addWidget(nav_heading)

        self.btn_nav_calendario = self._boton_navegacion("Calendario", 4)
        self.btn_nav_recursos = self._boton_navegacion("Recursos", 5)
        self.btn_nav_mensajes = self._boton_navegacion("Mensajes", 6)
        self.btn_nav_inicio = self._boton_navegacion("Inicio", 0)
        self.btn_nav_mis_desafios = self._boton_navegacion("Mis desafíos", 1)
        self.btn_nav_mis_edictos = self._boton_navegacion("Edictos del Ágora", 2)
        self.btn_nav_companeros = self._boton_navegacion("Compañeros", 3)
        for button in (
            self.btn_nav_inicio,
            self.btn_nav_calendario,
            self.btn_nav_recursos,
            self.btn_nav_mensajes,
            self.btn_nav_mis_desafios,
            self.btn_nav_mis_edictos,
            self.btn_nav_companeros,
        ):
            layout.addWidget(button)
        layout.addStretch()
        footer = QLabel("Módulo Pupilo")
        footer.setObjectName("sidebarFooter")
        layout.addWidget(footer)

        app_layout.addWidget(self.sidebar)
        self.sidebar.hide()

    def _boton_navegacion(self, texto: str, index: int) -> QPushButton:
        button = QPushButton(texto)
        button.setObjectName("navButton")
        button.setCheckable(True)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.clicked.connect(
            lambda checked=False, page=index: self.mostrar_pagina(page)
        )
        return button

    def _crear_contenido(
        self,
        app_layout: QHBoxLayout,
        usuario: Mapping[str, object] | None,
    ) -> None:
        content = QWidget()
        content.setObjectName("contentArea")
        layout = QVBoxLayout(content)
        layout.setContentsMargins(28, 22, 28, 26)
        layout.setSpacing(16)
        app_layout.addWidget(content, 1)

        self.topbar = QFrame()
        self.topbar.setObjectName("topbar")
        self.topbar.installEventFilter(self)
        topbar_layout = QHBoxLayout(self.topbar)
        topbar_layout.setContentsMargins(14, 10, 14, 10)
        topbar_layout.setSpacing(10)

        self.btn_toggle = QPushButton("≡  Menú")
        self.btn_toggle.setObjectName("toggleButton")
        self.btn_toggle.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_toggle.clicked.connect(self.toggle_sidebar)
        title_container = QWidget()
        title_layout = QVBoxLayout(title_container)
        title_layout.setContentsMargins(0, 0, 0, 0)
        title_layout.setSpacing(1)
        self.page_title = QLabel("Inicio")
        self.page_title.setObjectName("pageTitle")
        subtitle = QLabel("Tu espacio de aprendizaje")
        subtitle.setObjectName("pageSubtitle")
        title_layout.addWidget(self.page_title)
        title_layout.addWidget(subtitle)

        self.lbl_usuario_activo = QLabel(self._texto_usuario(usuario))
        self.lbl_usuario_activo.setObjectName("activeUser")
        self.lbl_usuario_activo.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        )
        self.lbl_usuario_activo.setMinimumWidth(140)

        self.btn_cerrar_sesion = QPushButton("Cerrar sesión")
        self.btn_cerrar_sesion.setObjectName("logoutButton")
        self.btn_cerrar_sesion.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_cerrar_sesion.clicked.connect(self._volver_al_login)
        self.btn_minimizar = QPushButton("─")
        self.btn_minimizar.setObjectName("windowButton")
        self.btn_minimizar.clicked.connect(self.showMinimized)
        self.btn_cerrar = QPushButton("×")
        self.btn_cerrar.setObjectName("closeButton")
        self.btn_cerrar.clicked.connect(self.close)
        for button in (self.btn_minimizar, self.btn_cerrar):
            button.setFixedSize(30, 30)
            button.setCursor(Qt.CursorShape.PointingHandCursor)

        topbar_layout.addWidget(self.btn_toggle)
        topbar_layout.addWidget(title_container, 1)
        topbar_layout.addWidget(self.lbl_usuario_activo)
        topbar_layout.addWidget(self.btn_cerrar_sesion)
        topbar_layout.addWidget(self.btn_minimizar)
        topbar_layout.addWidget(self.btn_cerrar)
        layout.addWidget(self.topbar)

        self.stacked_paginas = QStackedWidget()
        self.stacked_paginas.setObjectName("stackedPages")
        self.inicio = Inicio(tutor=False)
        self.stacked_paginas.addWidget(self.inicio)
        self.stacked_paginas.addWidget(self._crear_pagina_desafios())
        self.stacked_paginas.addWidget(self._crear_pagina_edictos())
        self.stacked_paginas.addWidget(self._crear_pagina_companeros())
        self.calendario = Calendario(tutor=False)
        self.pagina_calendario = self._envolver_pagina(self.calendario)
        self.stacked_paginas.addWidget(self.pagina_calendario)
        self.recursos = Recursos(tutor=False)
        self.pagina_recursos = self._envolver_pagina(self.recursos)
        self.stacked_paginas.addWidget(self.pagina_recursos)
        self.mensajes = Mensajes()
        self.pagina_mensajes = self._envolver_pagina(self.mensajes)
        self.stacked_paginas.addWidget(self.pagina_mensajes)
        layout.addWidget(self.stacked_paginas, 1)
        self._actualizar_navegacion(0)

    @staticmethod
    def _texto_usuario(usuario: Mapping[str, object] | None) -> str:
        if usuario is None:
            from security.sesion_activa import obtener_sesion

            usuario = obtener_sesion()
        if not usuario:
            return "Pupilo"
        nombre = str(usuario.get("nombre") or usuario.get("username") or "Pupilo")
        carnet = str(usuario.get("detalle") or "").strip()
        return f"{nombre} · {carnet}" if carnet else nombre

    def _crear_pagina_desafios(self) -> QScrollArea:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(2, 2, 2, 2)
        layout.setSpacing(14)
        layout.addWidget(
            self._encabezado(
                "Mis desafíos", "Consulta las actividades y entrega tus respuestas."
            )
        )

        table_card, table_layout = self._tarjeta(
            "Desafíos del Ágora",
            "Revisa la fecha límite, el estado del buzón y tu resultado.",
        )
        self.tabla_mis_desafios = self._crear_tabla(
            ["ID", "Ágora", "Materia", "Título", "Fecha Límite", "Buzón", "Entrega", "Nota"]
        )
        table_layout.addWidget(self.tabla_mis_desafios)
        layout.addWidget(table_card, 1)

        form_card, form_layout = self._tarjeta(
            "Enviar entrega",
            "Selecciona un desafío disponible y comparte tu respuesta.",
        )
        self.txt_contenido_entrega = QTextEdit()
        self.txt_contenido_entrega.setPlaceholderText(
            "Escribe aquí el contenido de tu entrega"
        )
        self.txt_contenido_entrega.setMinimumHeight(120)
        self.input_enlace_recurso = QLineEdit()
        self.input_enlace_recurso.setPlaceholderText("https:// (opcional)")
        form_layout.addWidget(self._etiqueta("Contenido"))
        form_layout.addWidget(self.txt_contenido_entrega)
        form_layout.addWidget(self._etiqueta("Enlace a recurso"))
        form_layout.addWidget(self.input_enlace_recurso)
        self.btn_enviar_entrega = self._boton_primario("Enviar entrega")
        form_layout.addWidget(
            self.btn_enviar_entrega, alignment=Qt.AlignmentFlag.AlignRight
        )
        layout.addWidget(form_card)
        return self._envolver_pagina(page)

    def _crear_pagina_edictos(self) -> QScrollArea:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(2, 2, 2, 2)
        layout.setSpacing(14)
        layout.addWidget(
            self._encabezado(
                "Edictos del Ágora",
                "Comunicados publicados por tus tutores.",
            )
        )
        table_card, table_layout = self._tarjeta(
            "Comunicados", "Esta sección es de solo lectura."
        )
        self.tabla_edictos_pupilo = self._crear_tabla(
            ["Fecha", "Ágora", "Tutor", "Título", "Mensaje"]
        )
        table_layout.addWidget(self.tabla_edictos_pupilo)
        layout.addWidget(table_card, 1)
        return self._envolver_pagina(page)

    def _crear_pagina_companeros(self) -> QScrollArea:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(2, 2, 2, 2)
        layout.setSpacing(14)
        layout.addWidget(
            self._encabezado(
                "Compañeros de Ágora",
                "Pupilos inscritos en tus mismos espacios.",
            )
        )
        table_card, table_layout = self._tarjeta(
            "Mis compañeros", "La lista es de solo lectura."
        )
        self.tabla_companeros = self._crear_tabla(
            ["Ágora", "Carnet", "Nombre", "Carrera", "Ciclo"]
        )
        table_layout.addWidget(self.tabla_companeros)
        layout.addWidget(table_card, 1)
        return self._envolver_pagina(page)

    @staticmethod
    def _envolver_pagina(page: QWidget) -> QScrollArea:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setWidget(page)
        return scroll

    @staticmethod
    def _encabezado(titulo: str, descripcion: str) -> QWidget:
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 2)
        layout.setSpacing(3)
        title = QLabel(titulo)
        title.setObjectName("sectionHeading")
        hint = QLabel(descripcion)
        hint.setObjectName("sectionDescription")
        layout.addWidget(title)
        layout.addWidget(hint)
        return container

    @staticmethod
    def _tarjeta(titulo: str, descripcion: str) -> tuple[QFrame, QVBoxLayout]:
        card = QFrame()
        card.setObjectName("surfaceCard")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 16, 18, 18)
        layout.setSpacing(9)
        title = QLabel(titulo)
        title.setObjectName("cardTitle")
        hint = QLabel(descripcion)
        hint.setObjectName("cardHint")
        hint.setWordWrap(True)
        layout.addWidget(title)
        layout.addWidget(hint)
        return card, layout

    @staticmethod
    def _etiqueta(texto: str) -> QLabel:
        label = QLabel(texto)
        label.setObjectName("fieldLabel")
        return label

    @staticmethod
    def _crear_tabla(encabezados: list[str]) -> QTableWidget:
        table = QTableWidget(0, len(encabezados))
        table.setObjectName("dataTable")
        table.setHorizontalHeaderLabels(encabezados)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        table.setAlternatingRowColors(True)
        table.verticalHeader().setVisible(False)
        table.setShowGrid(False)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.setMinimumHeight(220)
        return table

    @staticmethod
    def _boton_primario(texto: str) -> QPushButton:
        button = QPushButton(texto)
        button.setObjectName("primaryButton")
        button.setMinimumHeight(38)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        return button

    def mostrar_pagina(self, index: int) -> None:
        if not 0 <= index < self.stacked_paginas.count():
            return
        self.stacked_paginas.setCurrentIndex(index)
        titles = ["Inicio", "Mis desafíos", "Edictos del Ágora", "Compañeros de Ágora", "Calendario", "Recursos", "Mensajes"]
        self.page_title.setText(titles[index])
        self._actualizar_navegacion(index)

    def _actualizar_navegacion(self, index: int) -> None:
        buttons = (
            self.btn_nav_inicio,
            self.btn_nav_mis_desafios,
            self.btn_nav_mis_edictos,
            self.btn_nav_companeros,
            self.btn_nav_calendario,
            self.btn_nav_recursos,
            self.btn_nav_mensajes,
        )
        for page_index, button in enumerate(buttons):
            button.setChecked(page_index == index)

    def toggle_sidebar(self) -> None:
        self.sidebar.setVisible(not self.sidebar.isVisible())

    def _volver_al_login(self) -> None:
        from controllers.controlador_login import ControladorLogin
        from security.sesion_activa import cerrar_sesion
        from ui.ventana_login import VentanaLogin

        cerrar_sesion()
        self._ventana_login = VentanaLogin()
        self._controlador_login = ControladorLogin(self._ventana_login)
        self._ventana_login.show()
        self.close()

    def eventFilter(self, watched, event) -> bool:
        if watched is self.topbar:
            if (
                event.type() == QEvent.Type.MouseButtonPress
                and event.button() == Qt.MouseButton.LeftButton
            ):
                self._drag_position = (
                    event.globalPosition().toPoint() - self.frameGeometry().topLeft()
                )
                return True
            if (
                event.type() == QEvent.Type.MouseMove
                and event.buttons() & Qt.MouseButton.LeftButton
            ):
                self.move(event.globalPosition().toPoint() - self._drag_position)
                return True
        return super().eventFilter(watched, event)

    def centrar_en_pantalla(self) -> None:
        geometry = self.frameGeometry()
        geometry.moveCenter(self.screen().availableGeometry().center())
        self.move(geometry.topLeft())

    def _aplicar_estilos(self) -> None:
        self.setStyleSheet(
            """
            QWidget#mainWindow { background: transparent; }
            QFrame#appContainer { background: #F5F7FA; border: 1px solid #DCE2E9; border-radius: 12px; }
            QWidget#contentArea { background: #F5F7FA; }
            QFrame#sidebar {
                background: #14243A; border-top-left-radius: 12px;
                border-bottom-left-radius: 12px;
            }
            QLabel#sidebarLogo { background: #1D334D; border-radius: 28px; color: white; font: bold 24px Georgia; }
            QLabel#sidebarBrand { color: white; font-size: 17px; font-weight: 700; letter-spacing: 2px; }
            QLabel#sidebarCaption { color: #A2B4C8; font-size: 9px; font-weight: 600; letter-spacing: 1px; }
            QLabel#navHeading { color: #8395A7; font-size: 9px; font-weight: 700; letter-spacing: 1px; }
            QLabel#sidebarFooter { color: #8395A7; font-size: 10px; }
            QFrame#topbar { background: #14243A; border-radius: 8px; }
            QLabel#pageTitle { color: white; font-size: 16px; font-weight: 700; }
            QLabel#pageSubtitle { color: #AEC1D5; font-size: 10px; }
            QLabel#activeUser { color: #F5F7FA; font-size: 10px; font-weight: 600; }
            QLabel#sectionHeading { color: #18283E; font-size: 20px; font-weight: 700; }
            QLabel#sectionDescription, QLabel#cardHint { color: #778393; font-size: 11px; }
            QLabel#cardTitle { color: #1D2D42; font-size: 14px; font-weight: 700; }
            QLabel#fieldLabel { color: #354255; font-size: 10px; font-weight: 600; }
            QFrame#surfaceCard { background: white; border: 1px solid #E1E6EC; border-radius: 8px; }
            QLineEdit, QTextEdit {
                background: #FBFCFD; border: 1px solid #D8DEE6; border-radius: 5px;
                color: #202B3A; font-size: 11px; min-height: 20px; padding: 6px 8px;
            }
            QLineEdit:focus, QTextEdit:focus { border-color: #76899E; }
            QPushButton#toggleButton, QPushButton#primaryButton {
                background: #D7B45A; color: #17263A; border: none; border-radius: 5px;
                font-size: 11px; font-weight: 700; padding: 7px 12px;
            }
            QPushButton#toggleButton { background: #1D334D; color: white; }
            QPushButton#primaryButton:hover { background: #E1C574; }
            QPushButton#navButton {
                background: transparent; color: #D8E0E9; border: none; border-radius: 5px;
                text-align: left; padding: 10px 9px; font-size: 11px;
            }
            QPushButton#navButton:checked, QPushButton#navButton:hover { background: #1D334D; color: white; }
            QPushButton#logoutButton {
                background: #1D334D; color: white; border: 1px solid #40536A;
                border-radius: 5px; padding: 6px 9px; font-size: 10px;
            }
            QPushButton#windowButton, QPushButton#closeButton {
                background: transparent; border: none; color: #AEC1D5;
                border-radius: 4px; font-size: 15px; font-weight: 700;
            }
            QPushButton#closeButton { font-size: 19px; }
            QPushButton#windowButton:hover, QPushButton#closeButton:hover { background: #1D334D; color: white; }
            QTableWidget#dataTable {
                background: white; alternate-background-color: #F5F7FA; border: 1px solid #E1E6EC;
                border-radius: 5px; color: #263447; font-size: 10px;
                selection-background-color: #E5EBF1; selection-color: #17263A;
            }
            QHeaderView::section {
                background: #EEF2F6; border: none; border-bottom: 1px solid #DCE2E9;
                color: #455365; font-size: 10px; font-weight: 700; padding: 8px 5px;
            }
            QScrollArea { background: transparent; }
            QScrollArea QWidget { background: transparent; }
            """
        )


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = VentanaAgoraPupilo()
    window.show()
    sys.exit(app.exec())
