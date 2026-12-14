"""Esquema del editor para las relaciones que se tuercen o se estrechan (data/datos/relaciones.json; juego/adicciones_pareja.py,
pareja_complice.py, conocidos_mas.py y padrinos.py): las adicciones y sus números, los caracteres ante la ley, los
trabajos al margen de la ley con tu pareja, los regalos, apuros y favores de tus conocidos, y las ceremonias con padrinos.
Añade además a la ficha de las personas y de los perfiles de Brava Cita su adicción y su carácter ante la ley."""
from juego.i18n import tr
from juego import adicciones_pareja, conocidos_mas, padrinos, pareja_complice


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_PCT = tr("Por ciento, de 0 a 100.")
_REL = tr("De 0 a 100, como la relación de la ficha de Vida social.")
_HUECOS = tr(" Huecos: {n}, el nombre de la persona; {o} cambia si es hombre o mujer; {el}, él o ella; [o|a], según seas protagonista hombre o mujer.")

_G_SENAL = tr("Las señales")
_G_CURSO = tr("Su curso")
_G_AYUDA = tr("Ayudarle")
_G_FOMENTO = tr("Fomentarlo")
_G_PIDE = tr("Proponérselo")
_G_RESP = tr("Lo que pasa")
_G_MISION = tr("Que te acompañe")
_G_TRATO = tr("Tratarle")
_G_FAVOR = tr("Favores")
_G_QUIEN = tr("Quién puede serlo")
_G_EFECTO = tr("Lo que os une")

