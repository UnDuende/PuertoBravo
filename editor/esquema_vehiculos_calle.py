"""Esquema del editor para los vehículos en la calle (1.8.1; data/datos/vehiculos_calle.json, juego/vehiculos_calle.py): los
números y las frases de los atropellos, los coches parados, los bomberos, la manguera y la grúa; las clases de masa de los
vehículos y las lesiones que deja un atropello."""
from juego.i18n import tr
from juego import vehiculos_calle


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_G_ATRO = tr("Atropellos y lesiones")
_G_PIE = tr("Coches parados, a pie")
_G_FUEGO = tr("Fuegos y bomberos")
_G_MANG = tr("La manguera")
_G_GRUA = tr("La grúa")
_G_ATASCO = tr("Atascos")
_G_X = tr("Acciones con la X en un vehículo")

# clave: (etiqueta, grupo, ayuda, mínimo, máximo)
_NUMEROS = {
    "vel_minima": (tr("Metros por segundo desde los que un vehículo te atropella"), _G_ATRO, tr("Más despacio, solo te roza."), 0.5, 50),
    "dano_min": (tr("Daño mínimo de un atropello"), _G_ATRO, "", 0.5, 200),
    "vuelo_min": (tr("Metros que vuela el peatón al darle el coche, como poco"), _G_ATRO, "", 0, 30),
    "vuelo_max": (tr("Y como mucho"), _G_ATRO, "", 0, 30),
    "vuelo_por_vel": (tr("Metros de vuelo por cada metro por segundo del coche"), _G_ATRO, "", 0, 5),
    "atropello_frena": (tr("Lo que le queda a la velocidad del coche tras atropellar"), _G_ATRO, tr("0,8 es un ochenta por ciento."), 0.1, 1),
    "suelo_min": (tr("Segundos que el herido se queda en el suelo, como poco"), _G_ATRO, "", 0, 60),
    "suelo_max": (tr("Y como mucho"), _G_ATRO, "", 0, 120),
    "suelo_por_dano": (tr("Segundos de más en el suelo por cada punto de daño"), _G_ATRO, "", 0, 5),
    "gemido_metros": (tr("Metros a los que se oye gemir al herido"), _G_ATRO, "", 0, 100),
    "gemido_cada": (tr("Segundos entre un gemido y el siguiente"), _G_ATRO, "", 0.2, 30),
    "levanta_metros": (tr("Metros a los que se dice que el herido se levanta"), _G_ATRO, "", 0, 100),
    "botin_dinero_pct": (tr("Probabilidad de que se le caiga la cartera al atropellarlo"), _G_ATRO, tr("De 0 a 100, por ciento."), 0, 100),
    "botin_dinero_min": (tr("Euros de la cartera, como poco"), _G_ATRO, "", 0, 10000),
    "botin_dinero_max": (tr("Y como mucho"), _G_ATRO, "", 0, 10000),
    "botin_objeto_pct": (tr("Probabilidad de que se le caiga un objeto de valor"), _G_ATRO, tr("Si es policía no se le cae."), 0, 100),
    "botin_herido_pct": (tr("Lo que se multiplican esas probabilidades si solo queda herido"), _G_ATRO, tr("De 0 a 100, por ciento."), 0, 100),
    "escena_metros": (tr("Metros a los que se queda la escena de un atropello con muerto"), _G_ATRO, tr("Más lejos, se retira el cuerpo."), 50, 1000),
    "escena_seg": (tr("Segundos que se queda la escena de un atropello con muerto"), _G_ATRO, "", 10, 3600),
    "sangra_aviso": (tr("Segundos entre un aviso de que sangras y el siguiente"), _G_ATRO, "", 0, 600),
    "hospital_horas": (tr("Horas que pasas en el hospital para curarte una lesión"), _G_ATRO, "", 0.25, 72),
    "aviso_metros": (tr("Metros por delante a los que avisa un coche parado"), _G_PIE, "", 0.3, 10),
    "aviso_cada": (tr("Segundos entre un aviso y el siguiente"), _G_PIE, "", 0.2, 20),
    "obstaculo_vel": (tr("Velocidad por debajo de la que un vehículo cuenta como parado"), _G_PIE, tr("En metros por segundo. Más deprisa, te atropella."), 0.1, 10),
    "holgura": (tr("Metros de holgura alrededor de cada vehículo"), _G_PIE, tr("Lo que ocupa tu cuerpo: con cero, llegas a rozar la chapa."), 0, 3),
    "restos_segundos": (tr("Segundos que arden los restos de un vehículo"), _G_FUEGO, "", 5, 3600),
    "incendio_segundos": (tr("Segundos que arde un local"), _G_FUEGO, "", 5, 7200),
    "restos_radio": (tr("Metros a los que quema el fuego"), _G_FUEGO, "", 0.5, 30),
    "restos_dano": (tr("Daño por segundo si te metes en el fuego"), _G_FUEGO, tr("Con cero, no quema."), 0, 100),
    "bomberos_espera_min": (tr("Segundos hasta que salen los bomberos, como poco"), _G_FUEGO, "", 1, 600),
    "bomberos_espera_max": (tr("Y como mucho"), _G_FUEGO, "", 1, 900),
    "bomberos_limite": (tr("Segundos que tiene el camión para llegar"), _G_FUEGO, tr("Pasado ese tiempo, para donde esté y apaga desde allí."), 10, 600),
    "bomberos_apagan": (tr("Segundos que tardan en apagarlo"), _G_FUEGO, "", 1, 300),
    "manguera_agua": (tr("Segundos de agua del depósito"), _G_MANG, tr("Se llena en el parque de bomberos, con el camión parado."), 5, 3600),
    "manguera_alcance": (tr("Metros a los que llega el chorro"), _G_MANG, "", 2, 100),
    "manguera_potencia": (tr("Lo que apaga por segundo"), _G_MANG, tr("Un fuego tiene 100: con 25, se apaga en cuatro segundos."), 1, 1000),
    "manguera_coche": (tr("Segundos de agua para salvar un vehículo en llamas"), _G_MANG, "", 0.1, 30),
    "manguera_vel": (tr("Velocidad máxima con la manguera abierta"), _G_MANG, tr("En metros por segundo. Más deprisa, se cierra."), 0.5, 40),
    "mojar_alcance": (tr("Metros a los que empapa a la gente"), _G_MANG, "", 1, 60),
    "mojar_agente": (tr("Búsqueda por empapar a un agente"), _G_MANG, tr("Con cero, no es delito."), 0, 10),
    "apagar_ciudadania": (tr("Ciudadanía que sube por apagar un fuego"), _G_MANG, tr("Si no estás de servicio."), 0, 50),
    "apagar_paga": (tr("Lo que te pagan por apagar un fuego de servicio"), _G_MANG, tr("Trabajando de bombero."), 0, 100000),
    "grua_alcance": (tr("Metros por delante o por detrás a los que se engancha un coche"), _G_GRUA,
                     tr("Con el margen amplio o normal de Opciones, esos metros agrandados, en cualquier dirección."), 2, 30),
    "grua_vel": (tr("Velocidad máxima para enganchar"), _G_GRUA, tr("En metros por segundo."), 0.1, 20),
    "grua_distancia": (tr("Metros a los que va el coche remolcado"), _G_GRUA, "", 3, 20),
    "grua_vel_factor": (tr("Velocidad con un coche enganchado, de 0 a 1"), _G_GRUA, tr("La parte de la velocidad máxima de la grúa."), 0.1, 1),
    "grua_delito": (tr("Búsqueda por llevarte un coche ajeno"), _G_GRUA, tr("Solo si alguien lo ve. Con cero, no es delito."), 0, 10),
    "grua_taller": (tr("Lo que paga un taller por traerle un coche"), _G_GRUA, tr("En el desguace pagan lo que valga, como al venderlo. Con cero, nada."), 0, 100000),
    "grua_lateral": (tr("Metros de lado a los que se engancha un coche, con el margen estricto"), _G_X,
                     tr("Con el margen estricto, el coche tiene que estar en la línea de la grúa: delante o detrás, y de lado a menos de esto."), 0.5, 15),
    "grua_lista": (tr("Coches que salen, como mucho, en la lista para elegir cuál engancha la grúa"), _G_X, tr("Del más cercano al más lejano."), 2, 12),
    "camilla_radio": (tr("Metros del herido o de urgencias a los que sale la camilla, con el margen estricto"), _G_X,
                      tr("Con amplio o normal, agrandados según el grado."), 3, 100),
    "x_parado_vel": (tr("Velocidad por debajo de la que el vehículo cuenta como parado junto al herido o al coche del servicio de grúa"), _G_X,
                     tr("En metros por segundo, con el margen estricto."), 0.1, 20),
    "x_margen_amplio": (tr("Por cuánto se multiplican los metros con el margen amplio"), _G_X,
                        tr("Los de la grúa, la camilla y la manguera. 1 es como el estricto."), 1, 5),
    "x_margen_normal": (tr("Y con el margen normal"), _G_X, "", 1, 5),
    "x_vel_amplio": (tr("Por cuánto se multiplica la velocidad a la que aún vale la X, con el margen amplio"), _G_X,
                     tr("Para enganchar, sacar la camilla o abrir la manguera sin parar del todo el vehículo. 1 es como el estricto."), 1, 5),
    "x_vel_normal": (tr("Y con el margen normal"), _G_X, "", 1, 5),
    "x_guia_metros": (tr("Metros a los que la grúa busca el coche más cercano para decir dónde está"), _G_X,
                      tr("Con la guía de la X puesta en Opciones."), 10, 2000),
    "x_baliza_metros": (tr("Metros a los que suena el toque que marca hacia dónde queda lo que buscas"), _G_X,
                        tr("Suena hacia allí, como mucho a esta distancia, para que se oiga aunque esté lejos."), 2, 100),
    "atasco_normal": (tr("Segundos parado en un atasco antes de salir de él, con la opción normal"), _G_ATASCO,
                      tr("Pasado ese tiempo, el coche que estorba se aparta o el que conduce lo rodea. Sin contar los semáforos en rojo."), 3, 600),
    "atasco_rapido": (tr("Y con la opción enseguida"), _G_ATASCO, "", 3, 600),
    "atasco_paciente": (tr("Y con la opción con paciencia"), _G_ATASCO, "", 3, 600),
    "atasco_lejos": (tr("Metros desde los que un coche del tráfico atascado se va sin más"), _G_ATASCO,
                     tr("Más cerca, primero da media vuelta para salir por donde ha venido."), 10, 500),
}
_FRASES = {
    "frases_atropello": (tr("Te atropellan"), "{vehiculo} o {Vehiculo}"),
    "frases_atropello_muerto": (tr("Un peatón muerto por el coche"), "{metros} y {botin}"),
    "frases_atropello_herido": (tr("Un peatón herido por el coche"), "{metros} y {botin}"),
    "frases_botin_suelo": (tr("Lo que se le cae al suelo"), "{lista}"),
    "frases_sin_botin": (tr("Un muerto sin nada encima"), ""),
    "frases_herido_se_levanta": (tr("El herido se levanta"), ""),
    "frases_mortal": (tr("Un atropello mortal"), "{vehiculo} o {Vehiculo}"),
    "frases_leve": (tr("Sin nada roto"), ""), "frases_curada": (tr("Una lesión curada"), "{lesion} o {Lesion}"),
    "frases_sangras": (tr("Sigues sangrando"), ""), "frases_hospital": (tr("Te atienden en el hospital"), "{lesion} y {horas}"),
    "frases_ambulancia": (tr("La ambulancia del móvil te lleva al hospital por una lesión"), "{hospital}, {lesion}, {horas}, {euros} y {hora}"),
    "frases_ambulancia_sitio": (tr("La ambulancia del móvil te cura en el sitio"), "{euros}"),
    "frases_ambulancia_mision": (tr("La ambulancia del móvil, con una misión en marcha"), "{lesion}"),
    "frases_choque_coche": (tr("Chocas a pie con un coche parado"), "{vehiculo}"), "frases_restos": (tr("Los restos que arden"), "{vehiculo}"),
    "frases_quema": (tr("Te quemas"), ""), "frases_bomberos_vienen": (tr("Vienen los bomberos"), ""),
    "frases_bomberos_apagan": (tr("Los bomberos apagan el fuego"), "{situar}"), "frases_bomberos_se_van": (tr("Los bomberos se van"), ""),
    "frases_apagado": (tr("Un fuego se apaga solo"), ""), "frases_apagas": (tr("Apagas un fuego con la manguera"), ""),
    "frases_apagas_coche": (tr("Salvas un vehículo en llamas"), "{vehiculo}"), "frases_manguera_on": (tr("Abres la manguera"), "{segundos}"),
    "frases_manguera_off": (tr("Cierras la manguera"), ""), "frases_sin_agua": (tr("Sin agua"), ""), "frases_rellenar": (tr("Depósito lleno"), ""),
    "frases_mojar": (tr("Empapas a alguien"), "{nombre}"), "frases_mojar_agente": (tr("Empapas a un agente"), ""),
    "frases_enganchar": (tr("Enganchas un coche"), "{vehiculo}"), "frases_soltar": (tr("Sueltas un coche"), "{vehiculo}"),
    "frases_taller": (tr("Lo dejas en un taller"), "{vehiculo} y {euros}"), "frases_taller_tuyo": (tr("Dejas el tuyo en un taller"), "{vehiculo}"),
    "frases_desguace": (tr("Lo dejas en el desguace"), "{vehiculo} y {euros}"), "frases_sin_nada": (tr("No hay nada que enganchar"), ""),
    "frases_grua_servicio": (tr("La X, de servicio con la grúa"), ""),
    "frases_grua_ninguno": (tr("No hay ningún coche al alcance de la grúa, con el margen amplio o normal"), "{metros}"),
    "frases_grua_cerca": (tr("Ningún coche al alcance de la grúa: dónde está el más cercano"), "{vehiculo} y {donde}"),
    "frases_grua_lista": (tr("Varios coches al alcance de la grúa: el título de la lista"), "{n}"),
    "frases_grua_protesta": (tr("Enganchas un coche con alguien dentro: se baja y protesta"), "{quien}, {Quien} y {vehiculo}"),
    "frases_guia_recoger": (tr("De servicio con la grúa: dónde está el coche que hay que recoger"), "{donde}"),
    "frases_guia_destino": (tr("De servicio con la grúa: dónde está el destino"), "{lugar} y {donde}"),
    "frases_guia_herido": (tr("La camilla lejos del herido: dónde está"), "{donde}"),
    "frases_guia_urgencias": (tr("La camilla lejos de urgencias: dónde está"), "{lugar} y {donde}"),
    "frases_guia_fuego": (tr("La manguera sin fuego al alcance: dónde está el más cercano"), "{nombre}, {donde} y {alcance}"),
    "frases_atasco_aparta": (tr("En un atasco, el coche que estorba se aparta"), "{quien}, {vehiculo} o {Vehiculo}"),
    "frases_atasco_rodea": (tr("En un atasco, quien conduce rodea el vehículo que no se mueve"), "{quien}, {vehiculo} o {Vehiculo}"),
}
_ENTEROS = ("grua_taller", "apagar_paga", "grua_lista", "botin_dinero_min", "botin_dinero_max")


