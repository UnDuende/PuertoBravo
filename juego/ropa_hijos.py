"""La ropa de tus hijos (1.8.5, issue 114). Opción «ropa_hijos» (Opciones, Vida, reputación y consecuencias), con los hijos.

En las tiendas de ropa, «Ropa para tus hijos»: eliges a quién y le compras ropa y calzado de su edad (bebé, niño o
adolescente), cada cosa con su estilo, como la tuya. Lo que compras es suyo: queda en su armario y en casa, desde su menú,
le vistes con lo que tiene, sin pagar otra vez. Si la ropa y el calzado van del mismo estilo, va conjuntado.

- Estrenar algo le hace ilusión (y a ti te sube el ánimo); ir conjuntado, un poco más. A un adolescente no siempre le
  gusta lo que eliges.
- Al pasar de una etapa a otra, la ropa se le queda pequeña: se dice, y toca comprarle la de su nueva edad. Así se nota
  que crece.

Subsistema p.sis.ropa_hijos; lo de cada hijo se guarda con él, en la familia (h["ropa"]). Las prendas, los números y las
frases, en los datos (evolucion.json, secciones ropa_hijos y prendas_hijos) y en el editor.
"""
import random

from . import contenido
from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar
from .menus import Menu, Opcion
from . import familia as F
from .vestuario import ESTILOS

AJ = Ajustes("ropa_hijos", {
    "carino_estrenar": 4, "animo_estrenar": 2, "carino_conjunto": 2, "adolescente_no_gusta_pct": 25,
}, {
    "frases_estrena": [tr("{n} estrena {prenda}. Se mira de arriba abajo, muy content{o}."), tr("Le pones a {n} {prenda}, recién comprado. Le queda estupendamente.")],
    "frases_estrena_bebe": [tr("Le pones a {n} {prenda}. Patalea de contento.")],
    "frases_no_gusta": [tr("{n} mira {prenda} y pone mala cara: «¿En serio?». Se lo pondrá, pero sin ganas.")],
    "frases_conjunto": [tr("Y todo a juego: va conjuntad{o} de arriba abajo.")],
    "frases_viste": [tr("Vistes a {n} con {prenda}.")],
    "frases_pequena": [tr("A {n} se le ha quedado pequeña la ropa: toca comprarle ropa nueva, de su edad, en una tienda de ropa, en Ropa para tus hijos. La pequeña se puede donar en el comedor social o en el contenedor de las tiendas de ropa.")],
}, cero=("carino_estrenar", "animo_estrenar", "carino_conjunto", "adolescente_no_gusta_pct"))

