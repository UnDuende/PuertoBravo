"""Esquema del editor para el prestigio que pasa de 100 y se olvida (juego/prestigio_vivo.py) y las enfermedades crónicas
que salen de sus causas (juego/enfermedades_cronicas.py), en data/datos/evolucion.json: los números y las frases de cada
uno, y cada crónica con lo que pesa cada causa."""
from juego.i18n import tr
from juego import enfermedades_cronicas, prestigio_vivo


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_PCT = tr("Por ciento, de 0 a 100.")
_FRASES = tr("Una por línea; se dice una al azar.")
_NIVEL = tr("De 0 a 1: el nivel de esa causa.")

# (etiqueta, ayuda, mínimo, máximo) de cada número
_NUMEROS = {
    "prestigio_vivo": {
        "escala": (tr("Escala por encima de 100"), tr("Con este prestigio por encima de 100, una buena obra cuenta la mitad; con el doble, un tercio."), 1, 10000),
        "gracia_dias": (tr("Días sin buenas obras antes de empezar a olvidar"), "", 0, 365),
        "olvido_dia": (tr("Puntos que se olvidan cada medianoche, a ritmo normal"), "", 0, 100),
        "olvido_sobre_pct": (tr("Y de lo que pasa de 100, por ciento"), _PCT, 0, 100),
        "lento": (tr("Con poco a poco, por cuánto se multiplica"), "", 0.01, 100),
        "normal": (tr("A ritmo normal, por cuánto se multiplica"), "", 0.01, 100),
        "rapido": (tr("Deprisa, por cuánto se multiplica"), "", 0.01, 100),
        "suelo": (tr("Por olvido nunca baja de"), "", 0, 100),
        "referente": (tr("Prestigio desde el que eres un referente para el barrio"), tr("Más de 100: se dice en cómo te ven."), 100, 100000)},
    "cronicas_causas": {
        "riesgo_dia": (tr("Probabilidad al día por cada punto de causa"), tr("Por ciento. Se multiplica por la suma de cada causa por lo que pesa en la enfermedad."), 0, 100),
        "latencia_dias": (tr("Días que no se nota y solo la ve un chequeo"), "", 0, 365),
        "sintoma_cada": (tr("Días entre síntomas, si no se ha diagnosticado"), "", 1, 60),
        "aviso_nivel": (tr("Nivel de una causa desde el que el médico avisa"), _NIVEL, 0, 1),
        "edad_desde": (tr("Edad desde la que pesa"), "", 0, 150), "edad_hasta": (tr("Edad con la que pesa del todo"), "", 1, 150),
        "peso_alto": (tr("Peso desde el que pesa, sobre 100"), tr("Con «Un cuerpo que cambia»."), 0, 100),
        "forma_baja": (tr("Forma física por debajo de la que pesa, sobre 100"), tr("Con «Un cuerpo que cambia»."), 1, 100),
        "estres_alto": (tr("Estrés desde el que pesa, sobre 100"), tr("Con el estrés de la mente."), 0, 100),
        "excesos_tope": (tr("Noches de excesos con el alcohol para que pese del todo"), tr("Cuenta cada día que llegas a la cuarta copa."), 1, 1000),
        "excesos_olvido_pct": (tr("Lo que se olvida cada día de esas noches"), _PCT, 0, 100),
        "heridas_tope": (tr("Heridas graves para que pese del todo"), tr("Cuenta cada vez que despiertas en urgencias."), 1, 1000),
        "heridas_olvido_pct": (tr("Lo que se olvida cada día de esas heridas"), _PCT, 0, 100),
        "aire_desde": (tr("Contaminación desde la que pesa, sobre 100"), tr("Con la contaminación de la ciudad."), 0, 100)},
}
_MODULOS = {"prestigio_vivo": prestigio_vivo, "cronicas_causas": enfermedades_cronicas}
_TITULOS = {"prestigio_vivo": tr("El prestigio por encima de 100 y el olvido: números y frases"),
            "cronicas_causas": tr("Las enfermedades crónicas y sus causas: números y frases")}
_DECIMALES = {"olvido_dia", "olvido_sobre_pct", "lento", "normal", "rapido", "riesgo_dia", "aviso_nivel"}
_LISTAS = {"frases_sintoma": tr("Una por línea. {sintoma} es lo que se nota de esa enfermedad."),
           "frases_aviso": tr("Una por línea. {consejo} es lo que hay que vigilar, de las listas de consejos.")}


def _campos(seccion):
    aj = _MODULOS[seccion].AJ
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, ayuda, minimo, maximo = _NUMEROS[seccion].get(k, (k, "", 0, 1000000))
        tipo = "decimal" if k in _DECIMALES or not float(serie).is_integer() else "entero"
        campos.append(c(k, e, tipo, ayuda, minimo=minimo, maximo=maximo, defecto=int(serie) if tipo == "entero" else serie, grupo=tr("Números")))
    for k in aj._l:
        campos.append(c(k, k.replace("frases_", tr("Frases: ")).replace("consejo_", tr("Consejo: ")).replace("_", " "), "textos", _LISTAS.get(k, _FRASES),
                        grupo=tr("Listas y frases")))
    return campos


_NOMBRES_CAUSA = {"edad": tr("La edad"), "peso": tr("El peso"), "sedentario": tr("La poca forma física"), "estres": tr("El estrés"),
                  "alcohol": tr("Pasarte con el alcohol"), "drogas": tr("Las drogas"), "heridas": tr("Las heridas graves"), "aire": tr("El aire sucio")}

ESQUEMAS = {"ajuste_" + s: {"titulo": t, "resumen": (lambda d, t=t: t), "campos": _campos(s)} for s, t in _TITULOS.items()}
ESQUEMAS["factores_cronica"] = {"titulo": tr("Lo que pesa cada causa"),
                                "resumen": lambda d: ", ".join(f"{k} {v}" for k, v in d.items() if k != "_extra") or tr("nada"),
                                "campos": [c(k, n, "decimal", tr("Cero o vacío: esa causa no cuenta. Uno: cuenta lo normal."), minimo=0, maximo=10, defecto=0)
                                           for k, n in _NOMBRES_CAUSA.items()]}
ESQUEMAS["enfermedad_cronica"] = {"titulo": tr("Enfermedad crónica"), "resumen": lambda d: d.get("nombre", d.get("id", "?")), "campos": [
    c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre, con su artículo si lo lleva"), req=True, ayuda=tr("Como se dice: la tensión alta, asma.")),
    c("sintoma", tr("Lo que se nota cuando da síntomas"), "largo"),
    c("factores", tr("Sus causas"), "objeto", tr("Lo que pesa cada causa: la edad, el peso, la poca forma, el estrés, el alcohol, las drogas, las heridas y el aire."),
      sub="factores_cronica")]}
SECCIONES = [("prestigio_vivo", _TITULOS["prestigio_vivo"], "ajuste_prestigio_vivo"),
             ("cronicas_causas", _TITULOS["cronicas_causas"], "ajuste_cronicas_causas"),
             ("enfermedades_cronicas", tr("Las enfermedades crónicas"), "enfermedad_cronica")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "enfermedades"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
