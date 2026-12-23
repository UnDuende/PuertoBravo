"""Esquema del editor para las mejoras del foro de la 1.8.3 (data/datos/foro_183.json): sacar a los tuyos detenidos
(juego/detenidos.py), la funeraria (juego/funeraria.py), el astillero y sus mejoras para tu barco (juego/astillero.py) y
el teatro y los conciertos, con sus salas y su cartelera (juego/espectaculos.py)."""
from juego.i18n import tr
from juego import astillero, detenidos, espectaculos, funeraria


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_G_ESPERA = tr("La espera y la fianza")
_G_LEALTAD = tr("La lealtad")
_G_ASALTO = tr("Los asaltos")
_G_ENTIERRO = tr("El entierro")
_G_GASOLEO = tr("El gasóleo y el remolque")
_G_PESCA = tr("La pesca y las obras")
_G_CARTELERA = tr("La cartelera y la taquilla")
_G_FUNCION = tr("La función")

# clave: (etiqueta, grupo, ayuda, mínimo, máximo)
_NUMEROS = {
    "detenidos_banda": {
        "espera_min": (tr("Días que pasa dentro si nadie hace nada, como poco"), _G_ESPERA, "", 1, 365),
        "espera_max": (tr("Y como mucho"), _G_ESPERA, "", 1, 365),
        "traslado_dias": (tr("Días hasta que lo trasladan a la prisión"), _G_ESPERA, tr("Ese día se puede asaltar el furgón; antes, la comisaría."), 0, 60),
        "fianza_base": (tr("Fianza de un novato"), _G_ESPERA, "", 0, 10000000),
        "fianza_nivel": (tr("Fianza de más por cada nivel de rango"), _G_ESPERA, "", 0, 10000000),
        "fianza_pct_prision": (tr("Fianza en la prisión, por ciento de la de la comisaría"), _G_ESPERA, "", 1, 1000),
        "abogado_pct": (tr("Honorarios del abogado, por ciento de lo que cobra en un juicio"), _G_ESPERA, tr("Los abogados son los del juicio y la cárcel."), 0, 1000),
        "oficio_pct": (tr("Espera que queda con el abogado de oficio, por ciento"), _G_ESPERA, "", 0, 100),
        "libera_lealtad": (tr("Lealtad que gana al sacarle con la fianza o un abogado"), _G_LEALTAD, "", 0, 100),
        "libera_banda": (tr("Lealtad que gana el resto de la banda"), _G_LEALTAD, "", 0, 100),
        "rescate_lealtad": (tr("Lealtad que gana al sacarle a tiros"), _G_LEALTAD, "", 0, 100),
        "rescate_banda": (tr("Lealtad que gana el resto de la banda al sacarle a tiros"), _G_LEALTAD, "", 0, 100),
        "abandono_lealtad": (tr("Lealtad que pierde si sale sin que nadie hiciera nada"), _G_LEALTAD, "", 0, 100),
        "abandono_banda": (tr("Lealtad que pierde el resto de la banda"), _G_LEALTAD, "", 0, 100),
        "se_va_lealtad": (tr("Lealtad por debajo de la cual, al salir así, se va de la banda"), _G_LEALTAD, tr("Con cero, nadie se va."), 0, 100),
        "rescate_fama": (tr("Fama en la calle por sacarle a tiros"), _G_LEALTAD, "", 0, 100),
        "furgon_agentes": (tr("Agentes que escoltan el furgón"), _G_ASALTO, "", 1, 20),
        "furgon_busqueda": (tr("Nivel de búsqueda después del furgón"), _G_ASALTO, "", 1, 5),
        "furgon_minutos": (tr("Minutos para llegar antes que el furgón"), _G_ASALTO, "", 1, 60),
        "comisaria_agentes": (tr("Agentes de guardia en la comisaría"), _G_ASALTO, tr("Dos de ellos, con escopeta."), 1, 30),
        "comisaria_busqueda": (tr("Nivel de búsqueda después de la comisaría"), _G_ASALTO, "", 1, 5),
    },
    "funeraria": {
        "precio": (tr("Lo que cuesta el entierro"), _G_ENTIERRO, "", 0, 10000000),
        "plazo_dias": (tr("Días que tiene la banda paciencia para que le despidas"), _G_ENTIERRO, "", 1, 365),
        "banda_lealtad": (tr("Lealtad que gana cada uno de la banda con el entierro"), _G_ENTIERRO, "", 0, 100),
        "olvido_lealtad": (tr("Lealtad que pierde cada uno si nadie le despide"), _G_ENTIERRO, "", 0, 100),
        "animo": (tr("Ánimo que da despedirle"), _G_ENTIERRO, "", 0, 100),
        "venganza_fama": (tr("Fama por prometer que no quedará así"), _G_ENTIERRO, "", 0, 100),
        "horas": (tr("Horas que dura"), _G_ENTIERRO, "", 0, 24),
        "seg_corto": (tr("Segundos de un momento corto"), _G_ENTIERRO, "", 1, 60), "seg_medio": (tr("Segundos de un momento normal"), _G_ENTIERRO, "", 1, 60),
        "seg_largo": (tr("Segundos de un momento largo"), _G_ENTIERRO, "", 1, 60),
    },
    "astillero": {
        "deposito_base": (tr("Litros de gasóleo de cualquier barco"), _G_GASOLEO, tr("Más lo que sume su resistencia. Solo cuenta jugando con combustible."), 0, 10000),
        "deposito_por_salud": (tr("Litros de más por cada punto de resistencia del barco"), _G_GASOLEO, "", 0, 100),
        "precio_litro": (tr("Precio del litro de gasóleo"), _G_GASOLEO, "", 0, 100),
        "remolque_precio": (tr("Lo que cuesta el remolque de Salvamento"), _G_GASOLEO, "", 0, 1000000),
        "remolque_litros": (tr("Litros que te dejan al remolcarte"), _G_GASOLEO, "", 0, 10000),
        "sonar_peces_pct": (tr("Cuánto más salen los peces de más valor con el sonar, por ciento"), _G_PESCA, "", 0, 1000),
        "obra_horas": (tr("Horas que tarda cada mejora"), _G_PESCA, "", 0, 48),
        "reparar_base": (tr("Lo que cuesta como mínimo reparar un barco"), _G_PESCA, "", 0, 1000000),
        "reparar_pct": (tr("Lo que cuesta reparar un barco destrozado, por ciento de su precio"), _G_PESCA, tr("Con medio casco, la mitad. Si sabes mecánica, menos."), 0, 1000),
        "reparar_horas": (tr("Horas que tarda la reparación de un barco"), _G_PESCA, "", 0, 48),
    },
    "espectaculos": {
        "plan_dias": (tr("Días por delante que se ven en la cartelera y se puede quedar"), _G_CARTELERA, "", 1, 60),
        "cita_antes": (tr("Minutos antes de la función que se queda en la puerta"), _G_CARTELERA, "", 0, 240),
        "taquilla_antes": (tr("Minutos antes de la función que abre la taquilla"), _G_CARTELERA, "", 0, 1440),
        "tarde_max": (tr("Minutos después de empezar que aún se puede entrar"), _G_CARTELERA, "", 0, 240),
        "viene_pct": (tr("Probabilidad de que un amigo venga, por ciento"), _G_CARTELERA, "", 0, 100),
        "animo": (tr("Ánimo que da una función de serie"), _G_FUNCION, tr("Cada función puede decir el suyo."), 0, 100),
        "afinidad": (tr("Relación que gana tu pareja o quien va contigo"), _G_FUNCION, "", 0, 100),
        "amistad": (tr("Amistad que gana un amigo"), _G_FUNCION, "", 0, 100),
        "bar_precio": (tr("Lo que cuesta algo en el bar del intermedio"), _G_FUNCION, tr("Con cero, no hay bar."), 0, 1000),
        "bis_pct": (tr("Probabilidad de que hagan un bis, por ciento"), _G_FUNCION, tr("El doble si te pones en pie a aplaudir."), 0, 100),
        "seg_corto": (tr("Segundos de un momento corto"), _G_FUNCION, "", 1, 60), "seg_medio": (tr("Segundos de un momento normal"), _G_FUNCION, "", 1, 60),
        "seg_largo": (tr("Segundos de un momento largo"), _G_FUNCION, "", 1, 60),
    },
}
_FRASES = {
    "detenidos_banda": {
        "frases_aviso": (tr("El aviso al móvil al detenerle"), "{n}, {comisaria}, {fianza} y {traslado}"),
        "frases_traslado_hoy": (tr("Hoy le trasladan"), "{n} y {comisaria}"), "frases_trasladado": (tr("Ya está en la prisión"), "{n}"),
        "frases_traslado_perdido": (tr("Te lo has perdido y el furgón sale mañana"), "{n} y {comisaria}"),
        "frases_fianza": (tr("Pagas la fianza y sale"), "{n}"), "frases_abogado": (tr("Un abogado de pago coge el caso"), "{n} y {abogado}"),
        "frases_oficio": (tr("La abogada de oficio coge el caso"), "{n}"), "frases_sale_espera": (tr("Sale sin que nadie hiciera nada"), "{n}"),
        "frases_sale_ayuda": (tr("Sale gracias a su abogado"), "{n}"), "frases_se_va": (tr("Sale tan quemado que se va"), "{n}"),
        "frases_furgon": (tr("Empieza el asalto al furgón"), "{n}, {comisaria}, {lugar} y {minutos}"), "frases_furgon_para": (tr("El furgón se para"), ""),
        "frases_comisaria": (tr("Empieza el asalto a la comisaría"), "{n} y {comisaria}"), "frases_rescate": (tr("Le sacáis a tiros"), "{n}"),
        "frases_banda_alegra": (tr("La banda lo celebra"), ""), "frases_banda_dolida": (tr("La banda toma nota de que le dejaste tirado"), "{n}"),
    },
    "funeraria": {
        "frases_cae": (tr("Cae uno de los tuyos"), "{n}"), "frases_coche": (tr("Llega el coche fúnebre"), "{n}"), "frases_banda": (tr("Llega la banda"), "{cuantos}"),
        "frases_palabras": (tr("Te toca decir unas palabras"), "{n}"), "frases_recordar": (tr("Le recuerdas"), "{n}"), "frases_venganza": (tr("Prometes que no quedará así"), "{n}"),
        "frases_callar": (tr("Guardas silencio"), "{n}"), "frases_flores": (tr("Las flores"), ""), "frases_tierra": (tr("La tierra"), ""), "frases_fin": (tr("Se acaba el entierro"), ""),
        "frases_olvido": (tr("Nadie le ha despedido"), "{n}"),
    },
    "astillero": {
        "lugares": (tr("Náuticas que tienen astillero"), tr("Un identificador de lugar por línea. Una náutica también lo tiene si en el mapa lleva astillero")),
        "frases_entrar": (tr("Al entrar en el astillero"), ""), "frases_montada": (tr("Una mejora montada"), "{barco}, {mejora}, {nivel} y {hora}"),
        "frases_lleno": (tr("Se llena el depósito"), "{barco}, {litros} y {euros}"), "frases_seco": (tr("Te quedas sin gasóleo en el mar"), ""),
        "frases_remolque": (tr("El remolque de Salvamento"), "{lugar} y {litros}"), "frases_sonar": (tr("El sonar encuentra peces"), ""),
        "frases_reparado": (tr("Un barco reparado"), "{barco} y {hora}"),
    },
    "espectaculos": {
        "frases_taquilla": (tr("La taquilla"), "{sala}, {funcion} y {hora}"), "frases_publico": (tr("Entras en la sala"), "{sala}"),
        "frases_aire_libre": (tr("Entras en una sala al aire libre"), "{sala}"), "frases_luces": (tr("Se apagan las luces"), ""), "frases_telon": (tr("Se abre el telón"), ""),
        "frases_afinan": (tr("Los músicos afinan"), ""), "frases_salen": (tr("Salen los artistas"), "{quien}"), "frases_intermedio": (tr("El intermedio"), ""),
        "frases_bar": (tr("Tomas algo en el bar"), ""), "frases_vuelve": (tr("Sigue la función"), ""), "frases_final": (tr("El final: cómo lo celebras"), "{funcion}"),
        "frases_ovacion": (tr("Una ovación"), ""), "frases_aplauso": (tr("Un aplauso"), ""), "frases_bis": (tr("El bis"), "{bis}"),
        "frases_sales": (tr("Sales de la sala"), "{sala} y {hora}"), "frases_sales_antes": (tr("Te vas antes de que acabe"), ""),
        "frases_comp": (tr("Quien va contigo, durante la función"), "{n}"), "frases_comp_final": (tr("Quien va contigo, a la salida"), "{n}"),
        "frases_comp_no": (tr("Un amigo no puede venir"), "{n}"), "frases_comp_viene": (tr("Un amigo se apunta"), "{n}"),
        "frases_cita_puerta": (tr("Tu cita te espera en la puerta"), "{n}, {sala}, {funcion} y {hora}"),
        "frases_sin_funcion": (tr("Hoy no hay función para la cita"), "{cuando}"), "frases_sin_cartelera": (tr("No hay nada en la cartelera"), ""),
    },
}
_MODULOS = {"detenidos_banda": detenidos.AJ, "funeraria": funeraria.AJ, "astillero": astillero.AJ, "espectaculos": espectaculos.AJ}
_TITULOS = {"detenidos_banda": tr("Los tuyos detenidos: números y frases"), "funeraria": tr("La funeraria: números y frases"),
            "astillero": tr("El astillero: números y frases"), "espectaculos": tr("Teatro y conciertos: números y frases")}


