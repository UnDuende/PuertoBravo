"""Esquema del editor para las ayudas de accesibilidad de la 1.8.3 (data/datos/accesibilidad.json; juego/accesibilidad.py):
los números, las listas y las frases de la velocidad del juego, el tiempo de más, los minijuegos de reflejos y la prueba de
auriculares; y los perfiles de ayudas que ofrece el asistente del primer arranque. También la orientación (la baliza de
frente, los cuatro lados, la exploración, los bordes, el botín y las demás balizas: juego/orientacion.py), el volante (el
carril, la cuenta atrás, la frenada y el copiloto: juego/volante.py) y el combate de oído (el golpe que viene, quién te
apunta y la mira a mano: juego/amenazas.py). Y los turnos de la voz con prisa y los avisos cortos (juego/voz_turnos.py)."""
from juego.i18n import tr
from juego import accesibilidad, amenazas, orientacion, volante, voz_turnos


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_G_RIT = tr("Velocidad y tiempo")
_G_REF = tr("Reflejos")
_G_AUR = tr("Prueba de auriculares")
_G_MIS = tr("Misión fallida")

# clave: (etiqueta, grupo, ayuda, mínimo, máximo)
_NUMEROS = {
    "auriculares_metros": (tr("Metros a los que suena cada lado en la prueba de auriculares"), _G_AUR, tr("Cerca se oye claro; lejos, más flojo."), 1, 30),
    "auriculares_pausa": (tr("Segundos entre un lado y el siguiente al probar los cuatro seguidos"), _G_AUR, "", 0.5, 10),
    "velocidad_minima": (tr("Velocidad del juego más baja que se puede poner, por ciento"), _G_RIT, tr("Nunca más de 100: la velocidad solo baja."), 10, 100),
    "tiempo_maximo": (tr("Tiempo de más más alto que se puede poner, por ciento"), _G_RIT, tr("200 es el doble."), 100, 1000),
    "reflejos_medio_pct": (tr("Resultado de un minijuego que se resuelve solo, por ciento"), _G_REF, tr("50 es ni bien ni mal."), 0, 100),
    # 1.8.4, foro: los segundos en que el Espacio no elige nada en el menú de misión fallida (opción mision_fallida_margen)
    "margen_fallo_corto": (tr("Misión fallida: segundos en que el Espacio no elige, con un momento corto"), _G_MIS, "", 0.1, 5),
    "margen_fallo_normal": (tr("Misión fallida: segundos en que el Espacio no elige, con un momento"), _G_MIS, tr("Lo de serie."), 0.1, 5),
    "margen_fallo_largo": (tr("Misión fallida: segundos en que el Espacio no elige, con un momento largo"), _G_MIS, "", 0.1, 5),
}
_LISTAS = {
    "velocidades": (tr("Velocidades del juego que se ofrecen, por ciento"), tr("Una por línea, de 100 hacia abajo: 100, 90, 80, 70 y 60.")),
    "tiempos_extra": (tr("Tiempos de más que se ofrecen, por ciento"), tr("Uno por línea, de 100 hacia arriba: 100, 125, 150, 200 y 300.")),
    "minijuegos_solos": (tr("Minijuegos de reflejos que se pueden resolver solos"),
                         tr("Uno por línea: marinero (las voces del contramaestre y la estacha), laboratorio (la tanda del laboratorio) y pulsos (el pulso sin apuesta).")),
}
_FRASES = {"frases_resuelto": tr("Un minijuego se resuelve solo"), "frases_servidor": tr("En un servidor, la velocidad y el tiempo no se aplican"),
           "frases_amigos": tr("Con amigos, la velocidad no se aplica")}


def _campos_ajustes():
    aj = accesibilidad.AJ
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, grupo, ayuda, minimo, maximo = _NUMEROS[k]
        campos.append(c(k, e, "decimal" if k == "auriculares_pausa" or k.startswith("margen_fallo_") else "entero", ayuda, minimo=minimo, maximo=maximo, grupo=grupo,
                        defecto=int(serie) if float(serie).is_integer() else serie))
    for k in aj._l:
        if k in _LISTAS:
            e, ayuda = _LISTAS[k]
            campos.append(c(k, e, "textos", ayuda, grupo=tr("Listas")))
        else:
            campos.append(c(k, _FRASES[k], "textos", tr("Una por línea; se dice una al azar."), grupo=tr("Frases")))
    return campos


