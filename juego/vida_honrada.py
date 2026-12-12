"""La vida honrada con más recorrido: lo común de cuatro mecánicas que se juegan sin conexión, cada una en su subsistema.

- plantilla_oficina.py (p.sis.plantilla_oficina): tu negocio en la bolsa de la Oficina de Empleo, que te manda gente
  para la plantilla o para cubrir un turno; gente de verdad, con sus virtudes y sus problemas, y tú decides qué haces.
- licitaciones.py (p.sis.licitaciones): con la empresa asentada, concursos grandes contra las empresas de la ciudad, con
  plazos estrictos; se gana limpio o se juega sucio, con el riesgo de perder la empresa.
- charla_pasajeros.py (p.sis.charla_pasajeros): lo que se oye de taxista y de repartidor, y los datos que sirven.
- puesto_mercado.py (p.sis.puesto_mercado): un puesto en el mercado que crece si ayudas al pescadero y al banco de
  alimentos, y un equipo de jóvenes del barrio.

Aquí: las tablas de los datos (data/datos/vida_honrada.json, secciones de mundo.SECCIONES_VIDA_HONRADA), el grado de cada
opción, las opciones de Opciones y lo que se añade a los sitios y al móvil."""
from .i18n import tr
from .menus import Menu, Opcion

# sección de los datos: nombre de la tabla
TABLAS = {"rasgos_empleado": "rasgos", "licitaciones": "concursos", "empresas_rivales": "rivales",
          "charlas_pasajeros": "charlas", "pistas_pasajeros": "pistas"}
_DATOS = {k: [] for k in TABLAS.values()}


def configurar(d):
    for seccion, tabla_ in TABLAS.items():
        v = d.get(seccion, [])
        _DATOS[tabla_] = [x for x in v if isinstance(x, dict) and x.get("id")] if isinstance(v, list) else []


def tabla(nombre):
    return _DATOS[nombre]


def ficha(nombre, ident):
    return next((x for x in _DATOS[nombre] if x["id"] == ident), None) if ident else None


def num(x, k, serie=0.0):
    try:
        return float((x or {}).get(k, serie))
    except (TypeError, ValueError):
        return serie


def nivel(p, clave):
    """El grado de una opción de estas: «no» si está apagada o en un servidor (aquí todo es de tu partida)."""
    if getattr(p, "en_servidor", False):
        return "no"
    v = p.cfg[clave]
    if v is True:
        return "si"
    return "no" if v is False or not v else str(v)


def hueco(t, **kw):
    for k, v in kw.items():
        t = t.replace("{" + k + "}", str(v))
    return t


# ====================================================================== los sitios y el móvil
def opciones_lugar(p, l):
    """Lo de estas mecánicas en el menú de un sitio (golpes_oficios.con_lugar, y la oficina de empleo y el banco de alimentos)."""
    if l is None or getattr(p, "en_servidor", False) or not hasattr(l, "tipo"):
        return []
    s = p.sis
    return s.plantilla_oficina.opciones_lugar(l) + s.licitaciones.opciones_lugar(l) + s.charla_pasajeros.opciones_lugar(l) + s.puesto_mercado.opciones_lugar(l)


