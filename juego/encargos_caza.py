"""Los encargos del coto y la patrulla contra furtivos. Opción «encargos_caza» (Opciones, El campo, la caza y la pesca).

- En la caseta de cada coto se reparten encargos (ocio.json, «encargos_caza»): control de jabalíes que destrozan los
  huertos, conejos en la huerta, perdices para la taberna... Piden una especie y una cantidad, tienen un plazo en días y
  pagan una recompensa al entregarlos. Solo se lleva uno a la vez. Cuentan las piezas abatidas en regla (con licencia,
  en temporada y sin ser una especie protegida), en la jornada de caza o en una batida. Si vence el plazo, se da por
  fallido al volver a la caseta.
- La patrulla contra furtivos, una vez al día: algunos días hay furtivos en el coto (hay_furtivos); si los hay, puedes
  sorprenderlos, y el coto te paga por el aviso y sube tu reputación; alguno no se deja coger por las buenas y te puede
  herir. Es la única patrulla contra furtivos del juego: otras partes (la ganadería, por ejemplo) preguntan aquí si hoy
  hay furtivos en un coto, con p.sis.encargos_caza.hay_furtivos().

Los números y las frases, en ocio.json («caza_encargos») y en el editor. El dinero se justifica en un servidor que lleva
la cuenta (contenido.ingreso, fuente «vida»). Subsistema p.sis.encargos_caza; el estado en j.encargos_caza (estado_caza.py).
"""
import random

from . import contenido
from . import ocio
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("caza_encargos", {
    "furtivos_pct": 30, "patrulla_horas": 2, "patrulla_pct": 70, "patrulla_recompensa": 80, "patrulla_fama": 1,
    "patrulla_riesgo": 15, "patrulla_dano": 12,
}, {
    "frases_aceptado": [tr("Aceptas el encargo «{nombre}»: {piezas} en {dias} días. Paga {euros}.")],
    "frases_ya_activo": [tr("Ya llevas un encargo del coto. Termínalo o deja que venza antes de aceptar otro.")],
    "frases_sin_encargo": [tr("No llevas ningún encargo del coto.")],
    "frases_encargo_progreso": [tr("Encargo «{nombre}»: llevas {n} de {total}.")],
    "frases_encargo_listo": [tr("¡Encargo «{nombre}» completo! Vuelve a la caseta del coto para cobrar.")],
    "frases_falta": [tr("Todavía falta para completar «{nombre}»: llevas {n} de {total}.")],
    "frases_vencido": [tr("El plazo de «{nombre}» ha vencido: el coto lo da por fallido.")],
    "frases_cobrado": [tr("Entregas «{nombre}» y cobras {euros}.")],
    "frases_ronda_hoy": [tr("Ya has patrullado hoy contra los furtivos. Vuelve mañana.")],
    "frases_ronda_exito": [tr("Sorprendes a unos furtivos colgando una pieza en el monte. Avisas al guarda, que los multa, y el coto te paga {euros} por el aviso."),
                           tr("Encuentras lazos de alambre y a un furtivo revisándolos. El guarda se lo lleva y el coto te paga {euros} por el aviso.")],
    "frases_ronda_herido": [tr("Das con un furtivo, que no se deja coger: forcejeáis y te llevas un golpe antes de que llegue el guarda. Aun así, el coto te paga {euros} por el aviso.")],
    "frases_ronda_escapan": [tr("Oyes un disparo lejos y encuentras sangre fresca en un sendero, pero los furtivos se te escapan monte arriba.")],
    "frases_ronda_nada": [tr("Recorres los senderos del coto sin encontrar rastro de furtivos esta vez."),
                          tr("Patrullas las lindes y los bebederos: hoy el monte está tranquilo, sin furtivos.")],
}, cero=("furtivos_pct", "patrulla_pct", "patrulla_recompensa", "patrulla_fama", "patrulla_riesgo", "patrulla_dano"))

AZAR = random.Random()          # sus tiradas no tocan el azar del resto del juego
ENCARGOS = []                   # los encargos de los datos y de los mods


def configurar(datos):
    """Los encargos del coto de los datos (ocio.json) y de los mods que los traigan."""
    ENCARGOS[:] = [dict(e) for e in datos.get("encargos_caza", []) if isinstance(e, dict) and e.get("id") and e.get("nombre") and e.get("presa")]


def encargo(ident):
    return next((e for e in ENCARGOS if e.get("id") == ident), None)


def entero(d, k, serie):
    """Un número entero de una entrada de los datos; lo que venga mal vale lo de serie."""
    try:
        return int(round(float(d.get(k, serie))))
    except (TypeError, ValueError):
        return serie


