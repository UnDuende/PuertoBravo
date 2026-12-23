"""Esquema del editor para las tiendas y la casa (tiendas_casa.json): la cesta de las tiendas de ropa (cesta_ropa.py), el
calzado que se gasta (ropa_usada.py), cocinar por pasos (cocina_pasos.py), limpiar la casa (casa_limpia.py), los sitios que
no te dejan entrar con mala pinta (puerta_sucio.py) y la comida por la ventanilla del coche (ventanilla_comida.py)."""
from juego.i18n import tr
from juego import casa_limpia, cesta_ropa, cocina_pasos, puerta_sucio, ropa_usada, ventanilla_comida


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_PCT = tr("De 0 a 100.")
_SEG = tr("En segundos de verdad. El tiempo de más de Accesibilidad los estira.")
_UNA = tr("Con cero, no pasa.")
# por sección: {clave: (etiqueta, ayuda, mínimo, máximo)}
_NUM = {
    "calzado_gasto": {
        "por_km": (tr("Desgaste del calzado por kilómetro andado"), _PCT + " " + tr("Con la ropa en suave, la mitad."), 0, 100),
        "por_dia": (tr("Desgaste del calzado por día"), _PCT, 0, 100),
        "lluvia": (tr("Por cuánto se multiplica al andar con lluvia"), "", 0.1, 20),
        "inservible": (tr("Desde qué desgaste queda inservible"), tr("La ropa y el calzado, solo con Ropa sucia y olor en realista."), 1, 100),
        "roto_andar": (tr("Lo rápido que andas con el calzado inservible"), tr("1 es lo normal; 0,9, una décima parte más despacio."), 0.1, 1),
    },
    "cocina_pasos": {
        "cortes": (tr("Cuántas veces hay que cortar"), "", 1, 50),
        "segundos_cortar": (tr("Tiempo para cortar, con los pasos completos"), _SEG, 1, 120),
        "pizcas_max": (tr("Pizcas de sal que puede pedir una receta, como mucho"), "", 1, 20),
        "fuego_freir": (tr("El fuego que pide lo de sartén"), tr("1 bajo, 2 medio, 3 fuerte."), 1, 3),
        "fuego_hervir": (tr("El fuego que pide lo de olla"), tr("1 bajo, 2 medio, 3 fuerte."), 1, 3),
        "segundos_fuego": (tr("Tiempo para elegir el fuego"), _SEG, 1, 120),
        "segundos_sazonar": (tr("Tiempo para echar la sal"), _SEG, 1, 120),
        "punto_minimo": (tr("Lo que tarda en estar en su punto, como poco"), tr("En segundos de verdad."), 1, 120),
        "punto_maximo": (tr("Lo que tarda en estar en su punto, como mucho"), tr("En segundos de verdad."), 1, 120),
        "margen_punto": (tr("Margen para sacarlo perfecto tras el aviso"), _SEG, 0.2, 60),
        "se_quema": (tr("Cuánto tarda en quemarse tras el aviso"), _SEG, 0.2, 120),
    },
    "casa_limpia": {
        "suave": (tr("Por cuánto se multiplica la suciedad en suave"), "", 0.01, 10),
        "realista": (tr("Por cuánto se multiplica la suciedad en realista"), "", 0.01, 10),
        "limpio_hasta": (tr("Hasta qué suciedad está reluciente"), _PCT, 1, 100),
        "se_nota": (tr("Desde qué suciedad se nota"), _PCT, 1, 100),
        "sucia": (tr("Desde qué suciedad está hecha un desastre"), _PCT, 1, 100),
        "animo_sucia": (tr("Ánimo que quita entrar en una casa hecha un desastre"), tr("Una vez al día.") + " " + _UNA, 0, 100),
        "animo_limpia": (tr("Ánimo que da dejar la casa en orden"), tr("Una vez al día.") + " " + _UNA, 0, 100),
        "pareja_sucia": (tr("Afinidad que pierde quien vive contigo cada día con la casa hecha un desastre"), tr("Solo en realista.") + " " + _UNA, 0, 100),
        "pareja_limpia": (tr("Afinidad que gana quien vive contigo cuando dejas la casa en orden"), tr("Una vez al día.") + " " + _UNA, 0, 100),
        "servicio_minimo": (tr("Lo que cobra la empresa de limpieza por venir"), tr("En euros."), 0, 100000),
        "servicio_por_punto": (tr("Lo que cobra de más por cada punto de suciedad de cada tarea"), tr("En euros."), 0, 1000),
        "servicio_horas": (tr("Horas que tarda la empresa"), "", 0, 24),
    },
    "ventanilla_comida": {
        "aguanta_dias": (tr("Días que aguanta lo que pides"), tr("Con cero, caduca esa misma noche."), 0, 30),
        "recargo_pct": (tr("Lo que cuesta de más por la ventanilla, por ciento"), "", 0, 500),
    },
}
# por sección: {clave: (etiqueta, huecos)} para las frases; las demás listas, en _LISTAS
_FRASES = {
    "cesta_ropa": {
        "frases_echar": (tr("Echar algo a la cesta"), "{cosa}"), "frases_quitar": (tr("Quitarlo de la cesta"), "{cosa}"),
        "frases_pagar": (tr("Pagar la cesta"), "{euros}"), "frases_dejar": (tr("Dejar la cesta y salir"), ""),
    },
    "calzado_gasto": {
        "frases_gastado": (tr("El calzado ya está muy gastado"), ""), "frases_roto_prendas": (tr("La ropa que llevas queda inservible"), "{prenda}"),
        "frases_roto_calzado": (tr("El calzado que llevas queda inservible"), "{prenda}"), "frases_suelas": (tr("Suelas nuevas en los arreglos de costura"), "{prenda}"),
    },
    "cocina_pasos": {
        "frases_bien": (tr("Un paso bien hecho"), ""), "frases_mal": (tr("Un paso mal hecho"), ""), "frases_dejar": (tr("Dejar la receta a medias"), ""),
    },
    "casa_limpia": {
        "frases_sucia": (tr("Entrar en una casa hecha un desastre"), ""), "frases_ordenada": (tr("Dejar la casa en orden"), ""),
        "frases_servicio": (tr("Viene la empresa de limpieza"), "{euros}"), "frases_pareja": (tr("Se queja quien vive contigo"), "{n}"),
        "frases_pareja_limpia": (tr("Te lo agradece quien vive contigo"), "{n}"),
    },
    "puerta_sucio": {
        "frases_olor": (tr("No entras por el olor"), ""), "frases_mancha": (tr("No entras por una mancha"), "{mancha}"), "frases_gastada": (tr("No entras por la ropa gastada"), ""),
    },
    "ventanilla_comida": {
        "frases_saludo": (tr("Te atienden en la ventanilla"), ""), "frases_servir": (tr("Te dan la bolsa"), ""),
    },
}
_PASOS_TXT = tr("Uno por línea, en el orden en que se hacen: cortar, fuego, sazonar y punto.")
# {clave: (etiqueta, tipo, ayuda, a qué hace referencia)}
_LISTAS = {
    "pasos_no": (tr("Pasos de las recetas sin fuego"), "textos", tr("Uno por línea: cortar y sazonar."), None),
    "pasos_freir": (tr("Pasos de lo de sartén"), "textos", _PASOS_TXT, None),
    "pasos_hervir": (tr("Pasos de lo de olla"), "textos", _PASOS_TXT, None),
    "sonidos_sal": (tr("Cómo suena echar sal"), "refs", "", "sonido"),
    "sonidos_punto": (tr("Cómo suena cuando está en su punto"), "refs", "", "sonido"),
    "sonidos_abrir": (tr("Cómo suena abrirse la ventanilla"), "refs", "", "sonido"),
    "sonidos_dar": (tr("Cómo suena pagar y que te den la bolsa"), "refs", "", "sonido"),
    "sonidos_cerrar": (tr("Cómo suena cerrarse la ventanilla"), "refs", "", "sonido"),
    "tipos_suave": (tr("Tipos de lugar que se fijan en cómo vas, en suave y en realista"), "textos",
                    tr("Uno por línea, con su identificador: joyeria, casino, club... Los restaurantes caros se cuentan solos."), None),
    "tipos_realista": (tr("Tipos de lugar que se fijan solo en realista"), "textos", tr("Uno por línea, con su identificador: concesionario, cine..."), None),
    "lugares_siempre": (tr("Lugares sueltos que también se fijan"), "textos", tr("Uno por línea, con su identificador. Escribe ninguno si no hay."), None),
    "lugares_nunca": (tr("Lugares que nunca se fijan"), "textos", tr("Uno por línea, con su identificador. Escribe ninguno si no hay."), None),
}


