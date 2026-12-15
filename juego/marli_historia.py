"""Las escenas propias de «El secreto de los niños desaparecidos» (misiones_marli.json, misiones mrl1 a mrl7; marli.py).

La historia se juega con el motor de misiones de siempre (diálogos, ir, seguir, vigilar, sigilo, acompañar, decisiones).
Lo que ese motor no tiene lo pone un paso «dar» con la clave «marli», que nombra una escena de la sección marli_escenas de
data/datos/marli.json. Cada escena es de una clase:

    aviso       de qué trata la historia antes de empezar, y dejarla para otro momento o apagar su opción
    sueno       un sueño que se cuenta con la pantalla de los sueños (suenos_noche_escena) y queda en tu diario de sueños
    comentario  unas frases que dependen de tu vida (pareja, banda, placa, fama...): la primera variante que se cumpla
    turba       la turba que sube a la cabaña: cómo la paras (hablar, policía, tu banda, llevarte a Marli a tu casa)
    grabacion   escuchar una grabación por capas, como el detective (grabaciones.investigar)
    madrugada   esperar a la hora que diga, si no es ya
    tiempo      lo que se cuenta mientras pasan unas horas (su «reloj»)
    muelle      lo que se publica en El Muelle, la red social del móvil: sale arriba del todo en tu muro unos días
    rescate     el rescate de la madrugada, sala a sala, contra el reloj: cuentan los que salen contigo, no los que caen
    soborno     la llamada del benefactor: aceptar, colgar o grabarla
    juicio      el juicio, que sale de las pruebas que has juntado
    final       lo que te da Marli al acabar

El reloj sigue a lo que se cuenta: cualquier escena puede llevar un «reloj» (pasan unas horas, o se llega a una hora si
es de día), el sueño se duerme de verdad hasta la hora de despertar y el rescate gasta los minutos que se cuentan. Lo
decide la opción «El reloj en la historia de Marli» (marli_reloj): con la agenda, que es lo de serie, el reloj no salta por
encima de una quedada, tu boda, tu juicio, un pedido o un recordatorio tuyo; siempre; o nunca.

Lo que se elige en la turba, la grabación, el rescate, el soborno y el juicio queda como una decisión de la historia (con su
clave, como las del paso «decision»), así que los pasos de después pueden depender de ello con «si_clave» y «si_opcion».
Nada se dice con violencia contra los niños ni nada explícito: se cuenta lo justo para entender qué pasa.
"""
import random

from . import agenda, grabaciones, registro, suenos_noche_escena
from . import marli as MR
from .ajustes import quien_es
from .i18n import tr
from .menus import Dialogo, Menu, Opcion

CLASES = ("aviso", "sueno", "comentario", "turba", "grabacion", "madrugada", "tiempo", "muelle", "rescate", "soborno", "juicio", "final")
COMPROMISOS = ("mio", "quedada", "boda", "juicio", "pedido")      # lo de la agenda por encima de lo que el reloj no salta
REQUIERE_TURBA = ("ninguno", "banda", "casa")
BONUS_TURBA = ("ninguno", "prestigio", "policia", "fama")
ID_SUENO = "mrl_ninos"


def historia(p):
    st = p.j.marli
    if not isinstance(st.historia, dict):
        st.historia = {}
    return st.historia


def decidir(p, ms, clave, n, texto=""):
    """Lo que se ha elegido en una escena, como una decisión de la historia. Al repetir la misión, no cambia."""
    if clave and not (ms or {}).get("repeticion"):
        p.decisiones[clave] = {"opcion": int(n), "texto": texto, "mision": ((ms or {}).get("def") or {}).get("id", "")}


def opcion_de(p, clave):
    d = p.decisiones.get(clave)
    return int(d.get("opcion", 0)) if isinstance(d, dict) else 0


def _abrir(p, ms, pantalla):
    if ms is not None:
        ms["pantalla"] = pantalla
    p.app.abrir(pantalla)


def contar(p, ms, textos, seguir, voces=None):
    """Unas frases del narrador, una tras otra, y luego la misión sigue."""
    textos = [quien_es(p.txt(t)) for t in textos if t]
    if not textos:
        seguir()
        return
    _abrir(p, ms, Dialogo(p.app, [(tr("Narrador"), t) for t in textos], seguir, voces=voces, escena=True))


