"""Esquema del editor para conducir el tren y el tranvía: los números y las frases, los modelos, las líneas con sus paradas,
límites y horarios, y los sucesos de la vía."""
from juego.i18n import tr
from juego.ferrocarril_sucesos import AJS, TIPOS
from juego.ferrocarril import AJ, TIPOS_LINEA, TIPOS_MODELO


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


# clave: (etiqueta, pestaña, ayuda, mínimo, máximo)
_NUMEROS = {
    "km_escala": (tr("Largo de la vía entre dos estaciones, por ciento de los kilómetros de carretera"), tr("General"), tr("Solo para los tramos que no dicen sus kilómetros."), 1, 1000),
    "km_minimo": (tr("Kilómetros que mide un tramo, como poco"), tr("General"), "", 0.5, 500),
    "km_defecto": (tr("Kilómetros de un tramo sin carretera que medir"), tr("General"), "", 0.5, 500),
    "limite_tren": (tr("Límite de una línea de viajeros que no dice el suyo, en kilómetros por hora"), tr("General"), "", 10, 400),
    "limite_mercancias": (tr("Y de una de mercancías"), tr("General"), "", 10, 400),
    "limite_tranvia": (tr("Y de una de tranvía"), tr("General"), "", 5, 200),
    "limite_estacion": (tr("Límite a la salida de una estación"), tr("General"), "", 5, 200),
    "salida_m": (tr("Metros que dura esa limitación"), tr("General"), "", 10, 5000),
    "limite_entrada": (tr("Límite a la entrada de una estación"), tr("General"), "", 5, 200),
    "entrada_m": (tr("Metros antes de la estación en que empieza"), tr("General"), "", 50, 5000),
    "curvas_min": (tr("Curvas en cada tramo, como poco"), tr("La vía"), tr("Con su límite propio. Se sortean en cada trayecto."), 0, 20),
    "curvas_max": (tr("Curvas en cada tramo, como mucho"), tr("La vía"), "", 0, 20),
    "curva_lim_min": (tr("Límite de una curva, como poco"), tr("La vía"), "", 5, 300),
    "curva_lim_max": (tr("Límite de una curva, como mucho"), tr("La vía"), "", 5, 300),
    "curva_largo_min": (tr("Metros que mide una curva, como poco"), tr("La vía"), "", 20, 5000),
    "curva_largo_max": (tr("Metros que mide una curva, como mucho"), tr("La vía"), "", 20, 5000),
    "pasos_min": (tr("Pasos a nivel en cada tramo, como poco"), tr("La vía"), tr("Hay que tocar la bocina antes de cruzarlos."), 0, 20),
    "pasos_max": (tr("Pasos a nivel en cada tramo, como mucho"), tr("La vía"), "", 0, 20),
    "senal_cada": (tr("Metros entre dos señales de la vía"), tr("La vía"), "", 300, 20000),
    "limite_amarillo": (tr("Límite tras pasar una señal en amarillo, hasta la siguiente"), tr("La vía"), "", 5, 300),
    "prob_rojo": (tr("Probabilidad de encontrar una señal en rojo, por ciento"), tr("La vía"), tr("Se pone en verde al rato. Con cero, nunca."), 0, 100),
    "rojo_min": (tr("Segundos que tarda en ponerse en verde, como poco"), tr("La vía"), "", 1, 600),
    "rojo_max": (tr("Segundos hasta el verde, como mucho"), tr("La vía"), "", 1, 600),
    "topera_m": (tr("Metros de vía tras la última estación, hasta la topera"), tr("La vía"), "", 10, 2000),
    "tranvia_curva": (tr("Límite del tranvía en las curvas"), tr("Tranvía"), "", 3, 100),
    "tranvia_curva_m": (tr("Metros antes y después del cruce que dura la curva"), tr("Tranvía"), "", 2, 100),
    "tranvia_cruce": (tr("Límite del tranvía al pasar un cruce"), tr("Tranvía"), "", 3, 100),
    "tranvia_limite_parada": (tr("Límite al llegar a una parada"), tr("Tranvía"), "", 3, 100),
    "tranvia_parada_m": (tr("Metros antes de la parada en que empieza"), tr("Tranvía"), "", 5, 500),
    "tranvia_prob_rojo": (tr("Probabilidad de semáforo en rojo en un cruce, por ciento"), tr("Tranvía"), "", 0, 100),
    "tranvia_rojo_min": (tr("Segundos en rojo, como poco"), tr("Tranvía"), "", 1, 300),
    "tranvia_rojo_max": (tr("Segundos en rojo de un semáforo, como mucho"), tr("Tranvía"), "", 1, 300),
    "tranvia_paradas_min": (tr("Paradas de un servicio de tranvía, como poco"), tr("Tranvía"), "", 1, 100),
    "tranvia_paradas_max": (tr("Paradas de un servicio, como mucho"), tr("Tranvía"), "", 1, 100),
    "vueltas_libre": (tr("Vueltas a la línea con un tranvía de las cocheras o robado"), tr("Tranvía"), "", 1, 50),
    "tol_tren": (tr("Metros de margen para parar en la marca, en tren"), tr("El andén"), tr("Más lejos de la marca, los viajeros se quejan al abrir."), 0.5, 200),
    "tol_tranvia": (tr("Y en tranvía"), tr("El andén"), "", 0.5, 200),
    "tol_mercancias": (tr("Y en mercancías"), tr("El andén"), "", 0.5, 500),
    "max_tren": (tr("Metros a los que todavía se está en el andén, en tren"), tr("El andén"), tr("Más allá, te has pasado la estación o no has llegado."), 2, 1000),
    "max_tranvia": (tr("Y en tranvía"), tr("El andén"), "", 2, 500),
    "max_mercancias": (tr("Y en mercancías"), tr("El andén"), "", 2, 2000),
    "embarque_tren": (tr("Segundos que tardan en subir y bajar, en tren"), tr("El andén"), tr("Si cierras antes, alguien se queda fuera."), 1, 300),
    "embarque_tranvia": (tr("Y en tranvía"), tr("El andén"), "", 1, 300),
    "silbato_s": (tr("Segundos desde que cierras hasta el silbato, como poco"), tr("El andén"), tr("Y nunca antes de la hora de salida."), 0.5, 120),
    "viajeros_min": (tr("Viajeros que suben en cada parada, como poco"), tr("El andén"), "", 0, 1000),
    "viajeros_max": (tr("Viajeros que suben, como mucho"), tr("El andén"), "", 0, 1000),
    "puntos": (tr("Puntos del manipulador, de tracción y de freno"), tr("Conducción"), "", 1, 10),
    "resistencia": (tr("Lo que frena solo, en centésimas de metro por segundo cada segundo"), tr("Conducción"), "", 0, 100),
    "brusco_tren": (tr("Frenada que se nota brusca en tren, en metros por segundo cada segundo"), tr("Conducción"), "", 0.1, 10),
    "brusco_tranvia": (tr("Y en tranvía"), tr("Conducción"), "", 0.1, 10),
    "margen_exceso": (tr("Kilómetros por hora por encima del límite a los que suena la alarma"), tr("Conducción"), "", 0, 100),
    "margen_freno": (tr("Y a los que frena el sistema de seguridad"), tr("Conducción"), "", 1, 200),
    "aviso_tren": (tr("Metros a los que se avisa de una señal, una curva o un paso a nivel, en tren"), tr("Avisos"), "", 50, 5000),
    "aviso_cerca_tren": (tr("Y se vuelve a avisar"), tr("Avisos"), "", 10, 5000),
    "aviso_tranvia": (tr("Lo mismo en tranvía: primer aviso"), tr("Avisos"), "", 10, 1000),
    "aviso_cerca_tranvia": (tr("Y segundo aviso"), tr("Avisos"), "", 5, 1000),
    "megafonia_tren": (tr("Metros antes de la estación a los que los viajeros echan en falta el aviso de megafonía"), tr("Avisos"), "", 10, 5000),
    "megafonia_tranvia": (tr("Y antes de una parada de tranvía"), tr("Avisos"), "", 5, 1000),
    "bocina_lejos": (tr("Metros antes de un paso a nivel desde los que vale la bocina"), tr("Avisos"), "", 20, 5000),
    "bocina_cerca": (tr("Y hasta los que vale"), tr("Avisos"), "", 0, 1000),
    "paso_oir": (tr("Metros desde los que se oyen las campanas del paso a nivel"), tr("Avisos"), "", 20, 5000),
    "ofertas": (tr("Salidas que se ofrecen de cada línea"), tr("Horario y paga"), "", 1, 20),
    "espera_max": (tr("Minutos que se puede esperar en el andén una salida"), tr("Horario y paga"), "", 1, 1440),
    "media_horario": (tr("Velocidad con que se calcula el horario, por ciento del límite"), tr("Horario y paga"), tr("Más bajo, el horario es más holgado."), 10, 100),
    "parada_horario": (tr("Segundos de parada en cada estación, en el horario"), tr("Horario y paga"), "", 0, 600),
    "parada_horario_tranvia": (tr("Y en cada parada de tranvía"), tr("Horario y paga"), "", 0, 600),
    "salida_inicial": (tr("Segundos desde que entras en la cabina hasta la hora de salida"), tr("Horario y paga"), "", 0, 600),
    "puntual_s": (tr("Segundos de margen para llegar a la hora"), tr("Horario y paga"), "", 0, 600),
    "puntual_extra": (tr("Extra por puntualidad, por ciento de la paga"), tr("Horario y paga"), tr("Repartido entre las paradas a las que llegas a la hora."), 0, 500),
    "suave_extra": (tr("Extra por una marcha suave, por ciento"), tr("Horario y paga"), "", 0, 500),
    "suave_umbral": (tr("Puntos de marcha suave, de cien, para cobrarlo"), tr("Horario y paga"), "", 0, 100),
    "queja_resta": (tr("Lo que descuenta cada queja, por ciento"), tr("Horario y paga"), "", 0, 100),
    "resta_brusco": (tr("Puntos de marcha suave que quita un frenazo"), tr("Faltas"), "", 0, 100),
    "resta_emergencia": (tr("Y el freno de emergencia"), tr("Faltas"), "", 0, 100),
    "resta_exceso": (tr("Y un exceso de velocidad"), tr("Faltas"), "", 0, 100),
    "multa_rojo": (tr("Sanción por rebasar una señal en rojo, en euros"), tr("Faltas"), "", 0, 100000),
    "multa_exceso": (tr("Sanción por un exceso de velocidad que frena el sistema"), tr("Faltas"), "", 0, 100000),
    "multa_paso": (tr("Sanción por cruzar un paso a nivel sin bocina"), tr("Faltas"), "", 0, 100000),
    "prob_contrarreloj": (tr("Salidas contra el reloj, por ciento"), tr("Contra el reloj"), tr("Con el horario apretado y una paga extra si llegas a la hora a todo."), 0, 100),
    "contrarreloj_factor": (tr("Tiempo que da el horario contra el reloj, por ciento del normal"), tr("Contra el reloj"), "", 10, 100),
    "contrarreloj_extra": (tr("Extra por cumplirlo, por ciento"), tr("Contra el reloj"), "", 0, 1000),
    "reloj": (tr("Segundos del reloj del juego que pasan por cada segundo en la cabina"), tr("Contra el reloj"), "", 0, 600),
    "suceso_prob": (tr("Probabilidad de cada suceso del trayecto, por ciento"), tr("Sucesos"), "", 0, 100),
    "sucesos_max": (tr("Sucesos por trayecto, como mucho"), tr("Sucesos"), "", 0, 10),
    "animal_aviso": (tr("Metros a los que se ve un animal en la vía, en tren"), tr("Sucesos"), "", 50, 5000),
    "animal_aviso_tranvia": (tr("Y en tranvía"), tr("Sucesos"), "", 10, 1000),
    "animal_espanta": (tr("Probabilidad de que la bocina lo espante, por ciento"), tr("Sucesos"), "", 0, 100),
    "animal_espera": (tr("Segundos parado hasta que se va solo"), tr("Sucesos"), "", 1, 300),
    "mareo_espera": (tr("Segundos de más en el andén por un viajero mareado"), tr("Sucesos"), "", 0, 600),
    "averiada_limite": (tr("Límite tras una señal averiada, con permiso"), tr("Sucesos"), "", 5, 200),
    "averiada_radio": (tr("Metros antes de la señal averiada desde los que se pide paso"), tr("Sucesos"), "", 10, 2000),
    "robo_busqueda": (tr("Nivel de búsqueda al robar un tren o un tranvía"), tr("Robo"), "", 1, 5),
    "robo_puntos": (tr("Puntos de delito que suma"), tr("Robo"), "", 0, 100),
    "robo_radio": (tr("Metros a los que tienes que estar para subir con la F"), tr("Robo"), "", 1, 50),
    "robo_rojo": (tr("Señales que el puesto de mando pone en rojo, por ciento"), tr("Robo"), "", 0, 100),
    "robo_espera": (tr("Segundos parado ante una de ellas hasta que llega la policía"), tr("Robo"), "", 1, 600),
    "robo_policia_estacion": (tr("Estaciones con la policía esperando, por ciento"), tr("Robo"), "", 0, 100),
}
_ENTEROS = ("pocos_max", "muchos_max", "curvas_min", "curvas_max", "pasos_min", "pasos_max", "tranvia_paradas_min", "tranvia_paradas_max", "vueltas_libre", "viajeros_min", "viajeros_max", "puntos",
            "ofertas", "multa_rojo", "multa_exceso", "multa_paso", "sucesos_max", "robo_busqueda")
