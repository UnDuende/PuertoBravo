"""Quedarte con un local que tomas y llevarlo en persona (issue 55).

- Tomar un local, sin comprarlo: el de un barrio que ha ganado tu banda, uno cuyo dueño presionas (amenazas, sus deudas
  o un chantaje) o uno que se ha quedado sin dueño, como el bingo de El Caimán en San Lucero. Pasa a ser tuyo.
- Al tomarlo eliges: que el dueño siga y te pague tributo cada noche, o quedártelo y llevarlo tú: encargado, personal,
  precios, horario y mejoras. Lo que da llega cada medianoche, como lo de tus negocios.
- Llevarlo en persona, tomado o comprado: detrás del mostrador de tu tienda, tu bar, tu club o tu taller (con la jornada
  de dependiente.py, pero el dinero es tuyo, y encargas el género y eliges qué vendes), o tu concesionario (compras coches
  para la exposición o traes robados, pones el margen, atiendes, regateas, dejas probarlos y cierras ventas). En persona
  se gana más que dejándolo a un encargado.
- Consecuencias: el dueño antiguo te guarda rencor y puede denunciarte, pedir ayuda a otra banda o intentar recuperarlo.
  Tomar locales por la fuerza baja tu prestigio y sube el interés de la policía. Si pierdes el barrio, pierdes el local.
- Lado ilegal: un local tuyo sirve de tapadera para blanquear, para guardar mercancía y para esconderte de la policía.

Solo jugando sin conexión: en un servidor los negocios son de los jugadores y los barrios, de sus bandas, y el juego lo
dice. Los números, las frases y qué locales se pueden tomar están en los datos (vida.json: locales_propios,
tomar_locales, concesionario_propio y compradores_coches).
"""
from .i18n import tr
import random

from . import dependiente
from .ajustes import Ajustes
from .formato import euros
from .menus import Menu, Opcion, SALIDAS
from .suenos import limpiar_regalados, regalado_a

AJ = Ajustes("tomar_locales", {
    "tributo_pct": 35, "encargado_pct": 22, "empleado_pct": 10, "empleado_rinde": 15, "empleados_max": 3,
    "precios_bajos": 15, "precios_altos": 20, "horario_ampliado": 15, "mejora_coste": 30, "mejora_ingreso": 25, "niveles": 3,
    "abandono_dias": 3, "abandono_pct": 40, "prestigio_fuerza": 4, "prestigio_chantaje": 2, "prestigio_deuda": 1, "delito_amenaza": 2,
    "sospecha_fuerza": 8, "amenaza_base": 35, "amenaza_fama": 40, "amenaza_arma": 25, "deuda_pct": 40, "chantaje_coste": 300, "chantaje_horas": 3,
    "chantaje_prob": 65, "chantaje_ok": 90, "rencor_fuerza": 70, "rencor_chantaje": 50, "rencor_deuda": 25, "rencor_conquista": 45, "rencor_baja": 4,
    "represalia_prob": 18, "peso_policia": 40, "peso_banda": 35, "peso_recuperar": 25, "multa_pct": 8, "pierde_denuncia": 35, "banda_dias": 1,
    "recuperar_pct": 70, "recuperar_dias": 2, "sabotaje_dias": 3, "sabotaje_pct": 50, "blanqueo_tope": 500, "blanqueo_comision": 18,
    "tapadera_riesgo": 4, "escondite_prob": 75, "escondite_estrella": 10, "escondite_horas": 2, "alijo_tope": 60, "redada_alijo": 60,
}, {
    "duenos": [tr("el dueño")],
    "sin_dueno": ["sl_bingo=s06"],
    "frases_conquista": [tr("{dueno} sabe quién manda ahora en el barrio: {local} es tuyo.")],
    "frases_amenaza_ok": [tr("{dueno} te deja {local} y se va.")],
    "frases_amenaza_mal": [tr("{dueno} no se deja asustar y llama a la policía.")],
    "frases_deuda": [tr("Compras las deudas de {dueno}: {local} pasa a ser tuyo.")],
    "frases_investigar_ok": [tr("Has averiguado algo de {dueno}.")],
    "frases_investigar_nada": [tr("No encuentras nada de {dueno}.")],
    "frases_chantaje_ok": [tr("{dueno} te firma {local}.")],
    "frases_chantaje_mal": [tr("{dueno} no cede.")],
    "frases_sin_dueno": [tr("Nadie reclama {local}: ahora es tuyo.")],
    "frases_tributo": [tr("{dueno} seguirá con {local} y te pagará {euros} euros cada noche.")],
    "frases_propio": [tr("Te quedas {local}. Da unos {euros} euros al día.")],
    "frases_denuncia": [tr("{dueno} te ha denunciado por {local}: {euros} euros de multa.")],
    "frases_denuncia_pierdes": [tr("Un juez le devuelve {local} a {dueno}.")],
    "frases_banda": [tr("{banda} viene a por {local}. Defiéndelo antes de mañana a medianoche.")],
    "frases_banda_pierdes": [tr("{banda} le ha devuelto {local} a {dueno}.")],
    "frases_defendido": [tr("{local} sigue siendo tuyo.")],
    "frases_recuperar": [tr("{dueno} te ofrece {euros} euros por {local}. Tienes {dias} días.")],
    "frases_sabotaje": [tr("Han roto el escaparate de {local}.")],
    "frases_barrio_perdido": [tr("Con el barrio perdido, {local} vuelve a {dueno}.")],
    "frases_escondite_ok": [tr("Te escondes en {local} y la policía pasa de largo.")],
    "frases_escondite_mal": [tr("La policía entra en {local} a mirar.")],
    "frases_redada": [tr("La policía registra {local} y se lleva lo que guardabas.")],
    "frases_tapadera": [tr("{local} blanquea {euros} euros.")],
    "frases_tapadera_pillada": [tr("Hacienda multa a {local} con {euros} euros.")],
    "frases_noche": [tr("Tus locales te dejan {euros} euros esta noche.")],
    "frases_comprado": [tr("Le compras {local} a {dueno}, con papeles y todo: ya es tuyo de verdad, sin rencores ni represalias.")],
}, cero=("tributo_pct", "encargado_pct", "empleado_pct", "empleado_rinde", "empleados_max", "precios_bajos", "precios_altos", "horario_ampliado", "mejora_coste",
         "mejora_ingreso", "abandono_pct", "prestigio_fuerza", "prestigio_chantaje", "prestigio_deuda", "delito_amenaza", "sospecha_fuerza", "amenaza_base",
         "amenaza_fama", "amenaza_arma", "deuda_pct", "chantaje_coste", "chantaje_horas", "chantaje_prob", "chantaje_ok", "rencor_fuerza", "rencor_chantaje",
         "rencor_deuda", "rencor_conquista", "rencor_baja", "represalia_prob", "peso_policia", "peso_banda", "peso_recuperar", "multa_pct", "pierde_denuncia",
         "recuperar_pct", "sabotaje_pct", "blanqueo_tope", "blanqueo_comision", "tapadera_riesgo", "escondite_prob", "escondite_estrella", "escondite_horas",
         "alijo_tope", "redada_alijo"))

AJC = Ajustes("concesionario_propio", {
    "compra_pct": 80, "exposicion_max": 6, "clientes_min": 2, "clientes_max": 4, "margen_bajo": 5, "margen_normal": 15, "margen_alto": 30,
    "regateo_baja": 6, "contraoferta_prob": 55, "prueba_bono": 25, "prueba_riesgo": 8, "prueba_dano": 10, "robado_riesgo": 20, "robado_delito": 3,
    "robado_venta_pct": 70, "presupuesto_holgura": 10, "horas": 8, "radio_robado": 25, "encargado_intentos": 2, "encargado_comision_pct": 20,
}, {
    "frases_inicio": [tr("Abres {lugar}. A esperar clientes.")],
    "frases_sin_coches": [tr("La exposición está vacía: sin coches no hay nada que vender.")],
    "frases_mira": [tr("{cliente} mira el {coche}.")],
    "frases_caro": [tr("«Se me va de presupuesto», dice {cliente}.")],
    "frases_oferta": [tr("«Le doy {euros} euros»."),],
    "frases_acepta": [tr("«Trato hecho»."),],
    "frases_rechaza": [tr("«Pues no, gracias». Se va.")],
    "frases_prueba_bien": [tr("La prueba va bien.")],
    "frases_prueba_mal": [tr("En la prueba, abolla el {coche}.")],
    "frases_venta": [tr("Vendido el {coche} por {euros} euros.")],
    "frases_robado_pillado": [tr("Tráfico descubre que el {coche} era robado. La policía te busca.")],
    "frases_fin": [tr("Cierras {lugar}: {ventas} vendidos, {euros} euros. Son las {hora}.")],
    "frases_encargado_vende_banco": [tr("El encargado de {local} ha vendido el {coche} por {precio}. Se queda {comision} de comisión y te ingresa {neto} en el banco.")],
    "frases_encargado_vende_mano": [tr("El encargado de {local} ha vendido el {coche} por {precio}. Se queda {comision} de comisión y te trae {neto} en mano.")],
    "frases_encargado_vende_caja": [tr("El encargado de {local} ha vendido el {coche} por {precio}. Se queda {comision} de comisión y deja {neto} en la caja, para cuando pases a recogerla.")],
    "frases_encargado_no_puede": [tr("En {local} nadie puede vender coches por ti: hace falta un encargado con al menos un empleado.")],
    "frases_encargado_parado": [tr("Los coches que dejaste al encargado de {local} siguen sin vender: hace falta un encargado con al menos un empleado. Contrata, o quítaselos en la exposición para venderlos tú.")],
    "frases_encargado_dejar": [tr("El {coche} queda a cargo del encargado de {local}: cada medianoche intentará venderlo a precio de lista, quedándose un {pct} por ciento.")],
    "frases_encargado_quitar": [tr("Le quitas el {coche} al encargado: lo vendes tú cuando atiendas la exposición.")],
}, cero=("encargado_intentos", "encargado_comision_pct", "compra_pct", "margen_bajo", "margen_normal", "margen_alto", "regateo_baja", "contraoferta_prob", "prueba_bono", "prueba_riesgo", "prueba_dano",
         "robado_riesgo", "robado_delito", "presupuesto_holgura"))

COMOS = ("conquista", "amenaza", "deuda", "chantaje", "sin_dueno")
A_LA_FUERZA = ("conquista", "amenaza", "chantaje")
MODOS = ("tributo", "propio")
PRECIOS = ("bajos", "normales", "altos")

CLASES = [{"id": "bar", "nombre": tr("bar"), "tipos_lugar": ["bar", "taberna"], "mostrador": "bar", "ingresos": 280, "precio": 12000}]
COMPRADORES = [{"id": "cliente", "nombre": tr("Un cliente"), "peso": 1, "presupuesto_min": 8000, "presupuesto_max": 40000, "regatea": 50, "prueba": 50,
                "entra": [tr("Entra alguien a mirar coches.")]}]


def _lista(p, clave, serie):
    lista = [x for x in p.datos.get(clave, []) if isinstance(x, dict) and x.get("id")]
    return lista or serie


def _n(d, k, serie=0.0):
    try:
        return float((d or {}).get(k, serie) or 0)
    except (TypeError, ValueError):
        return float(serie)


def _frase(aj, clave, rng=random, **kw):
    return aj.frase(clave, rng, **kw)


def clases(p):
    return _lista(p, "locales_propios", CLASES)


def clase_de(p, l):
    """La clase de local que es un lugar, si se puede tomar o llevar en persona: por su identificador o por su tipo."""
    if l is None:
        return None
    for c in clases(p):
        if l.id in (c.get("excepto") or []):
            continue
        if l.id in (c.get("lugares") or []):
            return c
    for c in clases(p):
        if l.id not in (c.get("excepto") or []) and l.tipo in (c.get("tipos_lugar") or []):
            return c
    return None


