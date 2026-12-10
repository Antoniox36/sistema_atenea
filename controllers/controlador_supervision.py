import unicodedata

from database import supervision


def normalizar(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto.casefold())
                   if not unicodedata.combining(c))


class ControladorSupervision:
    def __init__(self, ventana):
        self.v = ventana.supervision
        self.ventana = ventana
        self.grupos = {}
        self.v.actualizar.clicked.connect(self.cargar)
        self.v.buscar.textChanged.connect(self.filtrar)
        self.v.estado_grupo.currentIndexChanged.connect(self.filtrar)
        self.v.grupo.currentIndexChanged.connect(self.seleccionar)
        ventana.paginas.currentChanged.connect(self.al_entrar)

    def al_entrar(self, indice):
        if self.ventana.paginas.widget(indice) is self.v:
            self.cargar()

    def cargar(self):
        try:
            self.grupos = {g["id_agora"]: g for g in supervision.grupos()}
        except ValueError as error:
            self.grupos.clear()
            self.filtrar()
            self.v.resultado.setText(str(error))
            return
        self.filtrar()

    def filtrar(self):
        combo = self.v.grupo
        anterior = combo.currentData()
        estado = self.v.estado_grupo.currentData()
        palabras = normalizar(self.v.buscar.text()).split()
        combo.blockSignals(True)
        try:
            combo.clear()
            for ident, grupo in self.grupos.items():
                if estado is not None and grupo["activa"] != estado:
                    continue
                texto = " ".join(grupo[k] or "" for k in ("nombre_agora", "materia", "tema", "tutor"))
                if all(p in normalizar(texto) for p in palabras):
                    combo.addItem(f"{grupo['nombre_agora']} · {grupo['tutor']} (#{ident})", ident)
            indice = combo.findData(anterior) if anterior is not None else -1
            if indice >= 0:
                combo.setCurrentIndex(indice)
        finally:
            combo.blockSignals(False)
        combo.setEnabled(bool(combo.count()))
        self.v.resultado.setText(f"Grupos encontrados: {combo.count()}" if combo.count()
                                 else "No hay grupos que coincidan con estos filtros.")
        self.seleccionar()

    def seleccionar(self):
        ident = self.v.grupo.currentData()
        grupo = self.grupos.get(ident)
        self.v.mostrar_grupo(grupo)
        if grupo is None:
            self.v.mostrar_personas([], "")
            return
        try:
            personas = supervision.participantes(ident)
        except ValueError as error:
            self.v.mostrar_grupo(None)
            self.v.mostrar_personas([], str(error))
            return
        self.v.mostrar_personas(personas, "Pupilos inscritos" if personas
                                else "Este grupo todavía no tiene pupilos inscritos.")