# clave: (etiqueta, pestaña, huecos)
_FRASES = {
    "frases_megafonia": (tr("Aviso de la próxima estación"), tr("Megafonía"), "{estacion}"),
    "frases_megafonia_final": (tr("Aviso de la última"), tr("Megafonía"), "{estacion}"),
    "frases_megafonia_tranvia": (tr("Aviso de la próxima parada de tranvía"), tr("Megafonía"), "{estacion}"),
    "frases_anden": (tr("Megafonía del andén, en tren"), tr("Megafonía"), "{destino}"),
    "frases_anden_tranvia": (tr("Y en tranvía"), tr("Megafonía"), tr("{destino} y {linea}")),
    "frases_silbato": (tr("El silbato del jefe de estación"), tr("Megafonía"), ""),
    "frases_listo_tranvia": (tr("El tranvía puede arrancar"), tr("Megafonía"), ""),
    "frases_bien_parado": (tr("Paras en la marca"), tr("Andén y viajeros"), ""),
    "frases_corto": (tr("Te quedas corto"), tr("Andén y viajeros"), "{metros}"),
    "frases_pasado": (tr("Te pasas"), tr("Andén y viajeros"), "{metros}"),
    "frases_queja_corto": (tr("Queja por quedarte corto"), tr("Andén y viajeros"), ""),
    "frases_queja_pasado": (tr("Queja por pasarte"), tr("Andén y viajeros"), ""),
    "frases_perdida": (tr("Te pasas el andén entero"), tr("Andén y viajeros"), "{estacion}"),
    "frases_sin_parar": (tr("Sales sin abrir las puertas"), tr("Andén y viajeros"), "{estacion}"),
    "frases_puertas_pronto": (tr("Cierras antes de tiempo"), tr("Andén y viajeros"), ""),
    "frases_frenazo": (tr("Un frenazo"), tr("Andén y viajeros"), ""),
    "frases_sin_megafonia": (tr("No has anunciado la parada"), tr("Andén y viajeros"), ""),
    "frases_puntual": (tr("Llegas a la hora"), tr("Frases del horario"), "{estacion}"),
    "frases_retraso": (tr("Llegas tarde"), tr("Frases del horario"), tr("{estacion} y {retraso}")),
    "frases_adelanto": (tr("Llegas antes de hora"), tr("Frases del horario"), "{estacion}"),
    "frases_paga": (tr("Al cobrar"), tr("Frases del horario"), "{paga}"),
    "frases_sin_paga": (tr("Sin nada que cobrar"), tr("Frases del horario"), ""),
    "frases_rojo_rebasado": (tr("Rebasas una señal en rojo"), tr("Frases de las faltas"), ""),
    "frases_exceso": (tr("Exceso de velocidad"), tr("Frases de las faltas"), tr("{velocidad} y {limite}")),
    "frases_freno_seguridad": (tr("Frena el sistema de seguridad"), tr("Frases de las faltas"), ""),
    "frases_paso_sin_bocina": (tr("Paso a nivel sin bocina"), tr("Frases de las faltas"), "{nombre}"),
    "nombres_paso_nivel": (tr("Nombres de los pasos a nivel"), tr("Frases de las faltas"), tr("Uno por línea, como se dicen: «el camino de la vega».")),
    "frases_topera": (tr("Chocas con la topera"), tr("Frases de las faltas"), ""),
    "frases_robo_tren": (tr("Al robar un tren"), tr("Robo y puesto de mando"), ""),
    "frases_robo_tranvia": (tr("Al robar un tranvía"), tr("Robo y puesto de mando"), ""),
    "frases_policia_estacion": (tr("La policía espera en una estación"), tr("Robo y puesto de mando"), "{estacion}"),
    "frases_policia_rojo": (tr("Te ponen la señal en rojo"), tr("Robo y puesto de mando"), ""),
    "frases_policia_llega": (tr("Te alcanza la policía"), tr("Robo y puesto de mando"), ""),
    "frases_deposito": (tr("Al sacar uno vacío del depósito"), tr("Robo y puesto de mando"), "{modelo}"),
    "frases_mando_paso": (tr("Puesto de mando: paso por la señal averiada"), tr("Robo y puesto de mando"), "{limite}"),
    "frases_mando_mareo": (tr("Puesto de mando: ambulancia para el viajero"), tr("Robo y puesto de mando"), "{estacion}"),
    "frases_mando_nada": (tr("Puesto de mando: sin novedad"), tr("Robo y puesto de mando"), ""),
    "frases_mando_robo": (tr("Puesto de mando, si lo has robado"), tr("Robo y puesto de mando"), ""),
    "cargas": (tr("Qué lleva un mercancías"), tr("Robo y puesto de mando"), tr("Uno por línea. Para las líneas que no dicen las suyas.")),
    "avisos_estacion_tren": (tr("Metros a los que se avisa de la llegada a una estación"), tr("Avisos"), tr("Un número por línea. Desde mil, se dice el nombre; el primero por debajo dice que llega el andén, y los demás, solo los metros.")),
    "avisos_estacion_tranvia": (tr("Y a una parada de tranvía"), tr("Avisos"), tr("Un número por línea.")),
}


