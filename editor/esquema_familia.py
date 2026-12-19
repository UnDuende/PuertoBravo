"""Esquema del editor para los hijos (1.8.3; data/datos/familia.json; juego/familia.py): sus números, sus frases y los
nombres de ejemplo, las etapas por las que crece un hijo y los momentos que se viven con él. Añade además a la ficha de
las personas de la vida social lo que piensan de tener hijos."""
from juego.i18n import tr
from juego import familia


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_G_DEC = tr("Decidirlo")
_G_EMB = tr("El embarazo y el parto")
_G_ADO = tr("La adopción")
_G_RIT = tr("Según las opciones")
_G_CUI = tr("Cuidarlos")
_G_COL = tr("El colegio, el médico y el cumpleaños")
_G_DIN = tr("Dinero y custodia")
_G_PEL = tr("Los servicios sociales y la pregunta")

# clave: (etiqueta, grupo, ayuda, mínimo, máximo)
_NUM = {
    "afinidad_hablar": (tr("Afinidad para hablar de tener hijos"), _G_DEC, tr("De 0 a 100."), 0, 100),
    "citas_hablar": (tr("Citas que hay que haber tenido"), _G_DEC, "", 0, 100),
    "dudas_afinidad": (tr("Afinidad con la que se anima quien tiene dudas"), _G_DEC, tr("También la que hace falta para que tu pareja lo saque."), 0, 100),
    "no_quiere_prob": (tr("Por ciento de personas que no quieren hijos"), _G_DEC, tr("Si su ficha no dice otra cosa."), 0, 100),
    "dudas_prob": (tr("Por ciento de personas que se lo piensan"), _G_DEC, "", 0, 100),
    "propuesta_prob": (tr("Por ciento de que tu pareja lo saque cada día"), _G_DEC, "", 0, 100),
    "max_hijos": (tr("Hijos como mucho"), _G_DEC, "", 1, 20),
    "concebir_prob": (tr("Por ciento de que llegue el embarazo cada noche, buscándolo"), _G_EMB, "", 0, 100),
    "concebir_noche_prob": (tr("Por ciento de que llegue el embarazo tras una noche en la que lo intentáis (buscar un hijo en la noche)"), _G_EMB, "", 0, 100),
    "imprevisto_sin_prob": (tr("Por ciento de que llegue el embarazo sin buscarlo, tras una noche sin protección"), _G_EMB, tr("Opción Embarazo sin buscarlo, en normal. Con cero, nunca."), 0, 100),
    "imprevisto_con_prob": (tr("Por ciento de que llegue el embarazo aunque uséis protección"), _G_EMB, tr("Casi nunca: la protección casi nunca falla. Con cero, nunca."), 0, 100),
    "imprevisto_poco": (tr("Por cuánto se multiplica sin buscarlo, con la opción en poco"), _G_RIT, tr("0,5 es la mitad."), 0, 10),
    "imprevisto_mucho": (tr("Por cuánto se multiplica sin buscarlo, con la opción en mucho"), _G_RIT, tr("2 es el doble."), 0, 10),
    "tratamiento_coste": (tr("Lo que cuesta cada intento del tratamiento de fertilidad"), _G_EMB, "", 0, 1000000),
    "tratamiento_prob": (tr("Por ciento de que salga cada intento"), _G_EMB, "", 0, 100),
    "gestar_edad_max": (tr("Edad hasta la que se puede gestar"), _G_EMB, tr("Con la opción Envejecer: desde esta edad, ni embarazo ni tratamiento, y queda la adopción. Con cero, sin límite."), 0, 120),
    "embarazo_dias": (tr("Días del juego que dura el embarazo"), _G_EMB, tr("Con el ritmo normal."), 1, 365),
    "visitas": (tr("Visitas al hospital durante el embarazo"), _G_EMB, "", 1, 9),
    "visita_coste": (tr("Lo que cuesta cada visita"), _G_EMB, tr("Con cero, la sanidad pública: gratis."), 0, 100000),
    "parto_horas": (tr("Horas del juego para llegar al hospital"), _G_EMB, "", 0.5, 48),
    "parto_escena_horas": (tr("Horas que pasan en el parto"), _G_EMB, "", 0, 48),
    "animo_nacer": (tr("Ánimo que sube al tener un hijo"), _G_EMB, "", 0, 100),
    "afinidad_parto_tarde": (tr("Afinidad que se pierde si no llegas al parto"), _G_EMB, "", 0, 100),
    "prestigio_nacer": (tr("Prestigio al tener un hijo"), _G_EMB, "", 0, 50),
    "adopcion_coste": (tr("Lo que cuesta la solicitud de adopción"), _G_ADO, "", 0, 1000000),
    "adopcion_visita_dias": (tr("Días hasta la visita de la trabajadora social"), _G_ADO, "", 1, 60),
    "adopcion_espera_dias": (tr("Días de espera tras la visita"), _G_ADO, tr("Con el ritmo normal."), 1, 365),
    "adopcion_retraso_dias": (tr("Días de más con un mal informe"), _G_ADO, "", 0, 365),
    "ritmo_rapido": (tr("Cuánto duran los días con el ritmo rápido"), _G_RIT, tr("Opciones, Ritmo de la familia: 0,5 es la mitad."), 0.05, 10),
    "ritmo_lento": (tr("Cuánto duran los días con el ritmo lento"), _G_RIT, tr("2 es el doble."), 0.05, 10),
    "cuidados_poco": (tr("Lo que te necesitan con poco"), _G_RIT, tr("Opciones, Cuánto te necesitan tus hijos: 1 es lo normal."), 0.05, 10),
    "cuidados_mucho": (tr("Lo que te necesitan con mucho"), _G_RIT, "", 0.05, 10),
    "cuidado_inicial": (tr("Cuidado con el que llega un hijo"), _G_CUI, tr("De 0 a 100."), 0, 100),
    "carino_inicial": (tr("Cariño con el que llega"), _G_CUI, tr("De 0 a 100."), 0, 100),
    "cuidado_bajo": (tr("Por debajo de este cuidado, está descuidado"), _G_CUI, tr("Lo nota, y tu pareja también."), 0, 100),
    "pareja_ayuda_pct": (tr("Por ciento del cuidado que hace tu pareja si vivís juntos"), _G_CUI, "", 0, 100),
    "carino_dia": (tr("Cariño que se pierde cada día sin estar juntos"), _G_CUI, tr("A partir del segundo día."), 0, 100),
    "afinidad_descuido": (tr("Afinidad con tu pareja que se pierde por un descuido"), _G_CUI, "", 0, 100),
    "carino_descuido": (tr("Cariño que se pierde por un descuido"), _G_CUI, "", 0, 100),
    "colegio_desde": (tr("Hora desde la que se le lleva al colegio"), _G_COL, "", 0, 23),
    "colegio_hasta": (tr("Hora a la que empieza el colegio"), _G_COL, tr("Si nadie le ha llevado, no va."), 1, 24),
    "salida_desde": (tr("Hora a la que sale del colegio"), _G_COL, "", 0, 23),
    "salida_hasta": (tr("Hora hasta la que se le puede recoger"), _G_COL, "", 1, 24),
    "colegio_falta_cuidado": (tr("Cuidado que se pierde si no va al colegio"), _G_COL, "", 0, 100),
    "colegio_falta_carino": (tr("Cariño que se pierde si nadie le lleva o le recoge"), _G_COL, "", 0, 100),
    "medico_dias": (tr("Días entre una revisión del médico y la siguiente"), _G_COL, "", 1, 365),
    "medico_cuidado": (tr("Cuidado que se pierde si pasa el doble sin médico"), _G_COL, tr("Una cuarta parte cada día."), 0, 100),
    "cumple_olvido": (tr("Cariño que se pierde si se te pasa su cumpleaños"), _G_COL, "", 0, 100),
    "gasto_dias": (tr("Cada cuántos días se pagan la crianza y la pensión"), _G_DIN, "", 1, 60),
    "pension_hijo": (tr("Pensión de alimentos por hijo"), _G_DIN, tr("Si la custodia es de tu ex."), 0, 100000),
    "visita_minutos": (tr("Minutos que dura una tarde con tu hijo"), _G_DIN, tr("Cuando no vive contigo."), 0, 1440),
    "visita_carino": (tr("Cariño que da esa tarde"), _G_DIN, "", 0, 100),
    "peligro_estrellas": (tr("Nivel de búsqueda que pone en peligro a tus hijos"), _G_PEL, "", 1, 5),
    "peligro_estrellas_pts": (tr("Peligro que suma un día con esa búsqueda"), _G_PEL, "", 0, 1000),
    "peligro_detencion": (tr("Peligro que suma una detención"), _G_PEL, "", 0, 1000),
    "peligro_umbral": (tr("Peligro con el que intervienen los servicios sociales"), _G_PEL, tr("La primera vez avisan; la siguiente, se llevan a los niños unos días."), 1, 1000),
    "peligro_baja_dia": (tr("Peligro que se olvida cada día tranquilo"), _G_PEL, "", 0, 1000),
    "retirada_dias": (tr("Días que pasan fuera de casa"), _G_PEL, "", 1, 60),
    "pregunta_fama": (tr("Fama en la calle con la que te pregunta a qué te dedicas"), _G_PEL, "", 0, 1000),
    "pregunta_edad": (tr("Edad desde la que lo pregunta"), _G_PEL, "", 0, 17),
    "verdad_carino": (tr("Cariño al decirle la verdad"), _G_PEL, tr("Puede ser negativo."), -100, 100),
    "mentira_carino": (tr("Cariño al mentirle"), _G_PEL, "", -100, 100),
    "evasiva_carino": (tr("Cariño al cambiar de tema"), _G_PEL, "", -100, 100),
    "mentira_pillada_prob": (tr("Por ciento cada día de que descubra la mentira"), _G_PEL, "", 0, 100),
    "mentira_pillada_carino": (tr("Cariño que se pierde al descubrirla"), _G_PEL, "", 0, 100),
}
_DECIMALES = ("ritmo_rapido", "ritmo_lento", "cuidados_poco", "cuidados_mucho", "parto_horas", "imprevisto_poco", "imprevisto_mucho", "imprevisto_con_prob")
_H = "{n}, {o}, {el}, {lo} {y} {hijo}"
_FRASES = {
    "nombres_nino": (tr("Nombres de ejemplo de niño"), tr("Uno por línea: los propone Tabulador al ponerle nombre.")),
    "nombres_nina": (tr("Nombres de ejemplo de niña"), tr("Uno por línea.")),
    "frases_quiere": (tr("Tu pareja quiere"), "{n} {y} {pa}"), "frases_dudas": (tr("Tu pareja se lo piensa"), "{n} {y} {pa}"),
    "frases_no_quiere": (tr("Tu pareja no quiere hijos"), "{n} {y} {pa}"), "frases_pronto": (tr("Aún es pronto"), "{n} {y} {pa}"),
    "frases_propuesta": (tr("Tu pareja lo saca"), "{n}"),
    "frases_embarazo_pareja": (tr("La noticia: tu pareja está embarazada"), "{n}"), "frases_embarazo_tu": (tr("La noticia: estás embarazada"), "{n}"),
    "frases_imprevisto_pareja": (tr("La noticia sin buscarlo: tu pareja está embarazada"), "{n} {y} {pa}"),
    "frases_imprevisto_tu": (tr("La noticia sin buscarlo: estás embarazada"), "{n}"),
    "frases_rompe_aguas_pareja": (tr("Tu pareja se pone de parto"), "{n} {y} {horas}"), "frases_rompe_aguas_tu": (tr("Te pones de parto"), "{n} {y} {horas}"),
    "frases_parto_sin_ti": (tr("No llegaste al parto"), "{n}"), "frases_parto_ambulancia": (tr("La ambulancia te lleva al parto"), "{n}"),
    "frases_descuido_pareja": (tr("Tu pareja te lo reprocha"), _H + ", {pareja} {y} {pa}"), "frases_descuido_hijo": (tr("Tu hijo está descuidado"), _H),
    "frases_colegio_falta_pareja": (tr("Tu pareja le lleva al colegio"), _H + ", {pareja}"), "frases_colegio_falta": (tr("No va al colegio"), _H),
    "frases_recoger_falta_pareja": (tr("Tu pareja le recoge"), _H + ", {pareja}"), "frases_recoger_falta": (tr("Nadie le recoge"), _H),
    "frases_recordar_colegio": (tr("Hora del colegio"), _H + ", {hora}"), "frases_recordar_recoger": (tr("Hora de recogerle"), _H + ", {hora}"),
    "frases_cumple": (tr("Su cumpleaños"), _H + ", {anios}"), "frases_cumple_olvido": (tr("Se te pasó su cumpleaños"), _H),
    "frases_etapa_nino": (tr("Deja de ser un bebé"), _H), "frases_etapa_adolescente": (tr("Llega a la adolescencia"), _H),
    "frases_etapa_adulto": (tr("Se hace adulto"), _H),
    "frases_gasto": (tr("Los gastos de la semana"), "{euros}"), "frases_pension": (tr("La pensión de alimentos"), "{euros}"),
    "frases_aviso_servicios": (tr("Los servicios sociales avisan"), _H), "frases_retirada": (tr("Los servicios sociales se lo llevan unos días"), _H + ", {quien}"),
    "frases_vuelve": (tr("Vuelve a casa"), _H),
    "frases_separacion": (tr("Al separaros"), ""), "frases_custodia_compartida": (tr("Custodia compartida"), ""),
    "frases_custodia_pareja": (tr("Custodia para tu ex"), "{pareja}, {euros} {y} {dias}"),
    "frases_adopcion_lista": (tr("La adopción está lista"), _H), "frases_adopcion_retraso": (tr("Mal informe de la visita"), ""),
    "frases_visita": (tr("Una tarde con tu hijo"), _H), "frases_mentira_pillada": (tr("Descubre que le mentiste"), _H),
    "frases_visita_llegada_bebe": (tr("Te ve llegar a pasar la tarde: un bebé"), _H),
    "frases_visita_llegada_nino": (tr("Te ve llegar a pasar la tarde: un niño o una niña"), _H),
    "frases_visita_llegada_adolescente": (tr("Te ve llegar a pasar la tarde: adolescente"), _H),
    "frases_adopcion_a_casa": (tr("Os vais a casa con vuestro hijo adoptado"), _H),
    "frases_adopcion_a_casa_bebe": (tr("Os vais a casa con vuestro bebé adoptado"), _H),
    "frases_adopcion_a_casa_solo": (tr("Te vas a casa con tu hijo adoptado, sin la pareja"), _H),
    "frases_adopcion_a_casa_solo_bebe": (tr("Te vas a casa con tu bebé adoptado, sin la pareja"), _H),
    "frases_edad_gestar": (tr("Ya no se puede gestar por la edad"), ""),
}