def escena(p, ident, ms, seguir):
    """Abre la escena de un paso «dar» con «marli». True si la ha abierto (y llamará a seguir); False si la misión sigue.
    Antes, si la escena lleva «reloj», pasa el tiempo que cuenta la historia y se dice qué hora es."""
    e = MR.ficha(p, "marli_escenas", ident)
    clase = (e or {}).get("clase")
    f = {"aviso": aviso, "sueno": sueno, "comentario": comentario, "turba": turba, "grabacion": grabacion, "madrugada": madrugada,
         "muelle": muelle, "rescate": rescate, "soborno": soborno, "juicio": juicio, "final": final}.get(clase)
    if f is None and clase != "tiempo":
        registro.info("marli", "Escena que no existe o sin clase", escena=ident)
        return False
    r = e.get("reloj") if isinstance(e.get("reloj"), dict) else {}
    hecho = adelantar(p, minutos_reloj(p, r), dormir=bool(r.get("dormir")))
    if clase == "tiempo":
        return contar(p, ms, [e.get("texto", ""), hecho], seguir) is None
    if hecho:
        contar(p, ms, [hecho], lambda: f(p, e, ms, seguir) or seguir())
        return True
    return f(p, e, ms, seguir)


# ====================================================================== el reloj de la historia
def reloj_activo(p):
    """¿Mueve la historia el reloj? Con la opción marli_reloj en «no», nunca; en un servidor el reloj es de todos."""
    return p.cfg["marli_reloj"] != "no" and not getattr(p, "en_servidor", False)


