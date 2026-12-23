"""El antiguo dueño de un local que le quitaste (1.8.3, lo que pidieron en el foro). Opcional: Opciones, La calle, «El
antiguo dueño de tus locales tomados», con su subopción (cuánto denuncia).

Al tomar un local (locales.py) su dueño te guarda rencor y, con los días, puede denunciarte, pedir ayuda a una banda o
intentar recuperarlo. Esto te deja tenerlo a raya: en el menú del local tomado y desde el móvil (Propiedades y Tus
negocios, en cada local tomado), «El antiguo dueño»:

- Hacerle una visita para dejarle las cosas claras: según su carácter y tu fama, el rencor baja o sube, y puede
  denunciarte. Una vez al día.
- Pagarle por su silencio: unos días sin denuncias y menos rencor.
- Darle un susto: entrar en su casa y llevarte algo de valor. Si es de los que se asustan, se le quitan las ganas; si
  es orgulloso, lo enciende más. Y te puede pillar la policía.
- Ofrecerle trabajo (de encargado, si lo llevas tú) o una parte del negocio (que lo lleve él y te pague tributo): si
  acepta, el rencor baja mucho.
- Ir a por los pandilleros que ha contratado: una misión corta en el sitio donde se reúnen. Si ganas, se acaba la
  amenaza y el rencor baja.

Su carácter (cobarde, orgulloso, rencoroso o práctico) se descubre en la primera visita. Nada de esto en un servidor.
Los números, las frases y los caracteres están en data/datos/foro_banda.json (antiguo_dueno y caracteres_dueno).
"""
from . import contenido
from .i18n import tr
import random

from .ajustes import Ajustes

AJ = Ajustes("antiguo_dueno", {
    "fama_amenaza": 30, "azar_amenaza": 10, "silencio_pct": 8, "silencio_rencor": 35, "silencio_dias": 7, "susto_horas": 2, "susto_policia": 25,
    "susto_botin_min": 80, "susto_botin_max": 400, "susto_delito": 2, "trabajo_rencor": 45, "parte_rencor": 30, "rechazo_rencor": 8,
    "pandilleros_rencor": 50, "pandilleros_n": 3, "pandilleros_salud": 70, "pandilleros_rencor_baja": 40, "multa_pct": 6, "visita_horas": 1,
    "denuncia_pocas_pct": 40, "denuncia_muchas_pct": 170,
}, {
    "frases_visita_baja": [tr("Le haces una visita a {dueno}. Escucha sin levantar la vista y, al final, asiente: no va a dar problemas."),
                           tr("{dueno} te abre la puerta, te oye y traga saliva. Ha entendido el mensaje.")],
    "frases_visita_sube": [tr("{dueno} te aguanta la mirada: «A mí no me asusta nadie». Le has picado el orgullo."),
                           tr("La visita sale al revés: {dueno} te echa de su casa y jura que esto no se queda así.")],
    "frases_denuncia": [tr("{dueno} ha ido a la policía a contar tu visita: {euros} euros de multa, y queda en tu ficha."),
                        tr("Al día siguiente te llega una citación: {dueno} te ha denunciado por amenazas. {euros} euros de multa.")],
    "frases_silencio": [tr("Le das a {dueno} un sobre con {euros} euros. Lo coge sin contarlo. Durante unos días no dirá nada."),
                        tr("{dueno} se guarda los {euros} euros y te da la mano. Mientras le dure, no abrirá la boca.")],
    "frases_susto": [tr("Entras de noche en casa de {dueno} y te llevas {euros} euros de un cajón. Cuando lo descubra, sabrá que puedes entrar cuando quieras."),
                     tr("Le dejas la casa revuelta a {dueno} y te llevas {euros} euros. El mensaje está claro.")],
    "frases_susto_pillado": [tr("Un vecino te ve salir de casa de {dueno} y llama a la policía."), tr("Salta la alarma en casa de {dueno}: la policía viene para aquí.")],
    "frases_trabajo_si": [tr("{dueno} se lo piensa y acepta: llevará {local} de encargado para ti. Al menos sigue en su sitio."),
                          tr("«Mejor esto que nada», dice {dueno}. Desde hoy es tu encargado en {local}.")],
    "frases_parte_si": [tr("{dueno} acepta volver a llevar {local} y pagarte tu parte. Se le ve más tranquilo."),
                        tr("Trato hecho: {dueno} vuelve detrás de su mostrador y tú cobras tu parte cada noche.")],
    "frases_rechaza": [tr("{dueno} no quiere nada tuyo: «Antes cierro que trabajar para ti»."), tr("{dueno} se ríe en tu cara. No hay trato.")],
    "frases_pandilleros": [tr("Te enteras de dónde se reúnen los que ha contratado {dueno}: en {lugar}. Ve allí y que no quede ninguno."),
                           tr("Los matones de {dueno} paran en {lugar}. Si vas tú primero, se acabó el problema.")],
    "frases_pandilleros_fin": [tr("Los matones de {dueno} no volverán. A {dueno} se le han acabado las ideas."),
                               tr("Sin su gente, {dueno} ya no tiene con qué recuperar {local}.")],
}, cero=("fama_amenaza", "azar_amenaza", "silencio_rencor", "silencio_dias", "susto_policia", "susto_delito", "trabajo_rencor", "parte_rencor", "rechazo_rencor",
         "pandilleros_rencor", "pandilleros_rencor_baja", "multa_pct", "visita_horas", "susto_horas"))

