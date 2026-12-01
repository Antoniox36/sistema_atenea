from database.oraculo import consultar


class ControladorOraculo:
    def __init__(self, vista, pila, pagina):
        self.v = vista
        self.pila = pila
        self.pagina = pagina
        vista.actualizar.clicked.connect(self.cargar)
        vista.grupo.currentIndexChanged.connect(self.cargar)
        pila.currentChanged.connect(self.al_entrar)

    def al_entrar(self, indice):
        if self.pila.widget(indice) is self.pagina:
            self.cargar()

    def cargar(self):
        combo = self.v.grupo
        elegido = combo.currentData()
        try:
            grupos, estados, tareas, series = consultar(elegido)
        except ValueError as exc:
            self.v.galeria.cargar({}, "")
            self.v.estado.setText(str(exc))
            self.v.asistencia.hide()
            self.v.entregas.hide()
            return
        combo.blockSignals(True)
        combo.clear()
        combo.addItem("Todos los grupos activos", None)
        for grupo in grupos:
            combo.addItem(grupo["nombre_agora"], grupo["id_agora"])
        if elegido is not None:
            combo.setCurrentIndex(combo.findData(elegido))
        combo.blockSignals(False)
        self.v.estado.setText("Historial completo de los grupos seleccionados." if grupos else
                              "Todavía no hay grupos activos en esta vista.")
        self.v.asistencia.show()
        self.v.entregas.show()
        cantidades = [estados.get(e,0) for e in ("Presente","Tardanza","Ausente")]
        total = sum(cantidades)
        self.v.asistencia.mostrar(cantidades, f"{total} registros individuales confirmados." if total else
                                  "Todavía no hay asistencias confirmadas.")
        esperadas, recibidas = tareas["esperadas"], tareas["recibidas"]
        self.v.entregas.mostrar([recibidas,esperadas-recibidas],
                               f"{recibidas} de {esperadas} entregas. Incluye tareas abiertas y cerradas."
                               if esperadas else "No hay tareas con pupilos inscritos para este grupo o selección.")
        series["Asistencia"] = list(zip(("Presente", "Tardanza", "Ausente"), cantidades))
        series["Entregas"] = [("Recibidas", recibidas), ("Por entregar", esperadas - recibidas)]
        self.v.galeria.cargar(series, combo.currentText())
