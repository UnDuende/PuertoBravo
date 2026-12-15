"""Golpes, oficios y encargos (1.8.3): lo que une diez mecánicas nuevas, cada una en su módulo y con su opción en Opciones,
sección «Golpes, oficios y encargos».

- reconocimiento.py: preparar el golpe escuchando (salir a grabar con el móvil y elegir plan de entrada).
- disfraces.py: disfraces y uniformes que abren puertas de servicio; quien te cala, sospecha.
- duelos.py: duelos a navaja por oído (en los bares, con tus rivales y en el patio de la cárcel).
- grabaciones.py: investigar una grabación por capas y el oficio de detective privado; también en la comisaría.
- sitios_abandonados.py: recuperar un sitio abandonado (el camping, el cine viejo, la cala).
- fraude_seguro.py: tirarte delante de un coche y que el perito valore la caída.
- recados.py: la agencia de recados de los vecinos.
- rituales.py: los rituales del oficio con los compañeros, y la pantalla de juegos de oído.
- asignaturas.py: asignaturas sueltas de la universidad que abren algo.
- carreras_ilegales.py: carreras callejeras de noche, con apuesta.

Aquí están el mixin que las junta en Partida, lo que se llama cada fotograma y a medianoche, el Intro sobre sus objetos del
mapa, las opciones que añaden a los lugares, la entrada del móvil «Encargos y oficios» y las opciones de Opciones con su
ayuda. Los datos de todas están en data/datos/golpes_oficios.json (SECCIONES_GOLPES_OFICIOS en mundo.py) y se editan en
el editor de mods (editor/esquema_golpes_oficios.py). En un servidor en línea ninguna funciona.
"""
from .i18n import tr
from . import golpes_comun as C
from . import vida_honrada, furgon_blindado
from . import reconocimiento, disfraces, duelos, grabaciones, sitios_abandonados, fraude_seguro, recados, rituales, asignaturas, carreras_ilegales
from .reconocimiento import Reconocimiento
from .disfraces import Disfraces
from .grabaciones import Investigacion
from .sitios_abandonados import Sitios
from .fraude_seguro import FraudeSeguro
from .recados import Recados
from .rituales import Rituales
from .asignaturas import Asignaturas
from .carreras_ilegales import CarrerasIlegales

MODULOS = (reconocimiento, disfraces, duelos, grabaciones, sitios_abandonados, fraude_seguro, recados, rituales, asignaturas, carreras_ilegales)
CADA = 0.25            # segundos entre una vuelta y otra de lo que no necesita ir a cada fotograma


def configurar(d):
    for m in MODULOS:
        if hasattr(m, "configurar"):                             # los que tienen catálogo; los números y frases los pone ajustes.configurar_todos
            m.configurar(d)


class GolpesOficios(Reconocimiento, Disfraces, Investigacion, Sitios, FraudeSeguro, Recados, Rituales, Asignaturas, CarrerasIlegales):
    """Mixin de Partida."""

    def actualizar_golpes_oficios(self, dt):
        if self.en_servidor:
            return
        self._go_acum = getattr(self, "_go_acum", 0.0) + dt
        if self._go_acum < CADA:
            return
        dt, self._go_acum = self._go_acum, 0.0
        self.actualizar_reconocimiento(dt)
        self.actualizar_disfraces(dt)
        self.actualizar_investigacion(dt)
        self.actualizar_sitios(dt)
        self.actualizar_recados(dt)
        self.actualizar_carreras_ilegales(dt)
        self.actualizar_rituales()

    def dia_golpes_oficios(self):
        if self.en_servidor:
            return
        self.dia_recados()
        self.dia_sitios()
        self.dia_carreras_ilegales()

    def go_recoger(self, o):
        """Intro junto a uno de sus objetos del mapa."""
        que = (getattr(o, "tag", None) or {}).get("que")
        f = {"punto_golpe": self.rec_tocar, "puerta_servicio": self.dis_puerta, "testigo": self.inv_testigo, "sitio": self.sit_menu,
             "escombro": self.sit_escombro, "recado": self.rcd_tocar}.get(que)
        if que in ("escombro", "recado") and getattr(o, "canal", None):
            o.canal.parar()                                      # lo que se quita del mapa deja de sonar
        if f is not None:
            return f(o)
        self.decir(o.nombre)


# ====================================================================== en los lugares
def opciones_lugar(p, l):
    if p.en_servidor:
        return []
    ops = []
    for m in (disfraces, duelos, sitios_abandonados, asignaturas):
        ops += m.opciones_lugar(p, l)
    return ops


