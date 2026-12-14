"""Los juegos de mesa: brisca, tute, mus, truco, chinchón, escoba, la guerra, parchís y ajedrez, contra rivales del juego
con nombre, carácter y nivel, en los bares, las tabernas y los casinos, o en casa con tu pareja, tus hijos o tus amigos.

Se juegan con menús, como el póquer y el dominó: cada opción es una jugada posible y el lector cuenta lo que hacen los
demás; el ajedrez tiene su pantalla, con el tablero recorrido con las flechas (mesa_ajedrez.py). En cada juego se lee la
mano o el tablero, se apuesta dinero si el sitio lo admite, los rivales comentan según su carácter, se dice el marcador y
quién gana, y la opción «Explicar las reglas» las cuenta enteras. Las reglas y la inteligencia están en mesa_reglas.py,
parchis.py y ajedrez.py; el truco, el chinchón, la escoba y la guerra, cada uno en su módulo (mesa_truco.py, mesa_chinchon.py,
mesa_escoba.py y mesa_guerra.py), con su menú.

Opciones (Opciones, Juegos de mesa, karaoke y torneos): cada juego se activa o no (mesa_brisca, mesa_tute, mesa_mus,
mesa_parchis, mesa_ajedrez, mesa_truco, mesa_chinchon, mesa_escoba, mesa_guerra), el nivel de los rivales (mesa_dificultad: el de cada rival o uno fijo para todos), si se
apuesta dinero (mesa_apuestas) y las señas del mus dichas por tu compañero (mus_senas).

Todo el contenido está en data/datos/ocio_mesa.json: los números y frases (ocio_mesa), los juegos y dónde se juegan con
sus reglas (juegos_mesa), los rivales (rivales_mesa) y los caracteres con sus frases (caracteres_mesa).
"""
from .i18n import tr
import random

from .ajustes import Ajustes
from .formato import euros
from . import mesa_reglas as R
from . import parchis as PA
from .menus import Menu, Opcion, SALIDAS

AJ = Ajustes("ocio_mesa", {
    "brisca_cartas": 3, "tute_cartas": 8, "mus_tantos": 40, "mus_envite": 2, "mus_simulaciones": 40,
    "parchis_fichas": 4, "parchis_comer": 20, "parchis_meta": 10, "parchis_seis_siete": 1,
    "error_facil": 30, "error_normal": 8, "error_dificil": 0,
    "ajedrez_prof_facil": 1, "ajedrez_prof_normal": 2, "ajedrez_prof_dificil": 3, "ajedrez_segundos": 1.5,
    "ajedrez_error_facil": 25, "ajedrez_error_normal": 5, "ajedrez_error_dificil": 0, "ajedrez_pausa": 0.9,
    "horas_brisca": 0.5, "horas_tute": 0.75, "horas_mus": 1.5, "horas_parchis": 1, "horas_ajedrez": 1,
    "animo_gana": 3, "animo_familia": 2, "afinidad": 2, "amistad": 3, "carino_hijo": 4, "comenta_prob": 35, "rivales_dia": 4,
    "truco_tantos": 30, "truco_simulaciones": 40, "chinchon_limite": 100, "chinchon_cierre": 5, "chinchon_menos_diez": 10, "chinchon_gana": 1,
    "chinchon_colocar": 1, "escoba_tantos": 21, "guerra_as_alto": 1, "guerra_boca_abajo": 1, "guerra_manos": 400,
    "horas_truco": 1, "horas_chinchon": 1, "horas_escoba": 0.75, "horas_guerra": 0.5,
}, {
    "frases_hijo_gana": [tr("{n} da un salto en la silla: «¡Te he ganado, te he ganado!»")],
    "frases_hijo_pierde": [tr("{n} se cruza de brazos: «La próxima te gano yo»")],
    "frases_amigo_gana": [tr("{n} se ríe: «Esta la pagas tú»")],
    "frases_amigo_pierde": [tr("{n} te choca la mano: «Bien jugado»")],
    "frases_pareja_gana": [tr("{n} te guiña un ojo: «Te he ganado, y lo sabes»")],
    "frases_pareja_pierde": [tr("{n} aplaude: «Vale, vale, eres buen[o|a]»")],
    "frases_sena": [tr("Tu compañero te hace una seña: {sena}.")],
    "frases_sin_sena": [tr("Tu compañero no te hace ninguna seña.")],
}, cero=("error_facil", "error_normal", "error_dificil", "ajedrez_error_facil", "ajedrez_error_normal", "ajedrez_error_dificil",
         "animo_gana", "animo_familia", "afinidad", "amistad", "carino_hijo", "comenta_prob", "horas_brisca", "horas_tute", "horas_mus",
         "horas_parchis", "horas_ajedrez", "ajedrez_pausa", "parchis_seis_siete", "parchis_comer", "parchis_meta",
         "chinchon_menos_diez", "chinchon_gana", "chinchon_colocar", "guerra_as_alto", "guerra_boca_abajo", "horas_truco", "horas_chinchon", "horas_escoba", "horas_guerra"))

JUEGOS = ("brisca", "tute", "mus", "parchis", "ajedrez", "truco", "chinchon", "escoba", "guerra")
FUERA_DE_SERVIDOR = ("truco", "chinchon", "escoba", "guerra")         # en un servidor en línea no salen
# Cuántos pueden jugar a cada uno, para elegirlo antes de empezar; los que no están aquí, a dos (el mus, a cuatro).
JUGADORES = {"brisca": [2, 4], "parchis": [2, 3, 4], "chinchon": [2, 3, 4], "escoba": [2, 3, 4], "guerra": [2, 3, 4]}
NIVELES = ("facil", "normal", "dificil")
NOMBRE_NIVEL = {"facil": tr("fácil"), "normal": tr("normal"), "dificil": tr("difícil")}
# Lo de serie si faltan los datos: los juegos, dónde se juegan y unos pocos rivales y caracteres.
JUEGOS_SERIE = [
    {"id": "brisca", "nombre": tr("Brisca"), "tipos": ["bar", "taberna", "casino"], "apuestas": [0, 10, 50], "casa": True, "ayuda": tr("La brisca, a dos o a cuatro por parejas."), "reglas": ""},
    {"id": "tute", "nombre": tr("Tute"), "tipos": ["bar", "taberna", "casino"], "apuestas": [0, 10, 50], "casa": True, "ayuda": tr("El tute a dos, con sus cantes."), "reglas": ""},
    {"id": "mus", "nombre": tr("Mus"), "tipos": ["bar", "taberna", "casino"], "apuestas": [0, 20, 100], "casa": False, "ayuda": tr("El mus a cuatro, por parejas."), "reglas": ""},
    {"id": "parchis", "nombre": tr("Parchís"), "tipos": ["bar", "casino"], "apuestas": [0, 5, 20], "casa": True, "ayuda": tr("El parchís de dos a cuatro."), "reglas": ""},
    {"id": "ajedrez", "nombre": tr("Ajedrez"), "tipos": ["casino", "taberna"], "apuestas": [0, 20, 100], "casa": True, "ayuda": tr("Una partida de ajedrez."), "reglas": ""},
    {"id": "truco", "nombre": tr("Truco (juego de cartas)"), "tipos": ["bar", "taberna", "casino"], "apuestas": [0, 10, 50], "casa": True, "ayuda": tr("El truco a dos, sin flor."), "reglas": ""},
    {"id": "chinchon", "nombre": tr("Chinchón"), "tipos": ["bar", "taberna", "casino"], "apuestas": [0, 10, 50], "casa": True, "ayuda": tr("El chinchón, de dos a cuatro."), "reglas": ""},
    {"id": "escoba", "nombre": tr("Escoba"), "tipos": ["bar", "taberna", "casino"], "apuestas": [0, 10, 50], "casa": True, "ayuda": tr("La escoba del quince, de dos a cuatro."), "reglas": ""},
    {"id": "guerra", "nombre": tr("La guerra"), "tipos": ["bar", "casino"], "apuestas": [0, 5, 20], "casa": True, "ayuda": tr("La guerra, de dos a cuatro."), "reglas": ""},
]
# Cómo se dice la opción de cada juego en el menú de un sitio.
TITULOS = {"brisca": tr("Jugar a la brisca"), "tute": tr("Jugar al tute"), "mus": tr("Jugar al mus"), "parchis": tr("Jugar al parchís"), "ajedrez": tr("Jugar al ajedrez"),
           "truco": tr("Jugar al truco"), "chinchon": tr("Jugar al chinchón"), "escoba": tr("Jugar a la escoba"), "guerra": tr("Jugar a la guerra")}