@registrar
class EncargosCaza(Subsistema):
    nombre = "encargos_caza"

    def si(self):
        return bool(self.p.cfg["encargos_caza"]) and contenido.permite(self.p, "encargos_caza")

    def st(self):
        return self.j.encargos_caza

    # ------------------------------------------------------------------ los furtivos del coto
    def hay_furtivos(self, coto=None):
        """¿Hay hoy furtivos en el coto de esta localidad (o en el que se diga)? Lo mismo todo el día, distinto cada día y
        cada partida. Después de sorprenderlos, ese día ya no. Sin la opción, nadie los ve: False."""
        if not self.si():
            return False
        coto = coto or self.p.mundo.id
        if int(self.st().pillados.get(coto, -1)) == self.p.dia:
            return False
        rng = random.Random(f"furtivos:{self.p.dia}:{coto}:{self.p.j.semilla}")
        return rng.random() * 100 < AJ("furtivos_pct")

    def patrullar(self, azar=None):
        azar = azar or AZAR
        p, st = self.p, self.st()
        if int(st.ultima_ronda) == p.dia:
            return AJ.frase("frases_ronda_hoy", rng=azar)
        hay = self.hay_furtivos()
        st.ultima_ronda = p.dia
        self._contar("rondas")
        p.pasar_horas(AJ("patrulla_horas"))
        if not hay:
            p.son("hojas_rama", vol=0.5)
            return AJ.frase("frases_ronda_nada", rng=azar)
        if azar.random() * 100 >= AJ("patrulla_pct"):
            p.son("caza_huye")
            return AJ.frase("frases_ronda_escapan", rng=azar)
        st.pillados = dict(st.pillados, **{p.mundo.id: p.dia})
        self._contar("furtivos")
        premio = AJ.entero("patrulla_recompensa")
        if premio > 0:
            contenido.ingreso(p, "vida", premio)
            p.dar_dinero(premio)
        p.cambiar_ciudadania(AJ("patrulla_fama"))
        if azar.random() * 100 < AJ("patrulla_riesgo"):
            p.j.salud = max(10.0, p.j.salud - AJ("patrulla_dano"))
            p.son("golpe", vol=0.8)
            return AJ.frase("frases_ronda_herido", rng=azar, euros=euros(premio))
        p.son("silbato", vol=0.7)
        return AJ.frase("frases_ronda_exito", rng=azar, euros=euros(premio))

    # ------------------------------------------------------------------ los encargos
    def _contar(self, clave, n=1):
        st = self.st()
        st.stats = dict(st.stats, **{clave: int(st.stats.get(clave, 0)) + n})

    def activo(self):
        st = self.st()
        return encargo(st.contrato) if st.contrato else None

    def disponibles(self):
        """Los encargos que se pueden pedir en este coto: su presa tiene que vivir en esta localidad."""
        aqui = self.p.mundo.id
        return [e for e in ENCARGOS if ocio.presa_de(self.p, e["presa"]) and (not ocio.presa_de(self.p, e["presa"]).get("mapas") or aqui in ocio.presa_de(self.p, e["presa"])["mapas"])]

    def vencido(self):
        return self.activo() is not None and self.p.dia > int(self.st().dia_limite)

    def _piezas(self, e, n=None):
        return ocio.cuantas(ocio.presa_de(self.p, e["presa"]) or {"nombre": e["presa"]}, entero(e, "cantidad", 1) if n is None else n)

    def _limpiar(self):
        st = self.st()
        st.contrato, st.progreso, st.dia_limite = "", 0, -1

    def resumen(self):
        c = self.activo()
        if c is None:
            return tr("sin encargo")
        total = max(1, entero(c, "cantidad", 1))
        n = min(total, int(self.st().progreso))
        if self.vencido():
            return tr("{nombre}, con el plazo vencido").format(nombre=c["nombre"])
        if n >= total:
            return tr("{nombre}, completo: ve a cobrarlo").format(nombre=c["nombre"])
        return tr("{nombre}, llevas {n} de {total}").format(nombre=c["nombre"], n=n, total=total)

    def estado_txt(self):
        c = self.activo()
        if c is None:
            return tr("No llevas ningún encargo. El coto reparte trabajos de control de fauna y piezas para las tabernas.")
        total = max(1, entero(c, "cantidad", 1))
        n = min(total, int(self.st().progreso))
        txt = tr("Encargo «{nombre}»: {piezas}. Llevas {n} de {total}.").format(nombre=c["nombre"], piezas=self._piezas(c), n=n, total=total)
        if self.vencido():
            return txt + " " + tr("El plazo ha vencido: entrégalo en la caseta para cerrarlo.")
        if n >= total:
            return txt + " " + tr("Está completo: entrégalo para cobrar.")
        dias = max(0, int(self.st().dia_limite) - self.p.dia)
        return txt + " " + (tr("Hoy es el último día de plazo.") if dias == 0 else tr("Queda un día de plazo.") if dias == 1 else tr("Quedan {d} días de plazo.").format(d=dias))

    def aceptar(self, ident):
        c = encargo(ident)
        if c is None or c not in self.disponibles():
            return ""
        st = self.st()
        if st.contrato:
            return AJ.frase("frases_ya_activo")
        dias = max(1, entero(c, "dias", 3))
        st.contrato, st.progreso, st.dia_limite = ident, 0, self.p.dia + dias
        self._contar("aceptados")
        self.p.son("social_nota", cat="interfaz", vol=0.6)
        return AJ.frase("frases_aceptado", nombre=c["nombre"], piezas=self._piezas(c), dias=dias, euros=euros(max(0, entero(c, "recompensa", 0))))

    def al_abatir(self, presa, legal=True):
        """Al abatir una pieza: si es legal y la del encargo, cuenta. Devuelve el aviso del avance, o cadena vacía."""
        c = self.activo()
        if not legal or not self.si() or c is None or presa.get("id") != c.get("presa") or self.vencido():
            return ""
        total = max(1, entero(c, "cantidad", 1))
        st = self.st()
        if st.progreso >= total:
            return ""
        st.progreso += 1
        if st.progreso >= total:
            return AJ.frase("frases_encargo_listo", nombre=c["nombre"])
        return AJ.frase("frases_encargo_progreso", nombre=c["nombre"], n=st.progreso, total=total)

    def entregar(self):
        p, st = self.p, self.st()
        c = self.activo()
        if c is None:
            return AJ.frase("frases_sin_encargo")
        if self.vencido():
            self._limpiar()
            self._contar("fallidos")
            p.son("error")
            return AJ.frase("frases_vencido", nombre=c["nombre"])
        total = max(1, entero(c, "cantidad", 1))
        if st.progreso < total:
            return AJ.frase("frases_falta", nombre=c["nombre"], n=st.progreso, total=total)
        premio = max(0, entero(c, "recompensa", 0))
        self._limpiar()
        self._contar("cumplidos")
        if premio:
            contenido.ingreso(p, "vida", premio)
            p.dar_dinero(premio)
        p.son("dinero", cat="interfaz")
        return AJ.frase("frases_cobrado", nombre=c["nombre"], euros=euros(premio))

    # ------------------------------------------------------------------ menús
    def menu(self, arriba=None):
        app = self.p.app

        def hacer(f, cerrar=True):
            def g():
                t = f()
                if t:
                    app.decir(t, True)
                if cerrar:
                    app.cerrar(m)
                    if arriba is not None:
                        arriba.refrescar(False)
                else:
                    m.refrescar(False)
            return g

        def ops():
            o = [Opcion(lambda: self.estado_txt(), ayuda=tr("Solo se lleva un encargo a la vez. Las piezas cuentan si se abaten con licencia, en temporada y sin ser una especie protegida."))]
            if self.activo() is not None:
                o.append(Opcion(tr("Entregar el encargo"), hacer(self.entregar),
                                ayuda=tr("Cobras la recompensa si está completo; si venció el plazo, el coto lo da por fallido.")))
            else:
                for e in self.disponibles():
                    o.append(Opcion(tr("Aceptar «{nombre}»: {piezas} en {dias} días, por {euros}").format(
                        nombre=e["nombre"], piezas=self._piezas(e), dias=max(1, entero(e, "dias", 3)), euros=euros(max(0, entero(e, "recompensa", 0)))),
                        hacer(lambda e=e: self.aceptar(e["id"])), ayuda=e.get("desc", "")))
            o.append(Opcion(tr("Patrullar contra los furtivos: {h}").format(h=ocio.horas_txt(AJ("patrulla_horas"))), hacer(self.patrullar, cerrar=False),
                            ayuda=tr("Una vez al día. Algunos días hay furtivos en el coto: si los sorprendes, el coto te paga {euros} por el aviso y sube tu reputación. "
                                     "Alguno no se deja coger por las buenas.").format(euros=euros(AJ.entero("patrulla_recompensa")))))
            o.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
            return o
        m = Menu(app, tr("Encargos del coto y patrulla"), ops)
        app.abrir(m)
        return m

    def opciones_coto(self, arriba=None):
        if not self.si():
            return []
        return [Opcion(lambda: tr("Encargos del coto y patrulla contra furtivos: {v}").format(v=self.resumen()), lambda: self.menu(arriba),
                       ayuda=tr("Encargos con plazo que paga el coto, y la patrulla diaria contra los furtivos."))]

    def opciones_campo(self, Opcion_):
        """En el móvil, en El campo: cómo va el encargo del coto, si llevas uno. Se entrega en la caseta."""
        if not self.si() or self.activo() is None:
            return []
        return [Opcion_(lambda: tr("Encargo del coto: {v}").format(v=self.estado_txt()), None,
                        ayuda=tr("El encargo que llevas del coto de caza. Se entrega en la caseta del coto."))]


def opciones(si_no):
    return [si_no("encargos_caza", tr("Encargos del coto y patrulla contra furtivos"),
                  tr("Con sí, que es lo de serie, en la caseta de cada coto hay encargos: control de jabalíes, conejos en la huerta, piezas para la taberna. "
                     "Piden una especie y una cantidad, tienen plazo y pagan una recompensa al entregarlos; cuentan las piezas abatidas con licencia y en temporada. "
                     "También puedes patrullar una vez al día contra los furtivos, que no hay todos los días: si los sorprendes, el coto te paga por el aviso. "
                     "Con no, desaparecen de los cotos y no hay furtivos que perseguir. En un servidor en línea van con la vida diaria."))]
