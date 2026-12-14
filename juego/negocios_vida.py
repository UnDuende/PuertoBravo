"""Tus negocios con gente, especialidad y barrio, y cómo te ven (1.8.5, del estudio de otros juegos accesibles). Opción
«negocios_vida» (Opciones, Vida, reputación y consecuencias).

- La plantilla con nombres: los empleados de cada negocio tuyo tienen nombre y ánimo. De vez en cuando alguno falta ese
  día y el negocio da algo menos; con el ánimo bajo, faltan más. Una paga extra les sube el ánimo.
- La especialidad: un negocio de nivel 3 o más elige hacia dónde va. Clientela fina (da más si tienes prestigio),
  popular (da algo más y el barrio te quiere un poco más cada día) o de noche (da más, pero a veces hay jaleo y multa).
- El nivel del barrio: abandonado, humilde, normal o próspero, según su lealtad, si es tuyo, y tus negocios en él. Los
  negocios de un barrio próspero dan más; los de uno abandonado, menos.
- Cómo te ven: en el móvil, tu prestigio, tu fama, cada banda, cada barrio y tus rivales, en una lista.
- Alguien que echas de tu banda puede volver como rival, con su nombre, y acordarse de ti.

Subsistema p.sis.negocios; el estado en j.negocios_vida (estado_evolucion.py). Los números, las especialidades y las
frases, en los datos (evolucion.json, secciones negocios_vida y especialidades_negocio) y en el editor.
"""
import random

from . import contenido
from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar
from . import gente, prestigio_vivo, rivales
from .menus import Menu, Opcion
from .gente import BANDAS

AJ = Ajustes("negocios_vida", {
    "falta_pct": 3, "falta_animo_bajo": 8, "falta_resta": 10, "paga_precio": 60, "paga_animo": 20, "animo_baja_dia": 2, "especialidad_nivel": 3,
    "barrio_abandonado": 90, "barrio_humilde": 95, "barrio_prospero": 110, "rival_pct": 35, "rival_lealtad": 40,
}, {
    "frases_falta": [tr("Hoy falta {n} en {lugar}: da algo menos.")],
    "frases_paga": [tr("Das una paga extra a la plantilla de {lugar}. Se nota el buen ambiente.")],
    "frases_especialidad": [tr("{lugar} se especializa: {e}.")],
    "frases_jaleo": [tr("Jaleo de madrugada en {lugar}: multa de {e} euros.")],
}, cero=("falta_pct", "falta_animo_bajo", "rival_pct"))

ESPECIALIDADES_SERIE = [
    {"id": "fina", "nombre": tr("clientela fina"), "ingreso_pct": 20, "prestigio_min": 50, "sin_prestigio_pct": 5, "lealtad_dia": 0, "jaleo_pct": 0, "multa": 0,
     "desc": tr("Da un veinte por ciento más si tienes prestigio; si no, poco más.")},
    {"id": "popular", "nombre": tr("popular, para el barrio"), "ingreso_pct": 10, "prestigio_min": 0, "sin_prestigio_pct": 10, "lealtad_dia": 0.3, "jaleo_pct": 0, "multa": 0,
     "desc": tr("Da algo más y el barrio te quiere un poco más cada día.")},
    {"id": "noche", "nombre": tr("de noche"), "ingreso_pct": 25, "prestigio_min": 0, "sin_prestigio_pct": 25, "lealtad_dia": 0, "jaleo_pct": 5, "multa": 300,
     "desc": tr("Da bastante más, pero a veces hay jaleo de madrugada y multa.")},
]
_DATOS = {"esp": [dict(x) for x in ESPECIALIDADES_SERIE]}


def configurar(d):
    v = [x for x in d.get("especialidades_negocio", []) if isinstance(x, dict) and x.get("id")]
    _DATOS["esp"] = v or [dict(x) for x in ESPECIALIDADES_SERIE]


def especialidades():
    return _DATOS["esp"]


def activo(p):
    try:
        return bool(p.cfg["negocios_vida"]) and contenido.permite(p, "negocios_vida")
    except (KeyError, TypeError, AttributeError):
        return True