RIVALES_SERIE = [
    {"id": "remedios", "nombre": "Remedios", "genero": "m", "nivel": "dificil", "caracter": "veterano", "juegos": [], "saludo": ""},
    {"id": "anselmo", "nombre": "Anselmo", "genero": "h", "nivel": "normal", "caracter": "charlatan", "juegos": [], "saludo": ""},
    {"id": "nacho", "nombre": "Nacho", "genero": "h", "nivel": "facil", "caracter": "novato", "juegos": [], "saludo": ""},
    {"id": "pili", "nombre": "Pili", "genero": "m", "nivel": "normal", "caracter": "picara", "juegos": [], "saludo": ""},
]
CARACTER_SERIE = {"id": "amistoso", "nombre": tr("amistoso"), "frases_buena": [tr("{n} sonríe.")], "frases_mala": [tr("{n} resopla.")],
                  "frases_gana": [tr("{n} recoge las cartas: «Otra vez será»")], "frases_pierde": [tr("{n} te da la mano: «Bien jugado»")]}


def _lista(p, clave, serie=()):
    datos = p.datos.get(clave) if hasattr(p, "datos") else None
    v = [x for x in (datos or []) if isinstance(x, dict) and x.get("id")]
    return v or [dict(x) for x in serie]


def configurar(d):
    """Los números de los niveles para las reglas (cuánto se equivoca cada uno)."""
    R.configurar(AJ)


# ===================================================================== qué hay y dónde
def juego_activo(p, ident):
    if ident in FUERA_DE_SERVIDOR and getattr(p, "en_servidor", False):
        return False
    return bool(p.cfg[f"mesa_{ident}"])


def sonar(app, nombre, respaldo, **kw):
    """Un sonido que puede no estar todavía en el pack: si falta, suena el de respaldo."""
    kw.setdefault("cat", "interfaz")
    return app.son(nombre if nombre in getattr(app.mez, "sonidos", {}) else respaldo, **kw)


def juego_def(p, ident):
    return next((g for g in _lista(p, "juegos_mesa", JUEGOS_SERIE) if g["id"] == ident), None)


def juegos_en(p, l):
    """Los juegos de mesa de ese lugar: por su tipo, su identificador o su campo «mesa», y con su opción puesta."""
    propios = l.get("mesa") or []
    return [g for g in _lista(p, "juegos_mesa", JUEGOS_SERIE) if g["id"] in JUEGOS and juego_activo(p, g["id"]) and
            (l.tipo in (g.get("tipos") or []) or l.id in (g.get("lugares") or []) or g["id"] in propios)]


def juegos_casa(p):
    return [g for g in _lista(p, "juegos_mesa", JUEGOS_SERIE) if g["id"] in JUEGOS and juego_activo(p, g["id"]) and g.get("casa")]


def caracter(p, ident):
    c = next((x for x in _lista(p, "caracteres_mesa") if x["id"] == ident), None)
    return c or CARACTER_SERIE


def frase_rival(p, r, clave, **kw):
    """Una frase del carácter del rival (frases_buena, frases_mala, frases_gana, frases_pierde, frases_envite...)."""
    from .familia import huecos
    c = caracter(p, r.get("caracter") or "amistoso")
    lista = [x for x in (c.get(clave) or []) if str(x).strip()] or (CARACTER_SERIE.get(clave) or [])
    if not lista:
        return ""
    return huecos(random.choice(lista), r, n=r.get("nombre", ""), **kw)


def comenta(p, r, clave, **kw):
    """A veces, no siempre, el rival dice algo: así no se repite y no satura."""
    if r is None or r.get("tipo") == "tu" or random.random() * 100 >= AJ("comenta_prob"):
        return ""
    return frase_rival(p, r, clave, **kw)


def nivel_de(p, r):
    """El nivel con el que juega: el suyo, o el que fija la opción para todos."""
    fijo = p.cfg["mesa_dificultad"]
    if fijo in NIVELES:
        return fijo
    n = r.get("nivel")
    return n if n in NIVELES else "normal"


def rivales_para(p, juego):
    return [r for r in _lista(p, "rivales_mesa", RIVALES_SERIE) if not r.get("juegos") or juego in r["juegos"]]


def rival_de_datos(r):
    d = dict(r)
    d["tipo"] = "rival"
    return d


def del_local(p, l, juego):
    """La gente del local que juega a eso hoy: cambia cada día."""
    rng = random.Random(f"mesa:{p.dia}:{l.id if l is not None else 'casa'}:{juego}")
    cand = rivales_para(p, juego)
    return [rival_de_datos(r) for r in rng.sample(cand, min(len(cand), max(1, AJ.entero("rivales_dia"))))]


def _rng_nivel(semilla):
    return random.Random(semilla).choice(("facil", "normal", "normal", "dificil"))


def rival_amigo(c):
    return {"id": "amigo", "nombre": c["nombre"], "genero": c.get("genero", "h"), "nivel": _rng_nivel("amigo" + str(c.get("nombre"))),
            "caracter": "amistoso", "tipo": "amigo"}


def rival_acompanante(p):
    a = p.acompanante
    if not a:
        return None
    return {"id": "acompanante", "nombre": a["nombre"], "genero": a.get("genero", "h"), "pid": a.get("pid"), "nivel": _rng_nivel(str(a.get("pid"))),
            "caracter": "amistoso", "tipo": "acompanante"}


def rival_pareja(pers):
    return {"id": "pareja", "nombre": pers["nombre"], "genero": pers.get("genero", "h"), "pid": pers["id"], "nivel": _rng_nivel(str(pers.get("id"))),
            "caracter": "amistoso", "tipo": "cita"}


def rival_hijo(p, h):
    etapa = p.fam_etapa(h)["id"]
    return {"id": "hijo", "nombre": h.get("nombre") or tr("tu hijo"), "genero": h.get("genero", "h"), "hijo": h,
            "nivel": {"nino": "facil", "adolescente": "normal"}.get(etapa, "normal"), "caracter": "nino" if etapa == "nino" else "amistoso", "tipo": "hijo"}


def rival_txt(p, r):
    c = caracter(p, r.get("caracter") or "amistoso").get("nombre", "")
    partes = [r["nombre"]]
    if c and r.get("tipo") == "rival":
        partes.append(c)
    partes.append(tr("nivel {n}").format(n=NOMBRE_NIVEL[nivel_de(p, r)]))
    return ", ".join(partes)


# ===================================================================== en los lugares y en casa
def con_mesa(p, l, menu):
    """Añade al menú de un bar, una taberna o un casino los juegos de mesa, el karaoke y el tablón de los torneos."""
    if not opciones_lugar(p, l):
        return
    fuente = menu._fuente

    def ops():
        base = list(fuente() if callable(fuente) else fuente)
        nuevas = opciones_lugar(p, l)
        donde = len(base) - 1 if base and base[-1].texto.startswith(SALIDAS) else len(base)
        base[donde:donde] = nuevas
        return base
    menu._fuente = ops
    menu.refrescar(False)