_OPS = {
    "dificultad": ((tr("Dificultad")), [("facil", tr("fácil")), ("normal", tr("normal")), ("dificil", tr("difícil"))]),
    "punteria": (tr("Ayuda de puntería"), [("completa", tr("completa, apunta sola")), ("manual", tr("manual")), ("a_mano", tr("a mano, con el clic de la mira"))]),
    "conduccion": (tr("Conducción"), [("asistida", tr("asistida")), ("libre", tr("libre"))]),
    "detalle_voz": (tr("Cuánto explica el juego al hablar"), [("poco", tr("poco")), ("normal", tr("normal")), ("mucho", tr("mucho"))]),
    "aguante_correr": (tr("Aguante al correr"), [("normal", tr("normal")), ("poco", tr("poco")), ("mucho", tr("mucho")), ("sin", tr("sin cansancio"))]),
    "caidas_moto": (tr("Caerse de la moto"), [("normal", tr("normal")), ("leve", tr("leve")), ("realista", tr("realista")), ("sin", tr("sin caída"))]),
    "escolta_misiones": (tr("Las misiones se ajustan a tu escolta"), [("no", tr("no")), ("moderado", tr("moderado")), ("fuerte", tr("fuerte"))]),
}
_SI_NO = {
    "piloto_gps": tr("Piloto del GPS"), "piloto_trabajos": tr("El piloto sigue solo en los trabajos"), "frenada_auto": tr("Frenada automática"),
    "anunciar_cruces": tr("Anunciar los cruces"), "anunciar_lugares": tr("Anunciar los lugares"), "anunciar_barrios": tr("Anunciar los barrios"),
    "anunciar_superficie": tr("Anunciar el suelo que pisas"), "describir_zonas": tr("Describir los barrios la primera vez"),
    "semaforos_coche": tr("El semáforo del próximo cruce al conducir"), "ayuda_persecucion": tr("Ayuda en las persecuciones"),
    "aviso_acierto": tr("Aviso al dar en el blanco"), "recoger_al_pasar": tr("Recoger al pasar por encima"), "correr_alternar": tr("Correr con una pulsación"),
    "menu_posicion": tr("Decir la posición en los menús"), "paseo_esperar": tr("Caminando solo, esperar a que pasen los vehículos"),
    "motor_al_subir": tr("El motor arranca solo al subir"), "reflejos_solos": tr("Los minijuegos de reflejos se resuelven solos"),
}


def _campos_perfil():
    campos = [c("id", tr("Identificador"), req=True, ayuda=tr("Sin espacios. Con el de un perfil del juego (todas, equilibrado o sin_red), lo sustituye.")),
              c("nombre", tr("Nombre"), req=True, ayuda=tr("Lo que se oye en el asistente y en Opciones.")),
              c("descripcion", tr("Descripción"), "largo", tr("Qué pone, en una o dos frases. Se dice al elegirlo."))]
    for k in accesibilidad.CLAVES_PERFIL:
        if k in _OPS:
            e, ops = _OPS[k]
            campos.append(c(k, e, "opcion", tr("Sin valor, el perfil no la toca."), ops=ops, grupo=tr("Opciones")))
        elif k in _SI_NO:
            campos.append(c(k, _SI_NO[k], "si_no", "", grupo=tr("Ayudas")))
    campos.append(c("velocidad_juego", tr("Velocidad del juego, por ciento"), "entero", tr("De 10 a 100. Sin valor, no la toca."), minimo=10, maximo=100, grupo=tr("Ritmo")))
    campos.append(c("tiempo_extra", tr("Tiempo de más en las pruebas y los reflejos, por ciento"), "entero", tr("De 100 a 1000. Sin valor, no lo toca."), minimo=100, maximo=1000, grupo=tr("Ritmo")))
    return campos


