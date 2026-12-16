"""Recuperar un sitio abandonado (1.8.3). Opción «Recuperar sitios abandonados» (Opciones, Golpes, oficios y encargos),
sí de serie.

Hay sitios olvidados de la ciudad (un camping de la costa, una cala, un cine viejo...) que se pueden recuperar. En el móvil,
Encargos y oficios, Sitios abandonados, el GPS te lleva. Primero se limpia: los escombros suenan esparcidos por el sitio y
se quitan uno a uno con Intro a su lado. Luego cada fase pide un lote de cosas (madera, pescado, piezas del desguace...),
que se consiguen en las tiendas y lugares de su tipo (sale la opción en su menú mientras te hagan falta), y se entregan en
el sitio, con Intro junto a él. Lo que suena allí va cambiando con cada fase: el viento y la chapa suelta, las obras, la
música, la gente. Al acabar, la inauguración: desde entonces da ingresos cada día (se recogen en el sitio) y los clientes
dejan reseñas que se leen en voz alta al llegar o desde el móvil. Igual para protagonistas hombres y mujeres. En un
servidor en línea no hay sitios que recuperar.

Los números y las frases (sección sitios_recuperar), los sitios con sus fases, sus sonidos y sus reseñas
(sitios_abandonados) y las cosas que piden (materiales_sitio) están en data/datos/golpes_oficios.json.
"""
import math
import random

from . import contenido
from .i18n import tr
from .ajustes import Ajustes, quien_es
from . import golpes_comun as C

AJ = Ajustes("sitios_recuperar", {
    "radio": 30, "escombros": 6, "escombro_min": 6, "escombro_max": 22, "resena_dias": 2, "resenas_max": 12, "prestigio": 3, "animo": 10,
    "caja_max_dias": 7, "horas_entregar": 1, "donde_max": 3,
}, {
    "frases_llegar": [tr("{sitio}. {desc}")],
    "frases_limpiar": [tr("Primero hay que limpiar: quedan {n} montones de escombros. Suenan donde están; Intro junto a cada uno.")],
    "frases_escombro": [tr("Quitas un montón de escombros. Quedan {n}.")],
    "frases_limpio": [tr("¡Limpio! Ahora se puede empezar a arreglar: {fase}.")],
    "frases_fase": [tr("Siguiente fase, {fase}: hace falta {pide}.")],
    "frases_entregar": [tr("Entregas {cosas}.")],
    "frases_fase_hecha": [tr("{fase}: hecho. {frase}")],
    "frases_inauguracion": [tr("¡Inauguración de {sitio}! Cortas la cinta entre aplausos. A partir de hoy da ingresos cada día.")],
    "frases_caja": [tr("Recoges la caja de {sitio}: {euros} euros.")],
    "frases_resena": [tr("Reseña de {quien}: {texto}")],
    "frases_conseguir": [tr("Consigues {cosa} para {sitio}. Llevas {n} de {total}.")],
    "frases_donde": [tr("Se consigue en: {donde}.")],
}, cero=("prestigio", "animo", "resena_dias", "horas_entregar", "donde_max"))

# {"id", "nombre", "lugar" (el lugar junto al que está), "desc", "escombros", "sonido_abandonado", "fases": [{"nombre", "pide"
# («material=cantidad»), "frase", "sonido"}], "sonido_abierto", "ingresos", "resenas", "quienes"}
SITIOS_SERIE = [
    {"id": "camping_faro", "nombre": tr("El camping del faro"), "lugar": "faro", "desc": tr("Parcelas comidas por la maleza, una caseta sin tejado y un letrero que cuelga de un clavo."),
     "escombros": 6, "sonido_abandonado": "go_abandonado", "sonido_abierto": "musica_local", "ingresos": 120,
     "fases": [{"nombre": tr("las parcelas"), "pide": ["madera=3"], "frase": tr("Ya se oyen martillos y una radio de obra."), "sonido": "go_obras"}],
     "resenas": [tr("Dormir oyendo el mar no tiene precio. Volveremos.")], "quienes": ["Nuria", "Tomás"]},
]
MATERIALES_SERIE = [{"id": "madera", "nombre": tr("tablones de madera"), "precio": 20, "tipos": ["tienda"], "lugares": ["ferreteria"]}]
SITIOS = [dict(x) for x in SITIOS_SERIE]
MATERIALES = [dict(x) for x in MATERIALES_SERIE]