def base(p, l):
    """Lo que da el local al día, de base: el de sus datos o el de su clase."""
    c = clase_de(p, l) or {}
    return max(0, int(_n(l.d if hasattr(l, "d") else {}, "ingresos") or _n(c, "ingresos", 200)))


def valor(p, l):
    c = clase_de(p, l) or {}
    return max(1, int(_n(l.d if hasattr(l, "d") else {}, "precio") or _n(c, "precio", 10000)))


def mostrador_local(p, l):
    """El mostrador con el que se lleva en persona: el de su clase, o el que tenga la tienda de comida."""
    c = clase_de(p, l) or {}
    if c.get("concesionario"):
        return None
    if c.get("mostrador"):
        return dependiente.mostrador(p, c["mostrador"])
    return dependiente.mostrador_de(p, l)


def estado(p, l):
    return p.j.locales.get(l.id) if l is not None else None


def legalizar(p):
    """Un local tomado que luego compras deja de estar tomado: es un negocio comprado, con su género y lo que vendes, sin dueño
    antiguo, rencor ni represalias. Así no sale dos veces ni paga dos veces (y se arreglan las partidas que ya lo tenían)."""
    for lid in p.j.propiedades:
        e = p.j.locales.get(lid)
        if isinstance(e, dict) and e.get("modo") in MODOS:
            for k in ("como", "dueno", "rencor", "amenaza", "oferta", "barrio", "barrio_tuyo", "tapadera", "dano"):
                e.pop(k, None)
            e["modo"] = "comprado"


def comprar_tomado(p, l):
    """Tras pagar un local que habías tomado: se lo compras a su dueño antiguo, y se dice."""
    e = estado(p, l)
    if not (isinstance(e, dict) and e.get("modo") in MODOS):
        return
    dueno = e.get("dueno") or tr("su dueño")
    legalizar(p)
    p.decir(_frase(AJ, "frases_comprado", dueno=dueno, local=l.nombre))


def es_tomado(p, l):
    e = estado(p, l)
    if e and e.get("modo") in MODOS and l.id in p.j.propiedades:
        legalizar(p)
        return False
    return bool(e and e.get("modo") in MODOS)


def tomados(p):
    """Los locales que has tomado: [(lugar, estado)]."""
    legalizar(p)
    out = []
    for lid, e in list(p.j.locales.items()):
        l = p.lug(lid)
        if l is not None and isinstance(e, dict) and e.get("modo") in MODOS:
            out.append((l, e))
    return out


def barrio_de(p, l):
    try:
        return p.mapas[l.mapa].barrio(l.x, l.y)["id"]
    except (KeyError, AttributeError, IndexError, TypeError):
        return None


def dueno_de(p, l):
    e = estado(p, l)
    if e and e.get("dueno"):
        return e["dueno"]
    suyo = regalado_a(p, l)                  # se lo regalaste a alguien para su sueño: es suyo (foro 1047)
    if suyo:
        return suyo
    nombres = AJ.lista("duenos") or [tr("el dueño")]
    return random.Random(f"{p.j.semilla}-dueno-{l.id}").choice(nombres)


def sin_dueno(p, l):
    """¿Se ha quedado sin dueño? Lo dicen los datos: «lugar=misión», y la misión ya está hecha."""
    for x in AJ.lista("sin_dueno"):
        lugar, _, mision = str(x).partition("=")
        if lugar.strip() == l.id and (not mision.strip() or mision.strip() in p.completadas):
            return True
    return False


def motivo_no(p, l):
    """Por qué no puedes tomar este local, o cadena vacía."""
    if clase_de(p, l) is None:
        return tr("Este sitio no se puede tomar.")
    if p.en_servidor:
        return tr("En un servidor en línea no puedes quedarte con locales sin comprarlos: los negocios son de los jugadores y los barrios, de sus bandas. Juega sin conexión para tomarlos.")
    if l.id in p.j.propiedades:
        return tr("Ya es tuyo: lo compraste.")
    if es_tomado(p, l):
        return tr("Ya es tuyo.")
    if p.mision:
        return tr("Ahora estás con una misión.")
    return ""


def _estado_nuevo(p, l, como):
    bid = barrio_de(p, l)
    previo = p.j.locales.get(l.id) or {}
    e = {"modo": "", "como": como, "dia": p.dia, "dueno": dueno_de(p, l), "rencor": 0.0 if como == "sin_dueno" else AJ("rencor_" + {"amenaza": "fuerza"}.get(como, como)),
         "barrio": bid, "barrio_tuyo": bool(bid and bid in p.j.territorios), "nivel": 1, "emp": 0, "encargado": False, "precios": "normales", "horario": "normal",
         "tapadera": False, "visto": p.dia, "dano": 0, "alijo": {}, "coches": [], "margen": "normal", "genero": {}, "vendes": None, "secreto": previo.get("secreto", False)}
    mo = mostrador_local(p, l)
    if mo:
        e["genero"] = {s["id"]: dependiente.AJ.entero("genero_tope") for s, _ in dependiente.catalogo(p, l, mo)}
    return e


def tomar(p, l, como, elegir=True):
    """El local pasa a ser tuyo. Trae sus consecuencias y te pregunta qué haces con él. Devuelve el estado."""
    e = _estado_nuevo(p, l, como)
    p.j.locales[l.id] = e
    p.j.stats["locales_tomados"] = p.j.stats.get("locales_tomados", 0) + 1
    p.son("llaves_local", cat="interfaz")
    kw = {"dueno": e["dueno"], "local": l.nombre}
    frase = {"conquista": _frase(AJ, "frases_conquista", **kw), "amenaza": _frase(AJ, "frases_amenaza_ok", **kw), "deuda": _frase(AJ, "frases_deuda", **kw),
             "chantaje": _frase(AJ, "frases_chantaje_ok", **kw), "sin_dueno": _frase(AJ, "frases_sin_dueno", **kw)}[como]
    if como in A_LA_FUERZA:
        p.cambiar_ciudadania(-AJ("prestigio_chantaje" if como == "chantaje" else "prestigio_fuerza"))
        p.hon_sospechar(AJ("sospecha_fuerza"))
    elif como == "deuda":
        p.cambiar_ciudadania(-AJ("prestigio_deuda"))
    if elegir:
        elegir_modo(p, l, antes=frase)                           # se dice delante de la pregunta, sin que la corte
    else:
        p.decir(frase, True)
        e["modo"] = "tributo"
    return e


def recuperar_tomado(p, l, nombre):
    """Vuelve a ser tuyo un local tomado que habías regalado (recuperar_regalo.py): sin rencor, y lo sigue llevando quien lo tenía."""
    e = _estado_nuevo(p, l, "sin_dueno")
    e["dueno"], e["modo"] = nombre or e["dueno"], "tributo"
    p.j.locales[l.id] = e
    p.son("llaves_local", cat="interfaz")


def elegir_modo(p, l, antes=None):
    """Cobrar tributo o quedártelo y llevarlo. Se pregunta al tomarlo y se puede cambiar después."""
    app = p.app
    e = estado(p, l)

    def poner(modo):
        def f():
            e["modo"] = modo                                     # antes de cerrar: así al cerrar no se pone el tributo
            app.cerrar(m)
            cambiar_modo(p, l, modo)
        return f
    m = Menu(app, tr("{local} es tuyo. ¿Qué haces con él?").format(local=l.nombre), [
        Opcion(tr("Que {dueno} siga y te pague tributo: {euros} euros cada noche").format(dueno=e["dueno"], euros=ingreso(p, l, dict(e, modo="tributo"))), poner("tributo"), callado=True,
               ayuda=tr("No tienes que hacer nada: cada medianoche te pagan. Es menos de lo que da el local, y con el tiempo se le pasa el rencor antes. Se puede cambiar después, en el local.")),
        Opcion(tr("Quedártelo y llevarlo tú: unos {euros} euros al día").format(euros=ingreso(p, l, dict(e, modo="propio"))), poner("propio"), callado=True,
               ayuda=tr("Es tuyo del todo: das más dinero, pero si nadie lo atiende se resiente. Pones encargado y personal, precios, horario, mejoras, y lo llevas en persona cuando quieras, que es como más se gana."))],
        al_cerrar=lambda: (cambiar_modo(p, l, "tributo") if estado(p, l) and not estado(p, l).get("modo") else None),
        intro=tr("F1 explica cada opción. Con Escape, de momento te paga tributo"))
    m.antes = antes.rstrip(".") if antes else None
    app.abrir(m)


def cambiar_modo(p, l, modo):
    e = estado(p, l)
    if not e or modo not in MODOS:
        return
    e["modo"] = modo
    e["visto"] = p.dia
    euros = ingreso(p, l)
    p.son("menu_ok", cat="interfaz")
    p.decir(_frase(AJ, "frases_tributo" if modo == "tributo" else "frases_propio", dueno=e["dueno"], local=l.nombre, euros=euros), True)


def devolver(p, l):
    """Le devuelves el local a su dueño: se acaban el rencor y las represalias."""
    e = p.j.locales.pop(l.id, None)
    if e is None:
        return
    p.cambiar_ciudadania(1.0)
    p.son("puerta_salir", cat="interfaz")
    p.decir(tr("Le devuelves {local} a {dueno}. No te da las gracias, pero respira.").format(local=l.nombre, dueno=e.get("dueno", tr("su dueño"))), True)


def perder(p, l, e, clave, **kw):
    p.j.locales.pop(l.id, None)
    p.j.stats["locales_perdidos"] = p.j.stats.get("locales_perdidos", 0) + 1
    p.son("barrio_perdido", cat="interfaz")
    p.decir(_frase(AJ, clave, dueno=e.get("dueno", ""), local=l.nombre, **kw))


# ====================================================================== presionar al dueño
def prob_amenaza(p):
    j = p.j
    armado = bool(j.arma and (p.armas_d.get(j.arma) or {}).get("tipo") in ("fuego", "explosivo"))
    return max(0.0, min(100.0, AJ("amenaza_base") + AJ("amenaza_fama") * min(1.0, max(0.0, j.reputacion) / 100.0) + (AJ("amenaza_arma") if armado else 0.0)))


def amenazar(p, l, rng=random):
    """Le explicas al dueño cómo van a ser las cosas. Si sale mal, llama a la policía y no te deja volver en unos días."""
    if rng.random() * 100 < prob_amenaza(p):
        return tomar(p, l, "amenaza")
    e = p.j.locales.setdefault(l.id, {"modo": ""})
    e["fallos"] = int(e.get("fallos", 0)) + 1
    p.son("grito", vol=0.5)
    p.decir(_frase(AJ, "frases_amenaza_mal", dueno=dueno_de(p, l), local=l.nombre), True)
    p.cambiar_ciudadania(-AJ("prestigio_fuerza") / 2.0)
    p.j.locales_vetados[l.id] = {"hasta": p.dia + 2, "modo": "cerrado"}
    if AJ("delito_amenaza") > 0:
        p.delito(AJ("delito_amenaza"), tr("amenazas a un comerciante"), siempre=True)
    _a_la_calle(p)
    return None


def coste_deuda(p, l):
    return int(valor(p, l) * AJ("deuda_pct") / 100.0)


def comprar_deuda(p, l):
    """Compras sus deudas y le pones los papeles delante: no puede pagarte. Es lo más limpio."""
    if not p.pagar_sin_fiar(coste_deuda(p, l)):
        return None
    return tomar(p, l, "deuda")