# clave: (etiqueta, grupo, ayuda, mínimo, máximo)
_NUM_ADIC = {
    "senal_pct": (tr("Probabilidad de una señal cada día, por ciento"), _G_SENAL, tr("Mientras no sabes lo que le pasa."), 0, 100),
    "senal_afinidad": (tr("Relación desde la que llegan señales"), _G_SENAL, _REL, 0, 100),
    "senales_saber": (tr("Señales que hacen falta para que te lo cuente"), _G_SENAL, "", 1, 50),
    "confesar_afinidad": (tr("Relación que hace falta para que te lo cuente"), _G_SENAL, _REL, 0, 100),
    "nivel_inicial": (tr("Lo enganchada que está al empezar"), _G_CURSO, tr("De 0 a 100."), 0, 100),
    "nivel_sube_dia": (tr("Lo que sube cada día si nadie le ayuda"), _G_CURSO, "", 0, 100),
    "salud_baja_nivel": (tr("Desde qué nivel se le resiente la salud"), _G_CURSO, "", 0, 100),
    "salud_baja_dia": (tr("Salud que pierde cada día así"), _G_CURSO, tr("Su salud va de 0 a 100."), 0, 100),
    "salud_recupera_dia": (tr("Salud que recupera cada día si no"), _G_CURSO, "", 0, 100),
    "crisis_nivel": (tr("Desde qué nivel tiene crisis"), _G_CURSO, "", 0, 100),
    "crisis_pct": (tr("Probabilidad de una crisis cada día, por ciento"), _G_CURSO, "", 0, 100),
    "crisis_afinidad": (tr("Relación que baja con cada crisis"), _G_CURSO, "", 0, 100),
    "hospital_salud": (tr("Con esta salud o menos acaba en el hospital"), _G_CURSO, "", 0, 100),
    "hospital_vuelve": (tr("Salud con la que sale del hospital"), _G_CURSO, "", 1, 100),
    "apoyo_nivel": (tr("Nivel que baja al apoyarle en persona"), _G_AYUDA, tr("Por teléfono, la mitad."), 0, 100),
    "apoyo_ayuda": (tr("Ayuda que suma al apoyarle en persona"), _G_AYUDA, tr("Con la ayuda que diga Ayuda para salir de ello, y el nivel bajo, sale."), 0, 100),
    "apoyo_afinidad": (tr("Relación que sube al apoyarle"), _G_AYUDA, "", 0, 100),
    "terapia_afinidad": (tr("Relación que hace falta para proponerle ayuda profesional"), _G_AYUDA, _REL, 0, 100),
    "terapia_si_base": (tr("Probabilidad base de que acepte la ayuda profesional, por ciento"), _G_AYUDA, "", 0, 100),
    "terapia_si_afinidad": (tr("Lo que suma la relación"), _G_AYUDA, tr("Con relación 100, esto entero."), 0, 100),
    "terapia_dias": (tr("Días que dura la ayuda profesional"), _G_AYUDA, "", 1, 365),
    "terapia_nivel_dia": (tr("Nivel que baja cada día de ayuda profesional"), _G_AYUDA, "", 0, 100),
    "terapia_ayuda": (tr("Ayuda que suma terminarla"), _G_AYUDA, "", 0, 100),
    "terapia_rechazo_afinidad": (tr("Relación que baja si dice que no"), _G_AYUDA, "", 0, 100),
    "recaida_pct": (tr("Probabilidad de recaer cada día de ayuda profesional, por ciento"), _G_AYUDA, tr("Menos cuanto más le has apoyado."), 0, 100),
    "recaida_nivel": (tr("Nivel que sube al recaer"), _G_AYUDA, "", 0, 100),
    "redencion_ayuda": (tr("Ayuda para salir de ello"), _G_AYUDA, "", 1, 1000),
    "redencion_nivel": (tr("Nivel por debajo del que sale de ello"), _G_AYUDA, "", 0, 100),
    "redencion_afinidad": (tr("Relación que sube al salir de ello"), _G_AYUDA, "", 0, 100),
    "redencion_animo": (tr("Ánimo que te sube al salir de ello"), _G_AYUDA, "", 0, 100),
    "fomento_nivel": (tr("Nivel que sube al fomentarlo"), _G_FOMENTO, "", 0, 100),
    "fomento_salud": (tr("Salud que pierde al fomentarlo"), _G_FOMENTO, "", 0, 100),
    "fomento_afinidad": (tr("Relación que sube al momento"), _G_FOMENTO, tr("Te lo agradece, aunque le hunda."), 0, 100),
    "fomento_ciudadania": (tr("Aprecio de los vecinos que pierdes"), _G_FOMENTO, "", 0, 100),
    "culpa_fomentos": (tr("Veces que hace falta haberlo fomentado para que te culpe"), _G_FOMENTO, tr("Si acaba en el hospital."), 1, 100),
    "culpa_afinidad": (tr("Relación que baja cuando te culpa"), _G_FOMENTO, "", 0, 100),
    "deja_afinidad": (tr("Si es tu pareja y la relación queda por debajo de esto, te deja"), _G_FOMENTO, "", 0, 100),
    "contactos_pct": (tr("Probabilidad de que tenga una quien te dio su número en la calle, por ciento"), _G_SENAL, tr("Siempre la misma para cada persona."), 0, 100),
}
_FRASES_ADIC = {
    "frases_niega": tr("Lo niega"), "frases_apoyo": tr("Le apoyas en persona"), "frases_apoyo_telefono": tr("Le apoyas por teléfono"),
    "frases_terapia_si": (tr("Acepta la ayuda profesional"), "{terapia}"), "frases_terapia_no": tr("No la acepta"),
    "frases_terapia_fin": (tr("Termina la ayuda profesional"), "{terapia}"), "frases_recaida": tr("Recae"), "frases_redencion": tr("Sale de ello"),
    "frases_crisis_telefono": tr("Una crisis, antes de que lo sepas"), "frases_hospital": tr("Acaba en el hospital"),
    "frases_culpa": tr("Te culpa"), "frases_deja": tr("Te deja"), "frases_fomento_redimido": tr("Se niega a recaer"),
}

_NUM_COMP = {
    "pareja_minima": (tr("Relación que hace falta con tu pareja"), _G_PIDE, _REL, 0, 100),
    "confianza_minima": (tr("Relación que hace falta con quien no es tu pareja"), _G_PIDE, _REL, 0, 100),
    "afinidad_factor": (tr("Lo que suma a la probabilidad cada punto de relación por encima de 50"), _G_PIDE, tr("Y lo que resta por debajo."), 0, 5),
    "gravedad_resta": (tr("Lo que resta cada punto de gravedad del trabajo por encima de 1"), _G_PIDE, "", 0, 100),
    "veces_suma": (tr("Lo que suma cada vez que ya ha ido contigo"), _G_PIDE, "", 0, 100),
    "negativa_afinidad": (tr("Relación que baja si se niega"), _G_RESP, "", 0, 100),
    "deja_afinidad": (tr("Relación que baja si se aleja, cuando no es tu pareja"), _G_RESP, "", 0, 100),
    "denuncia_puntos": (tr("Puntos de búsqueda si te denuncia"), _G_RESP, tr("Como los de cualquier delito."), 1, 1000),
    "plan_afinidad": (tr("Relación que sube si el trabajo sale bien"), _G_RESP, "", 0, 100),
    "acompana_afinidad": (tr("Relación que sube si la misión sale bien"), _G_MISION, "", 0, 100),
    "acompana_fallo_afinidad": (tr("Relación que baja si la misión sale mal"), _G_MISION, "", 0, 100),
    "detenido_afinidad": (tr("Relación que baja si te detienen delante"), _G_MISION, "", 0, 100),
    "acompana_dias": (tr("Días que espera a que empieces una misión"), _G_MISION, "", 1, 60),
}
_FRASES_COMP = {
    "frases_ya_hoy": tr("Ya se lo has propuesto hoy"), "frases_poca_confianza": tr("No hay confianza bastante"),
    "frases_acompana_si": tr("Te acompañará"), "frases_acompana_empieza": tr("Empieza la misión con esa persona"),
    "frases_acompana_bien": tr("La misión sale bien"), "frases_acompana_mal": tr("La misión sale mal"),
    "frases_detenido": tr("Te detienen delante"), "frases_denunciado": tr("Ya te denunció"),
}