def configurar(d):
    v = [x for x in d.get("sitios_abandonados", []) if isinstance(x, dict) and x.get("id") and x.get("nombre") and x.get("lugar")]
    SITIOS[:] = v or [dict(x) for x in SITIOS_SERIE]
    v = [x for x in d.get("materiales_sitio", []) if isinstance(x, dict) and x.get("id") and x.get("nombre")]
    MATERIALES[:] = v or [dict(x) for x in MATERIALES_SERIE]


def activo(p):
    return bool(p.cfg["sitios_abandonados"]) and contenido.permite(p, "sitios_abandonados")


def material(ident):
    return C.por_id(MATERIALES, ident)


def fases(s):
    return [f for f in s.get("fases", []) if isinstance(f, dict)]


def se_vende_en(mt, l):
    """¿Se consigue ese material en ese lugar? En los de sus tipos («tienda») y en los que nombra («ferreteria»)."""
    return l.tipo in C.textos(mt.get("tipos")) or l.id in C.textos(mt.get("lugares"))


def pide(f):
    return {k: int(v) for k, v in C.pares(f.get("pide")).items() if material(k) and v > 0}


def cosas_txt(lote):
    return C.lista_txt(tr("{n} de {m}").format(n=n, m=material(k)["nombre"]) for k, n in lote.items() if material(k))