def con_lugar(p, l, ops):
    """Las opciones de un lugar, con las de estas mecánicas delante de la de volver (menus_juego._menu_lugar y
    menus_lugares._menu)."""
    if l is None or not hasattr(l, "tipo"):
        return ops
    from .menus import SALIDAS

    def todas():
        base = list(ops() if callable(ops) else ops)
        mas = ([] if p.en_servidor else opciones_lugar(p, l)) + p.sis.bano.opciones_lugar(l) + p.sis.votar.opciones_lugar(l) + p.sis.esquiva.opciones_lugar(l) + p.sis.joyas.opciones_lugar(l) + p.sis.seguridad.opciones_lugar(l) + p.sis.negocios.opciones_lugar(l) + p.sis.desgaste.opciones_lugar(l) + p.sis.mascotas.opciones_lugar(l) + p.sis.sedes.opciones_lugar(l) + p.sis.marli.opciones_lugar(l) + vida_honrada.opciones_lugar(p, l)     # la vida honrada (vida_honrada.py); el baño, votar (issue 114) y la persona que no se deja conquistar
        if not mas:
            return base
        if base and str(base[-1].texto or "").startswith(SALIDAS):
            return base[:-1] + mas + base[-1:]
        return base + mas
    return todas


# ====================================================================== el móvil
def hay_algo(p):
    c = p.cfg
    return not p.en_servidor and (reconocimiento.activo(p) or disfraces.activo(p) or duelos.activo(p) or grabaciones.activo(p) or sitios_abandonados.activo(p)
                                  or fraude_seguro.activo(p) or recados.activo(p) or carreras_ilegales.activo(p) or bool(c["asignaturas_sueltas"]))


def menu_movil(p):
    """Encargos y oficios: el detective, los recados, los uniformes, los sitios, el fraude, los duelos y las carreras."""
    from .menus import Menu, Opcion
    app = p.app

    def ops():
        lista = []
        if grabaciones.activo(p):
            lista.append(Opcion(tr("Detective privado"), lambda: grabaciones.menu_detective(p), ayuda=tr("Casos de infidelidades, desaparecidos y fraudes: pistas, seguimientos y grabaciones.")))
        if recados.activo(p):
            n = len(p.rcd()["ofertas"])
            lista.append(Opcion(lambda: tr("Recados de los vecinos: {n} pendientes").format(n=n) if n else tr("Recados de los vecinos"), lambda: recados.menu_movil(p),
                                ayuda=tr("Encargos ligeros de los vecinos: buscar, llevar, cargar.")))
        if disfraces.activo(p):
            lista.append(Opcion(tr("Disfraces y uniformes"), lambda: disfraces.menu_movil(p), ayuda=tr("Ponerte y quitarte los uniformes que tienes.")))
        if sitios_abandonados.activo(p):
            lista.append(Opcion(tr("Sitios abandonados"), lambda: sitios_abandonados.menu_movil(p), ayuda=tr("Cómo van los sitios que estás recuperando y qué les falta.")))
        lista += rituales.opciones_movil(p, Opcion)
        lista += fraude_seguro.opciones_movil(p, Opcion)
        lista += carreras_ilegales.opciones_movil(p, Opcion)
        lista += duelos.opciones_rivales(p, Opcion)
        if reconocimiento.activo(p) and p.rec_estado().get("grabando"):
            lista.append(Opcion(tr("Dejar de grabar el reconocimiento"), lambda: (p.rec_parar(), m.refrescar(False)),
                                ayuda=tr("Paras la grabación del reconocimiento del sitio.")))
        if asignaturas.activo(p):
            ap = [a.get("nombre", "") for a in asignaturas.ASIGNATURAS if a["id"] in p.asig()["aprobadas"]]
            lista.append(Opcion(tr("Asignaturas sueltas aprobadas: {l}").format(l=C.lista_txt(ap)) if ap else tr("Asignaturas sueltas: ninguna aprobada todavía"),
                                ayuda=tr("Se cursan en la Universidad de San Lucero.")))
        return lista or [Opcion(tr("Nada que hacer ahora"), ayuda=tr("Estas mecánicas se encienden en Opciones, Golpes, oficios y encargos."))]
    m = Menu(app, tr("Encargos y oficios"), ops)
    app.abrir(m)


# ====================================================================== Opciones
SERVIDOR = tr("En un servidor en línea no funciona.")


