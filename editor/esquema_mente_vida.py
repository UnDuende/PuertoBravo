"""Esquema del editor para la mente y la vida que sigue (1.8.3; data/datos/mente_vida.json; juego/mente.py y
juego/vida_sigue.py): los números y las frases de las voces interiores, el estrés, el diario, los gustos, la ropa, el
envejecer y los fans, y las listas de voces, pensamientos, formas de afrontar el estrés, temas de los gustos y manchas.
Añade además a los productos de tienda el campo del perfume."""
from juego.i18n import tr
from juego import mente, vida_sigue


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_ENTEROS = {"secreto_prob", "voz_prob_siempre", "momento_cada", "huecos", "quitar_animo", "quitar_estres", "crisis", "aviso", "cada_seg", "pelea_propia_seg",
            "crisis_dias", "habito_veces", "tras_crisis", "temblor_prob", "temblor_dias", "insomnio_prob", "insomnio_dias", "insomnio_sueno",
            "sangre_fria_prob", "sangre_fria_dias", "animo_dia_alto", "terapia_precio", "terapia_alivio", "max_entradas", "n_gustos",
            "n_disgustos", "descubrir_prob", "anio_dias", "disgusto_afinidad", "felicitar_afinidad", "felicitar_amistad", "chispa_afinidad",
            "frenazo_afinidad", "temas_cita", "visible", "comentario_prob", "trato_pct", "policia_prob", "sangre_umbral", "gastada",
            "lavanderia_precio", "edad_inicial", "edad_azar", "despacio_dias", "normal_dias", "madura", "mayor", "anciano", "notario_precio",
            "duelo_dias", "relevo_estres", "relevo_salud_max", "relevo_animo", "seguidores_fans", "seguidores_prensa", "cada_min", "prob", "seguidores_foto", "prensa_prob",
            "barro_cantidad", "renovar_desde", "zurcir_desde", "zurcir_casa", "zurcir_minimo", "arreglo_sastre", "arreglo_minimo", "arreglo_pct",
            "arreglo_precio_min", "donar_animo", "dejar_habito_estres"}