_ETAPAS_ID = [("bebe", tr("bebé")), ("nino", tr("niño")), ("adolescente", tr("adolescente")), ("adulto", tr("adulto"))]
_ESPECIALES = [("colegio", tr("Llevarle al colegio: por la mañana, entre semana")), ("recoger", tr("Recogerle del colegio: por la tarde, desde cualquier sitio")),
               ("medico", tr("El médico: en el hospital")), ("hablar", tr("Hablar: lo que cuenta según su etapa, y la pregunta de a qué te dedicas")),
               ("cumple", tr("Su cumpleaños: solo ese día"))]


def _campos():
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    aj = familia.AJ
    for k, serie in aj._n.items():
        e, grupo, ayuda, minimo, maximo = _NUM[k]
        dec = k in _DECIMALES
        campos.append(c(k, e, "decimal" if dec else "entero", ayuda, minimo=minimo, maximo=maximo, grupo=grupo, defecto=serie if dec else int(serie)))
    for k in aj._l:
        e, huecos = _FRASES[k]
        ayuda = huecos if not huecos.startswith("{") else tr("Una por línea; se dice una al azar. Huecos: ") + huecos.replace("{y}", tr("y")) + "."
        campos.append(c(k, e, "textos", ayuda, grupo=tr("Nombres") if k.startswith("nombres") else tr("Frases")))
    return campos