_G_CUA, _G_NIE, _G_OBR, _G_PER, _G_PEL = tr("Cuántos salen"), tr("La niebla"), tr("Las obras"), tr("Alguien en un paso a nivel"), tr("La pelea a bordo")
_NUM_SUCESOS = {
    "pocos_max": (tr("Con «pocos», sucesos por trayecto como mucho"), _G_CUA, tr("Con los normales, valen los números de Tren y tranvía."), 0, 20),
    "pocos_prob": (tr("Con «pocos», probabilidad de cada uno, por ciento"), _G_CUA, "", 0, 100),
    "muchos_max": (tr("Con «muchos», sucesos por trayecto como mucho"), _G_CUA, "", 0, 20),
    "muchos_prob": (tr("Con «muchos», probabilidad de cada uno, por ciento"), _G_CUA, "", 0, 100),
    "separacion_m": (tr("Metros entre un suceso de la vía y otro, como poco"), _G_CUA, "", 0, 5000),
    "parada_lejos_m": (tr("Metros a los que quedan de una estación, como poco"), _G_CUA, "", 0, 5000),
    "parada_lejos_tranvia_m": (tr("Y de una parada de tranvía"), _G_CUA, "", 0, 500),
    "niebla_limite": (tr("Límite en la niebla, en tren"), _G_NIE, tr("Kilómetros por hora."), 5, 300), "niebla_limite_tranvia": (tr("Y en tranvía"), _G_NIE, "", 5, 100),
    "niebla_largo": (tr("Metros que ocupa, en tren"), _G_NIE, "", 50, 20000), "niebla_largo_tranvia": (tr("Y en tranvía"), _G_NIE, "", 10, 5000),
    "niebla_aviso": (tr("Lo que baja la distancia de los avisos dentro de ella"), _G_NIE, tr("Con uno, se avisa como siempre."), 0.35, 1),
    "niebla_resta": (tr("Lo que resta de marcha suave no tocar la bocina"), _G_NIE, "", 0, 100),
    "obras_limite": (tr("Límite en las obras, en tren"), _G_OBR, tr("Kilómetros por hora."), 5, 300), "obras_limite_tranvia": (tr("Y en tranvía"), _G_OBR, "", 5, 100),
    "obras_largo": (tr("Metros que ocupan, en tren"), _G_OBR, "", 20, 20000), "obras_largo_tranvia": (tr("Y en tranvía"), _G_OBR, "", 10, 5000),
    "obras_multa": (tr("Sanción por no avisar a los obreros"), _G_OBR, "", 0, 10000),
    "persona_aparta_pct": (tr("Probabilidad de que se aparte con la bocina, por ciento"), _G_PER, "", 0, 100),
    "persona_espera_s": (tr("Segundos parado delante hasta que se aparta"), _G_PER, "", 0.5, 120), "persona_oye_m": (tr("Metros a los que oye la bocina"), _G_PER, "", 50, 5000),
    "persona_vel": (tr("Kilómetros por hora a los que llegar sin falta"), _G_PER, "", 1, 60), "persona_multa": (tr("Sanción por no frenar"), _G_PER, "", 0, 10000),
    "pelea_s": (tr("Segundos hasta que tiran del freno de alarma"), _G_PEL, "", 5, 600), "pelea_calma_pct": (tr("Probabilidad de que baste con pedir calma, por ciento"), _G_PEL, "", 0, 100),
    "vol_niebla": (tr("Volumen de la niebla"), _G_NIE, "", 0, 1), "vol_obras": (tr("Volumen de las obras"), _G_OBR, "", 0, 1), "vol_pelea": (tr("Volumen de la pelea"), _G_PEL, "", 0, 1),
}
_FRASES_SUCESOS = {
    "frases_niebla_sin": (tr("Has entrado sin tocar la bocina"), _G_NIE, ""), "frases_niebla_fin": (tr("Sales de la niebla"), _G_NIE, ""),
    "frases_obras_aparta": (tr("Los obreros se apartan"), _G_OBR, ""), "frases_obras_sin": (tr("No les has avisado"), _G_OBR, ""), "frases_obras_fin": (tr("Acaban las obras"), _G_OBR, ""),
    "frases_mando_pelea": (tr("El puesto de mando manda a la policía"), _G_PEL, "{estacion}"),
}