def opciones_lugar(p, l):
    from . import karaoke, torneos
    ops = []
    for g in juegos_en(p, l):
        ops.append(Opcion(TITULOS.get(g["id"]) or g["nombre"], (lambda g=g: menu_preparar(p, l, g)), ayuda=g.get("ayuda", "")))
    ops += karaoke.opciones_lugar(p, l)
    ops += torneos.opciones_lugar(p, l)
    return ops


def opciones_casa(p, l):
    """En el menú de tu casa: echar una partida con quien está en casa (tu pareja, tus hijos) o con un amigo que llamas."""
    juegos = juegos_casa(p)
    if not juegos:
        return []
    return [Opcion(tr("Juegos de mesa en casa"), lambda: menu_casa(p, l),
                   ayuda=tr("Brisca, tute, parchís, ajedrez, truco, chinchón, escoba o la guerra con tu pareja, tus hijos o un amigo al que llamas. "
                            "Sin dinero de por medio: os acerca, ganes o pierdas."))]


def candidatos_casa(p, l):
    out = []
    try:
        pers = p.conviviente()
        if pers is not None and l.id == p.j.convive_casa and p.pareja_en_casa():
            out.append(rival_pareja(pers))
    except Exception:
        pass
    try:
        if p.fam_activa():
            for h in p.fam_hijos():
                if p.fam_en_casa(h, l) and p.fam_etapa(h)["id"] in ("nino", "adolescente", "adulto"):
                    out.append(rival_hijo(p, h))
    except Exception:
        pass
    a = rival_acompanante(p)
    if a:
        out.append(a)
    return out


def menu_casa(p, l):
    app = p.app

    def ops():
        o = []
        for g in juegos_casa(p):
            o.append(Opcion(g["nombre"], (lambda g=g: menu_preparar(p, l, g, en_casa=True)), ayuda=g.get("ayuda", "")))
        o.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        return o
    quien = candidatos_casa(p, l)
    intro = tr("En casa: {v}").format(v=", ".join(r["nombre"] for r in quien)) if quien else tr("No hay nadie más en casa: llama a un amigo desde el menú de cada juego")
    m = Menu(app, tr("Juegos de mesa en casa"), ops, intro=intro)
    app.abrir(m)
    return m


# ===================================================================== antes de jugar
def menu_preparar(p, l, g, en_casa=False, al_terminar=None, rivales=None, torneo=None):
    """Contra quién, cuántos jugáis, cuánto os jugáis y las reglas. Con rivales fijos (un torneo), solo empezar."""
    from . import ocio
    app = p.app
    ident = g["id"]
    if p.mision or p.trabajo:
        app.son("error")
        p.decir(tr("Termina antes lo que tienes entre manos."), True)
        return None
    cands = list(rivales or ((candidatos_casa(p, l) if en_casa else []) + ([] if en_casa else del_local(p, l, ident))))
    if not en_casa and not rivales:
        a = rival_acompanante(p)
        if a and all(x.get("tipo") != "acompanante" for x in cands):
            cands.insert(0, a)
    apuestas = [int(x) for x in (g.get("apuestas") or [0])] or [0]
    con_dinero = bool(p.cfg["mesa_apuestas"]) and not en_casa and not torneo and len(apuestas) > 1
    sel = {"rival": cands[0] if rivales else None, "apuesta": min(1, len(apuestas) - 1) if con_dinero else 0,
           "jugadores": 4 if ident == "mus" else 2, "color": "azar", "companero": None}
    if ident in ("parchis", "chinchon", "escoba", "guerra") and len(cands) >= 3 and en_casa:
        sel["jugadores"] = min(4, len(cands) + 1)

    def elegir(r):
        def f():
            sel["rival"] = r
            app.son("menu_ok")
            if r.get("saludo"):
                from .familia import huecos
                p.decir(huecos(r["saludo"], r, n=r["nombre"]), True)
            elif r.get("tipo") == "rival":
                t = frase_rival(p, r, "frases_saludo")
                if t:
                    p.decir(t, True)
            m.refrescar(False)
            m.i = next((k for k, o in enumerate(m.opciones) if o.texto.startswith(tr("Empezar"))), 0)
            m.leer()
        return f

    def llamar_amigo(c):
        def f():
            if random.random() < 0.2:
                app.son("rechazo")
                p.decir(ocio.AJ.frase("frases_amigo_no", n=c["nombre"]), True)
                return
            p.pasar_horas(0.25)
            p.decir(ocio.AJ.frase("frases_amigo_viene", n=c["nombre"]), True)
            r = rival_amigo(c)
            cands.append(r)
            elegir(r)()
        return f

    def empezar():
        r = sel["rival"]
        if r is None:
            app.son("error")
            p.decir(tr("Elige antes contra quién juegas."), True)
            return
        apuesta = apuestas[sel["apuesta"]] if con_dinero else 0
        otros = [x for x in cands if x is not r] + [x for x in del_local(p, l, ident) if x["nombre"] not in {y["nombre"] for y in cands}]
        if not otros:
            otros = [rival_de_datos(x) for x in RIVALES_SERIE if x["nombre"] != r["nombre"]]
        n = sel["jugadores"]
        if ident == "mus":
            n = 4
        jugadores = [r]
        companero = None
        if n == 4 and ident in ("mus", "brisca"):
            companero = sel["companero"] if sel["companero"] is not None and sel["companero"] is not r else otros.pop(0)
            otros = [x for x in otros if x is not companero]
            jugadores = [r, companero, otros.pop(0) if otros else dict(RIVALES_SERIE[0], tipo="rival")]
        elif n > 2:
            jugadores = [r] + otros[:n - 2]
        if apuesta and not p.pagar(apuesta):
            return
        app.cerrar(m)
        ctx = {"juego": ident, "rivales": jugadores, "rival": r, "companero": companero, "apuesta": apuesta, "lugar": getattr(l, "id", None),
               "en_casa": en_casa, "al_terminar": al_terminar, "torneo": torneo, "color": sel["color"], "horas": AJ(f"horas_{ident}")}
        lanzar(p, ctx)

    def ops():
        o = []
        r = sel["rival"]
        o.append(Opcion(lambda: tr("Contra: {v}").format(v=rival_txt(p, r) if r else tr("sin elegir")),
                        ayuda=tr("Con quién juegas. Elige abajo. Su nivel dice cómo juega: fácil se equivoca a menudo; difícil, casi nunca.")))
        if not rivales:
            for x in cands:
                o.append(Opcion(tr("Jugar con {v}").format(v=rival_txt(p, x)), elegir(x),
                                ayuda=tr("Alguien del local, con su carácter: lo notarás en lo que dice.") if x.get("tipo") == "rival" else tr("Una partida juntos os acerca, ganes o pierdas.")))
            for c in ocio.amigos(p)[:5]:
                o.append(Opcion(tr("Llamar a {n} para echar una partida").format(n=c["nombre"]), llamar_amigo(c),
                                ayuda=tr("Un amigo que te dio su número. Si puede, viene en un rato; jugar juntos os hace más amigos.")))
        if ident in JUGADORES and not rivales:
            opciones_n = JUGADORES[ident]
            o.append(Opcion(lambda: tr("Jugadores: {n}").format(n=sel["jugadores"]) + (tr(", por parejas") if ident == "brisca" and sel["jugadores"] == 4 else ""), None,
                            ajuste=lambda d: sel.update(jugadores=opciones_n[(opciones_n.index(sel["jugadores"]) + d) % len(opciones_n)] if sel["jugadores"] in opciones_n else 2),
                            ayuda=tr("Con izquierda y derecha. En la brisca, dos o cuatro por parejas: tu compañero se sienta enfrente. En los demás, de dos a {n}, "
                                     "cada uno por su cuenta: los que faltan los pone el local.").format(n=max(opciones_n))))
        if (ident == "mus" or (ident == "brisca" and sel["jugadores"] == 4)) and not rivales:
            posibles = [x for x in cands if x is not sel["rival"]]
            if posibles:
                def cambiar_comp(d):
                    actual = posibles.index(sel["companero"]) if sel["companero"] in posibles else -1
                    sel["companero"] = posibles[(actual + d) % len(posibles)]
                o.append(Opcion(lambda: tr("Tu compañero: {v}").format(v=rival_txt(p, sel["companero"]) if sel["companero"] in posibles else tr("quien diga el local")), None,
                                ajuste=cambiar_comp, ayuda=tr("Con izquierda y derecha: quién juega contigo, por parejas. Sin elegir, uno del local.")))
        if ident == "ajedrez":
            colores = ["azar", "w", "b"]
            nombres = {"azar": tr("a suertes"), "w": tr("blancas, empiezas tú"), "b": tr("negras")}
            o.append(Opcion(lambda: tr("Juegas con: {v}").format(v=nombres[sel["color"]]), None,
                            ajuste=lambda d: sel.update(color=colores[(colores.index(sel["color"]) + d) % 3]),
                            ayuda=tr("Con izquierda y derecha. Las blancas mueven primero.")))
        if con_dinero:
            o.append(Opcion(lambda: tr("Apuesta: {v}").format(v=euros(apuestas[sel["apuesta"]]) if apuestas[sel["apuesta"]] else tr("sin apuesta")), None,
                            ajuste=lambda d: sel.update(apuesta=(sel["apuesta"] + d) % len(apuestas)),
                            ayuda=tr("Con izquierda y derecha. Cada jugador pone lo mismo al empezar y quien gana se lo lleva todo; en un empate, cada uno recupera lo suyo. "
                                     "Si dejas la partida a medias, lo pierdes.")))
        o.append(Opcion(tr("Explicar las reglas"), lambda: p.decir(reglas(p, ident), True), ayuda=tr("Las reglas de este juego, como se juegan aquí, y cómo se juega con el teclado o el mando.")))
        o.append(Opcion(tr("Empezar"), empezar, ayuda=(g.get("ayuda", "") + " " + tr("Dentro, cada opción es una jugada; F1 la explica.")).strip()))
        o.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        return o
    titulo = (lambda: g["nombre"] + ". " + tr("Tienes {v}").format(v=euros(p.j.dinero))) if con_dinero else g["nombre"]
    m = Menu(app, titulo, ops, intro=tr("Elige con quién juegas") if not rivales else (torneo or {}).get("intro"))
    app.abrir(m)
    return m