class Sitios:
    """Mixin de Partida."""

    def sit(self, sid):
        d = C.estado(self, "sitios", sitios={})
        e = d["sitios"].get(sid)
        if not isinstance(e, dict):
            e = d["sitios"][sid] = {"empezado": False, "quitados": 0, "fase": 0, "entregado": {}, "abierto": 0, "caja": 0, "resenas": [], "pos": [], "dicho": -1}
        return e

    def sit_etapa(self, s):
        """limpiar, fase (con su número), o abierto."""
        e = self.sit(s["id"])
        if e["abierto"]:
            return "abierto"
        if e["quitados"] < int(C.num(s.get("escombros"), AJ("escombros"))):
            return "limpiar"
        return "fase"

    def sit_fase(self, s):
        e = self.sit(s["id"])
        fs = fases(s)
        return fs[e["fase"]] if self.sit_etapa(s) == "fase" and e["fase"] < len(fs) else None

    def sit_falta(self, s):
        """Lo que falta por entregar en la fase de ahora: {material: cantidad}."""
        f = self.sit_fase(s)
        if f is None:
            return {}
        e = self.sit(s["id"])
        return {k: n - int(e["entregado"].get(k, 0)) for k, n in pide(f).items() if n - int(e["entregado"].get(k, 0)) > 0}

    def sit_sonido(self, s):
        etapa = self.sit_etapa(s)
        if etapa == "abierto":
            return s.get("sonido_abierto") or "musica_local"
        e = self.sit(s["id"])
        if etapa == "fase" and e["fase"] > 0:
            return (fases(s)[e["fase"] - 1].get("sonido") or "go_obras")
        return s.get("sonido_abandonado") or "go_abandonado"

    def actualizar_sitios(self, dt):
        if not activo(self):
            return
        x, y = self.pos()
        for s in SITIOS:
            l = self.lug(s["lugar"])
            if l is None or l.mapa != self.mundo.id or math.hypot(l.x - x, l.y - y) > AJ("radio") * 3:
                continue
            e = self.sit(s["id"])
            son = self.sit_sonido(s)
            o = next(iter(C.objetos(self, "sitio", sitio=s["id"])), None)
            if o is not None and o.sonido != son and son in self.mez.sonidos:
                if o.canal:
                    o.canal.parar()
                    o.canal = None
                o.sonido = son
            if o is None:
                C.poner(self, "sitio", quien_es(s["nombre"]), l.x + 4, l.y + 4, son, sitio=s["id"])
            if e["empezado"] and self.sit_etapa(s) == "limpiar" and not C.objetos(self, "escombro", sitio=s["id"]):
                n = int(C.num(s.get("escombros"), AJ("escombros")))
                while len(e["pos"]) < n:
                    e["pos"].append(list(C.punto_cerca(self, l.x, l.y, AJ("escombro_min"), AJ("escombro_max"))))
                fuera = e.setdefault("fuera", [])
                for k in range(n):
                    if k in fuera:
                        continue
                    C.poner(self, "escombro", tr("Escombros"), e["pos"][k][0], e["pos"][k][1], "go_escombro", sitio=s["id"], k=k)
            if math.hypot(l.x - x, l.y - y) <= AJ("radio") and e["dicho"] != self.dia and e["abierto"] and e["resenas"]:
                e["dicho"] = self.dia
                self.decir(AJ.frase("frases_resena", quien=e["resenas"][-1][0], texto=quien_es(e["resenas"][-1][1])))

    def sit_escombro(self, o):
        s = C.por_id(SITIOS, o.tag.get("sitio"))
        if o in self.objetos:
            self.objetos.remove(o)
        if s is None:
            return
        e = self.sit(s["id"])
        fuera = e.setdefault("fuera", [])
        if o.tag.get("k") not in fuera:
            fuera.append(o.tag.get("k"))
        e["quitados"] = len(fuera)
        self.son("basura_chatarra", xy=(o.x, o.y))
        self.pasar_horas(0.1)
        n = int(C.num(s.get("escombros"), AJ("escombros"))) - e["quitados"]
        if n > 0:
            return self.decir(AJ.frase("frases_escombro", n=n))
        f = fases(s)
        self.son("go_obras", cat="interfaz", vol=0.5)
        if f:
            self.decir(AJ.frase("frases_limpio", fase=quien_es(f[0].get("nombre", ""))) + " " + AJ.frase("frases_fase", fase=quien_es(f[0].get("nombre", "")), pide=cosas_txt(pide(f[0])))
                       + donde_frase(self, s, pide(f[0])), True)
        else:
            self._sit_inaugurar(s)

    def sit_menu(self, o):
        """Intro junto al sitio."""
        s = C.por_id(SITIOS, o.tag.get("sitio"))
        if s is not None:
            menu_sitio(self, s)

    def sit_entregar(self, s):
        e = self.sit(s["id"])
        d = C.estado(self, "sitios", materiales={})
        mats = d.setdefault("materiales", {})
        falta = self.sit_falta(s)
        lote = {k: min(n, int(mats.get(s["id"] + ":" + k, 0))) for k, n in falta.items()}
        lote = {k: n for k, n in lote.items() if n > 0}
        if not lote:
            self.app.son("error")
            return self.decir(tr("No llevas nada de lo que hace falta. Falta {c}.").format(c=cosas_txt(falta)) + donde_frase(self, s, falta), True)
        for k, n in lote.items():
            mats[s["id"] + ":" + k] = int(mats.get(s["id"] + ":" + k, 0)) - n
            e["entregado"][k] = int(e["entregado"].get(k, 0)) + n
        self.son("carga_cajas", cat="interfaz")
        if AJ("horas_entregar"):
            self.pasar_horas(AJ("horas_entregar"))
        t = AJ.frase("frases_entregar", cosas=cosas_txt(lote))
        if not self.sit_falta(s):
            f = self.sit_fase(s)
            e["fase"] += 1
            e["entregado"] = {}
            t += " " + AJ.frase("frases_fase_hecha", fase=quien_es(f.get("nombre", "")).capitalize(), frase=quien_es(f.get("frase", "")))
            sig = self.sit_fase(s)
            if sig is None:
                self.decir(t, True)
                return self._sit_inaugurar(s)
            t += " " + AJ.frase("frases_fase", fase=quien_es(sig.get("nombre", "")), pide=cosas_txt(pide(sig))) + donde_frase(self, s, pide(sig))
        else:
            t += " " + tr("Aún falta {c}.").format(c=cosas_txt(self.sit_falta(s))) + donde_frase(self, s, self.sit_falta(s))
        self.decir(t, True)

    def _sit_inaugurar(self, s):
        e = self.sit(s["id"])
        e["abierto"] = self.dia
        self.son("inauguracion", cat="interfaz")
        self.j.stats["sitios_recuperados"] = self.j.stats.get("sitios_recuperados", 0) + 1
        if AJ("prestigio"):
            self.cambiar_ciudadania(AJ("prestigio"))
        if AJ("animo"):
            self.cambiar_animo(AJ.entero("animo"))
        self.decir(AJ.frase("frases_inauguracion", sitio=quien_es(s["nombre"])), True)

    def dia_sitios(self):
        """A medianoche: los sitios abiertos ganan su caja y, cada pocos días, alguien deja una reseña."""
        if not activo(self):
            return
        for s in SITIOS:
            e = self.sit(s["id"])
            if not e["abierto"]:
                continue
            ing = C.num(s.get("ingresos"), 100)
            e["caja"] = min(int(e["caja"]) + int(round(ing * random.uniform(0.7, 1.3))), int(ing * AJ("caja_max_dias")))
            if AJ.entero("resena_dias") and (self.dia - int(e["abierto"])) % AJ.entero("resena_dias") == 0 and C.textos(s.get("resenas")):
                quien = random.choice(C.textos(s.get("quienes")) or ["Ana", "Luis"])
                e["resenas"].append([quien, random.choice(C.textos(s.get("resenas")))])
                del e["resenas"][:-AJ.entero("resenas_max")]