@registrar
class Negocios(Subsistema):
    nombre = "negocios"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    # ------------------------------------------------------------------ la plantilla
    def plantilla(self, l):
        """Los empleados con nombre de un negocio tuyo, tantos como tiene (honrado.hon_emp)."""
        st = self.j.negocios_vida
        n = int(self.p.hon_emp(l).get("emp", 0)) if hasattr(self.p, "hon_emp") else 0
        lista = st.plantilla.setdefault(l.id, [])
        rng = random.Random(f"plantilla:{getattr(self.p.j, 'semilla', 0)}:{l.id}:{len(lista)}")
        while len(lista) < n:
            g = rng.choice("hm")
            lista.append({"n": rng.choice(gente.nombres(g) or ["Ana"]), "g": g, "turno": "noche" if len(lista) % 2 else "dia", "animo": 70})
        del lista[n:]
        return lista

    def plantilla_txt(self, l):
        lista = self.plantilla(l)
        if not lista:
            return tr("Sin empleados.")
        return "; ".join(tr("{n}, turno de {t}, ánimo {a}").format(n=e["n"], t=tr("día") if e["turno"] == "dia" else tr("noche"), a=e["animo"]) for e in lista) + "."

    # ------------------------------------------------------------------ la especialidad y el barrio
    def especialidad(self, l):
        eid = self.j.negocios_vida.especialidad.get(getattr(l, "id", ""))
        return next((e for e in especialidades() if e["id"] == eid), None)

    def nivel_barrio(self, b):
        """(nombre, factor) del barrio: abandonado, humilde, normal o próspero."""
        p = self.p
        lealtad = 50.0
        try:
            lealtad = float(p.rec()["barrios"].get(b, {}).get("lealtad", 50.0)) if b in p.j.territorios else 40.0
        except (AttributeError, KeyError, IndexError, TypeError, ValueError):
            pass
        tuyos = sum(1 for lid in p.j.propiedades if p.lugares.get(lid) is not None and p.lugares[lid].tipo == "negocio" and p.sis.apagones._barrio_de(p.lugares[lid]) == b)
        puntos = lealtad + 8 * tuyos
        if puntos < 25:
            return tr("abandonado"), AJ("barrio_abandonado") / 100.0
        if puntos < 45:
            return tr("humilde"), AJ("barrio_humilde") / 100.0
        if puntos < 75:
            return tr("normal"), 1.0
        return tr("próspero"), AJ("barrio_prospero") / 100.0

    def factor(self, l):
        """Lo que multiplica lo que da un negocio tuyo esta medianoche (partida._cobrar_negocios)."""
        p = self.p
        if not activo(p):
            return 1.0
        f = 1.0
        e = self.especialidad(l)
        if e:
            f *= 1 + (e["ingreso_pct"] if p.j.ciudadania >= e.get("prestigio_min", 0) else e.get("sin_prestigio_pct", 0)) / 100.0
        f *= self.nivel_barrio(p.sis.apagones._barrio_de(l))[1]
        faltan = self.j.negocios_vida.faltan.get(l.id, 0)
        f *= max(0.0, 1 - faltan * AJ("falta_resta") / 100.0)
        return f * p.sis.plantilla_oficina.factor(l)            # la gente que manda la Oficina de Empleo (plantilla_oficina.py)

    # ------------------------------------------------------------------ cada día
    def _al_dia(self, dia):
        p, st = self.p, self.j.negocios_vida
        st.faltan = {}
        if not activo(p):
            return
        for lid in list(p.j.propiedades):
            l = p.lugares.get(lid)
            if l is None or l.tipo != "negocio":
                continue
            for e in self.plantilla(l):
                e["animo"] = max(0, int(e["animo"]) - AJ.entero("animo_baja_dia"))
                prob = AJ("falta_pct") + (AJ("falta_animo_bajo") if e["animo"] < 30 else 0)
                if random.random() * 100 < prob:
                    st.faltan[lid] = st.faltan.get(lid, 0) + 1
                    p.decir(AJ.frase("frases_falta", n=e["n"], lugar=l.nombre))
            esp = self.especialidad(l)
            if esp and esp.get("lealtad_dia"):
                try:
                    b = p.sis.apagones._barrio_de(l)
                    if b in p.j.territorios:
                        bb = p.rec()["barrios"].setdefault(b, {})
                        bb["lealtad"] = min(100.0, float(bb.get("lealtad", 50.0)) + float(esp["lealtad_dia"]))
                except (AttributeError, KeyError, IndexError, TypeError, ValueError):
                    pass
            if esp and esp.get("jaleo_pct") and random.random() * 100 < float(esp["jaleo_pct"]):
                multa = int(esp.get("multa", 0))
                p.j.dinero = max(0, p.j.dinero - multa)
                p.decir(AJ.frase("frases_jaleo", lugar=l.nombre, e=multa))

    # ------------------------------------------------------------------ en el negocio
    def opciones_lugar(self, l):
        p = self.p
        if not activo(p) or getattr(l, "tipo", "") != "negocio" or l.id not in p.j.propiedades:
            return []
        ops = []
        nombre_b, _ = self.nivel_barrio(p.sis.apagones._barrio_de(l))
        if self.plantilla(l):
            def paga():
                if not p.pagar(AJ.entero("paga_precio") * len(self.plantilla(l))):
                    return
                for e in self.plantilla(l):
                    e["animo"] = min(100, int(e["animo"]) + AJ.entero("paga_animo"))
                p.son("dinero", cat="interfaz")
                p.app.decir(AJ.frase("frases_paga", lugar=l.nombre), True)
            ops += [Opcion(lambda: tr("Tu plantilla: ") + self.plantilla_txt(l), ayuda=tr("Con el ánimo bajo faltan más al trabajo, y el día que falta alguien el negocio da algo menos.")),
                    Opcion(tr("Paga extra a la plantilla: {e} euros por cabeza").format(e=AJ.entero("paga_precio")), paga, ayuda=tr("Pagas una paga extra a cada persona de la plantilla de este negocio: sube su ánimo y trabaja mejor."))]
        ops.append(Opcion(tr("El barrio: {n}").format(n=nombre_b), ayuda=tr("Abandonado, humilde, normal o próspero, según su lealtad y tus negocios en él. En un barrio próspero, tus negocios dan más.")))
        nivel = int(p.hon_emp(l).get("nivel", 1)) if hasattr(p, "hon_emp") else 1
        esp = self.especialidad(l)
        if nivel >= AJ("especialidad_nivel") or esp:
            def elegir():
                def poner(e):
                    def g():
                        self.j.negocios_vida.especialidad[l.id] = e["id"]
                        app.cerrar(mm)
                        p.app.decir(AJ.frase("frases_especialidad", lugar=l.nombre, e=e["nombre"]), True)
                    return g
                app = p.app
                mm = Menu(app, tr("La especialidad de {l}").format(l=l.nombre),
                          [Opcion(str(e["nombre"]).capitalize(), poner(e), ayuda=e.get("desc", "")) for e in especialidades()] + [Opcion(tr("Volver"), lambda: app.cerrar(mm))])
                app.abrir(mm)
            ops.append(Opcion(lambda: tr("Especialidad: {e}. Intro para cambiarla").format(e=(self.especialidad(l) or {}).get("nombre", tr("ninguna"))), elegir,
                              ayuda=tr("Hacia dónde va el negocio: clientela fina, popular o de noche. Cada una da distinto.")))
        else:
            ops.append(Opcion(tr("Especialidad: al llegar al nivel {n}").format(n=AJ.entero("especialidad_nivel")), ayuda=tr("Mejora el negocio para poder especializarlo.")))
        return ops

    # ------------------------------------------------------------------ cómo te ven
    def como_te_ven(self):
        p = self.p
        j = p.j
        out = [tr("Prestigio entre los vecinos: {cifra}.").format(cifra=prestigio_vivo.cifra(p)), tr("Fama en la calle: {n} de 100.").format(n=int(j.reputacion or 0))]
        for banda, v in sorted((j.rep_bandas or {}).items()):
            try:
                out.append(tr("{b}: {t}.").format(b=banda, t=p.rep_banda_txt(banda)))
            except (AttributeError, KeyError, IndexError, TypeError, ValueError):
                out.append(tr("{b}: {v}.").format(b=banda, v=int(v)))
        for b in getattr(p.mundo, "barrios", []):
            if b["id"] in j.territorios:
                out.append(tr("{b}, tuyo, barrio {n}.").format(b=b["nombre"], n=self.nivel_barrio(b["id"])[0]))
        try:
            for r in p.rv_lista()[:5]:
                out.append(tr("Rival: {t}").format(t=p.rv_txt(r)))
        except (AttributeError, KeyError, IndexError, TypeError, ValueError):
            pass
        return out

    def menu_como_te_ven(self):
        app = self.p.app
        ops = [Opcion(t, ayuda=tr("Una parte de cómo te ve la gente: prestigio, fama, bandas, barrios y rivales.")) for t in self.como_te_ven()] + [Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Una parte de cómo te ve la gente: prestigio, fama, bandas, barrios y rivales."))]
        m = Menu(app, tr("Cómo te ven"), ops)
        app.abrir(m)

    def opciones_movil(self, Opcion):
        return [Opcion(tr("Cómo te ven: prestigio, fama, bandas, barrios y rivales"), self.menu_como_te_ven,
                       ayuda=tr("Todo lo que piensa de ti la ciudad, en una lista."))]

    # ------------------------------------------------------------------ quien echas
    def echado(self, f):
        """golpes.menu_miembro, al echar a alguien: puede volver como rival y acordarse de ti."""
        p = self.p
        if not activo(p) or not hasattr(p, "rv_crear"):
            return
        if rivales.nivel(p) == "nunca" or int(f.get("lealtad", 50)) > AJ("rival_lealtad") or random.random() * 100 >= AJ("rival_pct"):
            return
        banda = random.choice([b["nombre"] for b in BANDAS if b["nombre"] != p.j.banda_nombre] or [""])
        p.rv_crear("banda", f.get("g", "h"), "golpe", p.cm_donde() if hasattr(p, "cm_donde") else "", banda=banda, nombre=f["n"])


def opciones(si_no):
    return [si_no("negocios_vida", tr("Tus negocios con gente, especialidad y barrio"),
                  tr("Con sí, que es lo de serie, los empleados de tus negocios tienen nombre y ánimo, y alguno falta de vez en cuando; un negocio de nivel 3 elige su "
                     "especialidad (clientela fina, popular o de noche); y cada barrio tiene su nivel, de abandonado a próspero, que se nota en lo que dan tus negocios. "
                     "En el móvil, Cómo te ven junta tu prestigio, tu fama, las bandas, tus barrios y tus rivales. Alguien que echas de tu banda puede volver como rival. "
                     "Con no, nada de esto. En un servidor en línea no cuenta."))]
