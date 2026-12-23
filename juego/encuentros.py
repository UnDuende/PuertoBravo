"""Quedar en persona, horarios y confianza (1.7.2): que la vida social se viva en el sitio, no solo desde el móvil.

- En persona o por teléfono. Con la opción «La vida social se vive en persona» (de serie, sí), desde el móvil se llama,
  se escribe, se queda, se manda un regalo a domicilio, que se agradece algo menos que en mano, se da dinero y se
  rompe. Lo demás (charlar en persona, una cita, un regalo en mano, un beso, un baile, la noche, un plan, pedir salir,
  prometerse, pedir perdón) se hace cara a cara: en el sitio donde está esa persona, en vuestra casa si vivís juntos,
  o mientras va contigo. Con la opción en no, todo desde el móvil, como antes.
- Quedar. Desde el móvil se queda para un plan, a una hora, en un sitio que sirve para ese plan. Media hora antes se
  avisa. Si llegas a tiempo, te espera y el plan se vive allí, en escenas; si no apareces, plantón: le sienta mal.
- Las citas se viven: proponer una cita en persona hace que se venga contigo, y el plan pasa al llegar al sitio.
- Horarios, opcional (Opciones, Ser buena persona..., Horarios): con «la gente», cada persona de tu vida social está
  en su sitio solo en sus horas, y libra un día a la semana; con «la gente y los locales», además los locales abren y
  cierran, cada uno con su horario y sus días de cierre. Lo que pide una misión o un trabajo en curso está siempre
  abierto, y tus casas y tus negocios también.
- Confianza. Cuando tu pareja se entera de que hay alguien más, la herida dura: unos días en los que lo que hagáis
  juntos acerca la mitad, y si vuelve a pasar en esos días, se acabó. Pedir perdón en persona, una vez al día, lo acorta.
  Los besos y los bailes con otra persona también pueden llegarle.
- Conocidos: a la gente de la calle con la que te has dado el número se le puede proponer quedar a tomar algo.

Los números, las frases, los horarios de los locales y las escenas de cada plan están en los datos (vida.json,
secciones encuentros y horarios_locales; adultos.json, las actividades).
"""
from . import contenido, foro_183c, llevar_conocido, recogida
from .i18n import tr
from . import presente_pausa
import math
import random

from .ajustes import Ajustes
from .menus import Dialogo, Menu, Opcion
from .suenos import negocio_propio

DIAS = ("lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo")

AJ = Ajustes("encuentros", {
    "desconfianza_dias": 10, "perdon_dias": 4, "regalo_envio": 15, "regalo_envio_pct": 60, "planton_afinidad": 8,
    "llamada_afinidad": 2, "aviso_minutos": 30, "espera_minutos": 30, "persona_abre": 10, "persona_cierra": 20, "variacion_horas": 1,
    "conocido_precio": 8, "conocido_animo": 5, "conocido_amistad": 10, "planton_dias": 3, "planton_amistad": 15,
    "hielo_ex_dias": 7,
    # si ya estás con esa persona (se viene contigo, una cita, la noche), su quedada de las próximas horas queda cumplida
    "ya_juntos_horas": 18,
    # invitaciones y llamadas (1.7.7): cada cuántos días como poco, la probabilidad de cada día, con cuánta afinidad,
    # cuántos días después de la última vez que os visteis, a qué horas puede sonar el móvil y cuántos minutos suena
    "invitacion_cada_dias": 3, "invitacion_pct": 60, "invitacion_afinidad": 35, "invitacion_dias_min": 1, "invitacion_dias_max": 5,
    "llamada_desde": 9, "llamada_hasta": 21, "llamada_minutos": 10, "invitacion_margen": 120,
    # intercambiar números con gente de la calle: la confianza que hace falta y la afinidad, como mucho, con la que empezáis
    "numero_confianza": 25, "numero_afinidad": 34,
}, {
    "frases_planton": [tr("{n} te escribe: «Te he estado esperando en {lugar}. Ya me voy.» No le ha sentado nada bien."),
                       tr("{n} se ha cansado de esperarte en {lugar}. No contesta a tus mensajes.")],
    "frases_ya_juntos": [tr("Ya estás con {n}, así que vuestra quedada queda hecha: nadie espera a nadie."),
                         tr("Como {n} ya está contigo, la quedada que teníais cuenta como cumplida.")],
    "frases_llega": [tr("{n} ya está en {lugar}, esperándote. Te saluda con un beso."), tr("Ahí está {n}, en la puerta de {lugar}. Llegas a tiempo.")],
    "frases_planton_no": [tr("{n} lee tu mensaje y tarda en contestar: «Después del plantón del otro día, mejor lo dejamos para más adelante.» Prueba dentro de {d} días."),
                          tr("«¿Otra vez? La última vez me dejaste esperando», te contesta {n}. Todavía no quiere quedar contigo: dale {d} días.")],
    "frases_aviso": [tr("Recuerda: a las {hora} has quedado con {n} en {lugar}."), tr("Dentro de un rato, a las {hora}, te espera {n} en {lugar}.")],
    "frases_no_esta": [tr("{n} no está ahora en {lugar}. {cuando}"), tr("Hoy no ves a {n} por {lugar}. {cuando}")],
    "frases_perdon_si": [tr("{n} te escucha sin interrumpir. Al final te coge la mano: «No me lo vuelvas a hacer.»"),
                         tr("Le pides perdón a {n} sin excusas. Se le escapa una media sonrisa. Algo se arregla.")],
    "frases_perdon_no": [tr("{n} te mira un momento y aparta la vista: «Hoy no, de verdad.»"), tr("«No me sirve que me lo digas», dice {n}. «Demuéstramelo.»")],
    "frases_desconfia": [tr("Todavía no se fía de ti desde que se enteró. Quedan unos {d} días."), tr("La herida sigue abierta: unos {d} días para que se le pase.")],
    "escenas_generica": [tr("Llegáis y os buscáis un buen sitio."), tr("La conversación va sola: {n} te cuenta algo de su semana y tú le cuentas algo de la tuya."),
                         tr("En algún momento os quedáis callados, y no es incómodo.")],
    "escenas_cena": [tr("Os sentáis en una mesa junto a la ventana. {n} pide sin mirar la carta: ya ha estado aquí."), tr("Entre plato y plato te cuenta lo que le gustaría hacer dentro de unos años."),
                     tr("Pedís un postre para los dos y os peleáis en broma por la última cucharada.")],
    "escenas_cine": [tr("Elegís la película en la cola, entre risas, por descarte."), tr("A mitad de la película, {n} se acerca a comentarte algo al oído."),
                     tr("Al salir, la discutís de camino a la calle: no os ha gustado lo mismo, y eso también tiene su gracia.")],
    "escenas_copas": [tr("Pedís en la barra y os vais a una esquina tranquila."), tr("La segunda ronda la paga {n}, que insiste."), tr("Os reís de alguien que canta fatal al fondo del local.")],
    "escenas_baile": [tr("La música está alta y la pista, llena."), tr("{n} baila sin vergüenza ninguna y te saca de la esquina."), tr("Salís sudando, con las orejas zumbando y sin ganas de iros.")],
    "escenas_paseo": [tr("Echáis a andar sin rumbo."), tr("{n} te enseña un rincón que no conocías."), tr("Volvéis despacio, alargando el camino.")],
    "frases_hielo_charla": [tr("{n} te mira de arriba abajo: «No tengo nada que hablar contigo.» Y se da la vuelta."), tr("«¿Ahora quieres charlar?», te suelta {n}. «Déjame en paz una temporada.»"), tr("{n} contesta con monosílabos y no deja de mirar el móvil. Todavía le duele.")],
    "frases_hielo_llamada": [tr("Llamas a {n}. Lo coge, oye tu voz y cuelga sin decir nada."), tr("El teléfono de {n} da dos tonos y salta el buzón. Te ha colgado."), tr("«No me llames», te dice {n}, y cuelga.")],
    "frases_hielo_mensaje": [tr("{n} lee tu mensaje y no contesta."), tr("«No me escribas, de momento», te responde {n}. Y nada más.")],
    "frases_hielo_gesto": [tr("{n} se aparta en seco: «Ni se te ocurra.»"), tr("«¿En serio?», dice {n}, y da un paso atrás.")],
    "frases_hielo_cita": [tr("«¿Quedar? No, gracias. Todavía no», te contesta {n}."), tr("{n} ni se lo piensa: «No voy a ir a ningún sitio contigo.»")],
    "frases_hielo_pedir": [tr("{n} se ríe sin ganas: «¿Volver? Hace nada que lo dejamos. Ni lo sueñes.»"), tr("«Dame tiempo. Mucho tiempo», te dice {n}.")],
    "frases_invitacion_llamada": [tr("Te llama {n}. Abre el móvil para contestar."), tr("Suena el móvil: es {n}. Ábrelo para contestar.")],
    "frases_invitacion_perdida": [tr("Tienes una llamada perdida de {n}. Puedes devolverla desde el móvil o contestar en Vida social."),
                                  tr("{n} te ha llamado y no lo has cogido. Desde el móvil puedes devolverle la llamada.")],
    "frases_invitacion_titulo": [tr("{n} al teléfono: «¿Te apetece este plan?»"), tr("{n} al teléfono: «Oye, ¿hacemos algo?»")],
    "frases_invitacion_no": [tr("Le dices a {n} que mejor otro día. Lo entiende."), tr("«Otro día, entonces», te dice {n}. Sin problema.")],
    "frases_cita_otro_dia": [tr("{n} te propone un plan para otro día: {plan}."), tr("«La próxima vez, {plan}», te dice {n}.")],
    "cita_accion_generica": [tr("Disfrutar del plan")],
    "cita_escenas_generica": [tr("Os acomodáis y dejáis que el plan vaya solo."), tr("Habláis sin prisa de lo primero que se os ocurre.")],
    "frases_numero_si": [tr("{n} te da su número. Ya podéis quedar desde Vida social."), tr("{n} apunta tu número y te da el suyo. Ya está en tu Vida social.")],
    "frases_numero_no": [tr("{n}: Prefiero que lo dejemos aquí."), tr("{n}: Mejor no. Pero ha sido un gusto charlar.")],
    "frases_interes_si": [tr("{n}: Me encantaría quedar contigo algún día."), tr("{n} sonríe: «¿Una cita? Me apetece. Pídeme el número.»")],
    "frases_interes_pronto": [tr("{n}: Primero conozcámonos un poco más, ¿vale?"), tr("{n}: Me caes bien, pero acabamos de conocernos.")],
    "frases_interes_no": [tr("{n}: Eres muy amable, pero no, gracias."), tr("{n}: Gracias, pero tengo pareja."), tr("{n}: No, lo siento. Sin malos rollos.")],
    "frases_conocido": [tr("{n} llega puntual. Te cuenta cosas del barrio mientras os tomáis algo."), tr("Con {n} se te pasa la hora volando. Al despedirse, te cuenta un chisme.")],
}, cero=("invitacion_pct", "invitacion_dias_min", "invitacion_margen", "hielo_ex_dias", "planton_afinidad", "variacion_horas", "regalo_envio", "conocido_precio", "planton_dias", "planton_amistad"))

