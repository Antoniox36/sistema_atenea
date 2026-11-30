import sys
from pathlib import Path
from typing import Mapping

from ui.mensajes import Mensajes
from ui.recursos import Recursos
from ui.calendario import Calendario
from ui.inicio import Inicio

from PySide6.QtCore import QEvent, QPoint, Qt, Signal
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QStackedWidget,
    QTableWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)


from ui.lista_asistencia import ListaAsistencia
from ui.selector_pupilos import SelectorPupilos


class _SpinBoxCiclo(QSpinBox):
    returnPressed = Signal()

    def keyPressEvent(self, event) -> None:
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.returnPressed.emit()
            return
        super().keyPressEvent(event)


class VentanaPartenon(QMainWindow):
    def __init__(self, usuario: Mapping[str, object] | None = None) -> None:
        super().__init__()
        self.setWindowTitle("Atenea | El Partenón")
        self.setMinimumSize(1080, 720)
        self.resize(1380, 900)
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
        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(20, 24, 20, 22)
        sidebar_layout.setSpacing(10)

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
        caption = QLabel("SISTEMA ACADÉMICO")
        caption.setObjectName("sidebarCaption")
        nav_heading = QLabel("GESTIÓN")
        nav_heading.setObjectName("navHeading")
        sidebar_layout.addWidget(self.lbl_logo, alignment=Qt.AlignmentFlag.AlignLeft)
        sidebar_layout.addWidget(brand)
        sidebar_layout.addWidget(caption)
        sidebar_layout.addSpacing(24)
        sidebar_layout.addWidget(nav_heading)

        self.btn_nav_calendario = self._crear_boton_navegacion("Calendario", 5)
        self.btn_nav_recursos = self._crear_boton_navegacion("Recursos", 6)
        self.btn_nav_mensajes = self._crear_boton_navegacion("Mensajes", 7)
        self.btn_nav_inicio = self._crear_boton_navegacion("Inicio", 0)
        self.btn_nav_pupilos = self._crear_boton_navegacion("Pupilos y grupos", 1)
        self.btn_nav_desafios = self._crear_boton_navegacion("Desafíos y Buzones", 2)
        self.btn_nav_asistencia = self._crear_boton_navegacion("Asistencia", 3)
        self.btn_nav_edictos = self._crear_boton_navegacion("Edictos", 4)
        for button in (
            self.btn_nav_inicio,
            self.btn_nav_calendario,
            self.btn_nav_recursos,
            self.btn_nav_mensajes,
            self.btn_nav_pupilos,
            self.btn_nav_desafios,
            self.btn_nav_asistencia,
            self.btn_nav_edictos,
        ):
            sidebar_layout.addWidget(button)
        sidebar_layout.addStretch()

        footer = QLabel("Módulo Tutor")
        footer.setObjectName("sidebarFooter")
        sidebar_layout.addWidget(footer)
        app_layout.addWidget(self.sidebar)
        self.sidebar.hide()

    def _crear_boton_navegacion(self, texto: str, pagina: int) -> QPushButton:
        button = QPushButton(texto)
        button.setObjectName("navButton")
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setCheckable(True)
        button.clicked.connect(
            lambda checked=False, index=pagina: self.mostrar_pagina(index)
        )
        return button

    def _crear_contenido(
        self,
        app_layout: QHBoxLayout,
        usuario: Mapping[str, object] | None,
    ) -> None:
        content = QWidget()
        content.setObjectName("contentArea")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(28, 22, 28, 26)
        content_layout.setSpacing(16)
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
        subtitle = QLabel("Administración académica")
        subtitle.setObjectName("pageSubtitle")
        title_layout.addWidget(self.page_title)
        title_layout.addWidget(subtitle)

        self.lbl_usuario_activo = QLabel(self._texto_usuario(usuario, "Tutor"))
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
        self.btn_max = QPushButton("□")
        self.btn_max.setObjectName("windowButton")
        self.btn_max.clicked.connect(self.toggle_maximize)
        for button in (self.btn_minimizar, self.btn_max, self.btn_cerrar):
            button.setFixedSize(30, 30)
            button.setCursor(Qt.CursorShape.PointingHandCursor)

        # Compatibilidad con los nombres de controles previos.
        self.btn_min = self.btn_minimizar
        topbar_layout.addWidget(self.btn_toggle)
        topbar_layout.addWidget(title_container, 1)
        topbar_layout.addWidget(self.lbl_usuario_activo)
        topbar_layout.addWidget(self.btn_cerrar_sesion)
        topbar_layout.addWidget(self.btn_minimizar)
        topbar_layout.addWidget(self.btn_max)
        topbar_layout.addWidget(self.btn_cerrar)
        content_layout.addWidget(self.topbar)

        self.stacked_paginas = QStackedWidget()
        self.stacked_paginas.setObjectName("stackedPages")
        self.inicio = Inicio(tutor=True)
        self.stacked_paginas.addWidget(self.inicio)
        for page in (
            self._crear_pagina_pupilos(),
            self._crear_pagina_desafios(),
            self._crear_pagina_asistencia(),
            self._crear_pagina_edictos(),
        ):
            self.stacked_paginas.addWidget(page)
        self.calendario = Calendario(tutor=True)
        self.pagina_calendario = self._envolver_pagina(self.calendario)
        self.stacked_paginas.addWidget(self.pagina_calendario)
        self.recursos = Recursos(tutor=True)
        self.pagina_recursos = self._envolver_pagina(self.recursos)
        self.stacked_paginas.addWidget(self.pagina_recursos)
        self.mensajes = Mensajes()
        self.pagina_mensajes = self._envolver_pagina(self.mensajes)
        self.stacked_paginas.addWidget(self.pagina_mensajes)
        content_layout.addWidget(self.stacked_paginas, 1)
        self._actualizar_navegacion(0)

    @staticmethod
    def _texto_usuario(
        usuario: Mapping[str, object] | None,
        rol: str,
    ) -> str:
        if usuario is None:
            from security.sesion_activa import obtener_sesion

            usuario = obtener_sesion()
        if not usuario:
            return rol
        nombre = str(usuario.get("nombre") or usuario.get("username") or rol)
        detalle = str(usuario.get("detalle") or "").strip()
        return f"{nombre} · {detalle}" if detalle else nombre

    def _crear_pagina_pupilos(self) -> QWidget:
        page = self._pagina_desplazable()
        layout = page.layout()
        assert isinstance(layout, QVBoxLayout)
        layout.addWidget(self._encabezado_pagina("Pupilos y grupos", "Gestione perfiles y espacios de aprendizaje."))

        forms = QWidget()
        forms_layout = QGridLayout(forms)
        forms_layout.setContentsMargins(0, 0, 0, 0)
        forms_layout.setHorizontalSpacing(14)
        forms_layout.setVerticalSpacing(14)

        pupilo_card, pupilo_layout = self._tarjeta("Registrar pupilo", "Información del perfil académico.")
        self.input_carnet = QLineEdit()
        self.input_carnet.setPlaceholderText("Ej. 20240001")
        self.input_nombre_pupilo = QLineEdit()
        self.input_nombre_pupilo.setPlaceholderText("Nombre completo")
        self.input_carrera = QLineEdit()
        self.input_carrera.setPlaceholderText("Carrera")
        self.spin_ciclo = _SpinBoxCiclo()
        self.spin_ciclo.setRange(1, 10)
        self.spin_ciclo.setValue(1)
        self.input_correo_pupilo = QLineEdit()
        self.input_correo_pupilo.setPlaceholderText("correo@institucion.edu")
        for label, field in (
            ("Carnet", self.input_carnet),
            ("Nombre", self.input_nombre_pupilo),
            ("Carrera", self.input_carrera),
            ("Ciclo", self.spin_ciclo),
            ("Correo", self.input_correo_pupilo),
        ):
            self._agregar_campo(pupilo_layout, label, field)
        self.btn_registrar_pupilo = self._boton_primario("Registrar pupilo")
        pupilo_layout.addWidget(self.btn_registrar_pupilo)

        agora_card, agora_layout = self._tarjeta("Crear grupo de refuerzo", "Indique qué van a practicar y qué nivel se espera.")
        self.input_nombre_agora = QLineEdit()
        self.input_nombre_agora.setPlaceholderText("Nombre del grupo")
        self.combo_materia = QComboBox()
        self.combo_materia.setEditable(True)
        self.combo_materia.setPlaceholderText("Seleccione o escriba una materia")
        self.input_tema = QLineEdit()
        self.input_tema.setMaxLength(160)
        self.input_tema.setPlaceholderText("Ej. Sistemas de ecuaciones")
        self.input_nivel = QLineEdit()
        self.input_nivel.setMaxLength(60)
        self.input_nivel.setPlaceholderText("Ej. Introducción al álgebra")
        self.input_horario = QLineEdit()
        self.input_horario.setPlaceholderText("Ej. Lunes 10:00–12:00")
        self.spin_cupo = QSpinBox()
        self.spin_cupo.setRange(1, 500)
        self.spin_cupo.setValue(30)
        for label, field in (
            ("Nombre", self.input_nombre_agora),
            ("Materia", self.combo_materia),
            ("Tema", self.input_tema),
            ("Nivel esperado", self.input_nivel),
            ("Horario", self.input_horario),
            ("Cupo máximo", self.spin_cupo),
        ):
            self._agregar_campo(agora_layout, label, field)
        self.btn_crear_agora = self._boton_primario("Crear grupo de refuerzo")
        agora_layout.addWidget(self.btn_crear_agora)

        forms_layout.addWidget(pupilo_card, 0, 0)
        forms_layout.addWidget(agora_card, 0, 1)
        forms_layout.setColumnStretch(0, 1)
        forms_layout.setColumnStretch(1, 1)
        layout.addWidget(forms)

        enrollment, enrollment_layout = self._tarjeta("Inscripción", "Elija un grupo y marque los pupilos de cualquier carrera.")
        row = QHBoxLayout()
        self.combo_agora_inscripcion = QComboBox()
        self.combo_agora_inscripcion.setPlaceholderText("Seleccione un grupo")
        self.selector_pupilos = SelectorPupilos()
        self.btn_inscribir_pupilo = self._boton_primario("Inscribir selección")
        row.addWidget(self.combo_agora_inscripcion, 1)
        enrollment_layout.addLayout(row)
        enrollment_layout.addWidget(self.selector_pupilos)
        enrollment_layout.addWidget(self.btn_inscribir_pupilo)
        layout.addWidget(enrollment)

        table_card, table_layout = self._tarjeta("Pupilos registrados", "Listado de perfiles académicos.")
        self.tabla_pupilos = self._crear_tabla(
            ["ID", "Carnet", "Nombre", "Carrera", "Ciclo", "Correo"]
        )
        table_layout.addWidget(self.tabla_pupilos)
        layout.addWidget(table_card)

        # Alias de compatibilidad para el controlador existente del Laboratorio 1.
        self.carnet = self.input_carnet
        self.nombre = self.input_nombre_pupilo
        self.carrera = self.input_carrera
        self.ciclo = self.spin_ciclo
        self.boton_registrar = self.btn_registrar_pupilo
        return self._envolver_pagina(page)

    def _crear_pagina_desafios(self) -> QWidget:
        page = self._pagina_desplazable()
        layout = page.layout()
        assert isinstance(layout, QVBoxLayout)
        layout.addWidget(self._encabezado_pagina("Desafíos y Buzones", "Publique actividades y revise las entregas."))

        form_card, form_layout = self._tarjeta("Crear desafío", "Configure los detalles y la fecha límite.")
        self.combo_agora_desafio = QComboBox()
        self.combo_agora_desafio.setPlaceholderText("Seleccione un grupo")
        self.input_titulo_desafio = QLineEdit()
        self.input_titulo_desafio.setPlaceholderText("Título del desafío")
        self.txt_descripcion_desafio = QTextEdit()
        self.txt_descripcion_desafio.setPlaceholderText("Descripción e instrucciones")
        self.txt_descripcion_desafio.setMinimumHeight(78)
        self.input_fecha_limite = QLineEdit()
        self.input_fecha_limite.setPlaceholderText("YYYY-MM-DD HH:MM:SS")
        self.chk_buzon_abierto = QCheckBox("Buzón abierto")
        self.chk_buzon_abierto.setChecked(True)
        form_fields = QGridLayout()
        self._agregar_campo_grid(form_fields, "Grupo", self.combo_agora_desafio, 0, 0)
        self._agregar_campo_grid(form_fields, "Título", self.input_titulo_desafio, 0, 1)
        self._agregar_campo_grid(form_fields, "Descripción", self.txt_descripcion_desafio, 1, 0)
        self._agregar_campo_grid(form_fields, "Fecha límite", self.input_fecha_limite, 1, 1)
        form_layout.addLayout(form_fields)
        actions = QHBoxLayout()
        actions.addWidget(self.chk_buzon_abierto)
        actions.addStretch()
        self.btn_crear_desafio = self._boton_primario("Crear desafío")
        actions.addWidget(self.btn_crear_desafio)
        form_layout.addLayout(actions)
        layout.addWidget(form_card)

        control_card, control_layout = self._tarjeta("Control del buzón", "Abra, cierre o consulte las entregas recibidas.")
        controls = QHBoxLayout()
        self.btn_abrir_buzon = self._boton_secundario("Abrir buzón")
        self.btn_cerrar_buzon = self._boton_secundario("Cerrar buzón")
        self.btn_ver_entregas = self._boton_primario("Ver entregas")
        controls.addWidget(self.btn_abrir_buzon)
        controls.addWidget(self.btn_cerrar_buzon)
        controls.addStretch()
        controls.addWidget(self.btn_ver_entregas)
        control_layout.addLayout(controls)
        layout.addWidget(control_card)

        challenges, challenges_layout = self._tarjeta("Desafíos", "Estado y fecha límite de cada actividad.")
        self.tabla_desafios = self._crear_tabla(
            ["ID", "Grupo", "Título", "Fecha Límite", "Buzón"]
        )
        challenges_layout.addWidget(self.tabla_desafios)
        layout.addWidget(challenges)

        deliveries, deliveries_layout = self._tarjeta("Entregas", "Respuestas recibidas de los pupilos.")
        self.tabla_entregas = self._crear_tabla(
            ["Carnet", "Pupilo", "Carrera", "Contenido", "Enlace", "Fecha Entrega"]
        )
        deliveries_layout.addWidget(self.tabla_entregas)
        layout.addWidget(deliveries)
        return self._envolver_pagina(page)

    def _crear_pagina_asistencia(self) -> QWidget:
        page = self._pagina_desplazable()
        layout = page.layout()
        assert isinstance(layout, QVBoxLayout)
        layout.addWidget(self._encabezado_pagina("Asistencia", "Registre la participación de cada pupilo."))

        form_card, form_layout = self._tarjeta("Asistencia de hoy", "Marca a quienes asistieron. Confirma la lista para guardar.")
        self.combo_agora_asistencia = QComboBox()
        form_layout.addWidget(self.combo_agora_asistencia)
        self.fecha_asistencia = QLabel()
        self.fecha_asistencia.setObjectName("fieldLabel")
        form_layout.addWidget(self.fecha_asistencia)
        self.lista_asistencia = ListaAsistencia()
        form_layout.addWidget(self.lista_asistencia)
        acciones = QHBoxLayout()
        self.btn_actualizar_asistencia = self._boton_secundario("Actualizar lista")
        self.btn_registrar_asistencia = self._boton_primario("Confirmar asistencia")
        acciones.addWidget(self.btn_actualizar_asistencia)
        acciones.addWidget(self.btn_registrar_asistencia)
        form_layout.addLayout(acciones)
        layout.addWidget(form_card)

        table_card, table_layout = self._tarjeta("Registro de asistencia", "Historial de sesiones.")
        self.tabla_asistencias = self._crear_tabla(
            ["Fecha", "Carnet", "Pupilo", "Carrera", "Estado", "Observación"]
        )
        table_layout.addWidget(self.tabla_asistencias)
        layout.addWidget(table_card)
        return self._envolver_pagina(page)

    def _crear_pagina_edictos(self) -> QWidget:
        page = self._pagina_desplazable()
        layout = page.layout()
        assert isinstance(layout, QVBoxLayout)
        layout.addWidget(self._encabezado_pagina("Edictos", "Publique comunicados para los pupilos."))

        form_card, form_layout = self._tarjeta("Publicar comunicado", "El mensaje estará disponible para los pupilos del grupo.")
        self.combo_agora_edicto = QComboBox()
        self.combo_agora_edicto.setPlaceholderText("Seleccione un grupo")
        self.input_titulo_edicto = QLineEdit()
        self.input_titulo_edicto.setPlaceholderText("Título del comunicado")
        self.txt_mensaje_edicto = QTextEdit()
        self.txt_mensaje_edicto.setPlaceholderText("Escriba el mensaje")
        self.txt_mensaje_edicto.setMinimumHeight(110)
        self._agregar_campo(form_layout, "Grupo", self.combo_agora_edicto)
        self._agregar_campo(form_layout, "Título", self.input_titulo_edicto)
        self._agregar_campo(form_layout, "Mensaje", self.txt_mensaje_edicto)
        self.btn_publicar_edicto = self._boton_primario("Publicar edicto")
        form_layout.addWidget(self.btn_publicar_edicto, alignment=Qt.AlignmentFlag.AlignRight)
        layout.addWidget(form_card)

        table_card, table_layout = self._tarjeta("Comunicados publicados", "Edictos visibles para el grupo.")
        self.tabla_edictos = self._crear_tabla(["Fecha", "Grupo", "Tutor", "Título", "Mensaje"])
        table_layout.addWidget(self.tabla_edictos)
        layout.addWidget(table_card)
        return self._envolver_pagina(page)

    @staticmethod
    def _pagina_desplazable() -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(2, 2, 2, 2)
        layout.setSpacing(14)
        return page

    @staticmethod
    def _envolver_pagina(page: QWidget) -> QScrollArea:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setWidget(page)
        return scroll

    @staticmethod
    def _encabezado_pagina(titulo: str, descripcion: str) -> QWidget:
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 2)
        layout.setSpacing(3)
        title = QLabel(titulo)
        title.setObjectName("sectionHeading")
        description = QLabel(descripcion)
        description.setObjectName("sectionDescription")
        layout.addWidget(title)
        layout.addWidget(description)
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
    def _agregar_campo(layout: QVBoxLayout, etiqueta: str, campo: QWidget) -> None:
        label = QLabel(etiqueta)
        label.setObjectName("fieldLabel")
        layout.addWidget(label)
        layout.addWidget(campo)

    @classmethod
    def _agregar_campo_grid(
        cls,
        layout: QGridLayout,
        etiqueta: str,
        campo: QWidget,
        fila: int,
        columna: int,
        colspan: int = 1,
    ) -> None:
        container = QWidget()
        field_layout = QVBoxLayout(container)
        field_layout.setContentsMargins(0, 0, 0, 0)
        field_layout.setSpacing(5)
        cls._agregar_campo(field_layout, etiqueta, campo)
        layout.addWidget(container, fila, columna, 1, colspan)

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
        table.setMinimumHeight(180)
        return table

    @staticmethod
    def _boton_primario(texto: str) -> QPushButton:
        button = QPushButton(texto)
        button.setObjectName("primaryButton")
        button.setMinimumHeight(38)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        return button

    @staticmethod
    def _boton_secundario(texto: str) -> QPushButton:
        button = QPushButton(texto)
        button.setObjectName("secondaryButton")
        button.setMinimumHeight(36)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        return button

    def mostrar_pagina(self, index: int) -> None:
        if not 0 <= index < self.stacked_paginas.count():
            return
        self.stacked_paginas.setCurrentIndex(index)
        titles = ["Inicio", "Pupilos y grupos", "Desafíos y Buzones", "Asistencia", "Edictos", "Calendario", "Recursos", "Mensajes"]
        self.page_title.setText(titles[index])
        self._actualizar_navegacion(index)

    def _actualizar_navegacion(self, index: int) -> None:
        navigation = (
            self.btn_nav_inicio,
            self.btn_nav_pupilos,
            self.btn_nav_desafios,
            self.btn_nav_asistencia,
            self.btn_nav_edictos,
            self.btn_nav_calendario,
            self.btn_nav_recursos,
            self.btn_nav_mensajes,
        )
        for page_index, button in enumerate(navigation):
            button.setChecked(page_index == index)

    def toggle_sidebar(self) -> None:
        self.sidebar.setVisible(not self.sidebar.isVisible())

    def toggle_maximize(self) -> None:
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()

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
            QFrame#appContainer {
                background: #F5F7FA; border: 1px solid #DCE2E9; border-radius: 12px;
            }
            QWidget#contentArea { background: #F5F7FA; }
            QFrame#sidebar {
                background: #14243A; border-top-left-radius: 12px;
                border-bottom-left-radius: 12px;
            }
            QLabel#sidebarLogo {
                background: #1D334D; border-radius: 28px; color: white;
                font: bold 24px Georgia;
            }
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
            QLineEdit, QComboBox, QSpinBox, QTextEdit {
                background: #FBFCFD; border: 1px solid #D8DEE6; border-radius: 5px;
                color: #202B3A; font-size: 11px; min-height: 20px; padding: 6px 8px;
                selection-background-color: #52657A;
            }
            QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QTextEdit:focus { border-color: #76899E; }
            QCheckBox { color: #354255; font-size: 11px; spacing: 7px; }
            QPushButton#toggleButton, QPushButton#primaryButton {
                background: #D7B45A; color: #17263A; border: none; border-radius: 5px;
                font-size: 11px; font-weight: 700; padding: 7px 12px;
            }
            QPushButton#toggleButton { background: #1D334D; color: white; }
            QPushButton#primaryButton:hover { background: #E1C574; }
            QPushButton#secondaryButton {
                background: #EEF2F6; color: #263447; border: 1px solid #D8DEE6;
                border-radius: 5px; font-size: 11px; font-weight: 600; padding: 7px 12px;
            }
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
                background: white; alternate-background-color: #F5F7FA;
                border: 1px solid #E1E6EC; border-radius: 5px; color: #263447;
                font-size: 10px; selection-background-color: #E5EBF1; selection-color: #17263A;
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
    window = VentanaPartenon()
    window.centrar_en_pantalla()
    window.show()
    sys.exit(app.exec())
