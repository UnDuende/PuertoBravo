"""Esquema del editor para el tiempo libre (versión 1.8.0): los números y las frases, los juegos y dónde se juegan, los
rivales con su carácter, la diana, el golf, las mesas de póquer, los caballos, la caza con sus licencias y las carreras
deportivas. También los tipos de lugar nuevos y los campos que se añaden al lugar."""
from juego.i18n import tr
from juego.ocio import AJ


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


# clave: (etiqueta, pestaña, ayuda, mínimo, máximo)
_NUMEROS = {
    "punteria_paso": (tr("Cuánto se mueve la mira con cada pulsación"), tr("Puntería"), tr("La mira va de menos uno a uno. Si la zona es pequeña, el paso se acorta solo."), 0.01, 0.5),
    "punteria_tolerancia": (tr("Margen para dar por buena la puntería"), tr("Puntería"), tr("Dentro de él suena el toque doble. Más grande, más fácil."), 0.01, 0.5),
    "punteria_ping": (tr("Segundos entre tono y tono de la mira"), tr("Puntería"), "", 0.1, 2),
    "barrido_velocidad": (tr("Velocidad del barrido de la fuerza"), tr("Puntería"), tr("Recorridos completos por segundo. Más alto, más difícil."), 0.1, 3),
    "barrido_tolerancia": (tr("Margen para dar por buena la fuerza"), tr("Puntería"), "", 0.01, 0.5),
    "amistad_minima": (tr("Amistad que hace falta para llamar a un amigo"), tr("Rivales"), tr("De 0 a 100. Con cero, cualquiera que te haya dado su número."), 0, 100),
    "amistad_gana": (tr("Amistad que se gana jugando con un amigo"), tr("Rivales"), "", 0, 50),
    "afinidad_gana": (tr("Afinidad que se gana jugando con tu pareja o con quien va contigo"), tr("Rivales"), "", 0, 50),
    "horas_partida": (tr("Horas que pasan en una partida"), tr("Rivales"), tr("En el golf, media hora por hoyo."), 0, 12),
    "billar_bolas": (tr("Billar: bolas de cada jugador antes de la negra"), tr("Billar, dardos y bolos"), "", 1, 7),
    "dardos_rondas": (tr("Dardos: rondas"), tr("Billar, dardos y bolos"), "", 1, 20),
    "dardos_por_ronda": (tr("Dardos: dardos por ronda"), tr("Billar, dardos y bolos"), "", 1, 6),
    "bolos_tiradas": (tr("Bolos: tiradas de la partida"), tr("Billar, dardos y bolos"), "", 1, 10),
    "bolos_pleno_extra": (tr("Bolos: puntos de más por un pleno"), tr("Billar, dardos y bolos"), "", 0, 30),
    "bolos_semipleno_extra": (tr("Bolos: puntos de más por un semipleno"), tr("Billar, dardos y bolos"), "", 0, 30),
    "golf_green": (tr("Golf: metros alrededor del hoyo que son green"), tr("Golf"), tr("En el green solo se usa el putter."), 3, 60),
    "golf_hoyo": (tr("Golf: metros a los que la bola entra en el hoyo"), tr("Golf"), "", 0.3, 5),
    "golf_calle": (tr("Golf: metros a cada lado de la calle"), tr("Golf"), tr("Más allá es rough, o agua si el hoyo la tiene."), 5, 80),
    "golf_desvio": (tr("Golf: metros que se desvía la bola por cada punto de mala puntería, cada cien metros"), tr("Golf"), "", 5, 300),
    "golf_viento_max": (tr("Golf: viento máximo, en kilómetros por hora"), tr("Golf"), "", 0, 80),
    "golf_viento_efecto": (tr("Golf: cuánto hay que compensar el viento más fuerte"), tr("Golf"), tr("En unidades de la mira."), 0, 1),
    "golf_agua_prob": (tr("Golf: probabilidad de caer al agua al salirse, por ciento"), tr("Golf"), tr("En los hoyos con agua."), 0, 100),
    "golf_golpes_tope": (tr("Golf: golpes sobre el par tras los que se recoge la bola"), tr("Golf"), "", 1, 10),
    "tenis_juegos": (tr("Tenis: juegos para ganar el partido"), tr("Tenis y pulsos"), "", 1, 6),
    "tenis_ventana": (tr("Tenis: segundos que tienes para golpear tras el bote"), tr("Tenis y pulsos"), tr("Más, más fácil."), 0.15, 2),
    "tenis_viaje": (tr("Tenis: segundos que tarda la pelota en llegar"), tr("Tenis y pulsos"), "", 0.4, 3),
    "pulso_ritmo": (tr("Pulsos: segundos entre golpe y golpe del ritmo"), tr("Tenis y pulsos"), "", 0.25, 2),
    "pulso_ventana": (tr("Pulsos: margen para pulsar a tiempo, en segundos"), tr("Tenis y pulsos"), "", 0.05, 0.5),
    "pulso_empuje": (tr("Pulsos: lo que empujas en cada pulsación a tiempo"), tr("Tenis y pulsos"), tr("De cero, el centro, a uno, la mesa."), 0.01, 0.5),
    "pulso_rival": (tr("Pulsos: lo que empuja el rival por segundo"), tr("Tenis y pulsos"), "", 0.01, 0.5),
    "pulso_gimnasio": (tr("Pulsos: cuánto ayuda el gimnasio, por ciento"), tr("Tenis y pulsos"), tr("Con la salud máxima a tope, empujas eso de más."), 0, 300),
    "poquer_rivales": (tr("Póquer: rivales en una mesa que no lo diga"), tr("Póquer y caballos"), "", 1, 7),
    "poquer_simulaciones": (tr("Póquer: manos de prueba que juega cada rival para decidir"), tr("Póquer y caballos"), tr("Más, juegan mejor y tardan más."), 5, 400),
    "caballos_corredores": (tr("Caballos: corredores en cada carrera"), tr("Póquer y caballos"), "", 2, 12),
    "caballos_carreras_dia": (tr("Caballos: carreras al día en cada sitio"), tr("Póquer y caballos"), "", 1, 12),
    "caballos_margen": (tr("Caballos: lo que se queda la casa de las cuotas, por ciento"), tr("Póquer y caballos"), "", 0, 60),
    "caballos_duracion": (tr("Caballos: segundos que dura una carrera"), tr("Póquer y caballos"), "", 10, 180),
    "caballos_colocado": (tr("Caballos: lo que paga a colocado, por ciento de la cuota a ganador"), tr("Póquer y caballos"), "", 5, 100),
    "caza_segundos": (tr("Caza: segundos que dura una jornada"), tr("Caza"), "", 30, 900),
    "caza_horas": (tr("Caza: horas que pasan en una jornada"), tr("Caza"), "", 0, 12),
    "caza_dias_estacion": (tr("Caza: días que dura cada estación"), tr("Caza"), tr("Las estaciones van una tras otra desde el primer día de la partida."), 1, 120),
    "caza_alquiler": (tr("Caza: alquiler de la escopeta, si no traes arma"), tr("Caza"), "", 0, 10000),
    "caza_cartuchos": (tr("Caza: cartuchos que trae la escopeta alquilada"), tr("Caza"), "", 1, 50),
    "caza_guarda_prob": (tr("Caza: probabilidad de que te vea el guarda, por ciento"), tr("Caza"), tr("Si cazas sin licencia, en veda o una especie protegida."), 0, 100),
    "caza_multa_licencia": (tr("Caza: multa por cazar sin licencia"), tr("Caza"), "", 0, 100000),
    "caza_multa_veda": (tr("Caza: multa por cazar en veda"), tr("Caza"), "", 0, 100000),
    "caza_multa_protegida": (tr("Caza: multa por cazar una especie protegida"), tr("Caza"), "", 0, 100000),
    "caza_cada": (tr("Caza: segundos entre un animal y el siguiente, más o menos"), tr("Caza"), "", 1, 120),
    "caza_acercarse": (tr("Caza: metros que te acercas con cada paso"), tr("Caza"), "", 1, 50),
    "caza_giro": (tr("Caza: grados que te giras con cada pulsación"), tr("Caza"), "", 5, 90),
    "caza_reclamo_espera": (tr("Caza: segundos que dura el efecto del reclamo"), tr("Caza"), "", 1, 120),
    "caza_calidad_max": (tr("Caza: estrellas de la mejor pieza"), tr("Caza"), tr("La calidad de cada pieza va de una a estas estrellas, según lo centrado y lo cerca del tiro."), 1, 10),
    "caza_calidad_venta": (tr("Caza: cuánto sube lo que pagan por cada estrella de más, por ciento"), tr("Caza"), "", 0, 100),
    "caza_despiece_horas": (tr("Caza: horas que se tarda como poco en despiezar"), tr("Caza"), tr("Aunque sea una perdiz."), 0.25, 12),
    "caza_despiece_kg_hora": (tr("Caza: kilos de carne que se despiezan en una hora"), tr("Caza"), tr("Un ciervo de cincuenta kilos, con treinta, son casi dos horas."), 1, 500),
    "caza_despiece_mejora": (tr("Caza: cuánto sube lo que pagan por una pieza despiezada, por ciento"), tr("Caza"), "", 0, 200),
    "prueba_escala": (tr("Carreras: segundos de carrera que pasan en cada segundo de juego"), tr("Carreras deportivas"), tr("Con cuarenta, diez kilómetros a pie son poco más de un minuto."), 1, 300),
    "prueba_sprint_seg": (tr("Carreras: segundos que dura apretar o aflojar"), tr("Carreras deportivas"), "", 1, 20),
    "prueba_sprint_aguante": (tr("Carreras: fuerzas que gasta apretar, por ciento"), tr("Carreras deportivas"), "", 1, 100),
    "prueba_respirar_cada": (tr("Carreras: brazadas entre respiración y respiración"), tr("Carreras deportivas"), "", 1, 12),
    "prueba_aviso_cada": (tr("Carreras: segundos entre aviso y aviso de cómo vas"), tr("Carreras deportivas"), "", 3, 120),
    "ritmo_correr": (tr("Carreras: segundos ideales entre zancada y zancada"), tr("Carreras deportivas"), "", 0.1, 2),
    "ritmo_bici": (tr("Carreras: segundos ideales entre pedalada y pedalada"), tr("Carreras deportivas"), "", 0.1, 2),
    "ritmo_nadar": (tr("Carreras: segundos ideales entre brazada y brazada"), tr("Carreras deportivas"), "", 0.1, 2),
    "vel_correr": (tr("Carreras: metros por segundo corriendo a tope"), tr("Carreras deportivas"), "", 1, 15),
    "vel_bici": (tr("Carreras: metros por segundo en bici a tope"), tr("Carreras deportivas"), "", 2, 30),
    "vel_nadar": (tr("Carreras: metros por segundo nadando a tope"), tr("Carreras deportivas"), "", 0.3, 5),
}
_ENTEROS = ("amistad_minima", "amistad_gana", "afinidad_gana", "billar_bolas", "dardos_rondas", "dardos_por_ronda", "bolos_tiradas", "bolos_pleno_extra",
            "bolos_semipleno_extra", "golf_agua_prob", "golf_golpes_tope", "tenis_juegos", "poquer_rivales", "poquer_simulaciones", "caballos_corredores",
            "caballos_carreras_dia", "caza_dias_estacion", "caza_alquiler", "caza_cartuchos", "caza_guarda_prob", "caza_multa_licencia", "caza_multa_veda",
            "caza_multa_protegida", "caza_calidad_max", "prueba_respirar_cada")
