"""Esquema del editor para los estilos de juego (data/datos/estilos.json; juego/estilos.py y juego/estilos_menus.py): los
números y las frases de las consecuencias de cada estilo, y cada estilo de cada camino (tu banda, la vida honrada y la
policía) con sus textos y sus efectos."""
from juego.i18n import tr
from juego import banda_encargos, estilos


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_PCT = tr("Por ciento, de 0 a 100.")
_DIAS = tr("En días del juego.")

# clave: (etiqueta, ayuda, mínimo, máximo)
_NUM = {
    "suaves_pct": (tr("Con efectos suaves, lo que queda de cada efecto"), _PCT, 0, 100),
    "marcados_pct": (tr("Con efectos marcados, lo que se nota cada efecto"), tr("Por ciento, de 100 a 300."), 100, 300),
    "cambio_dias": (tr("Días hasta poder volver a cambiar de estilo"), _DIAS, 0, 365),
    "banda_cambio_euros": (tr("Lo que cuesta cambiar el estilo de la banda"), tr("En euros."), 0, 1000000),
    "banda_cambio_lealtad": (tr("Lealtad que pierden los tuyos al cambiar el estilo de la banda"), "", 0, 100),
    "policia_rango": (tr("Rango para elegir especialidad en la policía, si el estilo no dice otro"), tr("0 es agente en prácticas."), 0, 5),
    "codigo_pct_max": (tr("Con código: lo más que se puede cobrar de protección sin romperlo"), tr("Por ciento del precio normal: 45 son los contratos voluntarios."), 0, 300),
    "codigo_paciencia": (tr("Con código: días sin un trabajo grande contra otra banda antes de que se impacienten"), _DIAS, 1, 60),
    "codigo_impaciencia": (tr("Con código: lealtad que pierden cada noche de impaciencia"), "", 0, 100),
    "codigo_roto_lealtad": (tr("Con código roto: lealtad que pierden los tuyos"), "", 0, 100),
    "codigo_roto_barrio": (tr("Con código roto: lealtad que pierde cada barrio tuyo"), "", 0, 100),
    "codigo_roto_dias": (tr("Con código roto: días sin la protección del barrio"), _DIAS, 0, 60),
    "codigo_roto_fama": (tr("Con código roto: fama que pierdes"), "", 0, 100),
    "hartazgo_max": (tr("Control territorial: hartazgo con el que los comerciantes estallan"), "", 1, 100),
    "hartazgo_caro": (tr("Control territorial: por ciento de más en el precio por cada punto de hartazgo"), tr("Por encima del precio normal."), 1, 300),
    "hartazgo_sin_cargo": (tr("Control territorial: hartazgo cada noche en un barrio sin nadie a cargo"), "", 0, 100),
    "hartazgo_baja": (tr("Control territorial: hartazgo que se pasa cada noche con alguien a cargo y un precio razonable"), "", 0, 100),
    "cargo_lealtad": (tr("Control territorial: lealtad del barrio cada noche con alguien a cargo"), "", 0, 100),
    "hartazgo_busqueda": (tr("Control territorial: búsqueda si un comerciante habla con la policía"), tr("En niveles; cero, ninguna."), 0, 5),
    "perdido_lealtad": (tr("Contrabando: lealtad que pierden los tuyos con un cargamento perdido"), "", 0, 100),
    "red_precio": (tr("Contrabando: lo que cuesta la red"), tr("En euros."), 0, 1000000), "red_dias": (tr("Contrabando: días que dura la red pagada"), _DIAS, 1, 365),
    "red_reten_pct": (tr("Contrabando: lo que quedan los retenes con la red pagada"), _PCT, 0, 100),
    "delata_pct": (tr("Contrabando: probabilidad cada noche de que un contacto hable"), _PCT, 0, 100),
    "delata_red_pct": (tr("Contrabando: lo que queda esa probabilidad con la red pagada"), _PCT, 0, 100),
    "delata_cajas_pct": (tr("Contrabando: cajas del almacén que se lleva la policía si hablan"), _PCT, 0, 100),
    "escondite_dia": (tr("Golpe y fuga: lo que cuesta el escondite cada noche"), tr("En euros."), 0, 100000),
    "escondite_lealtad": (tr("Golpe y fuga: lealtad que pierden sin escondite"), "", 0, 100),
    "fallo_lealtad": (tr("Golpe y fuga: lealtad de más que pierden con un golpe fallido"), "", 0, 100),
    "desarma_pct": (tr("Golpe y fuga: probabilidad de que la banda se desarme tras un golpe fallido"), _PCT, 0, 100),
    "desarma_max": (tr("Golpe y fuga: cuántos se van como mucho"), "", 1, 20),
    "amano_pct": (tr("Empresario: probabilidad cada noche de que te ofrezcan amañar el concurso abierto"), _PCT, 0, 100),
    "amano_precio_pct": (tr("Empresario: lo que cuesta amañarlo"), tr("Por ciento del valor del concurso."), 0, 100),
    "amano_puntos": (tr("Empresario: puntos de más del concurso amañado"), "", 0, 200),
    "luz_pct": (tr("Probabilidad cada noche de que un soborno salga a la luz"), _PCT, 0, 100),
    "luz_dias": (tr("Días que un soborno puede salir a la luz"), _DIAS, 1, 365),
    "luz_empresa_prestigio": (tr("Prestigio que pierdes si sale el concurso amañado"), "", 0, 100),
    "luz_periodista_prestigio": (tr("Prestigio que pierdes si sale el dinero de un corrupto"), "", 0, 100),
    "luz_juicio_prestigio": (tr("Prestigio que pierdes si sale el juicio perdido a propósito"), "", 0, 100),
    "inhabilitado_dias": (tr("Días sin poder trabajar en la sala tras un soborno que sale a la luz"), _DIAS, 0, 365),
    "rechazo_prestigio": (tr("Prestigio por rechazar un soborno"), "", 0, 100),
    "comunidad_dias": (tr("Comunitario: días sin ayudar antes de que la comunidad se enfríe"), _DIAS, 1, 60),
    "comunidad_enfria": (tr("Comunitario: confianza que se pierde cada noche sin ayudar"), "", 0, 100),
    "comunidad_ayuda": (tr("Comunitario: confianza que ganas cada vez que ayudas"), "", 0, 100),
    "comunidad_minimo": (tr("Comunitario: por debajo de esta confianza, la comunidad deja de contar contigo"), "", 0, 100),
    "comunidad_esconde": (tr("Comunitario: confianza para que te escondan de la policía"), "", 0, 100),
    "esconde_pct": (tr("Comunitario: probabilidad de que te escondan, cada rato que te buscan"), _PCT, 0, 100),
    "esconde_cada": (tr("Comunitario: minutos del juego entre una ocasión y otra de esconderte"), "", 1, 1440),
    "peticion_pct": (tr("Comunitario: probabilidad cada noche de que dos te pidan ayuda"), _PCT, 0, 100),
    "peticion_horas": (tr("Comunitario: horas que pasan ayudando"), "", 0, 24), "peticion_prestigio": (tr("Comunitario: prestigio por ayudar"), "", 0, 100),
    "amenaza_pct": (tr("Periodismo: probabilidad de una amenaza tras cada portada"), _PCT, 0, 100),
    "amenaza_animo": (tr("Periodismo: ánimo que quita una amenaza"), "", 0, 100),
    "soborno_prensa_pct": (tr("Periodismo: probabilidad de que intenten comprarte tras una portada"), _PCT, 0, 100),
    "soborno_prensa_euros": (tr("Periodismo: lo que te ofrecen"), tr("En euros."), 0, 1000000),
    "soborno_prensa_rep": (tr("Periodismo: reputación que recupera el corrupto si aceptas"), "", 0, 100),
    "soborno_juicio_pct": (tr("La ley: probabilidad de un sobre antes de una vista"), _PCT, 0, 100),
    "soborno_juicio_euros": (tr("La ley: lo que trae el sobre"), tr("En euros."), 0, 1000000),
    "merito_vivo": (tr("Patrulla: méritos por cada detenido vivo"), tr("Un aviso resuelto vale uno."), 0, 10),
    "denuncia_merito": (tr("Méritos que se pierden con una denuncia que prospera o al perder el mando"), "", 0, 20),
    "denuncia_ciudadania": (tr("Patrulla: aprecio que pierdes con una denuncia que prospera"), "", 0, 100),
    "revisar_horas": (tr("Investigación: horas que pasan revisando informes y audios"), "", 0, 24),
    "revisar_prueba_pct": (tr("Investigación: probabilidad de encontrar algo contra un corrupto"), _PCT, 0, 100),
    "revisar_intel": (tr("Investigación: información que sacas de una banda en las escuchas"), "", 0, 100),
    "revisar_merito": (tr("Investigación: méritos por cada revisión"), "", 0, 10),
    "trabas_pct": (tr("Investigación: probabilidad de trabas al tocar a alguien con poder"), _PCT, 0, 100),
    "trabas_dias": (tr("Investigación: días que duran las trabas"), _DIAS, 0, 60),
    "trabas_animo": (tr("Investigación: ánimo que quitan las trabas"), "", 0, 100),
    "poderoso_rep": (tr("Investigación: reputación desde la que un corrupto es alguien con poder"), "", 0, 1000),
    "topo_sospecha": (tr("Investigación: sospecha de más sobre tu propio infiltrado en cada revisión"), "", 0, 100),
    "jefe_refuerzos": (tr("Jefe: barrios que se pueden reforzar a la vez"), "", 1, 50),
    "jefe_patrullas": (tr("Jefe: patrullas de más en un barrio reforzado"), "", 0, 10),
    "jefe_robo_pct": (tr("Jefe: lo que quedan los robos de coches en un barrio reforzado"), _PCT, 0, 100),
    "jefe_sube": (tr("Jefe: delincuencia que sube cada noche en un barrio sin refuerzo"), tr("Se cuenta la mitad."), 0, 100),
    "jefe_sube_banda": (tr("Jefe: delincuencia de más si manda una banda"), "", 0, 100),
    "jefe_baja": (tr("Jefe: delincuencia que baja cada noche en un barrio reforzado"), "", 0, 100),
    "jefe_inicial": (tr("Jefe: delincuencia de cada barrio al empezar"), "", 0, 100),
    "jefe_umbral": (tr("Jefe: delincuencia media desde la que presionan los superiores"), "", 0, 100),
    "jefe_presion_dias": (tr("Jefe: noches seguidas de presión hasta perder el mando"), "", 1, 60),
    "jefe_paga": (tr("Jefe: complemento de mando cada noche"), tr("En euros."), 0, 100000),
    "jefe_presion_banda": (tr("Jefe: presión sobre la banda de un barrio reforzado, cada noche"), "", 0, 100),
    "jefe_tranquilo": (tr("Jefe: delincuencia por debajo de la cual reforzar es malgastar agentes"), "", 0, 100),
    "fuente_dias": (tr("Policía comunitario: días sin pasar por tu barrio antes de perder la fuente"), _DIAS, 1, 60),
    "fuente_robo_pct": (tr("Policía comunitario: lo que quedan los robos de coches en tu barrio"), _PCT, 0, 100),
}
_FRASES = {
    "nombre_banda": tr("Cómo se dice el camino de tu banda"), "nombre_honrada": tr("Cómo se dice el camino de la vida honrada"),
    "nombre_policia": tr("Cómo se dice el camino de la policía"), "frases_elegir": tr("Al elegir un estilo"), "frases_cambiar_banda": tr("Al cambiar el de la banda"),
    "frases_dejar": tr("Al dejar un estilo"), "frases_espera": tr("Si aún no se puede cambiar"), "frases_aviso_banda": tr("El aviso de que tu banda puede tener estilo"),
    "frases_impaciencia": tr("Con código: la banda se impacienta"), "frases_rival_hecho": tr("Con código: un trabajo grande contra otra banda"),
    "frases_codigo_roto": tr("Con código: se rompe"), "motivo_civil": tr("Por qué se rompe: atacar a civiles"), "motivo_cobro": tr("Por qué se rompe: cobrar a los puestos pequeños"),
    "frases_codigo_vuelve": tr("Con código: el barrio vuelve a fiarse"), "frases_hartazgo_cierra": tr("Comerciantes hartos: uno cierra"),
    "frases_hartazgo_policia": tr("Comerciantes hartos: hablan con la policía"), "frases_hartazgo_prensa": tr("Comerciantes hartos: lo cuentan en la prensa"),
    "frases_hartazgo_periodista": tr("Comerciantes hartos: la denuncia llega a tu mesa de periodista"),
    "frases_cargamento_perdido": tr("Contrabando: un cargamento perdido"), "frases_red_pagada": tr("Contrabando: al pagar la red"),
    "frases_delata": tr("Contrabando: un contacto habla"),
    "frases_sin_escondite": tr("Golpe y fuga: sin escondite"), "frases_escondite_enfria": tr("Golpe y fuga: el escondite enfría la búsqueda"),
    "frases_desarma": tr("Golpe y fuga: la banda se desarma"), "frases_amano_oferta": tr("Empresario: te ofrecen amañar un concurso"),
    "frases_amano_si": tr("Empresario: pagas"), "frases_amano_no": tr("Empresario: cuelgas"), "frases_luz_empresa": tr("Empresario: sale a la luz"),
    "frases_peticion": tr("Comunitario: dos te piden ayuda"), "peticiones": tr("Comunitario: quién te puede pedir ayuda"),
    "frases_ayudas": tr("Comunitario: ayudas a alguien"), "frases_sin_ayuda": tr("Comunitario: alguien se queda sin ayuda"),
    "frases_comunidad_fria": tr("Comunitario: la comunidad se enfría"), "frases_comunidad_vuelve": tr("Comunitario: la comunidad vuelve a contar contigo"),
    "frases_comunidad_esconde": tr("Comunitario: te esconden de la policía"), "frases_amenaza": tr("Periodismo: una amenaza"),
    "frases_soborno_prensa": tr("Periodismo: te quieren comprar"), "frases_soborno_prensa_si": tr("Periodismo: aceptas"),
    "frases_soborno_prensa_no": tr("Periodismo: dices que no"), "frases_luz_periodista": tr("Periodismo: sale a la luz"),
    "frases_soborno_juicio": tr("La ley: el sobre antes de la vista"), "frases_soborno_juicio_si": tr("La ley: te lo guardas"),
    "frases_soborno_juicio_no": tr("La ley: lo devuelves"), "frases_luz_juicio": tr("La ley: sale a la luz"), "frases_inhabilitado": tr("La ley: estás inhabilitado"),
    "frases_denuncia_patrulla": tr("Patrulla: una denuncia que prospera"), "frases_revisar_prueba": tr("Investigación: algo contra un corrupto"),
    "frases_revisar_intel": tr("Investigación: algo de una banda"), "frases_revisar_nada": tr("Investigación: nada"),
    "frases_revisar_hoy": tr("Investigación: ya has revisado hoy"), "frases_trabas": tr("Investigación: trabas desde dentro"),
    "frases_topo_cerca": tr("Investigación: la voz de tu propio infiltrado"), "frases_refuerzo": tr("Jefe: mandas refuerzos"),
    "frases_quitar_refuerzo": tr("Jefe: retiras refuerzos"), "frases_refuerzos_max": tr("Jefe: no hay más agentes"),
    "frases_paga_mando": tr("Jefe: el complemento de mando"), "frases_presion": tr("Jefe: los superiores presionan"),
    "frases_desmotiva": tr("Jefe: la plantilla protesta"), "frases_mando_quitado": tr("Jefe: te quitan el mando"),
    "frases_fuente_perdida": tr("Policía comunitario: pierdes la fuente"), "frases_fuente_vuelve": tr("Policía comunitario: la recuperas"),
}
_HUECOS = {"frases_elegir": "{camino}, {nombre}, {ventajas}", "frases_cambiar_banda": "{nombre}, {euros}", "frases_dejar": "{camino}", "frases_espera": "{dia}",
           "frases_codigo_roto": "{motivo}", "motivo_cobro": "{barrio}", "frases_hartazgo_cierra": "{barrio}", "frases_hartazgo_policia": "{barrio}",
           "frases_hartazgo_prensa": "{barrio}", "frases_hartazgo_periodista": "{barrio}", "frases_red_pagada": "{dia}", "frases_delata": "{n}",
           "frases_desarma": "{lista}", "frases_amano_oferta": "{concurso}, {euros}", "frases_amano_si": "{euros}, {concurso}",
           "frases_peticion": "{a}, {b}", "frases_ayudas": "{quien}", "frases_sin_ayuda": "{quien}", "frases_amenaza": "{nombre}",
           "frases_soborno_prensa": "{nombre}, {euros}", "frases_soborno_prensa_si": "{nombre}", "frases_soborno_prensa_no": "{nombre}",
           "frases_luz_periodista": "{nombre}", "frases_soborno_juicio": "{euros}", "frases_luz_juicio": "{dia}", "frases_inhabilitado": "{dia}",
           "frases_revisar_prueba": "{nombre}", "frases_revisar_intel": "{banda}", "frases_refuerzo": "{barrio}", "frases_quitar_refuerzo": "{barrio}",
           "frases_paga_mando": "{euros}", "frases_fuente_perdida": "{barrio}", "frases_fuente_vuelve": "{barrio}"}