# amenaza: cuánto cambia el rencor con una visita (negativo, baja); denuncia: probabilidad por ciento de que te denuncie tras
# una visita o un susto; susto: cuánto cambia el rencor con un susto; dinero: cuánto pide por su silencio; acepta: probabilidad
# por ciento de aceptar trabajo o una parte.
_CARACTERES_SERIE = [
    {"id": "cobarde", "nombre": tr("cobarde"), "amenaza": -35, "susto": -45, "denuncia": 6, "dinero": 0.8, "acepta": 70},
    {"id": "orgulloso", "nombre": tr("orgulloso"), "amenaza": 15, "susto": 20, "denuncia": 30, "dinero": 1.6, "acepta": 25},
    {"id": "rencoroso", "nombre": tr("rencoroso"), "amenaza": 5, "susto": -10, "denuncia": 20, "dinero": 1.2, "acepta": 20},
    {"id": "practico", "nombre": tr("práctico"), "amenaza": -15, "susto": -20, "denuncia": 10, "dinero": 0.7, "acepta": 85},
]
CARACTERES = []


def configurar(datos):
    CARACTERES.clear()
    for d in datos.get("caracteres_dueno") or []:
        if not isinstance(d, dict) or not d.get("id") or not d.get("nombre"):
            continue
        c = {"id": str(d["id"]), "nombre": str(d["nombre"])}
        for k, serie in (("amenaza", 0), ("susto", 0), ("denuncia", 10), ("dinero", 1.0), ("acepta", 50)):
            try:
                c[k] = float(d.get(k, serie))
            except (TypeError, ValueError):
                c[k] = float(serie)
        CARACTERES.append(c)
    if not CARACTERES:
        CARACTERES.extend(dict(x) for x in _CARACTERES_SERIE)


configurar({})


def activo(p):
    return bool(p.cfg["antiguo_dueno"]) and contenido.permite(p, "antiguo_dueno")


def caracter(p, l, e):
    ident = e.get("caracter")
    c = next((x for x in CARACTERES if x["id"] == ident), None)
    if c is None:
        c = random.Random(f"{getattr(p.j, 'semilla', 0)}-caracter-{l.id}").choice(CARACTERES)
        e["caracter"] = c["id"]
    return c


def _denuncia_factor(p):
    v = p.cfg["antiguo_dueno_denuncias"]
    return 0.0 if v == "nunca" else AJ("denuncia_pocas_pct") / 100.0 if v == "pocas" else AJ("denuncia_muchas_pct") / 100.0 if v == "muchas" else 1.0


def _kw(l, e, **kw):
    return dict(kw, dueno=e.get("dueno", tr("el dueño")), local=l.nombre)


def _quizas_denuncia(p, l, e, rng):
    c = caracter(p, l, e)
    if int(e.get("callado", 0) or 0) >= p.dia:
        return ""
    if rng.random() * 100 >= c["denuncia"] * _denuncia_factor(p):
        return ""
    from . import locales
    multa = min(p.j.dinero, int(locales.valor(p, l) * AJ("multa_pct") / 100.0))
    p.j.dinero -= multa
    p.son("multa", cat="interfaz")
    if hasattr(p, "hon_antecedente"):
        p.hon_antecedente(1, tr("amenazas a un comerciante"))
    return AJ.frase("frases_denuncia", rng, **_kw(l, e, euros=multa))


