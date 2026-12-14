"""Esquema del editor para trabajar detrás del mostrador y para los locales que tomas (issue 55): la jornada de
dependiente, los clientes, los mostradores con sus secciones, las clases de local, las reglas para tomarlos y sus
consecuencias, y el concesionario propio con sus compradores."""
from juego.i18n import tr
from juego.dependiente import AJ as AJD
from juego.locales import AJ as AJT, AJC


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


# clave: (etiqueta, pestaña, ayuda, mínimo, máximo)
_NUM_DEP = {
    "clientes_min": (tr("Clientes de una jornada, como poco"), tr("General"), "", 1, 30),
    "clientes_max": (tr("Y como mucho"), tr("General"), "", 1, 30),
    "articulos_max": (tr("Cosas que pide un cliente, como mucho"), tr("General"), "", 1, 10),
    "paciencia": (tr("Pasos que espera un cliente antes de irse"), tr("General"), tr("Cada vez que vas de una sección a otra es un paso. Un cliente puede tener la suya en sus datos."), 2, 100),
    "paciencia_prisa": (tr("Pasos que espera quien tiene prisa"), tr("General"), "", 2, 100),
    "opciones": (tr("Cifras para elegir al decir el precio y el cambio"), tr("General"), tr("Una es la buena."), 2, 8),
    "horas": (tr("Horas que dura la jornada entera"), tr("General"), "", 1, 16),
    "prob_tarea": (tr("Probabilidad de una tarea tras cada cliente, por ciento"), tr("General"), tr("Reponer, colocar un pedido o mirar lo que caduca."), 0, 100),
    "charla_minutos": (tr("Minutos que se van al escuchar al charlatán o ayudar a una persona mayor"), tr("General"), "", 0, 240),
    "extra_contento": (tr("Extra por cada cliente contento, en euros"), tr("Paga"), "", 0, 10000),
    "extra_caja": (tr("Extra si la caja cuadra, en euros"), tr("Paga"), "", 0, 10000),
    "propina_max": (tr("Propina más alta de un cliente contento, en euros"), tr("Paga"), tr("Con cero, no hay propinas."), 0, 1000),
    "servicio_extra": (tr("Jornadas de más que cuenta una jornada buena para ascender"), tr("Paga"), "", 0, 10),
    "descuento_pct": (tr("Descuento que puedes hacer, por ciento"), tr("Paga"), tr("Trabajando para otro, lo que rebajas falta en la caja."), 0, 90),
    "nota_buena": (tr("Nota desde la que la jornada es buena"), tr("Nota"), tr("De cero a cien."), 1, 100),
    "nota_mala": (tr("Nota por debajo de la que es mala"), tr("Nota"), "", 0, 100),
    "nota_inicio": (tr("Nota con la que se empieza"), tr("Nota"), "", 0, 100),
    "nota_contento": (tr("Lo que suma cada cliente contento"), tr("Nota"), "", 0, 100),
    "nota_enfado": (tr("Lo que resta cada cliente que se va enfadado"), tr("Nota"), "", 0, 100),
    "nota_error": (tr("Lo que resta cada error"), tr("Nota"), tr("Traer lo que no es, cobrar mal o dar mal el cambio. Una tarea mal hecha resta la mitad."), 0, 100),
    "nota_tarea": (tr("Lo que suma cada tarea hecha"), tr("Nota"), "", 0, 100),
    "nota_pendiente": (tr("Lo que resta cada tarea o cliente que se queda sin hacer"), tr("Nota"), "", 0, 100),
    "nota_ladron": (tr("Lo que suma parar a un ladrón"), tr("Nota"), "", 0, 100),
    "prob_queja_precio": (tr("Probabilidad de que el cliente note que le cobras de más, por ciento"), tr("Clientes"), "", 0, 100),
    "ladron_pista": (tr("Probabilidad de oír al ladrón en cada paso, por ciento"), tr("Clientes"), "", 0, 100),
    "ladron_parar": (tr("Probabilidad de parar al ladrón en la puerta, por ciento"), tr("Clientes"), "", 0, 100),
    "ladron_dano": (tr("Salud que pierdes si el ladrón te empuja"), tr("Clientes"), "", 0, 100),
    "ladron_policia": (tr("Probabilidad de que la policía le alcance, por ciento"), tr("Clientes"), "", 0, 100),
    "prestigio_ayuda": (tr("Prestigio por ayudar a una persona mayor"), tr("Clientes"), "", 0, 20),
    "prestigio_ladron": (tr("Prestigio por parar a un ladrón"), tr("Clientes"), "", 0, 20),
    "en_persona_pct": (tr("En tu local: extra sobre lo que da al día, por ciento, con la nota a cien"), tr("Tu local"),
                       tr("Lo que ganas llevándolo en persona, además de lo vendido. Con nota cincuenta, la mitad. Conviene que pase de lo que da con encargado."), 0, 1000),
    "margen_propio": (tr("En tu local: parte de lo vendido que es ganancia, por ciento"), tr("Tu local"), tr("El resto pagó el género."), 0, 100),
    "genero_tope": (tr("Género que cabe en cada sección de tu local"), tr("Tu local"), tr("Cada venta gasta una unidad de su sección."), 1, 100),
    "genero_coste": (tr("Lo que cuesta el género, por ciento de su precio de venta"), tr("Tu local"), "", 0, 100),
}
_FRA_DEP = {
    "billetes": (tr("Billetes con los que pagan los clientes"), tr("Frases"), tr("Uno por línea, en euros.")),
    "frases_inicio": (tr("Empieza la jornada"), tr("Frases"), "{lugar}"),
    "frases_siguiente": (tr("Entra un cliente, si el suyo no dice nada"), tr("Frases"), ""),
    "frases_sin_clientes": (tr("Ya no entra nadie más"), tr("Frases"), ""),
    "frases_mal_articulo": (tr("Le traes lo que no es"), tr("Frases"), ""),
    "frases_precio_bien": (tr("Le dices bien el precio"), tr("Frases de la caja"), ""),
    "frases_precio_alto": (tr("Le cobras de más y lo nota"), tr("Frases de la caja"), "{dices}, {total}"),
    "frases_precio_alto_cuela": (tr("Le cobras de más y no lo nota"), tr("Frases de la caja"), "{dices}, {sobra}"),
    "frases_precio_bajo": (tr("Le cobras de menos"), tr("Frases de la caja"), "{dices}, {total}, {falta}"),
    "frases_cambio_bien": (tr("Le das bien el cambio"), tr("Frases de la caja"), ""),
    "frases_cambio_mas": (tr("Le das cambio de más"), tr("Frases de la caja"), "{euros}"),
    "frases_cambio_menos": (tr("Le das cambio de menos y lo reclama"), tr("Frases de la caja"), "{euros}"),
    "frases_impaciente": (tr("El cliente se impacienta"), tr("Frases"), ""),
    "frases_se_va": (tr("Se cansa y se va"), tr("Frases"), ""),
    "frases_tarea_reponer": (tr("Hay que reponer"), tr("Frases de las tareas"), "{seccion}"),
    "frases_tarea_pedido": (tr("Ha llegado un pedido"), tr("Frases de las tareas"), ""),
    "frases_tarea_caduca": (tr("Hay que mirar lo que caduca"), tr("Frases de las tareas"), "{seccion}"),
    "frases_reponer": (tr("Repones"), tr("Frases de las tareas"), "{seccion}"),
    "frases_pedido_bien": (tr("Una caja del pedido, bien colocada"), tr("Frases de las tareas"), "{cosa}, {seccion}"),
    "frases_pedido_mal": (tr("Una caja en su sitio equivocado"), tr("Frases de las tareas"), "{cosa}, {seccion}"),
    "frases_caduca_bien": (tr("Retiras algo caducado"), tr("Frases de las tareas"), "{cosa}"),
    "frases_caduca_mal": (tr("Retiras algo que aún vale"), tr("Frases de las tareas"), "{cosa}"),
    "frases_caja_cuadra": (tr("La caja cuadra"), tr("Frases del final"), ""),
    "frases_caja_falta": (tr("Falta dinero en la caja"), tr("Frases del final"), "{euros}"),
    "frases_caja_sobra": (tr("Sobra dinero en la caja"), tr("Frases del final"), "{euros}"),
    "frases_fin": (tr("Fin de la jornada"), tr("Frases del final"), "{clientes}, {contentos}, {euros}, {hora}"),
    "frases_fin_propio": (tr("Fin del día en tu local"), tr("Frases del final"), "{clientes}, {contentos}, {euros}, {hora}"),
    "frases_nota_buena": (tr("Jornada buena"), tr("Frases del final"), ""),
    "frases_nota_mala": (tr("Jornada mala"), tr("Frases del final"), ""),
}
_NUM_TOM = {
    "tributo_pct": (tr("Tributo que paga el dueño, por ciento de lo que da el local"), tr("General"), "", 0, 100),
    "encargado_pct": (tr("Sueldo del encargado, por ciento de lo que da el local"), tr("Llevarlo"), "", 0, 100),
    "empleado_pct": (tr("Sueldo de cada empleado, por ciento"), tr("Llevarlo"), "", 0, 100),
    "empleado_rinde": (tr("Lo que sube el local con cada empleado, por ciento"), tr("Llevarlo"), "", 0, 500),
    "empleados_max": (tr("Empleados como mucho"), tr("Llevarlo"), "", 0, 20),
    "precios_bajos": (tr("Con precios bajos, lo que pierde, por ciento"), tr("Llevarlo"), "", 0, 100),
    "precios_altos": (tr("Con precios altos, lo que gana, por ciento"), tr("Llevarlo"), tr("En persona, también la probabilidad de que un cliente se queje de lo caro."), 0, 100),
    "horario_ampliado": (tr("Con horario ampliado, lo que gana, por ciento"), tr("Llevarlo"), "", 0, 500),
    "mejora_coste": (tr("Coste de cada mejora, por ciento del valor del local y por nivel"), tr("Llevarlo"), "", 0, 1000),
    "mejora_ingreso": (tr("Lo que sube cada nivel, por ciento"), tr("Llevarlo"), "", 0, 1000),
    "niveles": (tr("Nivel más alto"), tr("Llevarlo"), "", 1, 20),
    "abandono_dias": (tr("Días sin atenderlo tras los que se resiente"), tr("Llevarlo"), tr("Con encargado, nunca."), 1, 365),
    "abandono_pct": (tr("Lo que pierde abandonado, por ciento"), tr("Llevarlo"), "", 0, 100),
    "prestigio_fuerza": (tr("Prestigio que quita tomarlo por la fuerza"), tr("Tomarlo"), tr("Con el barrio o con amenazas."), 0, 100),
    "prestigio_chantaje": (tr("Prestigio que quita el chantaje"), tr("Tomarlo"), "", 0, 100),
    "prestigio_deuda": (tr("Prestigio que quita comprar sus deudas"), tr("Tomarlo"), "", 0, 100),
    "delito_amenaza": (tr("Puntos de búsqueda si la amenaza sale mal"), tr("Tomarlo"), "", 0, 20),
    "sospecha_fuerza": (tr("Interés de la policía por tomarlo a la fuerza"), tr("Tomarlo"), tr("Lo que sube el rumor de tu doble vida, con las consecuencias activadas."), 0, 100),
    "amenaza_base": (tr("Probabilidad de que la amenaza salga bien, por ciento"), tr("Tomarlo"), "", 0, 100),
    "amenaza_fama": (tr("Lo que suma la fama en la calle, con la fama a cien"), tr("Tomarlo"), "", 0, 100),
    "amenaza_arma": (tr("Lo que suma llevar un arma de fuego en la mano"), tr("Tomarlo"), "", 0, 100),
    "deuda_pct": (tr("Lo que cuestan sus deudas, por ciento del valor del local"), tr("Tomarlo"), "", 0, 1000),
    "chantaje_coste": (tr("Lo que cuesta averiguar algo del dueño, en euros"), tr("Tomarlo"), "", 0, 1000000),
    "chantaje_horas": (tr("Horas que lleva averiguarlo"), tr("Tomarlo"), "", 0, 48),
    "chantaje_prob": (tr("Probabilidad de encontrar algo, por ciento"), tr("Tomarlo"), "", 0, 100),
    "chantaje_ok": (tr("Probabilidad de que el chantaje funcione, por ciento"), tr("Tomarlo"), "", 0, 100),
    "rencor_fuerza": (tr("Rencor del dueño si le amenazas, de cero a cien"), tr("Consecuencias"), "", 0, 100),
    "rencor_chantaje": (tr("Rencor si le chantajeas"), tr("Consecuencias"), "", 0, 100),
    "rencor_deuda": (tr("Rencor si compras sus deudas"), tr("Consecuencias"), "", 0, 100),
    "rencor_conquista": (tr("Rencor si lo tomas con el barrio"), tr("Consecuencias"), "", 0, 100),
    "rencor_baja": (tr("Lo que se le pasa el rencor cada día"), tr("Consecuencias"), tr("El doble si le dejas seguir y te paga tributo."), 0, 100),
    "represalia_prob": (tr("Probabilidad de una represalia cada noche, por ciento, con el rencor a cien"), tr("Consecuencias"), "", 0, 100),
    "peso_policia": (tr("Cuánto pesa que vaya a la policía"), tr("Consecuencias"), tr("Solo si lo tomaste a la fuerza."), 0, 100),
    "peso_banda": (tr("Cuánto pesa que pida ayuda a otra banda"), tr("Consecuencias"), "", 0, 100),
    "peso_recuperar": (tr("Cuánto pesa que intente recuperarlo"), tr("Consecuencias"), "", 0, 100),
    "multa_pct": (tr("Multa de una denuncia o de Hacienda, por ciento del valor del local"), tr("Consecuencias"), "", 0, 100),
    "pierde_denuncia": (tr("Probabilidad de perderlo con una denuncia, por ciento"), tr("Consecuencias"), "", 0, 100),
    "banda_dias": (tr("Días para defenderlo de la banda"), tr("Consecuencias"), "", 0, 30),
    "recuperar_pct": (tr("Lo que ofrece por recuperarlo, por ciento del valor"), tr("Consecuencias"), "", 0, 1000),
    "recuperar_dias": (tr("Días para contestar a la oferta"), tr("Consecuencias"), "", 0, 30),
    "sabotaje_dias": (tr("Días que da menos tras un sabotaje"), tr("Consecuencias"), "", 0, 30),
    "sabotaje_pct": (tr("Lo que pierde esos días, por ciento"), tr("Consecuencias"), "", 0, 100),
    "blanqueo_tope": (tr("Lo que blanquea cada noche, por nivel del local"), tr("Tapadera y escondite"), "", 0, 1000000),
    "blanqueo_comision": (tr("Comisión del blanqueo, por ciento"), tr("Tapadera y escondite"), "", 0, 100),
    "tapadera_riesgo": (tr("Probabilidad de que Hacienda lo note cada noche, por ciento"), tr("Tapadera y escondite"), "", 0, 100),
    "escondite_prob": (tr("Probabilidad de que no te encuentren al esconderte, por ciento"), tr("Tapadera y escondite"), "", 0, 100),
    "escondite_estrella": (tr("Lo que baja por cada estrella de búsqueda pasada la segunda"), tr("Tapadera y escondite"), "", 0, 100),
    "escondite_horas": (tr("Horas que pasas escondido"), tr("Tapadera y escondite"), "", 0, 24),
    "alijo_tope": (tr("Mercancía que cabe escondida en un local"), tr("Tapadera y escondite"), "", 0, 10000),
    "redada_alijo": (tr("Probabilidad de que encuentren la mercancía si te denuncian, por ciento"), tr("Tapadera y escondite"), "", 0, 100),
}
_FRA_TOM = {
    "duenos": (tr("Nombres de los dueños"), tr("General"), tr("Uno por línea. A cada local le toca uno, siempre el mismo en cada partida.")),
    "sin_dueno": (tr("Locales que se quedan sin dueño"), tr("General"), tr("Uno por línea: el identificador del lugar, un igual y la misión tras la que se queda sin dueño. Por ejemplo, sl_bingo=s06. Sin misión, desde el principio.")),
    "frases_conquista": (tr("Lo tomas con el barrio"), tr("Frases de tomarlo"), "{dueno}, {local}"),
    "frases_amenaza_ok": (tr("La amenaza sale bien"), tr("Frases de tomarlo"), "{dueno}, {local}"),
    "frases_amenaza_mal": (tr("La amenaza sale mal"), tr("Frases de tomarlo"), "{dueno}, {local}"),
    "frases_deuda": (tr("Compras sus deudas"), tr("Frases de tomarlo"), "{dueno}, {local}"),
    "frases_investigar_ok": (tr("Encuentras algo del dueño"), tr("Frases de tomarlo"), "{dueno}"),
    "frases_investigar_nada": (tr("No encuentras nada"), tr("Frases de tomarlo"), "{dueno}"),
    "frases_chantaje_ok": (tr("El chantaje funciona"), tr("Frases de tomarlo"), "{dueno}, {local}"),
    "frases_chantaje_mal": (tr("El chantaje no funciona"), tr("Frases de tomarlo"), "{dueno}"),
    "frases_sin_dueno": (tr("Te quedas uno sin dueño"), tr("Frases de tomarlo"), "{local}"),
    "frases_tributo": (tr("Eliges cobrar tributo"), tr("Frases de tomarlo"), "{dueno}, {local}, {euros}"),
    "frases_propio": (tr("Eliges llevarlo tú"), tr("Frases de tomarlo"), "{dueno}, {local}, {euros}"),
    "frases_noche": (tr("Lo que dan cada noche"), tr("Frases de tomarlo"), "{euros}"),
    "frases_denuncia": (tr("El dueño te denuncia"), tr("Frases de las consecuencias"), "{dueno}, {local}, {euros}"),
    "frases_denuncia_pierdes": (tr("Un juez te lo quita"), tr("Frases de las consecuencias"), "{dueno}, {local}"),
    "frases_banda": (tr("Pide ayuda a una banda"), tr("Frases de las consecuencias"), "{dueno}, {local}, {banda}"),
    "frases_banda_pierdes": (tr("No lo defiendes y lo pierdes"), tr("Frases de las consecuencias"), "{dueno}, {local}, {banda}"),
    "frases_defendido": (tr("Lo defiendes"), tr("Frases de las consecuencias"), "{dueno}, {local}, {banda}"),
    "frases_recuperar": (tr("Te ofrece comprártelo"), tr("Frases de las consecuencias"), "{dueno}, {local}, {euros}, {dias}"),
    "frases_sabotaje": (tr("Te lo sabotea"), tr("Frases de las consecuencias"), "{dueno}, {local}"),
    "frases_barrio_perdido": (tr("Pierdes el barrio y el local"), tr("Frases de las consecuencias"), "{dueno}, {local}"),
    "frases_escondite_ok": (tr("Te escondes y no te encuentran"), tr("Frases de la tapadera"), "{local}"),
    "frases_escondite_mal": (tr("Te escondes y te encuentran"), tr("Frases de la tapadera"), "{local}"),
    "frases_redada": (tr("Encuentran tu mercancía"), tr("Frases de la tapadera"), "{dueno}, {local}"),
    "frases_tapadera": (tr("El local blanquea"), tr("Frases de la tapadera"), "{local}, {euros}"),
    "frases_tapadera_pillada": (tr("Hacienda lo nota"), tr("Frases de la tapadera"), "{local}, {euros}"),
    "frases_comprado": (tr("Compras un local que habías tomado"), tr("Frases de las consecuencias"), "{dueno}, {local}"),
}
_NUM_CON = {
    "compra_pct": (tr("Lo que cuesta un coche para la exposición, por ciento de su precio"), tr("General"), "", 0, 200),
    "exposicion_max": (tr("Coches que caben en la exposición"), tr("General"), "", 1, 50),
    "clientes_min": (tr("Clientes de un día, como poco"), tr("General"), "", 1, 20),
    "clientes_max": (tr("Y como mucho"), tr("General"), "", 1, 20),
    "horas": (tr("Horas que dura el día en la exposición"), tr("General"), "", 1, 16),
    "margen_bajo": (tr("Margen bajo, por ciento sobre el precio"), tr("Vender"), "", 0, 200),
    "margen_normal": (tr("Margen normal"), tr("Vender"), "", 0, 200),
    "margen_alto": (tr("Margen alto"), tr("Vender"), "", 0, 200),
    "presupuesto_holgura": (tr("Lo que un cliente se pasa de su presupuesto, por ciento"), tr("Vender"), "", 0, 100),
    "regateo_baja": (tr("Lo que sube su oferta cuando le pides más, en décimas de la diferencia"), tr("Vender"), "", 0, 10),
    "contraoferta_prob": (tr("Probabilidad de que acepte lo que le pides, por ciento"), tr("Vender"), tr("Menos cuanto más regatea."), 0, 100),
    "prueba_bono": (tr("Lo que regatea menos tras una prueba, por ciento"), tr("Pruebas y robados"), "", 0, 100),
    "prueba_riesgo": (tr("Probabilidad de un golpe en la prueba, por ciento"), tr("Pruebas y robados"), "", 0, 100),
    "prueba_dano": (tr("Lo que pierde de valor con el golpe, por ciento"), tr("Pruebas y robados"), "", 0, 100),
    "robado_venta_pct": (tr("Lo que se paga por uno robado, por ciento de su precio"), tr("Pruebas y robados"), "", 1, 100),
    "radio_robado": (tr("Metros desde la puerta a los que vale el coche robado que traes"), tr("Pruebas y robados"),
                     tr("El que hayas robado y aparcado así de cerca se puede meter en la exposición; si está más lejos, el juego dice a cuántos metros."), 5, 200),
    "robado_riesgo": (tr("Probabilidad de que descubran que era robado, por ciento"), tr("Pruebas y robados"), "", 0, 100),
    "robado_delito": (tr("Puntos de búsqueda si lo descubren"), tr("Pruebas y robados"), "", 0, 20),
}
_FRA_CON = {
    "frases_inicio": (tr("Abres la exposición"), tr("Frases"), "{lugar}"),
    "frases_sin_coches": (tr("No hay coches que vender"), tr("Frases"), ""),
    "frases_mira": (tr("El cliente mira un coche"), tr("Frases"), "{cliente}, {coche}"),
    "frases_caro": (tr("Se le va de presupuesto"), tr("Frases"), "{cliente}"),
    "frases_oferta": (tr("Te hace una oferta"), tr("Frases"), "{euros}"),
    "frases_acepta": (tr("Acepta"), tr("Frases"), ""),
    "frases_rechaza": (tr("Se va sin comprar"), tr("Frases"), ""),
    "frases_prueba_bien": (tr("La prueba va bien"), tr("Frases"), "{coche}"),
    "frases_prueba_mal": (tr("Golpe en la prueba"), tr("Frases"), "{coche}"),
    "frases_venta": (tr("Venta cerrada"), tr("Frases"), "{coche}, {euros}"),
    "frases_robado_pillado": (tr("Descubren que era robado"), tr("Frases"), "{coche}"),
    "frases_fin": (tr("Cierras la exposición"), tr("Frases"), "{lugar}, {ventas}, {euros}, {hora}"),
}