def investigar(p, l, rng=random):
    """Pagas a alguien para que averigüe qué esconde el dueño. Lleva unas horas."""
    e = p.j.locales.setdefault(l.id, {"modo": ""})
    if e.get("secreto"):
        p.decir(tr("Ya sabes lo que esconde {dueno}.").format(dueno=dueno_de(p, l)), True)
        return True
    if e.get("investigado") == p.dia:
        p.app.son("error")
        p.decir(tr("Hoy ya has preguntado por {dueno}. Vuelve mañana.").format(dueno=dueno_de(p, l)), True)
        return False
    if not p.pagar_sin_fiar(AJ.entero("chantaje_coste")):
        return False
    e["investigado"] = p.dia
    p.pasar_horas(AJ("chantaje_horas"))
    if rng.random() * 100 < AJ("chantaje_prob"):
        e["secreto"] = True
        p.son("notificacion", cat="interfaz")
        p.decir(_frase(AJ, "frases_investigar_ok", dueno=dueno_de(p, l)), True)
        return True
    p.decir(_frase(AJ, "frases_investigar_nada", dueno=dueno_de(p, l)), True)
    return False


def chantajear(p, l, rng=random):
    e = p.j.locales.get(l.id) or {}
    if not e.get("secreto"):
        p.app.son("error")
        p.decir(tr("Para chantajear a {dueno} primero tienes que saber algo de él.").format(dueno=dueno_de(p, l)), True)
        return None
    if rng.random() * 100 < AJ("chantaje_ok"):
        return tomar(p, l, "chantaje")
    e["secreto"] = False
    p.decir(_frase(AJ, "frases_chantaje_mal", dueno=dueno_de(p, l)), True)
    p.hon_sospechar(AJ("sospecha_fuerza") / 2.0)
    return None


def _a_la_calle(p):
    app = p.app
    while len(app.pila) > 1 and app.pila[-1] is not p:
        app.pila.pop()
    app.teclas.clear()
    p.salir_interior(silencio=True)


# ====================================================================== lo que da
def coste_mejora(p, l, e):
    return int(valor(p, l) * AJ("mejora_coste") / 100.0 * int(e.get("nivel", 1)))


def sueldos(p, l, e):
    b = base(p, l)
    return int(int(e.get("emp", 0)) * b * AJ("empleado_pct") / 100.0 + (b * AJ("encargado_pct") / 100.0 if e.get("encargado") else 0))


def ingreso(p, l, e=None):
    """Lo que te da el local cada medianoche, ya con sueldos pagados."""
    e = e or estado(p, l) or {}
    b = base(p, l)
    if e.get("modo") == "tributo":
        bruto = b * AJ("tributo_pct") / 100.0
        if int(e.get("dano", 0)) > 0:
            bruto *= 1.0 - AJ("sabotaje_pct") / 100.0
        return max(0, int(bruto))
    if e.get("modo") != "propio":
        return 0
    bruto = b * (1.0 + (int(e.get("nivel", 1)) - 1) * AJ("mejora_ingreso") / 100.0)
    bruto *= 1.0 + int(e.get("emp", 0)) * AJ("empleado_rinde") / 100.0
    bruto *= 1.0 + {"bajos": -AJ("precios_bajos"), "altos": AJ("precios_altos")}.get(e.get("precios"), 0.0) / 100.0
    if e.get("horario") == "ampliado" and int(e.get("emp", 0)) > 0:
        bruto *= 1.0 + AJ("horario_ampliado") / 100.0
    if not e.get("encargado") and p.dia - int(e.get("visto", p.dia)) > AJ("abandono_dias"):
        bruto *= 1.0 - AJ("abandono_pct") / 100.0
    if int(e.get("dano", 0)) > 0:
        bruto *= 1.0 - AJ("sabotaje_pct") / 100.0
    return max(0, int(bruto) - sueldos(p, l, e))


def rencor_txt(e):
    r = float(e.get("rencor", 0))
    d = e.get("dueno", tr("el dueño"))
    if r <= 0:
        return tr("nadie lo reclama")
    frase = tr("{dueno} no te lo perdona") if r >= 60 else tr("{dueno} te guarda rencor") if r >= 25 else tr("{dueno} casi lo ha olvidado")
    texto = frase.format(dueno=d)
    return texto[:1].upper() + texto[1:]


def estado_txt(p, l, e):
    partes = [tr("Es tuyo: lo tomaste el día {dia}").format(dia=e.get("dia", 0))]
    if e["modo"] == "tributo":
        partes.append(tr("{dueno} lo lleva y te paga {euros} euros cada noche").format(dueno=e.get("dueno"), euros=ingreso(p, l)))
    else:
        partes.append(tr("lo llevas tú: da {euros} euros al día, con {sueldos} de sueldos pagados").format(euros=ingreso(p, l), sueldos=sueldos(p, l, e)))
        partes.append(tr("nivel {n}, {emp} empleados, encargado {enc}, precios {pre}, horario {hor}").format(
            n=e.get("nivel", 1), emp=e.get("emp", 0), enc=tr("sí") if e.get("encargado") else tr("no"), pre=e.get("precios"), hor=e.get("horario")))
        dias = p.dia - int(e.get("visto", p.dia))
        if not e.get("encargado") and dias > AJ("abandono_dias"):
            partes.append(tr("lleva {n} días sin que nadie lo atienda y se resiente").format(n=dias))
    partes.append(rencor_txt(e))
    if e.get("amenaza"):
        partes.append(tr("{banda} viene a por él").format(banda=e["amenaza"]["banda"]))
    if e.get("oferta"):
        partes.append(tr("{dueno} te ofrece {euros} euros por él").format(dueno=e.get("dueno"), euros=e["oferta"]["euros"]))
    if e.get("tapadera"):
        partes.append(tr("hace de tapadera"))
    if sum((e.get("alijo") or {}).values()):
        partes.append(tr("guardas {n} unidades de mercancía").format(n=sum(e["alijo"].values())))
    return ". ".join(x[:1].upper() + x[1:] for x in partes if x)          # sin punto final: el menú añade el suyo


# ====================================================================== cada medianoche
def dia(p, rng=random):
    """A medianoche: lo que dan, lo que se pierde y lo que trama el dueño de antes."""
    if p.en_servidor or not getattr(p.j, "locales", None):
        return
    limpiar_regalados(p)                                         # lo regalado para un sueño ya no paga tributo (foro 1073)
    j = p.j
    tributo = propio = 0
    for l, e in tomados(p):
        kw = {"dueno": e.get("dueno", ""), "local": l.nombre}
        if e.get("barrio_tuyo") and e.get("barrio") and e["barrio"] not in j.territorios:
            perder(p, l, e, "frases_barrio_perdido")
            continue
        a = e.get("amenaza")
        if a and p.dia > int(a.get("dia", 0)):
            perder(p, l, e, "frases_banda_pierdes", banda=a.get("banda", ""))
            continue
        o = e.get("oferta")
        if o and p.dia > int(o.get("dia", 0)):
            e.pop("oferta", None)
            e["dano"] = AJ.entero("sabotaje_dias")
            p.decir(_frase(AJ, "frases_sabotaje", rng, **kw))
        n = ingreso(p, l, e)
        if e["modo"] == "propio":
            n = int(n * p.sis.clientela.factor(l))               # lo que se ha vendido de verdad hoy (clientela.py, 1.8.6)
        if e["modo"] == "tributo":
            tributo += n
        else:
            propio += p.sis.almacenes.reservar(l.id, n)             # la reserva de su política se queda en su caja (gestion_locales.py)
        if int(e.get("dano", 0)) > 0:
            e["dano"] = int(e["dano"]) - 1
        if e.get("tapadera") and e["modo"] == "propio":
            _blanquear(p, l, e, rng)
        e["rencor"] = max(0.0, float(e.get("rencor", 0)) - AJ("rencor_baja") * (2 if e["modo"] == "tributo" else 1))
        if e["rencor"] > 0 and not e.get("amenaza") and not e.get("oferta") and rng.random() * 100 < AJ("represalia_prob") * e["rencor"] / 100.0:
            _represalia(p, l, e, rng)
    if tributo:
        p.hon_negro(tributo)
        j.dinero += tributo
        j.stats["dinero_ganado"] += tributo
    if propio:
        if j.cobro_negocios == "banco":
            j.banco += propio
            j.stats["dinero_ganado"] += propio
        else:
            j.dinero += propio
            j.stats["dinero_ganado"] += propio
    vender_coches_encargados(p, rng)
    if tributo + propio:
        p.son("dinero", cat="interfaz", vol=0.6)
        p.decir(_frase(AJ, "frases_noche", rng, euros=tributo + propio) + (tr(" Lo de los que llevas tú, en el banco.") if propio and j.cobro_negocios == "banco" else ""))


def _blanquear(p, l, e, rng):
    if not p.hon_nivel():
        return
    h = p.hon()
    negro = float(h.get("negro", 0.0))
    if negro <= 0:
        return
    lava = int(min(negro, AJ("blanqueo_tope") * int(e.get("nivel", 1))))
    if lava <= 0:
        return
    comision = min(p.j.dinero, int(lava * AJ("blanqueo_comision") / 100.0))
    h["negro"] = max(0.0, negro - lava)
    p.j.dinero -= comision
    p.j.stats["blanqueado"] = p.j.stats.get("blanqueado", 0) + lava
    p.decir(_frase(AJ, "frases_tapadera", rng, local=l.nombre, euros=lava))
    if rng.random() * 100 < AJ("tapadera_riesgo"):
        multa = min(p.j.dinero, int(valor(p, l) * AJ("multa_pct") / 100.0))
        p.j.dinero -= multa
        e["tapadera"] = False
        p.son("inspeccion", cat="interfaz")
        p.decir(_frase(AJ, "frases_tapadera_pillada", rng, local=l.nombre, euros=multa))


def _represalia(p, l, e, rng):
    from . import gente
    kw = {"dueno": e.get("dueno", ""), "local": l.nombre}
    opciones = [("policia", AJ("peso_policia") if e.get("como") in A_LA_FUERZA else 0.0), ("banda", AJ("peso_banda")), ("recuperar", AJ("peso_recuperar"))]
    opciones = [(k, w) for k, w in opciones if w > 0]
    if not opciones:
        return
    que = rng.choices([k for k, _ in opciones], weights=[w for _, w in opciones])[0]
    e["rencor"] = max(0.0, float(e.get("rencor", 0)) - 20)
    if que == "policia":
        multa = min(p.j.dinero, int(valor(p, l) * AJ("multa_pct") / 100.0))
        p.j.dinero -= multa
        p.son("multa", cat="interfaz")
        p.decir(_frase(AJ, "frases_denuncia", rng, euros=multa, **kw))
        p.hon_antecedente(1, tr("coacciones a un comerciante"))
        if sum((e.get("alijo") or {}).values()) and rng.random() * 100 < AJ("redada_alijo"):
            e["alijo"] = {}
            p.decir(_frase(AJ, "frases_redada", rng, **kw))
        if rng.random() * 100 < AJ("pierde_denuncia"):
            perder(p, l, e, "frases_denuncia_pierdes")
    elif que == "banda":
        if p.sis.mascotas.repele("lugar", l.id):                 # un perro que guarda el local los espanta (perros_guardia.py)
            return
        mapa = p.mapas.get(l.mapa)                               # las de la época del local (1.8.4)
        bandas = [b for b in gente.nombres_bandas(getattr(mapa, "epoca", None) or None, getattr(mapa, "id", None)) if b != p.j.banda_nombre] or [tr("una banda")]
        banda = rng.choice(bandas)
        e["amenaza"] = {"banda": banda, "dia": p.dia + AJ.entero("banda_dias")}
        p.son("amenaza_barrio", cat="interfaz")
        if e.get("modo") != "propio" or not p.sis.clientela.llamada_banda(l, banda):      # si lo llevas tú, te llama tu plantilla (1.8.6)
            p.decir(_frase(AJ, "frases_banda", rng, banda=banda, **kw))
    else:
        euros = int(valor(p, l) * AJ("recuperar_pct") / 100.0)
        e["oferta"] = {"euros": euros, "dia": p.dia + AJ.entero("recuperar_dias")}
        p.son("notificacion", cat="interfaz")
        p.decir(_frase(AJ, "frases_recuperar", rng, euros=euros, dias=AJ.entero("recuperar_dias"), **kw))