# ====================================================================== la orientación, el volante y el combate de oído
_G_BAL = tr("La baliza de frente")
_G_LAD = tr("Los cuatro lados")
_G_PES = tr("Lo que pesa cada cosa en los cuatro lados")
_G_VAR = tr("Varias balizas")
_G_BOT = tr("El botín")
_G_EXP = tr("La exploración")
_G_BOR = tr("Los bordes")
_G_CAR = tr("El carril")
_G_CUE = tr("La cuenta atrás de los giros")
_G_FRE = tr("El tono de frenada")
_G_COP = tr("El copiloto")
_G_AME = tr("El golpe y quién te apunta")
_G_MIR = tr("La mira a mano")
_PESO = tr("Con cero, no sale nunca. Cuenta más lo que pesa más y lo que está más cerca.")

# sección: {clave: (etiqueta, grupo, ayuda, mínimo, máximo)}
_G_TUR = tr("Con prisa")
_G_COR = tr("Hablar menos")
_NUM_NUEVOS = {
    "voz_avisos": {
        "letras_segundo": (tr("Letras por segundo que se calcula que lee el lector"), _G_TUR, tr("El juego no sabe cuándo acaba de hablar un lector de pantalla: lo calcula por lo larga que es la frase. Más alto, para lectores rápidos."), 5, 80),
        "frase_minima": (tr("Segundos que dura como poco una frase"), _G_TUR, "", 0.1, 5),
        "normal_espera": (tr("Segundos que espera como mucho un aviso normal"), _G_TUR, tr("Después se dice igual, detrás de lo que esté sonando: un aviso normal no se pierde nunca."), 0, 60),
        "secundario_caduca": (tr("Segundos que vale un aviso secundario que espera"), _G_TUR, tr("Pasados, se queda solo en el historial."), 0, 120),
        "secundario_silencio": (tr("Segundos de silencio antes de decir un aviso secundario"), _G_TUR, "", 0, 10),
        "velocidad_prisa": (tr("Velocidad desde la que conducir cuenta como prisa, en metros por segundo"), _G_TUR, "", 0, 60),
        "peligro_metros": (tr("Metros a los que un enemigo cuenta como prisa"), _G_TUR, "", 0, 200),
        "cerca_metros": (tr("Con los avisos cortos, metros a los que algo está cerca"), _G_COR, tr("La ambulancia, los bomberos y tus guardaespaldas solo hablan a menos de estos metros."), 0, 500),
        "repetir_segundos": (tr("Segundos antes de repetir lo que sale con cada tecla"), _G_COR, tr("Como los ánimos de un rescate mientras haces algo."), 0, 60),
    },
    "orientacion": {
        "frente_grados": (tr("Grados a cada lado que cuentan como de frente"), _G_BAL, tr("Con 20, el segundo tono suena si el punto está a menos de 20 grados de hacia donde miras."), 2, 90),
        "frente_retraso": (tr("Segundos entre la baliza y el segundo tono"), _G_BAL, tr("Con cero, suenan a la vez."), 0, 1),
        "frente_vol": (tr("Volumen del segundo tono"), _G_BAL, tr("De 0,05 a 1."), 0.05, 1),
        "lados_radio": (tr("Metros hasta donde se mira en los cuatro lados"), _G_LAD, tr("Las personas, los vehículos y los objetos, hasta siete décimas partes de esto."), 10, 400),
        "lados_pausa": (tr("Segundos entre un lado y el siguiente, uno a uno"), _G_LAD, "", 0.3, 5),
        "lados_escala": (tr("Metros a los que una cosa cuenta la mitad"), _G_LAD, tr("Lo de más cerca gana; con más metros, pesa más lo importante aunque esté lejos."), 1, 200),
        "peso_hostil": (tr("Peso de un enemigo"), _G_PES, _PESO, 0, 100),
        "peso_mision": (tr("Peso de lo de una misión"), _G_PES, _PESO, 0, 100),
        "peso_destino": (tr("Peso del destino del GPS"), _G_PES, _PESO, 0, 100),
        "peso_tu_vehiculo": (tr("Peso de tu vehículo"), _G_PES, _PESO, 0, 100),
        "peso_aliado": (tr("Peso de los tuyos y tu perro"), _G_PES, _PESO, 0, 100),
        "peso_marcador": (tr("Peso de tus marcadores"), _G_PES, _PESO, 0, 100),
        "peso_lugar": (tr("Peso de un lugar"), _G_PES, _PESO, 0, 100),
        "peso_objeto": (tr("Peso de un objeto del suelo"), _G_PES, _PESO, 0, 100),
        "peso_persona": (tr("Peso de una persona cualquiera"), _G_PES, _PESO, 0, 100),
        "peso_vehiculo": (tr("Peso de un vehículo cualquiera"), _G_PES, _PESO, 0, 100),
        "balizas_intervalo_min": (tr("Segundos entre dos toques de una baliza, cerca"), _G_VAR, "", 0.2, 10),
        "balizas_intervalo_max": (tr("Segundos entre dos toques de una baliza, lejos"), _G_VAR, "", 0.2, 20),
        "balizas_metros_min": (tr("Metros a los que una baliza calla porque ya estás"), _G_VAR, "", 1, 100),
        "balizas_metros_max": (tr("Metros a partir de los que una baliza calla por lejana"), _G_VAR, "", 50, 10000),
        "balizas_vol": (tr("Volumen de las demás balizas"), _G_VAR, tr("De 0,05 a 1. La del GPS va a 0,8."), 0.05, 1),
        "botin_vol": (tr("Volumen del botín en el suelo"), _G_BOT, tr("De 0,05 a 1."), 0.05, 1),
    },
    "exploracion": {
        "cada": (tr("Segundos entre una mirada y la siguiente a la calle que pisas"), _G_EXP, "", 0.1, 5),
        "premio_min": (tr("Premio mínimo por recorrer un barrio entero, en euros"), _G_EXP, tr("Con premio y premio mínimo y máximo a cero, no hay dinero."), 0, 100000),
        "premio_max": (tr("Premio máximo por recorrer un barrio entero, en euros"), _G_EXP, "", 0, 100000),
        "barrios_cartografo": (tr("Barrios enteros para el logro Callejero andante"), _G_EXP, "", 1, 200),
        "toque_vol": (tr("Volumen del toque en cada calle nueva"), _G_EXP, tr("Con la opción de exploración con un toque suave."), 0, 1),
    },
    "bordes": {
        "metros_agua": (tr("Metros antes del agua a los que se avisa"), _G_BOR, "", 1, 30),
        "metros_via": (tr("Metros antes de la vía a los que se avisa"), _G_BOR, "", 1, 20),
        "insistir_veces": (tr("Veces que hay que empujar para pasar igual"), _G_BOR, tr("Con avisar e impedir: soltando y volviendo a pulsar la flecha."), 1, 10),
        "insistir_segundos": (tr("Segundos en los que hay que empujar esas veces"), _G_BOR, "", 1, 30),
        "aviso_cada": (tr("Segundos como mínimo entre dos avisos iguales"), _G_BOR, "", 0.5, 60),
        "metros_estacion": (tr("Metros a una estación que hacen del borde un andén"), _G_BOR, "", 1, 200),
        "tren_metros": (tr("Metros a los que el tren que viene cuenta como peligro"), _G_BOR, "", 10, 2000),
        "tranvia_metros": (tr("Metros a los que el tranvía cuenta como peligro"), _G_BOR, "", 5, 300),
        "nado_metros": (tr("Metros del muelle a los que caes al agua"), _G_BOR, tr("Más de 14, o sales del agua en el acto."), 15, 200),
        "vibrar": (tr("Vibrar el mando con los avisos"), _G_BOR, tr("1 vibra; 0 no."), 0, 1),
    },
    "volante": {
        "carril_fuerza": (tr("Cuánto se va el motor hacia el borde"), _G_CAR, tr("De 0,1 a 1: con 1, del todo a un lado en el bordillo."), 0.1, 1),
        "carril_umbral": (tr("Desvío desde el que suena el toque del carril"), _G_CAR, tr("0 es el centro del carril y 1 el bordillo."), 0.05, 1),
        "carril_cada_min": (tr("Segundos entre toques, muy desviado"), _G_CAR, "", 0.05, 5),
        "carril_cada_max": (tr("Segundos entre toques, poco desviado"), _G_CAR, "", 0.05, 5),
        "carril_vol": (tr("Volumen del toque del carril"), _G_CAR, "", 0.05, 1),
        "cuenta_separacion": (tr("Segundos entre los pitidos de la cuenta atrás"), _G_CUE, "", 0.2, 3),
        "cuenta_ultimo": (tr("Segundos antes del giro a los que suena el último"), _G_CUE, "", 0.1, 5),
        "cuenta_vel_min": (tr("Velocidad mínima para la cuenta atrás, en metros por segundo"), _G_CUE, "", 0.5, 30),
        "cuenta_grados": (tr("Grados de giro desde los que hay cuenta atrás"), _G_CUE, "", 10, 180),
        "cuenta_vol": (tr("Volumen de los pitidos"), _G_CUE, "", 0.05, 1),
        "frenada_umbral": (tr("Frenada desde la que suena el tono"), _G_FRE, tr("1 es todo lo que frena el vehículo; 0,35, algo más de un tercio."), 0.05, 2),
        "frenada_cada_min": (tr("Segundos entre tonos, frenando a fondo"), _G_FRE, "", 0.05, 5),
        "frenada_cada_max": (tr("Segundos entre tonos, frenando poco"), _G_FRE, "", 0.05, 5),
        "frenada_curva_vel": (tr("Velocidad a la que se toma bien una curva, en metros por segundo"), _G_FRE, "", 1, 40),
        "frenada_metros": (tr("Metros por delante en los que se mira"), _G_FRE, "", 10, 500),
        "frenada_vol": (tr("Volumen del tono de frenada"), _G_FRE, "", 0.05, 1),
    },
    "copiloto": {
        "pausa": (tr("Segundos como mínimo entre dos frases"), _G_COP, "", 0.3, 20),
        "segundos_aviso": (tr("Segundos antes de la curva a los que se avisa"), _G_COP, tr("A la velocidad que llevas, sin pasar de los metros máximos."), 1, 15),
        "metros_min": (tr("Metros mínimos de antelación"), _G_COP, "", 5, 200),
        "metros_max": (tr("Metros máximos de antelación"), _G_COP, "", 20, 600),
        "grados_suave": (tr("Grados de una curva suave"), _G_COP, tr("Solo se cantan con el copiloto que habla mucho."), 5, 90),
        "grados_normal": (tr("Grados de una curva normal"), _G_COP, "", 10, 150),
        "grados_cerrada": (tr("Grados de una curva cerrada"), _G_COP, tr("Con el copiloto que habla poco, solo estas y las medias vueltas."), 30, 170),
        "grados_horquilla": (tr("Grados de una media vuelta"), _G_COP, "", 90, 180),
        "luego_metros": (tr("Metros entre dos curvas para decirlas juntas"), _G_COP, tr("«Derecha en cincuenta, y luego izquierda»."), 5, 200),
        "peligro_metros": (tr("Metros a los que se avisa de un peligro"), _G_COP, "", 20, 500),
    },
    "amenazas": {
        "golpe_aviso": (tr("Segundos antes del golpe a los que suena el aviso"), _G_AME, "", 0.1, 3),
        "esquiva_ventana": (tr("Segundos que vale agacharse para esquivar"), _G_AME, "", 0.1, 3),
        "apuntan_aviso": (tr("Segundos antes del disparo a los que suena «te apuntan»"), _G_AME, "", 0.1, 5),
        "apuntan_cada": (tr("Segundos entre dos avisos del mismo tirador"), _G_AME, "", 0.5, 60),
        "voz_cada": (tr("Segundos entre dos avisos de voz"), _G_AME, "", 0.5, 60),
        "golpe_vol": (tr("Volumen del aviso del golpe"), _G_AME, "", 0.05, 1),
        "apuntan_vol": (tr("Volumen del aviso de que te apuntan"), _G_AME, "", 0.05, 1),
    },
    "mira": {
        "paso_grados": (tr("Grados que gira la mira con cada pulsación"), _G_MIR, "", 1, 45),
        "cono_min": (tr("Grados a cada lado que cuentan como en el blanco, de lejos"), _G_MIR, tr("De cerca cuenta el ancho del cuerpo."), 0.5, 30),
        "metros_blanco": (tr("Medio ancho de un blanco, en metros"), _G_MIR, "", 0.2, 5),
        "bonus_pct": (tr("Puntería de más apuntando a mano, por ciento"), _G_MIR, tr("Un premio por apuntar tú."), 0, 50),
        "clic_cada_min": (tr("Segundos entre clics, muy cerca del blanco"), _G_MIR, "", 0.05, 3),
        "clic_cada_max": (tr("Segundos entre clics, lejos del blanco"), _G_MIR, "", 0.05, 5),
        "clic_vol": (tr("Volumen del clic"), _G_MIR, "", 0.05, 1),
        "tono_min": (tr("Tono del clic lejos del blanco"), _G_MIR, tr("1 es el normal."), 0.3, 4),
        "tono_max": (tr("Tono del clic cerca del blanco"), _G_MIR, "", 0.3, 4),
    },
}
_LISTAS_NUEVAS = {
    "nombres_lados": (tr("Nombres de los cuatro lados"), tr("Cuatro líneas, en este orden: delante, a la derecha, detrás y a la izquierda.")),
    "bloques_agua": (tr("Suelos al borde del agua"), tr("Uno por línea: los suelos de las manzanas del borde de la localidad tras los que empieza el agua, como muelle y arena.")),
    "tipos_anden": (tr("Tipos de lugar que tienen andén"), tr("Uno por línea: estacion y tranvia.")),
    "nombres_lado": (tr("Cómo dice el copiloto los lados"), tr("Dos líneas: la derecha y la izquierda.")),
    "nombre_generico": (tr("Nombre del copiloto cuando no va nadie contigo"), tr("Se elige uno al azar.")),
}
_FRASES_NUEVAS = {
    "frases_lado": (tr("Un lado con algo"), "{lado}, {que}, {metros}"), "frases_lado_nada": (tr("Un lado sin nada"), "{lado}"),
    "frases_balizas": (tr("Las demás balizas"), ""),
    "frases_barrio": (tr("Has recorrido un barrio entero"), "{barrio}"), "frases_premio": (tr("El premio por el barrio"), "{euros}"),
    "frases_sin_visitar": (tr("El tramo sin visitar más cercano"), "{direccion}, {via}, {a}, {b}, {metros}"),
    "frases_todo_visto": (tr("No queda nada sin visitar"), "{localidad}"), "frases_servidor": (tr("En un servidor, sin premio"), ""),
    "frases_muelle": (tr("Te acercas al borde del muelle"), "{metros}"), "frases_orilla": (tr("Te acercas a la orilla"), "{metros}"),
    "frases_impedir": (tr("No te deja caer al agua"), "{n}"), "frases_caer": (tr("Te caes al agua"), "{situar}"),
    "frases_via": (tr("Te acercas a la vía del tren"), "{metros}"), "frases_anden": (tr("Te acercas al borde del andén"), "{metros}"),
    "frases_tranvia": (tr("Viene el tranvía"), ""), "frases_tren_viene": (tr("No te deja cruzar con el tren encima"), "{n}"),
    "frases_cruzas": (tr("Cruzas la vía igual"), ""),
    "frases_cuenta": (tr("La primera vez, la cuenta atrás"), ""),
    "frases_suave": (tr("Curva suave"), "{lado}, {metros}"), "frases_normal": (tr("Curva"), "{lado}, {metros}"),
    "frases_cerrada": (tr("Curva cerrada"), "{lado}, {metros}"), "frases_horquilla": (tr("Media vuelta"), "{lado}, {metros}"),
    "frases_luego": (tr("Otra curva justo después"), "{curva}"), "frases_control": (tr("Un control de policía"), "{metros}"),
    "frases_pinchos": (tr("Unos pinchos"), "{metros}, {lado}"), "frases_parado": (tr("Un coche parado"), "{metros}"),
    "frases_rojo": (tr("Un semáforo en rojo"), "{metros}"), "frases_fin": (tr("Se acaba la calle"), "{metros}"),
    "frases_empieza": (tr("Quien va de copiloto se presenta"), "{n}"),
    "frases_esquiva": (tr("Esquivas un golpe"), ""), "frases_apuntan": (tr("Te apuntan, con voz"), "{direccion}"),
    "frases_explica": (tr("La primera vez que apuntas a mano"), ""),
}
_ENTEROS_NUEVOS = {"barrios_cartografo", "insistir_veces", "premio_min", "premio_max", "vibrar"}


