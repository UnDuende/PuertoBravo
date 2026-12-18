"""El ahumadero y las conservas (1.8.8): la cadena de valor de la pesca.

- Con la opción «Ahumadero y conservas» y la pesca permitida en el servidor, en la pescadería o desde el móvil puedes
  convertir tus capturas frescas en salazones, ahumados o conservas. Cada receta cuesta un porcentaje del valor de la
  pesca, tarda unas horas y multiplica su valor; las recetas viven en data/datos/evolucion.json («recetas_conservera»).
- El pescado marcado en veda no se puede procesar: sería blanquear una captura ilegal. Las piezas ya curadas no se
  vuelven a procesar.
- La venta directa de la pescadería justifica el ingreso con contenido.ingreso(p, «pesca», total), igual que la lonja
  y la subasta, para que el servidor pueda auditarlo.
- Todo el texto visible pasa por tr(); la interfaz usa los menús de siempre.

Subsistema p.sis.conservera; el estado en j.conservera (estado_conservera.py).
"""
from . import contenido
from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar
from .menus import Menu, Opcion
from .formato import euros

AJ = Ajustes("conservera", {"factor_global": 1.0}, {
    "frases_sin_pesca": [tr("No tienes pescado fresco para procesar.")],
    "frases_veda": [tr("No puedes procesar pescado marcado en veda: sería blanquear una captura ilegal.")],
    "frases_procesado": [tr("Procesas {n} piezas de pescado como {nombre}. Te cuesta {euros} y ahora valen {valor} euros.")],
}, cero=())

RECETAS = []            # las recetas de los datos (y de los mods que traigan las suyas)
_RECETAS_DE_SERIE = [
    {"id": "salazon", "nombre": "salazón", "coste_pct": 12, "horas": 1.0, "factor": 1.35, "sonido": "recoger"},
    {"id": "ahumado", "nombre": "ahumado", "coste_pct": 20, "horas": 2.0, "factor": 1.55, "sonido": "recoger"},
    {"id": "conserva", "nombre": "conserva", "coste_pct": 28, "horas": 3.0, "factor": 1.9, "sonido": "recoger"},
]


def configurar(datos):
    """Las recetas de los datos; si no hay ninguna, las de serie."""
    recetas = [dict(r) for r in datos.get("recetas_conservera", [])
               if isinstance(r, dict) and r.get("id") and r.get("nombre")]
    RECETAS[:] = recetas or [dict(r) for r in _RECETAS_DE_SERIE]


def receta(ident):
    return next((r for r in RECETAS if r.get("id") == ident), None)


def _cfg(p, k, serie=True):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


def _num(d, k, por):
    try:
        return float(d.get(k, por) if d.get(k) is not None else por)
    except (TypeError, ValueError):
        return float(por)


@registrar
class Conservera(Subsistema):
    nombre = "conservera"

    def si(self):
        return _cfg(self.p, "conservera") is not False and contenido.permite(self.p, "pesca_mas")

    def st(self):
        return self.j.conservera

    def _crudas(self):
        """Las capturas frescas que se pueden procesar (sin veda y sin curar ya)."""
        return [x for x in self.j.pescado if isinstance(x, dict) and x.get("valor", 0) > 0
                and not x.get("conservera") and not x.get("veda")]

    def _en_veda(self):
        return [x for x in self.j.pescado if isinstance(x, dict) and x.get("veda")]

    def piezas_crudas(self):
        return len(self._crudas())

    def procesar(self, ident):
        if not self.si():
            return ""
        r = receta(ident)
        if r is None:
            return ""
        crudas = self._crudas()
        if not crudas:
            if self._en_veda():
                return AJ.frase("frases_veda")
            return AJ.frase("frases_sin_pesca")
        base = sum(float(x.get("valor", 0) or 0) for x in crudas)
        coste = max(1, int(round(base * _num(r, "coste_pct", 0) / 100.0)))
        if not self.p.pagar(coste):
            return ""
        factor = _num(r, "factor", 1.0) * AJ("factor_global")
        total_valor = 0
        nuevas = []
        for x in self.j.pescado:
            if isinstance(x, dict) and x.get("valor", 0) > 0 and not x.get("conservera") and not x.get("veda"):
                valor = max(1, int(round(float(x.get("valor", 0) or 0) * factor)))
                total_valor += valor
                nuevas.append({"nombre": tr("{receta} de {pez}").format(receta=r["nombre"], pez=x["nombre"]),
                               "valor": valor, "conservera": r["id"], "base": x["nombre"]})
            else:
                nuevas.append(x)
        self.j.pescado = nuevas
        horas = _num(r, "horas", 0)
        if horas > 0 and hasattr(self.p, "pasar_horas"):
            self.p.pasar_horas(horas)
        st = self.st()
        stats = dict(st.stats or {})
        stats["procesados"] = int(stats.get("procesados", 0) or 0) + len(crudas)
        stats["valor"] = int(stats.get("valor", 0) or 0) + total_valor
        st.stats = stats
        self.p.son(str(r.get("sonido") or "recoger"), vol=0.6)
        return AJ.frase("frases_procesado", n=len(crudas), nombre=r["nombre"], euros=euros(coste), valor=total_valor)

    def menu(self):
        p = self.p
        app = p.app

        def hacer(ident):
            def f():
                t = self.procesar(ident)
                if t:
                    app.decir(t, True)
                app.cerrar(m)
            return f

        def ops():
            lista = [Opcion(lambda: tr("Pescado fresco listo para procesar: {n} piezas").format(n=self.piezas_crudas()),
                            ayuda=tr("El pescado en veda no cuenta y las piezas ya curadas tampoco se vuelven a procesar."))]
            for r in RECETAS:
                lista.append(Opcion(
                    tr("{nombre}: cuesta un {coste} por ciento del valor, tarda {h} horas y sube el valor un {sube} por ciento").format(
                        nombre=r["nombre"], coste=round(_num(r, "coste_pct", 0)), h=_num(r, "horas", 0),
                        sube=round((_num(r, "factor", 1.0) * AJ("factor_global") - 1.0) * 100)),
                    hacer(r["id"]), ayuda=tr("Se procesan todas las capturas frescas que llevas encima.")))
            lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
            return lista
        m = Menu(app, tr("El ahumadero y las conservas"), ops)
        app.abrir(m)
        return m

    def opciones_lugar(self, refrescar=None):
        if not self.si():
            return []
        return [Opcion(tr("Ahumadero y conservas: {n} piezas frescas").format(n=self.piezas_crudas()), self.menu,
                       ayuda=tr("Convierte la pesca fresca en salazones, ahumados o conservas para venderlos más caros."))]

    def opciones_movil(self, Opcion_):
        if not self.si():
            return []
        return [Opcion_(tr("Ahumadero y conservas de pescado"), self.menu,
                        ayuda=tr("Curar o hacer conservas con la pesca fresca que llevas para venderla más cara."))]


def opciones(si_no):
    return [si_no("conservera", tr("Ahumadero y conservas"),
                  tr("Con sí, que es lo de serie, en la pescadería o desde el móvil puedes convertir tu pesca fresca en salazones, ahumados "
                     "y conservas: cuestan un porcentaje de su valor y unas horas, y después se venden más caros. El pescado en veda no "
                     "se puede procesar. Con no, la opción desaparece de los menús."))]