def _campos_ajuste(AJ=AJ, _NUMEROS=_NUMEROS, _FRASES=_FRASES):
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in AJ._n.items():
        e, grupo, ayuda, minimo, maximo = _NUMEROS[k]
        campos.append(c(k, e, "entero" if k in _ENTEROS else "decimal", ayuda, minimo=minimo, maximo=maximo,
                        defecto=int(serie) if float(serie).is_integer() else serie, **({} if grupo == "General" else {"grupo": grupo})))
    for k in AJ._l:
        e, grupo, huecos = _FRASES[k]
        ayuda = huecos if not huecos.startswith("{") and huecos else (tr("Una por línea; se dice una al azar. ") + (tr("Huecos: ") + huecos + "." if huecos else "")).strip()
        campos.append(c(k, e, "textos", ayuda, grupo=grupo))
    return campos


NOMBRES_TIPO_MODELO = {"tren": tr("Tren de viajeros"), "tranvia": tr("Tranvía"), "mercancias": tr("Tren de mercancías")}
NOMBRES_TIPO_LINEA = {"pasajeros": tr("Tren de viajeros, entre localidades"), "mercancias": tr("Tren de mercancías"), "tranvia": tr("Tranvía, dentro de una ciudad")}
_es_tren = lambda d: d.get("tipo", "pasajeros") != "tranvia"           # noqa: E731
_es_tranvia = lambda d: d.get("tipo") == "tranvia"                     # noqa: E731
_es_animal = lambda d: d.get("tipo") == "animal"                       # noqa: E731
_es_persona = lambda d: d.get("tipo") == "persona_paso"                # noqa: E731
_se_aparta = lambda d: d.get("tipo") in ("animal", "persona_paso")     # noqa: E731
_es_pelea = lambda d: d.get("tipo") == "pelea"                         # noqa: E731