def _rencor(e, d):
    e["rencor"] = max(0.0, min(100.0, float(e.get("rencor", 0)) + d))


def hoy(e, que, p):
    return (e.get("hecho_dueno") or {}).get(que) == p.dia


def apuntar(e, que, p):
    e.setdefault("hecho_dueno", {})[que] = p.dia


def visitar(p, l, rng=random):
    from . import locales
    e = locales.estado(p, l)
    if not e or hoy(e, "visita", p):
        return tr("Hoy ya le has hecho una visita.")
    apuntar(e, "visita", p)
    c = caracter(p, l, e)
    nuevo = not e.get("caracter_visto")
    e["caracter_visto"] = True
    fama = AJ("fama_amenaza") * min(1.0, max(0.0, float(p.j.reputacion or 0)) / 100.0)
    d = c["amenaza"] - fama + rng.uniform(-AJ("azar_amenaza"), AJ("azar_amenaza"))
    _rencor(e, d)
    p.pasar_horas(AJ("visita_horas"))
    p.son("dueno_visita", cat="interfaz")
    partes = [AJ.frase("frases_visita_baja" if d < 0 else "frases_visita_sube", rng, **_kw(l, e))]
    if nuevo:
        partes.append(tr("Ya sabes de qué pasta es: {c}.").format(c=c["nombre"]))
    t = _quizas_denuncia(p, l, e, rng)
    if t:
        partes.append(t)
    return " ".join(partes)


def precio_silencio(p, l, e):
    from . import locales
    return max(50, int(locales.valor(p, l) * AJ("silencio_pct") / 100.0 * caracter(p, l, e)["dinero"]))


def silencio(p, l):
    from . import locales
    e = locales.estado(p, l)
    if not e:
        return ""
    euros = precio_silencio(p, l, e)
    if not p.pagar(euros):
        return ""
    _rencor(e, -AJ("silencio_rencor"))
    e["callado"] = p.dia + AJ.entero("silencio_dias")
    p.son("dinero", cat="interfaz")
    return AJ.frase("frases_silencio", **_kw(l, e, euros=euros))


def susto(p, l, rng=random):
    from . import locales
    e = locales.estado(p, l)
    if not e or hoy(e, "susto", p):
        return tr("Hoy ya le has dado un susto.")
    apuntar(e, "susto", p)
    c = caracter(p, l, e)
    p.pasar_horas(AJ("susto_horas"))
    if rng.random() * 100 < AJ("susto_policia"):
        p.son("sirena", cat="interfaz", vol=0.5)
        texto = AJ.frase("frases_susto_pillado", rng, **_kw(l, e))
        if AJ("susto_delito") and l.mapa == p.mundo.id:
            p.delito(AJ("susto_delito"), tr("allanamiento de morada"), siempre=True)
        elif hasattr(p, "hon_antecedente"):
            p.hon_antecedente(1, tr("allanamiento de morada"))
        _rencor(e, abs(c["susto"]) / 2.0)
        return texto
    euros = int(rng.uniform(*sorted((AJ("susto_botin_min"), AJ("susto_botin_max")))))
    p.j.dinero += euros
    p.hon_negro(euros)
    _rencor(e, c["susto"])
    p.son("dueno_visita", cat="interfaz", vol=0.6)
    partes = [AJ.frase("frases_susto", rng, **_kw(l, e, euros=euros))]
    t = _quizas_denuncia(p, l, e, rng)
    if t:
        partes.append(t)
    return " ".join(partes)


def ofrecer(p, l, que, rng=random):
    """que: «trabajo» (de encargado, si lo llevas tú) o «parte» (que lo lleve él y te pague tributo)."""
    from . import locales
    e = locales.estado(p, l)
    if not e or hoy(e, "oferta_dueno", p):
        return tr("Hoy ya se lo has propuesto.")
    apuntar(e, "oferta_dueno", p)
    c = caracter(p, l, e)
    prob = c["acepta"] * (1.0 - float(e.get("rencor", 0)) / 200.0)
    if rng.random() * 100 >= prob:
        _rencor(e, AJ("rechazo_rencor"))
        p.son("rechazo", cat="interfaz")
        return AJ.frase("frases_rechaza", rng, **_kw(l, e))
    if que == "trabajo":
        e["encargado"] = True
        e["dueno_encargado"] = True
        _rencor(e, -AJ("trabajo_rencor"))
        frase = AJ.frase("frases_trabajo_si", rng, **_kw(l, e))
    else:
        e["modo"] = "tributo"
        e["visto"] = p.dia
        _rencor(e, -AJ("parte_rencor"))
        frase = AJ.frase("frases_parte_si", rng, **_kw(l, e))
    p.son("pareja", cat="interfaz", vol=0.5)
    return frase