def _campos(seccion, aj):
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, ayuda, minimo, maximo = _NUM[seccion][k]
        entero = all(float(x).is_integer() for x in (serie, minimo, maximo))
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=tr("Números"), defecto=int(serie) if entero else serie))
    for k in aj._l:
        if k in _LISTAS:
            e, tipo, ayuda, ref = _LISTAS[k]
            extra = {"ref": ref} if ref else {}
            campos.append(c(k, e, tipo, ayuda or tr("Uno o varios sonidos del juego o de tu mod: suena uno al azar."), grupo=tr("Sonidos") if ref else tr("Listas"), **extra))
            continue
        e, huecos = _FRASES[seccion][k]
        campos.append(c(k, e, "textos", tr("Una por línea; se dice una al azar. ") + ((tr("Huecos: ") + huecos + ". ") if huecos else "")
                        + tr("[o|a] cambia con tu protagonista."), grupo=tr("Frases")))
    return campos


_TAREA = [
    c("id", tr("Identificador"), req=True, ayuda=tr("Una palabra en minúscula: barrer, fregar...")),
    c("nombre", tr("Nombre"), req=True, ayuda=tr("Como sale en el menú: Barrer el suelo.")),
    c("por_dia", tr("Suciedad que coge cada día"), "decimal", tr("De 0 a 100, en realista; en suave, la mitad."), minimo=0, maximo=100, defecto=10),
    c("minutos", tr("Minutos que lleva hacerla"), "entero", "", minimo=0, maximo=600, defecto=15),
    c("cerrada", tr("También se ensucia en una casa cerrada"), "si_no", tr("El polvo se posa aunque no vayas. Lo demás solo se ensucia en la casa en la que estás.")),
    c("frase", tr("Lo que se dice al hacerla"), ayuda=tr("[o|a] cambia con tu protagonista.")),
    c("sonido", tr("Cómo suena"), "ref", ref="sonido"),
]
_MODULOS = (("cesta_ropa", cesta_ropa.AJ, tr("La cesta de las tiendas de ropa: frases")),
            ("calzado_gasto", ropa_usada.AJC, tr("El calzado que se gasta y lo inservible")),
            ("cocina_pasos", cocina_pasos.AJ, tr("Cocinar por pasos: números, pasos y frases")),
            ("casa_limpia", casa_limpia.AJ, tr("Limpiar la casa: números y frases")),
            ("puerta_sucio", puerta_sucio.AJ, tr("Los sitios que no te dejan entrar con mala pinta")),
            ("ventanilla_comida", ventanilla_comida.AJ, tr("La comida desde el coche: números y frases")))

ESQUEMAS = {"ajuste_" + s: {"titulo": titulo, "campos": _campos(s, aj)} for s, aj, titulo in _MODULOS}
ESQUEMAS["tarea_casa"] = {"titulo": tr("Tarea de limpiar la casa"), "resumen": lambda d: tr("{n} ({i})").format(n=d.get("nombre", "?"), i=d.get("id", "?")), "campos": _TAREA}
SECCIONES = [(s, titulo, "ajuste_" + s) for s, _, titulo in _MODULOS]
SECCIONES.insert(4, ("tareas_casa", tr("Limpiar la casa: las tareas"), "tarea_casa"))


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "ropa_olor"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