def defender(p, l):
    """Vas a defender el local de la banda que ha llamado el dueño de antes: si ganas, se acaba."""
    e = estado(p, l)
    a = (e or {}).get("amenaza")
    if not a:
        return
    if p.mision:
        p.app.son("error")
        p.decir(tr("Primero acaba lo que tienes entre manos."), True)
        return
    banda = a.get("banda", tr("una banda"))

    def hecho():
        ee = estado(p, l)
        if ee:
            ee.pop("amenaza", None)
            ee["rencor"] = 0.0
            p.j.stats["locales_defendidos"] = p.j.stats.get("locales_defendidos", 0) + 1
            p.decir(_frase(AJ, "frases_defendido", dueno=ee.get("dueno", ""), local=l.nombre, banda=banda))
    enemigos = [{"n": 3, "tipo": tr("Pandillero de {banda}").format(banda=banda), "arma": "pistola", "salud": 70},
                {"n": 1, "tipo": tr("Matón de {banda}").format(banda=banda), "arma": "escopeta", "salud": 95}]
    p.salir_interior(silencio=True)
    p._empezar_repetible({"id": "defensa_local", "titulo": tr("Defender {local}").format(local=l.nombre), "lugar": l.id, "contador": "defensas_local", "al_completar": hecho,
                          "pasos": [{"tipo": "eliminar", "lugar": l.id, "ya": True, "enemigos": enemigos,
                                     "texto": tr("Los de {banda} están en la puerta de {local}. Que no quede ninguno.").format(banda=banda, local=l.nombre)}],
                          "recompensa": {"dinero": 0}})


def vender_al_dueno(p, l):
    e = estado(p, l)
    o = (e or {}).get("oferta")
    if not o:
        return
    p.j.locales.pop(l.id, None)
    p.dar_dinero(int(o["euros"]))
    p.decir(tr("Le vendes {local} a {dueno} por {euros} euros. Asunto cerrado.").format(local=l.nombre, dueno=e.get("dueno"), euros=o["euros"]), True)


def rechazar_oferta(p, l):
    e = estado(p, l)
    if e and e.pop("oferta", None):
        e["rencor"] = min(100.0, float(e.get("rencor", 0)) + 10)
        p.decir(tr("Le dices a {dueno} que no. No se lo toma bien.").format(dueno=e.get("dueno")), True)


# ====================================================================== tapadera, alijo y escondite
def esconderse(p, l, rng=random):
    """Con la policía detrás, te escondes en tu local. Cuantas más estrellas, más difícil."""
    j = p.j
    if not j.estrellas:
        p.decir(tr("Nadie te busca: no hace falta esconderse."), True)
        return False
    prob = AJ("escondite_prob") - AJ("escondite_estrella") * max(0, j.estrellas - 2)
    kw = {"local": l.nombre}
    if rng.random() * 100 < prob:
        p.pasar_horas(AJ("escondite_horas"))
        p.limpiar_busqueda(hablar=False)
        p.son("policia_perdida", cat="interfaz")
        p.decir(_frase(AJ, "frases_escondite_ok", rng, **kw) + " " + tr("Ya no te buscan."), True)
        return True
    p.son("sirena", cat="interfaz", vol=0.5)
    _a_la_calle(p)
    p.decir(_frase(AJ, "frases_escondite_mal", rng, **kw), True)
    return False


def guardar_alijo(p, l):
    e = estado(p, l)
    j = p.j
    a = e.setdefault("alijo", {})
    cabe = max(0, AJ.entero("alijo_tope") - sum(a.values()))
    n = 0
    for s, c in list(j.sustancias.items()):
        if s == "alcohol" or c <= 0 or cabe <= 0:
            continue
        k = min(c, cabe)
        a[s] = a.get(s, 0) + k
        j.sustancias[s] = c - k
        cabe -= k
        n += k
    if not n:
        p.app.son("error")
        p.decir(tr("No llevas mercancía que guardar, o aquí ya no cabe más.") , True)
        return 0
    p.son("bolsa", cat="interfaz")
    p.decir(tr("Escondes {n} unidades de mercancía en {local}. Hay {total} de {tope}.").format(n=n, local=l.nombre, total=sum(a.values()), tope=AJ.entero("alijo_tope")), True)
    return n


def sacar_alijo(p, l):
    e = estado(p, l)
    j = p.j
    a = e.setdefault("alijo", {})
    n = 0
    for s, c in list(a.items()):
        cabe = min(c, p.hueco_mercancia())
        if cabe <= 0:
            break
        j.sustancias[s] = j.sustancias.get(s, 0) + cabe
        a[s] = c - cabe
        n += cabe
    e["alijo"] = {s: c for s, c in a.items() if c > 0}
    if not n:
        p.app.son("error")
        p.decir(tr("No hay nada guardado, o no te cabe en la mochila."), True)
        return 0
    p.son("bolsa", cat="interfaz")
    p.decir(tr("Sacas {n} unidades de mercancía.").format(n=n), True)
    return n


# ====================================================================== llevarlo
def mejorar(p, l):
    e = estado(p, l)
    if int(e.get("nivel", 1)) >= AJ.entero("niveles"):
        p.app.son("menu_borde")
        return p.decir(tr("Ya no se puede mejorar más."), True)
    if not p.pagar_sin_fiar(coste_mejora(p, l, e)):
        return None
    e["nivel"] = int(e.get("nivel", 1)) + 1
    p.son("mision_ok", cat="interfaz")
    p.decir(tr("{local} sube al nivel {n}. Ahora da {euros} euros al día.").format(local=l.nombre, n=e["nivel"], euros=ingreso(p, l)), True)


def empleado(p, l, d):
    e = estado(p, l)
    n = int(e.get("emp", 0)) + d
    if n < 0 or n > AJ.entero("empleados_max"):
        p.app.son("menu_borde")
        return p.decir(tr("No tienes a nadie contratado.") if n < 0 else tr("No caben más empleados."), True)
    e["emp"] = n
    if not n:
        e["horario"] = "normal"
    p.decir(tr("Ahora tienes {n} empleados. Da {euros} euros al día.").format(n=n, euros=ingreso(p, l)), True)


def encargado(p, l):
    e = estado(p, l)
    e["encargado"] = not e.get("encargado")
    p.decir((tr("Pones un encargado: cobra {sueldo} euros al día y el local ya no se descuida aunque no vengas.") if e["encargado"] else
             tr("Quitas al encargado. Si no vienes, el local se resentirá.")).format(sueldo=int(base(p, l) * AJ("encargado_pct") / 100.0)) + " "
            + tr("Ahora da {euros} euros al día.").format(euros=ingreso(p, l)), True)


def precios(p, l, valor=None):
    """Con valor, pone esos precios (desde el móvil, llamar_encargado.py); sin él, pasa a los siguientes."""
    e = estado(p, l)
    if valor in PRECIOS:
        e["precios"] = valor
    else:
        e["precios"] = PRECIOS[(PRECIOS.index(e.get("precios", "normales")) + 1) % len(PRECIOS)] if e.get("precios") in PRECIOS else "normales"
    p.decir(tr("Precios {pre}. Ahora da {euros} euros al día.").format(pre=e["precios"], euros=ingreso(p, l)), True)


def horario(p, l, valor=None):
    """Con valor, pone ese horario; sin él, cambia al otro. El ampliado pide al menos un empleado."""
    e = estado(p, l)
    if valor not in ("normal", "ampliado"):
        valor = "ampliado" if e.get("horario") == "normal" else "normal"
    if valor == "ampliado" and not int(e.get("emp", 0)):
        p.app.son("error")
        return p.decir(tr("Para abrir más horas necesitas al menos un empleado."), True)
    e["horario"] = valor
    p.decir(tr("Horario {h}. Ahora da {euros} euros al día.").format(h=e["horario"], euros=ingreso(p, l)), True)


def tapadera(p, l):
    e = estado(p, l)
    e["tapadera"] = not e.get("tapadera")
    p.decir(tr("{local} hace de tapadera: cada medianoche pasa por su caja hasta {tope} euros de tu dinero sin justificar, con una comisión del {com} por ciento. Hay un riesgo pequeño de que Hacienda lo note.").format(
        local=l.nombre, tope=int(AJ("blanqueo_tope") * int(e.get("nivel", 1))), com=AJ.entero("blanqueo_comision")) if e["tapadera"] else tr("{local} vuelve a ser un local limpio.").format(local=l.nombre), True)


def estado_comprado(p, l):
    """Para llevar en persona un negocio comprado: lo suyo de llevarlo (el género y qué vendes) se guarda aparte."""
    e = p.j.locales.get(l.id)
    if not e or e.get("modo") not in ("comprado",) + MODOS:
        mo = mostrador_local(p, l)
        e = {"modo": "comprado", "genero": {s["id"]: dependiente.AJ.entero("genero_tope") for s, _ in dependiente.catalogo(p, l, mo)} if mo else {},
             "vendes": None, "coches": [], "margen": "normal", "precios": "normales"}
        p.j.locales[l.id] = e
    return e


def se_puede_pedir(p, l, sid):
    """¿Se puede encargar esa sección? No si ya viene de camino un reparto con ella."""
    return not any(sid in (r.get("llenar") or {}) or sid in (r.get("sumar") or {}) for r in p.sis.clientela.en_camino(l))


def secciones_genero(p, l, e=None):
    """Las secciones que vende tu local, con sus artículos: [(sección, artículos)]. Sin mostrador, ninguna."""
    mo = mostrador_local(p, l)
    if not mo:
        return []
    return [(s, arts) for s, arts in dependiente.catalogo(p, l, mo) if e is None or e.get("vendes") is None or s["id"] in e["vendes"]]


def _positivo(x, k):
    try:
        v = float((x or {}).get(k) or 0)
    except (TypeError, ValueError, AttributeError):
        return 0.0
    return v if v > 0 else 0.0


def pct_genero(p, l, s=None):
    """Lo que cuesta el género al por mayor, por ciento de su precio de venta (issue 187): el de la sección, el del
    mostrador, el de la clase de tienda o, si ninguno lo dice, el general de dependiente. Con ámbito, el de cada localidad."""
    tt = p.tipo_tienda(l) if l is not None and getattr(l, "tipo", None) == "tienda" else None
    for x in (s, mostrador_local(p, l), tt):
        v = _positivo(x, "genero_coste")
        if v:
            return v
    return dependiente.AJ("genero_coste")


def coste_unidad(arts, pct=None):
    """Lo que cuesta encargar una unidad de género de una sección: su precio medio por lo que cuesta el género. Un artículo
    con su precio al por mayor («coste») cuenta ese."""
    pct = dependiente.AJ("genero_coste") if pct is None else pct
    if not any(_positivo(a, "coste") for a in arts):
        return sum(a["precio"] for a in arts) / max(1, len(arts)) * pct / 100.0
    return sum(_positivo(a, "coste") or a["precio"] * pct / 100.0 for a in arts) / max(1, len(arts))


def coste_unidades(p, l, sid, n):
    """Lo que cuestan n unidades de género de una sección del local (el menú del local, las llamadas de la plantilla y el móvil)."""
    for s, arts in secciones_genero(p, l):
        if s["id"] == sid:
            return int(round(max(0, n) * coste_unidad(arts, pct_genero(p, l, s))))
    return 0