def puede_pandilleros(e):
    return bool(e.get("amenaza")) or float(e.get("rencor", 0)) >= AJ("pandilleros_rencor")


def pandilleros(p, l, rng=random):
    """Una misión corta: ir a donde se reúnen los que ha contratado y acabar con ellos."""
    from . import locales
    e = locales.estado(p, l)
    if not e:
        return
    if p.mision or p.trabajo:
        p.app.son("error")
        return p.decir(tr("Primero acaba lo que tienes entre manos."), True)
    m = p.mapas.get(l.mapa)
    sitios = [x for x in (m.lugares.values() if m else []) if x.id != l.id and x.tipo not in ("salida", "muelle", "embarcadero", "comisaria") and "xy" not in x.d]
    if not sitios:
        sitios = [l]
    sitios.sort(key=lambda x: (x.x - l.x) ** 2 + (x.y - l.y) ** 2)
    sitio = rng.choice(sitios[:4])
    banda = (e.get("amenaza") or {}).get("banda") or tr("los matones")

    def hecho():
        ee = locales.estado(p, l)
        if ee:
            ee.pop("amenaza", None)
            _rencor(ee, -AJ("pandilleros_rencor_baja"))
            p.j.stats["pandilleros_dueno"] = p.j.stats.get("pandilleros_dueno", 0) + 1
            p.decir(AJ.frase("frases_pandilleros_fin", **_kw(l, ee)))
    enemigos = [{"n": AJ.entero("pandilleros_n"), "tipo": tr("Matón de {dueno}").format(dueno=e.get("dueno", "")), "arma": "pistola", "salud": AJ.entero("pandilleros_salud")}]
    locales._a_la_calle(p)
    p._empezar_repetible({"id": "pandilleros_dueno", "titulo": tr("Los matones de {dueno}").format(dueno=e.get("dueno", "")), "lugar": sitio.id, "contador": "pandilleros_dueno_mis",
                          "al_completar": hecho,
                          "pasos": [{"tipo": "eliminar", "lugar": sitio.id, "enemigos": enemigos, "texto": AJ.frase("frases_pandilleros", rng, **_kw(l, e, lugar=sitio.nombre, banda=banda))}],
                          "recompensa": {"dinero": 0}})