def _campos_nuevos(aj, seccion):
    numeros = _NUM_NUEVOS[seccion]
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, grupo, ayuda, minimo, maximo = numeros[k]
        campos.append(c(k, e, "entero" if k in _ENTEROS_NUEVOS else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=grupo,
                        defecto=int(serie) if float(serie).is_integer() else serie))
    for k in aj._l:
        if k in _LISTAS_NUEVAS:
            e, ayuda = _LISTAS_NUEVAS[k]
            campos.append(c(k, e, "textos", ayuda, grupo=tr("Listas")))
            continue
        e, huecos = _FRASES_NUEVAS[k]
        campos.append(c(k, e, "textos", (tr("Una por línea; se dice una al azar. ") + (tr("Huecos: ") + huecos + "." if huecos else "")).strip(), grupo=tr("Frases")))
    return campos


_NUEVAS = [
    ("orientacion", orientacion.AJ, tr("Orientación: la baliza de frente, los cuatro lados, las demás balizas y el botín"),
     lambda d: tr("De frente a {a} grados, cuatro lados hasta {b} metros").format(a=d.get("frente_grados", 20), b=d.get("lados_radio", 90))),
    ("exploracion", orientacion.AJX, tr("Orientación: la exploración de los barrios"),
     lambda d: tr("Premio de {a} a {b} euros").format(a=d.get("premio_min", 50), b=d.get("premio_max", 200))),
    ("bordes", orientacion.AJB, tr("Orientación: el protector de bordes"),
     lambda d: tr("Aviso a {a} metros del agua, {b} empujones para pasar").format(a=d.get("metros_agua", 6), b=d.get("insistir_veces", 3))),
    ("volante", volante.AJ, tr("Al volante: el carril, la cuenta atrás y la frenada"),
     lambda d: tr("Pitidos cada {a} segundos").format(a=d.get("cuenta_separacion", 0.7))),
    ("copiloto", volante.AJC, tr("Al volante: el copiloto de las carreras y las persecuciones"),
     lambda d: tr("Una frase cada {a} segundos como mucho").format(a=d.get("pausa", 2))),
    ("amenazas", amenazas.AJ, tr("Combate: el golpe que viene y quién te apunta"),
     lambda d: tr("Aviso {a} segundos antes del golpe").format(a=d.get("golpe_aviso", 0.55))),
    ("mira", amenazas.AJM, tr("Combate: apuntar a mano"),
     lambda d: tr("La mira gira {a} grados").format(a=d.get("paso_grados", 5))),
    ("voz_avisos", voz_turnos.AJ, tr("La voz: los avisos cortos y lo importante primero"),
     lambda d: tr("Un aviso secundario espera {a} segundos").format(a=d.get("secundario_caduca", 12))),
]

ESQUEMAS = {
    "ajuste_accesibilidad": {"titulo": tr("Ayudas de accesibilidad: números, listas y frases"),
                             "resumen": lambda d: tr('Velocidad desde el {a} por ciento, resultado medio {b}').format(a=d.get("velocidad_minima", 50), b=d.get("reflejos_medio_pct", 50)),
                             "campos": _campos_ajustes()},
    "perfil_ayudas": {"titulo": tr("Perfil de ayudas"), "resumen": lambda d: str(d.get("nombre", "?")), "campos": _campos_perfil()},
}
SECCIONES = [("accesibilidad", tr("Ayudas de accesibilidad: números, listas y frases"), "ajuste_accesibilidad"),
             ("perfiles_ayudas", tr("Perfiles de ayudas del asistente"), "perfil_ayudas")]
for _sec, _aj, _titulo, _resumen in _NUEVAS:
    ESQUEMAS["ajuste_" + _sec] = {"titulo": _titulo, "resumen": _resumen, "campos": _campos_nuevos(_aj, _sec)}
    SECCIONES.append((_sec, _titulo, "ajuste_" + _sec))


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "puertas_pasajeros"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