# Horarios de los locales de serie: el tipo de lugar abre y cierra a esas horas, y cierra esos días. Lo que no está aquí,
# abre siempre (hospitales, comisarías, hoteles, estaciones, casas...). Una hora de cierre menor que la de apertura es de madrugada.
_HORARIOS = [
    {"tipo": "tienda", "abre": 9, "cierra": 21, "cierra_dias": ["domingo"]},
    {"tipo": "ropa", "abre": 10, "cierra": 21, "cierra_dias": ["domingo"]},
    {"tipo": "farmacia", "abre": 9, "cierra": 22, "cierra_dias": []},
    {"tipo": "comida", "abre": 12, "cierra": 24, "cierra_dias": []},
    {"tipo": "pizzeria", "abre": 12, "cierra": 24, "cierra_dias": []},
    {"tipo": "bar", "abre": 8, "cierra": 2, "cierra_dias": []},
    {"tipo": "taberna", "abre": 12, "cierra": 2, "cierra_dias": ["lunes"]},
    {"tipo": "cine", "abre": 16, "cierra": 1, "cierra_dias": []},
    {"tipo": "casino", "abre": 18, "cierra": 5, "cierra_dias": []},
    {"tipo": "club", "abre": 22, "cierra": 6, "cierra_dias": ["lunes", "martes"]},
    {"tipo": "feria", "abre": 17, "cierra": 1, "cierra_dias": []},
    {"tipo": "armeria", "abre": 10, "cierra": 20, "cierra_dias": ["domingo"]},
    {"tipo": "banco", "abre": 9, "cierra": 14, "cierra_dias": ["sábado", "domingo"]},
    {"tipo": "concesionario", "abre": 10, "cierra": 20, "cierra_dias": ["domingo"]},
    {"tipo": "taller", "abre": 8, "cierra": 20, "cierra_dias": ["domingo"]},
    {"tipo": "loteria", "abre": 9, "cierra": 21, "cierra_dias": []},
    {"tipo": "pescaderia", "abre": 7, "cierra": 14, "cierra_dias": ["domingo"]},
    {"tipo": "gimnasio", "abre": 7, "cierra": 23, "cierra_dias": []},
    {"tipo": "empenos", "abre": 10, "cierra": 20, "cierra_dias": ["domingo"]},
    {"tipo": "academia", "abre": 9, "cierra": 21, "cierra_dias": ["sábado", "domingo"]},
    {"tipo": "empleo", "abre": 9, "cierra": 14, "cierra_dias": ["sábado", "domingo"]},
    {"tipo": "nautica", "abre": 9, "cierra": 19, "cierra_dias": []},
    {"tipo": "desguace", "abre": 8, "cierra": 19, "cierra_dias": ["domingo"]},
    {"tipo": "periodico", "abre": 9, "cierra": 19, "cierra_dias": []},
    {"tipo": "ong", "abre": 9, "cierra": 19, "cierra_dias": []},
    {"tipo": "protectora", "abre": 10, "cierra": 18, "cierra_dias": []},
]
HORARIOS = {h["tipo"]: dict(h) for h in _HORARIOS}

# A qué sitios se va para cada plan de serie, si la actividad de los datos no lo dice.
_SITIOS = {"cine": ["cine"], "copas": ["bar", "taberna", "club"], "baile": ["club", "feria"], "cena": ["comida", "pizzeria", "hotel"]}


def configurar(datos):
    lista = [h for h in datos.get("horarios_locales", []) if isinstance(h, dict) and h.get("tipo")]
    HORARIOS.clear()
    for h in (lista or _HORARIOS):
        try:
            HORARIOS[str(h["tipo"])] = {"tipo": str(h["tipo"]), "abre": int(h.get("abre", 0)) % 24, "cierra": int(h.get("cierra", 24)),
                                        "cierra_dias": [str(d) for d in (h.get("cierra_dias") or []) if str(d) in DIAS]}
        except (TypeError, ValueError):
            continue


# ====================================================================== el calendario
def dia_semana(p, dia=None):
    """0 es lunes. El primer día de la partida es lunes."""
    return ((p.dia if dia is None else dia) - 1) % 7


def hoy_txt(p):
    return DIAS[dia_semana(p)]


def ahora(p):
    """Minuto absoluto de la partida."""
    return p.dia * 1440 + p.reloj


def _hora(m):
    m = int(m) % 1440
    return f"{m // 60}" + (tr(' y {v:02d}').format(v=(m % 60)) if m % 60 else "")


def modo(p):
    return p.cfg["horarios"] if p.cfg["horarios"] in ("apagado", "gente", "todo") else "apagado"


def en_persona_activo(p):
    return bool(p.cfg["vida_en_persona"])


def _en_franja(hora, abre, cierra):
    """¿Está la hora (en minutos del día) entre abre y cierra (en horas)? Un cierre menor que la apertura pasa de medianoche."""
    a, c = abre * 60, cierra * 60
    if c > 1440:
        c -= 1440
    if a == c or (a == 0 and c == 1440):
        return True
    return a <= hora < c if a < c else (hora >= a or hora < c)


# ====================================================================== los locales
def horario_local(p, l):
    """(abre, cierra, días de cierre) de este local, con su vaivén propio de una hora arriba o abajo; None si abre siempre."""
    h = HORARIOS.get(l.tipo)
    if h is None:
        return None
    rng = random.Random(f"{getattr(p.j, 'semilla', 0)}-horario-{l.id}")
    v = AJ.entero("variacion_horas")
    abre = max(0, min(23, h["abre"] + rng.randint(-v, v))) if v else h["abre"]
    cierra = h["cierra"] + (rng.randint(-v, v) if v else 0)
    extra = p.po_cierre(l) if hasattr(p, "po_cierre") else 0      # la hora de cierre que ha decidido el ayuntamiento (politica.py)
    if extra:
        fin = cierra if cierra > abre else cierra + 24
        cierra = max(abre + 1, min(abre + 23, fin + extra))
    return abre, cierra, [DIAS.index(d) for d in h["cierra_dias"]]


def local_abierto(p, l):
    """(abierto, texto) para entrar en un local ahora. Con los horarios de los locales apagados, todo abre siempre."""
    if modo(p) != "todo" or l.id in p.j.propiedades or p.mision or p.trabajo:
        return True, ""
    h = horario_local(p, l)
    if h is None:
        return True, ""
    abre, cierra, cierra_dias = h
    ds = dia_semana(p)
    madrugada = cierra < abre or cierra > 24
    # de madrugada, lo que abrió ayer sigue abierto hasta su hora
    if madrugada and p.reloj < (cierra % 24) * 60:
        if (ds - 1) % 7 not in cierra_dias:
            return True, ""
    elif ds not in cierra_dias and _en_franja(p.reloj, abre, cierra):
        return True, ""
    # cuándo abre
    for k in range(0, 8):
        d = (ds + k) % 7
        if d in cierra_dias:
            continue
        if k == 0 and p.reloj >= abre * 60:
            continue
        cuando = tr("hoy") if k == 0 else tr("mañana") if k == 1 else tr('el {v}').format(v=(tr(DIAS[d])))
        return False, tr('{nombre}. Está cerrado. Abre {cuando} a las {_hora}').format(nombre=(l.nombre), cuando=(cuando), _hora=(_hora(abre * 60))) + (tr(', y cierra los {join}').format(join=(', '.join(tr(DIAS[x]) for x in cierra_dias))) if cierra_dias else "") + "."
    return False, tr('{nombre}. Está cerrado.').format(nombre=(l.nombre))


