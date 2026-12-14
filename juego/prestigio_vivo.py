"""El prestigio entre los vecinos, vivo: pasa de 100 y se olvida si dejas de hacer el bien.

- Por encima de 100. j.ciudadania sigue entre 0 y 100, porque de eso dependen la paga, el banco, la policía, las tiendas,
  los requisitos de los empleos y todo lo demás; lo que pasa de 100 se guarda aparte (j.prestigio.sobre). Cada punto por
  encima cuesta más que el anterior: con la escala de los datos, a 100 + escala de prestigio una buena obra cuenta la mitad.
  Lo que hay por encima de 100 es un colchón: lo que te quita un delito sale primero de ahí, y sigues siendo ejemplar.
  Opción «prestigio_tope»: sin_tope (lo de serie) o cien (se queda en 100, como siempre).
- El olvido. Si pasan unos días (gracia_dias) sin una buena obra, cada medianoche los vecinos olvidan un poco: unos puntos
  fijos y, de lo que pasa de 100, un tanto por ciento. Nunca baja del suelo de los datos. Cualquier buena obra lo para.
  Opción «prestigio_olvido»: no, lento (lo de serie), normal o rapido.

Una buena obra es cualquier cosa que sube el prestigio (Vida.cambiar_ciudadania, que llama a cambiar). Lo que baja
j.ciudadania directamente, sin pasar por aquí, se descuenta primero de lo que pasa de 100 (normalizar). Los números y las
frases están en los datos (evolucion.json, sección prestigio_vivo) y en el editor. Subsistema p.sis.prestigio; el estado
en j.prestigio (estado_prestigio.py).
"""
import math

from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar

AJ = Ajustes("prestigio_vivo", {
    "escala": 50, "gracia_dias": 3, "olvido_dia": 1.0, "olvido_sobre_pct": 2.0, "lento": 0.5, "normal": 1.0, "rapido": 2.0,
    "suelo": 20, "referente": 150,
}, {
    "frases_olvido": [tr("Hace días que no haces nada por los vecinos, y se van olvidando de lo bueno que hiciste. Cualquier buena obra lo para.")],
    "frases_sobre": [tr("Has pasado de 100 de prestigio: eres un ejemplo en el barrio. Las buenas obras siguen contando, aunque cada punto más cuesta más.")],
}, cero=("gracia_dias", "olvido_dia", "olvido_sobre_pct", "suelo"))

TOPES = ("sin_tope", "cien")
OLVIDOS = ("no", "lento", "normal", "rapido")


def _cfg(p, k, serie):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


def sin_tope(p):
    return _cfg(p, "prestigio_tope", "sin_tope") != "cien"


def olvido(p):
    v = _cfg(p, "prestigio_olvido", "lento")
    return v if v in OLVIDOS else "lento"


def normalizar(p):
    """Lo que pasa de 100 solo cuenta con j.ciudadania en 100. Si algo la ha bajado sin pasar por cambiar(), la bajada sale
    primero de lo que pasaba de 100; con la opción de quedarse en 100, no hay nada por encima."""
    j, st = p.j, p.j.prestigio
    st.sobre = max(0.0, float(st.sobre or 0))
    if not st.sobre:
        return
    if not sin_tope(p):
        st.sobre = 0.0
        return
    if j.ciudadania < 100:
        toma = min(st.sobre, 100.0 - j.ciudadania)
        j.ciudadania += toma
        st.sobre -= toma


def valor(p):
    """El prestigio de verdad: j.ciudadania y, por encima de 100, lo que pasa."""
    normalizar(p)
    return float(p.j.ciudadania) + float(p.j.prestigio.sobre)


def sobre_tras(sobre, puntos, escala=None):
    """Lo que queda por encima de 100 tras sumar unos puntos, si cada uno cuenta escala / (escala + lo que ya hay)."""
    e = float(escala if escala is not None else AJ("escala"))
    return math.sqrt((e + sobre) ** 2 + 2.0 * e * puntos) - e