def reglas(p, ident):
    g = juego_def(p, ident) or {}
    t = (g.get("reglas") or g.get("ayuda") or "").strip()
    teclas = {
        "ajedrez": tr("Con el teclado o el mando: las flechas recorren el tablero casilla a casilla, Intro elige la pieza y la casilla adonde va, Escape suelta la pieza o, pulsado dos veces, "
                      "te rindes; el Tabulador dice el material, la N la última jugada y si hay jaque, la D tus piezas y las suyas, y F1 las teclas."),
    }.get(ident, tr("Se juega con el menú: cada opción es una jugada, Intro la hace y F1 la explica. Abajo están tu mano, la mesa, el marcador y estas reglas."))
    return (t + " " + teclas).strip()


def lanzar(p, ctx):
    """Abre la partida preparada."""
    ident = ctx["juego"]
    if ident in ("brisca", "tute", "mus", "truco", "chinchon", "escoba", "guerra"):
        p.app.son("mesa_barajar", vol=0.7)
    if ident in FUERA_DE_SERVIDOR:
        from . import mesa_chinchon, mesa_escoba, mesa_guerra, mesa_truco          # importan este módulo: aquí se cerraría el ciclo
        return {"truco": mesa_truco, "chinchon": mesa_chinchon, "escoba": mesa_escoba, "guerra": mesa_guerra}[ident].jugar(p, ctx)
    if ident in ("brisca", "tute"):
        return jugar_bazas(p, ctx)
    if ident == "mus":
        return jugar_mus(p, ctx)
    if ident == "parchis":
        return jugar_parchis(p, ctx)
    from . import mesa_ajedrez
    pant = mesa_ajedrez.PantallaAjedrez(p, ctx)
    p.app.abrir(pant)
    return pant


# ===================================================================== al acabar
def terminar(p, ctx, resultado, texto=""):
    """El final de una partida de mesa: el dinero, lo que dice el rival, la relación con quien ha jugado y la hora.
    resultado: gana, pierde, empate o abandona."""
    from . import ocio
    app = p.app
    o = ocio.estado(p)
    clave = "mesa_" + ctx["juego"]
    o["jugadas"][clave] = int(o["jugadas"].get(clave, 0)) + 1
    partes = [texto] if texto else []
    apuesta = int(ctx.get("apuesta", 0) or 0)
    rivales = [r for r in ctx.get("rivales") or [] if r]
    contrarios = [r for r in rivales if r is not ctx.get("companero")]
    if resultado == "gana":
        o["ganadas"][clave] = int(o["ganadas"].get(clave, 0)) + 1
        if apuesta:
            bote = apuesta * (1 + len(contrarios))
            if ctx.get("companero") is not None:
                bote = apuesta * 2                                # por parejas, lo tuyo y lo de uno de ellos
            p.dar_dinero(bote)
            partes.append(tr("Te llevas {v}.").format(v=euros(bote)))
    elif resultado == "empate" and apuesta:
        p.dar_dinero(apuesta)
        partes.append(tr("Empate: recuperas tu apuesta."))
    elif resultado in ("pierde", "abandona") and apuesta:
        partes.append(tr("Pierdes {v}.").format(v=euros(apuesta)))
    r = ctx.get("rival")
    if r and resultado in ("gana", "pierde"):
        from .familia import huecos
        tipo = r.get("tipo")
        gana_rival = resultado == "pierde"
        if tipo == "hijo":
            partes.append(huecos(AJ.frase("frases_hijo_gana" if gana_rival else "frases_hijo_pierde"), r, n=r["nombre"]))
        elif tipo in ("cita", "acompanante"):
            partes.append(huecos(AJ.frase("frases_pareja_gana" if gana_rival else "frases_pareja_pierde"), r, n=r["nombre"]))
        elif tipo == "amigo":
            partes.append(huecos(AJ.frase("frases_amigo_gana" if gana_rival else "frases_amigo_pierde"), r, n=r["nombre"]))
        else:
            partes.append(frase_rival(p, r, "frases_gana" if gana_rival else "frases_pierde"))
    if resultado != "abandona":
        familia = False
        for x in rivales:
            tipo = x.get("tipo")
            if tipo == "hijo" and isinstance(x.get("hijo"), dict):
                h = x["hijo"]
                h["carino"] = min(100, float(h.get("carino", 50) or 50) + AJ("carino_hijo"))
                familia = True
            elif tipo == "cita" and x.get("pid"):
                p.sumar_afinidad(x["pid"], AJ.entero("afinidad"))
                familia = True
            elif tipo == "acompanante" and p.acompanante:
                p.acompanante["puntos"] = int(p.acompanante.get("puntos", 0)) + AJ.entero("afinidad")
            elif tipo == "amigo":
                c = next((y for y in p.j.conocidos if y.get("nombre") == x["nombre"]), None)
                if c is not None:
                    c["amistad"] = min(100, int(c.get("amistad", 0) or 0) + AJ.entero("amistad"))
                    c["ultimo"] = p.dia
        if resultado == "gana" and AJ.entero("animo_gana"):
            p.cambiar_animo(AJ.entero("animo_gana"))
        elif familia and AJ.entero("animo_familia"):
            p.cambiar_animo(AJ.entero("animo_familia"))
    if ctx.get("horas"):
        p.pasar_horas(float(ctx["horas"]))
    if apuesta or resultado == "gana":
        partes.append(tr("Tienes {v}.").format(v=euros(p.j.dinero)))
    app.son("mision_ok" if resultado == "gana" else "mision_fallo" if resultado in ("pierde", "abandona") else "menu_ok", vol=0.6)
    p.decir(" ".join(x for x in partes if x), True)
    fin = ctx.get("al_terminar")
    if fin:
        fin(resultado)