def opciones(lista_p, si_no, D):
    """Las entradas de la sección «Golpes, oficios y encargos» de Opciones (menus_juego.opciones)."""
    frec = {"normal": tr("de vez en cuando"), "a_menudo": tr("a menudo"), "poco": tr("pocas veces"), "nunca": tr("nunca")}
    return [
        lista_p("golpe_reconocimiento", tr("Preparar el golpe escuchando"),
                {"no": tr("no, el golpe como siempre"), "si": tr("sí, con reconocimiento y plan de entrada")},
                tr("Con no, que es lo de serie, los golpes se preparan como siempre. Con sí, al preparar un golpe puedes salir a grabar con el móvil: vas al sitio y, "
                   "alrededor, suenan los puntos que delatan cómo entrar (una cámara que gira, una puerta de servicio, el cambio de turno de los guardias, un perro, "
                   "el cuadro de la luz). Acércate a cada uno y se graba solo; Intro sobre él lo describe. Cada punto grabado abre un plan de entrada con efecto de verdad: "
                   "menos alarma, más tiempo antes de que llegue la policía, menos héroes, más botín. Sin reconocimiento, solo se entra por la fuerza. Lo grabado vale "
                   "unos días. ") + SERVIDOR),
        lista_p("disfraces", tr("Disfraces y uniformes"),
                {"normal": tr("normal"), "suave": tr("suave, cuesta más que te calen"), "atentos": tr("atentos, te calan antes"), "no": tr("no")},
                tr("Los uniformes (repartidor, basurero, enfermera o enfermero, vigilante, operario) se compran en las tiendas de ropa o se cogen del vestuario de algunos "
                   "sitios, con riesgo. Puestos (en el móvil, Encargos y oficios), cerca de un sitio donde pegan, suena su puerta de servicio: con Intro te cuelas en el "
                   "almacén y te llevas algo, y en un golpe abren el plan de entrar disfrazado. Quien puede calarte (un vigilante, una enfermera de verdad) mira de vez en "
                   "cuando: suena una sospecha que sube de tono; si no te alejas, te descubre, te buscan y no puedes volver en unos días. Con normal, que es lo de serie, "
                   "como se ha dicho; con suave, la sospecha sube más despacio; con atentos, más deprisa; con no, no hay uniformes. ") + SERVIDOR),
        lista_p("duelos_navaja", tr("Duelos a navaja"),
                {"normal": tr("normal"), "facil": tr("fácil, más tiempo para parar"), "dificil": tr("difícil, menos tiempo"), "no": tr("no")},
                tr("Un duelo de oído: el rival ataca por la izquierda, por la derecha o por arriba, y oyes el roce del acero por ese lado. Para con la flecha de ese "
                   "lado (arriba o abajo para lo de arriba) antes de que llegue; si paras, deja un hueco que suena: ataca con esa flecha. Tabulador dice cómo vais, Escape "
                   "te rinde y F1 dice las teclas. Hay retos en los bares y tabernas, una vez al día y con apuesta; en el móvil puedes ajustar cuentas con tus rivales; y "
                   "en el patio de la cárcel puedes sacar el pincho en una pelea. Respeta la velocidad del juego y el tiempo de más de Accesibilidad, y con los reflejos "
                   "que se resuelven solos se resuelve por ti, salvo si hay dinero apostado. Con normal, que es lo de serie, el tiempo de los datos; con fácil, más; con "
                   "difícil, menos; con no, no hay duelos. ") + SERVIDOR),
        si_no("oficio_detective", tr("Oficio de detective privado"),
              tr("Con sí, que es lo de serie, en la comisaría puedes sacarte la licencia de detective privado y, en el móvil, Encargos y oficios, aceptar casos: "
                 "infidelidades, desaparecidos, fraudes. Se habla con quien sabe algo, se sigue a alguien por el oído sin acercarte ni alejarte demasiado y se escuchan "
                 "grabaciones en una pantalla propia: flechas izquierda y derecha para rebobinar y adelantar, arriba y abajo para aislar una capa (voces, motor, pasos, "
                 "fondo), Espacio para pausar e Intro para apuntar una pista cuando la oyes. Con las pistas, eliges qué pasó. Si eres agente, también hay grabaciones que "
                 "escuchar en la comisaría. Con no, ni licencia ni casos. ") + SERVIDOR),
        si_no("sitios_abandonados", tr("Recuperar sitios abandonados"),
              tr("Con sí, que es lo de serie, hay sitios abandonados que puedes recuperar: el camping junto al faro, el cine viejo, la cala de los pescadores. Al llegar suenan "
                 "como lo que son (viento, chapas, gaviotas); hay escombros que suenan alrededor y que se quitan con Intro. Luego, por fases, entregas lotes de materiales "
                 "que se consiguen en distintos sitios de la ciudad, y el sonido cambia: obras, música, gente. Al acabar, la inauguración, ingresos cada día y reseñas que "
                 "te lee el móvil. Con no, no hay sitios que recuperar. ") + SERVIDOR),
        lista_p("fraude_seguro", tr("Fraude al seguro"),
                {"normal": tr("normal"), "suave": tr("suave, duele menos y casi nunca te pillan"), "realista": tr("realista, duele de verdad y el perito es más listo"), "no": tr("no")},
                tr("En el móvil, Encargos y oficios: buscar un coche al que tirarte. Durante unos minutos, si un coche te arrolla a pie, es tu caída: te guías por el motor "
                   "y te plantas delante. El perito valora la caída con una nota y alguna frase suya, y cobras según la nota: ni muy despacio ni muy deprisa. Si vas muy "
                   "deprisa te puedes lesionar; cuantas más veces en el mismo día, más sospecha, y si te pilla, no cobras, te queda un antecedente y te busca la policía. "
                   "Con normal, que es lo de serie, como se ha dicho; con suave, duele la mitad y casi nunca te pillan; con realista, duele más, puede matarte y te pillan más; "
                   "con no, no hay fraude. ") + SERVIDOR),
        lista_p("recados_vecinos", tr("Recados de los vecinos"), frec,
                tr("Algunas mañanas los vecinos te piden recados en el móvil, Encargos y oficios: la abuela que no vuelve, el gato del tejado, llevarle la compra a quien no "
                   "puede, ayudar en una mudanza. Lo que buscas suena en su sitio y se coge con Intro; lo que llevas, el GPS te lleva. Pagan poco y suben el prestigio. Con "
                   "de vez en cuando, que es lo de serie, algunas mañanas; con a menudo, más; con pocas veces, menos; con nunca, no hay recados. ") + SERVIDOR),
        lista_p("rituales_oficio", tr("Rituales con los compañeros"), frec,
                tr("Al acabar un turno de trabajo, a veces los compañeros te proponen uno de sus rituales: la apuesta del café, la carrera de carretillas, el concurso de "
                   "pesca, el silbido del capataz. Te lo dicen al salir y te esperan un rato: te apuntas en el móvil, Encargos y oficios. Son juegos cortos de oído (Intro al oír la señal, flechas alternando, repetir una serie); F1 dice las teclas. Si ganas, sube tu relación con los "
                   "compañeros de ese oficio y, con buena relación, te invitan de vez en cuando. Puedes decir que no. Respeta la velocidad del juego, el tiempo de más y los "
                   "reflejos que se resuelven solos (salvo si se apuesta dinero). Con de vez en cuando, que es lo de serie, alguna vez; con a menudo, más; con pocas "
                   "veces, menos; con nunca, no hay rituales. ") + SERVIDOR),
        si_no("asignaturas_sueltas", tr("Asignaturas sueltas en la universidad"),
              tr("Con sí, que es lo de serie, en la Universidad de San Lucero hay asignaturas sueltas y cortas que se aprueban con un juego de oído y abren algo: Retórica, un "
                 "alegato final en tu juicio que rebaja la pena; Derecho práctico, multas más baratas; Química, preparar un botiquín casero en el laboratorio; Idiomas para "
                 "el turismo, hacer de guía en los monumentos; Música y ritmo, tocar en los bares por las propinas. Lo aprobado se queda. Necesita la universidad. Con no, "
                 "no salen. ") + SERVIDOR, depende=D("vida_universidad")),
        lista_p("carreras_ilegales", tr("Carreras ilegales"),
                {"normal": tr("algunas noches"), "muchas": tr("muchas noches"), "pocas": tr("pocas noches"), "nunca": tr("nunca")},
                tr("Algunas noches te llega un mensaje con el sitio de una carrera ilegal, y en los talleres, de noche, siempre hay alguien con ganas de un pique. Llega con tu "
                   "vehículo y párate cerca: te preguntan si corres y cuánto se apuesta. La carrera son unos puntos que marca el GPS (el piloto también sirve); en cada uno "
                   "te dicen cómo vas. Los rivales tienen nombre y coche. Si ganas, el bote y fama. Si te bajas del vehículo un rato, abandonas. Con algunas noches, que es "
                   "lo de serie; con muchas noches, casi todas; con pocas, menos; con nunca, no hay carreras ilegales. ") + SERVIDOR),
        lista_p("carreras_riesgo", tr("Riesgo de las carreras ilegales"),
                {"normal": tr("normal"), "mucha": tr("mucho, la policía aparece a menudo"), "poca": tr("poco, la policía casi nunca aparece")},
                tr("En cada punto de una carrera ilegal puede aparecer la policía: suena la sirena y te busca. Con normal, que es lo de serie, la probabilidad de los datos; "
                   "con mucho, el doble; con poco, menos de la mitad. ") + SERVIDOR,
                depende=D("carreras_ilegales", cuando=lambda c: c["carreras_ilegales"] != "nunca")),
    ] + __import__("juego.joyeria", fromlist=["x"]).opciones(lista_p, si_no, D) + furgon_blindado.opciones(lista_p)      # la joyería; el furgón blindado robado
