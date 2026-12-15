"""El Estadio Municipal y el Atlético Bravo (versión 1.8.1): partidos vividos desde la grada, con amigos o con la pareja,
apuestas al resultado y una temporada entera que se juega sola, jornada a jornada, con su clasificación, el ascenso y el
descenso, y lo que cuentan la radio y el periódico.

- La liga (ligas, en estadio_universidad.json) son varias categorías, de la más baja a la más alta, cada una con sus
  equipos y su fuerza. El Atlético Bravo empieza en la primera y juega contra todos, ida y vuelta: una jornada cada
  tantos días, a su hora. Los resultados salen de la semilla de la partida y de la fuerza de cada equipo, así que son
  siempre los mismos aunque no vayas: la temporada sigue sin ti.
- Al acabar la temporada, los primeros suben de categoría y los últimos bajan. La grada cuenta: cada partido al que vas
  suma un poco de apoyo, que hace al equipo algo más fuerte la temporada siguiente.
- Los partidos de casa se viven en el estadio, por partes y con su sonido (el público, los cánticos, el silbato, los
  goles), con un narrador por el lector de pantalla. Los de fuera se oyen por la radio en una casa de apuestas.
- Las apuestas, a ganador, empate o derrota, con su cuota, en la taquilla del estadio o en una casa de apuestas.

Los números, las frases y las ligas están en los datos (estadio_universidad.json: vida_estadio y ligas). Las pantallas,
en menus_estadio.py. Todo se apaga con la opción «El estadio y el Atlético Bravo».

En un servidor en línea que lleva la ciudad (1.8.1 o posterior, servidor/ciudad.py), la temporada es la del servidor,
la misma para todos: él manda las categorías, el calendario y los resultados de cada partido cuando empieza, y las
apuestas se le piden a él, que las cobra, las apunta y las paga. Las taquillas abren a la hora del partido, porque el
resultado no se sabe antes. En un servidor anterior, o en uno que ha quitado la liga, se ve la temporada propia, la
entrada es gratis y no se apuesta: el dinero lo arbitra él.
"""
from .i18n import tr, tr_servidor
from .formato import euros
from . import tipos_lugar
import math
import random

from .ajustes import Ajustes