def coste_genero(p, l, e):
    tope = dependiente.AJ.entero("genero_tope")
    total = 0.0
    for s, arts in secciones_genero(p, l, e):
        if not se_puede_pedir(p, l, s["id"]):
            continue
        total += max(0, tope - int((e.get("genero") or {}).get(s["id"], 0))) * coste_unidad(arts, pct_genero(p, l, s))
    return int(round(total))


def encargar_genero(p, l):
    e = estado(p, l) or estado_comprado(p, l)
    coste = coste_genero(p, l, e)
    if coste <= 0:
        p.app.son("menu_borde")
        return p.decir(tr("No hay género que pedir: los estantes están llenos o ya viene en camino."), True)
    tope = dependiente.AJ.entero("genero_tope")
    mo = mostrador_local(p, l)
    llenar = {s["id"]: tope for s, _ in dependiente.catalogo(p, l, mo)
              if (e.get("vendes") is None or s["id"] in e["vendes"]) and se_puede_pedir(p, l, s["id"])}
    if p.sis.clientela.encargar(l, e, coste, llenar):           # con repartidor, llega en unas horas (clientela.py, 1.8.6)
        return None
    if not p.pagar_sin_fiar(coste):
        return None
    g = e.setdefault("genero", {})
    for sid, n in llenar.items():
        g[sid] = max(int(g.get(sid, 0)), n)
    p.son("reponer", cat="interfaz")
    p.decir(tr("Encargas género por {euros} euros: los estantes quedan llenos.").format(euros=coste), True)


def genero_txt(p, l, e):
    mo = mostrador_local(p, l)
    if not mo:
        return ""
    partes = []
    for s, _ in dependiente.catalogo(p, l, mo):
        if e.get("vendes") is not None and s["id"] not in e["vendes"]:
            continue
        partes.append(f"{s['nombre']}, {int((e.get('genero') or {}).get(s['id'], 0))}")
    return "; ".join(partes)


def menu_vendes(p, l):
    """Qué secciones vendes: una casilla por sección."""
    app = p.app
    e = estado(p, l) or estado_comprado(p, l)
    mo = mostrador_local(p, l)
    secs = [s for s, _ in dependiente.catalogo(p, l, mo)] if mo else []

    def cambiar(sid):
        def f():
            todas = [s["id"] for s in secs]
            v = list(e["vendes"]) if e.get("vendes") is not None else list(todas)
            if sid in v:
                if len(v) == 1:
                    app.son("error")
                    return app.decir(tr("Algo tendrás que vender."), True)
                v.remove(sid)
            else:
                v.append(sid)
            e["vendes"] = None if set(v) == set(todas) else v
            m.refrescar(False)
            app.decir(m.opciones[m.i].texto, True)
        return f
    m = Menu(app, tr("Qué vendes"), lambda: [Opcion(lambda s=s: f"{s['nombre'].capitalize()}: " + (tr("sí") if e.get("vendes") is None or s["id"] in e["vendes"] else tr("no")),
                                                 cambiar(s["id"]), callado=True, ayuda=tr("Intro lo pone o lo quita. Lo que no vendes no se encarga ni se pide.")) for s in secs])
    app.abrir(m)


def en_persona(p, l):
    """Trabajar hoy en tu local: detrás del mostrador, o atendiendo la exposición si es un concesionario."""
    e = estado(p, l) if es_tomado(p, l) else estado_comprado(p, l)
    if e.get("en_persona") == p.dia:
        p.app.son("error")
        return p.decir(tr("Hoy ya lo has llevado tú. Vuelve mañana."), True)
    c = clase_de(p, l) or {}
    if c.get("concesionario"):
        return jornada_concesionario(p, l, e)
    from . import talleres
    if c.get("id") == "taller" and talleres.activo(p):          # tu taller se lleva reparando en persona (issue 72, menus_taller.py)
        from . import menus_taller
        return menus_taller.turno_propio(p, l, e)
    mo = mostrador_local(p, l)
    if not mo:
        p.app.son("error")
        return p.decir(tr("Este local no tiene mostrador que atender."), True)
    t = dependiente.Turno(p, l, mo, propio=e)
    if not t.secciones:
        p.app.son("error")
        return p.decir(tr("No vendes nada: elige qué vender."), True)
    e["en_persona"] = p.dia
    pant = dependiente.PantallaTurno(p, t, lambda turno: dependiente.terminar(p, turno))
    p.app.abrir(pant)
    return pant


def cobrar_en_persona(p, t, nota):
    """Lo que te llevas de un día en tu local: lo vendido menos el género, y un extra sobre lo que da el local."""
    e, l = t.propio, t.l
    euros = int(t.ventas * dependiente.AJ("margen_propio") / 100.0 + base(p, l) * dependiente.AJ("en_persona_pct") / 100.0 * nota / 100.0) + t.propinas
    p.dar_dinero(euros)
    e["visto"] = p.dia
    p.j.stats["dias_en_persona"] = p.j.stats.get("dias_en_persona", 0) + 1
    if e.get("modo") == "comprado" and l.id in p.j.empresa:                # un negocio comprado: también se nota en su nombre
        emp = p.hon_emp(l)
        emp["visto"] = p.dia
        emp["rep"] = min(100.0, emp["rep"] + nota / 20.0)
    p.cambiar_ciudadania(0.5)
    return euros


# ====================================================================== el concesionario
def compradores(p):
    return _lista(p, "compradores_coches", COMPRADORES)


def modelos_de(p, l):
    marcas = l.get("modelos")
    return [mo for mo in p.datos["vehiculos"] if mo.get("precio") and not mo.get("barco") and not mo.get("vuela") and (not marcas or mo["id"] in marcas)]


def margen_pct(e):
    return AJC({"bajo": "margen_bajo", "alto": "margen_alto"}.get(e.get("margen"), "margen_normal"))


def precio_coche(p, coche, e):
    mo = p.modelos.get(coche["modelo"]) or {}
    precio = int(mo.get("precio", 0)) * (1 + margen_pct(e) / 100.0) * (1 - int(coche.get("dano", 0)) / 100.0)
    if coche.get("robado"):
        precio *= AJC("robado_venta_pct") / 100.0
    return max(1, int(round(precio)))


def plantilla_exposicion(p, l, e):
    """Quién lleva el concesionario: en uno comprado, su plantilla (encargado y empleados); en uno tomado, su estado."""
    return p.j.empresa.get(l.id, e) if e.get("modo") == "comprado" else e


def encargado_vende(p):
    """La opción «El encargado vende los coches restaurados» (Opciones, Vida, reputación y consecuencias)."""
    return bool(p.cfg["encargado_vende_restaurados"])


def a_cargo_del_encargado(p, coche):
    return coche.get("venta_encargado") is True and encargado_vende(p)


def encargado_puede_vender(p, l, e):
    """El encargado vende solo si lo hay y tiene al menos un empleado que atienda a los compradores."""
    plantilla = plantilla_exposicion(p, l, e)
    return bool(plantilla.get("encargado")) and int(plantilla.get("emp", 0) or 0) > 0


def vender_coches_encargados(p, rng=random):
    """A medianoche: en cada concesionario tuyo, el encargado intenta vender los coches que le has dejado, a precio de
    lista y con su comisión. Unos intentos por empleado; cada intento es un comprador con su presupuesto. El día que
    atiendes tú la exposición, la clientela es tuya: esa noche no vende."""
    if p.en_servidor or not encargado_vende(p):
        return
    j = p.j
    for lid, e in list(j.locales.items()):
        if not isinstance(e, dict) or not e.get("coches") or e.get("venta_encargado_dia") == p.dia:
            continue
        if not any(c.get("venta_encargado") is True for c in e["coches"]):
            continue
        if e.get("modo") != "propio" and not (e.get("modo") == "comprado" and lid in j.propiedades):
            continue
        l = p.lug(lid)
        if l is None or not (clase_de(p, l) or {}).get("concesionario"):
            continue
        e["venta_encargado_dia"] = p.dia
        if int(e.get("en_persona", -1)) == p.dia - 1:
            continue
        if not encargado_puede_vender(p, l, e):
            p.app.son("error")
            p.decir(AJC.frase("frases_encargado_parado", rng, local=l.nombre))
            continue
        posibles = compradores(p)
        if not posibles:
            continue
        pesos = [max(0.01, _n(c, "peso", 1)) for c in posibles]
        for _ in range(AJC.entero("encargado_intentos") * int(plantilla_exposicion(p, l, e).get("emp", 0) or 0)):
            candidatos = [(i, precio_coche(p, c, e)) for i, c in enumerate(e["coches"]) if c.get("venta_encargado") is True and c.get("modelo") in p.modelos]
            if not candidatos:
                break
            comprador = rng.choices(posibles, weights=pesos)[0]
            presupuesto = rng.randint(*sorted((int(_n(comprador, "presupuesto_min", 8000)), int(_n(comprador, "presupuesto_max", 40000)))))
            elegible = next(((i, precio) for i, precio in candidatos if precio <= presupuesto), None)
            if elegible is not None:
                i, precio = elegible
                pago_exposicion(p, l, e["coches"].pop(i), precio, rng)


def pago_exposicion(p, l, coche, precio, rng=random):
    """Lo que te llega de una venta del encargado, ya sin su comisión, por la forma de cobro de tus negocios: al banco; a
    la caja del negocio si vas tú a recogerla y es un negocio comprado (la de «Recoger la caja»); si no, en mano."""
    j = p.j
    comision = int(precio * AJC("encargado_comision_pct") / 100.0)
    neto = max(0, precio - comision)
    kw = {"local": l.nombre, "coche": (p.modelos.get(coche["modelo"]) or {}).get("nombre", coche["modelo"]),
          "precio": euros(precio), "comision": euros(comision), "neto": euros(neto)}
    if j.cobro_negocios == "banco":
        j.banco += neto
        clave = "frases_encargado_vende_banco"
    elif j.cobro_negocios == "recoger" and l.id in j.propiedades and l.tipo == "negocio":
        j.cajas[l.id] = int(j.cajas.get(l.id, 0) or 0) + neto
        clave = "frases_encargado_vende_caja"
    else:
        j.dinero += neto
        clave = "frases_encargado_vende_mano"
    j.stats["dinero_ganado"] = j.stats.get("dinero_ganado", 0) + neto
    j.stats["coches_vendidos_propios"] = j.stats.get("coches_vendidos_propios", 0) + 1
    p.son("dinero", cat="interfaz", vol=0.6)
    p.decir(AJC.frase(clave, rng, **kw))


def cambiar_encargado_coche(p, l, e, coche):
    """Dejarle al encargado un coche restaurado de la exposición, o quitárselo para venderlo tú."""
    if coche.get("venta_encargado") is True:
        coche["venta_encargado"] = False
        p.app.son("menu_ajuste")
        return p.decir(AJC.frase("frases_encargado_quitar", coche=(p.modelos.get(coche["modelo"]) or {}).get("nombre", coche["modelo"])), True)
    if not encargado_puede_vender(p, l, e):
        p.app.son("error")
        return p.decir(AJC.frase("frases_encargado_no_puede", local=l.nombre), True)
    coche["venta_encargado"] = True
    p.app.son("menu_ajuste")
    p.decir(AJC.frase("frases_encargado_dejar", coche=(p.modelos.get(coche["modelo"]) or {}).get("nombre", coche["modelo"]), local=l.nombre,
                      pct=AJC.entero("encargado_comision_pct")), True)


def coche_txt(p, coche, e):
    mo = p.modelos.get(coche["modelo"]) or {"nombre": coche["modelo"]}
    return tr("{coche}, a la venta por {euros} euros").format(coche=mo["nombre"], euros=precio_coche(p, coche, e)) + (tr(", robado") if coche.get("robado") else "") + (
        tr(", con un golpe") if coche.get("dano") else "")