_NUM_CON = {
    "mensaje_amistad": (tr("Amistad que sube con un mensaje"), _G_TRATO, tr("La amistad va de 0 a 100."), 0, 100),
    "mensaje_animo": (tr("Ánimo que te sube con un mensaje"), _G_TRATO, "", 0, 100),
    "envio": (tr("Lo que cuesta el envío de un regalo"), _G_TRATO, tr("En euros."), 0, 10000),
    "apuro_pct": (tr("Probabilidad de que tenga un apuro un día, por ciento"), _G_TRATO, "", 0, 100),
    "favor_espera_dias": (tr("Días entre un favor y otro"), _G_FAVOR, "", 0, 365),
    "deuda_dias": (tr("Días para devolver un préstamo"), _G_FAVOR, "", 1, 365),
    "deuda_amistad": (tr("Amistad que baja cada día de retraso"), _G_FAVOR, "", 0, 100),
    "devolver_amistad": (tr("Amistad que sube al devolverlo"), _G_FAVOR, "", 0, 100),
}
_FRASES_CON = {
    "frases_mensaje": tr("Le mandas un mensaje"), "frases_regalo": (tr("Recibe tu regalo"), "{n} y {regalo}"),
    "frases_sin_apuro": tr("No necesita ayuda"), "frases_ayuda": (tr("Le echas una mano"), "{n} y {apuro}"),
    "frases_favor_pronto": tr("Hace poco que le pediste un favor"), "frases_favor_poca": tr("No hay amistad bastante"),
    "frases_deuda": (tr("Te recuerda lo que le debes"), "{n} y {euros}"), "frases_devuelve": (tr("Se lo devuelves"), "{n} y {euros}"),
}

_NUM_PAD = {
    "amistad_minima": (tr("Amistad que hace falta con un conocido"), _G_QUIEN, "", 0, 100),
    "afinidad_minima": (tr("Relación que hace falta con alguien de tu vida social"), _G_QUIEN, _REL, 0, 100),
    "maximo": (tr("Padrinos y madrinas por ceremonia, como mucho"), _G_QUIEN, "", 1, 10),
    "elegido_amistad": (tr("Amistad que sube al pedírselo"), _G_EFECTO, tr("Con alguien de tu vida social, la relación que diga la línea siguiente."), 0, 100),
    "elegido_afinidad": (tr("Relación que sube al pedírselo"), _G_EFECTO, "", 0, 100),
    "elegido_animo": (tr("Ánimo que te sube al pedírselo"), _G_EFECTO, "", 0, 100),
    "boda_amistad": (tr("Amistad que sube el día de tu boda"), _G_EFECTO, "", 0, 100),
    "boda_afinidad": (tr("Relación que sube el día de tu boda"), _G_EFECTO, "", 0, 100),
    "boda_animo": (tr("Ánimo que te sube el día de tu boda"), _G_EFECTO, "", 0, 100),
}
_FRASES_PAD = {
    "frases_elegido": tr("Se lo pides"), "frases_quitado": (tr("Se lo quitas"), "{n} y {papel}"), "frases_boda": (tr("En tu boda"), "{padrinos}"),
}

_ENTEROS = {"senales_saber", "terapia_dias", "culpa_fomentos", "denuncia_puntos", "acompana_dias", "envio", "favor_espera_dias", "deuda_dias", "maximo"}