# clave: (etiqueta, ayuda, mínimo, máximo)
_NUM = {
    # las voces y los pensamientos
    "secreto_prob": (tr("Por ciento de que alguien de la calle esconda algo"), tr("Lo que nota una voz interior: miente, lleva algo, está triste, en un apuro o nerviosa."), 0, 100),
    "voz_prob_siempre": (tr("Por ciento de que hable una voz débil, con la opción en siempre"), tr("Con momentos clave, la mitad de las veces."), 0, 100),
    "momento_cada": (tr("Segundos, como poco, entre dos voces en momentos clave"), tr("Con la opción en siempre, la tercera parte."), 0, 3600),
    "huecos": (tr("Pensamientos que caben a la vez"), "", 1, 20),
    "quitar_animo": (tr("Ánimo que cuesta quitar un pensamiento"), "", 0, 100),
    "quitar_estres": (tr("Estrés que da quitar un pensamiento"), "", 0, 100),
    "pelea_propia_seg": (tr("Segundos tras tu último ataque en que un tiroteo cuenta como tuyo"), tr("Pasado ese rato sin atacar, si se oyen disparos, solo huyes: las voces dicen sus frases de huida, no las de tiroteo."), 0, 600),
    # el estrés
    "crisis": (tr("Estrés con el que llega una crisis"), tr("De 0 a 100."), 1, 100),
    "aviso": (tr("Estrés desde el que se oye el latido y se avisa"), tr("De 0 a 100."), 1, 100),
    "baja_hora": (tr("Estrés que baja solo por cada hora del juego"), "", 0, 50),
    "fuerte": (tr("Lo que sube el estrés con la opción fuerte"), "", 0.05, 10),
    "cada_seg": (tr("Segundos entre dos sumas del mismo suceso"), tr("Para que un tiroteo no cuente cada disparo."), 0, 600),
    "crisis_dias": (tr("Días, como poco, entre dos crisis"), "", 0, 60),
    "habito_veces": (tr("Veces que hay que elegir algo para que se quede como hábito"), "", 1, 50),
    "tras_crisis": (tr("Estrés, como mucho, justo después de afrontar una crisis"), tr("Antes de restar el alivio."), 0, 100),
    "temblor_prob": (tr("Por ciento de que una crisis deje las manos temblando"), "", 0, 100),
    "temblor_dias": (tr("Días que tiemblan las manos"), "", 0, 60),
    "temblor_punteria": (tr("Puntería que se pierde con las manos temblando"), tr("0,08 es un ocho por ciento menos."), 0, 1),
    "insomnio_prob": (tr("Por ciento de que una crisis deje insomnio"), "", 0, 100),
    "insomnio_dias": (tr("Días de insomnio"), "", 0, 60),
    "insomnio_sueno": (tr("Sueño de más cada noche de insomnio"), tr("Solo con la vida realista."), 0, 100),
    "sangre_fria_prob": (tr("Por ciento de que una crisis deje sangre fría"), "", 0, 100),
    "sangre_fria_dias": (tr("Días de sangre fría"), "", 0, 60),
    "sangre_fria_punteria": (tr("Puntería de más con sangre fría"), "", 0, 1),
    "latido_cada": (tr("Segundos entre dos latidos del estrés"), "", 1, 120),
    "animo_dia_alto": (tr("Ánimo que se pierde cada día con mucho estrés"), "", 0, 100),
    "terapia_precio": (tr("Precio de una sesión de terapia"), "", 0, 100000),
    "terapia_alivio": (tr("Estrés que quita una sesión de terapia"), "", 0, 100),
    "terapia_horas": (tr("Horas que dura la terapia"), "", 0, 24),
    # el diario
    "max_entradas": (tr("Entradas que guarda el diario"), tr("Las más antiguas se borran."), 1, 2000),
    # los gustos
    "n_gustos": (tr("Gustos de cada persona"), "", 1, 20), "n_disgustos": (tr("Disgustos de cada persona"), "", 0, 20),
    "descubrir_prob": (tr("Por ciento de descubrir un gusto al hablar"), "", 0, 100),
    "anio_dias": (tr("Días del juego entre dos cumpleaños de tu gente"), "", 1, 1000),
    "cumple_mult": (tr("Lo que multiplica un regalo en su cumpleaños"), "", 1, 20),
    "gusto_mult": (tr("Lo que multiplica un regalo de lo que le gusta"), "", 1, 20),
    "disgusto_afinidad": (tr("Afinidad que resta un regalo de lo que no soporta"), "", 0, 100),
    "felicitar_afinidad": (tr("Afinidad que da felicitarle"), "", 0, 100),
    "felicitar_amistad": (tr("Amistad que da felicitar a un conocido"), "", 0, 100),
    "chispa_afinidad": (tr("Afinidad que da un tema que le encanta"), "", 0, 100),
    "frenazo_afinidad": (tr("Afinidad que quita un tema que no soporta"), "", 0, 100),
    "temas_cita": (tr("Temas que se ofrecen para hablar"), "", 1, 20),
    # la ropa
    "barro_cantidad": (tr("Barro que se pega al andar por el campo con lluvia"), "", 0, 100),
    "barro_cada": (tr("Segundos entre dos manchas de barro"), "", 1, 120),
    "visible": (tr("Mancha desde la que se nota"), tr("De 0 a 100."), 1, 100),
    "comentario_prob": (tr("Por ciento de que la gente comente tu ropa"), "", 0, 100),
    "trato_pct": (tr("Confianza que se pierde con la ropa manchada, por ciento"), "", 0, 100),
    "policia_prob": (tr("Por ciento de que un policía vea la sangre"), "", 0, 100),
    "policia_metros": (tr("Metros a los que un policía ve la sangre"), "", 1, 100),
    "policia_cada": (tr("Segundos entre dos miradas de la policía"), "", 1, 600),
    "sangre_umbral": (tr("Mancha de sangre desde la que delata"), "", 1, 100),
    "desgaste_dia": (tr("Desgaste de la ropa cada día"), "", 0, 100),
    "desgaste_lavado": (tr("Desgaste de la ropa en cada lavado"), "", 0, 100),
    "gastada": (tr("Desgaste desde el que la ropa está gastada"), "", 1, 100),
    "lavanderia_precio": (tr("Precio de la lavandería"), "", 0, 100000),
    "lavado_horas": (tr("Horas que tarda un lavado"), "", 0, 24),
    "suave": (tr("Lo que se mancha la ropa con la opción suave"), "", 0.05, 10),
    "realista": (tr("Lo que se mancha la ropa con la opción realista"), "", 0.05, 10),
    "olor_metros": (tr("Metros de más a los que huelen los vigilantes"), tr("Con poca higiene y sin perfume."), 0, 50),
    "perfume_horas": (tr("Horas que dura el perfume, si el producto no lo dice"), "", 0.25, 48),
    "perfume_trato": (tr("Confianza de más con perfume"), "", 0, 100),
    "dejar_habito_estres": (tr("Estrés que sube al dejar un hábito"), "", 0, 100),
    "renovar_desde": (tr("Desgaste desde el que la tienda te ofrece comprar nueva una prenda tuya"), tr("De 0 a 100. Por debajo, te la pones gratis."), 1, 100),
    "zurcir_desde": (tr("Desgaste desde el que se puede zurcir en casa"), "", 1, 100),
    "zurcir_casa": (tr("Desgaste que quita un zurcido en casa"), "", 0, 100),
    "zurcir_minimo": (tr("Desgaste por debajo del que no baja un zurcido en casa"), tr("Zurcir tapa lo gastado, pero no deja la ropa nueva."), 0, 100),
    "zurcir_horas": (tr("Horas que se tarda en zurcir"), "", 0, 12),
    "arreglo_sastre": (tr("Desgaste que quita un arreglo de costura en la tienda"), "", 0, 100),
    "arreglo_minimo": (tr("Desgaste por debajo del que no baja un arreglo de costura"), "", 0, 100),
    "arreglo_pct": (tr("Lo que cuesta un arreglo de costura, por ciento del precio de la prenda"), "", 0, 500),
    "arreglo_precio_min": (tr("Lo menos que cuesta un arreglo de costura"), "", 0, 100000),
    "donar_animo": (tr("Ánimo que sube al donar ropa, una vez al día"), "", 0, 100),
    # envejecer
    "edad_inicial": (tr("Edad al empezar"), "", 16, 90), "edad_azar": (tr("Años de más o de menos al azar"), "", 0, 20),
    "despacio_dias": (tr("Días por año, con envejecer despacio"), tr("El doble que con normal: un año de edad cada dos años del calendario."), 1, 1000),
    "normal_dias": (tr("Días por año, con envejecer normal"), tr("Lo coherente es lo que dura el año del calendario del juego: cuatro estaciones de siete días, 28."), 1, 1000),
    "madura": (tr("Edad de la primera frase de la madurez"), "", 18, 120), "mayor": (tr("Edad desde la que vas más despacio"), "", 18, 120),
    "anciano": (tr("Edad desde la que vas aún más despacio"), "", 18, 120),
    "velocidad_mayor": (tr("Velocidad a pie desde esa edad"), tr("1 es la normal."), 0.5, 1), "velocidad_anciano": (tr("Velocidad a pie de anciano"), "", 0.5, 1),
    "notario_precio": (tr("Lo que cuesta firmar el testamento"), "", 0, 1000000),
    "herencia_habilidad": (tr("Parte de las habilidades que hereda quien sigue"), tr("0,5 es la mitad."), 0, 1),
    "herencia_afinidad": (tr("Parte de la confianza con la gente de quien murió que hereda quien sigue"), tr("0,4 es el 40 por ciento: los amigos y las exparejas de quien murió no son los tuyos."), 0, 1),
    "herencia_afinidad_max": (tr("Confianza heredada como mucho"), tr("De 0 a 100; con 30, quien sigue empieza como mucho cayéndoles bien."), 0, 100),
    "duelo_dias": (tr("Días de duelo"), "", 0, 60), "duelo_animo": (tr("Ánimo que quita el duelo cada día"), "", 0, 100),
    "relevo_estres": (tr("Estrés con el que empieza quien sigue"), "", 0, 100),
    "relevo_salud_max": (tr("Salud con la que empieza quien sigue"), tr("Es su propia salud: no la de quien murió."), 1, 1000),
    "relevo_animo": (tr("Ánimo con el que empieza quien sigue, antes del duelo"), "", 0, 100),
    "relevo_peso": (tr("Peso de quien sigue a los 18 años"), tr("Si sus datos no traen su aspecto. De 0 a 100, como el peso del cuerpo."), 0, 100),
    "relevo_peso_anio": (tr("Peso de más por cada año desde los 18"), "", 0, 10),
    "relevo_forma": (tr("Forma de quien sigue a los 18 años"), tr("Si sus datos no traen su aspecto. De 0 a 100, como la forma del cuerpo."), 0, 100),
    "relevo_forma_anio": (tr("Forma de menos por cada año desde los 18"), "", 0, 10),
    "relevo_cuerpo_azar": (tr("Peso y forma de más o de menos al azar"), "", 0, 50),
    # los fans
    "seguidores_fans": (tr("Seguidores desde los que te paran por la calle"), "", 0, 10000000),
    "seguidores_prensa": (tr("Seguidores desde los que salen titulares de tus citas"), "", 0, 10000000),
    "cada_min": (tr("Minutos del juego entre dos fans, como poco"), "", 1, 10000), "prob": (tr("Por ciento de que se acerque un fan"), "", 0, 100),
    "metros": (tr("Metros a los que está el fan"), "", 1, 100), "animo": (tr("Ánimo que da un fan"), "", 0, 100),
    "seguidores_foto": (tr("Seguidores nuevos por cada foto"), "", 0, 1000), "prensa_prob": (tr("Por ciento de titular tras una cita"), "", 0, 100),
}
_LISTAS = {
    "sucesos": (tr("Lo que estresa y lo que calma"), tr("Uno por línea: el principio del nombre de un sonido, un igual y lo que suma (negativo, resta). Ejemplo: disparo_=2, tomar_copa=-6.")),
    "lugares_terapia": (tr("Lugares con terapia"), tr("Identificadores de lugares, uno por línea.")),
    "suelos_barro": (tr("Suelos que manchan de barro con lluvia"), tr("Uno por línea: hierba, arena...")),
    "lugares_lavanderia": (tr("Lugares que son lavandería"), tr("Identificadores de lugares, uno por línea.")),
    "lugares_arreglos": (tr("Tiendas de ropa con arreglos de costura"), tr("Identificadores de lugares, uno por línea.")),
    "tipos_donar": (tr("Tipos de lugar donde se dona ropa"), tr("Uno por línea: ong (el comedor social, el banco de alimentos), ropa (el contenedor de las tiendas de ropa)...")),
    "lugares_notario": (tr("Lugares que son notaría"), tr("Identificadores de lugares, uno por línea.")),
}
_SONIDOS = {
    "sonidos_zurcir": tr("Cómo suena zurcir la ropa en casa"),
    "sonidos_arreglo": tr("Cómo suenan los arreglos de costura"),
    "sonidos_donar": tr("Cómo suena donar ropa"),
}
_HUECOS = {"frases_surge": "{nombre}", "frases_empieza": "{nombre}, {dias}", "frases_madura": "{nombre}, {ventaja}, {lastre}", "frases_quitar": "{nombre}",
           "frases_habito": "{nombre}, {ventaja}, {lastre}", "frases_pareja": "{pareja}", "frases_hijos": "{hijo}", "frases_tiros": "{n}",
           "frases_dinero": "{euros}", "frases_cita": "{quien}", "frases_duelo": "{difunto}", "frases_relevo": "{difunto}, {n}",
           "frases_gusta": "{n}, {cosa}", "frases_disgusta": "{n}, {cosa}", "frases_lectura": "{difunto}", "frases_fin": "{difunto}", "frases_fin_elegido": "{difunto}",
           "frases_duelo_pareja": "{n}, {difunto}", "frases_cumple": "{edad}", "frases_titular": "{tu}, {n}, {plan}",
           "frases_renovar": "{prenda}", "frases_zurcir": "{prenda}", "frases_arreglo": "{prenda}", "frases_tirar": "{prenda}", "frases_donar": tr("ninguno"),
           "frases_gastada_aviso": tr("ninguno"), "frases_dejar_habito": "{nombre}"}


