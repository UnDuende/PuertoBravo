"""Esquema del editor para la vida con los tuyos (data/datos/vida_comun.json): lo tuyo mientras estás en la cárcel
(juego/prision_fuera.py), cómo acaba una cita (juego/fin_cita.py) y la vida en casa, con sus escenas, los antojos y los cuidados
del embarazo (juego/vida_en_casa.py)."""
from juego.i18n import tr
from juego import fin_cita, prision_fuera, vida_en_casa


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_PCT = tr("Por ciento, de 0 a 100.")
_REL = tr("De 0 a 100, como la relación de la ficha de Vida social.")
_HUECOS = tr(" Huecos: {n}, el nombre; {o} cambia si es hombre o mujer; {el}, él o ella; [o|a], según seas protagonista hombre o mujer.")
_UNA = tr("Una por línea; se dice una al azar.")

_G_DENTRO = tr("Mientras estás dentro")
_G_RUPTURA = tr("Antes de una ruptura")
_G_SEGUIR = tr("Seguir juntos")
_G_ACOMP = tr("Acompañar")
_G_ESCENAS = tr("Las escenas de casa")
_G_HERMANOS = tr("Los hermanos")
_G_ENCARGO = tr("Pedir que cuiden")
_G_EMBARAZO = tr("El embarazo")
_G_INVITA = tr("Tu pareja te invita")