def _campos_ajuste():
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in vehiculos_calle.AJ._n.items():
        e, grupo, ayuda, minimo, maximo = _NUMEROS[k]
        campos.append(c(k, e, "entero" if k in _ENTEROS else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=grupo,
                        defecto=int(serie) if float(serie).is_integer() else serie))
    for k in vehiculos_calle.AJ._l:
        e, huecos = _FRASES[k]
        campos.append(c(k, e, "textos", (tr("Una por línea; se dice una al azar. ") + (tr("Huecos: ") + huecos + "." if huecos else "")).strip(), grupo=tr("Frases")))
    return campos


ESQUEMAS = {
    "ajuste_vehiculos_calle": {"titulo": tr("Los vehículos en la calle: números y frases"),
                               "resumen": lambda d: tr('Daño mínimo {get}, restos {get2} segundos').format(get=d.get("dano_min", 8), get2=d.get("restos_segundos", 150)),
                               "campos": _campos_ajuste()},
    "masa_vehiculo": {"titulo": tr("Clase de masa de los vehículos"), "resumen": lambda d: tr('{get}: {get2} kilos').format(get=d.get("nombre", "?"), get2=d.get("masa", 0)), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("tren y tranvía son los de las vías; turismo es la clase de los vehículos que no dicen otra.")),
        c("nombre", tr("Cómo se dice, con su artículo"), req=True, ayuda=tr("Va en mitad de una frase: un camión, una moto.")),
        c("masa", tr("Kilos que pesa"), "decimal", tr("Solo para leerlo y comparar: el daño lo deciden los campos de abajo."), minimo=1, maximo=1000000, defecto=1300),
        c("modelos", tr("Vehículos de esta clase"), "refs", tr("Los que se nombran aquí son de esta clase, digan lo que digan sus motores."), ref="modelo"),
        c("motores", tr("Sonidos de motor de esta clase"), "refs",
          tr("Lista de sonidos de motor, no de vehículos: cada vehículo tiene en su modelo el sonido de motor que se oye al conducirlo. "
             "Un vehículo que no se nombra en «Vehículos de esta clase» de ninguna clase es de la clase cuyo sonido de motor sea el suyo. "
             "Por ejemplo, poner aquí el sonido de motor de camión hace que todos los vehículos que suenan así pesen y golpeen como esta clase."), ref="sonido"),
        c("vel_mortal", tr("Velocidad desde la que puede matar"), "decimal", tr("En metros por segundo. Con cero, nunca mata de golpe."), minimo=0, maximo=100, defecto=17),
        c("mortal_pct", tr("Probabilidad de que mate a esa velocidad, por ciento"), "decimal", minimo=0, maximo=100, defecto=50),
        c("dano_ms", tr("Daño por cada metro por segundo"), "decimal", tr("Si no mata: la velocidad por esto, con el daño mínimo de los números."), minimo=0, maximo=100, defecto=4),
        c("fractura_vel", tr("Velocidad desde la que rompe huesos"), "decimal", tr("En metros por segundo."), minimo=0, maximo=100, defecto=7),
        c("fractura_pct", tr("Probabilidad de romper un hueso, por ciento"), "decimal", minimo=0, maximo=100, defecto=45),
        c("herida_pct", tr("Probabilidad de dejar una herida que sangra, por ciento"), "decimal", tr("Si no rompe nada."), minimo=0, maximo=100, defecto=40),
        c("largo", tr("Metros de largo"), "decimal", tr("Lo que ocupa parado, para no atravesarlo a pie. Con cero, el de un coche."), minimo=0, maximo=40, defecto=4.6),
        c("ancho", tr("Metros de ancho"), "decimal", minimo=0, maximo=10, defecto=1.9),
        c("sonido", tr("Sonido del golpe"), "ref", ref="sonido", defecto="golpe")]},
    "lesion": {"titulo": tr("Lesión de un atropello"), "resumen": lambda d: tr('{get}: {get2} horas').format(get=d.get("nombre", "?"), get2=d.get("horas", 0)), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("herida es la que sale cuando no se rompe nada.")),
        c("nombre", tr("Cómo se dice, con su artículo"), req=True, ayuda=tr("Va en mitad de una frase: la pierna rota.")),
        c("aviso", tr("Lo que se dice al hacértela"), req=True, ayuda=tr("Qué te pasa y cómo se cura.")),
        c("fractura", tr("Es un hueso roto"), "si_no", tr("Las fracturas salen en los golpes fuertes; la que no lo es, cuando no se rompe nada.")),
        c("velocidad", tr("Velocidad a pie, de 0,1 a 1"), "decimal", tr("1 es como siempre."), minimo=0.1, maximo=1, defecto=1),
        c("correr", tr("Se puede correr"), "si_no", defecto=True),
        c("punteria", tr("Lo que cambia la puntería"), "decimal", tr("Negativo, apuntas peor: -0,2 es bastante."), minimo=-1, maximo=1, defecto=0),
        c("sangra", tr("Salud que pierdes por minuto"), "decimal", tr("Con cero, no sangra. Un botiquín para la sangre."), minimo=0, maximo=100, defecto=0),
        c("horas", tr("Horas del juego que tarda en curarse sola"), "decimal", minimo=0.1, maximo=2000, defecto=48),
        c("precio", tr("Lo que cuesta curarla en un hospital"), "entero", minimo=0, maximo=100000, defecto=300),
        c("peso", tr("Frecuencia entre las fracturas"), "decimal", tr("Cuanto más alto, más veces sale. Con cero, nunca."), minimo=0, maximo=1000, defecto=1),
        c("sonido", tr("Sonido al hacértela"), "ref", ref="sonido", defecto="hueso_roto")]},
}
SECCIONES = [("vehiculos_calle", tr("Los vehículos en la calle: números y frases"), "ajuste_vehiculos_calle"),
             ("masas_vehiculo", tr("Clases de masa de los vehículos"), "masa_vehiculo"), ("lesiones", tr("Lesiones de los atropellos"), "lesion")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "vehiculos"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
