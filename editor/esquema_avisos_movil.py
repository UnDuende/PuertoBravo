"""Esquema del editor para el móvil y sus avisos (data/datos/avisos_movil.json): los últimos movimientos del dinero y sus
conceptos (juego/dinero_movimientos.py), los niveles de los avisos (juego/avisar.py), lo que espera respuesta
(juego/por_contestar.py) y los perfiles de juego (juego/perfil_juego.py)."""
from juego import avisar, dinero_movimientos, por_contestar
from juego.i18n import tr


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_SEG = tr("En segundos de verdad.")
# clave: (etiqueta, ayuda, mínimo, máximo)
_NUM = {
    "guardados": (tr("Movimientos que se guardan"), tr("Los más antiguos se van."), 5, 1000),
    "espera": (tr("Lo que se espera a que el juego diga el gasto"), _SEG, 0.5, 30),
    "aviso_min": (tr("Desde cuántos euros se dice un gasto callado"), "", 0, 100000),
    "aviso_repetir": (tr("Lo que tarda en repetirse el mismo aviso"), _SEG, 0, 3600),
    "aviso_juntos": (tr("Cuántos gastos se dicen juntos"), tr("Los demás se resumen en una frase."), 1, 20),
    "frase_max": (tr("Letras del motivo que se guarda"), "", 20, 1000),
    "mirar_cada": (tr("Cada cuánto se mira si hay algo nuevo que contestar"), _SEG, 0.5, 60),
    "fiesta_minutos": (tr("Lo que falta para la cita al aceptar ir a una fiesta"), tr("En minutos del juego."), 10, 600),
    "rechazar_cumple": (tr("Confianza que pierde quien te alquila si no vas a su cumpleaños y se lo dices"), tr("Faltar sin avisar cuesta más."), 0, 100),
    "rechazar_pareja": (tr("Afinidad que baja al decirle que no a lo que te pide quien vive contigo"), tr("Olvidarlo cuesta más."), 0, 100),
    "volumen": (tr("Volumen de los avisos importantes"), tr("De 0 a 1."), 0.05, 1),
    "urgente_grave": (tr("Urgente: fuerza del motor grave del mando"), tr("De 0 a 1."), 0, 1), "urgente_agudo": (tr("Urgente: fuerza del motor agudo del mando"), tr("De 0 a 1."), 0, 1),
    "urgente_ms": (tr("Urgente: lo que vibra"), tr("En milisegundos."), 0, 3000),
    "contestar_grave": (tr("Por contestar: fuerza del motor grave del mando"), tr("De 0 a 1."), 0, 1), "contestar_agudo": (tr("Por contestar: fuerza del motor agudo del mando"), tr("De 0 a 1."), 0, 1),
    "contestar_ms": (tr("Por contestar: lo que vibra"), tr("En milisegundos."), 0, 3000),
}
_FRASES = {
    "frases_sin_decir": (tr("Un gasto que nadie había dicho"), "{euros}, {motivo}"), "frases_mas_sin_decir": (tr("Cuando hay más gastos callados de los que se dicen"), ""),
    "frases_donde": (tr("Dónde se contesta lo que te acaban de pedir"), ""), "frases_fiesta_si": (tr("Aceptar ir a la fiesta"), "{n}, {lugar}"),
    "frases_fiesta_no": (tr("Decir que no a la fiesta"), "{n}"), "frases_cumple_si": (tr("Decir que irás al cumpleaños"), "{n}, {casa}"),
    "frases_cumple_no": (tr("Decir que no puedes ir al cumpleaños"), "{n}"), "frases_pareja_no": (tr("Decirle que no a quien vive contigo"), "{n}"),
}


def _campos(aj):
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, ayuda, minimo, maximo = _NUM.get(k)
        entero = float(serie).is_integer() and float(minimo).is_integer()
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=tr("Números"), defecto=int(serie) if entero else serie))
    for k in aj._l:
        e, huecos = _FRASES[k]
        campos.append(c(k, e, "textos", tr("Una por línea; se dice una al azar. ") + ((tr("Huecos: ") + huecos + ". ") if huecos else ""), grupo=tr("Frases")))
    return campos


_QUIEN = tr("Uno por línea, como «ninera._hora_llega»: el archivo de juego y la función que hace sonar el móvil.")
ESQUEMAS = {
    "ajuste_movimientos": {"titulo": tr("Movimientos del dinero: números y frases"), "campos": _campos(dinero_movimientos.AJ)},
    "concepto_dinero": {"titulo": tr("Concepto de un movimiento de dinero"), "resumen": lambda d: d.get("nombre") or d.get("id", "?"), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Cómo se dice"), ayuda=tr("En «Últimos movimientos de tu dinero»: Una multa, El taller. Vacío, el nombre del sitio donde estás.")),
        c("modulos", tr("Archivos de juego de los que viene"), "textos", tr("Uno por línea, sin la extensión.")),
        c("funciones", tr("Funciones de las que viene"), "textos", tr("Una por línea. Mandan sobre los archivos."))]},
    "ajuste_avisos_movil": {"titulo": tr("Niveles de los avisos: números"), "campos": _campos(avisar.AJ)},
    "clase_aviso": {"titulo": tr("Avisos importantes de un nivel"), "resumen": lambda d: str(d.get("id", "?")), "campos": [
        c("id", tr("Nivel"), "opcion", ops=[("urgente", tr("Urgente")), ("contestar", tr("Por contestar"))], req=True, defecto="urgente"),
        c("avisos", tr("Quién avisa"), "textos", _QUIEN),
        c("sonidos", tr("Sonidos que ya son de este nivel"), "refs", tr("Se oyen como son, y además vibra el mando y quedan entre los importantes."), ref="sonido")]},
    "ajuste_por_contestar": {"titulo": tr("Por contestar: números y frases"), "campos": _campos(por_contestar.AJ)},
    "perfil_juego": {"titulo": tr("Perfil de juego"), "resumen": lambda d: str(d.get("nombre", "?")), "campos": [
        c("id", tr("Identificador"), "opcion", ops=[("gusto", tr("A mi gusto")), ("accion", tr("Solo acción")), ("completa", tr("Vida completa"))], req=True, defecto="accion"),
        c("nombre", tr("Nombre"), req=True),
        c("desc", tr("Lo que hace, para la ayuda"), "largo"),
        c("valores", tr("Opciones que pone"), "textos", tr("Una por línea, como «vida_realista: no»: la opción, dos puntos y su valor. En las de sí o no, sí o no. Las que el juego no conoce se saltan.")),
        c("enciende", tr("Enciende lo que apaga este otro perfil"), ayuda=tr("El identificador de otro perfil: las opciones que ese apaga y estén apagadas vuelven a la de serie."))]},
}
SECCIONES = [("ajuste_movimientos", tr("Movimientos del dinero: números y frases"), "ajuste_movimientos"),
             ("conceptos_dinero", tr("Movimientos del dinero: conceptos"), "concepto_dinero"),
             ("ajuste_avisos_movil", tr("Avisos del móvil: números"), "ajuste_avisos_movil"),
             ("clases_aviso", tr("Avisos del móvil: urgentes y por contestar"), "clase_aviso"),
             ("ajuste_por_contestar", tr("Por contestar: números y frases"), "ajuste_por_contestar"),
             ("perfiles_juego", tr("Perfiles de juego"), "perfil_juego")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "produccion_legal"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