# clave: (etiqueta, pestaña, huecos)
_FRASES = {
    "frases_amigo_viene": (tr("Un amigo acepta venir a jugar"), tr("Frases"), "{n}"),
    "frases_amigo_no": (tr("Un amigo no puede"), tr("Frases"), "{n}"),
    "frases_pareja_gana": (tr("Te gana tu pareja o quien va contigo"), tr("Frases"), "{n}"),
    "frases_pareja_pierde": (tr("Le ganas a tu pareja o a quien va contigo"), tr("Frases"), "{n}"),
    "frases_rival_gana": (tr("Te gana un rival o un amigo"), tr("Frases"), "{n}"),
    "frases_rival_pierde": (tr("Le ganas a un rival o a un amigo"), tr("Frases"), "{n}"),
    "frases_record": (tr("Mejoras tu marca"), tr("Frases"), ""),
    "frases_record_circuito": (tr("Bates el récord de una prueba"), tr("Frases"), tr("{quien}, de quién era")),
    "frases_caballos_salida": (tr("Salen los caballos"), tr("Frases de los caballos"), tr("{a}, {b} y {c}: los tres primeros")),
    "frases_caballos_medio": (tr("A mitad de carrera"), tr("Frases de los caballos"), tr("{a}, {b} y {c}")),
    "frases_caballos_final": (tr("La recta final"), tr("Frases de los caballos"), tr("{a}, {b} y {c}")),
    "frases_caballos_meta": (tr("La llegada"), tr("Frases de los caballos"), tr("{a}, {b} y {c}")),
    "frases_caza_licencia": (tr("El guarda te pilla sin licencia"), tr("Frases de la caza"), ""),
    "frases_caza_veda": (tr("El guarda te pilla cazando en veda"), tr("Frases de la caza"), ""),
    "frases_caza_protegida": (tr("El guarda te pilla con una especie protegida"), tr("Frases de la caza"), ""),
    "frases_caza_sin_guarda": (tr("No te ha visto nadie"), tr("Frases de la caza"), ""),
    "frases_triatlon_transicion": (tr("Cambio de tramo en un triatlón"), tr("Frases"), tr("{de} y {a}: el tramo que acaba y el que empieza")),
    "estaciones": (tr("Las estaciones del año de caza, en orden"), tr("Caza"), tr("Una por línea. Las presas dicen en cuáles se cazan con estos mismos nombres.")),
    "tipos_venta_caza": (tr("Tipos de lugar que te compran la caza"), tr("Caza"), tr("Uno por línea, con el nombre interno del tipo. El coto la compra siempre.")),
    "troneras": (tr("Billar: troneras a las que se tira"), tr("Billar, dardos y bolos"), tr("Una por línea; cada bola va hacia una al azar.")),
}