def horario_txt(p, l):
    h = horario_local(p, l)
    if h is None:
        return tr("Abre siempre.")
    abre, cierra, cierra_dias = h
    return tr('Abre de {_hora} a {_hora2}').format(_hora=(_hora(abre * 60)), _hora2=(_hora((cierra % 24) * 60))) + (tr(', menos los {join}').format(join=(', '.join(tr(DIAS[x]) for x in cierra_dias))) if cierra_dias else tr(", todos los días")) + "."


def horario_propio(p, l):
    """(abre, cierra, días de cierre) de los sitios que llevan su propio horario aunque los horarios de los locales estén
    apagados: los museos, el cementerio, la biblioteca, las iglesias y la universidad. None si no es uno de ellos (issue 114:
    la lista de lugares decía que abrían siempre y luego estaban cerrados de noche)."""
    if l is None or p.en_servidor:
        return None
    from . import biblioteca, iglesias, museos, universidad
    m = museos.museo(l) if museos.activo(p) else None
    if m:
        return m["abre"], m["cierra"], [DIAS.index(m["descanso"])] if m["descanso"] else []
    if museos.activo(p) and museos.cementerio(l):
        return museos.CEM.entero("abre"), museos.CEM.entero("cierra"), []
    if biblioteca.es_biblioteca(p, l):
        return biblioteca.AJ.entero("abre"), biblioteca.AJ.entero("cierra"), [6] if biblioteca.AJ("cierra_domingo") else []
    ig = iglesias._POR_LUGAR.get(l.id) if iglesias.activo(p) else None
    if ig:
        return int(ig["abre"]), int(ig["cierra"]), [0, 1, 2, 3, 4, 5] if ig.get("solo_domingos") else []
    if universidad.es_universidad(p, l):
        return universidad.AJ.entero("abre"), universidad.AJ.entero("cierra"), []
    return None


def _abierto_con(p, h):
    abre, cierra, cierra_dias = h
    return dia_semana(p) not in cierra_dias and _en_franja(p.reloj, abre, cierra)


def horario_consulta(p, l):
    """El horario de un local para consultarlo desde lejos (F2 en la lista de lugares, issue 44): cuándo abre y si
    ahora está abierto. None si los horarios de los locales están apagados o el sitio abre siempre."""
    propio = horario_propio(p, l)
    if propio is not None:
        abre, cierra, cierra_dias = propio
        txt = tr('Abre de {_hora} a {_hora2}').format(_hora=_hora(abre * 60), _hora2=_hora((cierra % 24) * 60)) +             (tr(', menos los {join}').format(join=', '.join(tr(DIAS[x]) for x in cierra_dias)) if cierra_dias else tr(", todos los días")) + "."
        return txt + " " + (tr("Ahora está abierto.") if _abierto_con(p, propio) else tr("Ahora está cerrado."))
    if modo(p) != "todo" or l is None or horario_local(p, l) is None:
        return None
    if l.id in p.j.propiedades:
        return tr("Es tuyo: entras cuando quieras.")
    abierto, txt = local_abierto(p, l)
    return horario_txt(p, l) + " " + (tr("Ahora está abierto.") if abierto else tr("Ahora está cerrado."))


# ====================================================================== la gente
def base(p, pers):
    """Su sitio de cada día. Si vive contigo y su sitio de siempre queda en otra localidad que vuestra casa, se ha mudado
    del todo: su sitio pasa a ser vuestra casa, esté en la localidad que esté (foro 907, 1.8.4: «aparece en casa, pero
    dice que está en otra localidad»). En la misma localidad sigue yendo a su sitio, como siempre."""
    if pers is None:
        return None
    l = p.lug(pers.get("lugar"))
    suyo = negocio_propio(p, pers)
    if suyo is not None and (l is None or suyo.mapa == l.mapa):
        l = suyo                                                 # el negocio que le regalaste para su sueño: ahora trabaja allí (foro 1075)
    j = p.j
    if j.convive and j.convive == pers.get("id"):
        casa = p.lug(j.convive_casa)
        if casa is not None and (l is None or l.mapa != casa.mapa):
            return casa
    return l


def sin_otro_sitio(p, pers):
    """¿Su sitio de cada día es vuestra casa (vive contigo y su sitio de antes queda en otra localidad)?"""
    l = base(p, pers)
    return l is not None and p.j.convive == pers.get("id") and l.id == p.j.convive_casa


def es_su_sitio(p, pers, l):
    """¿Es `l` el sitio de cada día de esta persona? El de ahora: con el negocio que le regalaste, ese, y no su trabajo de
    antes (1.8.9, foro). Vuestra casa no cuenta: allí la convivencia tiene sus propias opciones."""
    b = base(p, pers)
    return l is not None and b is not None and l.id == b.id and not sin_otro_sitio(p, pers)


def retenida(p, pers):
    """¿Se la han llevado y sigue secuestrada (familia_peligro.py)? Entonces no está en su sitio, ni en casa, ni contigo,
    ni coge el móvil."""
    return pers is not None and p.fp_retenido("pareja", pers.get("id")) is not None


def misma_localidad(p, pers):
    """¿Está en tu localidad? Su sitio de cada día, o vuestra casa si vive contigo y está en ella."""
    if retenida(p, pers):
        return False
    l = base(p, pers)
    if l is not None and l.mapa == p.mundo.id:
        return True
    casa = p.lug(p.j.convive_casa) if p.j.convive and p.j.convive == pers.get("id") else None
    return casa is not None and casa.mapa == p.mundo.id and p.pareja_en_casa()


def horario_persona(p, pers):
    """(desde, hasta, día libre) en que esta persona está en su sitio. Sale de los datos o, si no, de la semilla de la partida."""
    rng = random.Random(f"{getattr(p.j, 'semilla', 0)}-persona-{pers['id']}")
    l = base(p, pers)
    h = horario_local(p, l) if l is not None else None
    desde = int(pers.get("desde", h[0] if h else AJ.entero("persona_abre")))
    hasta = int(pers.get("hasta", min(h[1], 23) if h else AJ.entero("persona_cierra")))
    if "desde" not in pers:
        desde = max(0, min(22, desde + rng.randint(0, 2)))
    libre = DIAS.index(pers["libre"]) if pers.get("libre") in DIAS else rng.randrange(7)
    return desde, hasta, libre


def presente(p, pers):
    """¿Está ahora en su sitio? Con los horarios apagados, siempre, como antes. Secuestrada, nunca."""
    if retenida(p, pers):
        return False
    if modo(p) == "apagado":
        return True
    if quedada_en_curso(p, pers["id"]) is not None:
        return False                                             # ha salido a verte
    desde, hasta, libre = horario_persona(p, pers)
    return dia_semana(p) != libre and _en_franja(p.reloj, desde, hasta)


def donde_txt(p, pers):
    """Dónde anda ahora, dicho para la ficha."""
    if retenida(p, pers):
        return p.fp_retenido_txt()
    if p.sis.gente_conocida.al_lado(pers["id"]):
        return tr("Os habéis cruzado por la calle y está a tu lado.")
    l = base(p, pers)
    nom = p.nombre_lugar(l) if l is not None else tr("su sitio")
    if sin_otro_sitio(p, pers):                                  # se ha mudado contigo desde otra localidad (foro 907)
        return tr('Vive contigo en {nom}.').format(nom=nom) + (tr(" Ahora está en vuestra casa.") if p.pareja_en_casa()
                                                                 else tr(" Ahora ha salido a sus cosas. Puedes llamarle o proponerle quedar."))
    if modo(p) == "apagado":
        return tr('Suele estar en {nom}.').format(nom=(nom))
    desde, hasta, libre = horario_persona(p, pers)
    suele = tr('Suele estar en {nom} de {_hora} a {_hora2}, y libra los {v}.').format(nom=(nom), _hora=(_hora(desde * 60)), _hora2=(_hora((hasta % 24) * 60)), v=(tr(DIAS[libre])))
    if p.acompanante and p.acompanante.get("pid") == pers["id"]:
        return suele + tr(" Ahora va contigo.")
    if p.j.convive == pers["id"] and p.pareja_en_casa():
        return suele + tr(" Ahora está en vuestra casa.")
    if presente(p, pers):
        return suele + tr(" Ahora está allí.")
    return suele + tr(" Ahora no está allí: anda a lo suyo. Puedes llamarle o proponerle quedar.")


def cara_a_cara(p, pers):
    """¿Estáis juntos ahora mismo? En su sitio y a su hora, en vuestra casa si vivís juntos y está, mientras va contigo, o en vuestra cita.
    Sin la opción de hacer las cosas en persona, siempre sí: todo se puede hacer desde el móvil."""
    if retenida(p, pers):
        return False                                             # ni en persona ni por el móvil
    if not en_persona_activo(p):
        return True
    return juntos(p, pers)


def juntos(p, pers):
    """¿Estáis juntos de verdad, tenga o no la opción de hacer las cosas en persona? Para que lo que se narra cuadre: desde
    lejos es una transferencia o un mensaje, no un abrazo (1.8.4, issue 85)."""
    pid = pers["id"]
    if retenida(p, pers):
        return False
    if p.acompanante and p.acompanante.get("pid") == pid:
        return True
    if p.sis.gente_conocida.al_lado(pid):
        return True                                              # te la has cruzado por la calle y la tienes al lado (gente_conocida.py)
    if junto_a_su_coche(p, pers):
        return True                                              # te lleva o te recoge en su coche, y vas en él o a su lado
    aqui = p.lugar_cercano(16)
    if aqui is None:
        return False
    b = base(p, pers)
    if b is not None and aqui.id == b.id and presente(p, pers):
        return True
    j = p.j
    if j.convive == pid and aqui.id == j.convive_casa and p.pareja_en_casa():
        return True
    q = quedada_en_curso(p, pid)
    return q is not None and q.get("estado") == "juntos" and aqui.id == q["lugar"]


