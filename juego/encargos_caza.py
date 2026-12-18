"""Los encargos de caza y las rondas contra furtivos (1.8.8).

- En la caseta de cada coto se reparten encargos de control de plagas y de piezas para las tabernas (los
  encargos están en data/datos/evolucion.json, «encargos_caza»): piden una especie y una cantidad, tienen
  un plazo en días y pagan una recompensa al entregarlos.
- Solo se lleva un encargo a la vez. Las piezas cuentan cuando se abaten de forma legal (con licencia y en
  temporada) y se avisa del avance en la propia cacería. Si vence el plazo, el encargo se da por fallido.
- Además se puede patrullar contra los furtivos una vez al día: pasan unas horas y, con suerte, se sorprende
  a uno, se cobra la recompensa y sube la reputación ciudadana.
- Los ingresos se justifican con contenido.ingreso(p, «vida», total) para que funcionen en servidores con
  economía. Todo el texto visible pasa por tr(); los números y las frases viven en Ajustes y en los datos.

Subsistema p.sis.encargos_caza; el estado en j.encargos_caza (estado_encargos_caza.py).
"""
import random

from . import contenido
from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar
from .menus import Menu, Opcion
from .formato import euros

AJ = Ajustes("caza_encargos", {
    "patrulla_horas": 2.0, "patrulla_pct": 35, "patrulla_recompensa": 120, "patrulla_fama": 1.0,
}, {
    "frases_aceptado": [tr("Aceptas el encargo «{nombre}»: {n} {presa} en {dias} días. Paga {euros}.")],
    "frases_ya_activo": [tr("Ya llevas un encargo del coto. Termínalo o deja que venza antes de aceptar otro.")],
    "frases_sin_encargo": [tr("No llevas ningún encargo del coto.")],
    "frases_encargo_progreso": [tr("Encargo «{nombre}»: {n} de {total}.")],
    "frases_encargo_listo": [tr("¡Encargo «{nombre}» completo! Vuelve a la caseta del coto para cobrar.")],
    "frases_falta": [tr("Todavía falta para completar «{nombre}»: {n} de {total}.")],
    "frases_vencido": [tr("El plazo de «{nombre}» ha vencido: el coto lo da por fallido.")],
    "frases_cobrado": [tr("Entregas «{nombre}» y cobras {euros}.")],
    "frases_ronda_hoy": [tr("Ya has patrullado hoy contra los furtivos. Vuelve mañana.")],
    "frases_ronda_exito": [tr("Sorprendes a un furtivo colgando la pieza: se le multa y cobras {euros} por el aviso.")],
    "frases_ronda_nada": [tr("Recorres los senderos del coto sin encontrar rastro de furtivos esta vez.")],
}, cero=("patrulla_pct", "patrulla_recompensa", "patrulla_fama"))

AZAR = random.Random()          # sus tiradas no tocan el azar del resto del juego
ENCARGOS = []                   # los encargos de los datos y de los mods


def configurar(datos):
    """Los encargos del coto de los datos (evolucion.json) y de los mods que los traigan."""
    ENCARGOS[:] = [dict(e) for e in datos.get("encargos_caza", [])
                   if isinstance(e, dict) and e.get("id") and e.get("nombre") and e.get("presa")]