# clave: (etiqueta, grupo, ayuda, mínimo, máximo)
_NUM_PRISION = {
    "baja_pct": (tr("Parte que baja de lo que bajaría en la calle, por ciento"), _G_DENTRO, tr("Con la opción en baja poco y te esperan. Con cero, no baja."), 0, 100),
    "suelo_pareja": (tr("Relación de tu pareja de la que no baja"), _G_DENTRO, _REL, 0, 100),
    "suelo_lealtad": (tr("Lealtad de tu banda de la que no baja"), _G_DENTRO, tr("De 0 a 100."), 0, 100),
    "suelo_hijos": (tr("Cuidado y cariño de tus hijos de los que no bajan"), _G_DENTRO, tr("De 0 a 100."), 0, 100),
    "barrio_aguanta_pct": (tr("Probabilidad de que tu banda aguante sola un barrio"), _G_DENTRO, _PCT, 0, 100),
    "gracia_dias": (tr("Días que te espera la banda al salir sin barrios"), _G_DENTRO, tr("Los que tienes para tomar uno."), 0, 60),
    "aviso_ruptura": (tr("Relación por debajo de la que tu pareja te avisa"), _G_RUPTURA, tr("Te lo dice una vez, dentro o fuera de la cárcel. Con cero, no avisa."), 0, 100),
    "aviso_olvida": (tr("Relación con la que se le pasa"), _G_RUPTURA, tr("Desde ahí, si vuelve a bajar, vuelve a avisar."), 0, 100),
}
_FR_PRISION = {
    "frases_barrio_aguanta": (tr("Los tuyos aguantan un barrio"), "{banda}, {barrio}"), "frases_banda_espera": tr("La banda te espera, sin barrios"),
    "frases_fiado": tr("No llega para la paga"), "frases_aviso": tr("Tu pareja te avisa"), "frases_motivo_sin_noticias": (tr("Te deja: no sabía de ti"), "{dias}"),
    "frases_motivo_desgaste": tr("Te deja: iba a peor"), "frases_pareja_sigue": tr("Al salir, tu pareja sigue"), "frases_pareja_enfriada": tr("Al salir, se ha enfriado"),
    "frases_pareja_rota": tr("Al salir, ya no estáis juntos"), "frases_todo_igual": tr("Al salir, todo sigue igual"),
}
_NUM_FIN = {
    "seguir_minutos": (tr("Minutos que seguís juntos"), _G_SEGUIR, tr("Minutos del reloj del juego."), 1, 1440),
    "seguir_afinidad": (tr("Relación que hace falta para que se quede un rato más"), _G_SEGUIR, _REL, 0, 100),
    "acompanar_afinidad": (tr("Relación que hace falta para que se deje acompañar"), _G_ACOMP, _REL, 0, 100),
    "acompanar_suma": (tr("Relación que sube al dejarle en su sitio"), _G_ACOMP, "", 0, 100),
    "acompanar_minutos": (tr("Minutos que tenéis para llegar"), _G_ACOMP, tr("Minutos del reloj del juego."), 1, 1440),
}
_FR_FIN = {
    "frases_bien": tr("Al acabar, si ha ido bien"), "frases_regular": tr("Al acabar, si ha ido regular"), "frases_mal": tr("Al acabar, si ha ido mal"),
    "frases_no_sigue": tr("No quiere seguir"), "frases_no_acompanas": tr("No quiere que le acompañes"), "frases_seguir": tr("Sigue contigo"),
    "frases_adios_bien": (tr("Se despide, si ha ido bien"), "{n}, {medio}"), "frases_adios_regular": (tr("Se despide, si ha ido regular"), "{n}, {medio}"),
    "frases_adios_mal": (tr("Se despide, si ha ido mal"), "{n}, {medio}"), "frases_se_queda": (tr("Se queda en el sitio"), "{n}, {lugar}"),
    "frases_a_casa": (tr("Se vuelve a vuestra casa"), "{n}, {medio}"), "frases_llegais": (tr("Le dejas en su sitio"), "{n}, {lugar}"),
    "medios_dia": tr("Cómo se va de día"), "medios_noche": tr("Cómo se va de noche"),
}
_NUM_CASA = {
    "hora_desde": (tr("Hora desde la que pasan cosas"), _G_ESCENAS, "", 0, 23), "hora_hasta": (tr("Hora hasta la que pasan cosas"), _G_ESCENAS, "", 1, 24),
    "escena_pct": (tr("Probabilidad de una escena cada hora"), _G_ESCENAS, _PCT, 0, 100),
    "poca": (tr("Por cuánto se multiplica con poca"), _G_ESCENAS, "", 0.1, 10), "mucha": (tr("Por cuánto se multiplica con mucha"), _G_ESCENAS, "", 0.1, 10),
    "max_dia": (tr("Escenas al día, como mucho"), _G_ESCENAS, "", 1, 24), "max_guardadas": (tr("Escenas que recuerda Lo que ha pasado en casa"), _G_ESCENAS, "", 1, 60),
    "tope_cuidado": (tr("Cuidado que suman las escenas al día, como mucho"), _G_ESCENAS, tr("A cada hijo."), 0, 100),
    "tope_carino": (tr("Cariño que suman las escenas al día, como mucho"), _G_ESCENAS, tr("A cada hijo."), 0, 100),
    "hermanos_inicial": (tr("Cómo se llevan los hermanos al principio"), _G_HERMANOS, tr("De 0 a 100."), 0, 100),
    "pelea_sin_paz": (tr("Lo que se distancian si nadie arregla una pelea"), _G_HERMANOS, "", 0, 100),
    "paz_escuchar": (tr("Lo que les acerca escuchar a los dos"), _G_HERMANOS, "", 0, 100), "paz_castigo": (tr("Lo que les acerca un castigo"), _G_HERMANOS, "", 0, 100),
    "paz_carino": (tr("Cariño que sube al escucharlos"), _G_HERMANOS, "", 0, 100), "paz_castigo_carino": (tr("Cariño que baja con un castigo"), _G_HERMANOS, "", 0, 100),
    "paz_solos_pct": (tr("Probabilidad de que lo arreglen solos"), _G_HERMANOS, _PCT, 0, 100),
    "edad_cuidar": (tr("Edad desde la que un hermano cuida de los pequeños"), _G_ENCARGO, tr("En años."), 1, 18),
    "encargo_cuidado": (tr("Cuidado que suma pedir que cuiden hoy"), _G_ENCARGO, "", 0, 100),
    "encargo_carino": (tr("Lo que une a los hermanos cuidar del pequeño"), _G_ENCARGO, "", 0, 100),
    "encargo_seguido": (tr("Días seguidos que tu pareja lo hace de buen grado"), _G_ENCARGO, "", 0, 60),
    "encargo_afinidad": (tr("Relación que baja si se lo pides más días seguidos"), _G_ENCARGO, "", 0, 100),
    "encargo_hermano_carino": (tr("Cariño que hace falta para que un hermano mayor diga que sí"), _G_ENCARGO, tr("De 0 a 100."), 0, 100),
    "antojo_pct": (tr("Probabilidad de un antojo cada día"), _G_EMBARAZO, _PCT, 0, 100), "antojo_afinidad": (tr("Relación que sube al llevarle su antojo"), _G_EMBARAZO, "", 0, 100),
    "antojo_animo": (tr("Ánimo que te da un antojo cumplido"), _G_EMBARAZO, "", 0, 100), "antojo_olvido": (tr("Relación que baja si se queda sin él"), _G_EMBARAZO, "", 0, 100),
    "antojo_trae_pct": (tr("Probabilidad de que tu pareja encuentre el tuyo"), _G_EMBARAZO, _PCT, 0, 100),
    "cuidado_afinidad": (tr("Relación que sube con el cuidado del día"), _G_EMBARAZO, "", 0, 100),
    "mimo_carino": (tr("Cariño de más al nacer por cada antojo o cuidado"), _G_EMBARAZO, "", 0, 100), "mimo_tope": (tr("Cariño de más al nacer, como mucho"), _G_EMBARAZO, "", 0, 100),
    "invita_pct": (tr("Probabilidad de que tu pareja te invite cada día"), _G_INVITA, _PCT, 0, 100), "invita_menudo": (tr("Por cuánto se multiplica con a menudo"), _G_INVITA, "", 0.1, 10),
    "invita_cada_dias": (tr("Días entre una invitación y otra, como poco"), _G_INVITA, "", 1, 60), "invita_afinidad": (tr("Relación que hace falta para que te invite"), _G_INVITA, _REL, 0, 100),
}
_DOS, _QUE = "{n}, {m}", "{n}, {que}"
_FR_CASA = {
    "frases_encargo_pareja": tr("Tu pareja se ocupa hoy"), "frases_encargo_seguido": tr("Tu pareja se ocupa, y ya cansa"), "frases_encargo_hermano": tr("Un hermano mayor se ocupa"),
    "frases_encargo_no": tr("Un hermano mayor no quiere"), "frases_paz_escuchar": (tr("Poner paz: escucharlos"), _DOS), "frases_paz_castigo": (tr("Poner paz: un castigo"), _DOS),
    "frases_paz_solos_bien": (tr("Lo arreglan solos"), _DOS), "frases_paz_solos_mal": (tr("Solos, no lo arreglan"), _DOS), "frases_sin_paz": (tr("Se acuestan sin hacer las paces"), _DOS),
    "frases_antojo_pareja": (tr("El antojo de tu pareja"), "{n}, {que}, {sitios}"), "frases_antojo_tu": (tr("Tu antojo"), "{que}, {sitios}"),
    "frases_antojo_dado": (tr("Le das su antojo"), _QUE), "frases_antojo_comido": (tr("Te das el antojo"), "{que}"), "frases_antojo_trae": (tr("Tu pareja te lo trae"), _QUE),
    "frases_antojo_no_trae": tr("Tu pareja no lo encuentra"), "frases_antojo_olvido": tr("Se quedó sin su antojo"),
    "frases_invita": tr("Invita, y pasa a buscarte"), "frases_invita_sin_coche": tr("Invita, sin coche"),
}


