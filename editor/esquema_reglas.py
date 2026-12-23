"""Esquema del editor para lo que va sobre las reglas del mundo (data/datos/reglas_mundo.json): los sucesos que duran varios
días (juego/sucesos_fases.py), las acciones de los sitios (juego/acciones_lugar.py) y sus números y frases. Las condiciones y
los efectos son los mismos formularios que los de las reglas (esquema_evolucion.py)."""
from juego import sucesos_fases
from juego.i18n import tr

from . import esquema_ambito


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


# clave: (etiqueta, ayuda, mínimo, máximo)
_NUM = {
    "sucesos_a_la_vez": (tr("Sucesos que puede haber a la vez"), tr("Con cero, no empieza ninguno."), 0, 10),
    "sucesos_dias_entre": (tr("Días de calma entre un suceso y otro"), tr("Desde que acaba uno hasta que puede empezar otro por su cuenta."), 0, 365),
    "accion_tope": (tr("Lo más que puede dar una acción, en euros"), tr("Aunque los datos digan más. Cuenta también lo que den al momento las reglas que esa acción ponga en marcha."), 0, 100000),
    "acciones_tope_dia": (tr("Lo más que pueden dar todas las acciones en un día, en euros"), "", 0, 1000000),
}
_FRASES = {"frases_hecha": (tr("Al repetir una acción antes de tiempo"), "{dias}"), "frases_tope": (tr("Al llegar al tope de dinero del día"), "")}
_CIENTO = tr("Un número por ciento: 20 es un veinte por ciento más; -20, un veinte menos.")
_ENFERMA = tr("El identificador de la enfermedad: gripe, resfriado...")


def _campos():
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in sucesos_fases.AJ._n.items():
        e, ayuda, minimo, maximo = _NUM[k]
        campos.append(c(k, e, "entero", ayuda, minimo=minimo, maximo=maximo, defecto=int(serie)))
    for k in sucesos_fases.AJ._l:
        e, huecos = _FRASES[k]
        campos.append(c(k, e, "textos", tr("Una por línea; se dice una al azar. ") + ((tr("Huecos: ") + huecos + ". ") if huecos else "")))
    return campos


def _de_ciento(d):
    return d.get("que") in sucesos_fases.POR_CIENTO


def _otro_valor(d):
    return d.get("que") in ("patrullas", "contagio")


def _contagio(d):
    return d.get("que") == "contagio"


def _resumen_mientras(d):
    return "{q}: {v}".format(q=sucesos_fases.MIENTRAS.get(d.get("que"), "?"), v=d.get("valor", tr("sí")))


_SI = c("si", tr("Si se cumple todo esto"), "lista", tr("Las condiciones, todas a la vez, como en las reglas del mundo. Vacío: siempre."), sub="condicion_regla")

