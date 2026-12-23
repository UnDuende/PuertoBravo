"""Las opciones de los canales de voz aparte (Opciones, Voz): la radio de la policía, el GPS y, con otra voz común, los cruces,
los avisos y el combate, pueden hablar por el lector de pantalla, como siempre, o con su propia voz de Windows, a la vez que
el lector y sin cortarse el uno al otro. La voz
de cada canal y su cola están en juego/voz.py (CanalVoz); aquí, lo que se elige y cómo se oye al cambiarlo."""
from .i18n import tr
from . import opciones_dep as dep
from . import sapi, voz
from .menus import Opcion


def _muestra(app, canal):
    """La frase que dice el canal al cambiar su voz, su velocidad o su volumen: así se oye cómo queda."""
    texto = {"policia": tr("Radio: así suena la radio de la policía."), "gps": tr("Así suena el GPS: en 50 metros, gira a la derecha."),
             "cruces": tr("Así suenan los cruces: calle del Puerto con avenida del Mar."), "avisos": tr("Así suenan los avisos: empieza a llover."),
             "combate": tr("Así suena el combate: un enemigo a 20 metros, detrás.")}[canal]
    app.voz.decir(texto, True, guardar=False, canal=canal)


def opciones(app, lista_p):
    """Las opciones: por dónde va cada canal y, con la voz de Windows, qué voz, su velocidad y su volumen."""
    cfg = app.cfg
    lector_activo = dep.Depende("voz_sapi", cuando=lambda c: not c["voz_sapi"])
    nombres = {"lector": tr("por el lector de pantalla"), "windows": tr("con su propia voz de Windows, a la vez que el lector")}

    def comparten(canal):
        """Los canales que usan esa voz: la de los avisos es de los cruces, los avisos y el combate."""
        return voz.CANALES_AVISOS if canal == "avisos" else (canal,)

    def con_su_voz(canal):
        suyos = ["voz_canal_" + c for c in comparten(canal)]
        return dep.Depende("voz_sapi", *suyos, cuando=lambda c: not c["voz_sapi"] and any(c[k] == "windows" for k in suyos))

    def muestra_voz(canal):
        _muestra(app, next((c for c in comparten(canal) if cfg["voz_canal_" + c] == "windows"), canal))

    def numero(clave, canal, nombre, minimo, maximo, paso, ayuda_):
        def aj(d):
            cfg[clave] = max(minimo, min(maximo, cfg[clave] + paso * d))
            muestra_voz(canal)
        return dep.marcar(Opcion(lambda: f"{nombre}: {cfg[clave]}", ajuste=aj, ayuda=ayuda_), clave, nombre, con_su_voz(canal))

    def cual(canal, nombre):
        """Qué voz de Windows habla en el canal: la de Windows o una de las instaladas, con su muestra."""
        clave = "voz_canal_%s_voz" % canal

        def aj(d):
            lista = [""] + sapi.voces()
            i = lista.index(cfg[clave]) if cfg[clave] in lista else 0
            cfg[clave] = lista[(i + d) % len(lista)]
            muestra_voz(canal)
        return dep.marcar(Opcion(lambda: f"{nombre}: {cfg[clave] or tr('la que tenga puesta Windows')}", ajuste=aj,
                                 ayuda=tr("Las voces que tienes instaladas en Windows. Al pasar por cada una con las flechas izquierda y derecha se oye una frase de muestra con ella. "
                                          "Con la que tenga puesta Windows, que es lo de serie, habla la voz predeterminada. Solo salen las voces que Windows ofrece a los programas: "
                                          "algunas de las del Narrador, como las naturales, no las ofrece. Si más adelante quitas de Windows la que elegiste, habla la predeterminada.")),
                          clave, nombre, con_su_voz(canal))

    def canal_op(canal, nombre, ayuda_):
        return lista_p("voz_canal_" + canal, nombre, nombres, ayuda_, muestra=lambda: _muestra(app, canal), depende=lector_activo)

    comun = tr(" Con su propia voz de Windows, lo dice una voz de Windows aparte, a la vez que tu lector: ni le corta ni él la corta, y sus avisos esperan turno "
               "entre ellos para que no se pierda ninguno, salvo el que ya no vale. Su velocidad y su volumen se ajustan justo debajo. "
               "Todo sigue yendo al braille, al historial de Re Pág y al registro de la sesión. Solo cuenta si el juego habla con tu lector de pantalla: "
               "con la voz de Windows en lugar del lector, o sin lector abierto, todo lo dice la voz de Windows de siempre. Se aplica al momento.")
    tuyo = tr(" Sirve si tu lector se calla al andar o al correr: muchos lectores se callan con cada tecla, y esta voz no. "
              "Los cruces, los avisos y el combate se eligen por separado, pero los que elijas comparten una sola voz, para que no hablen tres a la vez.")
    return [
        canal_op("policia", tr("Voz de la radio de la policía"),
                 tr("Con qué voz se oye la radio de la policía: la del escáner o la de una patrulla robada cuando te buscan, lo que encuentra la científica, "
                    "y de agente, los avisos de la emisora. Con por el lector de pantalla, que es lo de serie, la lee tu lector, como todo lo demás.") + comun),
        cual("policia", tr("Qué voz de Windows es la de la radio de la policía")),
        numero("voz_canal_policia_velocidad", "policia", tr("Velocidad de la voz de la radio de la policía"), -10, 10, 1,
               tr("De menos diez a diez. Solo con la radio de la policía en su propia voz de Windows. Al cambiarla, la radio dice una frase de muestra.")),
        numero("voz_canal_policia_volumen", "policia", tr("Volumen de la voz de la radio de la policía"), 0, 100, 10,
               tr("De cero a cien. Solo con la radio de la policía en su propia voz de Windows. Al cambiarlo, la radio dice una frase de muestra.")),
        canal_op("gps", tr("Voz del GPS"),
                 tr("Con qué voz se oye el GPS: sus indicaciones, la G, la llegada, los cruces y las calles al volante y lo que dice el piloto mientras conduce. "
                    "Con por el lector de pantalla, que es lo de serie, lo lee tu lector, como todo lo demás. En el GPS solo vale la última indicación: "
                    "si llega otra mientras espera la anterior, se dice la nueva.") + comun),
        cual("gps", tr("Qué voz de Windows es la del GPS")),
        numero("voz_canal_gps_velocidad", "gps", tr("Velocidad de la voz del GPS"), -10, 10, 1,
               tr("De menos diez a diez. Solo con el GPS en su propia voz de Windows. Al cambiarla, el GPS dice una frase de muestra.")),
        numero("voz_canal_gps_volumen", "gps", tr("Volumen de la voz del GPS"), 0, 100, 10,
               tr("De cero a cien. Solo con el GPS en su propia voz de Windows. Al cambiarlo, el GPS dice una frase de muestra.")),
        canal_op("cruces", tr("Voz de los cruces y las calles"),
                 tr("Con qué voz se oyen los cruces: a pie, y al volante aunque el GPS vaya por el lector. Con por el lector de pantalla, que es lo de serie, los lee tu lector.") + tuyo + comun),
        canal_op("avisos", tr("Voz de los avisos de lo que pasa"),
                 tr("Con qué voz se oye lo que pasa sin que lo pidas: el tiempo, los sucesos, los mensajes, lo que dice la gente. Lo que contesta a una tecla tuya y los menús siguen por tu lector. "
                    "Con por el lector de pantalla, que es lo de serie, lo lee tu lector.") + tuyo + comun),
        canal_op("combate", tr("Voz del combate"),
                 tr("Con qué voz se oye lo que pasa en una pelea: quién te apunta, quién cae, tu salud y tu chaleco. Con por el lector de pantalla, que es lo de serie, lo lee tu lector.") + tuyo + comun),
        cual("avisos", tr("Qué voz de Windows es la de los cruces, los avisos y el combate")),
        numero("voz_canal_avisos_velocidad", "avisos", tr("Velocidad de la voz de los cruces, los avisos y el combate"), -10, 10, 1,
               tr("De menos diez a diez. Es la misma voz para los tres, los que hayas puesto en su propia voz de Windows. Al cambiarla dice una frase de muestra.")),
        numero("voz_canal_avisos_volumen", "avisos", tr("Volumen de la voz de los cruces, los avisos y el combate"), 0, 100, 10,
               tr("De cero a cien. Es la misma voz para los tres, los que hayas puesto en su propia voz de Windows. Al cambiarlo dice una frase de muestra.")),
    ]