def _campos(aj, numeros, frases):
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, grupo, ayuda, minimo, maximo = numeros[k]
        entero = float(serie).is_integer() and maximo > 10
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=grupo, defecto=int(serie) if entero else serie))
    for k in aj._l:
        e, propios = frases[k] if isinstance(frases[k], tuple) else (frases[k], "")
        campos.append(c(k, e, "textos", _UNA + ((tr(" Los de esta frase: ") + propios + ".") if propios else "") + _HUECOS, grupo=tr("Frases")))
    return campos


def _nombre(d):
    return str(d.get("nombre", d.get("id", "?")))


_ID = c("id", tr("Identificador"), req=True, ayuda=tr("Con el de una que ya existe, la de tu mod la sustituye."))
_TIPOS = {"cuida": tr("alguien cuida de un pequeño"), "juegan": tr("los hermanos juegan"), "pelea": tr("los hermanos se pelean"), "ayuda": tr("un hermano mayor ayuda")}

ESQUEMAS = {
    "ajuste_prision_fuera": {"titulo": tr("Lo tuyo mientras estás en la cárcel: números y frases"),
                             "resumen": lambda d: tr("Baja el {a} por ciento de lo que bajaría").format(a=d.get("baja_pct", 40)),
                             "campos": _campos(prision_fuera.AJ, _NUM_PRISION, _FR_PRISION)},
    "ajuste_fin_cita": {"titulo": tr("Al acabar una cita: números y frases"),
                        "resumen": lambda d: tr("Seguís juntos {a} minutos").format(a=d.get("seguir_minutos", 150)),
                        "campos": _campos(fin_cita.AJ, _NUM_FIN, _FR_FIN)},
    "ajuste_vida_en_casa": {"titulo": tr("La vida en casa: números y frases"),
                            "resumen": lambda d: tr("Una escena al {a} por ciento cada hora").format(a=d.get("escena_pct", 18)),
                            "campos": _campos(vida_en_casa.AJ, _NUM_CASA, _FR_CASA)},
    "escena_casa": {"titulo": tr("Escena de casa"), "resumen": lambda d: _nombre(d) + ", " + str(_TIPOS.get(d.get("tipo"), "")), "campos": [
        _ID, c("nombre", tr("Nombre"), req=True, ayuda=tr("Solo se ve en el editor.")),
        c("tipo", tr("Qué pasa"), "opcion", ops=list(_TIPOS.items()), defecto="juegan"),
        c("etapas", tr("Edades del que la vive"), "textos", tr("Una por línea: bebe, nino o adolescente. Vacío, cualquiera.")),
        c("desde", tr("Hora desde la que puede pasar"), "entero", minimo=0, maximo=23, defecto=9), c("hasta", tr("Hora hasta la que puede pasar"), "entero", minimo=1, maximo=24, defecto=21),
        c("cuidado", tr("Cuidado que suma"), "entero", minimo=0, maximo=100, defecto=2), c("carino", tr("Cariño que suma"), "entero", minimo=0, maximo=100, defecto=1),
        c("hermanos", tr("Lo que cambia cómo se llevan"), "entero", tr("Negativo, se distancian."), minimo=-100, maximo=100, defecto=0),
        c("estudios", tr("Estudios que suma"), "entero", minimo=0, maximo=100, defecto=0), c("valores", tr("Valores que suma"), "entero", minimo=0, maximo=100, defecto=0),
        c("salud", tr("Salud que suma"), "entero", minimo=0, maximo=100, defecto=0), c("confianza", tr("Confianza que suma"), "entero", minimo=0, maximo=100, defecto=0),
        c("sonido", tr("Cómo suena"), "ref", ref="sonido"),
        c("frases", tr("Lo que se cuenta"), "textos", _UNA + tr(" Los de esta frase: ") + "{quien}, {m}." + _HUECOS, req=True)]},
    "antojo_embarazo": {"titulo": tr("Antojo del embarazo"), "resumen": _nombre, "campos": [
        _ID, c("nombre", tr("Qué se antoja"), req=True, ayuda=tr("En minúscula, tras «se le ha antojado»: «helado de turrón».")),
        c("tipos", tr("Tipos de lugar donde se vende"), "textos", tr("Uno por línea: comida, tienda, pizzeria, bar... Si no hay ninguno en la localidad, ese antojo no sale."), req=True),
        c("precio", tr("Precio"), "entero", tr("En euros."), minimo=0, maximo=100000, defecto=5)]},
    "cuidado_embarazo": {"titulo": tr("Cuidado del embarazo"), "resumen": _nombre, "campos": [
        _ID, c("nombre", tr("Nombre"), req=True), c("ayuda", tr("Ayuda"), ayuda=tr("La que se lee con F1.")),
        c("minutos", tr("Minutos que pasan"), "entero", minimo=0, maximo=600, defecto=20), c("animo", tr("Ánimo que te da"), "entero", minimo=0, maximo=100, defecto=3),
        c("sonido", tr("Cómo suena"), "ref", ref="sonido"),
        c("frases_pareja", tr("Lo que se cuenta si el embarazo es de tu pareja"), "textos", _UNA + _HUECOS, req=True),
        c("frases_tu", tr("Lo que se cuenta si es tuyo"), "textos", _UNA + _HUECOS, req=True)]},
}

SECCIONES = [("prision_fuera", tr("Lo tuyo mientras estás en la cárcel: números y frases"), "ajuste_prision_fuera"),
             ("fin_cita", tr("Al acabar una cita: números y frases"), "ajuste_fin_cita"),
             ("vida_en_casa", tr("La vida en casa: números y frases"), "ajuste_vida_en_casa"),
             ("escenas_casa", tr("La vida en casa: escenas"), "escena_casa"),
             ("antojos_embarazo", tr("La vida en casa: antojos del embarazo"), "antojo_embarazo"),
             ("cuidados_embarazo", tr("La vida en casa: cuidados del embarazo"), "cuidado_embarazo")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "ceremonias"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