def _campos_ajuste():
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in AJ._n.items():
        e, grupo, ayuda, minimo, maximo = _NUMEROS[k]
        campos.append(c(k, e, "entero" if k in _ENTEROS else "decimal", ayuda, minimo=minimo, maximo=maximo,
                        defecto=int(serie) if float(serie).is_integer() else serie, grupo=grupo))
    for k in AJ._l:
        e, grupo, huecos = _FRASES[k]
        ayuda = huecos if not huecos.startswith("{") and huecos else (tr("Una por línea; se dice una al azar. ") + (tr("Huecos: ") + huecos + "." if huecos else "")).strip()
        campos.append(c(k, e, "textos", ayuda, grupo=grupo))
    return campos


TIPOS_NUEVOS = [("bolera", tr("Bolera")), ("club_deportivo", tr("Club deportivo: tenis y carreras deportivas")),
                ("apuestas", tr("Hipódromo o casa de apuestas de caballos")), ("coto", tr("Coto de caza"))]
MODOS = [("correr", tr("A pie")), ("bici", tr("En bici")), ("nadar", tr("A nado"))]

ESQUEMAS = {
    "ajuste_ocio": {"titulo": tr("Tiempo libre: números y frases"),
                    "resumen": lambda d: tr("Dardos a {r} rondas, bolos a {b} tiradas, tenis a {t} juegos").format(r=d.get("dardos_rondas", 5), b=d.get("bolos_tiradas", 5), t=d.get("tenis_juegos", 4)),
                    "campos": _campos_ajuste()},
    "juego_ocio": {"titulo": tr("Juego del tiempo libre"), "resumen": lambda d: tr("{n}: en {t}").format(n=d.get("nombre", d.get("id", "?")), t=", ".join(d.get("tipos", []) + d.get("lugares", [])) or "?"), "campos": [
        c("id", tr("Juego"), "opcion", tr("Cuál de los juegos del tiempo libre es. Con el identificador de uno del juego, tu mod lo cambia: dónde se juega, lo que cuesta y las apuestas."),
          ops=[("billar", tr("Billar")), ("dardos", tr("Dardos")), ("pulsos", tr("Pulsos")), ("poquer", tr("Póquer")), ("bolos", tr("Bolos")), ("golf", tr("Golf")), ("tenis", tr("Tenis")),
               ("caballos", tr("Apuestas de caballos")), ("caza", tr("Caza")), ("pruebas", tr("Carreras deportivas"))], req=True),
        c("nombre", tr("Nombre"), req=True),
        c("tipos", tr("Tipos de lugar donde se juega"), "textos", tr("Uno por línea, con el nombre interno del tipo: bar, taberna, casino, bolera, club_deportivo, apuestas o coto.")),
        c("lugares", tr("Lugares sueltos donde se juega"), "refs", tr("Además de los de esos tipos. Un lugar también puede decirlo en su campo de juegos."), ref="lugar"),
        c("precio", tr("Lo que cuesta jugar"), "entero", tr("La pista, el green o la partida. Se paga al empezar."), minimo=0, maximo=100000),
        c("apuestas", tr("Apuestas que se ofrecen"), "textos", tr("Una cantidad por línea. Con cero, se puede jugar sin apostar.")),
        c("desafio", tr("Se puede retar a los amigos conectados"), "si_no", tr("Jugando con amigos, cada uno juega su partida y gana la mejor marca. En un servidor no.")),
        c("ayuda", tr("Explicación"), "largo", tr("Lo que se oye con la ayuda de la opción."))]},
    "rival_ocio": {"titulo": tr("Rival del tiempo libre"), "resumen": lambda d: tr("{n}, {c}: habilidad {h}").format(n=d.get("nombre", "?"), c=d.get("caracter", "?"), h=d.get("habilidad", 50)), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True),
        c("genero", tr("Cómo se le habla"), "opcion", "", ops=[("h", tr("En masculino")), ("m", tr("En femenino"))], defecto="h"),
        c("caracter", tr("Carácter"), "texto", tr("Una palabra que se dice al retarle: prudente, agresiva, farolero, experta, novato...")),
        c("habilidad", tr("Habilidad, de 0 a 100"), "entero", tr("Lo bien que juega a todo."), minimo=0, maximo=100, defecto=50),
        c("farol", tr("Lo que le gusta ir de farol, de 0 a 100"), "entero", tr("En el póquer: sube sin llevar nada."), minimo=0, maximo=100, defecto=20),
        c("agresividad", tr("Agresividad, de 0 a 100"), "entero", tr("En el póquer sube más; en los dardos tira a las zonas más difíciles."), minimo=0, maximo=100, defecto=40),
        c("fuerza", tr("Fuerza, de 0 a 100"), "entero", tr("En los pulsos. Sin valor, su habilidad."), minimo=0, maximo=100),
        c("juegos", tr("Juegos a los que juega"), "textos", tr("Uno por línea, con su identificador: billar, dardos, pulsos, poquer, bolos, golf, tenis o pruebas. Sin ninguno, a todos.")),
        c("saludo", tr("Lo que dice al retarle"), "largo")]},
    "zona_dardos": {"titulo": tr("Zona de la diana"), "resumen": lambda d: tr("{n}: {p} puntos").format(n=d.get("nombre", "?"), p=d.get("puntos", 0)), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True, ayuda=tr("Como se dice: «Tiras a el triple veinte».")),
        c("puntos", tr("Puntos"), "entero", req=True, minimo=0, maximo=1000),
        c("tolerancia", tr("Tamaño"), "decimal", tr("El margen de la puntería para acertar en ella. Más pequeño, más difícil."), minimo=0.01, maximo=0.5, defecto=0.08)]},
    "palo_golf": {"titulo": tr("Palo de golf"), "resumen": lambda d: tr("{n}: hasta {m} metros").format(n=d.get("nombre", "?"), m=d.get("metros", 0)), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True),
        c("metros", tr("Metros que alcanza a toda fuerza"), "entero", req=True, minimo=1, maximo=400),
        c("precision", tr("Precisión"), "decimal", tr("Multiplica el margen de la puntería: más alto, más fácil de dar recto."), minimo=0.2, maximo=3, defecto=1),
        c("green", tr("Es el putter, para el green"), "si_no", tr("En el green solo se usa este."))]},
    "hoyo_golf": {"titulo": tr("Hoyo de golf"), "resumen": lambda d: tr("{n}: par {p}, {m} metros").format(n=d.get("nombre", "?"), p=d.get("par", 4), m=d.get("metros", 0)), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True),
        c("par", tr("Par"), "entero", req=True, minimo=2, maximo=7, defecto=4),
        c("metros", tr("Metros desde la salida"), "entero", req=True, minimo=30, maximo=800),
        c("agua", tr("Tiene agua"), "si_no", tr("Si te sales de la calle, puede caer al agua: un golpe de castigo.")),
        c("desc", tr("Descripción"), "largo")]},
    "mesa_poquer": {"titulo": tr("Mesa de póquer"), "resumen": lambda d: tr("{n}: ciega de {c}, entrada de {e}").format(n=d.get("nombre", "?"), c=d.get("ciega", 5), e=d.get("entrada", 200)), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True),
        c("tipos", tr("Tipos de lugar donde está"), "textos", tr("Uno por línea: casino o taberna, por ejemplo.")),
        c("lugares", tr("Lugares sueltos donde está"), "refs", ref="lugar"),
        c("ciega", tr("Ciega pequeña"), "entero", tr("La grande es el doble."), req=True, minimo=1, maximo=100000, defecto=5),
        c("entrada", tr("Entrada, en fichas y en euros"), "entero", req=True, minimo=10, maximo=10000000, defecto=200),
        c("rivales", tr("Rivales en la mesa"), "entero", "", minimo=1, maximo=7, defecto=4),
        c("desc", tr("Descripción"), "largo")]},
    "caballo": {"titulo": tr("Caballo de carreras"), "resumen": lambda d: tr("{n}: velocidad {v}").format(n=d.get("nombre", "?"), v=d.get("velocidad", 70)), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True),
        c("velocidad", tr("Velocidad, de 1 a 100"), "entero", tr("Cuanto más rápido, más favorito y menos paga."), minimo=1, maximo=100, defecto=70),
        c("regularidad", tr("Regularidad, de 0 a 100"), "entero", tr("Con poca, tan pronto gana como llega el último; con mucha, remata bien al final."), minimo=0, maximo=100, defecto=60)]},
    "presa_caza": {"titulo": tr("Presa de caza"), "resumen": lambda d: tr("{n}: carne {c}, piel {p}").format(n=d.get("nombre", "?"), c=d.get("carne", 0), p=d.get("piel", 0)), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True, ayuda=tr("En singular y en minúsculas: «un jabalí».")),
        c("genero", tr("Cómo se dice"), "opcion", tr("Para decir bien «un conejo» o «una perdiz»."), ops=[("h", tr("En masculino: un conejo")), ("m", tr("En femenino: una perdiz"))], defecto="h"),
        c("plural", tr("Nombre en plural"), ayuda=tr("En minúsculas: «jabalíes». Sin valor, el del singular.")),
        c("desc", tr("Descripción"), "largo", tr("Se oye con la ayuda de la opción, en el rececho de los animales jefe.")),
        c("estaciones", tr("Estaciones en las que se caza"), "textos", tr("Una por línea, con los nombres de las estaciones de los números y frases. Fuera de ellas está en veda.")),
        c("protegida", tr("Especie protegida"), "si_no", tr("No se caza nunca: es la multa más alta.")),
        c("prob", tr("Lo que abunda"), "entero", tr("Peso al sortear qué animal aparece."), minimo=0, maximo=100, defecto=20),
        c("distancia", tr("Metros a los que suele andar"), "entero", minimo=5, maximo=300, defecto=50),
        c("oido", tr("Oído, de 0 a 100"), "entero", tr("Lo fácil que te oye al acercarte."), minimo=0, maximo=100, defecto=50),
        c("tamano", tr("Tamaño, de 0 a 100"), "entero", tr("Más grande, más fácil de acertar."), minimo=0, maximo=100, defecto=40),
        c("carne", tr("Lo que pagan por su carne"), "entero", minimo=0, maximo=100000),
        c("piel", tr("Lo que pagan por su piel"), "entero", minimo=0, maximo=100000),
        c("kg", tr("Kilos de carne que da"), "decimal", tr("La carne que se aprovecha, no lo que pesa vivo: un jabalí de setenta kilos da unos cuarenta y cinco. Para los guisos y el despiece."),
          minimo=0, maximo=2000),
        c("embiste", tr("Probabilidad de que se te eche encima, por ciento"), "entero", tr("Si la hieres sin abatirla; acorralada al acercarte, menos. Con cero, siempre huye."), minimo=0, maximo=100),
        c("dano", tr("Daño de su embestida"), "entero", tr("Salud que te quita."), minimo=0, maximo=90),
        c("lesion", tr("Lesión que te deja su embestida"), "texto", tr("El identificador de una de las lesiones de los atropellos: herida, costillas, pierna o brazo. Sin valor, solo el golpe.")),
        c("trofeo", tr("Puntos de su trofeo"), "entero", tr("Con cero, no deja trofeo. El coleccionista paga por punto."), minimo=0, maximo=1000),
        c("batida", tr("Sale en las batidas"), "si_no", tr("Caza mayor que levantan los batidores y los perros.")),
        c("jefe", tr("Es un animal jefe"), "si_no", tr("No sale en una jornada normal: solo en su rececho con el guía del coto, y siempre deja trofeo.")),
        c("espera", tr("Días hasta que el guía lo vuelve a localizar"), "entero", tr("Solo para los animales jefe."), minimo=1, maximo=365, defecto=14),
        c("riesgo_sanitario", tr("Riesgo de su carne sin inspeccionar, por ciento"), "entero", tr("Lo que suma a que alguien enferme si se vende o se come sin el control del veterinario: el jabalí, por ejemplo."),
          minimo=0, maximo=100),
        c("sonido", tr("Sonido que hace al moverse"), "ref", tr("Sin valor, un crujido entre los matorrales."), ref="sonido"),
        c("responde_reclamo", tr("Acude al reclamo"), "si_no", tr("Con el reclamo, se acerca y se oye más a menudo.")),
        c("mapas", tr("Solo en estas localidades"), "refs", tr("Sin ninguna, en todos los cotos."), ref="mapa")]},
    "licencia_ocio": {"titulo": tr("Licencia o permiso"), "resumen": lambda d: tr("{n}: {p} euros, {d} días").format(n=d.get("nombre", "?"), p=d.get("precio", 0), d=d.get("dias", 28)), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("La de toda la caza se llama caza.")), c("nombre", tr("Nombre"), req=True),
        c("precio", tr("Precio"), "entero", req=True, minimo=0, maximo=1000000),
        c("dias", tr("Días que vale"), "entero", req=True, minimo=1, maximo=3650, defecto=28),
        c("tipos", tr("Tipos de lugar donde se saca"), "textos", tr("Uno por línea: comisaria, armeria...")),
        c("lugares", tr("Lugares sueltos donde se saca"), "refs", ref="lugar"),
        c("requiere", tr("Hace falta tener antes"), "ref", tr("Otra licencia en regla."), ref="licencia_ocio"),
        c("presas", tr("Presas a las que se refiere"), "refs", tr("Sin ninguna, vale para toda la caza; con alguna, hace falta además para esas."), ref="presa_caza"),
        c("desc", tr("Descripción"), "largo")]},
    "tramo_prueba": {"titulo": tr("Tramo de una prueba"), "resumen": lambda d: tr("{m} metros, {modo}").format(m=d.get("metros", 0), modo=d.get("modo", "?")), "campos": [
        c("modo", tr("Cómo se hace"), "opcion", "", ops=MODOS, req=True, defecto="correr"),
        c("metros", tr("Metros"), "entero", req=True, minimo=50, maximo=200000, defecto=5000)]},
    "prueba_deportiva": {"titulo": tr("Carrera deportiva"), "resumen": lambda d: tr("{n}: inscripción de {i}").format(n=d.get("nombre", "?"), i=d.get("inscripcion", 0)), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True),
        c("tipos", tr("Tipos de lugar donde se inscribe uno"), "textos", tr("Uno por línea: club_deportivo, por ejemplo.")),
        c("lugares", tr("Lugares sueltos donde se inscribe uno"), "refs", ref="lugar"),
        c("inscripcion", tr("Inscripción"), "entero", minimo=0, maximo=100000),
        c("tramos", tr("Tramos, en orden"), "lista", tr("Con varios es un triatlón: entre uno y otro hay una transición."), sub="tramo_prueba", req=True),
        c("rivales", tr("Rivales"), "entero", "", minimo=0, maximo=12, defecto=4),
        c("premios", tr("Premios, del primero en adelante"), "textos", tr("Una cantidad por línea.")),
        c("record", tr("Récord de la prueba, en segundos"), "entero", tr("El tiempo que hay que batir para quedarte con él."), minimo=0, maximo=1000000),
        c("record_de", tr("De quién es el récord"))]},
}
SECCIONES = [("ocio", tr("Tiempo libre: números y frases"), "ajuste_ocio"), ("juegos_ocio", tr("Tiempo libre: qué se juega y dónde"), "juego_ocio"),
             ("rivales_ocio", tr("Tiempo libre: rivales y su carácter"), "rival_ocio"), ("zonas_dardos", tr("Dardos: zonas de la diana"), "zona_dardos"),
             ("palos_golf", tr("Golf: palos"), "palo_golf"), ("hoyos_golf", tr("Golf: hoyos"), "hoyo_golf"), ("mesas_poquer", tr("Póquer: mesas"), "mesa_poquer"),
             ("caballos", tr("Caballos de carreras"), "caballo"), ("presas_caza", tr("Caza: presas y temporadas"), "presa_caza"),
             ("licencias_ocio", tr("Licencias y permisos"), "licencia_ocio"), ("pruebas_deportivas", tr("Carreras deportivas: pruebas, premios y récords"), "prueba_deportiva")]
CAMPOS_LUGAR = [
    c("ocio", tr("Juegos del tiempo libre que hay aquí"), "refs", tr("Además de los que van con su tipo de lugar. En el campo de golf, el golf."), ref="juego_ocio"),
    c("directo", tr("Las carreras se ven en directo"), "si_no", tr("Con sí, es un hipódromo; con no, una casa de apuestas donde se oyen por la radio."), si=lambda d: d.get("tipo") == "apuestas"),
]


def aplicar(esquemas, secciones, tipos_lugar):
    esquemas.update(ESQUEMAS)
    for k, e in TIPOS_NUEVOS:
        if all(k != x[0] for x in tipos_lugar):
            tipos_lugar.append((k, e))
    for cp in CAMPOS_LUGAR:
        esquemas["lugar"]["campos"].append(dict(cp))
    esquemas["actividad"]["campos"].append(c("ocio", tr("Es un juego del tiempo libre"), "ref",
                                             tr("Con un juego, como los bolos, la cita empieza con una partida contra esa persona y después sigue como siempre. Sin valor, una cita normal."),
                                             ref="juego_ocio"))
    secciones.extend(SECCIONES)
