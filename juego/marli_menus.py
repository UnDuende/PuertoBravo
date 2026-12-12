"""La cabaña de Marli (marli.py): su paisaje de sonido, charlar, las consultas, sus protecciones, lo que le das, las hierbas
del monte, lo que te enseña y lo que preparas, el coqueteo, y Marli en el móvil.

Todo con teclado: los menús de siempre, con F1 en cada opción. El paisaje de sonido de la cabaña (el fuego, algo que hierve,
el viento del monte, las campanillas del alero, la madera que cruje, el búho de noche y lo raro de la madrugada) suena
mientras su menú está abierto y se calla al salir (PaisajeCabana, en app.tareas_fondo).
"""
import random

from . import contenido, joyeria
from . import marli as MR
from .ajustes import quien_es
from .formato import euros
from .i18n import tr
from .menus import Dialogo, Menu, Opcion

FONDO = (("fuego", 0.3), ("cocina_hervir", 0.15), ("amb_montana", 0.25))     # lo que suena siempre dentro
SUELTOS = ("campanilla", "pecio_cruje", "campanilla", "viento_caida")         # de vez en cuando
NOCHE = ("buho",)
TORMENTA = ("trueno",)
MADRUGADA = "sueno_giro"                                                      # lo raro de la madrugada


def tormenta(p):
    return bool(p.lluvia) or p.cl_es("temporal") or p.cl_es("gota_fria")