AJ = Ajustes("vida_estadio", {
    # el calendario
    "cada_dias": 3, "hora": 18, "primer_partido": 1, "descanso_dias": 6, "duracion_minutos": 110,
    # la fuerza y los goles
    "goles_media": 1.3, "ventaja_local": 15, "fuerza_inicial": 58, "fuerza_ascenso": 7, "fuerza_descenso": 5, "fuerza_apoyo": 0.4, "apoyo_max": 6,
    # ir al estadio
    "entrada": 12, "abre_antes": 90, "tarde": 30, "partido_horas": 2, "seg_corto": 4, "seg_medio": 6, "seg_largo": 8,
    "ocasiones_min": 3, "ocasiones_max": 6, "tarjetas_max": 3, "relleno": 3,
    "animo_gana": 8, "animo_empata": 2, "animo_pierde": 3, "animo_ascenso": 15, "afinidad_partido": 6, "amistad_partido": 8, "viene_pct": 80,
    # ir al fútbol como plan de Vida social (1.8.1): cuántos minutos antes del pitido se queda en la puerta y cuántos días por delante se puede quedar
    "cita_antes": 30, "plan_dias": 7,
    "bocadillo_precio": 6, "bocadillo_hambre": 35, "bocadillo_sed": 35, "oir_estadio": 260,
    # las apuestas
    "apuesta_margen": 12, "simulaciones": 300,
}, {
    "nombre_equipo": ["Atlético Bravo"],
    "lugares": ["estadio"],
    "apuestas": ["5", "20", "50", "100", "500"],
    "jugadores": ["Toni Bermejo", "el Chino Ruiz", "Rafa Lozano", "Iker Salmerón", "el veterano Paco Arenas", "Dani Quintero", "Moha Benali", "Sergio Ferrer"],
    "arbitros": ["Gómez Requena", "Martín Alcaide", "Ortega Villar", "Sanz Peñalver"],
    "frases_megafonia": [tr("Por la megafonía: «Bienvenidos al Estadio Municipal. Hoy, {local} contra {visitante}. Les deseamos un buen partido»."),
                         tr("La megafonía lee las alineaciones. Cada nombre del Atlético Bravo se lleva un aplauso; cada uno del {rival}, unos pitos de broma.")],
    "frases_salida": [tr("Los equipos saltan al campo. La grada se pone en pie y empieza el cántico: «¡Atlético, Atlético!»."),
                      tr("Salen los jugadores por el túnel. Las bufandas al aire y el bombo de la peña marcando el paso.")],
    "frases_inicio": [tr("El árbitro, {arbitro}, mira su reloj y pita. Empieza el partido."), tr("Pitido inicial de {arbitro}. Rueda el balón en el Municipal.")],
    "frases_gol_propio": [tr("Minuto {minuto}. {jugador} se queda solo delante del portero... ¡y gol! ¡Gol del Atlético Bravo! El estadio se viene abajo."),
                          tr("Minuto {minuto}. Centro desde la derecha, {jugador} remata de cabeza... ¡dentro! ¡Goool del Atlético!"),
                          tr("Minuto {minuto}. {jugador} prueba desde lejos, el balón bota delante del portero y se cuela. ¡Gol! La grada no se lo cree.")],
    "frases_gol_rival": [tr("Minuto {minuto}. Contra del {rival}, nadie llega a tiempo y el balón entra pegado al palo. Gol del {rival}. El Municipal se queda callado."),
                         tr("Minuto {minuto}. Córner a favor del {rival}, un rebote en el área... y gol. Silencio en la grada, salvo un puñado de visitantes que saltan al fondo.")],
    "frases_ocasion_propia": [tr("Minuto {minuto}. {jugador} dispara cruzado... ¡uy! Se va rozando el palo."),
                              tr("Minuto {minuto}. Remate de {jugador} que saca el portero con una mano. ¡Qué paradón!"),
                              tr("Minuto {minuto}. ¡Al larguero! El disparo de {jugador} hace temblar la portería.")],
    "frases_ocasion_rival": [tr("Minuto {minuto}. El {rival} llega con peligro, pero el disparo se marcha alto. Suspiro en la grada."),
                             tr("Minuto {minuto}. Mano a mano del {rival}... ¡y para nuestro portero! La grada lo corea.")],
    "frases_tarjeta": [tr("Minuto {minuto}. Entrada dura en el centro del campo. Silbato y tarjeta amarilla. La grada pita al árbitro."),
                       tr("Minuto {minuto}. {arbitro} saca la amarilla tras una protesta. Desde la grada le dicen de todo, con cariño.")],
    "frases_tarjeta_rival": [tr("Minuto {minuto}. Entrada por detrás de un jugador del {rival}. {arbitro} saca la amarilla y la grada lo jalea: «¡Fuera, fuera!»."),
                             tr("Minuto {minuto}. Tarjeta para el {rival} por perder tiempo. Aplausos irónicos en todo el Municipal.")],
    "frases_relleno": [tr("El balón no sale del centro del campo. Un vendedor sube por las gradas: «¡Pipas, agua, cervezas!»."),
                       tr("El Atlético mueve el balón con paciencia. Detrás de ti, un señor da instrucciones al entrenador como si le oyera."),
                       tr("La peña del fondo canta sin parar, con el bombo y una trompeta desafinada."),
                       tr("Saque de banda, saque de banda y otra vez saque de banda. Alguien bosteza a tu lado.")],
    "frases_descanso": [tr("El árbitro pita el descanso. {marcador}. La gente baja a por bocadillos y se forma cola en el bar.")],
    "frases_segunda": [tr("Vuelven los equipos. Empieza la segunda parte.")],
    "frases_final_gana": [tr("¡Final del partido! {marcador}. El Atlético gana y la grada canta hasta que se van los jugadores."),
                          tr("Pitido final. {marcador}. Victoria del Atlético Bravo: los jugadores se acercan a aplaudir a la grada.")],
    "frases_final_empata": [tr("Final del partido. {marcador}. Un empate que deja a la grada con ganas de más.")],
    "frases_final_pierde": [tr("Final del partido. {marcador}. El Atlético pierde y la gente sale en silencio, pensando ya en el próximo."),
                            tr("Pitido final. {marcador}. Pitos al árbitro, un aplauso a los jugadores por el esfuerzo y a casa.")],
    "frases_clasificacion": [tr("Con este resultado, el Atlético Bravo va {puesto} de {total}, con {puntos} puntos.")],
    "frases_bocadillo": [tr("Te comes un bocadillo de tortilla y te bebes un refresco de pie, en la cola del bar, comentando el partido con desconocidos.")],
    "frases_cantar": [tr("Cantas con la grada a pleno pulmón. Te quedas sin voz, pero lo vale.")],
    "frases_radio_inicio": [tr("Pones la radio de la casa de apuestas. El narrador de El Faro: «Buenas tardes desde el campo del {local}, donde hoy juega el Atlético Bravo»."),
                            tr("La radio del mostrador, a todo volumen: «Arranca el partido entre el {local} y el {visitante}. Les cuenta El Faro»."),],
    "frases_publico_calle": [tr("Desde el Estadio Municipal llega el ruido del público: hoy juega en casa el Atlético Bravo.")],
    # quien va contigo
    "frases_comp_gol": [tr("{n} te abraza tan fuerte que casi te tira por la grada."), tr("{n} salta y grita a tu lado: «¡Te lo dije!»."),
                        tr("{n} se queda sin voz celebrándolo contigo.")],
    "frases_comp_rival": [tr("{n} resopla: «Esto lo remontamos, ya verás»."), tr("{n} se tapa la cara con la bufanda.")],
    "frases_comp_descanso": [tr("{n} te comenta el partido como si fuera el entrenador. Os reís con ganas."), tr("En el descanso, {n} te cuenta la vez que vio al Atlético ganar al líder."),],
    "frases_comp_final": [tr("{n}, de camino a la salida: «La próxima, otra vez juntos»."), tr("{n} te da las gracias por la entrada. Ha sido una buena tarde.")],
    "frases_comp_viene": [tr("{n} se apunta: «¡Voy para allá!». Llega a la puerta del estadio en un rato.")],
    "frases_comp_no": [tr("{n} no puede venir hoy. Otra vez será.")],
    # ir al fútbol como plan de Vida social (1.8.1): lo que dice quien has quedado contigo
    "frases_cita_propone": [tr("«Juega el Atlético en casa contra el {rival}. ¿Te vienes al Municipal conmigo?»"),
                            tr("«Tengo ganas de grada. El Atlético recibe al {rival}: ¿vamos juntos?»")],
    "frases_cita_puerta": [tr("{n} te espera en la puerta del Estadio Municipal con dos bufandas del Atlético: «Toma, que hoy ganamos». {partido}, a las {hora}."),
                           tr("Ahí está {n}, junto a la taquilla, mirando el reloj: «Venga, que no quiero perderme la salida de los equipos». {partido}, a las {hora}.")],
    "frases_cita_grada": [tr("Os sentáis juntos en la grada. {n} se arrima para hacerse oír entre los cánticos: «Me encanta este ambiente»."),
                          tr("{n} se sabe todos los cánticos y te los va enseñando antes de que empiece el partido.")],
    "frases_cita_sin_partido": [tr("El Atlético no juega en casa estos días. El próximo partido en el Municipal es {cuando}: quedad para ese día.")],
    "frases_cita_sin_temporada": [tr("Esta temporada ya no le quedan partidos en casa al Atlético. Cuando empiece la siguiente, podréis ir juntos.")],
    # el mismo día del partido, si ya no da tiempo a quedar en la puerta, o si quien va contigo trabaja a esa hora (1.8.4)
    "frases_cita_ya_no_da_tiempo": [tr("El partido de hoy en el Municipal es {cuando}, y ya no da tiempo a quedar en la puerta. Si {n} está contigo, id ya al estadio, que todavía se puede entrar; si no, el próximo en casa es {proximo}.")],
    "frases_cita_trabaja": [tr("El Atlético juega en casa {cuando}, pero a esa hora {n} trabaja. Mira si libra otro día de partido o id al siguiente.")],
    # la temporada
    "frases_radio_gana": [tr("El Atlético Bravo gana {goles} al {rival} y es {puesto} en {liga}."), tr("Victoria del Atlético Bravo ante el {rival}, {goles}. La afición ya se ve en la categoría de arriba.")],
    "frases_radio_empata": [tr("El Atlético Bravo empata {goles} con el {rival}. Sigue {puesto} en {liga}, soñando con el ascenso.")],
    "frases_radio_pierde": [tr("El Atlético Bravo pierde {goles} contra el {rival} y cae al puesto {puesto} de {liga}. Paciencia en la grada."),
                            tr("Derrota del Atlético Bravo, {goles} ante el {rival}. En el bar de Encarna ya se pide la cabeza del entrenador.")],
    "frases_radio_ascenso": [tr("Puesto de ascenso: el Atlético Bravo está entre los de arriba. ¿Será este el año?"), tr("En Puerto Bravo nadie habla de otra cosa: el Atlético va en puesto de ascenso.")],
    "frases_radio_proximo": [tr("El próximo partido del Atlético Bravo, el {dia} a las {hora}, contra el {rival}.")],
    "frases_ascenso": [tr("¡El Atlético Bravo sube de categoría! Acaba {puesto} y jugará en {liga} la temporada que viene. La ciudad entera sale a la calle a celebrarlo.")],
    "frases_descenso": [tr("Mala noticia: el Atlético Bravo acaba {puesto} y baja a {liga}. La afición promete volver a subir.")],
    "frases_sigue": [tr("Se acaba la temporada: el Atlético Bravo termina {puesto} en {liga}. El año que viene, otra vez a por el ascenso.")],
    "frases_nueva_temporada": [tr("Empieza la temporada {n} del Atlético Bravo en {liga}: el primer partido, el {dia}.")],
    "frases_apuesta_gana": [tr("Tu apuesta al partido del Atlético Bravo contra el {rival} ha salido: cobras {euros} euros.")],
    "frases_apuesta_pierde": [tr("Tu apuesta al partido del Atlético Bravo contra el {rival} no ha salido: {goles}.")],
    "frases_aficion": [tr("Un señor de la peña, con la bufanda al cuello aunque haga calor: «Este año subimos. Lo digo todos los años, pero este, sí»."),
                       tr("Una aficionada te enseña el carné de socia número 12: «Mi padre ya venía al viejo campo de tierra. Esto se lleva en la sangre»."),
                       tr("Dos chavales discuten si el Chino Ruiz es el mejor delantero de la historia del club o solo de esta temporada."),
                       tr("El de la taquilla, sin levantar la vista: «Si el Atlético sube, invito a churros a todo el barrio». Lleva veinte años diciéndolo.")],
}, cero=("ventaja_local", "fuerza_ascenso", "fuerza_descenso", "fuerza_apoyo", "apoyo_max", "entrada", "abre_antes", "tarde", "relleno", "tarjetas_max",
         "animo_gana", "animo_empata", "animo_pierde", "animo_ascenso", "afinidad_partido", "amistad_partido", "bocadillo_precio", "bocadillo_hambre",
         "bocadillo_sed", "apuesta_margen", "descanso_dias", "primer_partido", "cita_antes"))