def menu_sitio(p, s):
    from .menus import Menu, Opcion
    app = p.app
    e = p.sit(s["id"])

    def titulo():
        return quien_es(s["nombre"]) + ". " + estado_txt(p, s)

    def ops():
        lista = [Opcion(quien_es(s.get("desc", "")) or quien_es(s["nombre"]), ayuda=tr("Cómo es el sitio. Es solo para leer."))]
        etapa = p.sit_etapa(s)
        if not e["empezado"]:
            def empezar():
                e["empezado"] = True
                app.cerrar(m)
                p.decir(AJ.frase("frases_limpiar", n=int(C.num(s.get("escombros"), AJ("escombros")))), True)
            lista.append(Opcion(tr("Ponerte a recuperarlo"), empezar, ayuda=tr("Primero hay que quitar los escombros: suenan donde están. Luego cada fase pide un lote de cosas.")))
        elif etapa == "limpiar":
            lista.append(Opcion(tr("Quedan escombros por quitar: suenan alrededor. Intro junto a cada montón"),
                                ayuda=tr("Cada montón suena en un punto del sitio: acércate y pulsa Intro para quitarlo.")))
        elif etapa == "fase":
            lista.append(Opcion(tr("Entregar lo que llevas para {f}").format(f=quien_es(p.sit_fase(s).get("nombre", ""))), lambda: (p.sit_entregar(s), m.refrescar(False)),
                                ayuda=lambda: tr("Falta {c}.").format(c=cosas_txt(p.sit_falta(s))) + donde_frase(p, s, p.sit_falta(s))))
        else:
            if e["caja"]:
                def recoger():
                    n = int(e["caja"])
                    e["caja"] = 0
                    p.dar_dinero(n)
                    p.decir(AJ.frase("frases_caja", sitio=quien_es(s["nombre"]), euros=n), True)
                    m.refrescar(False)
                lista.append(Opcion(tr("Recoger la caja: {e}").format(e=C.euros(e["caja"])), recoger,
                                    ayuda=tr("Recoges el dinero de la caja del sitio y pasa a tu bolsillo.")))
            for quien, texto in reversed(e["resenas"][-5:]):
                lista.append(Opcion(AJ.frase("frases_resena", quien=quien, texto=quien_es(texto)),
                                    ayuda=tr("Una reseña de un cliente del sitio.")))
        return lista
    m = Menu(app, titulo, ops)
    app.abrir(m)


def donde_lugares(p, s, cosa):
    """Los sitios donde se consigue esa cosa, los más cercanos al sitio abandonado primero (los de otra localidad, al
    final), tantos como diga «donde_max»."""
    mt, tope = material(cosa), AJ.entero("donde_max")
    if not mt or tope <= 0:
        return []
    propios = C.textos(mt.get("lugares"))
    junto = p.lug(s.get("lugar"))
    lugares = [l for m in p.mapas.values() for l in m.lugares.values() if se_vende_en(mt, l)]
    if junto is not None:                  # en su localidad, primero los que nombra el material; luego, de más cerca a más lejos
        lugares.sort(key=lambda l: (l.mapa != junto.mapa, l.id not in propios,
                                    math.hypot(l.x - junto.x, l.y - junto.y) if l.mapa == junto.mapa else 0.0))
    return lugares[:tope]