def hora(p):
    return int(p.reloj // 60) % 24


# ====================================================================== el paisaje de sonido
class PaisajeCabana:
    """Suena mientras el menú de la cabaña está abierto (app.tareas_fondo: un paso por fotograma)."""
    FPS = 60.0

    def __init__(self, p, menu, rng=None):
        self.p, self.menu = p, menu
        self.rng = rng or random.Random()
        self.canales = []
        self.n = 0
        self.proximo = self.FPS * 4
        self.madrugada_dicha = False
        self.sonados = []                       # lo que ha sonado suelto, para las pruebas y para no repetir seguido
        mez = p.app.mez
        for nombre, vol in FONDO + ((("lluvia", 0.25),) if tormenta(p) else ()):
            if nombre in mez.sonidos:
                self.canales.append(mez.sonar(nombre, cat="ambiente", vol=vol, bucle=True))

    def callar(self):
        for c in self.canales:
            if c is not None:
                c.parar()
        self.canales = []

    def paso_fondo(self):
        app = self.p.app
        if self.menu not in app.pila or app.partida is not self.p:
            self.callar()
            return True
        self.n += 1
        if self.n < self.proximo:
            return False
        self.proximo = self.n + self.FPS * self.rng.uniform(6, 14)
        h = hora(self.p)
        opciones = list(SUELTOS) + (list(NOCHE) if self.p.es_noche() else []) + (list(TORMENTA) if tormenta(self.p) else [])
        if 4 <= h < 7 and not self.madrugada_dicha:
            self.madrugada_dicha = True
            nombre = MADRUGADA
            self.p.decir(MR.AJ.frase("frases_amanecer", rng=self.rng))
        else:
            nombre = self.rng.choice(opciones)
        if nombre in app.mez.sonidos:
            app.mez.sonar(nombre, cat="ambiente", vol=0.4, pan=self.rng.uniform(-0.6, 0.6))
        self.sonados.append(nombre)
        return False


# ====================================================================== lo que llevas para ella
def _piedras(p, ref):
    return [x for x in joyeria.estado(p)["piedras"] if isinstance(x, dict) and x.get("piedra") == ref]


def cuantos(p, ing):
    """Cuánto llevas de un ingrediente: hierbas, gramos de metal, piedras de la mina u objetos antiguos de la mochila."""
    clase, ref = ing.get("clase"), ing.get("ref") or ing["id"]
    if clase == "hierba":
        return int(MR.num((p.j.marli.hierbas or {}).get(ing["id"]), 0))
    if clase == "metal":
        return int(MR.num(joyeria.estado(p)["metales"].get(ref), 0))
    if clase == "piedra":
        return len(_piedras(p, ref))
    if clase == "antiguo":
        return sum(1 for x in p.j.mochila if isinstance(x, dict) and x.get("id") == ref)
    return 0


def quitar(p, ing, n):
    clase, ref = ing.get("clase"), ing.get("ref") or ing["id"]
    n = int(n)
    if clase == "hierba":
        st = p.j.marli
        st.hierbas = dict(st.hierbas or {})
        st.hierbas[ing["id"]] = max(0, int(MR.num(st.hierbas.get(ing["id"]), 0)) - n)
    elif clase == "metal":
        met = joyeria.estado(p)["metales"]
        met[ref] = max(0, int(MR.num(met.get(ref), 0)) - n)
    elif clase == "piedra":
        quitar_ = sorted(_piedras(p, ref), key=lambda x: (bool(x.get("tallada")), MR.num(x.get("calidad"))))[:n]
        est = joyeria.estado(p)
        est["piedras"] = [x for x in est["piedras"] if not any(x is q for q in quitar_)]
    elif clase == "antiguo":
        quedan = n
        nueva = []
        for x in p.j.mochila:
            if quedan and isinstance(x, dict) and x.get("id") == ref:
                quedan -= 1
                continue
            nueva.append(x)
        p.j.mochila[:] = nueva


def nombre_cantidad(ing, n):
    if ing.get("clase") == "metal":
        return tr("{n} gramos de {nombre}").format(n=int(n), nombre=ing["nombre"])
    if ing.get("clase") == "hierba":
        return tr("{n} de {nombre}").format(n=int(n), nombre=ing["nombre"])
    return ing["nombre"] if int(n) == 1 else tr("{n} veces {nombre}").format(n=int(n), nombre=ing["nombre"])


def faltan(p, ingredientes):
    """Lo que falta de una lista [{id, cantidad}], dicho; lista vacía si está todo."""
    out = []
    for x in ingredientes or ():
        ing = MR.ficha(p, "marli_ingredientes", x.get("id"))
        if ing is None:
            continue
        falta = int(MR.num(x.get("cantidad"), 1)) - cuantos(p, ing)
        if falta > 0:
            out.append(nombre_cantidad(ing, falta))
    return out


def gastar(p, ingredientes):
    for x in ingredientes or ():
        ing = MR.ficha(p, "marli_ingredientes", x.get("id"))
        if ing is not None:
            quitar(p, ing, MR.num(x.get("cantidad"), 1))


def lista_ingredientes(p, ingredientes):
    nombres = [nombre_cantidad(ing, MR.num(x.get("cantidad"), 1)) for x in ingredientes or ()
               if (ing := MR.ficha(p, "marli_ingredientes", x.get("id"))) is not None]
    return ", ".join(nombres) if nombres else tr("nada")


def _sumar_amistad(p, n):
    st = p.j.marli
    st.amistad = max(0, min(100, int(round(MR.num(st.amistad) + n))))


# ====================================================================== la cabaña
def llegar(p):
    """Lo que pasa al entrar: si es la primera vez, la visita del día y lo que se dice. Devuelve [(clave, índice)] de lo dicho."""
    st = p.j.marli
    dichos = []
    if not st.conocida:
        st.conocida = True
        _sumar_amistad(p, MR.AJ("amistad_conocer"))
        dichos += [("frases_primera", k) for k in range(len(MR.AJ.lista("frases_primera")))]
    elif tormenta(p) and p.es_noche():
        dichos.append(("frases_saludo_tormenta", random.randrange(len(MR.AJ.lista("frases_saludo_tormenta")))))
    elif 4 <= hora(p) < 7:
        dichos.append(("frases_saludo_madrugada", random.randrange(len(MR.AJ.lista("frases_saludo_madrugada")))))
    else:
        dichos.append(("frases_saludo", random.randrange(len(MR.AJ.lista("frases_saludo")))))
    if int(st.ultima_visita) != p.dia:
        st.visitas = int(st.visitas) + 1
        _sumar_amistad(p, MR.AJ("amistad_visita"))
    st.ultima_visita = p.dia
    return dichos


def _escena(p, dichos):
    """Lo dicho, con las grabaciones de Marli si las hay. (texto, voces o None)."""
    textos, grabs = [], []
    for clave, k in dichos:
        crudo = MR.AJ.lista(clave)[k]
        textos.append(MR.huecos(p, crudo))
        grabs.append(MR.voz(p, clave.removeprefix("frases_"), k, 0, crudo))
    return textos, (grabs if any(grabs) else None)


def menu_lugar(p, l):
    app = p.app
    if getattr(p, "en_servidor", False) or not contenido.permite(p, "marli"):
        contenido.puerta(p, "marli")
        return None
    if not MR.activo(p):
        app.son("error")
        app.decir(tr("{nombre}. La puerta está cerrada y la chimenea, apagada: no hay nadie.").format(nombre=l.nombre), True)
        return None
    textos, grabs = _escena(p, llegar(p))
    caja = []                                   # el menú, para las opciones que lo cierran (se crea antes de que exista)
    m = Menu(app, tr("La cabaña de Marli"), lambda: opciones_cabana(p, caja),
             intro=None if grabs else " ".join(textos) + " " + tr("F1 explica cada opción."))
    caja.append(m)
    app.abrir(m)
    if not hasattr(app, "tareas_fondo"):                         # la lista se crea con la primera tarea, como en suenos_noche.py
        app.tareas_fondo = []
    app.tareas_fondo.append(PaisajeCabana(p, m))
    if grabs:
        app.abrir(Dialogo(app, [(tr("Narrador"), t) for t in textos], voces=grabs))
    return m


def opciones_cabana(p, caja):
    """Las opciones de la cabaña; caja[0] es su menú."""
    st = p.j.marli
    cfg = p.cfg
    ops = [Opcion(tr("Charlar con Marli"), lambda: charlar(p), ayuda=tr("Habla de sí misma, de sus opiniones y de algún secreto. Una vez al día, os acerca un poco.")),
           Opcion(tr("Pedirle una consulta"), lambda: menu_consultas(p),
                  ayuda=tr("Que te lea a ti, que te interprete un sueño de tu diario, que te aconseje o que te aclare lo que dicen de ella. Las de pago, una al día.")),
           Opcion(tr("Sus protecciones"), lambda: menu_protecciones(p),
                  ayuda=tr("Las siete protecciones de Marli: lo que hace cada una, lo que pide y si te la puede dar ya. F1 en cada una lo explica.")),
           Opcion(tr("Darle algo de lo que llevas"), lambda: menu_dar(p),
                  ayuda=tr("Le interesan los minerales y las piedras de la mina, las plantas del monte y los objetos antiguos. Unas cosas las paga y todas os acercan.")),
           Opcion(tr("Buscar hierbas por el monte"), lambda: buscar_hierbas(p),
                  ayuda=tr("Una hora por el monte, buscando las hierbas que piden sus protecciones y sus recetas. Las raras solo se ven si te ha enseñado a reconocerlas.")),
           Opcion(tr("Que te enseñe algo"), lambda: menu_aprender(p),
                  ayuda=tr("Con amistad, te enseña a preparar pociones y amuletos, y a reconocer plantas. Tarda unas horas.")),
           Opcion(tr("Preparar algo de lo que te ha enseñado"), lambda: menu_preparar(p),
                  ayuda=tr("Con lo que sabes y los ingredientes, preparas pociones y amuletos que se usan desde el móvil.")),
           ]
    if puede_coquetear(p):
        ops.append(Opcion(tr("Coquetear con Marli"), lambda: coquetear(p),
                          ayuda=tr("Si os conocéis lo bastante, le gusta; si vas deprisa, te frena. Una vez al día. Decide ella.")))
        if cfg["adultos"] and MR.num(st.romance) >= MR.AJ("romance_noche"):
            ops.append(Opcion(tr("Quedarte esta noche en la cabaña"), lambda: quedarse(p, caja[0]),
                              ayuda=tr("Si ella quiere. Se cuenta con un fundido, nada explícito. Pasas la noche en el monte.")))
    if (st.historia or {}).get("saltada") and MR.historia_activa(p):
        ops.append(Opcion(tr("Decirle que quieres ayudar con lo de los niños"), lambda: retomar(p),
                          ayuda=tr("Vuelve la historia «El secreto de los niños desaparecidos», que dejaste para otro momento.")))
    ops.append(Opcion(tr("Despedirte"), lambda: despedirse(p, caja[0]), ayuda=tr("Sales de la cabaña.")))
    return ops


def charlar(p):
    st = p.j.marli
    MR.decir_marli(p, "frases_charla")
    if int(st.charla_dia) != p.dia:
        st.charla_dia = p.dia
        _sumar_amistad(p, MR.AJ("amistad_charla"))


def despedirse(p, m):
    p.app.cerrar(m)
    MR.decir_marli(p, "frases_despedida")


def retomar(p):
    st = p.j.marli
    h = dict(st.historia or {})
    h.pop("saltada", None)
    st.historia = h
    p.app.son("menu_ok")
    p.app.decir(tr("Marli asiente despacio. «Entonces, cuando quieras.» La historia vuelve a estar en su cabaña."), True)


# ====================================================================== las consultas
def cobrar(p, precio):
    st = p.j.marli
    if (st.historia or {}).get("fin") is not None:
        p.decir(MR.AJ.frase("frases_gratis"), True)
        return True
    precio = int(precio)
    if p.j.dinero < precio:
        p.app.son("error")
        p.app.decir(MR.AJ.frase("frases_sin_dinero", euros=euros(precio)), True)
        return False
    return p.pagar(precio)


def _consulta_hoy(p):
    if int(p.j.marli.consulta_dia) == p.dia:
        p.app.decir(MR.AJ.frase("frases_consulta_hecha"), True)
        return True
    return False


def _hecha(p):
    st = p.j.marli
    st.consulta_dia = p.dia
    _sumar_amistad(p, MR.AJ("amistad_consulta"))


def lecturas(p, tipo):
    """Lo que Marli dice de tu vida: las lecturas o los consejos que se cumplen ahora, lo concreto antes que lo de siempre."""
    out = [x for x in MR.lista(p, "marli_lecturas") if x.get("tipo", "lectura") == tipo and MR.cumple(p, x.get("cuando", "siempre"))]
    out.sort(key=lambda x: x.get("cuando", "siempre") == "siempre")
    return out


def leer(p, rng=random):
    if _consulta_hoy(p) or not cobrar(p, MR.AJ("consulta_precio")):
        return ""
    _hecha(p)
    ls = lecturas(p, "lectura")
    concretas = [x for x in ls if x.get("cuando") != "siempre"]
    elegidas = rng.sample(concretas, min(2, len(concretas))) if concretas else ls[:1]
    texto = " ".join(MR.huecos(p, rng.choice(x["frases"])) for x in elegidas if x.get("frases")) or MR.AJ.frase("frases_lectura_nada")
    p.app.son("sueno_ayuda")
    p.app.decir(texto, True)
    return texto


def aconsejar(p, rng=random):
    if _consulta_hoy(p) or not cobrar(p, MR.AJ("consejo_precio")):
        return ""
    _hecha(p)
    ls = lecturas(p, "consejo")
    texto = MR.huecos(p, rng.choice(ls[0]["frases"])) if ls and ls[0].get("frases") else MR.AJ.frase("frases_lectura_nada")
    p.app.decir(texto, True)
    return texto


def suenos_diario(p):
    d = getattr(p.j.suenos_noche, "diario", None)
    return [x for x in (d if isinstance(d, list) else []) if isinstance(x, dict)][-5:][::-1]


def interpretacion(p, sueno, rng=random):
    """Lo que dice Marli de un sueño de tu diario: el suyo propio si lo tiene, o el de su tono."""
    todas = MR.lista(p, "marli_suenos")
    f = next((x for x in todas if x.get("sueno") and x["sueno"] == sueno.get("id")), None) or \
        next((x for x in todas if not x.get("sueno") and x.get("tono") == sueno.get("tono")), None)
    if f is None or not f.get("frases"):
        return MR.AJ.frase("frases_lectura_nada")
    return MR.AJ.frase("frases_sueno_intro", sueno=sueno.get("texto") or sueno.get("nombre", "")) + " " + MR.huecos(p, rng.choice(f["frases"]))


def interpretar(p, sueno):
    if _consulta_hoy(p) or not cobrar(p, MR.AJ("interpretar_precio")):
        return ""
    _hecha(p)
    texto = interpretacion(p, sueno)
    p.app.son("sueno_ayuda")
    p.app.decir(texto, True)
    return texto


def menu_suenos(p):
    app = p.app
    ss = suenos_diario(p)
    if not ss:
        app.decir(MR.AJ.frase("frases_sueno_sin"), True)
        return
    m = Menu(app, tr("¿Qué sueño le cuentas?"),
             [Opcion(tr("Día {dia}: {nombre}").format(dia=s.get("dia", "?"), nombre=s.get("nombre", "")), lambda s=s: (app.cerrar(m), interpretar(p, s)),
                     ayuda=s.get("texto") or None) for s in ss] + [Opcion(tr("Volver"), lambda: app.cerrar(m))],
             intro=tr("Los últimos sueños de tu diario, del más reciente al más antiguo. Cuesta {euros}.").format(euros=euros(int(MR.AJ("interpretar_precio")))))
    app.abrir(m)


def aclarar(p, ident):
    st = p.j.marli
    r = MR.ficha(p, "marli_rumores", ident)
    if r is None:
        return ""
    if ident not in (st.aclarados or []):
        st.aclarados = list(st.aclarados or []) + [ident]
    clave = {"cierto": "frases_aclara_cierto", "falso": "frases_aclara_falso"}.get(r.get("verdad"), "frases_aclara_medias")
    texto = MR.AJ.frase(clave, aclaracion=r.get("aclaracion", ""))
    p.app.decir(quien_es(texto), True)
    return texto


def menu_rumores(p):
    app = p.app
    st = p.j.marli
    pend = [r for r in MR.lista(p, "marli_rumores") if r["id"] in (st.oidos or []) and r["id"] not in (st.aclarados or [])]
    if not pend:
        app.decir(tr("No has oído nada de ella que no te haya aclarado ya. En las tabernas, por la calle de Fuentefría y en El Muelle se dicen cosas."), True)
        return
    m = Menu(app, tr("¿Qué le preguntas?"), [Opcion(r["texto"], lambda r=r: (app.cerrar(m), aclarar(p, r["id"])),
                                                    ayuda=tr("Marli te dice si es verdad, mentira o algo a medias. Gratis.")) for r in pend]
             + [Opcion(tr("Volver"), lambda: app.cerrar(m))])
    app.abrir(m)


def menu_consultas(p):
    app = p.app
    pc = lambda k: euros(int(MR.AJ(k)))       # noqa: E731
    m = Menu(app, tr("Una consulta con Marli"), [
        Opcion(tr("Que te lea a ti ({euros})").format(euros=pc("consulta_precio")), lambda: (app.cerrar(m), leer(p)),
               ayuda=tr("Te coge las manos y te dice lo que ve: tu pareja, tu familia, tus enemigos, tus deudas, lo que decidiste. Habla de lo que de verdad te ha pasado.")),
        Opcion(tr("Que te interprete un sueño ({euros})").format(euros=pc("interpretar_precio")), lambda: (app.cerrar(m), menu_suenos(p)),
               ayuda=tr("Eliges uno de los últimos sueños de tu diario y te dice qué cree que significa.")),
        Opcion(tr("Pedirle consejo ({euros})").format(euros=pc("consejo_precio")), lambda: (app.cerrar(m), aconsejar(p)),
               ayuda=tr("Un consejo para lo que te pasa ahora. Puede que aciertes haciéndole caso, o no.")),
        Opcion(tr("Preguntarle por lo que dicen de ella"), lambda: (app.cerrar(m), menu_rumores(p)),
               ayuda=tr("De lo que has oído, te dice qué es verdad y qué no. Gratis.")),
        Opcion(tr("Volver"), lambda: app.cerrar(m))])
    app.abrir(m)


# ====================================================================== las protecciones
def estado_proteccion(p, pr):
    sis, st = p.sis.marli, p.j.marli
    if sis.activa(pr["id"]):
        return tr("puesta, quedan {n} minutos").format(n=sis.quedan_minutos(pr["id"]))
    espera = int(MR.num((st.esperas or {}).get(pr["id"]), 0)) - p.dia
    if espera > 0:
        return tr("vuelve en {n} días").format(n=espera)
    if MR.num(st.amistad) < MR.num(pr.get("amistad")):
        return tr("aún no te la da")
    return euros(int(MR.num(pr.get("precio"))))


def ayuda_proteccion(p, pr):
    horas = MR.num(pr.get("minutos"), 60) / 60.0
    dura = tr("{n} días").format(n=int(round(horas / 24))) if horas >= 24 else tr("{n} horas").format(n=round(horas, 1) if horas % 1 else int(horas))
    return (pr.get("desc", "") + " " + tr("Dura {dura}; vuelve a darla a los {espera} días. Pide {ingredientes}, y {euros}. Hace falta su amistad: {amistad} de cien; tienes {tuya}.").format(
        dura=dura, espera=int(MR.num(pr.get("espera_dias"))), ingredientes=lista_ingredientes(p, pr.get("ingredientes")), euros=euros(int(MR.num(pr.get("precio")))),
        amistad=int(MR.num(pr.get("amistad"))), tuya=int(MR.num(p.j.marli.amistad)))).strip()


def comprar(p, ident):
    """Le pides una protección. Devuelve True si te la da."""
    app, st, sis = p.app, p.j.marli, p.sis.marli
    pr = MR.ficha(p, "marli_protecciones", ident)
    if pr is None:
        return False
    if sis.fuerza() == "no":
        app.son("error")
        app.decir(tr("Con las protecciones de Marli apagadas en Opciones, no te da ninguna."), True)
        return False
    nombre = pr.get("nombre", ident)
    if MR.num(st.amistad) < MR.num(pr.get("amistad")):
        app.son("error")
        app.decir(MR.AJ.frase("frases_falta_amistad"), True)
        return False
    espera = int(MR.num((st.esperas or {}).get(ident), 0)) - p.dia
    if espera > 0:
        app.son("error")
        app.decir(MR.AJ.frase("frases_espera", nombre=nombre, dias=espera), True)
        return False
    falta = faltan(p, pr.get("ingredientes"))
    if falta:
        app.son("error")
        app.decir(MR.AJ.frase("frases_faltan_ingredientes", faltan=", ".join(falta)), True)
        return False
    if not cobrar(p, MR.num(pr.get("precio"))):
        return False
    gastar(p, pr.get("ingredientes"))
    sis.activar(ident, pr.get("minutos"))
    st.esperas = dict(st.esperas or {})
    st.esperas[ident] = p.dia + int(MR.num(pr.get("espera_dias"), 1))
    _sumar_amistad(p, 1)
    app.decir(quien_es(MR.AJ.frase("frases_proteccion_dada", nombre=nombre)), True)
    return True


def menu_protecciones(p):
    app = p.app
    if p.sis.marli.fuerza() == "no":
        app.son("error")
        app.decir(tr("Con las protecciones de Marli apagadas en Opciones, no te da ninguna."), True)
        return
    m = Menu(app, tr("Las protecciones de Marli"), lambda: [
        Opcion(lambda pr=pr: f"{pr.get('nombre', pr['id'])}: {estado_proteccion(p, pr)}", lambda pr=pr: (comprar(p, pr["id"]), m.refrescar(False)),
               ayuda=ayuda_proteccion(p, pr)) for pr in MR.lista(p, "marli_protecciones")] + [Opcion(tr("Volver"), lambda: app.cerrar(m))],
        intro=tr("Intro para pedírsela. F1 dice qué hace, cuánto dura y lo que pide."))
    app.abrir(m)


# ====================================================================== darle cosas, las hierbas, aprender y preparar
def dar(p, ident):
    ing = MR.ficha(p, "marli_ingredientes", ident)
    if ing is None:
        return False
    unidad = 5 if ing.get("clase") == "metal" else 1
    if cuantos(p, ing) < unidad:
        p.app.son("error")
        p.app.decir(tr("No llevas {cosa}.").format(cosa=nombre_cantidad(ing, unidad)), True)
        return False
    quitar(p, ing, unidad)
    _sumar_amistad(p, min(MR.AJ("amistad_regalo_max"), MR.num(ing.get("amistad"), 1)))
    paga = int(MR.num(ing.get("paga"), 0))
    if paga > 0:
        p.dar_dinero(paga)
        p.app.decir(MR.AJ.frase("frases_regalo_paga", euros=euros(paga)), True)
    else:
        p.app.decir(MR.AJ.frase("frases_regalo_gusta"), True)
    return True


def menu_dar(p):
    app = p.app
    def ops():
        out = []
        for ing in MR.lista(p, "marli_ingredientes"):
            n = cuantos(p, ing)
            unidad = 5 if ing.get("clase") == "metal" else 1
            if n < unidad:
                continue
            ayuda = tr("Llevas {n}.").format(n=nombre_cantidad(ing, n)) + " " + (
                tr("Te lo paga a {euros}.").format(euros=euros(int(MR.num(ing.get("paga"))))) if MR.num(ing.get("paga")) > 0 else tr("No lo paga, pero le gusta."))
            out.append(Opcion(tr("Darle {cosa}").format(cosa=nombre_cantidad(ing, unidad)), lambda ing=ing: (dar(p, ing["id"]), m.refrescar(False)), ayuda=ayuda))
        if not out:
            out.append(Opcion(tr("No llevas nada que le interese"), ayuda=tr("Minerales y piedras de la mina, hierbas del monte y objetos antiguos.")))
        return out + [Opcion(tr("Volver"), lambda: app.cerrar(m))]
    m = Menu(app, tr("¿Qué le das?"), ops)
    app.abrir(m)


def buscar_hierbas(p, rng=random):
    """Una hora por el monte. Devuelve {hierba: cuántas} de lo hallado."""
    st = p.j.marli
    sabe_raras = "saber_plantas" in (st.sabe or [])
    hallado = {}
    for ing in MR.lista(p, "marli_ingredientes"):
        if ing.get("clase") != "hierba" or len(hallado) >= MR.AJ.entero("hierbas_hallazgos"):
            continue
        prob = MR.num(ing.get("hallar"), 0)
        if ing.get("raro"):
            if not sabe_raras:
                continue
            prob = max(prob, MR.AJ("hierbas_raras_pct"))
        if rng.uniform(0, 100) < prob:
            hallado[ing["id"]] = hallado.get(ing["id"], 0) + 1
    p.pasar_horas(MR.AJ("hierbas_minutos") / 60.0)
    st.hierbas = dict(st.hierbas or {})
    for k, n in hallado.items():
        st.hierbas[k] = int(MR.num(st.hierbas.get(k), 0)) + n
    if hallado:
        lista_ = ", ".join(nombre_cantidad(MR.ficha(p, "marli_ingredientes", k), n) for k, n in hallado.items())
        p.app.son("menu_ok")
        p.app.decir(MR.AJ.frase("frases_hierbas", lista=lista_) + " " + tr("Son las {hora}.").format(hora=p.hora_txt()), True)
    else:
        p.app.decir(MR.AJ.frase("frases_hierbas_nada") + " " + tr("Son las {hora}.").format(hora=p.hora_txt()), True)
    return hallado


def recetas_para_aprender(p):
    st = p.j.marli
    fin = (st.historia or {}).get("fin") is not None
    return [r for r in MR.lista(p, "marli_recetas") if r["id"] not in (st.sabe or [])
            and (not r.get("solo_historia") or fin) and MR.num(st.amistad) >= MR.num(r.get("amistad"))]


def aprender(p, ident):
    st = p.j.marli
    r = next((x for x in recetas_para_aprender(p) if x["id"] == ident), None)
    if r is None:
        p.app.son("error")
        p.app.decir(MR.AJ.frase("frases_falta_amistad"), True)
        return False
    p.pasar_horas(MR.AJ("aprender_minutos") / 60.0)
    st.sabe = list(st.sabe or []) + [ident]
    _sumar_amistad(p, 1)
    p.app.son("nivel")
    p.app.decir(MR.AJ.frase("frases_aprender", nombre=r.get("nombre", ident)), True)
    return True


def menu_aprender(p):
    app = p.app
    rs = recetas_para_aprender(p)
    if not rs:
        app.decir(tr("Hoy no hay nada que Marli quiera enseñarte. Con más confianza, te enseñará más."), True)
        return
    m = Menu(app, tr("¿Qué quieres que te enseñe?"), [Opcion(r.get("nombre", r["id"]), lambda r=r: (app.cerrar(m), aprender(p, r["id"])),
                                                              ayuda=(r.get("desc", "") + " " + tr("Lo que pide al prepararlo: {ing}.").format(ing=lista_ingredientes(p, r.get("ingredientes")))).strip())
                                                       for r in rs] + [Opcion(tr("Volver"), lambda: app.cerrar(m))],
             intro=tr("Aprender tarda {n} horas.").format(n=round(MR.AJ("aprender_minutos") / 60.0, 1)))
    app.abrir(m)


def preparar(p, ident):
    st = p.j.marli
    r = MR.ficha(p, "marli_recetas", ident)
    if r is None or ident not in (st.sabe or []) or r.get("clase") == "saber":
        return False
    falta = faltan(p, r.get("ingredientes"))
    if falta:
        p.app.son("error")
        p.app.decir(tr("Te falta {faltan}.").format(faltan=", ".join(falta)), True)
        return False
    gastar(p, r.get("ingredientes"))
    p.pasar_horas(MR.AJ("preparar_minutos") / 60.0)
    st.preparados = dict(st.preparados or {})
    st.preparados[ident] = int(MR.num(st.preparados.get(ident), 0)) + 1
    p.app.son("menu_ok")
    p.app.decir(MR.AJ.frase("frases_preparar", nombre=r.get("nombre", ident)), True)
    return True


def menu_preparar(p):
    app = p.app
    st = p.j.marli
    rs = [r for r in MR.lista(p, "marli_recetas") if r["id"] in (st.sabe or []) and r.get("clase") != "saber"]
    if not rs:
        app.decir(tr("Todavía no sabes preparar nada. Pídele a Marli que te enseñe."), True)
        return
    m = Menu(app, tr("¿Qué preparas?"), lambda: [Opcion(r.get("nombre", r["id"]), lambda r=r: (preparar(p, r["id"]), m.refrescar(False)),
                                                        ayuda=(r.get("desc", "") + " " + tr("Pide {ing}.").format(ing=lista_ingredientes(p, r.get("ingredientes")))).strip())
                                                 for r in rs] + [Opcion(tr("Volver"), lambda: app.cerrar(m))])
    app.abrir(m)


def usar(p, ident):
    """Tomas o te pones un preparado (desde el móvil). True si se ha usado."""
    st, sis = p.j.marli, p.sis.marli
    r = MR.ficha(p, "marli_recetas", ident)
    if r is None or int(MR.num((st.preparados or {}).get(ident), 0)) <= 0:
        return False
    ef = r.get("efecto")
    if ef in MR.PROTECCIONES and sis.fuerza() == "no":
        p.app.son("error")
        p.app.decir(tr("Con las protecciones de Marli apagadas en Opciones, esto no hace nada. Lo guardas."), True)
        return False
    st.preparados = dict(st.preparados)
    st.preparados[ident] -= 1
    if ef == "animo":
        p.cambiar_animo(MR.num(r.get("valor"), 5))
    elif ef == "salud":
        p.j.salud = min(p.j.salud_max, p.j.salud + MR.num(r.get("valor"), 10))
        p.decir(tr("Salud {n}.").format(n=int(p.j.salud)))
    elif ef in MR.PROTECCIONES:
        sis.activar(ef, r.get("minutos"))
        pr = MR.ficha(p, "marli_protecciones", ef) or {}
        p.decir(tr("Te pones {receta}: {proteccion}, {n} minutos.").format(receta=r.get("nombre", ident), proteccion=pr.get("nombre", ef), n=int(MR.num(r.get("minutos"), 60))))
    return True


# ====================================================================== el coqueteo
def puede_coquetear(p):
    return bool(p.cfg["marli_coqueteo"]) and p.vida_sentimental() and p.cfg["atraccion"] in ("todos", "mujeres")


def coquetear(p):
    st = p.j.marli
    if int(st.coqueteo_dia) == p.dia:
        p.app.decir(tr("Marli sonríe sin mirarte. «Por hoy ya está bien.»"), True)
        return False
    st.coqueteo_dia = p.dia
    if MR.num(st.amistad) < MR.AJ("coqueteo_amistad"):
        MR.decir_marli(p, "frases_coqueteo_pronto")
        return False
    st.romance = min(100, int(MR.num(st.romance) + MR.AJ("coqueteo_romance")))
    p.app.son("pareja")
    MR.decir_marli(p, "frases_coqueteo_bien")
    return True


def quedarse(p, m):
    st = p.j.marli
    p.app.cerrar(m)
    h = (8 * 60 - p.reloj) % 1440 / 60.0 or 8.0
    p.pasar_horas(h, dormir=True)
    p.cambiar_animo(8)
    st.romance = min(100, int(MR.num(st.romance) + 2))
    p.app.decir(quien_es(MR.AJ.frase("frases_noche")) + " " + tr("Son las {hora}.").format(hora=p.hora_txt()), True)


# ====================================================================== en el móvil
def llamar(p, rng=random):
    st = p.j.marli
    if int(st.llamada_dia) == p.dia:
        p.app.decir(tr("Marli no lo coge. Ya habéis hablado hoy: el monte no tiene buena cobertura y ella tampoco tiene ganas de teléfono."), True)
        return ""
    st.llamada_dia = p.dia
    _sumar_amistad(p, 1)
    p.app.son("movil")
    consejo = lecturas(p, "consejo")
    texto = MR.AJ.frase("frases_llamada_tu", rng=rng) + (" " + MR.huecos(p, rng.choice(consejo[0]["frases"])) if consejo and consejo[0].get("frases") else "")
    p.app.decir(texto, True)
    return texto


def activas_txt(p):
    sis = p.sis.marli
    puestas = [f"{pr.get('nombre', pr['id'])}, {sis.quedan_minutos(pr['id'])} minutos" for pr in MR.lista(p, "marli_protecciones") if sis.activa(pr["id"])]
    return tr("Llevas puesta: {lista}.").format(lista="; ".join(puestas)) if puestas else tr("No llevas puesta ninguna protección de Marli.")


def menu_preparados(p):
    app = p.app
    st = p.j.marli
    def ops():
        out = [Opcion(tr("{nombre}: {n}").format(nombre=r.get("nombre", r["id"]), n=int(MR.num(st.preparados.get(r["id"]), 0))),
                      lambda r=r: (usar(p, r["id"]), m.refrescar(False)), ayuda=r.get("desc") or None)
               for r in MR.lista(p, "marli_recetas") if int(MR.num((st.preparados or {}).get(r["id"]), 0)) > 0]
        if not out:
            out.append(Opcion(tr("No llevas ningún preparado"), ayuda=tr("Se preparan en la cabaña de Marli con lo que te ha enseñado.")))
        return out + [Opcion(tr("Volver"), lambda: app.cerrar(m))]
    m = Menu(app, tr("Tus preparados"), ops, intro=tr("Intro lo toma o te lo pones."))
    app.abrir(m)


def rumores_txt(p):
    st = p.j.marli
    nombres = {"cierto": tr("es verdad"), "falso": tr("es mentira"), "a_medias": tr("es verdad a medias")}
    out = []
    for r in MR.lista(p, "marli_rumores"):
        if r["id"] in (st.oidos or []):
            sabe = nombres.get(r.get("verdad"), "") if r["id"] in (st.aclarados or []) else tr("no sabes si es verdad")
            out.append(f"{r['texto']} ({sabe})")
    return out


def menu_movil(p):
    app = p.app
    m = Menu(app, tr("Marli, la curandera"), [
        Opcion(tr("Llamar a Marli"), lambda: llamar(p), ayuda=tr("Una vez al día. Te escucha y te da un consejo. Os acerca un poco.")),
        Opcion(tr("Tus protecciones puestas"), lambda: app.decir(activas_txt(p), True), ayuda=tr("Las que llevas y los minutos que les quedan.")),
        Opcion(tr("Tus preparados"), lambda: menu_preparados(p), ayuda=tr("Las pociones y los amuletos que has preparado: Intro para usarlos.")),
        Opcion(tr("Lo que has oído decir de ella"), lambda: app.decir(" ".join(rumores_txt(p)) or tr("No has oído nada de ella todavía."), True),
               ayuda=tr("Los rumores que has oído y, si te los ha aclarado, si son verdad.")),
        Opcion(tr("Volver"), lambda: app.cerrar(m))])
    app.abrir(m)