# Las prendas de serie: «tipo» es ropa o calzado; «etapas», las edades a las que les vale.
_PRENDAS_SERIE = [
    {"id": "pelele", "nombre": tr("un pelele de algodón"), "etapas": ["bebe"], "tipo": "ropa", "estilo": "calle", "precio": 15},
    {"id": "body_peto", "nombre": tr("un body de rayas con peto"), "etapas": ["bebe"], "tipo": "ropa", "estilo": "calle", "precio": 18},
    {"id": "conjunto_domingo", "nombre": tr("un conjunto de domingo"), "etapas": ["bebe"], "tipo": "ropa", "estilo": "elegante", "precio": 30},
    {"id": "buzo", "nombre": tr("un buzo acolchado"), "etapas": ["bebe"], "tipo": "ropa", "estilo": "abrigo", "precio": 35},
    {"id": "patucos", "nombre": tr("unos patucos de lana"), "etapas": ["bebe"], "tipo": "calzado", "estilo": "abrigo", "precio": 8},
    {"id": "zapatillas_gatear", "nombre": tr("unas zapatillas de gatear"), "etapas": ["bebe"], "tipo": "calzado", "estilo": "calle", "precio": 12},
    {"id": "zapatitos", "nombre": tr("unos zapatitos de vestir"), "etapas": ["bebe"], "tipo": "calzado", "estilo": "elegante", "precio": 20},
    {"id": "chandal", "nombre": tr("un chándal"), "etapas": ["nino"], "tipo": "ropa", "estilo": "deporte", "precio": 30},
    {"id": "vaqueros_sudadera", "nombre": tr("unos vaqueros y una sudadera"), "etapas": ["nino"], "tipo": "ropa", "estilo": "calle", "precio": 35},
    {"id": "ropa_fiesta_nino", "nombre": tr("ropa de fiesta"), "etapas": ["nino"], "tipo": "ropa", "estilo": "elegante", "precio": 45},
    {"id": "anorak", "nombre": tr("un anorak"), "etapas": ["nino"], "tipo": "ropa", "estilo": "abrigo", "precio": 40},
    {"id": "banador_nino", "nombre": tr("un bañador y una camiseta"), "etapas": ["nino"], "tipo": "ropa", "estilo": "playa", "precio": 20},
    {"id": "deportivas_nino", "nombre": tr("unas zapatillas de deporte"), "etapas": ["nino"], "tipo": "calzado", "estilo": "deporte", "precio": 30},
    {"id": "lona_nino", "nombre": tr("unas zapatillas de lona"), "etapas": ["nino"], "tipo": "calzado", "estilo": "calle", "precio": 20},
    {"id": "botas_agua", "nombre": tr("unas botas de agua"), "etapas": ["nino"], "tipo": "calzado", "estilo": "abrigo", "precio": 18},
    {"id": "zapatos_nino", "nombre": tr("unos zapatos de vestir"), "etapas": ["nino"], "tipo": "calzado", "estilo": "elegante", "precio": 35},
    {"id": "chanclas_nino", "nombre": tr("unas chanclas"), "etapas": ["nino"], "tipo": "calzado", "estilo": "playa", "precio": 8},
    {"id": "sudadera_capucha", "nombre": tr("una sudadera con capucha y unos vaqueros"), "etapas": ["adolescente"], "tipo": "ropa", "estilo": "calle", "precio": 45},
    {"id": "chandal_equipo", "nombre": tr("un chándal de equipo"), "etapas": ["adolescente"], "tipo": "ropa", "estilo": "deporte", "precio": 50},
    {"id": "ropa_fiesta_ado", "nombre": tr("ropa para las fiestas"), "etapas": ["adolescente"], "tipo": "ropa", "estilo": "fiesta", "precio": 60},
    {"id": "ropa_vestir_ado", "nombre": tr("ropa de vestir para las ocasiones"), "etapas": ["adolescente"], "tipo": "ropa", "estilo": "elegante", "precio": 90},
    {"id": "plumas", "nombre": tr("una chaqueta de plumas"), "etapas": ["adolescente"], "tipo": "ropa", "estilo": "abrigo", "precio": 70},
    {"id": "baloncesto", "nombre": tr("unas zapatillas de baloncesto"), "etapas": ["adolescente"], "tipo": "calzado", "estilo": "deporte", "precio": 60},
    {"id": "lona_ado", "nombre": tr("unas zapatillas de lona"), "etapas": ["adolescente"], "tipo": "calzado", "estilo": "calle", "precio": 35},
    {"id": "botas_ado", "nombre": tr("unas botas de invierno"), "etapas": ["adolescente"], "tipo": "calzado", "estilo": "abrigo", "precio": 55},
    {"id": "zapatos_ado", "nombre": tr("unos zapatos para las fiestas"), "etapas": ["adolescente"], "tipo": "calzado", "estilo": "fiesta", "precio": 60},
    {"id": "zapatos_vestir_ado", "nombre": tr("unos zapatos de vestir"), "etapas": ["adolescente"], "tipo": "calzado", "estilo": "elegante", "precio": 60},
]
_DATOS = {"prendas": []}


def configurar(d):
    v = [x for x in d.get("prendas_hijos", []) if isinstance(x, dict) and x.get("id") and x.get("nombre")]
    _DATOS["prendas"] = v or [dict(x) for x in _PRENDAS_SERIE]


def prendas():
    return _DATOS["prendas"] or _PRENDAS_SERIE


def prenda(ident):
    return next((x for x in prendas() if x.get("id") == ident), None)


def _h(clave, h, **kw):
    return F.huecos(AJ.frase(clave), h, **kw)