def donde_txt(p, s, falta):
    """Dónde se consigue cada cosa que falta: «rollos de tela, en Modas Carmela o Boutique Las Torres; ...». Un sitio de
    otra localidad lleva su nombre detrás."""
    partes = []
    for k in falta:
        nombres = [p.nombre_lugar(l) for l in donde_lugares(p, s, k)]
        if nombres:
            partes.append(tr("{cosa}, en {sitios}").format(cosa=material(k)["nombre"], sitios=_o_txt(nombres)))
    return "; ".join(partes)


def _o_txt(nombres):
    return nombres[0] if len(nombres) == 1 else tr("{a} o {b}").format(a=", ".join(nombres[:-1]), b=nombres[-1])


def donde_frase(p, s, falta):
    """« Se consigue en: ...», para decirlo cada vez que se pide algo; vacío si no hay dónde (o la frase está vacía)."""
    donde = donde_txt(p, s, falta)
    return (" " + AJ.frase("frases_donde", donde=donde)) if donde and AJ.lista("frases_donde") else ""


def estado_txt(p, s):
    e = p.sit(s["id"])
    etapa = p.sit_etapa(s)
    if not e["empezado"]:
        return tr("Abandonado.")
    if etapa == "limpiar":
        return tr("Limpiando: quedan {n} montones de escombros.").format(n=int(C.num(s.get("escombros"), AJ("escombros"))) - e["quitados"])
    if etapa == "fase":
        return tr("En obras, fase {k} de {t}: {f}. Falta {c}.").format(k=e["fase"] + 1, t=len(fases(s)), f=quien_es(p.sit_fase(s).get("nombre", "")), c=cosas_txt(p.sit_falta(s)))
    return tr("Abierto desde el día {d}. En la caja hay {e}.").format(d=e["abierto"], e=C.euros(e["caja"]))


def opciones_lugar(p, l):
    """En las tiendas y sitios que lo venden, conseguir lo que pide un sitio que estás recuperando."""
    from .menus import Opcion
    if not activo(p):
        return []
    d = C.estado(p, "sitios", materiales={})
    mats = d.setdefault("materiales", {})
    ops = []
    for s in SITIOS:
        if not p.sit(s["id"])["empezado"]:
            continue
        for k, n in p.sit_falta(s).items():
            mt = material(k)
            ya = int(mats.get(s["id"] + ":" + k, 0))
            if not mt or not se_vende_en(mt, l) or ya >= n:
                continue

            def comprar(s=s, k=k, mt=mt, n=n):
                ya = int(mats.get(s["id"] + ":" + k, 0))
                if ya >= n:
                    return p.decir(tr("Ya llevas todo lo que hace falta de eso."), True)
                if p.pagar(int(C.num(mt.get("precio"), 20))):
                    mats[s["id"] + ":" + k] = ya + 1
                    p.son("recoger", cat="interfaz")
                    p.decir(AJ.frase("frases_conseguir", cosa=mt["nombre"], sitio=quien_es(s["nombre"]), n=ya + 1, total=n), True)
            ops.append(Opcion(lambda s=s, k=k, mt=mt, n=n: tr("Conseguir {c} para {s}: {e}. Llevas {y} de {n}").format(c=mt["nombre"], s=quien_es(s["nombre"]),
                                                                                                                 e=C.euros(C.num(mt.get("precio"), 20)), y=int(mats.get(s["id"] + ":" + k, 0)), n=n), comprar,
                              ayuda=tr("Lo llevas contigo hasta el sitio y lo entregas allí con Intro.")))
    return ops


def menu_movil(p):
    from .menus import Menu, Opcion
    app = p.app

    def ops():
        lista = []
        for s in SITIOS:
            l = p.lug(s["lugar"])
            if l is None:
                continue
            lista.append(Opcion(tr("{s}, junto a {l}: {e}").format(s=quien_es(s["nombre"]), l=p.nombre_lugar(l), e=estado_txt(p, s)),
                                (lambda l=l: (app.cerrar(m), p.gps_a_lugar(l))), ayuda=tr("Intro marca el sitio en el GPS. Allí, Intro junto a él abre lo que se puede hacer.")))
        return lista or [Opcion(tr("No hay sitios abandonados"))]
    m = Menu(app, tr("Sitios abandonados"), ops)
    app.abrir(m)