def coche_social(p, pid):
    """Quien te lleva (llevar_conocido.py) o pasa a buscarte (recogida.py), si es esta persona y ya ha llegado con su coche
    (o conduce el tuyo): el chófer, o None."""
    c = getattr(p, "chofer", None)
    if not c or not pid or c.get("estado") == "espera" or c.get("veh") is None or pid not in (c.get("conocido"), c.get("pareja")):
        return None
    return c


def en_su_coche(p, pers):
    """¿Vas a su lado, en el coche que conduce?"""
    c = coche_social(p, pers["id"])
    return c is not None and p.j.veh is c["veh"]


def junto_a_su_coche(p, pers):
    """¿Estáis juntos por el coche: vas en él, o estás a pie junto a él mientras te espera?"""
    c = coche_social(p, pers["id"])
    if c is None:
        return False
    v = c["veh"]
    return p.j.veh is v or (p.j.veh is None and v.dist(*p.pos()) <= llevar_conocido.AJ("metros_junto"))


def coche_txt(p, pers, que):
    """Lo que no se puede hacer en un coche, dicho por quien conduce: «gesto», «cita», «noche» u «otro»."""
    return llevar_conocido.frase("frases_coche_" + que, pers)


def lejos_txt(p, pers):
    if retenida(p, pers):
        return p.fp_no_contesta_txt()
    return (tr('Eso se hace en persona, y {nombre} no está contigo. ').format(nombre=(pers['nombre'])) + donde_txt(p, pers) +
            tr(" Desde el móvil puedes llamarle, escribirle, quedar o mandarle un regalo."))


# ====================================================================== los planes
def sitios_de(act):
    return list(act.get("lugares") or _SITIOS.get(act["id"], []))


def plan_disponible(p, act):
    """¿Se puede proponer este plan? Ir al fútbol (estadio.py) solo con la opción «El estadio y el Atlético Bravo»."""
    from . import espectaculos, estadio
    if espectaculos.es_plan(act):                                # ir al teatro o a un concierto (espectaculos.py, 1.8.3)
        return espectaculos.plan_disponible(p, act)
    return not estadio.es_plan(act) or estadio.activo(p)


def planes(p):
    """Los planes de los datos (adultos.json, actividades) que se pueden proponer ahora."""
    return [a for a in p.dato_adulto("actividades") if plan_disponible(p, a)]


def precio_plan(p, act):
    """Lo que cuesta el plan para los dos. Ir al fútbol, las dos entradas de la categoría en que juega el Atlético."""
    from . import espectaculos, estadio
    if estadio.es_plan(act) and estadio.activo(p):
        return 0 if p.en_servidor else int(p.est_liga()["precio"]) * 2
    if espectaculos.es_plan(act) and espectaculos.activo(p):
        return espectaculos.precio_plan(p, act)
    return int(act.get("precio", 0) or 0)