def _campos(seccion):
    aj = _MODULOS[seccion]
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, grupo, ayuda, minimo, maximo = _NUMEROS[seccion][k]
        entero = float(serie).is_integer() and float(minimo).is_integer() and float(maximo).is_integer()
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=grupo, defecto=int(serie) if entero else serie))
    for k in aj._l:
        e, huecos = _FRASES[seccion][k]
        ayuda = (tr("Una por línea; se dice una al azar. ") + (tr("Huecos: ") + huecos + "." if huecos.startswith("{") else huecos + "." if huecos else "")).strip()
        campos.append(c(k, e, "textos", ayuda, grupo=tr("Frases")))
    return campos


EFECTOS = [("blindaje", tr("Casco: aguanta más golpes")), ("motor", tr("Motor: más velocidad punta y aceleración")), ("turbo", tr("Hélice: mucha más aceleración")),
           ("deposito", tr("Depósito: más litros de gasóleo")), ("sonar", tr("Sonar: los peces pican antes y mejores")),
           ("luces", tr("Luces: de noche, las balizas se oyen más lejos")), ("bodega", tr("Bodega: el pescado vale más"))]
TIPOS = [("teatro", tr("Teatro")), ("concierto", tr("Concierto"))]
GENEROS = [("comedia", tr("comedia")), ("drama", tr("drama")), ("musical", tr("musical")), ("pop", tr("concierto de pop")), ("rock", tr("concierto de rock")),
           ("flamenco", tr("flamenco")), ("clasica", tr("música clásica")), ("opera", tr("ópera"))]