ESQUEMAS = {
    "ajuste_familia": {"titulo": tr("Los hijos: números, frases y nombres"),
                       "resumen": lambda d: tr('Embarazo de {a} días, hasta {b} hijos').format(a=d.get("embarazo_dias", 9), b=d.get("max_hijos", 4)),
                       "campos": _campos()},
    "etapa_familia": {"titulo": tr("Etapa de un hijo"), "resumen": lambda d: tr('{n}: {d} días, de {a} a {b} años').format(n=d.get("nombre", "?"), d=d.get("dias", 0), a=d.get("edad_desde", 0), b=d.get("edad_hasta", 0)),
                      "campos": [
                          c("id", tr("Identificador"), req=True, ayuda=tr("bebe, nino, adolescente o adulto; los momentos y las frases de cambio de etapa usan estos. La última de la lista es para siempre.")),
                          c("nombre", tr("Nombre"), req=True, ayuda=tr("En minúscula y en masculino: bebé, niño.")),
                          c("nombre_f", tr("Nombre en femenino"), ayuda=tr("niña, adulta. Vacío, el mismo.")),
                          c("dias", tr("Días del juego que dura"), "decimal", tr("Con el ritmo normal. En la última no cuenta."), minimo=0, maximo=3650, defecto=5),
                          c("edad_desde", tr("Edad con la que empieza"), "entero", minimo=0, maximo=120, defecto=0),
                          c("edad_hasta", tr("Edad con la que acaba"), "entero", tr("Cada año cumplido es un cumpleaños."), minimo=0, maximo=120, defecto=0),
                          c("gasto_semana", tr("Lo que cuesta criarle cada semana"), "entero", tr("Pañales, comida, ropa y colegio. Con custodia compartida, la mitad."), minimo=0, maximo=100000, defecto=0),
                          c("cuidado_dia", tr("Cuidado que pierde cada día"), "decimal", tr("Lo que hay que reponer con los momentos."), minimo=0, maximo=100, defecto=10),
                          c("frases_charla", tr("Lo que cuenta al hablar con él"), "textos", tr("Una por línea; se dice una al azar. Huecos: ") + _H.replace("{y}", tr("y")) + "."),
                      ]},
    "momento_familia": {"titulo": tr("Momento con un hijo"), "resumen": lambda d: tr('{n}: {m} minutos').format(n=d.get("nombre", "?"), m=d.get("minutos", 0)),
                        "campos": [
                            c("id", tr("Identificador"), req=True),
                            c("nombre", tr("Cómo se dice en el menú"), req=True, ayuda=tr("Puede llevar {n}, el nombre: Jugar con {n}.")),
                            c("especial", tr("Lo lleva el juego"), "opcion", tr("Sin valor, es una escena corta en casa. Con valor, el juego decide cuándo y dónde se puede."), ops=_ESPECIALES),
                            c("etapas", tr("En qué etapas se puede"), "textos", tr("Identificadores de etapa, uno por línea: bebe, nino, adolescente o adulto.")),
                            c("minutos", tr("Minutos del juego que dura"), "entero", minimo=0, maximo=1440, defecto=30),
                            c("cuidado", tr("Cuidado que da"), "decimal", minimo=-100, maximo=100, defecto=10),
                            c("carino", tr("Cariño que da"), "decimal", minimo=-100, maximo=100, defecto=5),
                            c("coste", tr("Lo que cuesta"), "entero", minimo=0, maximo=100000, defecto=0),
                            c("sonido", tr("Sonido al empezar"), "ref", ref="sonido"),
                            c("ayuda", tr("Ayuda de F1"), "largo"),
                            c("opciones", tr("Lo que se elige antes"), "textos", tr("Uno por línea: a qué jugáis, qué cuento o qué regalo. Va en {opcion}. Vacío, no se elige nada.")),
                            c("frases", tr("Cómo empieza"), "textos", tr("Una por línea; se dice una al azar. Huecos: ") + _H.replace("{y}", tr("y")) + tr(" y {opcion}.")),
                            c("finales", tr("Cómo acaba"), "textos", tr("Una por línea; se dice una al azar. Huecos: ") + _H.replace("{y}", tr("y")) + tr(" y {opcion}.")),
                        ]},
}
SECCIONES = [("familia", tr("Los hijos: números, frases y nombres"), "ajuste_familia"),
             ("etapas_familia", tr("Los hijos: etapas"), "etapa_familia"),
             ("momentos_familia", tr("Los hijos: momentos con ellos"), "momento_familia")]

_CAMPO_PERSONA = c("hijos", tr("Qué piensa de tener hijos"), "opcion", tr("Sin valor, lo decide su carácter en cada partida (Los hijos: números)."),
                   ops=[("si", tr("Quiere tener hijos")), ("dudas", tr("Se lo piensa: hace falta que os vaya muy bien")), ("no", tr("No quiere hijos"))])


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    per = esquemas.get("persona")
    if per is not None and not any(x["k"] == "hijos" for x in per["campos"]):
        pos = next((k for k, x in enumerate(per["campos"]) if x["k"] == "desc"), len(per["campos"]))
        per["campos"].insert(pos + 1, dict(_CAMPO_PERSONA))
    pos = next((k for k, x in enumerate(secciones) if x[0] == "abogados_divorcio"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