def _campos(aj, numeros, frases, huecos_base="{n}"):
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, grupo, ayuda, minimo, maximo = numeros[k]
        campos.append(c(k, e, "entero" if k in _ENTEROS or float(serie).is_integer() and maximo > 5 else "decimal", ayuda, minimo=minimo, maximo=maximo,
                        grupo=grupo, defecto=int(serie) if float(serie).is_integer() else serie))
    for k in aj._l:
        e, huecos = frases[k] if isinstance(frases[k], tuple) else (frases[k], huecos_base)
        campos.append(c(k, e, "textos", tr("Una por línea; se dice una al azar. Huecos: ") + huecos + "." + _HUECOS, grupo=tr("Frases")))
    return campos


_FRASES_TXT = tr("Una por línea; se dice una al azar.") + _HUECOS

ESQUEMAS = {
    "ajuste_adicciones": {"titulo": tr("Adicciones en tu vida social: números y frases"),
                          "resumen": lambda d: tr("Señal al {a} por ciento; {b} para que te lo cuente").format(a=d.get("senal_pct", 35), b=d.get("senales_saber", 3)),
                          "campos": _campos(adicciones_pareja.AJ, _NUM_ADIC, _FRASES_ADIC)},
    "adiccion": {"titulo": tr("Adicción"), "resumen": lambda d: str(d.get("nombre", d.get("id", "?"))), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("El que se pone en la ficha de una persona, en Su adicción. Con el de una que ya existe, la de tu mod la sustituye.")),
        c("nombre", tr("A qué"), req=True, ayuda=tr("En minúscula, tras «tiene problemas con»: «el alcohol».")),
        c("sustancias", tr("Son drogas"), "si_no", tr("Solo sale con el contenido para adultos y la opción Adicciones en tu vida social en sí.")),
        c("senales", tr("Las señales que vas notando"), "textos", _FRASES_TXT),
        c("confiesa", tr("Lo que te cuenta cuando te lo confiesa"), "textos", _FRASES_TXT),
        c("crisis", tr("Sus crisis, cuando ya lo sabes"), "textos", _FRASES_TXT),
        c("fomentar_nombre", tr("Cómo se dice fomentarlo"), ayuda=tr("Con mayúscula, como opción de su ficha: «Invitarle a unas copas».")),
        c("fomentar_precio", tr("Lo que cuesta fomentarlo"), "entero", tr("En euros."), minimo=0, maximo=1000000, defecto=30),
        c("fomentar_frases", tr("Lo que pasa al fomentarlo"), "textos", _FRASES_TXT),
        c("sonido", tr("Sonido al fomentarlo"), "ref", tr("Sin valor, el del dinero."), ref="sonido"),
        c("terapia_nombre", tr("La ayuda profesional"), ayuda=tr("En minúscula, tras «proponerle»: «un grupo de ayuda para dejar la bebida».")),
        c("terapia_precio", tr("Lo que cuesta la ayuda profesional"), "entero", tr("En euros; lo pagas tú."), minimo=0, maximo=1000000, defecto=300),
    ]},
    "ajuste_complices": {"titulo": tr("El lado malo con tu pareja: números y frases"),
                         "resumen": lambda d: tr("Pareja con relación {a}; otros, {b}").format(a=d.get("pareja_minima", 40), b=d.get("confianza_minima", 65)),
                         "campos": _campos(pareja_complice.AJ, _NUM_COMP, _FRASES_COMP)},
    "caracter_complice": {"titulo": tr("Carácter ante la ley"), "resumen": lambda d: str(d.get("nombre", d.get("id", "?"))), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("El que se pone en la ficha de una persona, en Su carácter ante la ley. De serie: recto, prudente, atrevido y canalla.")),
        c("nombre", tr("Cómo es"), req=True, ayuda=tr("Solo para describirlo en el editor.")),
        c("acepta", tr("Probabilidad base de aceptar, por ciento"), "decimal", tr("Con relación 50 y un trabajo de gravedad 1."), minimo=0, maximo=100, defecto=20),
        c("tope", tr("Probabilidad de aceptar, como mucho"), "decimal", _PCT, minimo=0, maximo=100, defecto=100),
        c("deja", tr("Probabilidad de dejarte si se niega, por ciento"), "decimal", tr("Por la mitad de la gravedad del trabajo: con gravedad 2, esto; con 4, el doble."), minimo=0, maximo=100, defecto=5),
        c("denuncia", tr("Probabilidad de denunciarte si se niega, por ciento"), "decimal", tr("Igual, por la mitad de la gravedad. Con la opción sin denuncias, nunca."), minimo=0, maximo=100, defecto=0),
        c("frases_acepta", tr("Acepta"), "textos", _FRASES_TXT), c("frases_niega", tr("Se niega"), "textos", _FRASES_TXT),
        c("frases_deja", tr("Te deja"), "textos", _FRASES_TXT), c("frases_denuncia", tr("Te denuncia"), "textos", _FRASES_TXT),
    ]},
    "plan_complice": {"titulo": tr("Trabajo al margen de la ley con tu pareja"), "resumen": lambda d: str(d.get("nombre", d.get("id", "?"))), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Cómo se propone"), req=True, ayuda=tr("Con mayúscula, como opción: «Llevaros algo de una tienda sin pagar».")),
        c("ayuda", tr("Lo que es, para F1")),
        c("gravedad", tr("Gravedad"), "entero", tr("De 1 a 5: más grave, más difícil que acepte y más fácil que te deje o te denuncie."), minimo=1, maximo=5, defecto=1),
        c("botin_min", tr("Botín, como poco"), "entero", tr("En euros, en dinero negro."), minimo=0, maximo=10000000, defecto=50),
        c("botin_max", tr("Botín, como mucho"), "entero", "", minimo=0, maximo=10000000, defecto=100),
        c("busqueda", tr("Puntos de búsqueda si sale mal"), "entero", "", minimo=0, maximo=1000, defecto=20),
        c("pillados", tr("Probabilidad de que salga mal, por ciento"), "decimal", tr("Un poco menos cada vez que ya habéis hecho algo juntos."), minimo=0, maximo=100, defecto=20),
        c("horas", tr("Horas que pasan"), "decimal", "", minimo=0, maximo=48, defecto=1),
        c("reputacion", tr("Fama en la calle que ganas"), "decimal", "", minimo=0, maximo=100, defecto=1),
        c("ciudadania", tr("Aprecio de los vecinos que pierdes"), "decimal", "", minimo=0, maximo=100, defecto=2),
        c("escena", tr("La escena, momento a momento"), "textos", tr("Una por línea; se dicen todas, en orden.") + _HUECOS),
        c("exito", tr("Si sale bien"), "textos", _FRASES_TXT + tr(" {euros}: el botín.")),
        c("fallo", tr("Si sale mal"), "textos", _FRASES_TXT),
    ]},
    "ajuste_conocidos_mas": {"titulo": tr("Más formas de tratar a tus conocidos: números y frases"),
                             "resumen": lambda d: tr("Apuro el {a} por ciento de los días").format(a=d.get("apuro_pct", 35)),
                             "campos": _campos(conocidos_mas.AJ, _NUM_CON, _FRASES_CON)},
    "regalo_conocido": {"titulo": tr("Regalo para un conocido"), "resumen": lambda d: tr("{n}: {e} euros").format(n=d.get("nombre", "?"), e=d.get("precio", "?")), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Qué es"), req=True, ayuda=tr("En minúscula, con su artículo: «una botella de vino».")),
        c("precio", tr("Precio"), "entero", tr("En euros, sin el envío."), minimo=0, maximo=1000000, defecto=20),
        c("amistad", tr("Amistad que sube"), "entero", "", minimo=0, maximo=100, defecto=4),
    ]},
    "apuro_conocido": {"titulo": tr("Apuro de un conocido"), "resumen": lambda d: str(d.get("texto", d.get("id", "?"))), "campos": [
        c("id", tr("Identificador"), req=True), c("texto", tr("Con qué le echas una mano"), req=True, ayuda=tr("En minúscula, tras «le echas una mano con»: «una mudanza».")),
        c("horas", tr("Horas que pasan"), "entero", "", minimo=0, maximo=24, defecto=2),
        c("amistad", tr("Amistad que sube"), "entero", "", minimo=0, maximo=100, defecto=8),
        c("animo", tr("Ánimo que te sube"), "entero", "", minimo=0, maximo=100, defecto=2),
    ]},
    "favor_conocido": {"titulo": tr("Favor que pedir a un conocido"), "resumen": lambda d: str(d.get("nombre", d.get("id", "?"))), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Cómo se pide"), req=True, ayuda=tr("Con mayúscula, como opción.")),
        c("ayuda", tr("Lo que es, para F1")),
        c("efecto", tr("Lo que hace"), "opcion", "", ops=[("rumor", tr("Te cuenta lo que se dice por ahí")), ("dinero", tr("Te presta dinero, que hay que devolver")),
                                                       ("ciudadania", tr("Habla bien de ti: aprecio de los vecinos")), ("busqueda", tr("Te cubre: baja la búsqueda de la policía"))],
          defecto="rumor"),
        c("valor", tr("Cuánto"), "entero", tr("Euros del préstamo, aprecio que ganas o puntos de búsqueda que baja."), minimo=0, maximo=1000000, defecto=0),
        c("amistad_minima", tr("Amistad que hace falta"), "entero", "", minimo=0, maximo=100, defecto=30),
        c("coste", tr("Amistad que gasta"), "entero", tr("Con cero, no gasta ni hay que esperar entre uno y otro."), minimo=0, maximo=100, defecto=5),
    ]},
    "ajuste_padrinos": {"titulo": tr("Padrinos y madrinas: números y frases"),
                        "resumen": lambda d: tr("Hasta {a} por ceremonia").format(a=d.get("maximo", 2)),
                        "campos": _campos(padrinos.AJ, _NUM_PAD, _FRASES_PAD)},
    "ceremonia": {"titulo": tr("Ceremonia con padrinos"), "resumen": lambda d: str(d.get("nombre", d.get("id", "?"))), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Con mayúscula y su artículo: «El bautizo».")),
        c("para", tr("Para quién"), "opcion", tr("Para un hijo se celebra una sola de las suyas; para tu pareja, cuando estáis casados."),
          ops=[("hijo", tr("Un hijo")), ("casados", tr("Tu pareja, ya casados"))], defecto="hijo"),
        c("religiosa", tr("Es religiosa"), "si_no", tr("Suena a iglesia: campanas y órgano.")),
        c("precio", tr("Lo que cuesta"), "entero", tr("En euros."), minimo=0, maximo=1000000, defecto=300),
        c("horas", tr("Horas que pasan"), "entero", "", minimo=0, maximo=48, defecto=3),
        c("animo", tr("Ánimo que te sube"), "entero", "", minimo=0, maximo=100, defecto=6),
        c("afinidad", tr("Relación con tu pareja que sube"), "entero", "", minimo=0, maximo=100, defecto=5),
        c("amistad", tr("Amistad con los padrinos que sube"), "entero", tr("Con alguien de tu vida social, la mitad de relación."), minimo=0, maximo=100, defecto=8),
        c("frases", tr("La ceremonia, momento a momento"), "textos", tr("Una por línea; se dicen todas, en orden. Huecos: {n}, el hijo o tu pareja; {o}, si es chica; {padrinos}, sus nombres.")),
    ]},
}
SECCIONES = [("ajuste_adicciones", tr("Adicciones en tu vida social: números y frases"), "ajuste_adicciones"),
             ("adicciones", tr("Adicciones en tu vida social: los tipos"), "adiccion"),
             ("ajuste_complices", tr("El lado malo con tu pareja: números y frases"), "ajuste_complices"),
             ("caracteres_complice", tr("El lado malo con tu pareja: caracteres ante la ley"), "caracter_complice"),
             ("planes_complice", tr("El lado malo con tu pareja: los trabajos"), "plan_complice"),
             ("ajuste_conocidos_mas", tr("Tus conocidos: números y frases"), "ajuste_conocidos_mas"),
             ("regalos_conocidos", tr("Tus conocidos: regalos"), "regalo_conocido"),
             ("apuros_conocidos", tr("Tus conocidos: apuros"), "apuro_conocido"),
             ("favores_conocidos", tr("Tus conocidos: favores"), "favor_conocido"),
             ("ajuste_padrinos", tr("Padrinos y madrinas: números y frases"), "ajuste_padrinos"),
             ("ceremonias", tr("Padrinos y madrinas: ceremonias"), "ceremonia")]

_CAMPOS_PERSONA = [
    c("adiccion", tr("Su adicción"), "texto", tr("El identificador de una adicción (de serie: alcohol, juego o sustancias). Vacío, ninguna. "
                                               "Al principio no se sabe: van llegando señales.")),
    c("complice", tr("Su carácter ante la ley"), "texto", tr("El identificador de un carácter (de serie: recto, prudente, atrevido o canalla): lo que contesta si le "
                                                           "propones algo al margen de la ley. Vacío, prudente.")),
]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    for nombre in ("persona", "perfil_citas"):
        esq = esquemas.get(nombre)
        if esq is None:
            continue
        for campo in _CAMPOS_PERSONA:
            if not any(x["k"] == campo["k"] for x in esq["campos"]):
                esq["campos"].append(dict(campo))
    pos = next((k for k, x in enumerate(secciones) if x[0] == "contactos_carcel"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