# ====================================================================== el menú
def menu(p, l):
    from .menus import Menu, Opcion
    from . import locales
    app = p.app

    def h(f, *a):
        def g():
            texto = f(p, l, *a)
            if texto:
                app.decir(texto, True)
            if mm in app.pila:
                mm.refrescar(False)
        return g

    def estado_txt():
        e = locales.estado(p, l) or {}
        c = caracter(p, l, e)
        partes = [locales.rencor_txt(e)]
        partes.append(tr("Es {c}").format(c=c["nombre"]) if e.get("caracter_visto") else tr("Aún no sabes de qué pasta es: lo sabrás en la primera visita"))
        if int(e.get("callado", 0) or 0) >= p.dia:
            partes.append(tr("le has pagado: no denunciará hasta el día {d}").format(d=int(e["callado"]) + 1))
        if e.get("amenaza"):
            partes.append(tr("ha llamado a {banda} para recuperarlo").format(banda=e["amenaza"].get("banda", "")))
        if e.get("dueno_encargado"):
            partes.append(tr("trabaja para ti de encargado"))
        return ". ".join(x[:1].upper() + x[1:] for x in partes)

    def ops():
        e = locales.estado(p, l)
        if not e or e.get("modo") not in locales.MODOS:
            return [Opcion(tr("Ese local ya no es tuyo"), ayuda=tr("Lo has perdido o lo has cedido: ya no hay antiguo dueño al que tener a raya."))]
        lista = [Opcion(estado_txt, ayuda=tr("Cuánto rencor te guarda, de qué pasta es y lo que trama."))]
        if p.lugar_al_alcance() is not l:
            lista.append(Opcion(tr("Marcar {local} en el GPS").format(local=l.nombre), lambda: ir_con_gps(p, l), ayuda=tr("Cierra el móvil y te guía hasta allí.")))
        if float(e.get("rencor", 0)) <= 0 and not e.get("amenaza"):
            lista.append(Opcion(tr("No te guarda rencor: no hace falta hacer nada"), ayuda=tr("Con el tiempo, el rencor se le pasa solo; antes si te paga tributo.")))
            return lista
        lista += [Opcion(tr("Hacerle una visita para dejarle las cosas claras"), h(visitar), callado=True,
                         ayuda=tr("Una hora. Según su carácter y tu fama en la calle, el rencor baja o sube, y puede denunciarte. Una vez al día.")),
                  Opcion(lambda: tr("Pagarle por su silencio: {euros} euros").format(euros=precio_silencio(p, l, locales.estado(p, l) or e)), h(silencio), callado=True,
                         ayuda=tr("Baja su rencor y durante {d} días no te denuncia.").format(d=AJ.entero("silencio_dias"))),
                  Opcion(tr("Darle un susto: entrar en su casa y llevarte algo"), h(susto), callado=True,
                         ayuda=tr("Dos horas, de noche. Al cobarde se le quitan las ganas; al orgulloso lo enciende más. Te puede pillar la policía, más o menos {n} de cada 100 veces. Una vez al día.").format(n=AJ.entero("susto_policia")))]
        if e.get("modo") == "propio" and not e.get("dueno_encargado"):
            lista.append(Opcion(tr("Ofrecerle trabajo de encargado en su antiguo local"), h(ofrecer, "trabajo"), callado=True,
                                ayuda=tr("Si acepta, lleva el local cuando no estás y se le pasa buena parte del rencor. Si no, se ofende un poco. Una propuesta al día.")))
        if e.get("modo") == "propio":
            lista.append(Opcion(tr("Ofrecerle una parte: que lo lleve él y te pague tributo"), h(ofrecer, "parte"), callado=True,
                                ayuda=tr("Si acepta, vuelve a llevarlo y te paga cada noche; el rencor baja. Una propuesta al día.")))
        if puede_pandilleros(e):
            lista.append(Opcion(tr("Ir a por los pandilleros que ha contratado"), lambda: (app.cerrar(mm), pandilleros(p, l)), callado=True,
                                ayuda=tr("Una misión corta: el GPS te lleva a donde se reúnen. Si acabas con todos, se acaba la amenaza sobre el local y el rencor baja mucho.")))
        return lista
    mm = Menu(app, lambda: tr("{dueno}, el antiguo dueño de {local}").format(dueno=(locales.estado(p, l) or {}).get("dueno", ""), local=l.nombre), ops)
    app.abrir(mm)
    return mm


def opcion_local(p, l):
    """La opción para el menú del local tomado (locales.menu_local)."""
    from .menus import Opcion
    from . import locales
    if not activo(p):
        return []
    return [Opcion(lambda: tr("El antiguo dueño: {r}").format(r=locales.rencor_txt(locales.estado(p, l) or {})[:1].lower() + locales.rencor_txt(locales.estado(p, l) or {})[1:]),
                   lambda: menu(p, l), ayuda=tr("Tenerle a raya: una visita, pagarle por su silencio, un susto, ofrecerle trabajo o una parte, o ir a por los matones que ha contratado."))]


def ir_con_gps(p, l):
    """Cierra los menús, vuelve a la calle y marca el sitio en el GPS."""
    while p.app.pila and p.app.pila[-1] is not p and p in p.app.pila:
        p.app.cerrar(p.app.pila[-1])
    p.app.teclas.clear()
    p.gps_a_lugar(l)


def opciones_movil(p, ayuda):
    """Una línea por local tomado, para el móvil: Intro abre lo del antiguo dueño (si está activo)."""
    from .menus import Opcion
    from . import locales
    ops = []
    for (l, e), t in zip(locales.tomados(p), locales.propiedades_txt(p)):
        if activo(p):
            ops.append(Opcion(t + ". " + locales.rencor_txt(e), (lambda l=l: menu(p, l)),
                              ayuda=ayuda + " " + tr("Intro para marcarlo en el GPS o tener a raya a su antiguo dueño.")))
        else:
            ops.append(Opcion(t, lambda l=l: ir_con_gps(p, l), ayuda=ayuda + " " + tr("Intro lo marca en el GPS.")))
    return ops
