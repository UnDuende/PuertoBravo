"""Las tragaperras con historia: máquinas de tres rodillos con su tema y su relato, que se oye por capítulos.

Además de los símbolos que pagan, cada máquina tiene uno que hace avanzar la historia (un trozo de mapa, una pista, una
veta). Cuando juntas los que pide un capítulo, se narra y llega su premio: elegir entre tres cofres, puertas o lo que diga
la máquina, cada uno con un premio escondido, o unos giros gratis en los que lo que ganas se multiplica. Tras el último
capítulo se oye el final, con su gran premio, y la historia vuelve a empezar. Cada máquina recuerda por dónde ibas
(j.negocios_mas.historias).

Las máquinas, sus símbolos, sus capítulos con el texto y el premio de cada uno, el final y su premio están en los datos
(evolucion.json, sección maquinas_tragaperras, con la forma de jugar «historia») y en el editor. Opción «Tragaperras con
historia» (Opciones, Juegos de mesa, karaoke y torneos). En un servidor en línea no salen: el servidor no sabría repetir
sus tiradas.
"""
from .formato import euros
from .i18n import tr
from .menus import Opcion
from . import ocio_mesa


def activa(p):
    return bool(p.cfg["tragaperras_historia"]) and not getattr(p, "en_servidor", False)


def _tirar(m, rng):
    sims = m["simbolos"]
    return rng.choices(sims, weights=[max(0, s.get("peso", 1)) for s in sims])[0]


def _num(v, serie):
    try:
        return float(v)
    except (TypeError, ValueError):
        return serie


def progreso(p, m):
    h = p.j.negocios_mas.historias
    e = h.get(m["id"])
    if not isinstance(e, dict):
        e = h[m["id"]] = {"cap": 0, "avance": 0, "ultimo": ""}
    return e


def capitulos(m):
    return [c for c in m.get("capitulos") or [] if isinstance(c, dict) and c.get("texto")]


def pasos(m):
    return max(1, int(_num(m.get("pasos"), 4)))


def estado_txt(p, m):
    caps = capitulos(m)
    e = progreso(p, m)
    if not caps:
        return ""
    cap = caps[min(e["cap"], len(caps) - 1)]
    return tr("La historia: capítulo {n} de {t}, {titulo}. Llevas {a} de {b} {pista}.").format(
        n=e["cap"] + 1, t=len(caps), titulo=cap.get("titulo", ""), a=e["avance"], b=pasos(m), pista=m.get("pista") or tr("pistas"))


def intro(p, m):
    e = progreso(p, m)
    t = m.get("desc") or ""
    if e["cap"] == 0 and e["avance"] == 0 and m.get("prologo"):
        t += " " + m["prologo"]
    return (t + " " + estado_txt(p, m)).strip()


def tirada(j):
    """Una tirada de una máquina con historia (la llama Jugada.tirar después de cobrar). Devuelve lo que se dice."""
    p, m = j.p, j.m
    r = [_tirar(m, j.rng) for _ in range(3)]
    j.ultima = r
    texto = [", ".join(s["nombre"] for s in r) + "."]
    mult = j.mult_gratis if j.de_gratis else 1
    pagan = [s for s in r if not s.get("avanza")]
    g = 0
    if len(pagan) == 3 and r[0]["id"] == r[1]["id"] == r[2]["id"]:
        g = j.apuesta * int(_num(r[0].get("paga"), 0)) * mult
        if g:
            texto.append(tr("¡Premio! Tres de {s}: {euros}.").format(s=r[0]["nombre"], euros=euros(g)))
    elif len({s["id"] for s in pagan}) < len(pagan):
        g = j.apuesta * int(_num(m.get("dobles"), 0)) * mult
        if g:
            texto.append(tr("Pareja: {euros}.").format(euros=euros(g)))
    if g:
        j._ganar(g)
    if j.de_gratis and mult > 1 and g:
        texto.append(tr("Con el multiplicador de los giros gratis, por {x}.").format(x=mult))
    if not j.gratis:
        j.mult_gratis = 1
    avanza = sum(1 for s in r if s.get("avanza"))
    caps = capitulos(m)
    if avanza and caps:
        e = progreso(p, m)
        e["avance"] += avanza
        if e["avance"] >= pasos(m):
            texto.append(_capitulo(j, e, caps))
        else:
            ocio_mesa.sonar(p.app, "tragaperras_pista", "menu_ok", cat="interfaz", vol=0.6)
            texto.append(tr("Avanza la historia: llevas {a} de {b} {pista}.").format(a=e["avance"], b=pasos(m), pista=m.get("pista") or tr("pistas")))
    elif not g:
        texto.append(tr("Nada."))
    if j.gratis:
        texto.append(tr("Te quedan {g} giros gratis.").format(g=j.gratis))
    return " ".join(x for x in texto if x)