ESQUEMAS = {
    "ajuste_ferro": {"titulo": tr("Tren y tranvía: números y frases"),
                     "resumen": lambda d: tr('Límite del tren, {a}; del tranvía, {b}; manipulador de {c} puntos').format(a=d.get("limite_tren", 120), b=d.get("limite_tranvia", 50), c=d.get("puntos", 4)),
                     "campos": _campos_ajuste()},
    "ajuste_sucesos_tren": {"titulo": tr("Sucesos del tren: números y frases"), "resumen": lambda d: tr("Con «muchos», hasta {n} por trayecto").format(n=d.get("muchos_max", 5)),
                            "campos": _campos_ajuste(AJS, _NUM_SUCESOS, _FRASES_SUCESOS)},
    "modelo_tren": {"titulo": tr("Tren o tranvía: cómo va"), "resumen": lambda d: tr('{n}: {v} kilómetros por hora, {l} metros').format(n=d.get("nombre", d.get("id", "?")), v=d.get("vel_max", "?"), l=d.get("largo", "?")), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Con el de uno del juego (regional, tranvia o mercancias), tu mod cambia ese.")),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Como se dice en la cabina: «Tren regional eléctrico».")),
        c("tipo", tr("Tipo"), "opcion", tr("Qué líneas lo usan cuando no dicen otro modelo."), ops=[(t, NOMBRES_TIPO_MODELO[t]) for t in TIPOS_MODELO], req=True, defecto="tren"),
        c("desc", tr("Descripción"), "largo"),
        c("vel_max", tr("Velocidad máxima, en kilómetros por hora"), "decimal", minimo=10, maximo=400, defecto=120, grupo=tr("Marcha")),
        c("acel", tr("Aceleración a toda tracción, en metros por segundo cada segundo"), "decimal", tr("Un tren de viajeros, cerca de 1; uno de mercancías, mucho menos."), minimo=0.05, maximo=5, defecto=0.8, grupo=tr("Marcha")),
        c("freno", tr("Frenada con todo el freno de servicio"), "decimal", tr("En las mismas unidades. Cuanto más bajo, más pronto hay que empezar a frenar."), minimo=0.1, maximo=5, defecto=1.0, grupo=tr("Marcha")),
        c("emergencia", tr("Frenada con el freno de emergencia"), "decimal", minimo=0.2, maximo=8, defecto=1.5, grupo=tr("Marcha")),
        c("largo", tr("Largo, en metros"), "decimal", tr("Un límite vale hasta que pasa la cola."), minimo=10, maximo=2000, defecto=75, grupo=tr("Marcha")),
        c("toneladas", tr("Toneladas"), "decimal", tr("Solo se dice."), minimo=1, maximo=100000, defecto=160, grupo=tr("Marcha")),
        c("plazas", tr("Plazas de viajeros"), "entero", minimo=0, maximo=5000, defecto=220, grupo=tr("Marcha")),
        c("motor", tr("Sonido del motor"), "ref", tr("En bucle; sube de tono con la velocidad."), ref="sonido", grupo=tr("Sonidos")),
        c("tono", tr("Tono del motor"), "decimal", tr("1 es el del sonido tal cual."), minimo=0.2, maximo=3, defecto=1.0, grupo=tr("Sonidos")),
        c("rodar", tr("Sonido de la rodadura"), "ref", tr("El traqueteo de las vías, en bucle."), ref="sonido", grupo=tr("Sonidos")),
        c("bocina", tr("Sonido de la bocina"), "ref", tr("O de la campana, en un tranvía."), ref="sonido", grupo=tr("Sonidos")),
    ]},
    "parada_tren": {"titulo": tr("Parada de una línea de tren"), "resumen": lambda d: tr('{m}: {km} kilómetros desde la anterior').format(m=d.get("nombre") or d.get("mapa", "?"), km=d.get("km", tr("los de serie"))), "campos": [
        c("mapa", tr("Localidad"), "ref", tr("Tiene que tener estación de tren, salvo si la parada dice su lugar."), ref="mapa", req=True),
        c("km", tr("Kilómetros desde la parada anterior"), "decimal", tr("En la primera no cuenta. Sin valor, se sacan de la carretera."), minimo=0.5, maximo=500),
        c("limite", tr("Límite del tramo que llega hasta aquí"), "entero", tr("En kilómetros por hora. Sin valor, el de la línea."), minimo=5, maximo=400),
        c("lugar", tr("Lugar donde acaba, en vez de la estación"), "ref", tr("Por ejemplo, la terminal del puerto: ahí te bajas."), ref="lugar"),
        c("nombre", tr("Nombre de la parada"), ayuda=tr("Sin valor, el de la estación o el del lugar.")),
    ]},
    "linea_tren": {"titulo": tr("Línea de tren o de tranvía"), "resumen": lambda d: tr('{n}, {t}').format(n=d.get("nombre", d.get("id", "?")), t=NOMBRES_TIPO_LINEA.get(d.get("tipo", "pasajeros"), "?")), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Como se dice en las salidas: «Regional de la costa».")),
        c("tipo", tr("Tipo"), "opcion", tr("Al cambiarlo aparecen los campos propios de ese tipo."), ops=[(t, NOMBRES_TIPO_LINEA[t]) for t in TIPOS_LINEA], req=True, recarga=True, defecto="pasajeros"),
        c("modelo", tr("Modelo"), "ref", tr("Uno de la sección Trenes y tranvías. Sin valor, el de serie de su tipo."), ref="modelo_tren"),
        c("limite", tr("Límite de la línea, en kilómetros por hora"), "entero", tr("Sin valor, el de serie de su tipo. Nunca más que la velocidad máxima del modelo."), minimo=5, maximo=400),
        c("titulo", tr("Licencia que pide"), "ref", tr("Sin valor, la licencia de conducción ferroviaria."), ref="titulo_estudios"),
        c("paradas", tr("Paradas, en orden"), "lista", tr("De una punta a la otra. Se puede conducir en los dos sentidos."), sub="parada_tren", si=_es_tren),
        c("para_en_todas", tr("Para en todas las estaciones"), "si_no", tr("Con no, solo en la primera y la última, como un mercancías."), si=_es_tren),
        c("solo_ida", tr("Solo en el sentido escrito"), "si_no", tr("Con sí, no se ofrece la vuelta."), si=_es_tren),
        c("cargas", tr("Qué lleva"), "textos", tr("Uno por línea. Sin valor, lo de los números y las frases."), si=lambda d: d.get("tipo") == "mercancias"),
        c("mapa", tr("Ciudad del tranvía"), "ref", tr("El tranvía recorre las vías y las paradas que tiene esa ciudad."), ref="mapa", si=_es_tranvia),
        c("salidas", tr("Horas de salida"), "textos", tr("Una por línea, como 14:30. Sin ninguna, una cada tantos minutos."), grupo=tr("Horario y paga")),
        c("cada", tr("Una salida cada tantos minutos"), "entero", minimo=5, maximo=1440, grupo=tr("Horario y paga")),
        c("desde", tr("Desde la hora"), ayuda=tr("Como 6:00."), grupo=tr("Horario y paga")),
        c("hasta", tr("Hasta la hora"), ayuda=tr("Como 23:30."), grupo=tr("Horario y paga")),
        c("pago_base", tr("Paga fija del servicio"), "entero", minimo=0, maximo=1000000, grupo=tr("Horario y paga")),
        c("pago_km", tr("Y por kilómetro"), "decimal", minimo=0, maximo=100000, grupo=tr("Horario y paga")),
        c("pago_parada", tr("Y por parada"), "decimal", minimo=0, maximo=100000, grupo=tr("Horario y paga")),
    ]},
    "suceso_tren": {"titulo": tr("Suceso de la vía"), "resumen": lambda d: d.get("nombre", d.get("id", "?")), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Solo para el editor.")),
        c("tipo", tr("Qué pasa"), "opcion", tr("Al cambiarlo aparecen los campos propios de ese tipo."), req=True, recarga=True, defecto="animal",
          ops=[("animal", tr("Un animal en la vía: bocina o frenar")), ("mareo", tr("Un viajero se encuentra mal: avisar al puesto de mando")),
               ("senal_averiada", tr("Una señal averiada: parar y pedir paso")), ("retraso", tr("Retraso en el andén: recuperar tiempo")),
               ("niebla", tr("Niebla: límite más bajo y tocar la bocina")), ("obras", tr("Obras en la vía: límite bajo y avisar con la bocina")),
               ("persona_paso", tr("Alguien en un paso a nivel: bocina, o parar y esperar")), ("pelea", tr("Pelea a bordo: pedir calma o avisar al puesto de mando"))]),
        c("peso", tr("Cuánto sale"), "entero", tr("Entre los que valen para el trayecto, se sortea con estos pesos."), minimo=0, maximo=1000, defecto=10),
        c("en_tren", tr("En los trenes de viajeros"), "si_no", defecto=True),
        c("en_mercancias", tr("En los de mercancías"), "si_no", tr("Un mareo o un retraso en el andén necesitan viajeros."), defecto=True),
        c("en_tranvia", tr("En el tranvía"), "si_no", defecto=True),
        c("animales", tr("Animales"), "textos", tr("Uno por línea, como se dicen: «una vaca»."), si=_es_animal),
        c("quienes", tr("Quién está en el paso a nivel"), "textos", tr("Uno por línea, como se dicen: «una ciclista»."), si=_es_persona),
        c("paso", tr("Nombre del paso a nivel, si no hay otro por delante"), ayuda=tr("Con su artículo: el camino viejo."), si=_es_persona),
        c("sonido", tr("Sonido"), "ref", tr("De un animal o de alguien en un paso a nivel, el que suena al verlo; de la niebla, las obras y la pelea, uno en bucle."), ref="sonido",
          si=lambda d: _es_animal(d) or d.get("tipo") in TIPOS),
        c("segundos", tr("Segundos de retraso"), "entero", minimo=1, maximo=600, si=lambda d: d.get("tipo") == "retraso"),
        c("frases", tr("Lo que se dice"), "textos", tr("Una por línea; se dice una al azar. Huecos: {animal}, {distancia}, {limite}, {quien}, {nombre}, {vagon}, {estacion} y {segundos}, según el suceso."), grupo=tr("Frases")),
        c("frases_ido", tr("Se aparta de la vía"), "textos", tr("Huecos: {animal} o {quien}."), si=_se_aparta, grupo=tr("Frases")),
        c("frases_quieto", tr("No se va con la bocina"), "textos", tr("Huecos: {animal} o {quien}."), si=_se_aparta, grupo=tr("Frases")),
        c("frases_golpe", tr("Lo arrollas"), "textos", "{animal}", si=_es_animal, grupo=tr("Frases")),
        c("frases_despacio", tr("Llegas despacio hasta él"), "textos", "{animal}", si=_es_animal, grupo=tr("Frases")),
        c("frases_ambulancia", tr("Le atienden en la estación"), "textos", si=lambda d: d.get("tipo") == "mareo", grupo=tr("Frases")),
        c("frases_susto", tr("No frenas y se aparta en el último segundo"), "textos", "{quien}", si=_es_persona, grupo=tr("Frases")),
        c("frases_calma", tr("Pides calma y basta"), "textos", si=_es_pelea, grupo=tr("Frases")),
        c("frases_sin_calma", tr("Pides calma y no basta"), "textos", si=_es_pelea, grupo=tr("Frases")),
        c("frases_policia", tr("La policía sube en la parada"), "textos", "{estacion}", si=_es_pelea, grupo=tr("Frases")),
        c("frases_alarma", tr("Tiran del freno de alarma"), "textos", si=_es_pelea, grupo=tr("Frases")),
        c("frases_sin_aviso", tr("No avisaste"), "textos", si=lambda d: d.get("tipo") in ("mareo", "pelea"), grupo=tr("Frases")),
    ]},
}
SECCIONES = [("ferrocarril", tr("Tren y tranvía: números y frases"), "ajuste_ferro"), ("trenes", tr("Trenes y tranvías: cómo va cada uno"), "modelo_tren"),
             ("lineas_tren", tr("Líneas de tren y de tranvía: paradas, límites y horarios"), "linea_tren"), ("sucesos_tren", tr("Sucesos de la vía"), "suceso_tren"),
             ("ajuste_sucesos_tren", tr("Sucesos del tren: números y frases"), "ajuste_sucesos_tren")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next(k for k, x in enumerate(secciones) if x[0] == "mapa_aire") + 1
    secciones[pos:pos] = SECCIONES