ESQUEMAS = {
    "ajuste_reglas_mundo": {"titulo": tr("Sucesos y acciones: números y frases"), "campos": _campos()},
    "mientras_fase": {"titulo": tr("Lo que cambia mientras dura una fase"), "resumen": _resumen_mientras, "campos": [
        c("que", tr("Qué cambia"), "opcion", req=True, ops=sorted(sucesos_fases.MIENTRAS.items(), key=lambda x: x[1]), recarga=True),
        c("valor", tr("Cuánto, por ciento de más o de menos"), "decimal", _CIENTO, minimo=-90, maximo=300, si=_de_ciento, req=True),
        c("valor", tr("Cuánto"), "decimal", tr("Las patrullas de más, o la probabilidad de contagiarse cada día, por ciento."), minimo=-10, maximo=100, si=_otro_valor, req=True),
        c("dato", tr("Qué enfermedad se contagia"), "texto", _ENFERMA, si=_contagio, req=True),
        c("salvo_marca", tr("Salvo si está puesta esta marca"), "texto", tr("El nombre de una marca de las reglas: con ella puesta, no te contagias. Así una acción de un sitio puede vacunarte."), si=_contagio)]},
    "fase_suceso": {"titulo": tr("Fase de un suceso"), "resumen": lambda d: tr("{n}, {d} días").format(n=d.get("nombre", "?"), d=d.get("dias", 2)), "campos": [
        c("nombre", tr("Nombre corto de la fase"), req=True, ayuda=tr("Se oye al preguntar la hora y en la radio, detrás del nombre del suceso: cortes de agua, primeros casos...")),
        c("texto", tr("Lo que se dice al empezar la fase"), "largo", tr("Queda también en las notificaciones del móvil. [o|a] cambia con tu protagonista."), req=True),
        c("sonido", tr("Cómo suena al empezar"), "ref", tr("Vacío, el de un suceso."), ref="sonido"),
        c("dias", tr("Días que dura"), "entero", minimo=1, maximo=60, defecto=2),
        c("dias_max", tr("Días que dura como mucho"), "entero", tr("Con un número mayor que el anterior, dura al azar entre los dos."), minimo=1, maximo=60),
        c("mientras", tr("Lo que cambia mientras dura"), "lista", tr("Los precios, la clientela, la gente por la calle, las patrullas, la pesca, un contagio... Se quita solo al acabar la fase."), sub="mientras_fase"),
        c("hacer", tr("Lo que pasa una vez, al empezar"), "lista", tr("Los mismos efectos que en las reglas del mundo."), sub="efecto_regla"),
        c("cada_dia", tr("Lo que pasa cada día que dura"), "lista", tr("Desde el día siguiente al que empieza la fase."), sub="efecto_regla")]},
    "suceso_fases": {"titulo": tr("Suceso que dura varios días"), "resumen": lambda d: tr("{n}: {f} fases").format(n=d.get("nombre") or d.get("id", "?"), f=len(d.get("fases") or [])), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Es lo que se pone en la condición «fase» y en los efectos de empezar y acabar un suceso.")),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Como se dice: Sequía, Brote de gripe...")),
        dict(_SI, e=tr("Para empezar solo, si se cumple todo esto")),
        c("probabilidad", tr("Probabilidad de que empiece cada día"), "decimal", tr("Por ciento, de 0 a 100. Con cero no empieza solo: lo empieza una regla o una acción con el efecto de empezar un suceso."),
          minimo=0, maximo=100, defecto=0),
        c("espera_dias", tr("Días hasta que puede repetirse"), "entero", minimo=1, maximo=3650, defecto=30),
        c("una_vez", tr("Solo una vez por partida"), "si_no"),
        c("fases", tr("Las fases, en orden"), "lista", tr("Cómo empieza, cómo empeora y cómo acaba."), sub="fase_suceso", req=True),
        c("acaba_si", tr("Pasa ya a la última fase si se cumple todo esto"), "lista", tr("Por ejemplo, que llueva en una sequía. Vacío: van una detrás de otra."), sub="condicion_regla"),
        c("texto_fin", tr("Lo que se dice al acabar del todo"), "largo")]},
    "accion_lugar": {"titulo": tr("Acción en un sitio"), "resumen": lambda d: tr("{t}, en {s}").format(t=d.get("texto") or d.get("id", "?"), s=d.get("tipo") or ", ".join(d.get("lugares") or []) or "?"), "campos": [
        c("id", tr("Identificador"), req=True, grupo=tr("Qué es")),
        c("texto", tr("Cómo se lee en el menú"), req=True, ayuda=tr("Corto y con un verbo: Vacunarte contra la gripe. El precio se añade solo."), grupo=tr("Qué es")),
        c("ayuda", tr("Lo que dice F1"), "largo", tr("Para qué sirve. El precio, las horas y cada cuánto se puede hacer se añaden solos."), grupo=tr("Qué es")),
        c("tipo", tr("Tipo de sitio donde sale"), "opcion", tr("Sale en el menú de todos los sitios de ese tipo. Si marcas sitios sueltos en el campo siguiente, mandan ellos."),
          mas=esquema_ambito.tipos_declarados, grupo=tr("Qué es")),
        c("lugares", tr("O solo en estos sitios"), "refs", tr("Sin marcar ninguno, en todos los del tipo."), ref="lugar", grupo=tr("Qué es")),
        dict(_SI, grupo=tr("Cuándo")),
        c("motivo", tr("Lo que se lee si no se cumple"), "texto", tr("Sin punto final. Vacío: la acción ni sale en el menú."), grupo=tr("Cuándo")),
        c("frecuencia", tr("Cada cuánto se puede hacer"), "opcion", tr("Nunca sin límite."), ops=[("dias", tr("cada tantos días")), ("una_vez", tr("una sola vez por partida"))],
          defecto="dias", req=True, recarga=True, grupo=tr("Cuándo")),
        c("espera_dias", tr("Días hasta poder repetirla"), "entero", tr("Uno, como poco."), minimo=1, maximo=3650, defecto=1, si=lambda d: d.get("frecuencia") != "una_vez", grupo=tr("Cuándo")),
        c("precio", tr("Lo que cuesta, en euros"), "entero", minimo=0, maximo=10000000, defecto=0, grupo=tr("Qué pasa")),
        c("horas", tr("Horas del juego que lleva"), "decimal", minimo=0, maximo=24, defecto=0, grupo=tr("Qué pasa")),
        c("sonido", tr("Cómo suena"), "ref", ref="sonido", grupo=tr("Qué pasa")),
        c("mensaje", tr("Lo que se dice al hacerla"), "largo", tr("[o|a] cambia con tu protagonista."), req=True, grupo=tr("Qué pasa")),
        c("hacer", tr("Lo que pasa"), "lista", tr("Los mismos efectos que en las reglas del mundo. El dinero que dé tiene un tope por vez y otro por día, en los números de esta sección."),
          sub="efecto_regla", grupo=tr("Qué pasa"))]},
}
SECCIONES = [("sucesos_fases", tr("Sucesos que duran varios días"), "suceso_fases"),
             ("acciones_lugar", tr("Acciones en los sitios"), "accion_lugar"),
             ("ajuste_reglas_mundo", tr("Sucesos y acciones: números y frases"), "ajuste_reglas_mundo")]


def aplicar(esquemas, secciones, tipos_lugar):
    next(cp for cp in ESQUEMAS["accion_lugar"]["campos"] if cp["k"] == "tipo")["ops"] = tipos_lugar
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "reglas"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
