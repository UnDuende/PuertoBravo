"""Esquema del editor para los juegos de mesa, el karaoke, los torneos y el modo de guardar (1.8.3; data/datos/ocio_mesa.json;
juego/ocio_mesa.py, mesa_ajedrez.py, karaoke.py, torneos.py y guardar_escaso.py): sus números y frases, los juegos con sus
reglas y dónde se juegan, los rivales y sus caracteres, las canciones del karaoke, los torneos con su calendario y los sitios
donde se guarda durmiendo, y el bingo de los casinos. Añade además al lugar los campos «tiene karaoke» y «juegos de mesa que hay aquí»."""
from juego.i18n import tr
from juego import bingo, guardar_escaso, karaoke, ocio_mesa, torneos


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_G_CAR = tr("Cartas")
_G_PAR = tr("Parchís")
_G_AJE = tr("Ajedrez")
_G_NIV = tr("Niveles")
_G_PAS = tr("Al acabar")
_G_KAR = tr("Karaoke")
_G_TOR = tr("Torneos")
_G_PES = tr("Concurso de pesca")
_G_TRU = tr("Truco, chinchón, escoba y guerra")
_G_BIN = tr("Bingo")

# clave: (etiqueta, grupo, ayuda, mínimo, máximo)
_NUM_MESA = {
    "brisca_cartas": (tr("Brisca: cartas en la mano"), _G_CAR, "", 1, 9),
    "tute_cartas": (tr("Tute: cartas en la mano"), _G_CAR, tr("A dos. Siempre queda mazo con su muestra."), 3, 19),
    "mus_tantos": (tr("Mus: tantos para ganar la partida"), _G_CAR, tr("De serie, cuarenta."), 5, 200),
    "mus_envite": (tr("Mus: tantos de un envite"), _G_CAR, "", 1, 20),
    "mus_simulaciones": (tr("Mus: manos de prueba que juega cada rival para decidir"), _G_CAR, tr("Más, juegan mejor y tardan más."), 8, 400),
    "parchis_fichas": (tr("Parchís: fichas de cada jugador"), _G_PAR, tr("Con menos, partidas más cortas."), 1, 4),
    "parchis_comer": (tr("Parchís: casillas que se cuentan al comer"), _G_PAR, "", 0, 60),
    "parchis_meta": (tr("Parchís: casillas que se cuentan al llegar a la meta"), _G_PAR, "", 0, 60),
    "parchis_seis_siete": (tr("Parchís: con todas fuera, el seis cuenta siete"), _G_PAR, tr("1 sí, 0 no."), 0, 1),
    "error_facil": (tr("Jugadas al azar de un rival fácil, por ciento"), _G_NIV, tr("En las cartas y el parchís."), 0, 100),
    "error_normal": (tr("Jugadas al azar de un rival normal, por ciento"), _G_NIV, "", 0, 100),
    "error_dificil": (tr("Jugadas al azar de un rival difícil, por ciento"), _G_NIV, "", 0, 100),
    "ajedrez_prof_facil": (tr("Ajedrez: jugadas que piensa por delante un rival fácil"), _G_AJE, "", 1, 5),
    "ajedrez_prof_normal": (tr("Ajedrez: jugadas que piensa por delante un rival normal"), _G_AJE, "", 1, 5),
    "ajedrez_prof_dificil": (tr("Ajedrez: jugadas que piensa por delante un rival difícil"), _G_AJE, tr("Con más de cuatro puede tardar."), 1, 6),
    "ajedrez_segundos": (tr("Ajedrez: segundos como mucho que piensa el rival"), _G_AJE, "", 0.1, 10),
    "ajedrez_error_facil": (tr("Ajedrez: jugadas al azar de un rival fácil, por ciento"), _G_AJE, "", 0, 100),
    "ajedrez_error_normal": (tr("Ajedrez: jugadas al azar de un rival normal, por ciento"), _G_AJE, "", 0, 100),
    "ajedrez_error_dificil": (tr("Ajedrez: jugadas al azar de un rival difícil, por ciento"), _G_AJE, "", 0, 100),
    "ajedrez_pausa": (tr("Ajedrez: segundos que espera el rival antes de mover"), _G_AJE, tr("Para que dé tiempo a oír tu jugada."), 0, 10),
    "horas_brisca": (tr("Horas que pasan en una brisca"), _G_PAS, "", 0, 6),
    "horas_tute": (tr("Horas que pasan en un tute"), _G_PAS, "", 0, 6),
    "horas_mus": (tr("Horas que pasan en un mus"), _G_PAS, "", 0, 8),
    "horas_parchis": (tr("Horas que pasan en un parchís"), _G_PAS, "", 0, 6),
    "horas_ajedrez": (tr("Horas que pasan en un ajedrez"), _G_PAS, "", 0, 6),
    "animo_gana": (tr("Ánimo que sube al ganar"), _G_PAS, "", 0, 50),
    "animo_familia": (tr("Ánimo que sube al jugar con tu familia, aunque pierdas"), _G_PAS, "", 0, 50),
    "afinidad": (tr("Afinidad que se gana con tu pareja o quien va contigo"), _G_PAS, "", 0, 50),
    "amistad": (tr("Amistad que se gana con un amigo"), _G_PAS, "", 0, 50),
    "carino_hijo": (tr("Cariño que se gana con un hijo"), _G_PAS, "", 0, 50),
    "comenta_prob": (tr("Probabilidad de que el rival comente una jugada, por ciento"), _G_PAS, tr("Con cero, los rivales solo hablan al final."), 0, 100),
    "rivales_dia": (tr("Rivales de cada juego en el local cada día"), _G_PAS, "", 1, 12),
    "truco_tantos": (tr("Truco: tantos para ganar la partida"), _G_TRU, tr("De serie, treinta; a quince, partidas más cortas."), 5, 100),
    "truco_simulaciones": (tr("Truco: manos de prueba que juega el rival para decidir si canta o quiere"), _G_TRU, tr("Más, juega mejor y tarda más."), 5, 400),
    "chinchon_limite": (tr("Chinchón: puntos con los que se queda eliminado quien los pasa"), _G_TRU, tr("De serie, cien."), 10, 500),
    "chinchon_cierre": (tr("Chinchón: puntos sueltos como mucho para cerrar"), _G_TRU, tr("De serie, cinco."), 0, 30),
    "chinchon_menos_diez": (tr("Chinchón: lo que resta cerrar con todo ligado"), _G_TRU, "", 0, 50),
    "chinchon_gana": (tr("Chinchón: siete seguidas del mismo palo ganan la partida"), _G_TRU, tr("1 sí, 0 no: entonces cuentan como cerrar con todo ligado."), 0, 1),
    "chinchon_colocar": (tr("Chinchón: los demás colocan sus sueltas en las jugadas de quien cierra"), _G_TRU, tr("1 sí, 0 no."), 0, 1),
    "escoba_tantos": (tr("Escoba: tantos para ganar la partida"), _G_TRU, tr("De serie, veintiuno."), 3, 100),
    "guerra_as_alto": (tr("Guerra: el as es la carta más alta"), _G_TRU, tr("1 sí; 0, el as es la más baja y el rey la más alta."), 0, 1),
    "guerra_boca_abajo": (tr("Guerra: cartas que se ponen boca abajo en cada guerra"), _G_TRU, tr("Antes de destapar la que la decide."), 0, 5),
    "guerra_manos": (tr("Guerra: manos como mucho; luego gana quien tenga más cartas"), _G_TRU, "", 20, 5000),
    "horas_truco": (tr("Horas que pasan en un truco"), _G_PAS, "", 0, 6),
    "horas_chinchon": (tr("Horas que pasan en un chinchón"), _G_PAS, "", 0, 6),
    "horas_escoba": (tr("Horas que pasan en una escoba"), _G_PAS, "", 0, 6),
    "horas_guerra": (tr("Horas que pasan en una guerra"), _G_PAS, "", 0, 6),
}
_NUM_BINGO = {
    "cartones_max": (tr("Cartones que puedes comprar como mucho"), _G_BIN, "", 1, 5),
    "rivales_min": (tr("Cartones de la sala, como poco"), _G_BIN, tr("Además de los tuyos. Con más, la línea y el bingo salen antes y el premio es mayor."), 0, 500),
    "rivales_max": (tr("Cartones de la sala, como mucho"), _G_BIN, "", 0, 500),
    "pct_linea": (tr("La línea se lleva, por ciento de lo pagado por todos los cartones"), _G_BIN, "", 0, 100),
    "pct_bingo": (tr("El bingo se lleva, por ciento de lo pagado por todos los cartones"), _G_BIN, tr("Lo que falta hasta cien se lo queda la casa."), 1, 100),
    "segundos_bola": (tr("Segundos entre una bola y la siguiente"), _G_BIN, "", 1, 30),
    "reaccion": (tr("Segundos que tarda la sala en cantar lo que tiene"), _G_BIN, tr("El tiempo que tienes para cantar antes que nadie."), 0, 20),
    "pausa_inicio": (tr("Segundos hasta la primera bola"), _G_BIN, "", 0, 30),
    "horas": (tr("Horas que pasan en una partida de bingo"), _G_BIN, "", 0, 4),
    "animo_gana": (tr("Ánimo que sube al ganar algo"), _G_BIN, "", 0, 50),
}
_FRASES_BINGO = {
    "frases_bola": (tr("El locutor canta una bola"), "{n}"), "frases_linea_rival": (tr("Alguien de la sala canta línea"), "{quien}"),
    "frases_bingo_rival": (tr("Alguien de la sala canta bingo"), "{quien}"), "frases_falso": (tr("Cantas sin tenerlo"), ""),
}
_LISTAS_BINGO = {
    "precios": (tr("Precios del cartón"), tr("Una cantidad por línea: cada una es una sala.")),
    "tipos": (tr("Tipos de lugar con bingo"), tr("Uno por línea, con el nombre interno del tipo: casino...")),
    "lugares": (tr("Lugares sueltos con bingo"), tr("Identificadores, uno por línea.")),
    "quienes": (tr("Quién canta en la sala"), tr("Uno por línea, dicho como «una señora de la tercera fila»: hombres y mujeres.")),
}
_FRASES_MESA = {
    "frases_hijo_gana": (tr("Te gana un hijo"), "{n}, {o}"), "frases_hijo_pierde": (tr("Le ganas a un hijo"), "{n}, {o}"),
    "frases_amigo_gana": (tr("Te gana un amigo"), "{n}"), "frases_amigo_pierde": (tr("Le ganas a un amigo"), "{n}"),
    "frases_pareja_gana": (tr("Te gana tu pareja o quien va contigo"), "{n}"), "frases_pareja_pierde": (tr("Le ganas a tu pareja o a quien va contigo"), "{n}"),
    "frases_sena": (tr("Mus: la seña de tu compañero"), "{sena}"), "frases_sin_sena": (tr("Mus: tu compañero no hace seña"), ""),
}
_NUM_KARAOKE = {
    "precio": (tr("Lo que cuesta cada canción"), _G_KAR, "", 0, 1000),
    "ventana": (tr("Segundos para acertar cada nota"), _G_KAR, tr("Con el tiempo de más de Opciones, más; nunca más que un pulso."), 0.1, 3),
    "aplausos_pct": (tr("Aciertos para los aplausos, por ciento"), _G_KAR, "", 0, 100),
    "abucheos_pct": (tr("Por debajo de estos aciertos, abucheos, por ciento"), _G_KAR, "", 0, 100),
    "animo": (tr("Ánimo que sube"), _G_KAR, tr("Más cuanto mejor cantas."), 0, 50),
    "afinidad": (tr("Afinidad con quien va contigo"), _G_KAR, "", 0, 50),
    "horas": (tr("Horas que pasan en cada canción"), _G_KAR, "", 0, 3),
    "cuenta": (tr("Pulsos de entrada antes de la primera nota"), _G_KAR, "", 0, 16),
    "resolver": (tr("Se resuelve solo con los minijuegos de reflejos resueltos"), _G_KAR, tr("1 sí, 0 no."), 0, 1),
}
_FRASES_KARAOKE = {"frases_bien": (tr("Te aplauden"), ""), "frases_regular": (tr("Ni bien ni mal"), ""), "frases_mal": (tr("Te abuchean"), ""),
                   "frases_companero": (tr("Quien va contigo"), "{n}"), "frases_resuelto": (tr("Se canta sola"), "")}