def comprar_coche(p, l, mo):
    e = estado(p, l)
    if len(e.setdefault("coches", [])) >= AJC.entero("exposicion_max"):
        p.app.son("error")
        return p.decir(tr("La exposición está llena."), True)
    coste = int(int(mo["precio"]) * AJC("compra_pct") / 100.0)
    if not p.pagar_sin_fiar(coste):
        return None
    e["coches"].append({"modelo": mo["id"], "coste": coste, "robado": False, "dano": 0})
    p.decir(tr("Compras un {coche} para la exposición por {euros} euros.").format(coche=mo["nombre"], euros=coste), True)
    return True


def _motivo_robado(p, v):
    """Por qué este vehículo no puede ir a la exposición, o None si puede. (Issue 77: antes se miraba `propio`, que el
    juego pone en todo vehículo al que te subes, también al robado: el coche que traías no valía nunca.)"""
    mo = v.modelo
    if p.es_mio(v):
        return tr("El {coche} es tuyo, con papeles: aquí solo se exponen los coches que compras para la exposición y los robados. El tuyo se vende en el desguace.").format(coche=v.nombre)
    if v.tag or mo.get("trabajo") or v.ia == "policia" or getattr(v, "servicio", None):
        return tr("El {coche} es de un trabajo o de un servicio: aquí no se puede exponer.").format(coche=v.nombre)
    if mo.get("barco") or mo.get("vuela") or not mo.get("precio"):
        return tr("El {coche} no se vende en un concesionario.").format(coche=v.nombre)
    return None


def robado_cerca(p, l, motivo=False):
    """El vehículo robado que has traído y está aparcado junto al concesionario, o None. Vale el último del que te has
    bajado o cualquiera que hayas robado tú (`robado`) dentro del radio de los datos, medido desde la puerta. Con
    `motivo`, devuelve (vehículo, por qué no vale): así el juego dice si está lejos, si no es robado o si es de un trabajo."""
    radio = AJC("radio_robado")
    cands = []
    u = getattr(p, "ultimo_veh", None)
    if u is not None:
        cands.append(u)
    cands += [v for v in p.vehiculos if getattr(v, "robado", False) and v not in cands]
    cands = [v for v in cands if v in p.vehiculos and not getattr(v, "muerto", False) and v is not p.j.veh and getattr(v, "ardiendo", -1) < 0]
    if not cands:
        return (None, tr("No hay ningún coche robado tuyo por aquí. Roba uno, tráelo y apárcalo junto a la puerta.")) if motivo else None
    validos = [v for v in cands if _motivo_robado(p, v) is None]
    cerca = [v for v in validos if v.dist(l.x, l.y) <= radio]
    if cerca:
        v = min(cerca, key=lambda v: v.dist(l.x, l.y))
        return (v, None) if motivo else v
    if not motivo:
        return None
    if validos:
        v = min(validos, key=lambda v: v.dist(l.x, l.y))
        d = v.dist(l.x, l.y)
        if d < 400:
            return None, tr("El {coche} que has traído está aparcado a {metros} metros de la puerta: acércalo a menos de {radio}.").format(
                coche=v.nombre, metros=int(round(d)), radio=int(radio))
        return None, tr("El coche robado que has traído está lejos de aquí. Tráelo y apárcalo junto a la puerta.")
    v = min(cands, key=lambda v: v.dist(l.x, l.y))
    return None, _motivo_robado(p, v)