def _campos_ajuste(aj, numeros, frases):
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, grupo, ayuda, minimo, maximo = numeros[k]
        entero = float(minimo).is_integer() and float(maximo).is_integer() and float(serie).is_integer()
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo,
                        defecto=int(serie) if float(serie).is_integer() else serie, **({} if grupo == tr("General") else {"grupo": grupo})))
    for k in aj._l:
        e, grupo, huecos = frases[k]
        ayuda = huecos if huecos and not huecos.startswith("{") else (tr("Una por línea; se dice una al azar. ") + (tr("Huecos: ") + huecos + "." if huecos else "")).strip()
        campos.append(c(k, e, "textos", ayuda, grupo=grupo))
    return campos


_CLASES = [("normal", tr("Normal")), ("prisa", tr("Con prisa: espera menos")), ("charlatan", tr("Charlatán: le escuchas o le cortas")),
           ("maleducado", tr("Maleducado: le contestas con calma o no")), ("descuento", tr("Pide descuento")),
           ("ladron", tr("Ladrón: se guarda algo; le paras o llamas a la policía")), ("mayor", tr("Persona mayor que necesita ayuda"))]

ESQUEMAS = {
    "ajuste_dependiente": {"titulo": tr("Trabajar detrás del mostrador: números y frases"),
                           "resumen": lambda d: tr('De {a} a {b} clientes; {c} euros por cliente contento').format(a=d.get("clientes_min", 4), b=d.get("clientes_max", 6), c=d.get("extra_contento", 5)),
                           "campos": _campos_ajuste(AJD, _NUM_DEP, _FRA_DEP)},
    "cliente_tienda": {"titulo": tr("Cliente del mostrador"), "resumen": lambda d: f"{d.get('nombre', '?')} ({d.get('clase', 'normal')})", "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Cómo se le nombra: «Un cliente de siempre».")),
        c("clase", tr("Clase de cliente"), "opcion", tr("Cómo se comporta en el mostrador."), ops=_CLASES, req=True, defecto="normal"),
        c("peso", tr("Cuánto sale"), "decimal", tr("Se sortea con estos pesos entre los clientes del mostrador."), minimo=0, maximo=1000, defecto=10),
        c("paciencia", tr("Pasos que espera"), "entero", tr("Vacío, los de los números de la jornada."), minimo=2, maximo=100),
        c("articulos_max", tr("Cosas que pide, como mucho"), "entero", minimo=1, maximo=10),
        c("entra", tr("Cómo entra"), "textos", tr("Una por línea; se dice una al azar.")),
        c("pide", tr("Cómo pide"), "textos", tr("Una por línea. Hueco: {cosas}, lo que quiere.")),
        c("contento", tr("Lo que dice si se va contento"), "textos"),
        c("enfado", tr("Lo que dice si se va enfadado"), "textos"),
        c("extra", tr("Frases de su clase"), "textos", tr("Lo que cuenta el charlatán, los insultos del maleducado, cómo pide descuento, cómo se oye al ladrón (hueco {seccion}) o cómo le ayudas a la persona mayor."))]},
    "mostrador": {"titulo": tr("Mostrador: dónde se trabaja detrás"), "resumen": lambda d: f"{d.get('nombre', '?')}" + (tr(", para trabajar de empleado") if d.get("empleo") else ""), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre del puesto"), req=True, ayuda=tr("En minúscula: dependiente de supermercado.")),
        c("empleo", tr("Se puede trabajar de empleado"), "si_no", tr("Con no, solo se usa para llevar en persona tu propio local.")),
        c("jornada", tr("Jornada a la que cuenta"), ayuda=tr("El identificador de una jornada de trabajo, para el contrato fijo: dependiente.")),
        c("sueldo", tr("Sueldo de la jornada"), "entero", minimo=0, maximo=100000, defecto=85),
        c("tareas", tr("Tareas entre clientes"), "textos", tr("Una por línea: reponer, pedido o caduca. Sin ninguna, las tres.")),
        c("tipos_tienda", tr("Tiendas de comida que lo tienen"), "refs", tr("En ellas se trabaja con sus pasillos de verdad."), ref="tipo_tienda"),
        c("tipos_lugar", tr("Tipos de lugar que lo tienen"), "textos", tr("Uno por línea: tienda, ropa, bar, taberna, club, taller...")),
        c("lugares", tr("Lugares que lo tienen"), "refs", ref="lugar"),
        c("sitio", tr("Cómo se llama el mostrador"), ayuda=tr("Vacío: el mostrador. En un bar, la barra.")),
        c("pide_pista", tr("Los clientes dicen lo que les pasa, no lo que quieren"), "si_no", tr("Como en un taller: cuentan la avería y tú sabes qué arreglo hace falta.")),
        c("clientes", tr("Clientes que vienen"), "textos", tr("Uno por línea: clases o identificadores. Vacío, todos.")),
        c("secciones", tr("Secciones propias"), "lista", tr("Sin ninguna, las de la tienda de comida."), sub="seccion_mostrador"),
        c("genero_coste", tr("Lo que cuesta el género al por mayor, por ciento"), "entero", tr("Lo que le cuesta al dueño el género que encarga, por ciento de su precio de venta: con 45, lo que se vende a 10 se compra a 4,50, y el resto es el margen. 0: el general de Trabajar detrás del mostrador (45)."), minimo=0, maximo=100, defecto=0)]},
    "seccion_mostrador": {"titulo": tr("Sección"), "resumen": lambda d: f"{d.get('nombre', '?')}: {len(d.get('articulos') or [])}", "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True, ayuda=tr("Como se dice: las camisetas.")),
        c("desc", tr("Cómo es"), "largo"), c("articulos", tr("Lo que hay"), "lista", sub="articulo_mostrador", req=True),
        c("genero_coste", tr("Lo que cuesta el género al por mayor, por ciento"), "entero", tr("Solo en esta sección. 0: el del mostrador."), minimo=0, maximo=100, defecto=0)]},
    "articulo_mostrador": {"titulo": tr("Artículo"), "resumen": lambda d: f"{d.get('nombre', '?')}: {d.get('precio', '?')}", "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True),
        c("precio", tr("Precio"), "entero", req=True, minimo=1, maximo=1000000, defecto=5),
        c("pista", tr("Lo que dice el cliente que lo necesita"), ayuda=tr("En un mostrador de averías: «le chirría al frenar».") ),
        c("coste", tr("Lo que le cuesta al dueño, al por mayor"), "entero", tr("El precio de compra de cada unidad: el margen es el precio menos esto. 0: el por ciento de la sección o del mostrador."),
          minimo=0, maximo=1000000, defecto=0)]},
    "local_propio": {"titulo": tr("Clase de local que se puede tomar y llevar"), "resumen": lambda d: f"{d.get('nombre', '?')}: {d.get('ingresos', '?')}", "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True, ayuda=tr("En minúscula: tienda de ropa.")),
        c("tipos_lugar", tr("Tipos de lugar"), "textos", tr("Uno por línea: tienda, ropa, bar, taberna, club, taller, concesionario...")),
        c("lugares", tr("Lugares sueltos"), "refs", tr("Por ejemplo, un negocio en venta que es un bar."), ref="lugar"),
        c("excepto", tr("Lugares que no"), "refs", tr("Lugares de esos tipos que no se pueden tomar."), ref="lugar"),
        c("mostrador", tr("Mostrador con el que se lleva en persona"), "ref", tr("Vacío, el de la tienda de comida."), ref="mostrador"),
        c("concesionario", tr("Se lleva como un concesionario"), "si_no", tr("Con sí, en persona se venden coches de la exposición.")),
        c("ingresos", tr("Lo que da al día"), "entero", tr("Si el lugar no tiene los suyos."), minimo=0, maximo=10000000, defecto=250),
        c("precio", tr("Lo que vale"), "entero", tr("Si el lugar no tiene precio. Para las deudas, las mejoras y las multas."), minimo=1, maximo=100000000, defecto=12000)]},
    "ajuste_tomar": {"titulo": tr("Tomar locales: reglas, consecuencias y frases"),
                     "resumen": lambda d: tr('Tributo del {a} por ciento; encargado del {b}').format(a=d.get("tributo_pct", 35), b=d.get("encargado_pct", 22)),
                     "campos": _campos_ajuste(AJT, _NUM_TOM, _FRA_TOM)},
    "ajuste_concesionario": {"titulo": tr("Tu concesionario: números y frases"),
                             "resumen": lambda d: tr('Exposición de {a} coches; margen normal del {b} por ciento').format(a=d.get("exposicion_max", 6), b=d.get("margen_normal", 15)),
                             "campos": _campos_ajuste(AJC, _NUM_CON, _FRA_CON)},
    "comprador_coche": {"titulo": tr("Comprador de coches"), "resumen": lambda d: f"{d.get('nombre', '?')}: {d.get('presupuesto_min', '?')}-{d.get('presupuesto_max', '?')}", "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True),
        c("peso", tr("Cuánto sale"), "decimal", minimo=0, maximo=1000, defecto=10),
        c("presupuesto_min", tr("Presupuesto, como poco"), "entero", minimo=0, maximo=100000000, defecto=8000),
        c("presupuesto_max", tr("Y como mucho"), "entero", minimo=0, maximo=100000000, defecto=40000),
        c("regatea", tr("Cuánto regatea, de cero a cien"), "entero", minimo=0, maximo=100, defecto=50),
        c("prueba", tr("Probabilidad de que quiera probarlo, por ciento"), "entero", minimo=0, maximo=100, defecto=50),
        c("entra", tr("Cómo entra"), "textos", tr("Una por línea; se dice una al azar."))]},
}
SECCIONES = [
    ("dependiente", tr("Trabajar detrás del mostrador: números y frases"), "ajuste_dependiente"), ("clientes_tienda", tr("Clientes del mostrador"), "cliente_tienda"),
    ("mostradores", tr("Mostradores y sus secciones"), "mostrador"), ("locales_propios", tr("Locales que se pueden tomar y llevar"), "local_propio"),
    ("tomar_locales", tr("Tomar locales: reglas, consecuencias y frases"), "ajuste_tomar"), ("concesionario_propio", tr("Tu concesionario: números y frases"), "ajuste_concesionario"),
    ("compradores_coches", tr("Compradores de tu concesionario"), "comprador_coche"),
]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next(k for k, x in enumerate(secciones) if x[0] == "cocina") + 1
    secciones[pos:pos] = SECCIONES