_NUM_ESTRES = {"suave": (tr("Lo que sube el estrés con la opción suave"), tr("1 es lo que dicen los sucesos."), 0.05, 10)}


def _campos(aj, extra=None):
    nums = dict(_NUM, **(extra or {}))
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, ayuda, minimo, maximo = nums[k]
        campos.append(c(k, e, "entero" if k in _ENTEROS else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=tr("Números"),
                        defecto=int(serie) if float(serie).is_integer() else serie))
    for k in aj._l:
        if k in _SONIDOS:
            campos.append(c(k, _SONIDOS[k], "refs", tr("Uno o varios sonidos del juego o de tu mod: suena uno al azar."), ref="sonido", grupo=tr("Sonidos")))
            continue
        if k in _LISTAS:
            e, ayuda = _LISTAS[k]
            campos.append(c(k, e, "textos", ayuda, grupo=tr("Listas")))
            continue
        h = _HUECOS.get(k, "{n}")
        campos.append(c(k, k.replace("frases_", "").replace("_", " ").capitalize(), "textos",
                        tr("Una por línea; se dice una al azar. Huecos: {h}. [o|a] cambia con tu protagonista y {{o}} con la otra persona.").format(h=h), grupo=tr("Frases")))
    return campos


_FUENTES = [("reputacion", tr("Tu fama en la calle")), ("ciudadania", tr("Tu prestigio entre los vecinos")), ("animo", tr("Tu ánimo")),
            ("estres", tr("Tu estrés")), ("calma", tr("Tu calma, lo contrario del estrés")), ("familia", tr("Tus hijos y tu pareja")),
            ("conduccion", tr("Tu conducción")), ("punteria", tr("Tu puntería")), ("resistencia", tr("Tu resistencia")), ("pesca", tr("Tu pesca"))]