def _n(v, serie=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return float(serie)


@registrar
class RopaHijos(Subsistema):
    nombre = "ropa_hijos"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    def activa(self):
        p = self.p
        try:
            si = bool(p.cfg["ropa_hijos"])
        except (KeyError, TypeError, AttributeError):
            si = True
        return si and contenido.permite(p, "ropa_hijos") and F.activo(p)

    @staticmethod
    def ropa(h):
        r = h.get("ropa") if isinstance(h.get("ropa"), dict) else {}
        h["ropa"] = r
        r.setdefault("armario", [])
        r.setdefault("puesta", {})
        return r

    def de_su_edad(self, h):
        e = self.p.fam_etapa(h)["id"]
        return [x for x in prendas() if e in (x.get("etapas") or [])]

    def suya(self, h, x):
        return x.get("id") in self.ropa(h)["armario"]

    def conjuntado(self, h):
        r = self.ropa(h)["puesta"]
        a, b = prenda(r.get("ropa")), prenda(r.get("calzado"))
        return bool(a and b and a.get("estilo") and a.get("estilo") == b.get("estilo"))

    def lleva_txt(self, h):
        r = self.ropa(h)["puesta"]
        partes = [prenda(r.get(k))["nombre"] for k in ("ropa", "calzado") if prenda(r.get(k))]
        if not partes:
            return tr("lleva su ropa de diario")
        t = tr("lleva {cosas}").format(cosas=tr(" y ").join(partes))
        return t + (tr(", todo conjuntado") if self.conjuntado(h) else "")

    # ------------------------------------------------------------------ comprar y vestir
    def comprar(self, h, x):
        """Le compras algo de su edad (o se lo pones, si ya es suyo). Devuelve (hecho, frase)."""
        p = self.p
        if self.suya(h, x):
            return self.vestir(h, x)
        if not p.pagar(int(_n(x.get("precio"), 0))):
            return False, ""
        self.ropa(h)["armario"].append(x["id"])
        p.son("bolsa", cat="interfaz", vol=0.7)
        return self._poner(h, x, estrena=True)

    def vestir(self, h, x):
        p = self.p
        p.son("menu_ok", cat="interfaz")
        return self._poner(h, x, estrena=False)

    def _poner(self, h, x, estrena):
        p = self.p
        antes = self.conjuntado(h)
        self.ropa(h)["puesta"]["calzado" if x.get("tipo") == "calzado" else "ropa"] = x["id"]
        textos = []
        if estrena:
            etapa = p.fam_etapa(h)["id"]
            if etapa == "adolescente" and random.random() * 100 < AJ("adolescente_no_gusta_pct"):
                textos.append(_h("frases_no_gusta", h, prenda=x["nombre"]))
            else:
                h["carino"] = min(100.0, _n(h.get("carino"), 50) + AJ("carino_estrenar"))
                if AJ("animo_estrenar"):
                    p.cambiar_animo(AJ.entero("animo_estrenar"))
                textos.append(_h("frases_estrena_bebe" if etapa == "bebe" else "frases_estrena", h, prenda=x["nombre"]))
                p.son("bebe_balbuceo" if etapa == "bebe" else "nino_risa", cat="interfaz", vol=0.5)
        else:
            textos.append(_h("frases_viste", h, prenda=x["nombre"]))
        if self.conjuntado(h) and not antes:
            h["carino"] = min(100.0, _n(h.get("carino"), 50) + AJ("carino_conjunto"))
            textos.append(_h("frases_conjunto", h))
        return True, " ".join(t for t in textos if t)

    # ------------------------------------------------------------------ al crecer
    def _al_dia(self, dia=None):
        if not self.activa():
            return
        p = self.p
        for h in p.fam_hijos():
            r = self.ropa(h)
            etapa = p.fam_etapa(h)["id"]
            if r.get("etapa") and r["etapa"] != etapa and (r["armario"] or r["puesta"]):
                valen = {x["id"] for x in prendas() if etapa in (x.get("etapas") or [])}
                r["puesta"] = {k: v for k, v in r["puesta"].items() if v in valen}
                if not p.fam_es_adulto(h):
                    p.decir(_h("frases_pequena", h))
            r["etapa"] = etapa

    # ------------------------------------------------------------------ los menús
    def _lista(self, h, refrescar_fuera, solo_suya=False):
        p = self.p
        app = p.app

        def hacer(x):
            def f():
                ok, t = (self.vestir if solo_suya else self.comprar)(h, x)
                if t:
                    app.decir(t + " " + self.lleva_txt(h).capitalize() + ".", True)
                if ok:
                    m.refrescar(False)
                    refrescar_fuera()
            return f

        def texto(x):
            puesta = x.get("id") in self.ropa(h)["puesta"].values()
            est = ESTILOS[x["estilo"]] if x.get("estilo") in ESTILOS else ""
            base = x["nombre"] if solo_suya else tr("{nombre}: {e} euros").format(nombre=x["nombre"], e=int(_n(x.get("precio"), 0)))
            extra = tr(", la lleva puesta") if puesta else (tr(", ya es suya: se la pones gratis") if self.suya(h, x) and not solo_suya else "")
            return base.capitalize() + (", " + tr("calzado") if x.get("tipo") == "calzado" else "") + (", " + est if est else "") + extra

        def ops():
            cosas = [x for x in self.de_su_edad(h) if not solo_suya or self.suya(h, x)]
            lista = [Opcion(lambda x=x: texto(x), hacer(x), callado=True,
                            ayuda=tr("Lo que es suyo se lo pones gratis. Si la ropa y el calzado van del mismo estilo, va conjuntado.")) for x in cosas]
            if not lista:
                lista.append(Opcion(tr("No tiene ropa de su edad: cómprasela en una tienda de ropa"), ayuda=tr("En las tiendas de ropa, Ropa para tus hijos.")))
            lista.append(Opcion(lambda: self.lleva_txt(h).capitalize(), ayuda=tr("Cómo va vestido ahora.")))
            lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve atrás. También sirve Escape.")))
            return lista
        n = h.get("nombre") or tr("tu bebé")
        m = Menu(app, (tr("Vestir a {n}") if solo_suya else tr("Ropa para {n}")).format(n=n), ops)
        app.abrir(m)

    def opciones_tienda(self, refrescar=lambda: None):
        """En las tiendas de ropa: comprarle ropa a cada hijo que no sea adulto."""
        p = self.p
        if not self.activa():
            return []
        hijos = [h for h in p.fam_hijos() if not p.fam_es_adulto(h)]
        if not hijos:
            return []

        def abrir():
            if len(hijos) == 1:
                self._lista(hijos[0], refrescar)
                return
            app = p.app

            def ops():
                return [Opcion(lambda h=h: tr("{n}, {edad}: {lleva}").format(n=h.get("nombre") or tr("tu bebé"), edad=p.fam_edad_txt(h), lleva=self.lleva_txt(h)),
                               lambda h=h: self._lista(h, refrescar), ayuda=tr("Su ropa y su calzado, de su edad, con su precio."))
                        for h in hijos] + [Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve atrás. También sirve Escape."))]
            m = Menu(app, tr("Ropa para tus hijos"), ops)
            app.abrir(m)
        return [Opcion(tr("Ropa para tus hijos"), abrir,
                       ayuda=tr("Ropa y calzado de su edad, para el bebé, el niño o el adolescente, cada cosa con su estilo. Lo que compras es suyo: en casa le vistes con ello gratis. "
                                "Al cambiar de etapa se le queda pequeña."))]

    def opciones_hijo(self, h, en_casa, refrescar):
        """En el menú de tu hijo: cómo va vestido y, en casa, vestirle con lo suyo."""
        p = self.p
        if not self.activa() or p.fam_es_adulto(h) or not p.fam_contigo(h):
            return []
        if en_casa:
            return [Opcion(lambda: tr("Vestir a {n}: {lleva}").format(n=h.get("nombre") or tr("tu bebé"), lleva=self.lleva_txt(h)),
                           lambda: self._lista(h, refrescar, solo_suya=True),
                           ayuda=tr("Le pones lo que ya es suyo, sin pagar. La ropa nueva se compra en las tiendas de ropa, en Ropa para tus hijos."))]
        return [Opcion(lambda: tr("Su ropa: {lleva}").format(lleva=self.lleva_txt(h)),
                       ayuda=tr("Se le viste en casa. La ropa nueva se compra en las tiendas de ropa, en Ropa para tus hijos."))]


def opciones(si_no, depende=None):
    return [
        si_no("ropa_hijos", tr("Ropa para tus hijos"),
              tr("Con sí, que es lo de serie, en las tiendas de ropa puedes comprar ropa y calzado de su edad para tus hijos, del bebé al adolescente, cada cosa con su estilo, "
                 "y en casa vestirles con lo suyo. Estrenar les hace ilusión, ir conjuntados un poco más, y al cambiar de etapa la ropa se les queda pequeña. "
                 "Con no, no aparece."), depende=depende),
    ]