ESQUEMAS = {
    "ajuste_detenidos_banda": {"titulo": _TITULOS["detenidos_banda"], "resumen": lambda d: tr('fianza desde {get} euros').format(get=d.get("fianza_base", 600)),
                               "campos": _campos("detenidos_banda")},
    "ajuste_funeraria": {"titulo": _TITULOS["funeraria"], "resumen": lambda d: tr('el entierro, {get} euros').format(get=d.get("precio", 1500)), "campos": _campos("funeraria")},
    "ajuste_astillero": {"titulo": _TITULOS["astillero"], "resumen": lambda d: tr('gasóleo a {get} euros el litro').format(get=d.get("precio_litro", 1.9)), "campos": _campos("astillero")},
    "mejora_barco": {"titulo": tr("Mejora del astillero"), "resumen": lambda d: tr('{n}: {p} euros').format(n=d.get("nombre", "?"), p=d.get("precio", 0)), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Va guardado con cada barco: si lo cambias, los barcos que ya la llevan la pierden.")),
        c("nombre", tr("Nombre"), req=True),
        c("efecto", tr("Qué hace"), "opcion", tr("Lo que cambia al navegar: el mismo efecto que las mejoras del taller en los coches, o uno propio del barco."), ops=EFECTOS, req=True, defecto="motor"),
        c("niveles", tr("Niveles"), "entero", minimo=1, maximo=10, defecto=2),
        c("por_nivel", tr("Cuánto da cada nivel, por ciento"), "decimal", minimo=0, maximo=1000, defecto=10),
        c("precio", tr("Precio del primer nivel"), "entero", tr("Cada nivel cuesta lo de este por el número del nivel."), minimo=0, maximo=10000000, defecto=1000),
        c("sonido", tr("Sonido al montarla"), "texto", tr("El nombre de un sonido del juego, como helice_montar, casco_lijado, ecosonda, foco_barco o bodega_cierre.")),
        c("desc", tr("Qué es"), "largo", tr("Se oye con F1 en el astillero."))]},
    "ajuste_espectaculos": {"titulo": _TITULOS["espectaculos"], "resumen": lambda d: tr('cartelera de {get} días').format(get=d.get("plan_dias", 7)), "campos": _campos("espectaculos")},
    "sala_espectaculo": {"titulo": tr("Sala de teatro o de conciertos"), "resumen": lambda d: str(d.get("nombre") or d.get("lugar", "?")), "campos": [
        c("id", tr("Identificador"), req=True),
        c("lugar", tr("Lugar del mapa"), "ref", tr("Un lugar que ya está en el mapa: un cine o una taberna. Al entrar, su taquilla y su cartelera."), ref="lugar", req=True),
        c("nombre", tr("Nombre"), "texto", tr("Vacío, el del lugar.")),
        c("aire_libre", tr("Al aire libre"), "si_no", tr("Cambia cómo se cuenta la llegada: sillas de tijera y la brisa del mar."))]},
    "funcion_espectaculo": {"titulo": tr("Función de teatro o concierto"), "resumen": lambda d: tr('{t}, {h}').format(t=d.get("titulo", "?"), h=d.get("hora", "")), "campos": [
        c("id", tr("Identificador"), req=True), c("titulo", tr("Título"), req=True),
        c("sala", tr("Sala"), "ref", ref="sala_espectaculo", req=True),
        c("tipo", tr("Tipo"), "opcion", tr("Teatro o concierto: para los planes de Vida social de ir al teatro o a un concierto."), ops=TIPOS, req=True, defecto="teatro"),
        c("genero", tr("Género"), "opcion", tr("Decide la música y el público que suenan en cada parte."), ops=GENEROS, req=True, defecto="comedia"),
        c("quien", tr("Quién actúa"), "texto", tr("Con su artículo si lo lleva: la compañía Los Cómicos del Muelle. Vacío, nadie en particular.")),
        c("dias", tr("Días de la semana"), "textos", tr("Uno por línea: lunes, martes, miércoles, jueves, viernes, sábado o domingo. Vacío, todos.")),
        c("hora", tr("Hora"), "texto", tr("Como 20:30."), defecto="21:00"),
        c("horas", tr("Horas que dura"), "decimal", minimo=0.5, maximo=8, defecto=2),
        c("precio", tr("Precio de la entrada"), "entero", minimo=0, maximo=100000, defecto=20),
        c("animo", tr("Ánimo que da"), "decimal", minimo=0, maximo=100, defecto=8),
        c("desc", tr("De qué va"), "largo", tr("Se oye con F1 en la taquilla y en la cartelera.")),
        c("partes", tr("Las partes de la función"), "textos", tr("Una por línea, en orden: lo que pasa en el escenario. Con cuatro o más, hay intermedio a la mitad."), req=True),
        c("intermedio", tr("Con intermedio"), "si_no"),
        c("bis", tr("El bis"), "texto", tr("Lo que tocan o hacen si el público pide otra. Vacío, no hay bis."))]},
}
SECCIONES = [("detenidos_banda", _TITULOS["detenidos_banda"], "ajuste_detenidos_banda"), ("funeraria", _TITULOS["funeraria"], "ajuste_funeraria"),
             ("astillero", _TITULOS["astillero"], "ajuste_astillero"), ("mejoras_barco", tr("Mejoras del astillero"), "mejora_barco"),
             ("espectaculos", _TITULOS["espectaculos"], "ajuste_espectaculos"), ("salas_espectaculo", tr("Salas de teatro y conciertos"), "sala_espectaculo"),
             ("funciones", tr("Funciones de teatro y conciertos"), "funcion_espectaculo")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    act = esquemas.get("actividad")                              # un plan de Vida social puede ser ir al teatro o a un concierto
    if act is not None and not any(x["k"] == "espectaculo" for x in act["campos"]):
        act["campos"].append(c("espectaculo", tr("Ir al teatro o a un concierto"), "opcion",
                               tr("Con teatro o concierto, se queda para una función de la cartelera de ese tipo, en la puerta un rato antes, y se vive en la sala."),
                               ops=TIPOS))
    pos = next((k for k, x in enumerate(secciones) if x[0] == "abogados_divorcio"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