def cambiar(p, n):
    """Suma n al prestigio (o lo resta): por encima de 100, con lo que cuesta cada punto; al bajar, primero lo de encima."""
    j, st = p.j, p.j.prestigio
    normalizar(p)
    if n > 0:
        st.ultimo_bueno = int(getattr(p, "dia", 0))
        st.olvido_avisado = False
        c = j.ciudadania + n
        if c > 100 and sin_tope(p):
            st.sobre = sobre_tras(st.sobre, c - 100.0)
            c = 100.0
        j.ciudadania = max(0.0, min(100.0, c))
        if st.sobre >= 1 and not st.sobre_avisado:
            st.sobre_avisado = True
            p.decir(AJ.frase("frases_sobre"))
    else:
        total = j.ciudadania + st.sobre + n
        j.ciudadania = max(0.0, min(100.0, total))
        st.sobre = max(0.0, total - 100.0)


def cifra(p):
    """El número, para decirlo: «85 de 100», o por encima, «130, 30 por encima de 100»."""
    v = int(valor(p))
    if v > 100:
        return tr("{n}, {m} por encima de 100").format(n=v, m=v - 100)
    return tr("{n} de 100").format(n=v)


def olvidar(p, dia):
    """Cada medianoche: si hace días que no haces una buena obra, los vecinos olvidan un poco."""
    st = p.j.prestigio
    dia = int(dia)
    if int(st.ultimo_bueno) < 0 or int(st.ultimo_bueno) > dia:
        st.ultimo_bueno = dia                                  # una partida nueva o de antes: se empieza a contar hoy
        return
    m = olvido(p)
    if m == "no" or dia - int(st.ultimo_bueno) <= AJ.entero("gracia_dias"):
        return
    v = valor(p)
    baja = min(AJ(m) * (AJ("olvido_dia") + st.sobre * AJ("olvido_sobre_pct") / 100.0), v - AJ("suelo"))
    if baja <= 0:
        return
    if not st.olvido_avisado:
        st.olvido_avisado = True
        p.decir(AJ.frase("frases_olvido"))
    p.cambiar_ciudadania(-baja)


@registrar
class PrestigioVivo(Subsistema):
    nombre = "prestigio"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    def _al_dia(self, dia=None, **_):
        olvidar(self.p, self.p.dia if dia is None else dia)


def opciones(lista_p):
    return [lista_p("prestigio_tope", tr("El prestigio pasa de 100"),
                    {"sin_tope": tr("sí, y cada punto cuesta más"), "cien": tr("no, se queda en 100 como siempre")},
                    tr("Con sí, que es lo de serie, el prestigio entre los vecinos sigue subiendo por encima de 100 y las buenas obras siguen contando, pero cada "
                       "punto cuesta más: con {e} puntos por encima, una buena obra cuenta la mitad. Lo que pasa de 100 es un colchón: lo que te quita un delito o un "
                       "despido sale primero de ahí, y sigues siendo ejemplar. En la ficha se dice, por ejemplo, «130, 30 por encima de 100», y desde {r} los vecinos te "
                       "tienen por un referente. Las ventajas del prestigio, como la paga, el banco o la policía, son las de 100. Con no, se queda en 100 como "
                       "siempre y lo que pasaba de 100 se pierde.").format(e=AJ.entero("escala"), r=AJ.entero("referente"))),
            lista_p("prestigio_olvido", tr("Los vecinos olvidan tus buenas obras"),
                    {"no": tr("no, como siempre"), "lento": tr("poco a poco"), "normal": tr("a ritmo normal"), "rapido": tr("deprisa")},
                    tr("Con poco a poco, que es lo de serie, si pasan más de {g} días sin hacer nada bueno por los vecinos (trabajar honradamente, ayudar, donar, el "
                       "voluntariado...), cada medianoche el prestigio baja un poco: {b} puntos, y algo más de lo que pase de 100. Se avisa la primera vez, y "
                       "cualquier buena obra lo para. Nunca baja de {s} por olvido. A ritmo normal baja {bn} puntos cada medianoche, y deprisa, {br}. Con no, el "
                       "prestigio solo baja por lo que haces, como siempre. También en línea.").format(
                        g=AJ.entero("gracia_dias"), s=AJ.entero("suelo"), b=_num(AJ("lento") * AJ("olvido_dia")), bn=_num(AJ("normal") * AJ("olvido_dia")),
                        br=_num(AJ("rapido") * AJ("olvido_dia"))))]


def _num(x):
    return ("%g" % round(float(x), 2)).replace(".", ",")