_SECRETOS = [("miente", tr("Miente")), ("arma", tr("Lleva algo en el bolsillo")), ("triste", tr("Está triste")), ("apuro", tr("Está en un apuro")),
             ("nervios", tr("Está nerviosa, espera algo"))]
_MEDIDAS = [("reputacion", tr("Tu fama")), ("ciudadania", tr("Tu prestigio")), ("hijos", tr("Tus hijos")), ("enemigos", tr("Enemigos abatidos")),
            ("detenciones", tr("Veces detenido")), ("crisis", tr("Crisis de estrés")), ("dias", tr("Días de partida")), ("citas", tr("Citas")),
            ("muertes", tr("Veces que has muerto")), ("misiones", tr("Misiones hechas"))]
_REQUIERE = [("", tr("Nada")), ("alguien", tr("Tener a alguien a quien llamar")), ("pareja", tr("Tener pareja")), ("hijos", tr("Tener hijos"))]


def _efectos(g):
    return [c("punteria", tr("Puntería que suma o resta"), "decimal", tr("0,04 es un cuatro por ciento más; negativo, menos."), minimo=-1, maximo=1, grupo=g),
            c("trato", tr("Confianza que suma o resta al hablar"), "entero", minimo=-50, maximo=50, grupo=g),
            c("estres", tr("Lo que multiplica el estrés que te sube"), "decimal", tr("Por debajo de 1, sube menos; por encima, más."), minimo=0.05, maximo=10, grupo=g),
            c("animo_dia", tr("Ánimo que suma o resta cada día"), "entero", minimo=-50, maximo=50, grupo=g)]