_LISTAS_KARAOKE = {"lugares": (tr("Lugares con karaoke"), tr("Identificadores de lugares, uno por línea. Un lugar también lo dice en su campo «tiene karaoke».")),
                   "tipos": (tr("Tipos de lugar con karaoke"), tr("Uno por línea, con el nombre interno del tipo: bar, taberna...")),}
_NUM_TORNEOS = {
    "anuncio_hora": (tr("Hora a la que la radio anuncia los torneos del día"), _G_TOR, "", 0, 23),
    "abierto_horas": (tr("Horas que está abierto un torneo desde su hora"), _G_TOR, "", 0.5, 12),
    "factor_pocos": (tr("Con pocos torneos, multiplica los días entre uno y otro"), _G_TOR, "", 1, 10),
    "factor_muchos": (tr("Con muchos torneos, multiplica los días entre uno y otro"), _G_TOR, "", 0.1, 1),
    "periodo_minimo": (tr("Días como mínimo entre dos ediciones"), _G_TOR, "", 1, 30),
    "animo_campeon": (tr("Ánimo que sube al ser campeón"), _G_TOR, "", 0, 50),
    "historial": (tr("Campeones que se apuntan en el tablón"), _G_TOR, "", 1, 200),
    "habilidad_facil": (tr("Billar y dardos: habilidad de un rival fácil"), _G_TOR, "", 0, 100),
    "habilidad_normal": (tr("Billar y dardos: habilidad de un rival normal"), _G_TOR, "", 0, 100),
    "habilidad_dificil": (tr("Billar y dardos: habilidad de un rival difícil"), _G_TOR, "", 0, 100),
    "desempate_pct": (tr("En un empate, probabilidad de pasar tú, por ciento"), _G_TOR, "", 0, 100),
    "pesca_segundos": (tr("Pesca: segundos que dura la manga"), _G_PES, "", 10, 600),
    "pesca_ventana": (tr("Pesca: segundos para tirar cuando pican"), _G_PES, "", 0.2, 5),
    "pesca_espera_min": (tr("Pesca: segundos como poco hasta que pican"), _G_PES, "", 0.5, 60),
    "pesca_espera_max": (tr("Pesca: segundos como mucho hasta que pican"), _G_PES, "", 0.5, 60),
    "pesca_kilos_min": (tr("Pesca: kilos del pez más pequeño"), _G_PES, "", 0.05, 50),
    "pesca_kilos_max": (tr("Pesca: kilos del pez más grande"), _G_PES, "", 0.05, 50),
}
_FRASES_TORNEOS = {
    "frases_radio": (tr("La radio anuncia el torneo"), "{torneo}, {hora}, {lugar}, {euros}"),
    "frases_campeon": (tr("Eres campeón"), "{torneo}, {euros}, {el}"),
    "frases_finalista": (tr("Pierdes la final"), "{euros}"),
    "frases_eliminado": (tr("Quedas eliminado"), "{ronda}"),
    "frases_ronda": (tr("Empieza una ronda"), "{ronda}, {rondas}, {rival}"),
    "frases_no_presentado": (tr("No fuiste a tu torneo"), "{torneo}"),
}
_NUM_GUARDAR = {"tienda_campana": (tr("La tienda de campaña cuenta como sitio para guardar"), tr("Guardar"), tr("1 sí, 0 no. Con el modo de los sitios contados."), 0, 1)}
_FRASES_GUARDAR = {"frases_guardada": (tr("Se guarda al despertar"), ""), "frases_no_casa": (tr("No se puede guardar: solo en casa"), ""),
                   "frases_no_sitios": (tr("No se puede guardar: en casa y en los sitios"), ""), "frases_aviso": (tr("Aviso del modo exigente"), "")}