def encargo(ident):
    return next((e for e in ENCARGOS if e.get("id") == ident), None)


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
class EncargosCaza(Subsistema):
    nombre = "encargos_caza"

    def si(self):
        return _cfg(self.p, "encargos_caza") is not False and contenido.permite(self.p, "deportes")

    def st(self):
        return self.j.encargos_caza

    def _presa(self, ident):
        presas = getattr(self.p, "datos", {}).get("presas_caza", []) if hasattr(self.p, "datos") else []
        return next((x for x in presas if isinstance(x, dict) and x.get("id") == ident), {})

    def _nombre_presa(self, c):
        return str(self._presa(c.get("presa", "")).get("nombre") or c.get("presa", ""))

    def activo(self):
        st = self.st()
        return encargo(st.contrato) if st.contrato else None

    def disponibles(self):
        """Los encargos que se pueden pedir en este coto: su presa tiene que vivir en este mapa."""
        aqui = getattr(getattr(self.p, "mundo", None), "id", "")
        out = []
        for e in ENCARGOS:
            pr = self._presa(e.get("presa", ""))
            mapas = pr.get("mapas") or []
            if not mapas or aqui in mapas:
                out.append(e)
        return out

    def vencido(self):
        st = self.st()
        c = self.activo()
        return bool(c) and int(getattr(self.p, "dia", 0) or 0) > int(st.dia_limite)

    def _limpiar(self, st):
        st.contrato = ""
        st.progreso = 0
        st.dia_limite = -1

    def _stats(self, st, clave, n=1):
        stats = dict(st.stats or {})
        stats[clave] = int(stats.get(clave, 0) or 0) + n
        st.stats = stats

    def resumen(self):
        if not self.si():
            return ""
        c = self.activo()
        if c is None:
            return tr("sin encargo activo")
        total = max(1, int(round(_num(c, "cantidad", 1))))
        n = min(total, max(0, int(self.st().progreso or 0)))
        if self.vencido():
            return tr("{nombre}: plazo vencido ({n}/{total})").format(nombre=c["nombre"], n=n, total=total)
        if n >= total:
            return tr("{nombre}: completo ({n}/{total}), listo para cobrar").format(nombre=c["nombre"], n=n, total=total)
        return tr("{nombre}: {n}/{total}").format(nombre=c["nombre"], n=n, total=total)

    def estado_txt(self):
        if not self.si():
            return ""
        c = self.activo()
        if c is None:
            return tr("No llevas ningún encargo. El coto reparte trabajos de control de fauna y piezas para las tabernas.")
        total = max(1, int(round(_num(c, "cantidad", 1))))
        n = min(total, max(0, int(self.st().progreso or 0)))
        txt = tr("Encargo «{nombre}»: {n} de {total} {presa}.").format(
            nombre=c["nombre"], n=n, total=total, presa=self._nombre_presa(c))
        if self.vencido():
            return txt + " " + tr("El plazo ha vencido: entrégalo en la caseta para cerrarlo.")
        if n >= total:
            return txt + " " + tr("Está completo: entrégalo para cobrar.")
        dias = max(0, int(self.st().dia_limite) - int(getattr(self.p, "dia", 0) or 0))
        return txt + " " + tr("Quedan {d} días de plazo.").format(d=dias)

    def aceptar(self, ident):
        if not self.si():
            return ""
        c = encargo(ident)
        if c is None or all(e.get("id") != ident for e in self.disponibles()):
            return ""
        p, st = self.p, self.st()
        if st.contrato:
            return AJ.frase("frases_ya_activo")
        dias = max(1, int(round(_num(c, "dias", 3))))
        st.contrato = ident
        st.progreso = 0
        st.dia_limite = int(getattr(p, "dia", 0) or 0) + dias
        self._stats(st, "aceptados")
        return AJ.frase("frases_aceptado", nombre=c["nombre"], n=int(round(_num(c, "cantidad", 1))),
                        presa=self._nombre_presa(c), dias=dias, euros=euros(int(round(_num(c, "recompensa", 0)))))

    def al_abatida(self, presa, legal=True):
        """Avisa del avance al abatir una pieza. Solo cuenta si es legal y coincide con el encargo activo."""
        if not legal or not self.si():
            return ""
        st = self.st()
        c = self.activo()
        if c is None or presa.get("id") != c.get("presa"):
            return ""
        total = max(1, int(round(_num(c, "cantidad", 1))))
        n = int(st.progreso or 0)
        if n >= total:
            return ""
        st.progreso = n + 1
        if st.progreso >= total:
            return AJ.frase("frases_encargo_listo", nombre=c["nombre"])
        return AJ.frase("frases_encargo_progreso", nombre=c["nombre"], n=st.progreso, total=total)

    def cobrar(self):
        if not self.si():
            return ""
        p, st = self.p, self.st()
        c = self.activo()
        if c is None:
            return AJ.frase("frases_sin_encargo")
        total = max(1, int(round(_num(c, "cantidad", 1))))
        if self.vencido():
            nombre = c["nombre"]
            self._limpiar(st)
            self._stats(st, "fallidos")
            return AJ.frase("frases_vencido", nombre=nombre)
        if int(st.progreso or 0) < total:
            return AJ.frase("frases_falta", nombre=c["nombre"], n=int(st.progreso or 0), total=total)
        nombre = c["nombre"]
        premio = max(0, int(round(_num(c, "recompensa", 0))))
        self._limpiar(st)
        self._stats(st, "cumplidos")
        if premio > 0:
            contenido.ingreso(p, "vida", premio)
            p.dar_dinero(premio)
        p.son("dinero", cat="interfaz")
        return AJ.frase("frases_cobrado", nombre=nombre, euros=euros(premio))

    def patrullar(self, azar=AZAR):
        if not self.si():
            return ""
        p, st = self.p, self.st()
        dia = int(getattr(p, "dia", 0) or 0)
        if int(st.ultima_ronda or -1) == dia:
            return AJ.frase("frases_ronda_hoy")
        st.ultima_ronda = dia
        horas = AJ("patrulla_horas")
        if horas > 0 and hasattr(p, "pasar_horas"):
            p.pasar_horas(horas)
        self._stats(st, "rondas")
        if azar.random() * 100 < AJ("patrulla_pct"):
            premio = AJ.entero("patrulla_recompensa")
            if premio > 0:
                contenido.ingreso(p, "vida", premio)
                p.dar_dinero(premio)
            if hasattr(p, "cambiar_ciudadania"):
                p.cambiar_ciudadania(round(AJ("patrulla_fama"), 2))
            self._stats(st, "furtivos")
            p.son("dinero", cat="interfaz")
            return AJ.frase("frases_ronda_exito", euros=euros(premio))
        p.son("hojas_rama", vol=0.4)
        return AJ.frase("frases_ronda_nada", rng=azar)

    # ------------------------------------------------------------------ menús
    def menu(self, refrescar=None):
        p = self.p
        app = p.app

        def cerrar():
            app.cerrar(m)
            if refrescar is not None:
                refrescar()

        def aceptar(ident):
            def f():
                t = self.aceptar(ident)
                if t:
                    app.decir(t, True)
                cerrar()
            return f

        def cobrar():
            t = self.cobrar()
            if t:
                app.decir(t, True)
            cerrar()

        def patrullar():
            t = self.patrullar()
            if t:
                app.decir(t, True)
            cerrar()

        def ops():
            lista = [Opcion(lambda: self.estado_txt(), ayuda=tr("Solo se lleva un encargo a la vez. Las piezas cuentan si se abaten con licencia y en temporada."))]
            c = self.activo()
            if c is not None:
                lista.append(Opcion(tr("Entregar el encargo"), cobrar,
                                    ayuda=tr("Cobra la recompensa si está completo; si venció el plazo, lo da por fallido.")))
            else:
                for e in self.disponibles():
                    lista.append(Opcion(
                        tr("Aceptar: {nombre} ({n} {presa}, {dias} días, {euros})").format(
                            nombre=e["nombre"], n=int(round(_num(e, "cantidad", 1))), presa=self._nombre_presa(e),
                            dias=int(round(_num(e, "dias", 3))), euros=euros(int(round(_num(e, "recompensa", 0))))),
                        aceptar(e["id"]), ayuda=e.get("desc", "")))
            lista.append(Opcion(
                tr("Patrullar contra furtivos: {h} horas").format(h=AJ("patrulla_horas")), patrullar,
                ayuda=tr("Una vez al día. Si sorprendes a un furtivo, cobras una recompensa y sube tu reputación ciudadana ({p} por ciento).").format(
                    p=round(AJ("patrulla_pct")))))
            lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
            return lista
        m = Menu(app, tr("Encargos de caza del coto"), ops)
        app.abrir(m)
        return m

    def opciones_coto(self, refrescar=None):
        if not self.si():
            return []
        return [Opcion(lambda: tr("Encargos de caza: {v}").format(v=self.resumen()), self.menu,
                       ayuda=tr("Encargos del coto, entregas y rondas contra furtivos."))]


def opciones(si_no):
    return [si_no("encargos_caza", tr("Encargos de caza y rondas contra furtivos"),
                  tr("Con sí, que es lo de serie, en la caseta de cada coto hay encargos de control de fauna y de piezas para las "
                     "tabernas: piden una especie y una cantidad, tienen plazo y pagan una recompensa al entregarlos. Las piezas "
                     "cuentan si se abaten con licencia y en temporada. También puedes patrullar una vez al día contra los furtivos. "
                     "Con no, desaparecen de los cotos."))]