def minutos_reloj(p, r):
    """Los minutos que pasan con un «reloj»: {"horas": n}, o {"hasta": hora} (con «desde», solo si la hora de ahora está entre
    «desde» y «hasta»: de día, para llegar a la noche). 0 si no pasa nada."""
    if not isinstance(r, dict):
        return 0.0
    if MR.num(r.get("horas")) > 0:
        return MR.num(r["horas"]) * 60.0
    if r.get("hasta") is None:
        return 0.0
    hasta = int(MR.num(r["hasta"])) % 24
    if r.get("desde") is not None:
        desde, h = int(MR.num(r["desde"])) % 24, int(p.reloj // 60) % 24
        if not (desde <= h < hasta if desde <= hasta else h >= desde or h < hasta):
            return 0.0
    return (hasta * 60 - p.reloj) % 1440


def choque(p, minutos):
    """Lo de tu agenda (una quedada, tu boda, tu juicio, un pedido o un recordatorio tuyo) que cae en esos minutos, o None."""
    ya = agenda.ahora(p)
    return next((x for x in p.agenda_entradas(hasta=ya + int(minutos), desde=ya + 1)
                 if x["hora"] and str(x["clave"]).split(":")[0] in COMPROMISOS), None)


def adelantar(p, minutos, dormir=False):
    """Pasa el tiempo que cuenta la historia, si la opción lo deja. Devuelve lo que se dice: la hora, por qué el reloj no
    salta (algo de tu agenda en ese rato) o "" si no pasa nada."""
    if minutos < 1 or not reloj_activo(p):
        return ""
    if p.cfg["marli_reloj"] == "agenda":
        x = choque(p, minutos)
        if x is not None:
            return tr("La historia cuenta que pasan unas horas, pero tienes en la agenda {cosa}, {cuando}: el reloj no se adelanta.").format(
                cosa=x["texto"], cuando=agenda.cuando_txt(p, x["min"], x["hora"]))
    p.pasar_horas(minutos / 60.0, dormir=dormir)
    p.son("pasan_horas", cat="interfaz")
    if dormir:
        return tr("Duermes {n} horas. Son las {hora} del día {dia}.").format(n=max(1, round(minutos / 60.0)), hora=p.hora_txt(), dia=p.dia)
    return tr("Pasan las horas. Son las {hora}.").format(hora=p.hora_txt())


# ====================================================================== el aviso del contenido
def aviso(p, e, ms, seguir):
    h = historia(p)
    if h.get("aviso_visto"):
        return False
    app = p.app

    def seguir_historia():
        app.cerrar(m)
        h["aviso_visto"] = True
        seguir()

    def dejar(apagar=False):
        def f():
            app.cerrar(m)
            if apagar:
                p.cfg["historias_delicadas"] = False
            else:
                h["saltada"] = True
            p.abandonar_mision()
            app.decir(quien_es(e.get("frase_saltar", "")) + (" " + tr("La opción «Historias con temas delicados» queda apagada; se vuelve a encender en Opciones.") if apagar else ""), True)
        return f
    m = Menu(app, tr("Antes de empezar"), [
        Opcion(tr("Seguir con la historia"), seguir_historia, ayuda=tr("Empieza la historia. Este aviso no se vuelve a decir.")),
        Opcion(tr("Dejarla para otro momento"), dejar(), ayuda=tr("La misión se deja. Para empezarla, en la cabaña de Marli, «Decirle que quieres ayudar con lo de los niños».")),
        Opcion(tr("Apagar estas historias"), dejar(True), ayuda=tr("Apaga la opción «Historias con temas delicados»: la historia no aparece. Marli sigue estando."))],
        escapable=False, intro=quien_es(e.get("texto", "")))
    _abrir(p, ms, m)
    return True


# ====================================================================== el sueño
class PantallaSuenoHistoria(suenos_noche_escena.PantallaSueno):
    """La pantalla de los sueños, que al despertar sigue con la misión."""

    def __init__(self, *a, al_acabar=None, **kw):
        super().__init__(*a, **kw)
        self.al_acabar = al_acabar

    def terminar(self, pedido="suave"):
        ya = self.acabado
        super().terminar(pedido)
        if not ya and self.al_acabar is not None:
            f, self.al_acabar = self.al_acabar, None
            f()


def ficha_sueno(e):
    return {"id": ID_SUENO, "nombre": e.get("nombre", ""), "tono": e.get("tono", "pesadilla"), "clase": "escena", "resumen": e.get("resumen", ""),
            "pasos": [x for x in (e.get("pasos") or []) if isinstance(x, dict)], "final": "corte"}


def sueno(p, e, ms, seguir):
    """El sueño se duerme de verdad: con la pantalla del sueño abierta (y así no se sueña otro), el reloj pasa hasta la hora
    de despertar («despertar»), y al despertar se dice qué hora es."""
    sis = p.sis.suenos_noche
    ficha = ficha_sueno(e)
    ctx = sis.contexto(ficha, "casa", random.Random())
    ctx.update(donde="casa", ultimo="")
    pantalla = PantallaSuenoHistoria(p.app, sis, ficha, ctx, modo="jugar", al_acabar=seguir)
    _abrir(p, ms, pantalla)
    if e.get("despertar") is not None:
        hecho = adelantar(p, minutos_reloj(p, {"hasta": e["despertar"]}), dormir=True)
        if hecho and pantalla.al_acabar is seguir:
            pantalla.al_acabar = lambda: contar(p, ms, [hecho], seguir)
    return True


# ====================================================================== lo que depende de tu vida
def comentario(p, e, ms, seguir):
    for k, v in enumerate(x for x in (e.get("variantes") or []) if isinstance(x, dict)):
        if not MR.cumple(p, v.get("cuando", "siempre")):
            continue
        lineas = [x for x in (v.get("lineas") or []) if isinstance(x, (list, tuple)) and len(x) >= 2]
        if not lineas:
            return False
        textos = [MR.huecos(p, p.txt(t)) for _, t in lineas]
        grabs = [MR.voz(p, "esc_" + e["id"], k, n, t) for n, (_, t) in enumerate(lineas)]
        _abrir(p, ms, Dialogo(p.app, [(p.txt(q), t) for (q, _), t in zip(lineas, textos)], seguir, voces=grabs if any(grabs) else None, escena=True))
        return True
    return False


# ====================================================================== la turba
def _tiene_casa(p):
    return next((c for c in p.j.propiedades if getattr(p.lugares.get(c), "tipo", "") == "casa"), None)


def turba_vale(p, o):
    req = o.get("requiere", "ninguno")
    if req == "banda":
        return int(p.j.banda or 0) >= MR.num(o.get("minimo"), 1)
    if req == "casa":
        return _tiene_casa(p) is not None
    return True


def turba_exito(p, o):
    bonus = {"prestigio": p.j.ciudadania / 2.0, "policia": 25.0 if p.es_agente() else 0.0, "fama": p.j.reputacion / 4.0}.get(o.get("bonus"), 0.0)
    return MR.num(o.get("exito_pct"), 50) + bonus


def turba(p, e, ms, seguir, rng=random):
    app = p.app
    ops = [x for x in (e.get("opciones") or []) if isinstance(x, dict)]

    def elegir(n, o):
        def f():
            app.cerrar(m)
            bien = rng.uniform(0, 100) < turba_exito(p, o) or not o.get("dice_mal")
            st = p.j.marli
            if o.get("prestigio"):
                p.cambiar_ciudadania(MR.num(o["prestigio"]))
            if o.get("fama"):
                p.cambiar_reputacion(MR.num(o["fama"]))
            st.amistad = max(0, min(100, int(MR.num(st.amistad) + MR.num(o.get("amistad")))))
            if o.get("aloja"):
                historia(p)["alojada"] = _tiene_casa(p)
            historia(p)["turba_bien"] = bien
            if not bien and o.get("muelle_mal"):                  # lo que sale mal se publica mañana en El Muelle
                publicar(p, dict(e, id=e.get("id", "") + "_mal"), [{"texto": o["muelle_mal"]}], desde=1)
            decidir(p, ms, e.get("clave"), n, o.get("texto", ""))
            contar(p, ms, [o.get("dice_bien") if bien else o.get("dice_mal")], seguir)
        return f
    if e.get("sonido"):
        p.son(e["sonido"], cat="ambiente", vol=0.8)
    m = Menu(app, tr("La turba, en la puerta"), [Opcion(o.get("texto", ""), elegir(n + 1, o), ayuda=o.get("ayuda") or None)
                                                for n, o in enumerate(ops) if turba_vale(p, o)],
             escapable=False, intro=quien_es(e.get("texto", "")) + " " + tr("¿Qué haces? F1 explica cada opción."))
    _abrir(p, ms, m)
    return True


# ====================================================================== la grabación
def grabacion(p, e, ms, seguir):
    g = e.get("grabacion")
    if not isinstance(g, dict):
        return False

    def resuelto(acierto, pistas, total):
        historia(p)["pistas"] = int(pistas)
        decidir(p, ms, e.get("clave"), 1 if acierto else 2, g.get("titulo", ""))
        seguir()
    grabaciones.investigar(p, g, resuelto)
    if ms is not None:
        ms["pantalla"] = p.app.pila[-1]
    return True


# ====================================================================== esperar a la madrugada
def madrugada(p, e, ms, seguir):
    hora = int(MR.num(e.get("hora"), 4))
    h = int(p.reloj // 60) % 24
    hecho = adelantar(p, (hora * 60 - p.reloj) % 1440) if not (hora - 1 <= h <= hora + 1) else ""
    contar(p, ms, [e.get("texto", ""), hecho or tr("Son las {hora}.").format(hora=p.hora_txt())], seguir)
    return True


# ====================================================================== lo que se publica en El Muelle
def publicar(p, e, publicaciones, desde=0, rng=None):
    """Lo que la historia dice que se publica en El Muelle: queda en j.marli.historia["muelle"] y sale arriba del todo en tu
    muro (Marli.muro_historia) desde el día de hoy (más «desde») durante los «dias» de la escena. Sin autor, uno al azar."""
    rng = rng or random.Random()
    h = historia(p)
    lista = [x for x in (h.get("muelle") or []) if isinstance(x, dict) and x.get("escena") != e.get("id")]
    dias = max(1, int(MR.num(e.get("dias"), MR.AJ("muelle_dias"))))
    for x in publicaciones:
        if isinstance(x, dict) and str(x.get("texto") or "").strip():
            lista.append({"escena": e.get("id", ""), "dia": p.dia + desde, "hasta": p.dia + desde + dias - 1,
                          "autor": str(x.get("autor") or "").strip() or p._vp_autor(rng), "texto": quien_es(p.txt(x["texto"]))})
    h["muelle"] = lista[-max(1, int(MR.AJ("muelle_max"))):]


def muelle(p, e, ms, seguir):
    publicar(p, e, e.get("publicaciones") or [])
    if not p.cfg["red_social_movil"]:
        return False
    p.son("red_notificacion", cat="interfaz", vol=0.6)
    contar(p, ms, [e.get("texto") or MR.AJ.frase("frases_muelle")], seguir)
    return True


# ====================================================================== el rescate
def rescate_inicio(p, e):
    """El estado del rescate al empezar: los minutos (con el plan que elegiste) y lo arriesgado de hacer ruido."""
    plan = opcion_de(p, "mrl_plan")
    minutos = MR.num(e.get("minutos"), 35) + {1: 10, 2: 5}.get(plan, 0)
    riesgo = {1: 0.5, 2: 0.8}.get(plan, 1.0) * p.sis.marli.deteccion()      # con El Velo de las Sombras, menos riesgo de que te oigan
    return {"quedan": minutos, "riesgo": riesgo, "salvados": 0, "esperan": 0, "pruebas": 0, "sala": 0, "ruido": False, "tiempo": False, "usados": 0}


def rescate_elegir(r, o, rng=random):
    """Lo que pasa al elegir algo en una sala. Devuelve si ha habido ruido."""
    r["quedan"] -= MR.num(o.get("minutos"), 5)
    r["usados"] += MR.num(o.get("minutos"), 5)
    salva = int(MR.num(o.get("salva"), 0))
    if o.get("recoge"):
        salva += r["esperan"]
        r["esperan"] = 0
    r["esperan"] += int(MR.num(o.get("esperan"), 0))
    ruido = salva > 0 and rng.uniform(0, 100) < MR.num(o.get("riesgo"), 0) * r["riesgo"]
    if ruido:
        salva -= 1
        r["ruido"] = True
    r["salvados"] += max(0, salva)
    r["pruebas"] += int(MR.num(o.get("pruebas"), 0))
    r["sala"] += 1
    if r["quedan"] <= 0:
        r["tiempo"] = True
    return ruido


def rescate_resultado(e, r):
    if r["salvados"] >= MR.num(e.get("bien"), 8):
        return 1
    if r["salvados"] >= MR.num(e.get("regular"), 5):
        return 2
    return 3


def rescate(p, e, ms, seguir, rng=random):
    app = p.app
    salas = [x for x in (e.get("salas") or []) if isinstance(x, dict)]
    r = rescate_inicio(p, e)
    avisos = []

    def acabar():
        total = int(MR.num(e.get("total"), 9))
        n = rescate_resultado(e, r)
        h = historia(p)
        hecho = adelantar(p, r["usados"])                          # el reloj gasta lo que ha durado el rescate
        h.update(salvados=r["salvados"], total=total, pruebas_rescate=r["pruebas"])
        if not (ms or {}).get("repeticion"):
            h["rescate_dia"] = p.dia                               # el día de aquella madrugada, para el aniversario
        decidir(p, ms, e.get("clave"), n, tr("{n} de {total}").format(n=r["salvados"], total=total))
        textos = avisos + ([e.get("frase_tiempo")] if r["tiempo"] else []) + [str(e.get("frase_fin", "")).replace("{salvados}", str(r["salvados"])).replace("{total}", str(total)), hecho]
        contar(p, ms, textos, seguir)

    def sala():
        if r["sala"] >= len(salas) or r["tiempo"]:
            acabar()
            return
        s = salas[r["sala"]]
        ops = [o for o in (s.get("opciones") or []) if isinstance(o, dict) and (not o.get("recoge") or r["esperan"] > 0)]
        if not ops:
            r["sala"] += 1
            sala()
            return
        if s.get("sonido"):
            p.app.son(s["sonido"])

        def elegir(o):
            def f():
                app.cerrar(m)
                if rescate_elegir(r, o, rng):
                    avisos.append(e.get("frase_ruido", ""))
                sala()
            return f
        m = Menu(app, tr("Antes de que amanezca"), [Opcion(o.get("texto", ""), elegir(o), ayuda=(o.get("ayuda", "") + " " + tr("Tarda {n} minutos.").format(n=int(MR.num(o.get("minutos"), 5)))).strip())
                                                    for o in ops],
                 escapable=False, intro=quien_es(s.get("texto", "")) + " " + tr("Quedan {n} minutos para que amanezca.").format(n=max(0, int(r["quedan"]))))
        _abrir(p, ms, m)
    if e.get("texto"):
        _abrir(p, ms, Dialogo(app, [(tr("Narrador"), quien_es(e["texto"]))], sala, escena=True))
    else:
        sala()
    return True


# ====================================================================== el soborno
def soborno(p, e, ms, seguir):
    app = p.app
    h = historia(p)

    def elegir(n, o):
        def f():
            app.cerrar(m)
            h["pruebas_soborno"] = int(MR.num(o.get("pruebas"), 0))
            if MR.num(o.get("dinero")) > 0 and not (ms or {}).get("repeticion"):
                p.dar_dinero(int(MR.num(o["dinero"])))
            decidir(p, ms, e.get("clave"), n, o.get("texto", ""))
            contar(p, ms, [o.get("dice", "")], seguir)
        return f
    p.app.son("movil")
    m = Menu(app, tr("La llamada"), [Opcion(o.get("texto", ""), elegir(n + 1, o), ayuda=o.get("ayuda") or None)
                                     for n, o in enumerate(x for x in (e.get("opciones") or []) if isinstance(x, dict))],
             escapable=False, intro=quien_es(e.get("texto", "")) + " " + tr("¿Qué haces? F1 explica cada opción."))
    _abrir(p, ms, m)
    return True


# ====================================================================== el juicio
def pruebas_juicio(p, e):
    """Las pruebas que has juntado: la grabación, el rescate, el cuaderno, la prensa, la testigo y la llamada."""
    w = e.get("pruebas") if isinstance(e.get("pruebas"), dict) else {}
    h = historia(p)
    n = 0.0
    if opcion_de(p, "mrl_grabacion") == 1:
        n += MR.num(w.get("grabacion"), 2)
    n += {1: MR.num(w.get("rescate_bien"), 3), 2: MR.num(w.get("rescate_regular"), 2)}.get(opcion_de(p, "mrl_rescate"), 0)
    n += MR.num(h.get("pruebas_rescate"), 0) * MR.num(w.get("cuaderno"), 1)
    if opcion_de(p, "mrl_prensa") == 1:
        n += MR.num(w.get("prensa"), 1)
    n += MR.num(w.get("testigo"), 2)
    n += MR.num(h.get("pruebas_soborno"), 0)
    if opcion_de(p, "mrl_plan") == 2:
        n -= 1
    return n


def juicio(p, e, ms, seguir):
    n = pruebas_juicio(p, e)
    res = 1 if n >= MR.num(e.get("condena"), 8) else 2 if n >= MR.num(e.get("parcial"), 4) else 3
    historia(p)["juicio"] = n
    decidir(p, ms, e.get("clave"), res, "")
    if not (ms or {}).get("repeticion"):
        p.cambiar_ciudadania({1: 3, 2: 1}.get(res, 0))
    contar(p, ms, [e.get("texto", ""), e.get({1: "frase_condena", 2: "frase_parcial"}.get(res, "frase_absuelto"), "")], seguir)
    return True


# ====================================================================== el final
def final(p, e, ms, seguir):
    st = p.j.marli
    h = historia(p)
    if not (ms or {}).get("repeticion") and h.get("fin") is None:
        h["fin"] = p.dia
        madrugada_dia = int(MR.num(h.get("rescate_dia"), p.dia))      # «hoy hace un mes de aquella madrugada»: la del rescate
        h["aniversario"] = max(p.dia + 1, madrugada_dia + int(MR.num(e.get("dias"), MR.AJ("aniversario_dias"))))
        receta = e.get("receta")
        if receta and receta not in (st.sabe or []):
            st.sabe = list(st.sabe or []) + [receta]
        if receta:
            st.preparados = dict(st.preparados or {})
            st.preparados[receta] = int(MR.num(st.preparados.get(receta), 0)) + 1
        st.amistad = min(100, int(MR.num(st.amistad) + MR.AJ("amistad_final")))
        p.cambiar_ciudadania(MR.AJ("prestigio_final"))
        p.app.son("sueno_cumplido")
    contar(p, ms, [e.get("texto", "")], seguir)
    return True