_LISTAS_GUARDAR = {"tipos_sitios": (tr("Tipos de lugar donde se guarda durmiendo"), tr("Con el modo de los sitios contados. Uno por línea: hotel...")),
                   "lugares_sitios": (tr("Lugares sueltos donde se guarda durmiendo"), tr("Identificadores, uno por línea."))}
_ENTEROS = {"brisca_cartas", "tute_cartas", "mus_tantos", "mus_envite", "mus_simulaciones", "parchis_fichas", "parchis_comer", "parchis_meta", "parchis_seis_siete",
            "error_facil", "error_normal", "error_dificil", "ajedrez_prof_facil", "ajedrez_prof_normal", "ajedrez_prof_dificil", "ajedrez_error_facil",
            "ajedrez_error_normal", "ajedrez_error_dificil", "animo_gana", "animo_familia", "afinidad", "amistad", "carino_hijo", "comenta_prob", "rivales_dia",
            "precio", "aplausos_pct", "abucheos_pct", "animo", "cuenta", "resolver",
            "truco_tantos", "truco_simulaciones", "chinchon_limite", "chinchon_cierre", "chinchon_menos_diez", "chinchon_gana", "chinchon_colocar", "escoba_tantos",
            "guerra_as_alto", "guerra_boca_abajo", "guerra_manos", "cartones_max", "rivales_min", "rivales_max", "pct_linea", "pct_bingo", "animo_gana", "anuncio_hora", "periodo_minimo", "animo_campeon", "historial",
            "habilidad_facil", "habilidad_normal", "habilidad_dificil", "desempate_pct", "pesca_segundos", "tienda_campana"}