LIGAS = []              # de la categoría más baja a la más alta: {"id", "nombre", "ascienden", "descienden", "precio", "equipos": [{"nombre", "fuerza"}]}
SELECCIONES = ("1", "X", "2")
_AZAR = random.Random()


def _num(v, serie=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return serie


def configurar(datos):
    LIGAS.clear()
    for d in datos.get("ligas") or []:
        if not isinstance(d, dict) or not d.get("id"):
            continue
        eq = [{"nombre": str(e["nombre"]), "fuerza": max(1.0, _num(e.get("fuerza"), 50.0))} for e in (d.get("equipos") or []) if isinstance(e, dict) and e.get("nombre")]
        if len(eq) < 1:
            continue
        LIGAS.append({"id": str(d["id"]), "nombre": str(d.get("nombre") or d["id"]), "nivel": _num(d.get("nivel"), len(LIGAS) + 1),
                      "ascienden": max(0, int(_num(d.get("ascienden"), 2))), "descienden": max(0, int(_num(d.get("descienden"), 2))),
                      "precio": max(0, int(_num(d.get("precio"), AJ("entrada")))), "equipos": eq})
    LIGAS.sort(key=lambda x: x["nivel"])


def activo(p):
    return bool(p.cfg["vida_estadio"]) and bool(LIGAS)


def lugares():
    """Los lugares que son el estadio del Atlético Bravo."""
    return list(AJ.lista("lugares"))


def es_estadio(p, l):
    """¿Abre este lugar el menú? Si está en la lista de los datos, o si su tipo dice que es el estadio (tipos_lugar.py)."""
    return l is not None and activo(p) and (getattr(l, "id", l) in lugares() or tipos_lugar.servicio(l) == "estadio")


def es_plan(act):
    """¿Es este plan de Vida social ir al fútbol? Lo es el que se hace en el estadio (adultos.json, actividades: futbol)."""
    sitios = (act or {}).get("lugares") or []
    return isinstance(sitios, list) and bool({str(x) for x in sitios} & set(lugares()))


def es_apuestas(p, l):
    return l is not None and activo(p) and getattr(l, "tipo", "") == "apuestas"


def nombre_propio():
    return AJ.lista("nombre_equipo")[0] if AJ.lista("nombre_equipo") else tr("Atlético Bravo")


def hora_txt(minutos):
    return f"{int(minutos) // 60:02d}:{int(minutos) % 60:02d}"


def cuota_txt(c):
    v = round(float(c) * 2) / 2
    return (str(int(v)) if float(v).is_integer() else str(v).replace(".", ",")) + tr(" a 1")


def goles_txt(a, b):
    return tr("{a} a {b}").format(a=int(a), b=int(b))


def puesto_txt(n):
    return tr("{n}.º").format(n=int(n))


def calendario(n, rng):
    """Las jornadas de una liga de n equipos, ida y vuelta: [[(local, visitante), ...], ...]. Con un número impar, cada
    jornada descansa uno."""
    ids = list(range(n))
    rng.shuffle(ids)
    if n % 2:
        ids.append(None)
    m = len(ids)
    rondas = []
    for r in range(m - 1):
        pares = []
        for i in range(m // 2):
            a, b = ids[i], ids[m - 1 - i]
            if a is None or b is None:
                continue
            pares.append((a, b) if (r + i) % 2 == 0 else (b, a))
        rondas.append(pares)
        ids = [ids[0], ids[-1]] + ids[1:-1]
    return rondas + [[(b, a) for a, b in ronda] for ronda in rondas]


def _poisson(lam, rng):
    lam = max(0.05, min(8.0, lam))
    limite, k, prod = math.exp(-lam), 0, rng.random()
    while prod > limite and k < 12:
        k += 1
        prod *= rng.random()
    return k


def _lambdas(fl, fv):
    media = AJ("goles_media")
    r = max(0.2, min(5.0, fl / max(1.0, fv)))
    return media * r ** 0.8 * (1 + AJ("ventaja_local") / 100.0), media * (1 / r) ** 0.8


class Estadio:
    """Mixin de Partida."""

    def estadio_iniciar(self):
        self._est_cache = {}
        self._est_publico = None            # el canal del público que se oye desde la calle
        self._est_dicho = None

    def es_ciudad_activa(self, l):
        """¿Abre este lugar su menú del estadio, la universidad o la biblioteca? Para el aviso de «Pulsa Intro para entrar»."""
        from . import ciudad_viva
        return ciudad_viva.es_suyo(self, l)

    def est_sv(self):
        """La temporada del servidor, si estás en uno que lleva la liga y ya la ha contado; None si no."""
        if not self.en_servidor:
            return None
        return (getattr(self, "sv", None) or {}).get("liga")

    def est_gratis(self):
        """En un servidor sin liga (uno anterior, o con la liga quitada) no se paga la entrada ni se apuesta."""
        return self.en_servidor and self.est_sv() is None

    def est(self):
        sv = self.est_sv()
        if sv is not None:
            return sv["est"]
        return self._est_propio()

    def _est_propio(self):
        d = self.j.estadio
        if not isinstance(d, dict):
            d = self.j.estadio = {}
        if "inicio" not in d:                                    # la primera vez, en una partida nueva o en una antigua: la temporada empieza hoy
            d["inicio"] = int(self.dia)
        d.setdefault("temporada", 1)
        d.setdefault("liga", 0)
        d.setdefault("fuerza", AJ("fuerza_inicial"))
        d.setdefault("apoyo", 0.0)
        d.setdefault("apuestas", [])
        d.setdefault("historial", [])
        d.setdefault("vistos", [])
        d.setdefault("hoy", {})
        return d

    def est_una_vez(self, que):
        """True la primera vez de hoy (para que el ánimo no se infle repitiendo)."""
        hoy = self._est_propio()["hoy"]
        if hoy.get(que) == self.dia:
            return False
        hoy[que] = self.dia
        return True

    # ------------------------------------------------------------------ la liga y el calendario
    def est_ligas(self):
        sv = self.est_sv()
        return sv["ligas"] if sv is not None else LIGAS

    def est_liga(self, idx=None):
        ligas = self.est_ligas()
        if not ligas:
            return None
        idx = self.est()["liga"] if idx is None else idx
        return ligas[max(0, min(len(ligas) - 1, int(idx)))]

    def est_equipos(self, liga=None, fuerza=None):
        st = self.est()
        lg = self.est_liga(liga)
        if lg is None:
            return []
        return [{"nombre": nombre_propio(), "fuerza": float(st["fuerza"] if fuerza is None else fuerza)}] + lg["equipos"]

    def est_calendario(self, temporada=None, liga=None):
        st = self.est()
        t = st["temporada"] if temporada is None else temporada
        lg = st["liga"] if liga is None else liga
        sv = self.est_sv()
        if sv is not None:                                        # el del servidor: el mismo para todos
            return sv["cal"] if (t, lg) == (st["temporada"], st["liga"]) else []
        clave = (t, lg, len(self.est_equipos(lg)))
        cache = self.__dict__.setdefault("_est_cache", {})
        if clave not in cache:
            cache.clear()
            cache[clave] = calendario(len(self.est_equipos(lg)), random.Random(f"liga:{self.j.semilla}:{t}:{lg}"))
        return cache[clave]

    def est_dia(self, k, inicio=None):
        """El día de la jornada k (desde 0)."""
        inicio = self.est()["inicio"] if inicio is None else inicio
        sv = self.est_sv()
        if sv is not None:
            return int(inicio) + sv["primer_partido"] + int(k) * max(1, sv["cada_dias"])
        return int(inicio) + AJ.entero("primer_partido") + int(k) * max(1, AJ.entero("cada_dias"))

    def est_minuto(self):
        sv = self.est_sv()
        return (sv["hora"] if sv is not None else AJ.entero("hora")) * 60

    def est_abre(self):
        """El minuto del día en que abre la taquilla. En un servidor con liga, a la hora del partido: antes no se sabe cómo acaba."""
        return self.est_minuto() if self.est_sv() is not None else self.est_minuto() - AJ("abre_antes")

    def est_jugada(self, k, inicio=None):
        d = self.est_dia(k, inicio)
        sv = self.est_sv()
        if sv is not None:                                        # y que el servidor ya haya dicho cómo acabó
            hecho = self.dia > d or (self.dia == d and self.reloj >= self.est_minuto() + sv["duracion"])
            return hecho and k in sv["sabidas"]
        return self.dia > d or (self.dia == d and self.reloj >= self.est_minuto() + AJ("duracion_minutos"))

    def est_resultado(self, k, a, b, temporada=None, liga=None, fuerza=None):
        """Los goles de un partido: siempre los mismos para la misma partida. a es el de casa. En un servidor, los que él
        ha dicho (solo de los partidos que ya han empezado)."""
        sv = self.est_sv()
        if sv is not None:
            return sv["res"].get((int(k), int(a), int(b)), (0, 0))
        st = self.est()
        t = st["temporada"] if temporada is None else temporada
        lg = st["liga"] if liga is None else liga
        eq = self.est_equipos(lg, fuerza)
        rng = random.Random(f"futbol:{self.j.semilla}:{t}:{lg}:{k}:{a}:{b}")
        la, lb = _lambdas(eq[a]["fuerza"], eq[b]["fuerza"])
        return _poisson(la, rng), _poisson(lb, rng)

    def est_partido_propio(self, k, temporada=None, liga=None):
        cal = self.est_calendario(temporada, liga)
        if not 0 <= k < len(cal):
            return None
        return next(((a, b) for a, b in cal[k] if 0 in (a, b)), None)

    def est_jornadas(self):
        return len(self.est_calendario())

    def est_clasificacion(self):
        """La tabla: [{"i", "nombre", "pj", "g", "e", "p", "gf", "gc", "pts"}], del primero al último."""
        eq = self.est_equipos()
        tabla = [{"i": i, "nombre": e["nombre"], "pj": 0, "g": 0, "e": 0, "p": 0, "gf": 0, "gc": 0, "pts": 0} for i, e in enumerate(eq)]
        for k, jornada in enumerate(self.est_calendario()):
            if not self.est_jugada(k):
                break
            for a, b in jornada:
                ga, gb = self.est_resultado(k, a, b)
                for x, gx, gy in ((a, ga, gb), (b, gb, ga)):
                    f = tabla[x]
                    f["pj"] += 1
                    f["gf"] += gx
                    f["gc"] += gy
                    if gx > gy:
                        f["g"] += 1
                        f["pts"] += 3
                    elif gx == gy:
                        f["e"] += 1
                        f["pts"] += 1
                    else:
                        f["p"] += 1
        return sorted(tabla, key=lambda f: (-f["pts"], -(f["gf"] - f["gc"]), -f["gf"], f["nombre"]))

    def est_puesto(self, tabla=None):
        tabla = tabla or self.est_clasificacion()
        return next((n + 1 for n, f in enumerate(tabla) if f["i"] == 0), len(tabla))

    def est_zona(self, puesto, total=None):
        """«ascenso», «descenso» o vacío, según el puesto."""
        lg = self.est_liga()
        total = total or len(self.est_equipos())
        idx = self.est()["liga"]
        if lg and idx < len(LIGAS) - 1 and puesto <= lg["ascienden"]:
            return "ascenso"
        if lg and idx > 0 and puesto > total - lg["descienden"]:
            return "descenso"
        return ""

    def est_proximo(self):
        """(jornada, local, visitante) del próximo partido del Atlético que aún no se ha jugado, o None."""
        for k in range(self.est_jornadas()):
            if self.est_jugada(k):
                continue
            par = self.est_partido_propio(k)
            if par:
                return k, par[0], par[1]
        return None

    def est_ultimo(self):
        """(jornada, local, visitante, goles local, goles visitante) del último partido jugado del Atlético, o None."""
        ultimo = None
        for k in range(self.est_jornadas()):
            if not self.est_jugada(k):
                break
            par = self.est_partido_propio(k)
            if par:
                ultimo = (k, par[0], par[1]) + self.est_resultado(k, par[0], par[1])
        return ultimo

    def est_rival(self, a, b):
        eq = self.est_equipos()
        return eq[b if a == 0 else a]["nombre"]

    def est_hoy(self):
        """El partido del Atlético de hoy, si lo hay: (jornada, local, visitante)."""
        prox = self.est_proximo()
        if prox and self.est_dia(prox[0]) == self.dia:
            return prox
        return None

    def est_en_casa_ahora(self):
        """El partido de casa al que todavía se puede entrar: (jornada, local, visitante), o None."""
        hoy = self.est_hoy()
        if not hoy or hoy[1] != 0:
            return None
        m = self.est_minuto()
        if self.est_abre() <= self.reloj <= m + AJ("tarde") and self._est_sabido(hoy[0]):
            return hoy
        return None

    def est_casa_proximos(self, desde=None):
        """Los partidos de casa del Atlético que aún no se han jugado, de esta temporada, con el pitido después de `desde`
        (minuto absoluto; de serie, ahora): [(jornada, local, visitante, minuto absoluto del pitido)]."""
        desde = self.dia * 1440 + self.reloj if desde is None else desde
        out = []
        for k in range(self.est_jornadas()):
            par = self.est_partido_propio(k)
            if not par or par[0] != 0 or self.est_jugada(k):
                continue
            m = self.est_dia(k) * 1440 + self.est_minuto()
            if m >= desde:
                out.append((k, par[0], par[1], m))
        return out

    def est_cita_partido(self):
        """El partido de casa de hoy al que todavía se puede ir con una cita (aún no ha empezado del todo y no lo has
        visto): (jornada, local, visitante), o None."""
        hoy = self.est_hoy()
        if not hoy or hoy[1] != 0 or self.reloj > self.est_minuto() + AJ("tarde"):
            return None
        if f"{self.est()['temporada']}:{hoy[0]}" in self.est()["vistos"]:
            return None
        return hoy

    def est_sin_partido_txt(self):
        """Por qué no hay fútbol hoy con una cita: cuándo es el próximo partido en casa, o que ya no quedan."""
        st = self.est()
        prox = [x for x in self.est_casa_proximos(self.dia * 1440 + self.reloj - AJ("tarde")) if f"{st['temporada']}:{x[0]}" not in st["vistos"]]
        if not prox:
            return AJ.frase("frases_cita_sin_temporada")
        return AJ.frase("frases_cita_sin_partido", cuando=self.est_cuando(prox[0][0]))

    def est_fuera_ahora(self):
        """El partido de fuera que se puede oír por la radio ahora mismo: (jornada, local, visitante), o None."""
        hoy = self.est_hoy()
        if not hoy or hoy[2] != 0:
            return None
        m = self.est_minuto()
        if (m if self.est_sv() is not None else m - 30) <= self.reloj <= m + AJ("tarde") and self._est_sabido(hoy[0]):
            return hoy
        return None

    def _est_sabido(self, k):
        """En un servidor: ¿ha dicho ya cómo va ese partido? Si no, se le pide (lo cuenta en cuanto empieza)."""
        sv = self.est_sv()
        if sv is None or k in sv["sabidas"]:
            return True
        if self.t - sv.get("t_pedida", -99.0) > 5 and self.red is not None and self.red.conectado:
            sv["t_pedida"] = self.t
            self.red.enviar({"t": "liga"})
        return False

    def est_cuando(self, k):
        from .iglesias import hora_dicha
        d = self.est_dia(k)
        cuando = tr("hoy") if d == self.dia else tr("mañana") if d == self.dia + 1 else tr("el {dia}").format(dia=self.fecha_txt(d))
        return tr("{cuando} a las {hora}").format(cuando=cuando, hora=hora_dicha(self.est_minuto()))

    def est_partido_txt(self, k, a, b):
        eq = self.est_equipos()
        return tr("{local} contra {visitante}").format(local=eq[a]["nombre"], visitante=eq[b]["nombre"])

    def est_marcador(self, a, b, ga, gb):
        eq = self.est_equipos()
        return tr("{local} {ga}, {visitante} {gb}").format(local=eq[a]["nombre"], ga=ga, visitante=eq[b]["nombre"], gb=gb)

    def est_resumen(self):
        """Una línea: la categoría, el puesto y el próximo partido."""
        lg = self.est_liga()
        if lg is None:
            return ""
        tabla = self.est_clasificacion()
        puesto = self.est_puesto(tabla)
        t = tr("{equipo}, temporada {n} en {liga}: va {puesto} de {total} con {puntos} puntos").format(
            equipo=nombre_propio(), n=self.est()["temporada"], liga=lg["nombre"], puesto=puesto_txt(puesto), total=len(tabla), puntos=tabla[puesto - 1]["pts"])
        zona = self.est_zona(puesto, len(tabla))
        if zona == "ascenso":
            t += tr(", en puesto de ascenso")
        elif zona == "descenso":
            t += tr(", en puesto de descenso")
        prox = self.est_proximo()
        if prox:
            k, a, b = prox
            t += ". " + tr("Próximo partido: {partido}, {cuando}").format(partido=self.est_partido_txt(k, a, b), cuando=self.est_cuando(k))
        return t

    # ------------------------------------------------------------------ las apuestas
    def est_motivo(self):
        if not self.en_servidor:
            return ""
        if not self.sv_sabe("ciudad"):
            return tr("en un servidor en línea no se apuesta: el dinero lo arbitra él")
        if self.est_sv() is None:
            return tr("este servidor no lleva la liga del Atlético, y aquí no se apuesta")
        return ""

    def est_cuotas(self, k, a, b):
        """Las cuotas de un partido: {"1": local, "X": empate, "2": visitante}. En un servidor, las que da él."""
        sv = self.est_sv()
        if sv is not None:
            ok = sv.get("cuotas") and sv.get("proximo") and sv["proximo"][0] == k
            return {s: float(sv["cuotas"][s]) for s in SELECCIONES} if ok else {s: 1.1 for s in SELECCIONES}
        eq = self.est_equipos()
        la, lb = _lambdas(eq[a]["fuerza"], eq[b]["fuerza"])
        rng = random.Random(f"cuotas:{self.j.semilla}:{self.est()['temporada']}:{k}")
        n = max(50, AJ.entero("simulaciones"))
        cuenta = {"1": 1, "X": 1, "2": 1}
        for _ in range(n):
            ga, gb = _poisson(la, rng), _poisson(lb, rng)
            cuenta["1" if ga > gb else "X" if ga == gb else "2"] += 1
        total = sum(cuenta.values())
        margen = 1 - AJ("apuesta_margen") / 100.0
        return {s: max(1.1, round(total / cuenta[s] * margen * 2) / 2) for s in SELECCIONES}

    def est_seleccion_txt(self, sel, a, b):
        eq = self.est_equipos()
        if sel == "X":
            return tr("empate")
        return tr("gana el {equipo}").format(equipo=eq[a if sel == "1" else b]["nombre"])

    def est_apostar(self, k, a, b, sel, cantidad):
        """Una apuesta al partido del Atlético. Devuelve si se ha hecho."""
        if self.est_motivo() or sel not in SELECCIONES or cantidad <= 0:
            return False
        if self.est_jugada(k) or (self.est_dia(k) == self.dia and self.reloj >= self.est_minuto()):
            self.app.son("error")
            self.decir(tr("Ese partido ya ha empezado: no se admiten más apuestas."), True)
            return False
        sv = self.est_sv()
        if sv is not None:                                         # en un servidor la apuesta la cobra, la apunta y la paga él
            if int(cantidad) > int(sv.get("max") or 0):
                self.app.son("error")
                self.decir(tr("En este servidor se apuesta hasta {euros} de una vez.").format(euros=euros(sv.get("max") or 0)), True)
                return False
            if len(sv["est"]["apuestas"]) >= int(sv.get("pendientes_max") or 1):
                self.app.son("error")
                self.decir(tr("Ya tienes {n} apuestas sin resolver, lo más que admite este servidor. Espera a que se jueguen.").format(n=len(sv["est"]["apuestas"])), True)
                return False
            if self.j.dinero < int(cantidad):
                self.app.son("error")
                self.decir(tr("No llevas {euros} encima.").format(euros=euros(cantidad)), True)
                return False
            self.red.enviar({"t": "apuesta", "k": int(k), "sel": sel, "n": int(cantidad)})
            self.decir(tr("Le das la apuesta al de la ventanilla, que la apunta en el servidor..."), True)
            return True
        if not self.pagar(int(cantidad)):
            return False
        st = self.est()
        cuota = self.est_cuotas(k, a, b)[sel]
        st["apuestas"].append({"t": st["temporada"], "liga": st["liga"], "fuerza": st["fuerza"], "inicio": st["inicio"], "k": k, "a": a, "b": b,
                               "sel": sel, "euros": int(cantidad), "cuota": cuota})
        self.j.stats["apuestas_futbol"] = self.j.stats.get("apuestas_futbol", 0) + 1
        self.son("caja", cat="interfaz", vol=0.6)
        self.decir(tr("Apuesta hecha: {euros} a que {sel}, a {cuota}. Si sale, cobras {cobro}.").format(
            euros=euros(cantidad), sel=self.est_seleccion_txt(sel, a, b), cuota=cuota_txt(cuota), cobro=euros(int(cantidad * cuota))), True)
        return True

    def est_resolver(self, decir=True):
        """Cobra las apuestas de los partidos ya jugados y, si la temporada ha terminado, la cierra. Devuelve lo dicho. En un
        servidor con liga no hace nada: las apuestas las paga él y la temporada la cierra él."""
        if self.est_sv() is not None:
            return []
        st = self.est()
        dicho = []
        for ap in list(st["apuestas"]):
            if not self.est_jugada(ap["k"], ap.get("inicio")):
                continue
            st["apuestas"].remove(ap)
            ga, gb = self.est_resultado(ap["k"], ap["a"], ap["b"], ap["t"], ap["liga"], ap.get("fuerza"))
            sale = "1" if ga > gb else "X" if ga == gb else "2"
            eq = self.est_equipos(ap["liga"], ap.get("fuerza"))
            rival = eq[ap["b"] if ap["a"] == 0 else ap["a"]]["nombre"]
            if sale == ap["sel"]:
                cobro = int(ap["euros"] * float(ap["cuota"]))
                self.j.dinero += cobro
                self.j.stats["apuestas_futbol_ganadas"] = self.j.stats.get("apuestas_futbol_ganadas", 0) + 1
                dicho.append(AJ.frase("frases_apuesta_gana", rival=rival, euros=cobro))
                if decir:
                    self.son("dinero", cat="interfaz")
            else:
                dicho.append(AJ.frase("frases_apuesta_pierde", rival=rival, goles=goles_txt(ga, gb)))
        for _ in range(20):                                       # por si han pasado varias temporadas (una partida antigua, un viaje largo)
            if not self._est_fin_temporada(dicho):
                break
        if decir and dicho:
            self.decir(" ".join(dicho))
        return dicho

    def _est_fin_temporada(self, dicho):
        st = self.est()
        n = self.est_jornadas()
        if n == 0 or not self.est_jugada(n - 1):
            return False
        tabla = self.est_clasificacion()
        puesto = self.est_puesto(tabla)
        zona = self.est_zona(puesto, len(tabla))
        lg = self.est_liga()
        ultimo_dia = self.est_dia(n - 1)
        fuerza = float(st["fuerza"]) + min(AJ("apoyo_max"), float(st.get("apoyo", 0.0)) * AJ("fuerza_apoyo"))
        if zona == "ascenso":
            st["liga"] += 1
            fuerza += AJ("fuerza_ascenso")
            frase = AJ.frase("frases_ascenso", puesto=puesto_txt(puesto), liga=self.est_liga()["nombre"])
            self.j.stats["ascensos_atletico"] = self.j.stats.get("ascensos_atletico", 0) + 1
        elif zona == "descenso":
            st["liga"] -= 1
            fuerza -= AJ("fuerza_descenso")
            frase = AJ.frase("frases_descenso", puesto=puesto_txt(puesto), liga=self.est_liga()["nombre"])
        else:
            frase = AJ.frase("frases_sigue", puesto=puesto_txt(puesto), liga=lg["nombre"])
        st["historial"].append({"temporada": st["temporada"], "liga": lg["id"], "puesto": puesto, "zona": zona})
        del st["historial"][:-20]
        st["fuerza"] = round(max(20.0, min(99.0, fuerza)), 1)
        st["apoyo"] = 0.0
        st["temporada"] += 1
        st["inicio"] = ultimo_dia + max(1, AJ.entero("descanso_dias")) - AJ.entero("primer_partido")
        st["vistos"] = []
        self.__dict__.get("_est_cache", {}).clear()
        dicho.append(frase)
        dicho.append(AJ.frase("frases_nueva_temporada", n=st["temporada"], liga=self.est_liga()["nombre"], dia=self.fecha_txt(self.est_dia(0))))
        if zona == "ascenso" and activo(self):
            self.cambiar_animo(AJ("animo_ascenso"))
            self.son("estadio_gol", cat="interfaz", vol=0.7)
        return True

    # ------------------------------------------------------------------ la radio y el periódico
    def est_noticias(self):
        """Lo que cuenta la radio del Atlético Bravo."""
        if not activo(self):
            return []
        out = []
        ult = self.est_ultimo()
        tabla = self.est_clasificacion()
        puesto = self.est_puesto(tabla)
        lg = self.est_liga()
        if ult:
            k, a, b, ga, gb = ult
            propios, ajenos = (ga, gb) if a == 0 else (gb, ga)
            clave = "frases_radio_gana" if propios > ajenos else "frases_radio_empata" if propios == ajenos else "frases_radio_pierde"
            out.append(AJ.frase(clave, rival=self.est_rival(a, b), goles=goles_txt(propios, ajenos), puesto=puesto_txt(puesto), liga=lg["nombre"]))
        if self.est_zona(puesto, len(tabla)) == "ascenso" and tabla[puesto - 1]["pj"]:
            out.append(AJ.frase("frases_radio_ascenso"))
        prox = self.est_proximo()
        if prox:
            from .iglesias import hora_dicha
            k, a, b = prox
            d = self.est_dia(k)
            out.append(AJ.frase("frases_radio_proximo", dia=tr("hoy") if d == self.dia else self.fecha_txt(d), hora=hora_dicha(self.est_minuto()), rival=self.est_rival(a, b)))
        if self.est()["historial"]:
            h = self.est()["historial"][-1]
            if h.get("zona") == "ascenso" and self.est_ultimo() is None:
                out.append(AJ.frase("frases_ascenso", puesto=puesto_txt(h["puesto"]), liga=lg["nombre"]))
        return out

    def est_titular(self):
        """El titular de deportes del periódico."""
        n = self.est_noticias()
        return (tr("Deportes: ") + n[0]) if n else ""

    # ------------------------------------------------------------------ cada día y cada momento
    def dia_estadio(self):
        if not activo(self):
            return
        self.est_resolver()

    def actualizar_estadio(self, dt):
        """El público del Municipal, que se oye desde la calle mientras juega en casa el Atlético."""
        if not activo(self) or self.mundo.tipo in ("mar", "recinto"):
            return self._est_parar()
        self._t_est = getattr(self, "_t_est", 0.0) - dt
        if self._t_est > 0:
            return
        self._t_est = 2.0
        m = self.est_minuto()
        hoy = self.est_hoy() if m <= self.reloj <= m + AJ("duracion_minutos") else None
        l = next((x for x in (self.lug(i) for i in lugares()) if x is not None and x.mapa == self.mundo.id), None)
        en_la_calle = self.app.pila and self.app.pila[-1] is self
        if not hoy or hoy[1] != 0 or l is None or not en_la_calle:
            return self._est_parar()
        x, y = self.pos()
        if math.hypot(l.x - x, l.y - y) > AJ("oir_estadio") * 1.3:
            return self._est_parar()
        if self._est_publico is None:
            self._est_publico = self.son("estadio_publico", xy=(l.x, l.y), bucle=True, ref=25, maxd=AJ("oir_estadio"), vol=0.8)
        clave = (self.dia, hoy[0])
        if self._est_dicho != clave and math.hypot(l.x - x, l.y - y) < AJ("oir_estadio"):
            self._est_dicho = clave
            self.decir(AJ.frase("frases_publico_calle"))

    # ------------------------------------------------------------------ en un servidor que lleva la liga
    def _svm_liga(self, m):
        """El servidor cuenta cómo va la temporada: es la misma para todos. Los nombres, los de tu juego si son las mismas
        categorías (así salen en tu idioma); las cifras, las suyas."""
        e = m.get("e")
        if not isinstance(e, dict):
            self.sv["liga"] = None
            return
        locales = {lg["id"]: lg for lg in LIGAS}
        ligas = []
        for n, x in enumerate(e.get("ligas") or []):
            loc = locales.get(x.get("id"))
            mismos = loc is not None and len(loc["equipos"]) == len(x.get("equipos") or [])
            eq = [{"nombre": loc["equipos"][i]["nombre"] if mismos else str(q.get("nombre", "")), "fuerza": _num(q.get("fuerza"), 50.0)}
                  for i, q in enumerate(x.get("equipos") or [])]
            ligas.append({"id": str(x.get("id")), "nombre": loc["nombre"] if loc else str(x.get("nombre", "")), "nivel": n + 1,
                          "ascienden": int(x.get("ascienden", 0)), "descienden": int(x.get("descienden", 0)),
                          "precio": loc["precio"] if loc else AJ.entero("entrada"), "equipos": eq})
        if not ligas:
            self.sv["liga"] = None
            return
        antes = self.sv.get("liga") or {}
        t = int(e["temporada"])
        vistos = [f"{t}:{int(k)}" for k in e.get("vistos") or []]
        vistos += [v for v in (antes.get("est") or {}).get("vistos", []) if v.startswith(f"{t}:") and v not in vistos]
        res = {(int(r[0]), int(r[1]), int(r[2])): (int(r[3]), int(r[4])) for r in e.get("res") or [] if len(r) >= 5}
        est = {"temporada": t, "liga": max(0, min(len(ligas) - 1, int(e["liga"]))), "fuerza": _num(e.get("fuerza"), AJ("fuerza_inicial")),
               "inicio": int(e["inicio"]), "apoyo": 0.0, "apuestas": [a for a in e.get("apuestas") or [] if isinstance(a, dict)],
               "historial": [h for h in e.get("historial") or [] if isinstance(h, dict)], "vistos": vistos, "hoy": self._est_propio()["hoy"]}
        self.sv["liga"] = {"ligas": ligas, "est": est, "cal": [[(int(a), int(b)) for a, b in j] for j in e.get("cal") or []], "res": res,
                           "sabidas": {k for k, _, _ in res}, "cada_dias": max(1, int(e.get("cada_dias", 3))), "primer_partido": int(e.get("primer_partido", 1)),
                           "hora": int(e.get("hora", 18)), "duracion": int(e.get("duracion", 110)), "proximo": e.get("proximo"),
                           "cuotas": e.get("cuotas") if isinstance(e.get("cuotas"), dict) else None, "max": int(e.get("max") or 0),
                           "pendientes_max": int(e.get("pendientes_max") or 5), "t_pedida": antes.get("t_pedida", -99.0)}
        menu = getattr(self, "_est_menu", None)                    # el menú del estadio abierto: con lo nuevo (un partido que empieza)
        if menu is not None and self.app.pila and self.app.pila[-1] is menu:
            menu.refrescar(False)

    def est_sv_visto(self, k):
        """Has visto un partido de casa desde la grada: en un servidor, la grada de todos cuenta para la temporada siguiente."""
        if self.est_sv() is not None and self.red is not None and self.red.conectado:
            self.red.enviar({"t": "liga", "que": "visto", "k": int(k)})

    def _svm_apuesta(self, m):
        """El servidor contesta a tu apuesta: la ha cobrado y apuntado, o te dice por qué no."""
        if m.get("que") != "hecha":
            self.app.son("error")
            self.decir(tr_servidor(str(m.get("motivo", "")))[:300] or tr("El servidor no admite esa apuesta."), True)
            return
        n = min(self.j.dinero, max(0, int(m.get("n", 0))))
        self.j.dinero -= n
        ap = m.get("ap") or {}
        sv = self.est_sv()
        if sv is not None and isinstance(m.get("apuestas"), list):
            sv["est"]["apuestas"] = [a for a in m["apuestas"] if isinstance(a, dict)]
        self.j.stats["apuestas_futbol"] = self.j.stats.get("apuestas_futbol", 0) + 1
        self.son("caja", cat="interfaz", vol=0.6)
        try:
            a, b, sel, cuota = int(ap["a"]), int(ap["b"]), str(ap["sel"]), float(ap["cuota"])
            self.decir(tr("Apuesta hecha: {euros} a que {sel}, a {cuota}. Si sale, cobras {cobro}.").format(
                euros=euros(n), sel=self.est_seleccion_txt(sel, a, b), cuota=cuota_txt(cuota), cobro=euros(int(n * cuota))) + " " +
                tr("La lleva el servidor: te la paga al acabar el partido, aunque no estés."), True)
        except (KeyError, TypeError, ValueError, IndexError):
            self.decir(tr("Apuesta hecha: {euros}.").format(euros=euros(n)), True)

    def _svm_apuesta_cobro(self, m):
        """El servidor resuelve tus apuestas de los partidos que han acabado: paga lo que ha salido."""
        n = max(0, int(m.get("n", 0)))
        dicho = []
        for x in m.get("lista") or []:
            try:
                eq = self.est_equipos(int(x["liga"]), None)
                a, b = int(x["a"]), int(x["b"])
                rival = eq[b if a == 0 else a]["nombre"] if 0 <= max(a, b) < len(eq) else str(x.get("rival", ""))
            except (KeyError, TypeError, ValueError, IndexError):
                rival = str(x.get("rival", ""))
            if int(x.get("cobro", 0) or 0) > 0:
                dicho.append(AJ.frase("frases_apuesta_gana", rival=rival, euros=int(x["cobro"])))
            else:
                dicho.append(AJ.frase("frases_apuesta_pierde", rival=rival, goles=goles_txt(int(x.get("ga", 0)), int(x.get("gb", 0)))))
        if n:
            self.j.dinero += n
            self.j.stats["dinero_ganado"] = self.j.stats.get("dinero_ganado", 0) + n
            self.j.stats["apuestas_futbol_ganadas"] = self.j.stats.get("apuestas_futbol_ganadas", 0) + sum(1 for x in m.get("lista") or [] if int(x.get("cobro", 0) or 0) > 0)
            self.son("dinero", cat="interfaz")
        if dicho:
            self.decir(" ".join(dicho))

    def _est_parar(self):
        c = getattr(self, "_est_publico", None)
        if c is not None:
            c.parar()
        self._est_publico = None