def _capitulo(j, e, caps):
    """Se completa un capítulo: su relato, su premio y, tras el último, el final."""
    p, m = j.p, j.m
    cap = caps[min(e["cap"], len(caps) - 1)]
    e["avance"] = 0
    ocio_mesa.sonar(p.app, "tragaperras_capitulo", "tragaperras_bote", cat="interfaz", vol=0.8)
    partes = [tr("Capítulo {n}: {titulo}.").format(n=e["cap"] + 1, titulo=cap.get("titulo", "")), cap["texto"]]
    e["ultimo"] = " ".join(partes)
    bonus = cap.get("bonus") or "cofres"
    if bonus == "giros":
        n = max(1, int(_num(cap.get("giros"), 5)))
        j.gratis += n
        j.mult_gratis = max(1, int(_num(cap.get("multiplica"), 2)))
        partes.append(tr("Premio del capítulo: {n} giros gratis, y lo que ganes en ellos se multiplica por {x}.").format(n=n, x=j.mult_gratis))
    else:
        premios = [max(0, int(_num(x, 0))) for x in cap.get("premios") or [2, 5, 15]] or [2, 5, 15]
        nombres = [str(x) for x in m.get("cofres") or []] or [tr("el de la izquierda"), tr("el del centro"), tr("el de la derecha")]
        nombres = (nombres + [tr("otro más")] * len(premios))[:len(premios)]
        j.rng.shuffle(premios)
        j.cofres = {"premios": premios, "nombres": nombres}
        partes.append(tr("Premio del capítulo: elige uno entre {v}. Cada uno esconde un premio.").format(v=", ".join(nombres)))
    e["cap"] += 1
    if e["cap"] >= len(caps):
        e["cap"] = 0
        final = m.get("final") or ""
        g = j.apuesta * max(0, int(_num(m.get("premio_final"), 50)))
        if final:
            partes.append(final)
        if g:
            j._ganar(g)
            partes.append(tr("¡Has llegado al final de la historia! Te llevas {euros}. La historia vuelve a empezar.").format(euros=euros(g)))
        e["ultimo"] = " ".join(partes)
    return " ".join(x for x in partes if x)


def elegir(j, k):
    c = getattr(j, "cofres", None)
    if not c:
        return tr("Ahora no hay nada que elegir.")
    j.cofres = None
    mult = c["premios"][k]
    g = j.apuesta * mult
    otros = [tr("{n}, {x} veces").format(n=c["nombres"][i], x=c["premios"][i]) for i in range(len(c["premios"])) if i != k]
    ocio_mesa.sonar(j.p.app, "tragaperras_cofre", "tragaperras_premio", cat="interfaz", vol=0.8)
    if g:
        j._ganar(g)
    t = tr("Eliges {n}: {x} veces la apuesta, {euros}.").format(n=c["nombres"][k], x=mult, euros=euros(g))
    return t + " " + tr("En los otros había: {v}.").format(v="; ".join(otros)) + " " + tr("Tienes {euros}.").format(euros=euros(j.p.j.dinero))


def opciones(j, decir):
    """Las opciones de más de una máquina con historia, para su menú (tragaperras.menu_maquina)."""
    p, m = j.p, j.m
    out = []
    if getattr(j, "cofres", None):
        for k, nombre in enumerate(j.cofres["nombres"]):
            out.append(Opcion(tr("Elegir {n}").format(n=nombre), decir(lambda k=k: elegir(j, k)), callado=True,
                              ayuda=tr("Cada uno esconde un premio, en veces la apuesta. Al elegir, se dice lo que había en los demás.")))
    out.append(Opcion(lambda: estado_txt(p, m), ayuda=tr("Por qué capítulo vas y cuánto te falta para el siguiente. Cada máquina recuerda por dónde ibas.")))
    out.append(Opcion(tr("Volver a oír el último capítulo"), lambda: p.app.decir(progreso(p, m).get("ultimo") or m.get("prologo") or tr("Aún no has llegado a ningún capítulo."), True),
                      ayuda=tr("El relato del último capítulo que has completado.")))
    return out