def _campos(aj, numeros, frases=None, listas=None):
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, grupo, ayuda, minimo, maximo = numeros[k]
        campos.append(c(k, e, "entero" if k in _ENTEROS else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=grupo,
                        defecto=int(serie) if float(serie).is_integer() else serie))
    for k in aj._l:
        if listas and k in listas:
            e, ayuda = listas[k]
            campos.append(c(k, e, "textos", ayuda, grupo=tr("Listas")))
            continue
        e, huecos = frases[k]
        campos.append(c(k, e, "textos", (tr("Una por línea; se dice una al azar. ") + (tr("Huecos: ") + huecos + "." if huecos else "")).strip(), grupo=tr("Frases")))
    return campos


JUEGOS = [("brisca", tr("Brisca")), ("tute", tr("Tute")), ("mus", tr("Mus")), ("parchis", tr("Parchís")), ("ajedrez", tr("Ajedrez")),
          ("truco", tr("Truco (juego de cartas)")), ("chinchon", tr("Chinchón")), ("escoba", tr("Escoba")), ("guerra", tr("La guerra"))]
JUEGOS_TORNEO_BASE = JUEGOS[:5]
NIVELES = [("facil", tr("Fácil")), ("normal", tr("Normal")), ("dificil", tr("Difícil"))]
JUEGOS_TORNEO = JUEGOS_TORNEO_BASE + [("billar", tr("Billar")), ("dardos", tr("Dardos")), ("pesca", tr("Pesca"))]
_FR = tr("Una por línea; se dice una al azar. Huecos: {n} el nombre, {o} lo que cambia si es hombre o mujer, [o|a] lo que cambia según tu protagonista.")