def _campos():
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in estilos.AJ._n.items():
        e, ayuda, minimo, maximo = _NUM[k]
        entero = float(serie).is_integer() and float(minimo).is_integer() and float(maximo).is_integer() and k not in ("merito_vivo", "revisar_merito")
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=tr("Números"),
                        defecto=int(serie) if entero else serie))
    for k in estilos.AJ._l:
        huecos = _HUECOS.get(k, "")
        campos.append(c(k, _FRASES[k], "textos", tr("Una por línea; se dice una al azar. ") + ((tr("Huecos: ") + huecos + ". ") if huecos else "")
                        + tr("[o|a] cambia con tu protagonista."), grupo=tr("Frases")))
    return campos


def _claves():
    ops = [(k, v[0]) for k, v in estilos.CLAVES.items()]
    ops += [("encargo_" + e["id"], tr("lo que traen los encargos de tu banda de {encargo}").format(encargo=e["nombre"])) for e in banda_encargos._ENCARGOS_SERIE]
    return ops


ESQUEMAS = {
    "ajuste_estilos": {"titulo": tr("Estilos de juego: números y frases"), "campos": _campos()},
    "efecto_estilo": {"titulo": tr("Efecto de un estilo"), "resumen": lambda d: f"{d.get('clave', '?')}: {d.get('valor', '?')}", "campos": [
        c("clave", tr("Qué cambia"), "opcion", req=True, ops=_claves(), defecto="negocios"),
        c("valor", tr("Cuánto"), "decimal", tr("Lo que multiplica (1 es igual, 1,3 es un 30 por ciento más, 0,8 un 20 por ciento menos), o lo que suma en las que van en puntos o en niveles."),
          minimo=-100, maximo=100, defecto=1.0),
        c("ventaja", tr("Es una ventaja"), "si_no", tr("Sí: se pierde mientras el estilo está castigado (el código roto, la comunidad que te da la espalda, el barrio descuidado). No: es un coste, y se queda."),
          defecto=True),
        c("frase", tr("Lo que se dice cuando se nota"), "largo", tr("Opcional. [o|a] cambia con tu protagonista."))]},
    "estilo_juego": {"titulo": tr("Estilo de juego"), "resumen": lambda d: f"{d.get('camino', '?')}: {d.get('nombre', d.get('id', '?'))}", "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Los de serie: codigo, control, contrabando y golpe (banda); empresario, comunitario, investigador y legal "
                                                       "(vida honrada); patrulla, investigacion, jefe y proximidad (policía). Lo propio de cada uno va por su identificador.")),
        c("camino", tr("Camino"), "opcion", ops=[("banda", tr("Tu banda")), ("honrada", tr("La vida honrada")), ("policia", tr("La policía"))], req=True, defecto="banda"),
        c("nombre", tr("Nombre"), req=True), c("nombre_f", tr("Nombre con una protagonista"), ayuda=tr("Vacío: el mismo.")),
        c("desc", tr("Qué es"), "largo"), c("ventajas", tr("Qué te da"), "largo"), c("costes", tr("Qué te cuesta"), "largo"),
        c("consecuencia", tr("Su consecuencia"), "largo"), c("cruces", tr("Con otros caminos"), "largo"),
        c("sonido", tr("Sonido al elegirlo"), "ref", ref="sonido"),
        c("rango_min", tr("Rango que pide, en la policía"), "entero", tr("0 es agente en prácticas. Vacío: lo de los números."), minimo=0, maximo=5),
        c("efectos", tr("Efectos"), "lista", sub="efecto_estilo")]},
}
SECCIONES = [("ajuste_estilos", tr("Estilos de juego: números y frases"), "ajuste_estilos"),
             ("estilos", tr("Estilos de juego: los estilos de cada camino"), "estilo_juego")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "corruptos_prensa"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