def confirmar_abandono(p, al_si):
    app = p.app
    m = Menu(app, tr("¿Dejar la partida a medias? Cuenta como perdida"), [
        Opcion(tr("No, seguir jugando"), lambda: app.cerrar(m)),
        Opcion(tr("Sí, dejarla"), lambda: (app.cerrar(m), al_si()), ayuda=tr("Si había apuesta, la pierdes."))])
    app.abrir(m)


# ===================================================================== brisca y tute
def _nombres(p, ctx, n):
    """Los nombres en la mesa: tú, y los rivales en orden. Con cuatro, tu compañero se sienta enfrente (el 2)."""
    riv = ctx["rivales"]
    if n == 4:
        comp = ctx.get("companero") or riv[1]
        otros = [x for x in riv if x is not comp]
        return {0: tr("Tú"), 1: otros[0]["nombre"], 2: comp["nombre"], 3: otros[1]["nombre"] if len(otros) > 1 else tr("Jugador 4")}, \
            {1: otros[0], 2: comp, 3: otros[1] if len(otros) > 1 else otros[0]}
    return {0: tr("Tú"), 1: riv[0]["nombre"]}, {1: riv[0]}


def jugar_bazas(p, ctx, rng=None):
    app = p.app
    ident = ctx["juego"]
    n = 4 if ident == "brisca" and len(ctx["rivales"]) >= 3 else 2
    nombres, quien = _nombres(p, ctx, n)
    niveles = {i: nivel_de(p, r) for i, r in quien.items()}
    cartas = AJ.entero("brisca_cartas") if ident == "brisca" else AJ.entero("tute_cartas")
    juego = R.Bazas(ident, n, max(1, min(cartas, 40 // n - 1)), rng=rng, niveles=niveles)      # siempre queda mazo con su muestra
    est = {"juego": juego, "acabado": False}
    nombre_juego = tr("Brisca") if ident == "brisca" else tr("Tute")

    def nombre_eq(eq):
        if n == 4:
            return tr("tu pareja") if eq == 0 else tr("la pareja de {a} y {b}").format(a=nombres[1], b=nombres[3])
        return tr("tú") if eq == 0 else nombres[1]

    def marcador():
        if n == 4:
            return tr("Tu pareja lleva {a} puntos; la de {r}, {b}.").format(a=juego.puntos[0], r=nombres[1] + " " + tr("y") + " " + nombres[3], b=juego.puntos[1])
        return tr("Llevas {a} puntos; {r}, {b}.").format(a=juego.puntos[0], r=nombres[1], b=juego.puntos[1])

    def muestra_txt():
        if juego.mazo:
            return tr("La muestra es el {c}: pintan {p}. Quedan {k} cartas en el mazo.").format(c=R.carta_txt(juego.muestra), p=R.PALOS[juego.triunfo], k=len(juego.mazo))
        return tr("Pintan {p}. Ya no queda mazo{a}.").format(p=R.PALOS[juego.triunfo], a=tr(": hay que seguir el palo y ganar si se puede") if juego.tute else "")

    def mano_txt():
        return tr("Tu mano: {c}.").format(c=R.cartas_txt(sorted(juego.manos[0], key=lambda c: (c[1], R.ORDEN_BAZA.index(c[0])))))

    def mesa_txt():
        if not juego.mesa:
            return tr("La mesa está vacía.")
        return tr("En la mesa: {v}.").format(v=", ".join(tr("{q}, el {c}").format(q=nombres[i], c=R.carta_txt(c)) for i, c in juego.mesa))

    def cerrar_baza(res, relato):
        g, pts, cs = res
        quien_g = nombres[g]
        relato.append(tr("Baza para {q}: {n} puntos.").format(q=quien_g if g else tr("ti"), n=pts) if pts else tr("Baza para {q}, sin puntos.").format(q=quien_g if g else tr("ti")))
        if g and g in quien and pts >= 10:
            t = comenta(p, quien[g], "frases_buena")
            if t:
                relato.append(t)
        elif g == 0 and pts >= 10 and 1 in quien:
            t = comenta(p, quien[1], "frases_mala")
            if t:
                relato.append(t)

    def avanzar(relato, antes=None):
        """Juegan los demás hasta que te toca o se acaba. antes: tu mano antes de tu jugada, para decir lo que robas."""
        antes = list(juego.manos[0]) if antes is None else antes
        for _ in range(60):
            if juego.fin:
                break
            i = juego.turno
            if i == 0:
                break
            if not juego.mesa:
                for que, v in juego.decidir_extras(i):
                    if que == "tute":
                        relato.append(tr("¡{q} canta tute!").format(q=nombres[i]))
                    elif que == "cante":
                        palo, pts = v
                        app.son("mesa_cante", vol=0.7)
                        relato.append(tr("{q} canta las {n} en {p}.").format(q=nombres[i], n=pts, p=R.PALOS[palo]))
                        if i in quien:
                            t = comenta(p, quien[i], "frases_buena")
                            if t:
                                relato.append(t)
                    elif que == "siete":
                        relato.append(tr("{q} cambia el siete por la muestra.").format(q=nombres[i]))
                if juego.fin:
                    break
            c = juego.elegir(i)
            res = juego.jugar(i, c)
            relato.append(tr("{q} juega el {c}.").format(q=nombres[i], c=R.carta_txt(c)))
            if res:
                cerrar_baza(res, relato)
        app.son("mesa_carta", vol=0.6)
        nuevas = [c for c in juego.manos[0] if c not in antes]
        if nuevas and not juego.fin:
            relato.append(tr("Robas el {c}.").format(c=R.carta_txt(nuevas[0])))
        if juego.fin:
            acabar(relato)
            return
        if juego.cantes_posibles(0) or juego.puede_tute(0):
            relato.append(tr("Puedes cantar."))
        relato.append(tr("Te toca.") + " " + (mesa_txt() if juego.mesa else tr("Sales tú.")))
        m.i = 0
        m.refrescar(False)
        app.decir(" ".join(relato), True)

    def acabar(relato):
        est["acabado"] = True
        g = juego.ganador()
        if juego.tute_de is not None:
            relato.append(tr("Tute de reyes o de caballos: gana {q}.").format(q=nombre_eq(R.equipo(juego.tute_de, n))))
        else:
            relato.append(tr("Se acaba la partida.") + " " + marcador())
        resultado = "empate" if g is None else "gana" if g == 0 else "pierde"
        app.cerrar(m)
        terminar(p, ctx, resultado, " ".join(relato))

    def jugar(c):
        def f():
            if est["acabado"] or juego.turno != 0:
                return
            antes = list(juego.manos[0])
            res = juego.jugar(0, c)
            relato = [tr("Juegas el {c}.").format(c=R.carta_txt(c))]
            app.son("mesa_carta", vol=0.7)
            if res:
                cerrar_baza(res, relato)
            avanzar(relato, antes)
        return f

    def cantar(palo):
        def f():
            v = juego.cantar(0, palo)
            if v:
                app.son("mesa_cante", vol=0.8)
                t = tr("Cantas las {n} en {p}.").format(n=v, p=R.PALOS[palo]) + " " + marcador()
                rv = comenta(p, quien.get(1), "frases_mala")
                m.refrescar(False)
                app.decir(t + (" " + rv if rv else ""), True)
        return f

    def tute():
        if juego.cantar_tute(0):
            app.son("mesa_cante", vol=0.9)
            acabar([tr("¡Cantas tute!")])

    def siete():
        if juego.cambiar_siete(0):
            app.son("mesa_carta", vol=0.5)
            m.refrescar(False)
            app.decir(tr("Cambias el siete por la muestra: ahora tienes el {c}.").format(c=R.carta_txt(juego.manos[0][-1])), True)

    def ops():
        o = []
        if est["acabado"]:
            return [Opcion(tr("Volver"), lambda: app.cerrar(m))]
        if juego.turno == 0:
            jug = juego.jugables(0)
            for c in sorted(jug, key=lambda c: (c[1], R.ORDEN_BAZA.index(c[0]))):
                valor = R.VALOR_BAZA.get(c[0], 0)
                extra = (tr(", triunfo") if c[1] == juego.triunfo else "") + (tr(", vale {n}").format(n=valor) if valor else "")
                o.append(Opcion(tr("Jugar el {c}{e}").format(c=R.carta_txt(c), e=extra), jugar(c), callado=True,
                                ayuda=tr("La pones en la mesa. Gana la baza la carta más alta del palo que ha salido, salvo que alguien eche triunfo: entonces gana el triunfo más alto.")
                                + (" " + tr("Sin mazo hay que seguir el palo y ganar si se puede; si no tienes del palo, echar triunfo. Solo salen las que puedes jugar.") if juego.arrastre() else "")))
            for palo in juego.cantes_posibles(0):
                o.append(Opcion(tr("Cantar las {n} en {p}").format(n=40 if palo == juego.triunfo else 20, p=R.PALOS[palo]), cantar(palo), callado=True,
                                ayuda=tr("Tienes el rey y el caballo de ese palo y acabas de ganar una baza: suman veinte, o cuarenta si es el triunfo. Cada palo se canta una vez.")))
            if juego.puede_tute(0):
                o.append(Opcion(tr("Cantar tute"), tute, callado=True, ayuda=tr("Los cuatro reyes o los cuatro caballos: ganas la partida.")))
            if juego.puede_cambiar_siete(0):
                o.append(Opcion(tr("Cambiar el siete de triunfo por la muestra"), siete, callado=True,
                                ayuda=tr("Te quedas con la muestra, que suele valer más, y el siete pasa a ser la última carta del mazo.")))
        o.append(Opcion(mano_txt, ayuda=tr("Tus cartas, por palos.")))
        o.append(Opcion(mesa_txt, ayuda=tr("Lo que hay jugado en esta baza.")))
        o.append(Opcion(muestra_txt, ayuda=tr("La muestra dice el palo que pinta: el triunfo, que gana a todos los demás.")))
        o.append(Opcion(marcador, ayuda=tr("Los puntos de las bazas ganadas. El as vale 11; el tres, 10; el rey, 4; el caballo, 3; la sota, 2; las demás, nada.")))
        o.append(Opcion(tr("Explicar las reglas"), lambda: app.decir(reglas(p, ident), True), ayuda=tr("Te lee las reglas de este juego.")))
        o.append(Opcion(tr("Dejar la partida"), lambda: confirmar_abandono(p, lambda: (app.cerrar(m), terminar(p, ctx, "abandona", tr("Dejas la partida.")))),
                        ayuda=tr("Cuenta como perdida.")))
        return o
    m = Menu(app, lambda: nombre_juego + ". " + marcador(), ops, escapable=False)
    est["menu"] = m
    app.abrir(m)
    app.son("mesa_repartir", vol=0.7)
    contra = ", ".join(r["nombre"] for r in quien.values())
    intro = [tr("{j} contra {r}.").format(j=nombre_juego, r=contra) if n == 2 else
             tr("{j} a cuatro: tu compañero es {c}; enfrente, {a} y {b}.").format(j=nombre_juego, c=nombres[2], a=nombres[1], b=nombres[3]), muestra_txt(), mano_txt()]
    juego.turno = juego.salida = random.randrange(n) if rng is None else 0
    if juego.turno != 0:
        intro.append(tr("Sale {q}.").format(q=nombres[juego.turno]))
    avanzar(intro)
    return m, juego


# ===================================================================== mus
def jugar_mus(p, ctx, rng=None):
    app = p.app
    nombres, quien = _nombres(p, ctx, 4)
    niveles = {i: nivel_de(p, r) for i, r in quien.items()}
    juego = R.Mus(rng=rng, niveles=niveles, objetivo=AJ.entero("mus_tantos"), humano=0, envite=AJ.entero("mus_envite"), sims=AJ.entero("mus_simulaciones"))
    juego.nombres = nombres
    juego.equipos = {0: tr("tu pareja"), 1: tr("la pareja de {a} y {b}").format(a=nombres[1], b=nombres[3])}
    est = {"acabado": False, "descarte": set(), "manos": 0, "mano_dicha": False, "sena": -1}

    def mano_txt():
        c = juego.cartas[0]
        return tr("Tus cartas: {c}. Llevas {p}; {j}.").format(c=R.cartas_txt(sorted(c, key=lambda x: -R.rango_mus(x[0]))), p=R.pares_txt(c), j=R.juego_txt(c))

    def lance_txt():
        if juego.fase in ("mus", "descarte"):
            return tr("Estáis en el mus: se decide si se cambian cartas.")
        a = getattr(juego, "apuesta", None)
        t = tr("Se juega {l}.").format(l=R.NOMBRE_LANCE.get(juego.lance or "grande"))
        if a:
            t += " " + (tr("Hay un órdago de {q}.").format(q=nombres[a["quien"]]) if a["ordago"] else tr("Hay un envite de {n}, de {q}.").format(n=a["cantidad"], q=nombres[a["quien"]]))
        hechos = [tr("{l}: {v}").format(l=R.NOMBRE_LANCE[k], v={"paso": tr("en paso"), "querido": tr("querido a {n}").format(n=r.get("cantidad", 0)),
                                                                 "no_querido": tr("no querido"), "solo": tr("de una sola pareja"), "nadie": tr("nadie")}[r["tipo"]])
                  for k, r in juego.registro.items()]
        if hechos:
            t += " " + tr("Hasta ahora: {v}.").format(v=", ".join(hechos))
        return t

    def sena():
        if not p.cfg["mus_senas"]:
            return ""
        s = juego.sena(2)
        return AJ.frase("frases_sena", sena=s) if s else AJ.frase("frases_sin_sena")

    def comentarios(relato):
        """Lo que dicen los rivales al envidar o echar un órdago, según su carácter."""
        out = []
        for t in relato:
            out.append(t)
            for i in (1, 3):
                if t.lstrip("¡").startswith(nombres[i] + ":") and (tr("órdago") in t or tr("envido") in t):
                    f = comenta(p, quien[i], "frases_envite")
                    if f:
                        out.append(f)
                    if tr("órdago") in t:
                        app.son("mus_ordago", vol=0.8)
        return out

    def avanzar(antes=()):
        juego.avanzar()
        relato = list(antes) + comentarios(juego.relato)
        juego.relato = []
        if juego.fin:
            acabar(relato)
            return
        if juego.manos_jugadas != est["manos"]:                  # se ha contado una mano y empieza otra
            est["manos"] = juego.manos_jugadas
            est["mano_dicha"] = False
            app.son("mesa_repartir", vol=0.6)
            relato.append(tr("Nueva mano. Es mano {m}.").format(m=nombres[juego.mano]))
        if juego.fase == "lances" and est["sena"] != juego.manos_jugadas and p.cfg["mus_senas"]:
            est["sena"] = juego.manos_jugadas
            relato.append(sena())
        pr = juego.pregunta or {}
        if pr.get("tipo") == "mus":
            if not est["mano_dicha"]:
                est["mano_dicha"] = True
                relato.append(mano_txt())
            relato.append(tr("¿Mus o no hay mus?"))
        elif pr.get("tipo") == "descarte":
            est["descarte"] = set()
            relato.append(tr("Elige de qué cartas te descartas."))
        elif pr.get("tipo") == "hablar":
            relato.append(tr("Te toca hablar a {l}.").format(l=R.NOMBRE_LANCE[pr["lance"]]))
        elif pr.get("tipo") == "responder":
            relato.append(tr("¿Quieres el órdago?") if pr.get("ordago") else tr("Te envidan {n} a {l}: ¿quieres?").format(n=pr["cantidad"], l=R.NOMBRE_LANCE[pr["lance"]]))
        m.i = 0
        m.refrescar(False)
        app.decir(" ".join(x for x in relato if x), True)

    def acabar(relato):
        est["acabado"] = True
        relato.append(tr("Partida para {e}.").format(e=juego.equipos[juego.ganador]) + " " + juego.marcador_txt())
        app.cerrar(m)
        terminar(p, ctx, "gana" if juego.ganador == 0 else "pierde", " ".join(relato))

    def mus(si):
        def f():
            juego.humano_mus(si)
            avanzar([tr("Dices mus.") if si else ""])
        return f

    def marcar(c):
        def f():
            if c in est["descarte"]:
                est["descarte"].discard(c)
            else:
                est["descarte"].add(c)
        return f

    def descartarse():
        if not est["descarte"]:
            app.son("error")
            app.decir(tr("Marca antes al menos una carta: Intro sobre ella."), True)
            return
        juego.humano_descarte(list(est["descarte"]))
        app.son("mesa_repartir", vol=0.5)
        avanzar()

    def hablar(que, n=0):
        def f():
            juego.hablar(0, que, n)
            if que == "ordago":
                app.son("mus_ordago", vol=0.9)
            avanzar()
        return f

    def responder(que, n=0):
        def f():
            juego.responder(0, que, n)
            if que == "ordago":
                app.son("mus_ordago", vol=0.9)
            avanzar()
        return f

    def ops():
        if est["acabado"]:
            return [Opcion(tr("Volver"), lambda: app.cerrar(m))]
        o = []
        pr = juego.pregunta or {}
        t = pr.get("tipo")
        if t == "mus":
            o.append(Opcion(tr("Mus: cambiar cartas"), mus(True), ayuda=tr("Pides cambiar cartas. Si los cuatro piden mus, cada uno se descarta de las que quiera y roba otras.")))
            o.append(Opcion(tr("No hay mus: jugar con estas"), mus(False), ayuda=tr("Cortas el mus: se juegan los lances con las cartas que tenéis.")))
        elif t == "descarte":
            for c in juego.cartas[0]:
                o.append(Opcion((lambda c=c: tr("{c}: {v}").format(c=R.carta_txt(c), v=tr("la descartas") if c in est["descarte"] else tr("te la quedas"))), marcar(c),
                                ayuda=tr("Intro la marca o la desmarca para descartarte de ella.")))
            o.append(Opcion(tr("Descartarte de las marcadas"), descartarse, ayuda=tr("Las tiras y te dan otras tantas del mazo.")))
        elif t == "hablar":
            n = AJ.entero("mus_envite")
            o.append(Opcion(tr("Paso"), hablar("paso"), ayuda=tr("No envidas. Si todos pasan, el lance se cuenta al final, en paso: en la grande y la chica, un tanto para quien lo gana.")))
            o.append(Opcion(tr("Envido {n}").format(n=n), hablar("envido", n), ayuda=tr("Apuestas {n} tantos a este lance. La otra pareja quiere, no quiere o sube.").format(n=n)))
            o.append(Opcion(tr("Envido {n}").format(n=n + 3), hablar("envido", n + 3), ayuda=tr("Una apuesta más fuerte.")))
            o.append(Opcion(tr("Órdago"), hablar("ordago"), ayuda=tr("Te juegas la partida entera a este lance: si lo quieren, se enseñan las cartas y quien lo gane gana la partida.")))
        elif t == "responder":
            o.append(Opcion(tr("Quiero"), responder("quiero"), ayuda=tr("Aceptas. Con un órdago, se enseñan las cartas y se acaba la partida; con un envite, se cuenta al final.")))
            o.append(Opcion(tr("No quiero"), responder("no"), ayuda=tr("No aceptas: la otra pareja se lleva un tanto, o lo último que se había querido.")))
            if not pr.get("ordago"):
                o.append(Opcion(tr("Subir {n} más").format(n=AJ.entero("mus_envite")), responder("subir", AJ.entero("mus_envite")), ayuda=tr("Aceptas y subes: ahora responden ellos.")))
                o.append(Opcion(tr("Órdago"), responder("ordago"), ayuda=tr("Respondes con un órdago: la partida entera a este lance.")))
        o.append(Opcion(mano_txt, ayuda=tr("Tus cuatro cartas, lo que llevas de pares y de juego. El tres vale como un rey y el dos como un as; las figuras valen diez.")))
        o.append(Opcion(lance_txt, ayuda=tr("En qué lance estáis y qué ha pasado en los anteriores.")))
        o.append(Opcion(lambda: juego.marcador_txt(), ayuda=tr("Los tantos de cada pareja.")))
        if p.cfg["mus_senas"] and juego.fase == "lances":
            o.append(Opcion(lambda: sena(), ayuda=tr("La seña que te ha hecho tu compañero: lo mejor que lleva.")))
        o.append(Opcion(tr("Explicar las reglas"), lambda: app.decir(reglas(p, "mus"), True), ayuda=tr("Te lee las reglas de este juego.")))
        o.append(Opcion(tr("Dejar la partida"), lambda: confirmar_abandono(p, lambda: (app.cerrar(m), terminar(p, ctx, "abandona", tr("Dejas la partida.")))),
                        ayuda=tr("Cuenta como perdida.")))
        return o
    m = Menu(app, lambda: tr("Mus. ") + juego.marcador_txt(), ops, escapable=False)
    app.abrir(m)
    app.son("mesa_repartir", vol=0.7)
    avanzar([tr("Mus a {o} tantos. Tu compañero es {c}; enfrente, {a} y {b}. Es mano {m}.").format(o=juego.objetivo, c=nombres[2], a=nombres[1], b=nombres[3], m=nombres[juego.mano])])
    return m, juego


# ===================================================================== parchís
def jugar_parchis(p, ctx, rng=None):
    app = p.app
    riv = ctx["rivales"]
    n = 1 + len(riv)
    niveles = {i + 1: nivel_de(p, r) for i, r in enumerate(riv)}
    juego = PA.Parchis(jugadores=n, fichas=AJ.entero("parchis_fichas"), rng=rng, niveles=niveles, seis_siete=bool(AJ.entero("parchis_seis_siete")),
                       comer=AJ.entero("parchis_comer"), meta=AJ.entero("parchis_meta"))
    nombres = {0: tr("Tú")}
    for i, r in enumerate(riv):
        nombres[i + 1] = r["nombre"]
    est = {"acabado": False}

    def quien(j):
        return tr("tú") if j == 0 else tr("{n}, con el {c}").format(n=nombres[j], c=juego.nombre_color(j))

    def sucesos_txt(suc):
        out = []
        for que, v in suc:
            if que == "dado":
                j, d = v
                out.append(tr("{q} saca un {d}.").format(q=nombres[j], d=d) if j else tr("Sacas un {d}.").format(d=d))
            elif que == "mueve":
                j, f, dst, tipo, comido = v
                donde = juego.pos_txt(j, f, dst)
                if tipo == "sacar":
                    t = tr("{q} saca una ficha a su salida.").format(q=nombres[j]) if j else tr("Sacas la ficha {f} a tu salida.").format(f=f + 1)
                elif tipo == "meta":
                    t = tr("¡{q} mete una ficha en la meta! Cuenta diez.").format(q=nombres[j]) if j else tr("¡Metes la ficha {f} en la meta! Cuentas diez.").format(f=f + 1)
                    app.son("parchis_casa", vol=0.7)
                else:
                    t = tr("{q} mueve una ficha: queda {d}.").format(q=nombres[j], d=donde) if j else tr("Mueves la ficha {f}: queda {d}.").format(f=f + 1, d=donde)
                if comido is not None:
                    app.son("parchis_come", vol=0.8)
                    cj, cf = comido
                    if cj == 0:
                        t += " " + tr("¡Te come la ficha {f}! Vuelve a casa.").format(f=cf + 1)
                        if j in quien_r:
                            x = comenta(p, quien_r[j], "frases_buena")
                            if x:
                                t += " " + x
                    else:
                        t += " " + (tr("¡Come una de {q}! Cuenta veinte.").format(q=nombres[cj]) if j else tr("¡Te comes una de {q}! Cuentas veinte.").format(q=nombres[cj]))
                        if j == 0 and cj in quien_r:
                            x = comenta(p, quien_r[cj], "frases_mala")
                            if x:
                                t += " " + x
                out.append(t)
            elif que == "tercer_seis":
                out.append(tr("Tercer seis seguido: la última ficha movida vuelve a casa.") if v is not None else tr("Tercer seis seguido: pierde el turno."))
            elif que == "sin_movimiento":
                out.append(tr("No puede mover.") if juego.turno != 0 else tr("No puedes mover."))
            elif que == "premio_perdido":
                out.append(tr("No se pueden contar las {n}: se pierden.").format(n=v))
        return out

    quien_r = {i + 1: r for i, r in enumerate(riv)}

    def rivales_juegan(relato):
        for _ in range(200):
            if juego.fin or juego.turno == 0:
                break
            relato += sucesos_txt(juego.turno_ia())
        if juego.fin:
            acabar(relato)
            return
        relato.append(tr("Te toca: tira el dado."))
        m.i = 0
        m.refrescar(False)
        app.decir(" ".join(relato), True)

    def acabar(relato):
        est["acabado"] = True
        g = juego.ganador
        relato.append(tr("¡Has metido todas tus fichas: ganas!") if g == 0 else tr("{q} mete todas sus fichas y gana.").format(q=nombres[g]))
        app.cerrar(m)
        ctx["rival"] = ctx["rival"] if g == 0 else quien_r.get(g, ctx["rival"])
        terminar(p, ctx, "gana" if g == 0 else "pierde", " ".join(relato))

    def tirar():
        if est["acabado"] or juego.turno != 0 or juego.pendientes:
            return
        app.son("mesa_dado", vol=0.8)
        d, suc = juego.empezar_tirada()
        relato = [tr("Sacas un {d}.").format(d=d) + (tr(" Con todas fuera, el seis cuenta siete.") if d == 6 and juego.valor_dado(0, 6) == 7 and juego.pendientes else "")]
        relato += sucesos_txt(suc)
        seguir(relato)

    def seguir(relato):
        if juego.fin:
            acabar(relato)
            return
        if juego.turno == 0 and juego.pendientes:
            relato.append(tr("Cuentas {n}: elige ficha.").format(n=juego.en_premio) if juego.en_premio else tr("Elige qué ficha mueves."))
            m.i = 0
            m.refrescar(False)
            app.decir(" ".join(relato), True)
            return
        if juego.turno == 0:
            relato.append(tr("Has sacado un seis: vuelves a tirar."))
            m.i = 0
            m.refrescar(False)
            app.decir(" ".join(relato), True)
            return
        rivales_juegan(relato)

    def mover(mv):
        def f():
            if juego.turno != 0 or not juego.pendientes:
                return
            app.son("parchis_avanza", vol=0.7)
            seguir(sucesos_txt(juego.elegir_movimiento(mv)))
        return f

    def mov_txt(mv):
        f, dst, que = mv
        de = juego.pos_txt(0, f)
        a = juego.pos_txt(0, f, dst)
        extra = {"comer": tr(", y te comes una ficha"), "meta": tr(": llega a la meta"), "pasillo": tr(", por tu pasillo"), "sacar": ""}.get(que, "")
        if que in ("sacar",) or juego.fichas[0][f] < 0:
            return tr("Sacar la ficha {f} a tu salida").format(f=f + 1) + (tr(", y te comes una ficha") if que == "comer" else "")
        cas = juego.casilla(0, dst)
        peligro = tr(", ojo, la pueden comer") if cas is not None and juego.peligro(0, cas) and que != "meta" else ""
        return tr("Ficha {f}: de {a} a {b}{e}{p}").format(f=f + 1, a=de, b=a, e=extra, p=peligro)

    def fichas_txt():
        return tr("Tus fichas, el {c}: {v}.").format(c=juego.nombre_color(0), v="; ".join(tr("la {f}, {d}").format(f=f + 1, d=juego.pos_txt(0, f)) for f in range(juego.nf)))

    def otras_txt():
        return " ".join(tr("{q}: {v}.").format(q=quien(j).capitalize(), v="; ".join(juego.pos_txt(j, f) for f in range(juego.nf))) for j in range(1, n))

    def ops():
        if est["acabado"]:
            return [Opcion(tr("Volver"), lambda: app.cerrar(m))]
        o = []
        if juego.turno == 0 and juego.pendientes:
            for mv in juego.pendientes:
                o.append(Opcion(mov_txt(mv), mover(mv), callado=True, ayuda=tr("Mueves esa ficha. Si caes donde hay una ficha de otro color fuera de un seguro, te la comes y cuentas veinte; "
                                                                               "al llegar a la meta, cuentas diez. Dos fichas del mismo color hacen barrera: nadie pasa.")))
        elif juego.turno == 0:
            o.append(Opcion(tr("Tirar el dado"), tirar, callado=True, ayuda=tr("Con un cinco sacas ficha de casa; con un seis vuelves a tirar.")))
        o.append(Opcion(fichas_txt, ayuda=tr("Dónde está cada ficha tuya y cuánto le falta para la meta.")))
        o.append(Opcion(otras_txt, ayuda=tr("Las fichas de los demás.")))
        o.append(Opcion(lambda: juego.tablero_txt(0), ayuda=tr("El tablero leído por casillas, de la 1 a la 68: dónde hay fichas, los seguros ocupados y los pasillos.")))
        o.append(Opcion(tr("Explicar las reglas"), lambda: app.decir(reglas(p, "parchis"), True), ayuda=tr("Te lee las reglas de este juego.")))
        o.append(Opcion(tr("Dejar la partida"), lambda: confirmar_abandono(p, lambda: (app.cerrar(m), terminar(p, ctx, "abandona", tr("Dejas la partida.")))),
                        ayuda=tr("Cuenta como perdida.")))
        return o
    m = Menu(app, tr("Parchís"), ops, escapable=False)
    app.abrir(m)
    contra = ", ".join(tr("{n} con el {c}").format(n=nombres[j], c=juego.nombre_color(j)) for j in range(1, n))
    relato = [tr("Parchís. Juegas con el {c}, contra {r}. Tus fichas salen de la casilla {s}.").format(c=juego.nombre_color(0), r=contra, s=juego.salida(0))]
    juego.turno = random.randrange(n) if rng is None else 0
    if juego.turno == 0:
        relato.append(tr("Empiezas tú: tira el dado."))
        m.refrescar(False)
        app.decir(" ".join(relato), True)
    else:
        relato.append(tr("Empieza {q}.").format(q=nombres[juego.turno]))
        rivales_juegan(relato)
    return m, juego