def opciones_movil(p, Opcion_):
    if getattr(p, "en_servidor", False):
        return []
    s = p.sis
    partes = [s.plantilla_oficina, s.licitaciones, s.charla_pasajeros, s.puesto_mercado]
    if not any(x.hay_movil() for x in partes):
        return []
    app = p.app

    def menu():
        def ops():
            out = []
            for x in partes:
                out += x.opciones_movil()
            out += p.sis.estilos.opciones_honrada(Opcion)        # tu estilo de vida honrada (estilos.py)
            return out + [Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve al móvil."))]
        m = Menu(app, tr("Vida honrada"), ops)
        app.abrir(m)
    return [Opcion_(tr("Vida honrada: tu gente, licitaciones, lo que oyes trabajando y tu puesto"), menu,
                    ayuda=tr("La gente que te manda la Oficina de Empleo y lo que tienes que decidir de ella, los concursos grandes de tu empresa, "
                             "los datos que has oído de taxista o de repartidor, y tu puesto del mercado con su equipo."))]


def refrescar_cima(app):
    """Vuelve a leer las opciones del menú de arriba (el del sitio, al volver de decidir algo)."""
    m = next((x for x in reversed(app.pila) if isinstance(x, Menu)), None)
    if m is not None:
        m.refrescar(False)


# ====================================================================== Opciones
def opciones(lista_p, si_no, D):
    """Las opciones de la vida honrada, en Vida, reputación y consecuencias (menus_opciones.py)."""
    return [
        lista_p("plantilla_oficina", tr("La Oficina de Empleo manda gente a tus negocios"),
                {"normal": tr("normal"), "suave": tr("suave, casi todo buena gente"), "dura": tr("dura, más problemas"), "no": tr("no")},
                tr("Con normal, que es lo de serie, en la oficina de empleo das de alta tus negocios en su bolsa de empleo y cada día te mandan personas: "
                   "las contratas de plantilla o para cubrir un turno ese día. No son perfectas: hay quien trabaja como nadie (y otro negocio intenta "
                   "llevárselo), quien llega tarde, quien se lleva género poco a poco y quien no tiene experiencia. Al principio no sabes cómo es cada una; "
                   "cuando se ve, decides tú: despedir, dar otra oportunidad, formar o subir el sueldo. Se nota en lo que da el negocio. Con suave, casi "
                   "todo es buena gente; con dura, hay más problemas y más a menudo. Con no, la oficina no manda a nadie. Va con «Tus negocios con gente, "
                   "especialidad y barrio»."), depende=D("negocios_vida")),
        lista_p("licitaciones", tr("Licitaciones y contratos grandes"),
                {"normal": tr("normal"), "limpias": tr("limpias, los rivales no hacen trampas"), "duras": tr("duras, más trampas y más riesgo"), "no": tr("no")},
                tr("Con normal, que es lo de serie, cuando tienes una empresa asentada (un negocio de nivel 2 con buen nombre y el aprecio de los vecinos) "
                   "salen a concurso contratos grandes: el hospital, las flotas de taxis y autobuses, las fiestas, los colegios. Compites con otras empresas "
                   "de la ciudad, que bajan precios, sobornan o presentan papeles falsos. Tú eliges el precio y si juegas limpio, sobornas a quien decide o "
                   "consigues las ofertas de los demás; si te pillan, pierdes la empresa. Si ganas, hay que hacer las entregas a tiempo: el plazo es estricto. "
                   "Con limpias, los rivales no hacen trampas; con duras, las hacen más y a ti te pillan antes. Con no, no hay concursos. Se ve en el móvil, "
                   "en Vida honrada.")),
        lista_p("charla_pasajeros", tr("Lo que se oye trabajando de taxista o de repartidor"),
                {"normal": tr("normal"), "pocas": tr("pocas veces"), "muchas": tr("a menudo"), "no": tr("no")},
                tr("Con normal, que es lo de serie, en el trabajo de taxista los pasajeros hablan durante el viaje, y al repartir quien abre la puerta "
                   "a veces habla por teléfono. A veces alguien del casino suelta algo sin darse cuenta: un dato que sirve en el casino, que se cuenta a la "
                   "policía por una recompensa o que ayuda en un concurso de tu empresa. Lo que te sirve queda en el móvil, en Vida honrada, unos días. "
                   "Con pocas veces o a menudo, hablan menos o más. Con no, se viaja en silencio.")),
        si_no("puesto_mercado", tr("Tu puesto en el mercado"),
              tr("Con sí, que es lo de serie, en el Mercado Central (y en el de abastos de San Lucero) alquilas un puesto por semanas y trabajas en él "
                 "unas horas al día. Si echas una mano al pescadero de la lonja y en el banco de alimentos del comedor social, te ayudan: género bueno, "
                 "clientes y algún dato. Si el puesto va bien, el banco de alimentos te presenta a jóvenes del barrio, chicos y chicas, que buscan algo "
                 "honrado: contratas a uno o dos y llevan el puesto contigo. Es un equipo de trabajo, no una pandilla: si a alguien le tientan con un "
                 "trabajillo turbio, decides si hablas con él, le das una paga o le dejas decidir. Con no, no hay puestos.")),
    ]