ESQUEMAS = {
    "ajuste_mente": {"titulo": tr("Voces interiores y pensamientos: números y frases"), "resumen": lambda d: tr("{h} huecos").format(h=d.get("huecos", 3)),
                     "campos": _campos(mente.AJ)},
    "voz_interior": {"titulo": tr("Voz interior"), "resumen": lambda d: str(d.get("nombre", "?")), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True, ayuda=tr("Se dice antes de la frase: La voz de la calle.")),
        c("sonido", tr("Sonido de entrada"), "ref", tr("Suave y distinto del de las demás voces."), ref="sonido"),
        c("fuente", tr("De qué depende lo fuerte que es"), "opcion", ops=_FUENTES, req=True, defecto="reputacion"),
        c("umbral", tr("Fuerza, de 0 a 10, desde la que abre una respuesta"), "entero", minimo=0, maximo=10, defecto=5),
        c("secreto", tr("Lo que nota en la gente de la calle"), "opcion", ops=_SECRETOS, defecto="miente"),
        c("respuesta", tr("La respuesta que abre en la conversación")),
        c("confianza", tr("Confianza que da la respuesta"), "entero", minimo=-100, maximo=100, grupo=tr("Efecto")),
        c("animo", tr("Ánimo que da"), "entero", minimo=-50, maximo=50, grupo=tr("Efecto")),
        c("prestigio", tr("Prestigio que da"), "entero", minimo=-50, maximo=50, grupo=tr("Efecto")),
        c("fama", tr("Fama en la calle que da"), "entero", minimo=-50, maximo=50, grupo=tr("Efecto")),
        c("dinero", tr("Dinero que da o cuesta"), "entero", tr("Negativo, lo pagas tú."), minimo=-100000, maximo=100000, grupo=tr("Efecto")),
        c("estres", tr("Estrés que suma o resta"), "entero", minimo=-100, maximo=100, grupo=tr("Efecto")),
        c("rumor", tr("Te cuenta lo que se dice"), "si_no", grupo=tr("Efecto")),
        c("huye", tr("Se marcha"), "si_no", grupo=tr("Efecto")),
        c("resultado", tr("Lo que pasa al usar la respuesta"), "textos", tr("Una por línea. Huecos: {n} y {o} de la otra persona."), grupo=tr("Frases")),
        c("frases_charla", tr("Lo que susurra al notarlo"), "textos", tr("Una por línea. Huecos: {n} y {o} de la otra persona."), grupo=tr("Frases")),
        c("frases_policia", tr("Con la policía detrás"), "textos", tr("Vacío, no habla."), grupo=tr("Frases")),
        c("frases_pelea", tr("En un tiroteo en el que has atacado"), "textos", tr("Cuando disparas tú o has atacado hace poco."), grupo=tr("Frases")),
        c("frases_huida", tr("En un tiroteo del que solo huyes"), "textos", tr("Cuando se oyen disparos y tú no has atacado: huyes, o vas con quien te lleva mientras os disparan."), grupo=tr("Frases")),
        c("frases_cita", tr("En una cita"), "textos", grupo=tr("Frases")),
        c("frases_hijos", tr("Con tus hijos"), "textos", grupo=tr("Frases")),
        c("frases_crisis", tr("En una crisis de estrés"), "textos", grupo=tr("Frases"))]},
    "pensamiento": {"titulo": tr("Pensamiento"), "resumen": lambda d: str(d.get("nombre", "?")), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True), c("desc", tr("De dónde sale"), "largo"),
        c("origen", tr("Qué lo hace surgir"), "opcion", ops=_MEDIDAS, req=True, defecto="reputacion"),
        c("umbral", tr("Desde cuánto surge"), "entero", minimo=0, maximo=1000000, defecto=1),
        c("dias", tr("Días que tarda en madurar"), "entero", minimo=0, maximo=365, defecto=3),
        c("ventaja", tr("La ventaja, dicha"), "largo"), c("lastre", tr("El lastre, dicho"), "largo", tr("Empieza en minúscula: va tras «Pero».")),
        c("voz", tr("Voz que refuerza o debilita"), ayuda=tr("El identificador de una voz interior. Vacío, ninguna.")),
        c("voz_nivel", tr("Cuánto la refuerza"), "entero", tr("Negativo, la debilita."), minimo=-10, maximo=10)] + _efectos(tr("Efecto"))},
    "ajuste_estres": {"titulo": tr("El estrés: números, sucesos y frases"), "resumen": lambda d: tr("crisis desde {a}").format(a=d.get("crisis", 85)),
                      "campos": _campos(mente.AJE, _NUM_ESTRES)},
    "afrontar": {"titulo": tr("Forma de afrontar una crisis"), "resumen": lambda d: str(d.get("nombre", "?")), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True), c("desc", tr("Lo que haces"), "largo"),
        c("alivio", tr("Estrés que quita"), "entero", minimo=0, maximo=100, defecto=30),
        c("precio", tr("Lo que cuesta"), "entero", minimo=0, maximo=100000),
        c("horas", tr("Horas que pasan"), "decimal", minimo=0, maximo=24),
        c("sonido", tr("Sonido"), "ref", ref="sonido"),
        c("requiere", tr("Qué hace falta"), "opcion", ops=_REQUIERE, defecto=""),
        c("terapia", tr("Te marca la terapia en el GPS"), "si_no"),
        c("habito", tr("El hábito, si lo eliges a menudo")), c("ventaja", tr("La ventaja del hábito"), "largo"), c("lastre", tr("El lastre del hábito"), "largo"),
        c("gasto_semana", tr("Lo que cuesta el hábito cada semana"), "entero", minimo=0, maximo=100000, grupo=tr("Efecto del hábito"))] + _efectos(tr("Efecto del hábito"))},
    "ajuste_diario": {"titulo": tr("El diario personal: frases"), "resumen": lambda d: tr("{n} entradas").format(n=d.get("max_entradas", 120)),
                      "campos": _campos(mente.AJD)},
    "ajuste_gustos": {"titulo": tr("Gustos y cumpleaños: números y frases"), "resumen": lambda d: tr("un año cada {n} días").format(n=d.get("anio_dias", 60)),
                      "campos": _campos(vida_sigue.AJG)},
    "tema_gusto": {"titulo": tr("Gusto o tema de conversación"), "resumen": lambda d: str(d.get("nombre", "?")), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Cómo se dice"), req=True, ayuda=tr("Con su artículo: las anémonas del puerto.")),
        c("tema", tr("Lo que le dices"), ayuda=tr("Hablarle de las anémonas del puerto.")),
        c("regalo", tr("Regalo que va con este gusto"), ayuda=tr("El identificador de un regalo de la vida social: flores, bombones...")),
        c("plan", tr("Plan que va con este gusto"), ayuda=tr("El identificador de un plan de cita: cine, baile..."))]},
    "ajuste_ropa": {"titulo": tr("Ropa sucia y olor: números y frases"), "resumen": lambda d: tr("visible desde {n}").format(n=d.get("visible", 30)),
                    "campos": _campos(vida_sigue.AJR)},
    "mancha": {"titulo": tr("Mancha de la ropa"), "resumen": lambda d: str(d.get("nombre", "?")), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True),
        c("sonidos", tr("Sonidos que la causan"), "textos", tr("Uno por línea: muerte_npc, comer...")),
        c("metros", tr("Metros, como mucho, a los que mancha"), "decimal", tr("Vacío, a cualquier distancia."), minimo=0, maximo=100),
        c("cantidad", tr("Cuánto mancha cada vez"), "entero", minimo=0, maximo=100, defecto=10),
        c("prob", tr("Por ciento de que manche"), "entero", minimo=0, maximo=100, defecto=100),
        c("lluvia", tr("Se pega al andar con lluvia"), "si_no"), c("delata", tr("Delata ante la policía"), "si_no"),
        c("trato", tr("Confianza de menos de más"), "entero", minimo=0, maximo=100),
        c("frases", tr("Lo que comenta la gente"), "textos", tr("Una por línea. Huecos: {n} y {o} de quien lo dice; [o|a] de tu protagonista."))]},
    "ajuste_envejecer": {"titulo": tr("Envejecer, el testamento y el relevo: números y frases"), "resumen": lambda d: tr("empiezas con {n} años").format(n=d.get("edad_inicial", 32)),
                         "campos": _campos(vida_sigue.AJV)},
    "ajuste_fans": {"titulo": tr("Fans y prensa del corazón: números y frases"), "resumen": lambda d: tr("desde {n} seguidores").format(n=d.get("seguidores_fans", 400)),
                    "campos": _campos(vida_sigue.AJF)},
}
SECCIONES = [("mente", tr("Voces interiores y pensamientos: números y frases"), "ajuste_mente"), ("voces_interiores", tr("Voces interiores"), "voz_interior"),
             ("pensamientos", tr("Pensamientos"), "pensamiento"), ("estres", tr("El estrés: números, sucesos y frases"), "ajuste_estres"),
             ("afrontar_estres", tr("Formas de afrontar una crisis"), "afrontar"), ("diario", tr("El diario personal: frases"), "ajuste_diario"),
             ("gustos", tr("Gustos y cumpleaños: números y frases"), "ajuste_gustos"), ("temas_gustos", tr("Gustos y temas de conversación"), "tema_gusto"),
             ("ropa_olor", tr("Ropa sucia y olor: números y frases"), "ajuste_ropa"), ("manchas", tr("Manchas de la ropa"), "mancha"),
             ("envejecer", tr("Envejecer, el testamento y el relevo: números y frases"), "ajuste_envejecer"),
             ("fans", tr("Fans y prensa del corazón: números y frases"), "ajuste_fans")]

_CAMPO_PERFUME = c("perfume", tr("Horas de perfume, si es un perfume"), "decimal",
                   tr("Con la ropa sucia y el olor en Opciones: al usarlo, la gente te coge más confianza y los vigilantes no te huelen durante esas horas. Vacío, no es perfume."),
                   minimo=0, maximo=48)


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    prod = esquemas.get("producto")
    if prod is not None and not any(x["k"] == "perfume" for x in prod["campos"]):
        pos = next((k for k, x in enumerate(prod["campos"]) if x["k"] == "desc"), len(prod["campos"]))
        campo = dict(_CAMPO_PERFUME)
        grupo = next((x.get("grupo") for x in prod["campos"] if x["k"] == "aseo"), None)
        if grupo:
            campo["grupo"] = grupo
        prod["campos"].insert(pos, campo)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "mascotas_perdidas"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