def traer_robado(p, l):
    e = estado(p, l)
    v, por_que = robado_cerca(p, l, motivo=True)
    if v is None:
        p.app.son("error")
        return p.decir(por_que, True)
    if len(e.setdefault("coches", [])) >= AJC.entero("exposicion_max"):
        p.app.son("error")
        return p.decir(tr("La exposición está llena."), True)
    e["coches"].append({"modelo": v.modelo["id"], "coste": 0, "robado": True, "dano": int(max(0, 100 - 100 * v.salud / max(1.0, v.salud_max)) // 2)})
    p.quitar_vehiculo(v)
    p.ultimo_veh = None
    p.son("puerta_coche", cat="interfaz")
    p.decir(tr("Metes el {coche} en la exposición. No te ha costado nada, pero sin papeles hay que venderlo más barato, y alguien podría descubrirlo.").format(coche=v.nombre), True)
    return True


def margen(p, l):
    e = estado(p, l)
    orden = ("bajo", "normal", "alto")
    e["margen"] = orden[(orden.index(e.get("margen", "normal")) + 1) % 3] if e.get("margen") in orden else "normal"
    p.decir(tr("Margen {m}: vendes un {n} por ciento por encima de lo que vale. Cuanto más alto, más cuesta convencer.").format(m=e["margen"], n=int(margen_pct(e))), True)


class TurnoCoches:
    """Un día atendiendo la exposición: clientes de uno en uno, con su presupuesto, y su regateo."""

    def __init__(self, p, l, e, rng=None):
        self.p, self.l, self.e = p, l, e
        self.rng = rng or random.Random()
        self.n = self.rng.randint(*sorted((AJC.entero("clientes_min"), AJC.entero("clientes_max"))))
        self.atendidos = 0
        self.ventas = 0
        self.euros = 0
        self.cliente = None
        self.cerrado = False

    def nuevo(self):
        if self.cliente or self.atendidos >= self.n:
            return ""
        lista = compradores(self.p)
        tipo = self.rng.choices(lista, weights=[max(0.01, _n(c, "peso", 1)) for c in lista])[0]
        pres = self.rng.randint(*sorted((int(_n(tipo, "presupuesto_min", 8000)), int(_n(tipo, "presupuesto_max", 40000)))))
        self.cliente = {"tipo": tipo, "presupuesto": pres, "coche": None, "intentos": 0, "oferta": None, "probado": False, "rondas": 0}
        entra = self.rng.choice(tipo.get("entra") or [tr("Entra un cliente.")])
        return tr("{entra} Busca algo de hasta unos {euros} euros.").format(entra=entra, euros=pres)

    def _va(self):
        self.atendidos += 1
        self.cliente = None

    def ensenar(self, k):
        c = self.cliente
        coche = self.e["coches"][k]
        precio = precio_coche(self.p, coche, self.e)
        nombre = (self.p.modelos.get(coche["modelo"]) or {}).get("nombre", coche["modelo"])
        quien = c["tipo"].get("nombre", tr("El cliente"))
        frase = AJC.frase("frases_mira", self.rng, cliente=quien, coche=nombre)
        if precio > c["presupuesto"] * (1 + AJC("presupuesto_holgura") / 100.0):
            c["intentos"] += 1
            frase += " " + AJC.frase("frases_caro", self.rng, cliente=quien)
            if c["intentos"] >= 3:
                frase += " " + AJC.frase("frases_rechaza", self.rng)
                self._va()
            return frase
        c["coche"] = k
        c["precio"] = precio
        if not c["probado"] and self.rng.random() * 100 < _n(c["tipo"], "prueba", 50):
            c["quiere_prueba"] = True
            return frase + " " + tr("«¿Puedo probarlo?»")
        return frase + " " + self._ofertar()

    def prueba(self, dejar):
        c = self.cliente
        if not c or not c.get("quiere_prueba"):
            return ""
        c["quiere_prueba"] = False
        c["probado"] = True
        coche = self.e["coches"][c["coche"]]
        nombre = (self.p.modelos.get(coche["modelo"]) or {}).get("nombre", coche["modelo"])
        if not dejar:
            c["sin_prueba"] = True
            return tr("Le dices que hoy no puede ser. No le hace mucha gracia.") + " " + self._ofertar()
        self.p.son("arranque", cat="interfaz", vol=0.6)
        self.p.pasar_horas(0.5)
        if self.rng.random() * 100 < AJC("prueba_riesgo"):
            coche["dano"] = min(60, int(coche.get("dano", 0)) + AJC.entero("prueba_dano"))
            c["precio"] = precio_coche(self.p, coche, self.e)
            return AJC.frase("frases_prueba_mal", self.rng, coche=nombre) + " " + self._ofertar()
        c["bono"] = True
        return AJC.frase("frases_prueba_bien", self.rng, coche=nombre) + " " + self._ofertar()

    def _ofertar(self):
        c = self.cliente
        regatea = _n(c["tipo"], "regatea", 50) / 100.0
        rebaja = self.rng.uniform(0.0, 0.25) * regatea
        if c.get("bono"):
            rebaja *= 1 - AJC("prueba_bono") / 100.0
        if c.get("sin_prueba"):
            rebaja += 0.05
        c["oferta"] = max(1, min(c["presupuesto"], int(c["precio"] * (1 - rebaja))))
        return AJC.frase("frases_oferta", self.rng, euros=c["oferta"])

    def aceptar(self):
        c = self.cliente
        if not c or not c.get("oferta"):
            return ""
        return self._vender(c["oferta"])

    def contraofertar(self):
        """Pides la mitad entre su oferta y tu precio. Cuanto más regatea, menos fácil que acepte."""
        c = self.cliente
        if not c or not c.get("oferta"):
            return ""
        pido = (c["oferta"] + c["precio"]) // 2
        c["rondas"] += 1
        prob = AJC("contraoferta_prob") * (1.2 - _n(c["tipo"], "regatea", 50) / 100.0) - 10 * (c["rondas"] - 1)
        if pido <= c["presupuesto"] and self.rng.random() * 100 < prob:
            return tr("Pides {euros}.").format(euros=pido) + " " + self._vender(pido)
        if c["rondas"] >= 2 or self.rng.random() < 0.3:
            self._va()
            return tr("Pides {euros}.").format(euros=pido) + " " + AJC.frase("frases_rechaza", self.rng)
        c["oferta"] = min(c["presupuesto"], c["oferta"] + int((pido - c["oferta"]) * AJC("regateo_baja") / 10.0))
        return tr("Pides {euros}. Se lo piensa y sube a {oferta}.").format(euros=pido, oferta=c["oferta"])

    def rechazar(self):
        if not self.cliente:
            return ""
        self._va()
        return AJC.frase("frases_rechaza", self.rng)

    def _vender(self, euros):
        c = self.cliente
        coche = self.e["coches"].pop(c["coche"])
        nombre = (self.p.modelos.get(coche["modelo"]) or {}).get("nombre", coche["modelo"])
        self.p.son("caja", cat="interfaz")
        frase = AJC.frase("frases_acepta", self.rng) + " " + AJC.frase("frases_venta", self.rng, coche=nombre, euros=euros)
        self._va()
        if coche.get("robado") and self.rng.random() * 100 < AJC("robado_riesgo"):
            self.p.delito(AJC("robado_delito"), tr("vender un coche robado"), siempre=True)
            return frase + " " + AJC.frase("frases_robado_pillado", self.rng, coche=nombre) + " " + tr("Le devuelves el dinero.")
        self.ventas += 1
        self.euros += euros
        return frase


def jornada_concesionario(p, l, e):
    app = p.app
    if not e.get("coches"):
        app.son("error")
        return p.decir(AJC.frase("frases_sin_coches"), True)
    t = TurnoCoches(p, l, e)
    e["en_persona"] = p.dia                                      # esa noche el encargado no vende: la clientela del día era tuya
    inicio = AJC.frase("frases_inicio", t.rng, lugar=l.nombre) + " " + t.nuevo()

    def hacer(f, *a):
        def g():
            frase = f(*a)
            if not t.cliente and t.atendidos < t.n and e.get("coches"):
                frase = (frase + " " + t.nuevo()).strip()
            if frase:
                app.decir(frase, True)
            if m in app.pila:
                m.refrescar(False)
        return g

    def fin():
        if t.cerrado:
            return
        t.cerrado = True
        if m in app.pila:
            app.cerrar(m)
        p.pasar_horas(AJC("horas"))
        p.dar_dinero(t.euros) if t.euros else None
        e["visto"] = p.dia
        p.j.stats["coches_vendidos_propios"] = p.j.stats.get("coches_vendidos_propios", 0) + t.ventas
        p.son("jornada", cat="interfaz")
        p.decir(AJC.frase("frases_fin", t.rng, lugar=l.nombre, ventas=t.ventas, euros=t.euros, hora=p.hora_txt()), True)

    def ops():
        c = t.cliente
        lista = []
        if c is None:
            lista.append(Opcion(tr("Cerrar por hoy"), fin, callado=True, ayuda=tr("Bajas la persiana y cobras lo vendido.")))
            return lista
        if c.get("quiere_prueba"):
            lista += [Opcion(tr("Dejarle probarlo"), hacer(t.prueba, True), callado=True, ayuda=tr("Con la prueba se convence más y regatea menos, pero puede darle un golpe.")),
                      Opcion(tr("Mejor no"), hacer(t.prueba, False), callado=True, ayuda=tr("Sin prueba, regateará más."))]
        elif c.get("oferta"):
            lista += [Opcion(tr("Aceptar sus {euros} euros").format(euros=c["oferta"]), hacer(t.aceptar), callado=True, ayuda=tr("Cierras la venta.")),
                      Opcion(tr("Pedirle más: {euros} euros").format(euros=(c["oferta"] + c["precio"]) // 2), hacer(t.contraofertar), callado=True,
                             ayuda=tr("La mitad entre su oferta y tu precio. Puede aceptar, subir un poco o irse.")),
                      Opcion(tr("No venderlo por eso"), hacer(t.rechazar), callado=True, ayuda=tr("Se va sin comprar."))]
        else:
            lista += [Opcion(tr("Enseñarle el ") + coche_txt(p, coche, e), hacer(t.ensenar, k), callado=True, ayuda=tr("Si está dentro de su presupuesto, querrá probarlo o hará una oferta."))
                      for k, coche in enumerate(e.get("coches") or [])]
            lista.append(Opcion(tr("Despedirle"), hacer(t.rechazar), callado=True, ayuda=tr("Se va sin comprar.")))
        lista.append(Opcion(tr("Cerrar ya por hoy"), fin, callado=True, ayuda=tr("Bajas la persiana con lo vendido hasta ahora.")))
        return lista
    m = Menu(app, lambda: (tr("Atiendes a {cliente}: busca algo de hasta {euros} euros").format(cliente=t.cliente["tipo"].get("nombre", ""), euros=t.cliente["presupuesto"])
                           if t.cliente else tr("Ya no entra nadie más")), ops, al_cerrar=fin)      # con Escape, se cierra por hoy
    m.antes = inicio.rstrip(".")                                 # cómo empieza el día, delante del título
    app.abrir(m)
    return t


def menu_concesionario(p, l):
    app = p.app
    e = estado(p, l) if es_tomado(p, l) else estado_comprado(p, l)

    def comprar():
        sub = Menu(app, tr("Comprar coches para la exposición"), lambda: [
            Opcion(tr("{coche}: te cuesta {euros} euros").format(coche=mo["nombre"], euros=int(int(mo["precio"]) * AJC("compra_pct") / 100.0)), (lambda mo=mo: (comprar_coche(p, l, mo), m.refrescar(False))),
                   ayuda=tr("Lo compras al por mayor, por debajo de su precio, y lo vendes con tu margen.")) for mo in modelos_de(p, l)])
        app.abrir(sub)
    m = Menu(app, lambda: tr("Tu exposición: {n} de {tope} coches").format(n=len(e.get("coches") or []), tope=AJC.entero("exposicion_max")), lambda: [
        Opcion(tr("Atender hoy la exposición en persona"), lambda: (app.cerrar(m), en_persona(p, l)), callado=True,
               ayuda=tr("Llegan clientes de uno en uno con su presupuesto: les enseñas coches, les dejas probarlos, regateáis y cierras ventas. Una vez al día.")),
        Opcion(lambda: tr("Coches expuestos: ") + ("; ".join(
            coche_txt(p, c, e) + (tr(", a cargo del encargado") if a_cargo_del_encargado(p, c) else "") for c in e.get("coches") or []) or tr("ninguno")),
            ayuda=tr("Lo que tienes a la venta, y cuáles vende el encargado.")),
        *[Opcion(tr("Quitarle al encargado el {coche} para venderlo tú").format(coche=(p.modelos.get(c["modelo"]) or {}).get("nombre", c["modelo"]))
                 if a_cargo_del_encargado(p, c) else tr("Dejarle al encargado el {coche} restaurado para que lo venda").format(coche=(p.modelos.get(c["modelo"]) or {}).get("nombre", c["modelo"])),
                 (lambda c=c: (cambiar_encargado_coche(p, l, e, c), m.refrescar(False))), callado=True,
                 ayuda=tr("Un coche restaurado lo vendes tú al atender la exposición, regateando con cada cliente, o lo vende el encargado: cada medianoche lo intenta "
                          "a precio de lista, más veces cuantos más empleados tenga, y se queda una comisión. Intro cambia quién lo vende."))
          for c in (e.get("coches") or []) if (c.get("restaurado") or c.get("venta_encargado")) and encargado_vende(p)],
        Opcion(tr("Comprar coches para la exposición"), comprar, ayuda=tr("De los modelos de este concesionario, a precio de mayorista.")),
        Opcion(tr("Meter en la exposición el coche robado que has traído"), lambda: (traer_robado(p, l), m.refrescar(False)), callado=True,
               ayuda=tr("Aparca un coche robado en la puerta y mételo aquí: no te cuesta nada, se vende más barato, y al venderlo pueden descubrir que era robado.")),
        Opcion(lambda: tr("Margen: {m}, un {n} por ciento").format(m=e.get("margen", "normal"), n=int(margen_pct(e))), lambda: (margen(p, l), m.refrescar(False)), callado=True,
               ayuda=tr("Intro cambia entre bajo, normal y alto. Con más margen ganas más por coche, pero cuesta más vender.")),
    ])
    app.abrir(m)


# ====================================================================== los menús del lugar
def menu_local(p, l):
    """Lo que haces en un local que has tomado."""
    app = p.app

    def h(f, *a, cerrar=False):
        def g():
            if cerrar:
                app.cerrar(m)
            f(p, l, *a)
            if m in app.pila and es_tomado(p, l):
                m.refrescar(False)
            elif m in app.pila:
                app.cerrar(m)
        return g

    def ops():
        e = estado(p, l)
        if not e or e.get("modo") not in MODOS:
            return []
        c = clase_de(p, l) or {}
        lista = [Opcion(lambda: estado_txt(p, l, estado(p, l) or e), ayuda=tr("Cómo va: quién lo lleva, lo que da y lo que trama el dueño de antes."))]
        lista += __import__("juego.antiguo_dueno", fromlist=["x"]).opcion_local(p, l)       # tener a raya al dueño de antes (1.8.3)
        if e.get("amenaza"):
            lista.append(Opcion(tr("Defenderlo ahora de {banda}").format(banda=e["amenaza"]["banda"]), h(defender, cerrar=True), callado=True,
                                ayuda=tr("Empieza la pelea en la puerta. Si no lo defiendes antes de la medianoche que toca, lo pierdes.")))
        if e.get("oferta"):
            lista += [Opcion(tr("Venderle el local a {dueno} por {euros} euros").format(dueno=e["dueno"], euros=e["oferta"]["euros"]), h(vender_al_dueno), callado=True,
                             ayuda=tr("Cobras y se acaba todo.")),
                      Opcion(tr("Rechazar su oferta"), h(rechazar_oferta), callado=True, ayuda=tr("Sigue siendo tuyo, pero le guardará más rencor y puede sabotearlo."))]
        otro = "propio" if e["modo"] == "tributo" else "tributo"
        lista.append(Opcion(tr("Pasar a llevarlo tú") if otro == "propio" else tr("Dejar que {dueno} lo lleve y te pague tributo").format(dueno=e["dueno"]),
                            lambda: (cambiar_modo(p, l, otro), m.refrescar(False)), callado=True,
                            ayuda=tr("Cambia entre cobrar tributo, sin hacer nada, y llevarlo tú, que da más pero hay que atenderlo.")))
        if e["modo"] == "propio":
            if c.get("concesionario"):
                lista.append(Opcion(tr("La exposición: comprar coches, traer robados, el margen y atender"), lambda: menu_concesionario(p, l),
                                    ayuda=tr("Todo lo del concesionario, y atenderlo en persona.")))
            elif c.get("id") == "taller" and __import__("juego.talleres", fromlist=["x"]).activo(p):
                from . import menus_taller                       # el oficio de mecánico y tu taller (issue 72)
                lista += [Opcion(tr("Abrir hoy tu taller y reparar en persona"), h(en_persona), callado=True,
                                 ayuda=tr("El turno de mecánico, con el dinero para ti. En persona se gana más que con encargado. Una vez al día.")),
                          Opcion(tr("Llevar el taller: mecánicos, máquinas, piezas, precios y restauraciones"), lambda: menus_taller.menu_negocio(p, l),
                                 ayuda=tr("Todo lo de tu taller: contratar mecánicos, comprar máquinas que abren trabajos, pedir piezas, poner precios y restaurar coches del desguace."))]
            elif mostrador_local(p, l):
                lista += [Opcion(tr("Trabajar hoy detrás del mostrador"), h(en_persona), callado=True,
                                 ayuda=tr("Atiendes tú, como un dependiente, pero el dinero es tuyo. Lo que se vende sale de tu género. En persona se gana más que con encargado. Una vez al día.")),
                          Opcion(lambda: tr("Encargar género: {euros} euros. Tienes {g}").format(euros=coste_genero(p, l, estado(p, l)), g=genero_txt(p, l, estado(p, l))), h(encargar_genero), callado=True,
                                 ayuda=tr("Llena los estantes de lo que vendes. Sin género no hay qué vender.")),
                          Opcion(tr("Elegir qué vendes"), lambda: menu_vendes(p, l), ayuda=tr("Las secciones que tiene abiertas tu local."))]
            lista += [Opcion(lambda: tr("Encargado: sí") if estado(p, l).get("encargado") else tr("Encargado: no"), h(encargado), callado=True,
                             ayuda=tr("Lleva el local por ti cuando no estás: cobra un sueldo al día, pero el local no se descuida.")),
                      Opcion(lambda: tr("Contratar a un empleado. Tienes {n}").format(n=estado(p, l).get("emp", 0)), h(empleado, 1), callado=True,
                             ayuda=tr("Cada empleado cobra al día y hace que el local dé más. Hace falta al menos uno para el horario ampliado.")),
                      Opcion(tr("Despedir a un empleado"), h(empleado, -1), callado=True, ayuda=tr("Te ahorras su sueldo.")),
                      Opcion(lambda: tr("Precios: {pre}").format(pre=estado(p, l).get("precios")), h(precios), callado=True,
                             ayuda=tr("Intro cambia entre bajos, normales y altos. Con precios altos ganas más, pero hay clientes que se quejan.")),
                      Opcion(lambda: tr("Horario: {h}").format(h=estado(p, l).get("horario")), h(horario), callado=True, ayuda=tr("Con horario ampliado da más, si tienes al menos un empleado.")),
                      Opcion(lambda: (tr("Mejorar el local: {euros} euros").format(euros=coste_mejora(p, l, estado(p, l))) if int(estado(p, l).get("nivel", 1)) < AJ.entero("niveles")
                                      else tr("El local ya está en su nivel más alto")), h(mejorar), callado=True, ayuda=tr("Cada nivel hace que dé más."))]
            if p.hon_nivel():
                lista.append(Opcion(lambda: tr("Tapadera: sí") if estado(p, l).get("tapadera") else tr("Tapadera: no"), h(tapadera), callado=True,
                                    ayuda=tr("Cada medianoche blanquea parte de tu dinero sin justificar, con su comisión y algo de riesgo.")))
        if sum(v for k, v in p.j.sustancias.items() if k != "alcohol") or sum((e.get("alijo") or {}).values()):
            lista += [Opcion(lambda: tr("Esconder aquí tu mercancía. Hay {n} de {tope}").format(n=sum((estado(p, l).get("alijo") or {}).values()), tope=AJ.entero("alijo_tope")), h(guardar_alijo), callado=True,
                             ayuda=tr("Lo que llevas va a la trastienda. Si te denuncian, en un registro pueden encontrarlo.")),
                      Opcion(tr("Sacar la mercancía escondida"), h(sacar_alijo), callado=True, ayuda=tr("A la mochila, hasta donde quepa."))]
        if p.j.estrellas:
            lista.append(Opcion(tr("Esconderte en la trastienda"), h(esconderse), callado=True,
                                ayuda=tr("Con la policía detrás, tu gente te esconde. Cuantas más estrellas, más difícil. Si sale mal, sales a la calle.")))
        from . import ceder
        if ceder.activo(p):                                      # devolverlo como está, con su gente, y con su recompensa (issue 74, ceder.py)
            from . import menus_mejoras
            lista.append(menus_mejoras.opcion_ceder(p, l, al_ceder=lambda: app.cerrar(m) if m in app.pila else None))
        else:
            lista.append(Opcion(tr("Devolvérselo a {dueno}").format(dueno=e["dueno"]), h(devolver), callado=True, ayuda=tr("Dejas de tenerlo. Se acaban el rencor y las represalias.")))
        return lista
    m = Menu(app, lambda: tr("{local}, tuyo").format(local=l.nombre), ops)
    app.abrir(m)
    return m


def menu_presionar(p, l):
    """Presionar al dueño: amenazarle, comprar sus deudas, o averiguar algo y chantajearle."""
    app = p.app
    dueno = dueno_de(p, l)

    def h(f):
        def g():
            _a_la_calle(p)                                       # sales a la calle: lo que pase, se dice allí
            f(p, l)
        return g

    def ops():
        e = p.j.locales.get(l.id) or {}
        lista = [Opcion(tr("Amenazar a {dueno}: sale bien {n} de cada 100 veces").format(dueno=dueno, n=int(prob_amenaza(p))), h(amenazar), callado=True,
                        ayuda=tr("A la fuerza: con fama en la calle y un arma de fuego, sale mejor. Baja tu prestigio y sube el interés de la policía. Si sale mal, llama a la policía y no te deja volver en dos días.")),
                 Opcion(tr("Comprar sus deudas: {euros} euros").format(euros=coste_deuda(p, l)), h(comprar_deuda), callado=True,
                        ayuda=tr("Lo más limpio: pagas lo que debe al banco y a los proveedores, y no puede devolvértelo. Te guarda menos rencor y no te pueden denunciar.")),
                 Opcion((tr("Ya sabes algo de {dueno}") if e.get("secreto") else tr("Averiguar qué esconde {dueno}: {euros} euros y {horas} horas")).format(
                     dueno=dueno, euros=AJ.entero("chantaje_coste"), horas=AJ.entero("chantaje_horas")), lambda: (investigar(p, l), m.refrescar(False)), callado=True,
                        ayuda=tr("Pagas a alguien que pregunte. No siempre hay algo. Una vez al día.")),
                 ]
        if e.get("secreto"):
            lista.append(Opcion(tr("Chantajear a {dueno}").format(dueno=dueno), h(chantajear), callado=True,
                                ayuda=tr("Con lo que sabes, casi siempre cede. Baja algo tu prestigio y te guardará rencor.")))
        return lista
    m = Menu(app, tr("Presionar a {dueno}, el dueño de {local}").format(dueno=dueno, local=l.nombre), ops)
    app.abrir(m)


def opciones_lugar(p, l, menu):
    """Lo que añade esto al menú de un lugar: trabajar de dependiente y, si se puede tomar, tomarlo o llevarlo."""
    if not isinstance(menu, Menu) or menu is p:
        return
    j = p.j
    extra = []
    mo = dependiente.mostrador_de(p, l, empleo=True)
    if mo and not es_tomado(p, l) and l.id not in j.propiedades:
        nombre = mo.get("nombre", tr("dependiente"))
        extra += [Opcion(tr("Trabajar aquí de {nombre}, jugando la jornada").format(nombre=nombre), lambda: dependiente.jornada_jugada(p, l, mo), callado=True,
                         ayuda=tr("Atiendes a los clientes de uno en uno: buscas lo que piden, lo cobras y das el cambio, y entre medias repones. Cobras un sueldo, más un extra por clientes contentos y caja cuadrada. Cuenta como jornada para el contrato fijo. Una jornada al día.")),
                  Opcion(tr("Jornada rápida de {nombre}: ocho horas de una vez, unos {euros} euros").format(nombre=nombre, euros=int(_n(mo, "sueldo", 85) * p.mult_trabajo("jornada"))),
                         lambda: dependiente.jornada_rapida(p, l, mo), callado=True, ayuda=tr("La jornada de siempre, sin jugarla: pasan las horas y cobras."))]
    c = clase_de(p, l)
    if c is not None and l.id not in j.propiedades:
        if es_tomado(p, l):
            extra.insert(0, Opcion(lambda: tr("Tu local: ") + (tr("te paga tributo") if (estado(p, l) or {}).get("modo") == "tributo" else tr("lo llevas tú")), lambda: menu_local(p, l),
                                   ayuda=tr("Lo has tomado. Aquí lo diriges, lo llevas en persona, lo defiendes y lo usas de tapadera.")))
        elif regalado_a(p, l):                                   # se lo regalaste para su sueño: es suyo, no se toca (foro 1047)
            from . import recuperar_regalo                       # importa este módulo en su cabecera
            if l.tipo != "negocio":                              # un negocio ya lo dice su menú (menus_lugar._negocio)
                extra.append(Opcion(tr("Este local es de {n}: se lo regalaste para su sueño").format(n=regalado_a(p, l)),
                                    ayuda=tr("Lo lleva a su manera y lo que da es suyo. No está en venta ni se le puede quitar a la fuerza.")))
                extra += recuperar_regalo.opciones_local(p, l)
        elif p.en_servidor:
            extra.append(Opcion(tr("Quedarte con el local: no se puede en un servidor"), lambda: p.app.decir(motivo_no(p, l), True), ayuda=motivo_no(p, l)))
        else:
            bid = barrio_de(p, l)
            if bid and bid in j.territorios:
                extra.append(Opcion(tr("El barrio es de tu banda: quedarte con el local"), lambda: (_a_la_calle(p), tomar(p, l, "conquista")), callado=True,
                                    ayuda=tr("Su dueño no puede negarse. Baja tu prestigio y sube el interés de la policía, te guardará rencor, y si pierdes el barrio, pierdes el local.")))
            if sin_dueno(p, l):
                extra.append(Opcion(tr("Está sin dueño: quedártelo"), lambda: (_a_la_calle(p), tomar(p, l, "sin_dueno")), callado=True,
                                    ayuda=tr("Nadie lo reclama: es tuyo sin rencores ni represalias.")))
            extra.append(Opcion(tr("Presionar al dueño para quedarte con el local"), lambda: menu_presionar(p, l),
                                ayuda=tr("Amenazarle, comprar sus deudas o averiguar algo para chantajearle. Si sale bien, es tuyo sin pagar lo que vale.")))
    if not extra:
        return
    fuente = menu._fuente

    def ops():
        lista = list(fuente() if callable(fuente) else fuente)
        textos = {o.texto for o in lista}
        nuevas = [o for o in extra if o.texto not in textos]
        pos = len(lista) - 1 if lista and lista[-1].texto.startswith(SALIDAS) else len(lista)
        return lista[:pos] + nuevas + lista[pos:]
    menu._fuente = ops
    menu.refrescar(False)


def opciones_negocio(p, l, refrescar):
    """En un negocio comprado que se puede llevar en persona: llevarlo tú hoy, el género y qué vendes; si es un
    concesionario, su exposición."""
    if not p.en_servidor and (clase_de(p, l) or {}).get("concesionario"):
        return [Opcion(tr("La exposición: comprar coches, traer robados, el margen y atender"), lambda: menu_concesionario(p, l),
                       ayuda=tr("Todo lo del concesionario, y atenderlo en persona."))]
    if p.en_servidor or clase_de(p, l) is None or mostrador_local(p, l) is None:
        return []
    from . import talleres
    if (clase_de(p, l) or {}).get("id") == "taller" and talleres.activo(p):     # un taller comprado (issue 72, menus_taller.py)
        from . import menus_taller
        return menus_taller.opciones_pie(p, l, con_vehiculo=True)
    return [Opcion(tr("Llevarlo hoy en persona, detrás del mostrador"), lambda: en_persona(p, l), callado=True,
                   ayuda=tr("Atiendes tú, como un dependiente, y el dinero es tuyo: lo vendido menos el género, y un extra sobre lo que da. Sube su nombre. Una vez al día.")),
            Opcion(lambda: tr("Encargar género: {euros} euros").format(euros=coste_genero(p, l, estado_comprado(p, l))), lambda: (encargar_genero(p, l), refrescar()), callado=True,
                   ayuda=tr("Llena los estantes. Sin género no hay qué vender.")),
            Opcion(tr("Elegir qué vendes"), lambda: menu_vendes(p, l), ayuda=tr("Las secciones que tiene abiertas tu negocio."))]


def aviso_barrio(p, bid):
    """Al ganar un barrio: qué locales hay en él que puedes quedarte."""
    if p.en_servidor:
        return
    nombres = [l.nombre for l in p.lugares.values() if clase_de(p, l) is not None and l.id not in p.j.propiedades and not es_tomado(p, l) and barrio_de(p, l) == bid]
    if nombres:
        p.decir(tr("En el barrio hay locales que ahora puedes quedarte: {lista}. Ve a ellos y elige en su menú.").format(lista=", ".join(nombres[:6])))


def propiedades_txt(p):
    """Una línea por local tomado, para el móvil."""
    return [tr("{local}: tomado, {modo}, {euros} euros al día").format(local=p.nombre_lugar(l), modo=tr("te paga tributo") if e["modo"] == "tributo" else tr("lo llevas tú"),
                                                                       euros=ingreso(p, l, e)) for l, e in tomados(p)]


def exposicion_de(p, c):
    return estado(p, c) if es_tomado(p, c) else estado_comprado(p, c)


def recibir_restaurado(p, c, co, encargado):
    """Mete en la exposición de c un coche restaurado en tu taller, sin cobrar nada; con encargado, a su cargo. False si no cabe
    o si el encargado no puede venderlo (dicho, con su sonido)."""
    e = exposicion_de(p, c)
    if encargado and not (encargado_vende(p) and encargado_puede_vender(p, c, e)):
        p.app.son("error")
        p.decir(AJC.frase("frases_encargado_no_puede", local=c.nombre) + " " + tr("El coche sigue en el taller."), True)
        return False
    coches = e.setdefault("coches", [])
    if len(coches) >= AJC.entero("exposicion_max"):
        p.app.son("error")
        p.decir(tr("La exposición de {c} está llena.").format(c=c.nombre), True)
        return False
    co["restaurado"] = True
    co["venta_encargado"] = bool(encargado)
    coches.append(co)
    return True