def _trabaja(p, pers, m):
    """¿Está trabajando esta persona en ese minuto absoluto? Solo con los horarios de la gente."""
    if pers is None or modo(p) == "apagado":
        return False
    desde, hasta, libre = horario_persona(p, pers)
    return (m // 1440 - 1) % 7 != libre and _en_franja(m % 1440, desde, hasta)


def huecos_plan(p, pers, act):
    """Las horas a las que se puede quedar para este plan: [(texto, minuto absoluto)]. Para ir al fútbol, solo antes de
    un partido del Atlético en casa, en los próximos días, en la puerta del estadio un rato antes del pitido."""
    from . import espectaculos, estadio
    if espectaculos.es_plan(act) and espectaculos.activo(p):     # el teatro o un concierto: antes de una función de la cartelera
        return espectaculos.huecos_plan(p, pers, act)
    if not estadio.es_plan(act):
        return huecos(p, pers)
    from .iglesias import hora_dicha
    E = estadio.AJ
    t = ahora(p)
    lista = []
    for k, a, b, m in p.est_casa_proximos(t):
        cita = m - E.entero("cita_antes")
        if cita <= t + 15:                                       # el partido de hoy y falta poco: en la puerta en cuanto se pueda
            cita = int(math.ceil((t + 15) / 5.0)) * 5             # llegar, antes del pitido (foro: «no hay partidos» con uno hoy)
            if cita > m:
                continue
        if m // 1440 > p.dia + E.entero("plan_dias"):
            continue
        if _trabaja(p, pers, cita):
            continue
        cuando = p.est_cuando(k)
        lista.append((tr("{cuando}, {partido}: quedáis a las {hora} en la puerta").format(
            cuando=cuando[:1].upper() + cuando[1:], partido=p.est_partido_txt(k, a, b), hora=hora_dicha(cita % 1440)), cita))
    return lista


def sin_futbol_txt(p, pers):
    """Por qué no se puede quedar para ir al fútbol: el partido de hoy ya está encima, quien va contigo trabaja a esa hora,
    o cuándo es el próximo en casa (estadio.py). Antes, con el partido de hoy a punto, decía que no había partidos (1.8.4)."""
    from . import estadio
    E = estadio.AJ
    t = ahora(p)
    hoy = p.est_cita_partido()
    if hoy is not None:
        prox = next((x for x in p.est_casa_proximos(t + 1) if x[0] != hoy[0]), None)
        return E.frase("frases_cita_ya_no_da_tiempo", cuando=p.est_cuando(hoy[0]), n=pers["nombre"],
                       proximo=p.est_cuando(prox[0]) if prox else tr("la temporada que viene"))
    trabaja = next((x for x in p.est_casa_proximos(t) if x[3] // 1440 <= p.dia + E.entero("plan_dias")
                    and _trabaja(p, pers, x[3] - E.entero("cita_antes"))), None)
    if trabaja is not None:
        return E.frase("frases_cita_trabaja", cuando=p.est_cuando(trabaja[0]), n=pers["nombre"])
    return p.est_sin_partido_txt()


def sirve(lugar, act):
    """¿Se hace este plan en este lugar? Por su tipo (cine, bar...) o porque el plan nombra ese lugar concreto (un museo)."""
    tipos = sitios_de(act)
    return lugar is not None and (lugar.tipo in tipos or lugar.id in tipos)


def sitio_para(p, act, cerca_de):
    """El sitio más cercano a `cerca_de` (un lugar) que sirve para el plan, en su misma localidad; para un paseo, el propio lugar."""
    tipos = sitios_de(act)
    if not tipos or cerca_de is None:
        return cerca_de
    cand = [l for l in p.lugares.values() if sirve(l, act) and l.mapa == cerca_de.mapa and l.id != cerca_de.id] or         [l for l in p.lugares.values() if sirve(l, act) and l.mapa == cerca_de.mapa] or         [l for l in p.lugares.values() if l.id in tipos]          # un sitio concreto (un museo) que en esa localidad no hay: el de otra
    if not cand:
        return cerca_de
    return min(cand, key=lambda l: math.hypot(l.x - cerca_de.x, l.y - cerca_de.y))


def escenas(p, pers, act, gusta, solo_despedida=False):
    lista = []
    if not solo_despedida:                                       # en una cita interactiva el rato ya se ha contado al elegirlo
        lista = AJ.lista("escenas_" + act["id"]) if ("escenas_" + act["id"]) in AJ.l else AJ.lista("escenas_generica")
    lineas = [(tr("Narrador"), t.replace("{n}", pers["nombre"])) for t in lista]
    lineas.append((tr("Narrador"), (tr("Lo pasáis en grande: es justo lo que le gusta a ") + pers["nombre"] + "." if gusta
                                else tr("Pasáis un rato agradable, aunque no es su plan favorito.")) + tr(' Ahora {afinidad_txt}. Son las {hora_txt}.').format(afinidad_txt=(p.afinidad_txt(p.relacion(pers['id']))), hora_txt=(p.hora_txt()))))
    return lineas


# Las citas interactivas (opción citas_interactivas, 1.7.7): al llegar eliges cómo pasar el rato y, si el plan cuesta
# algo, si pagas tú o a medias. Hasta que no pagas no pasa nada: Escape te deja irte sin gastar ni perder el plan.
# Lo que se puede hacer en cada plan está en los datos (adultos.json, en cada actividad: cita_accion y cita_escenas);
# esto es lo de serie, por si falta.
_PLANES = {
    "cena": (tr("Pedir un plato para compartir"), [tr("Elegís un plato entre los dos y os lo traen a la mesa.")]),
    "cine": (tr("Elegir las butacas juntos"), [tr("Buscáis los dos asientos del centro hasta que empieza la película.")]),
    "baile": (tr("Salir a la pista"), [tr("Encontráis sitio en la pista y seguís el ritmo juntos.")]),
    "copas": (tr("Buscar una mesa tranquila"), [tr("Desde la mesa del fondo podéis hablar sin alzar la voz.")]),
    "paseo": (tr("Pasear sin prisa"), [tr("Os paráis un momento a escuchar el barrio.")]),
}


def plan_interactivo(act):
    """(lo que eliges hacer, lo que pasa) para la cita interactiva de este plan, con variación."""
    accion, escenas_serie = _PLANES.get(act["id"], (None, None))
    accion = str(act.get("cita_accion") or accion or AJ.frase("cita_accion_generica"))
    lista = [str(x) for x in (act.get("cita_escenas") or []) if str(x).strip()] or escenas_serie or AJ.lista("cita_escenas_generica")
    return accion, random.choice(lista) if lista else act["nombre"]


def iniciar_cita(p, pers, act, lugar=None, al_confirmar=None):
    """Empieza una cita. Con la opción de las citas interactivas quitada (lo de serie) o en un servidor, es la de siempre:
    vivir_cita. Con ella, primero eliges qué hacer y luego cómo pagáis; lo que pasa se aplica al pagar.
    Un plan que es un juego del tiempo libre (su campo «ocio», como los bolos, 1.8.0) se juega primero, contra quien
    tienes la cita, y después la cita sigue como siempre."""
    from . import estadio
    if estadio.es_plan(act) and estadio.activo(p):              # ir al fútbol: el partido de casa juntos (menus_estadio.py)
        from . import menus_estadio
        if menus_estadio.cita(p, pers, act, lugar, al_confirmar):
            return True
    from . import espectaculos
    if espectaculos.es_plan(act) and espectaculos.activo(p):     # el teatro o un concierto: la función juntos (espectaculos.py, 1.8.3)
        if espectaculos.cita(p, pers, act, lugar, al_confirmar):
            return True
    if lugar is not None:                                        # en un museo, la cita es la visita juntos (museos.py)
        from . import museos
        if museos.es_museo(p, lugar):
            from . import menus_museo
            if menus_museo.cita(p, pers, act, lugar, al_confirmar):
                return True
    if act.get("ocio"):
        from . import ocio
        extra = {"al_confirmar": al_confirmar} if al_confirmar else {}
        if ocio.cita_con_juego(p, pers, act, lugar, lambda: vivir_cita(p, pers, act, lugar, **extra)):
            return True
    if not p.cfg["citas_interactivas"] or not contenido.permite(p, "encuentros"):
        if p.cfg["citas_interactivas"]:
            p.decir(tr("En un servidor en línea las citas son las de siempre, sin elegir."))
        if al_confirmar is None:
            return vivir_cita(p, pers, act, lugar)
        return vivir_cita(p, pers, act, lugar, al_confirmar=al_confirmar)
    app = p.app
    nombre = pers["nombre"]
    precio = int(act.get("precio", 0) or 0)
    accion, escena = plan_interactivo(act)
    escena = escena.replace("{n}", nombre)
    titulo = act["nombre"] + ", " + nombre + (", " + lugar.nombre if lugar is not None else "")
    menus_abiertos = []

    def pasar_a_la_cuenta(texto):
        def f():
            for m in list(menus_abiertos):
                app.cerrar(m)
            menus_abiertos.clear()

            def terminar(importe):
                def g():
                    def confirmar():
                        app.cerrar(cuenta)
                        if al_confirmar:
                            al_confirmar()
                    vivir_cita(p, pers, dict(act, precio=importe), lugar, al_confirmar=confirmar, solo_despedida=True)
                return g
            if precio:
                mitad = (precio + 1) // 2
                ops = [Opcion(tr("Pagar la cuenta: {n} euros").format(n=precio), terminar(precio), ayuda=texto),
                       Opcion(tr("Pagar a medias: tu parte son {n} euros").format(n=mitad), terminar(mitad), ayuda=texto)]
            else:
                ops = [Opcion(tr("Terminar la cita"), terminar(0), ayuda=texto)]
            cuenta = Menu(app, texto, ops)
            app.abrir(cuenta)
        return f

    ops = [Opcion(accion, pasar_a_la_cuenta(escena), ayuda=tr("Después decides cómo pagáis. Hasta entonces, con Escape te vas sin gastar nada y el plan sigue en pie."))]
    gustos = [a["nombre"] for a in planes(p) if a["id"] in pers.get("gustos", ()) and a["id"] != act["id"]]
    if gustos:
        respuesta = AJ.frase("frases_cita_otro_dia", n=nombre, plan=random.choice(gustos).lower())
        ops.append(Opcion(tr("Preguntar qué le gustaría hacer otro día"), pasar_a_la_cuenta(respuesta),
                          ayuda=tr("Te dice uno de sus planes favoritos. Después decides cómo pagáis.")))
    llegada = Menu(app, titulo, ops, intro=tr("¿Cómo pasáis el rato?"))
    menus_abiertos.append(llegada)
    app.abrir(llegada)
    return True


def vivir_cita(p, pers, act, lugar=None, cobrar=True, al_confirmar=None, solo_despedida=False, previo=None):
    """El plan pasa de verdad: se paga, pasa el tiempo, os acerca y se cuenta en escenas. False si no se pudo pagar.
    `al_confirmar`, si lo hay, se llama justo después de pagar, antes de que pase nada (las citas interactivas).
    `previo`, lo que se dice antes, en el mismo diálogo (cómo acabó el partido, si la cita era ir al fútbol)."""
    pid = pers["id"]
    r = p.relacion(pid)
    if cobrar and act.get("precio") and not p.pagar(int(act["precio"])):
        return False
    if al_confirmar:
        al_confirmar()
    gusta = act["id"] in pers.get("gustos", [])
    r.setdefault("hoy", {})["cita"] = p.dia
    from . import vestuario
    from .necesidades import AJ as NEC
    extra, frase_ropa = vestuario.bono_cita(p, pers)             # si vas con el estilo que le gusta (vestuario.py)
    gana = (13 if gusta else 5) + extra
    if p.sucio():                                                # sin ducharte, se nota (necesidades.py)
        gana = max(1, int(gana * NEC("cita_sucio_pct") / 100.0))
        frase_ropa = (frase_ropa + " " if frase_ropa else "") + NEC.frase("frases_cita_sucio", n=pers["nombre"])
    p.sumar_afinidad(pid, gana)
    if hasattr(p, "visto_con_pareja"):
        p.visto_con_pareja(pid)                                  # una cita juntos cuenta como pasar por casa
    r["citas"] = r.get("citas", 0) + 1
    p.pasar_horas(act["horas"])
    p.cambiar_animo(8 if gusta else 3)
    p.son("cita", cat="interfaz")
    lineas = [(tr("Narrador"), x) for x in (previo or []) if x]
    lineas += [(tr("Narrador"), tr('{nombre} con {nombre2}').format(nombre=(act['nombre']), nombre2=(pers['nombre'])) + (tr(', en {nombre}').format(nombre=(lugar.nombre)) if lugar is not None else "") + ".")]
    cumplida = ya_juntos(p, pid, decir=False)                    # la quedada que teníais para más tarde ya está hecha
    if cumplida:
        lineas.append((tr("Narrador"), cumplida))
    if frase_ropa:
        lineas.append((tr("Narrador"), frase_ropa))
    lleva = p.sis.joyas.en_cita(pid, pers)                       # lleva lo que le regalaste (joyas_puestas.py)
    if lleva:
        lineas.append((tr("Narrador"), lleva))
    p.app.abrir(Dialogo(p.app, lineas + escenas(p, pers, act, gusta, solo_despedida),
                        lambda: p.sis.fin_cita.al_acabar(pers, lugar, gusta or extra > 0)))      # seguir juntos, acompañarla o despediros (fin_cita.py)
    p.celos(pid)
    return True


# ====================================================================== quedar
def quedadas(p):
    q = getattr(p.j, "quedadas", None)
    if not isinstance(q, list):
        q = p.j.quedadas = []
    return q


def quedada_en_curso(p, pid):
    """La quedada con esta persona que está ahora en marcha (ya es la hora o estáis juntos), o None."""
    t = ahora(p)
    for q in quedadas(p):
        if q["con"] == pid and (q.get("estado") == "juntos" or q["min"] - AJ.entero("espera_minutos") <= t <= q["min"] + AJ.entero("espera_minutos")):
            return q
    return None


def huecos(p, pers=None):
    """Las horas a las que se puede quedar, desde ahora: [(texto, minuto absoluto)]. Si tiene horario, fuera de sus horas de trabajo."""
    t = ahora(p)
    hoy = p.dia * 1440
    cand = [(tr("Dentro de una hora"), (t // 60 + 2) * 60)]
    for base, nombre in ((hoy, tr("Hoy")), (hoy + 1440, tr("Mañana"))):
        for h in (13, 18, 21):
            m = base + h * 60
            if m > t + 45:
                cand.append((tr('{nombre} a las {h}').format(nombre=(nombre), h=(h)), m))
    vistos, lista = set(), []
    for txt, m in cand:
        if m in vistos:
            continue
        vistos.add(m)
        if _trabaja(p, pers, m):
            continue                                             # a esa hora está trabajando
        if txt == tr("Dentro de una hora"):
            txt = tr('Dentro de un rato, a las {_hora}').format(_hora=(_hora(m)))
        lista.append((txt, m))
    return lista


# ====================================================================== invitaciones y llamadas (1.7.7)
# Alguien de tu vida social te propone un plan: un día de cada pocos, con algo de azar, si os lleváis bien y hace poco
# que no os veis. La invitación queda pendiente hasta que contestas (en el móvil, al sonar o devolviendo la llamada, o en
# Vida social) o hasta que pasa la hora; no apunta ninguna quedada hasta que dices que sí. El móvil solo suena cuando no
# molesta: nunca en una misión, un trabajo, un combate, una persecución, en el pabellón de los combates, de noche o con
# un menú abierto, ni en un servidor en línea (allí no hay invitaciones). Los números y las frases, en vida.json.
def invitacion_valida(p, r):
    """La invitación pendiente de esta relación, si sigue en pie; si caducó o venía mal (partida antigua), la quita."""
    plan = r.get("invitacion")
    if plan is None:
        return None
    if (not isinstance(plan, dict) or not isinstance(plan.get("min"), (int, float)) or plan["min"] <= ahora(p)
            or r.get("estado") == "ex" or not plan.get("act") or p.lug(plan.get("lugar")) is None
            or not any(a["id"] == plan["act"] for a in planes(p))):     # un plan que ya no se puede hacer (el fútbol, con su opción apagada)
        r.pop("invitacion", None)
        return None
    return plan


def invitacion_diaria(p, rng=random):
    """Cada día, a lo mejor, alguien te invita a salir. Solo una invitación a la vez y ninguna si ya has quedado."""
    if not contenido.permite(p, "encuentros") or not p.vida_sentimental():
        return None
    relaciones = p.j.relaciones
    pendientes = [r for r in relaciones.values() if invitacion_valida(p, r)]
    if pendientes or quedadas(p):
        return None
    cada = AJ.entero("invitacion_cada_dias")
    if any(p.dia - _dia_invitacion(r) < cada for r in relaciones.values()):
        return None
    if rng.random() * 100 >= AJ("invitacion_pct"):
        return None
    cand = list(relaciones.items())
    rng.shuffle(cand)
    cand.sort(key=lambda par: _dia_invitacion(par[1]))         # a quien hace más que no te invita, antes
    for pid, r in cand:
        if (pid in p.j.ocultos_social or r.get("estado") == "ex" or dias_de_planton(p, r) or p.hielo_ex(r)
                or r.get("afinidad", 0) < AJ.entero("invitacion_afinidad") or not sale_en_vida_social(p, pid)):
            continue
        try:
            dias = p.dia - int(r.get("ultimo", p.dia))
        except (TypeError, ValueError):
            continue
        if not AJ.entero("invitacion_dias_min") <= dias <= AJ.entero("invitacion_dias_max"):
            continue
        plan = plan_para_invitar(p, pid, rng)
        if plan is None:
            continue
        r["invitacion"] = plan
        r["dia_invitacion"], r["ultimo_plan_propuesto"] = p.dia, plan["act"]
        return pid
    return None


def plan_para_invitar(p, pid, rng=random, vale=lambda act: True):
    """El plan que te propone esta persona, de los que le gustan, con hora y sitio: {"act", "min", "lugar"}, o None si hoy no
    hay ninguno. `vale` deja fuera los planes que no convienen a quien pregunta (vida_en_casa.py)."""
    t = ahora(p)
    primero = max(t, p.dia * 1440 + AJ.entero("llamada_desde") * 60) + AJ.entero("invitacion_margen")
    ultimo = (p.dia + 1) * 1440 + AJ.entero("llamada_hasta") * 60
    pers = p.persona_social(pid)
    sitio_base = base(p, pers) if pers and not retenida(p, pers) else None      # secuestrada no te invita a nada
    if sitio_base is None:
        return None
    suyos = [a for a in planes(p) if a["id"] in pers.get("gustos", ()) and vale(a)]
    libres = [m for _, m in huecos(p, pers) if primero <= m <= ultimo]
    if not suyos or not libres:
        return None
    otros = [a for a in suyos if a["id"] != p.relacion(pid).get("ultimo_plan_propuesto")] or suyos
    act = rng.choice(otros)
    from . import estadio
    if estadio.es_plan(act):                                     # el fútbol, solo a la hora de un partido en casa (estadio.py)
        futbol = [m for _, m in huecos_plan(p, pers, act) if primero <= m <= ultimo]
        if futbol:
            libres = futbol
        else:
            resto = [a for a in suyos if not estadio.es_plan(a)]
            if not resto:
                return None
            act = rng.choice(resto)
    sitio = sitio_para(p, act, sitio_base)
    return None if sitio is None else {"act": act["id"], "min": int(rng.choice(libres)), "lugar": sitio.id}


def sale_en_vida_social(p, pid):
    """¿Sale esta persona en tu Vida social? Con la opción En Vida social, solo quien me atrae, solo quien te atrae según
    Me atraen: a quien no, ni se le ve ni te llama ni te invita, aunque ya os conocierais (lo pidieron en el foro). Con no,
    que es lo de serie, sale todo el mundo y quien no te atrae es una amistad. Tu pareja y quien vive contigo, siempre."""
    if not p.cfg["social_solo_atrae"] or pid in (p.j.pareja, getattr(p.j, "convive", "")):
        return True
    pers = p.persona_social(pid)
    g = (pers or {}).get("genero")
    return g not in ("h", "m") or p.me_atrae(g)


def _dia_invitacion(r):
    """El día de la última invitación de esta persona; una partida de antes de la 1.7.7 no lo tiene: hace mucho."""
    try:
        return int(r.get("dia_invitacion", -999))
    except (TypeError, ValueError):
        return -999


def llamada_social(p):
    """(persona, invitación) de la invitación que se puede contestar ahora, o None."""
    if not contenido.permite(p, "encuentros") or not p.vida_sentimental():
        return None
    for pid, r in p.j.relaciones.items():
        if pid in p.j.ocultos_social or not sale_en_vida_social(p, pid):
            continue
        plan = invitacion_valida(p, r)
        if plan is None:
            continue
        pers = p.persona_social(pid)
        if pers is not None:
            return pers, plan
    return None


def puede_sonar(p):
    """¿Puede sonar ahora el móvil sin estorbar? Como los demás avisos que no deben interrumpir."""
    if p.en_servidor or p.mision or getattr(p, "trabajo", None) or p.j.estrellas or presente_pausa.pausado(p):
        return False                                             # en otra época no te llama la gente de hoy (foro 965)
    if getattr(p.mundo, "tipo", "") == "recinto":               # el pabellón de los combates
        return False
    if not AJ.entero("llamada_desde") * 60 <= p.reloj < AJ.entero("llamada_hasta") * 60:
        return False                                             # de noche, ni mientras duermes
    if p.estado_musica() == "tension":                          # un combate cerca
        return False
    pila = getattr(p.app, "pila", None)
    return not pila or pila[-1] is p                             # nada de interrumpir un menú ni una escena


def avisar_llamada(p):
    """Cada minuto del juego: si hay una invitación sin contestar, el móvil suena una vez; si no lo coges, llamada perdida."""
    if not p.j.relaciones or not puede_sonar(p):
        return
    llamada = llamada_social(p)
    if not llamada:
        return
    pers, plan = llamada
    if (p.acompanante and p.acompanante.get("pid") == pers["id"]) or quedada_en_curso(p, pers["id"]) is not None:
        return
    t = ahora(p)
    if "suena_hasta" not in plan:
        plan["suena_hasta"] = t + AJ.entero("llamada_minutos")
        p.son("movil", cat="interfaz", vol=0.6)
        p.decir(AJ.frase("frases_invitacion_llamada", n=pers["nombre"]))
    elif t >= plan["suena_hasta"] and not plan.get("perdida"):
        plan["perdida"] = True
        p.decir(AJ.frase("frases_invitacion_perdida", n=pers["nombre"]))


def texto_invitacion(p, plan):
    """El plan dicho en una frase: qué, dónde y cuándo. Vacío si ya no vale."""
    if not isinstance(plan, dict):
        return ""
    act = next((a for a in p.dato_adulto("actividades") if a["id"] == plan.get("act")), None)
    sitio = p.lug(plan.get("lugar"))
    if not act or sitio is None:
        return ""
    cuando = tr("Hoy") if plan["min"] // 1440 == p.dia else tr("Mañana")
    return tr("{plan}, en {sitio}. {cuando} a las {hora}.").format(plan=act["nombre"], sitio=p.nombre_lugar(sitio), cuando=cuando, hora=_hora(plan["min"]))


def atender_invitacion(p, pers, llamada=False):
    """Contestar a una invitación: al teléfono (llamada) o desde Vida social. Escape la deja pendiente."""
    if p.en_servidor:
        p.decir(tr("En un servidor en línea no hay invitaciones."), True)
        return
    r = p.relacion(pers["id"])
    plan = invitacion_valida(p, r)
    detalle = texto_invitacion(p, plan) if plan else ""
    if not detalle:
        p.decir(tr("Ese plan ya no está disponible."), True)
        return
    if llamada:
        plan["suena_hasta"] = min(plan.get("suena_hasta", ahora(p)), ahora(p))
        plan["perdida"] = True                                   # ya la has cogido: no hay llamada perdida
        p.son("murmullo", cat="interfaz", vol=0.25)               # la voz al otro lado
        titulo = AJ.frase("frases_invitacion_titulo", n=pers["nombre"])
    else:
        titulo = tr("Invitación de {n}").format(n=pers["nombre"])
    titulo += " " + detalle + p.sis.vida_en_casa.invita_txt(pers, plan)
    propone = _propone_futbol(p, plan)
    if propone:
        titulo += " " + propone

    def contestar(si):
        def f():
            p.app.cerrar(menu)
            responder_invitacion(p, pers, si)
            debajo = p.app.pila[-1] if p.app.pila else None
            if debajo is not p and hasattr(debajo, "refrescar"):
                debajo.refrescar(False)                          # el móvil o Vida social, ya sin la invitación
        return f
    menu = Menu(p.app, titulo, [Opcion(tr("Aceptar"), contestar(True), ayuda=tr("Quedáis a esa hora en ese sitio. Media hora antes te lo recuerdo; si no apareces, se lo tomará mal.")),
                                Opcion(tr("Mejor otro día"), contestar(False), ayuda=tr("Le dices que no. No pasa nada: otro día te volverá a proponer algo.")),
                                Opcion(tr("Colgar") if llamada else tr("Volver"), lambda: p.app.cerrar(menu),
                                       ayuda=tr("Sin contestar: la invitación sigue en pie hasta la hora del plan, en el móvil y en Vida social."))])
    p.app.abrir(menu)


def _propone_futbol(p, plan):
    """Lo que dice quien te invita al fútbol, con el rival de ese partido (estadio.py); vacío si el plan es otro."""
    from . import estadio
    act = next((a for a in planes(p) if a["id"] == plan.get("act")), None)
    if act is None or not estadio.es_plan(act):
        return ""
    partido = next((x for x in p.est_casa_proximos(plan["min"]) if x[3] - plan["min"] <= estadio.AJ.entero("cita_antes") + 60), None)
    if partido is None:
        return ""
    return estadio.AJ.frase("frases_cita_propone", rival=p.est_rival(partido[1], partido[2]))


def responder_invitacion(p, pers, aceptar):
    """Sí: se apunta la quedada. No: se dice y en paz, sin perder afinidad. En los dos casos la invitación se acaba."""
    r = p.relacion(pers["id"])
    plan = invitacion_valida(p, r)
    r.pop("invitacion", None)
    if plan is None:
        if aceptar:
            p.decir(tr("Ese plan ya no está disponible."), True)
        return False
    if not aceptar:
        p.decir(AJ.frase("frases_invitacion_no", n=pers["nombre"]), True)
        return False
    if any(q["con"] != pers["id"] and abs(q["min"] - plan["min"]) < 60 for q in quedadas(p)):
        p.decir(tr("A esa hora ya has quedado con otra persona."), True)
        return False
    quedar(p, pers["id"], pers["nombre"], p.lug(plan["lugar"]), plan["min"], plan["act"],
           **p.sis.vida_en_casa.quedada_mas(pers["id"], plan))   # si invita tu pareja, paga y pasa a buscarte (vida_en_casa.py)
    return True


def quedar(p, con, nombre, lugar, minuto, act_id=None, **mas):
    """Apunta una quedada. `con` es el id de la persona, o «c:» y el nombre de un conocido; `mas`, lo que se le añade (que invita y te recoge)."""
    quedadas(p)[:] = [q for q in quedadas(p) if q["con"] != con]
    quedadas(p).append({"con": con, "nombre": nombre, "lugar": lugar.id, "min": int(minuto), "act": act_id, "estado": "pendiente", "avisado": False, **mas})
    p.son("movil", cat="interfaz", vol=0.6)
    # si puede pasar a buscarte en su coche, se dice (recogida.py)
    extra = recogida.ofrecer_txt(p, quedadas(p)[-1])
    p.decir(tr('Quedáis {v} a las {_hora} en {nombre}. Media hora antes te lo recuerdo. Ve con tiempo: si no apareces, se lo tomará mal.').format(v=(tr('hoy') if minuto // 1440 == p.dia else tr('mañana') if minuto // 1440 == p.dia + 1 else tr('el {dia}').format(dia=p.fecha_txt(minuto // 1440))), _hora=(_hora(minuto)), nombre=(lugar.nombre)) + (" " + extra if extra else ""), True)


def ya_juntos(p, pid, decir=True):
    """Ya estás con esa persona antes de vuestra quedada (se viene contigo, una cita, la noche juntos): la quedada con ella de
    las próximas horas (ya_juntos_horas; con cero, cualquiera) queda cumplida, sin plantón. Las de otras personas no se
    tocan, ni la de quien viene a buscarte en su coche, que se cumple al llegar al sitio. Devuelve lo que se dice ("" si no
    había ninguna); con `decir` en False no lo dice, para que quien llama lo junte con lo suyo."""
    horas = AJ.entero("ya_juntos_horas")
    hasta = ahora(p) + horas * 60
    textos = [_cumplida(p, q) for q in list(quedadas(p))
              if q["con"] == pid and q.get("estado") == "pendiente" and not foro_183c.te_lleva(p, q) and (not horas or q["min"] <= hasta)]
    texto = " ".join(textos)
    if texto and decir:
        p.decir(texto)
    return texto


def _cumplida(p, q):
    """La quedada se da por hecha porque ya estáis juntos: se quita sin plantón y devuelve la frase que lo cuenta."""
    quedadas(p).remove(q)
    p.son("cita", cat="interfaz", vol=0.4)
    return AJ.frase("frases_ya_juntos", n=q["nombre"])


def actualizar(p, dt):
    """Cada poco: avisos, llegadas y plantones de las quedadas."""
    p._t_quedadas = getattr(p, "_t_quedadas", 0.0) - dt
    if p._t_quedadas > 0:
        return
    p._t_quedadas = 1.0
    lista = quedadas(p)
    recogida.actualizar(p)                                       # tu pareja sale a buscarte a su hora, o se da la vuelta
    foro_183c.en_camino(p)                                       # y con ella al volante, el atasco y los tiros (1.8.3)
    if not lista:
        return
    t = ahora(p)
    aqui = p.lugar_cercano(16)
    for q in list(lista):
        l = p.lug(q["lugar"])
        if l is None:
            lista.remove(q)
            continue
        if not q.get("avisado") and q["min"] - AJ.entero("aviso_minutos") <= t < q["min"]:
            q["avisado"] = True
            p.son("movil", cat="interfaz", vol=0.6)
            p.decir(AJ.frase("frases_aviso", hora=_hora(q["min"]), n=q["nombre"], lugar=p.nombre_lugar(l)))
        if q.get("estado") == "pendiente" and aqui is not None and aqui.id == l.id and q["min"] - AJ.entero("espera_minutos") <= t <= q["min"] + AJ.entero("espera_minutos"):
            q["estado"] = "juntos"
            lista.remove(q)
            recogida.al_llegar(p, q)                             # si te ha traído, aparca y bajáis juntos
            _encuentro(p, q, l)
            continue
        if (q.get("estado") == "pendiente" and t >= q["min"] - AJ.entero("espera_minutos") and p.acompanante
                and p.acompanante.get("pid") == q["con"]):
            p.decir(_cumplida(p, q))                             # llega la hora y ya va contigo: cumplida, nunca un plantón
            continue
        if q.get("estado") == "pendiente" and t > q["min"] + AJ.entero("espera_minutos") and foro_183c.te_lleva(p, q):
            foro_183c.retrasar(p, q)                             # vais juntos en su coche (o viene a por ti): nunca se cansa de esperarte
            continue
        if q.get("estado") == "pendiente" and t > q["min"] + AJ.entero("espera_minutos"):
            lista.remove(q)
            _planton(p, q, l)


def _planton(p, q, l):
    """No has ido: se acuerda. Pierde afinidad (o amistad, si es un conocido) y durante unos días no quiere volver a quedar."""
    p.son("afinidad_baja", cat="interfaz")
    if q["con"].startswith("c:"):
        c = next((x for x in p.j.conocidos if x.get("nombre") == q["con"][2:]), None)
        if c is not None:
            c["amistad"] = max(0, int(c.get("amistad", 0)) - AJ.entero("planton_amistad"))
            c["planton"] = p.dia
        p.decir(tr('{nombre} te ha esperado en {nombre2} y no has aparecido. No creo que vuelva a quedar contigo pronto.').format(nombre=(q['nombre']), nombre2=(l.nombre)))
        return
    r = p.relacion(q["con"])
    r["planton"] = p.dia
    r["plantones"] = int(r.get("plantones", 0)) + 1
    p.sumar_afinidad(q["con"], -AJ.entero("planton_afinidad"))
    p.cambiar_animo(-3)
    p.decir(AJ.frase("frases_planton", n=q["nombre"], lugar=l.nombre))


def dias_de_planton(p, ficha):
    """Los días que le quedan a alguien para volver a querer quedar contigo tras un plantón; cero si ya se le ha pasado.
    `ficha` es su relación (vida social) o su ficha de conocido."""
    dia = ficha.get("planton") if isinstance(ficha, dict) else None
    if dia is None:
        return 0
    return max(0, int(dia) + AJ.entero("planton_dias") - p.dia)


def rechaza_por_planton(p, nombre, ficha):
    """Si todavía está dolido por el plantón, lo dice y devuelve True."""
    d = dias_de_planton(p, ficha)
    if not d:
        return False
    p.app.son("rechazo", cat="interfaz")
    p.app.decir(AJ.frase("frases_planton_no", n=nombre, d=d), True)
    return True


def _encuentro(p, q, l):
    if q["con"].startswith("c:"):
        return _con_conocido(p, q, l)
    pers = p.persona_social(q["con"])
    if pers is None:
        return
    p.decir(AJ.frase("frases_llega", n=pers["nombre"], lugar=l.nombre))
    act = next((a for a in p.dato_adulto("actividades") if a["id"] == q.get("act")), None)
    if act is None or act["id"] == "paseo":
        if p.acompanante and p.acompanante.get("pid") == pers["id"]:
            return                                               # ya ibais juntos: seguís el paseo
        from . import sistemas
        sistemas.empezar_paseo(p, pers)
        return
    if p.j.estrellas:
        p.decir(tr('Con la policía detrás, {nombre} prefiere dejarlo para otro día.').format(nombre=(pers['nombre'])))
        return
    iniciar_cita(p, pers, dict(act, precio=0) if q.get("invita") else act, l)      # invita tu pareja


def _con_conocido(p, q, l):
    nombre = q["nombre"]
    c = next((x for x in p.j.conocidos if x.get("nombre") == nombre), None)
    precio = AJ.entero("conocido_precio")
    if precio and not p.pagar(precio):
        p.decir(tr('No tienes ni para invitar a {nombre}. Os tomáis un vaso de agua y poco más.').format(nombre=(nombre)))
        return
    p.pasar_horas(1)
    p.cambiar_animo(AJ.entero("conocido_animo"))
    if c is not None:
        c["amistad"] = min(100, int(c.get("amistad", 0)) + AJ.entero("conocido_amistad"))
        c["ultimo"] = p.dia
    p.son("cita", cat="interfaz", vol=0.6)
    p.decir(AJ.frase("frases_conocido", n=nombre) + " " + p.rumor())


# ====================================================================== confianza
def desconfianza(p, pid):
    """Días que le quedan a tu pareja para volver a fiarse de ti; 0 si no hay herida."""
    r = p.j.relaciones.get(pid) or {}
    return max(0, int(r.get("desconfia_hasta", 0)) - p.dia)


def herir(p, pid):
    """Se ha enterado. Si ya estaba herida, se acabó. Devuelve True si rompe."""
    r = p.relacion(pid)
    if desconfianza(p, pid) > 0:
        return True
    r["desconfia_hasta"] = p.dia + AJ.entero("desconfianza_dias")
    r["enganos"] = int(r.get("enganos", 0)) + 1
    return False


def pedir_perdon(p, pers):
    pid = pers["id"]
    r = p.relacion(pid)
    if desconfianza(p, pid) <= 0:
        p.decir(tr('No hay nada que perdonar. {nombre} no sabe a qué te refieres.').format(nombre=(pers['nombre'])), True)
        return False
    if p._hecho_hoy(r, "perdon"):
        p.decir(tr("Hoy ya se lo has pedido. Dale tiempo."), True)
        return False
    if random.random() < max(0.2, min(0.85, r["afinidad"] / 110.0)):
        r["desconfia_hasta"] = max(p.dia, int(r.get("desconfia_hasta", p.dia)) - AJ.entero("perdon_dias"))
        p.relacion(pid)["afinidad"] = min(100, r["afinidad"] + 2)
        p.son("afinidad_sube", cat="interfaz")
        p.decir(AJ.frase("frases_perdon_si", n=pers["nombre"]) + (" " + AJ.frase("frases_desconfia", d=desconfianza(p, pid)) if desconfianza(p, pid) else tr(" Te ha perdonado.")), True)
        return True
    r["afinidad"] = max(0, r["afinidad"] - 2)
    p.son("afinidad_baja", cat="interfaz")
    p.decir(AJ.frase("frases_perdon_no", n=pers["nombre"]), True)
    return False


# ====================================================================== menús
def menu_quedar(p, pers, al_terminar=None):
    """Desde el móvil: eliges el plan y la hora; el sitio, el que sirve para ese plan cerca de donde suele estar."""
    app = p.app
    pid = pers["id"]
    r = p.relacion(pid)
    if r["afinidad"] < 10 and p.j.pareja != pid:
        app.son("error")
        app.decir(tr('{nombre} apenas te conoce. Charlad primero algún día.').format(nombre=(pers['nombre'])), True)
        return
    if rechaza_por_planton(p, pers["nombre"], r):
        return
    sitio_base = base(p, pers)

    def hora(act):
        def abrir():
            sitio = sitio_para(p, act, sitio_base)
            lista = huecos_plan(p, pers, act)
            from . import estadio
            if not lista and estadio.es_plan(act):                # sin partido en casa a la vista: se dice cuándo es el próximo
                app.son("error")
                app.decir(sin_futbol_txt(p, pers), True)
                return

            def fijar(m):
                def f():
                    quedar(p, pid, pers["nombre"], sitio, m, act["id"])
                    for x in list(app.pila):
                        if x is mm or x is mh:
                            app.cerrar(x)
                    if al_terminar:
                        al_terminar()
                return f
            mh = Menu(app, tr('{nombre} con {nombre2}, en {v}: ¿a qué hora?').format(nombre=(act['nombre']), nombre2=(pers['nombre']), v=(sitio.nombre if sitio else tr('su sitio'))),
                      [Opcion(t, fijar(m), ayuda=tr("Quedáis a esa hora. Media hora antes te lo recuerdan. Si no apareces, se lo toma mal. Si ya habías quedado con esa persona, esta quedada sustituye a la otra."))
                       for t, m in lista] + [Opcion(tr("Volver"), lambda: app.cerrar(mh))] if lista else
                      [Opcion(tr('{nombre} no tiene ningún hueco libre hoy ni mañana').format(nombre=(pers['nombre'])), ayuda=tr("A esas horas está trabajando. Prueba otro día.")),
                       Opcion(tr("Volver"), lambda: app.cerrar(mh))])
            app.abrir(mh)
        return abrir
    mm = Menu(app, tr('Quedar con {nombre}: ¿para qué?').format(nombre=(pers['nombre'])),
              [Opcion(f"{a['nombre']}" + (tr(': {precio} euros').format(precio=precio_plan(p, a)) if precio_plan(p, a) else ""), hora(a),
                      ayuda=ayuda_plan(p, a))
               for a in planes(p)] + [Opcion(tr("Volver"), lambda: app.cerrar(mm))],
              intro=tr("El plan se vive allí: id a la hora. Si no apareces, se lo tomará mal"))
    app.abrir(mm)


def ayuda_plan(p, act):
    """La ayuda de F1 de un plan al quedar."""
    from . import estadio
    if estadio.es_plan(act):
        return tr("Solo a la hora de un partido del Atlético Bravo en casa: quedáis en la puerta del Estadio Municipal un rato antes y veis el partido juntos, desde la grada. Las dos entradas se pagan allí. Cuenta como una cita.")
    return tr("Después eliges la hora. Es en un sitio que sirve para este plan, cerca de donde suele estar, y se paga allí, cuando lo vivís. Si es de los planes que le gustan, os acerca más.")


def menu_quedar_conocido(p, c):
    app = p.app
    tipos = ("bar", "taberna", "comida", "pizzeria")
    mapa = c.get("mapa") or p.mundo.id
    cand = [l for l in p.lugares.values() if l.tipo in tipos and l.mapa == mapa]
    if not cand:
        app.son("error")
        app.decir(tr('{nombre} vive en otra parte y allí no hay dónde tomar algo.').format(nombre=(c['nombre'])), True)
        return
    if rechaza_por_planton(p, c["nombre"], c):
        return

    def fijar(m):
        def f():
            sitio = random.Random(f"{c['nombre']}-{p.dia}").choice(cand)
            quedar(p, "c:" + c["nombre"], c["nombre"], sitio, m)
            app.cerrar(mm)
        return f
    mm = Menu(app, tr('Quedar con {nombre} para tomar algo: ¿a qué hora?').format(nombre=(c['nombre'])), [Opcion(t, fijar(m), ayuda=tr("Quedáis a esa hora en un bar o un sitio de comidas de su localidad. Media hora antes te lo recuerdan. Si no apareces, tardará en querer quedar contigo."))
                                                                                                for t, m in huecos(p)] + [Opcion(tr("Volver"), lambda: app.cerrar(mm))],
              intro=tr('Invitas tú: unos {entero} euros. Os hacéis más amigos y te cuenta lo que se dice por ahí').format(entero=(AJ.entero('conocido_precio'))))
    app.abrir(mm)


def menu_quedadas(p):
    """Tus quedadas pendientes, con la opción de marcar el sitio en el GPS o anularlas."""
    app = p.app

    def ops():
        lista = []
        for q in list(quedadas(p)):
            l = p.lug(q["lugar"])
            if l is None:
                continue

            def gps(l=l):
                from . import menus_extra
                menus_extra._volver_al_juego(p)
                p.gps_a_lugar(l)

            def anular(q=q):
                quedadas(p).remove(q)
                if not q["con"].startswith("c:"):
                    p.sumar_afinidad(q["con"], -2)
                app.decir(tr('Le dices a {nombre} que no puedes. Lo entiende, pero no le hace gracia.').format(nombre=(q['nombre'])), True)
                m.refrescar(False)
            dia = "hoy" if q["min"] // 1440 == p.dia else "mañana" if q["min"] // 1440 == p.dia + 1 else tr('el día {v}').format(v=(q['min'] // 1440))
            lista.append(Opcion(tr('Con {nombre}, {dia} a las {_hora}, en {nombre_lugar}. Intro lo marca en el GPS').format(nombre=(q['nombre']), dia=(dia), _hora=(_hora(q['min'])), nombre_lugar=(p.nombre_lugar(l))), gps,
                                ayuda=tr("Vuelves al juego con el GPS apuntando al sitio. Llega a tiempo: si no apareces, se lo toma mal.")))
            o = recogida.opcion(p, q, lambda: m)                         # que pase a buscarte en su coche, o no
            if o is not None:
                lista.append(o)
            lista.append(Opcion(tr('Anular la quedada con {nombre}').format(nombre=(q['nombre'])), anular, ayuda=tr("Avisar con tiempo sienta mucho mejor que un plantón, pero algo sienta.")))
        if not lista:
            lista.append(Opcion(tr("No has quedado con nadie"), ayuda=tr("Para quedar, abre la ficha de alguien de tu vida social en el móvil.")))
        lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        return lista
    m = Menu(app, tr("Tus quedadas"), ops)
    app.abrir(m)