ESQUEMAS = {
    "ajuste_ocio_mesa": {"titulo": tr("Juegos de mesa: números y frases"),
                         "resumen": lambda d: tr("Mus a {m} tantos, tute con {t} cartas").format(m=d.get("mus_tantos", 40), t=d.get("tute_cartas", 8)),
                         "campos": _campos(ocio_mesa.AJ, _NUM_MESA, _FRASES_MESA)},
    "juego_mesa": {"titulo": tr("Juego de mesa"), "resumen": lambda d: tr("{n}: en {t}").format(n=d.get("nombre", d.get("id", "?")), t=", ".join(d.get("tipos", []) + d.get("lugares", [])) or "?"), "campos": [
        c("id", tr("Juego"), "opcion", tr("Cuál de los juegos de mesa es. Con el identificador de uno del juego, tu mod lo cambia: dónde se juega, las apuestas y las reglas."), ops=JUEGOS, req=True),
        c("nombre", tr("Nombre"), req=True),
        c("tipos", tr("Tipos de lugar donde se juega"), "textos", tr("Uno por línea, con el nombre interno del tipo: bar, taberna o casino.")),
        c("lugares", tr("Lugares sueltos donde se juega"), "refs", tr("Además de los de esos tipos. Un lugar también puede decirlo en su campo de juegos de mesa."), ref="lugar"),
        c("apuestas", tr("Apuestas que se ofrecen"), "textos", tr("Una cantidad por línea. Con cero, se puede jugar sin apostar.")),
        c("casa", tr("Se juega en casa con tu familia"), "si_no", tr("Con tu pareja, tus hijos o un amigo, sin dinero.")),
        c("ayuda", tr("Explicación corta"), "largo", tr("Lo que se oye con F1 sobre la opción.")),
        c("reglas", tr("Reglas"), "largo", tr("Las reglas enteras, como se juegan en el juego: las dice «Explicar las reglas»."))]},
    "rival_mesa": {"titulo": tr("Rival de los juegos de mesa"), "resumen": lambda d: tr("{n}, {c}: nivel {v}").format(n=d.get("nombre", "?"), c=d.get("caracter", "?"), v=d.get("nivel", "normal")), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True),
        c("genero", tr("Cómo se le habla"), "opcion", "", ops=[("h", tr("En masculino")), ("m", tr("En femenino"))], defecto="h"),
        c("nivel", tr("Nivel"), "opcion", tr("Fácil se equivoca a menudo; difícil, casi nunca. La opción del nivel de los rivales puede fijar uno para todos."), ops=NIVELES, defecto="normal"),
        c("caracter", tr("Carácter"), "texto", tr("El identificador de uno de los caracteres de los juegos de mesa: dice sus frases. Sin él, amistoso.")),
        c("juegos", tr("Juegos a los que juega"), "textos", tr("Uno por línea: brisca, tute, mus, parchis, ajedrez, truco, chinchon, escoba o guerra. Sin ninguno, a todos.")),
        c("saludo", tr("Lo que dice al retarle"), "largo")]},
    "caracter_mesa": {"titulo": tr("Carácter de un rival de mesa"), "resumen": lambda d: d.get("nombre", d.get("id", "?")), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("amistoso es el de tu pareja, tus amigos y tus hijos mayores; nino, el de los pequeños.")),
        c("nombre", tr("Cómo se dice"), req=True, ayuda=tr("Se dice al retarle: «Pili, con picardía, nivel normal».")),
        c("frases_saludo", tr("Al sentarse"), "textos", _FR), c("frases_buena", tr("Cuando le sale bien una jugada"), "textos", _FR),
        c("frases_mala", tr("Cuando le sale mal"), "textos", _FR), c("frases_gana", tr("Cuando gana la partida"), "textos", _FR),
        c("frases_pierde", tr("Cuando pierde la partida"), "textos", _FR), c("frases_envite", tr("Mus: al envidar o echar un órdago"), "textos", _FR)]},
    "ajuste_karaoke": {"titulo": tr("Karaoke: números, frases y dónde hay"),
                       "resumen": lambda d: tr("{p} euros la canción, aplausos desde el {a} por ciento").format(p=d.get("precio", 2), a=d.get("aplausos_pct", 70)),
                       "campos": _campos(karaoke.AJ, _NUM_KARAOKE, _FRASES_KARAOKE, _LISTAS_KARAOKE)},
    "cancion_karaoke": {"titulo": tr("Canción del karaoke"), "resumen": lambda d: tr("{n}, {e}: {b} pulsos por minuto").format(n=d.get("nombre", "?"), e=d.get("estilo", ""), b=d.get("bpm", 100)), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True, ayuda=tr("Inventado: no pongas canciones de verdad.")),
        c("estilo", tr("Estilo"), ayuda=tr("Se dice al elegirla: rumba, balada, rock...")),
        c("base", tr("Base"), "ref", tr("El sonido que suena en bucle: karaoke_base_1 (rumba, 100), karaoke_base_2 (balada, 76) o karaoke_base_3 (rock, 126), o uno de tu mod."), ref="sonido"),
        c("bpm", tr("Pulsos por minuto"), "entero", tr("Tiene que ser el de la base, para que las notas vayan a tiempo."), minimo=30, maximo=240, defecto=100),
        c("pulsos", tr("Pulsos de la canción"), "entero", tr("Sin patrón, cuántas notas o silencios tiene."), minimo=8, maximo=400, defecto=32),
        c("patron", tr("Patrón de notas"), "texto", tr("Una letra por pulso: I izquierda, C centro, D derecha y guion para un silencio. Vacío, al azar.")),
        c("densidad", tr("Notas, por ciento de los pulsos"), "entero", tr("Sin patrón."), minimo=10, maximo=100, defecto=60)]},
    "ajuste_torneos": {"titulo": tr("Torneos: números y frases"),
                       "resumen": lambda d: tr("La radio a las {h}, abiertos {a} horas").format(h=d.get("anuncio_hora", 9), a=d.get("abierto_horas", 3)),
                       "campos": _campos(torneos.AJ, _NUM_TORNEOS, _FRASES_TORNEOS)},
    "torneo": {"titulo": tr("Torneo"), "resumen": lambda d: tr("{n}: cada {c} días a las {h}").format(n=d.get("nombre", "?"), c=d.get("cada_dias", 7), h=d.get("hora", 18)), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True),
        c("juego", tr("Juego"), "opcion", "", ops=JUEGOS_TORNEO, req=True, defecto="mus"),
        c("lugares", tr("Lugares donde se juega"), "refs", tr("Allí se juega el día que toca; el tablón de cualquier bar lo anuncia."), ref="lugar"),
        c("tipos", tr("Tipos de lugar donde se juega"), "textos", tr("Uno por línea, además de los lugares sueltos.")),
        c("cada_dias", tr("Cada cuántos días se celebra"), "entero", tr("Con la opción de pocos o muchos torneos, más o menos."), minimo=1, maximo=365, defecto=7),
        c("hora", tr("Hora"), "entero", "", minimo=0, maximo=23, defecto=18),
        c("inscripcion", tr("Inscripción"), "entero", "", minimo=0, maximo=100000),
        c("rondas", tr("Rondas a eliminatoria"), "entero", tr("En la pesca, una sola manga."), minimo=1, maximo=8, defecto=3),
        c("jugadores", tr("Parchís: jugadores en cada mesa"), "entero", "", minimo=2, maximo=4),
        c("rivales", tr("Pesca: pescadores rivales"), "entero", "", minimo=1, maximo=12),
        c("parejas", tr("Brisca: por parejas"), "si_no", ""),
        c("premios", tr("Premios: campeón y finalista"), "textos", tr("Una cantidad por línea.")),
        c("desc", tr("Descripción"), "largo")]},
    "ajuste_bingo": {"titulo": tr("Bingo: números, frases y dónde hay"),
                     "resumen": lambda d: tr("La línea, {l} por ciento; el bingo, {b} por ciento").format(l=d.get("pct_linea", 15), b=d.get("pct_bingo", 55)),
                     "campos": _campos(bingo.AJ, _NUM_BINGO, _FRASES_BINGO, _LISTAS_BINGO)},
    "ajuste_guardar": {"titulo": tr("Guardar la partida: sitios y frases del modo exigente"), "resumen": lambda d: ", ".join(d.get("tipos_sitios", [])) or "?",
                       "campos": _campos(guardar_escaso.AJ, _NUM_GUARDAR, _FRASES_GUARDAR, _LISTAS_GUARDAR)},
}
SECCIONES = [("ocio_mesa", tr("Juegos de mesa: números y frases"), "ajuste_ocio_mesa"), ("juegos_mesa", tr("Juegos de mesa: cuáles, dónde y sus reglas"), "juego_mesa"),
             ("rivales_mesa", tr("Juegos de mesa: rivales y su nivel"), "rival_mesa"), ("caracteres_mesa", tr("Juegos de mesa: caracteres y sus frases"), "caracter_mesa"),
             ("karaoke", tr("Karaoke: números, frases y dónde hay"), "ajuste_karaoke"), ("canciones_karaoke", tr("Karaoke: canciones"), "cancion_karaoke"),
             ("ajustes_torneos", tr("Torneos: números y frases"), "ajuste_torneos"), ("torneos", tr("Torneos: calendario, sitios y premios"), "torneo"),
             ("guardar_partida", tr("Guardar la partida: sitios y frases del modo exigente"), "ajuste_guardar"),
             ("bingo", tr("Bingo: números, frases y dónde hay"), "ajuste_bingo")]
CAMPOS_LUGAR = [
    c("karaoke", tr("Tiene karaoke"), "si_no", tr("Con la opción del karaoke, aquí se canta.")),
    c("mesa", tr("Juegos de mesa que hay aquí"), "textos", tr("Además de los que van con su tipo de lugar. Uno por línea: brisca, tute, mus, parchis, ajedrez, truco, chinchon, escoba o guerra.")),
]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    lugar = esquemas.get("lugar")
    if lugar is not None:
        for cp in CAMPOS_LUGAR:
            if not any(x["k"] == cp["k"] for x in lugar["campos"]):
                lugar["campos"].append(dict(cp))
    pos = next((k for k, x in enumerate(secciones) if x[0] == "pruebas_deportivas"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
