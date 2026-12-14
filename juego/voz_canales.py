"""Las opciones de los canales de voz aparte (Opciones, Voz): la radio de la policía y el GPS pueden hablar por el lector de
pantalla, como siempre, o con su propia voz de Windows, a la vez que el lector y sin cortarse el uno al otro. La voz
de cada canal y su cola están en juego/voz.py (CanalVoz); aquí, lo que se elige y cómo se oye al cambiarlo."""
from .i18n import tr
from . import opciones_dep as dep
from .menus import Opcion


def _muestra(app, canal):
    """La frase que dice el canal al cambiar su voz, su velocidad o su volumen: así se oye cómo queda."""
    texto = tr("Radio: así suena la radio de la policía.") if canal == "policia" else tr("Así suena el GPS: en 50 metros, gira a la derecha.")
    app.voz.decir(texto, True, guardar=False, canal=canal)


def opciones(app, lista_p):
    """Las seis opciones: por dónde va cada canal y, con la voz de Windows, su velocidad y su volumen."""
    cfg = app.cfg
    lector_activo = dep.Depende("voz_sapi", cuando=lambda c: not c["voz_sapi"])
    nombres = {"lector": tr("por el lector de pantalla"), "windows": tr("con su propia voz de Windows, a la vez que el lector")}

    def numero(clave, canal, nombre, minimo, maximo, paso, ayuda_):
        def aj(d):
            cfg[clave] = max(minimo, min(maximo, cfg[clave] + paso * d))
            _muestra(app, canal)
        return dep.marcar(Opcion(lambda: f"{nombre}: {cfg[clave]}", ajuste=aj, ayuda=ayuda_), clave, nombre,
                          dep.Depende("voz_sapi", "voz_canal_" + canal, cuando=lambda c: not c["voz_sapi"] and c["voz_canal_" + canal] == "windows"))

    def canal_op(canal, nombre, ayuda_):
        return lista_p("voz_canal_" + canal, nombre, nombres, ayuda_, muestra=lambda: _muestra(app, canal), depende=lector_activo)

    comun = tr(" Con su propia voz de Windows, lo dice una voz de Windows aparte, a la vez que tu lector: ni le corta ni él la corta, y sus avisos esperan turno "
               "entre ellos para que no se pierda ninguno, salvo el que ya no vale. Su velocidad y su volumen se ajustan justo debajo. "
               "Todo sigue yendo al braille, al historial de Re Pág y al registro de la sesión. Solo cuenta si el juego habla con tu lector de pantalla: "
               "con la voz de Windows en lugar del lector, o sin lector abierto, todo lo dice la voz de Windows de siempre. Se aplica al momento.")
    return [
        canal_op("policia", tr("Voz de la radio de la policía"),
                 tr("Con qué voz se oye la radio de la policía: la del escáner o la de una patrulla robada cuando te buscan, lo que encuentra la científica, "
                    "y de agente, los avisos de la emisora. Con por el lector de pantalla, que es lo de serie, la lee tu lector, como todo lo demás.") + comun),
        numero("voz_canal_policia_velocidad", "policia", tr("Velocidad de la voz de la radio de la policía"), -10, 10, 1,
               tr("De menos diez a diez. Solo con la radio de la policía en su propia voz de Windows. Al cambiarla, la radio dice una frase de muestra.")),
        numero("voz_canal_policia_volumen", "policia", tr("Volumen de la voz de la radio de la policía"), 0, 100, 10,
               tr("De cero a cien. Solo con la radio de la policía en su propia voz de Windows. Al cambiarlo, la radio dice una frase de muestra.")),
        canal_op("gps", tr("Voz del GPS"),
                 tr("Con qué voz se oye el GPS: sus indicaciones, la G, la llegada, los cruces y las calles al volante y lo que dice el piloto mientras conduce. "
                    "Con por el lector de pantalla, que es lo de serie, lo lee tu lector, como todo lo demás. En el GPS solo vale la última indicación: "
                    "si llega otra mientras espera la anterior, se dice la nueva.") + comun),
        numero("voz_canal_gps_velocidad", "gps", tr("Velocidad de la voz del GPS"), -10, 10, 1,
               tr("De menos diez a diez. Solo con el GPS en su propia voz de Windows. Al cambiarla, el GPS dice una frase de muestra.")),
        numero("voz_canal_gps_volumen", "gps", tr("Volumen de la voz del GPS"), 0, 100, 10,
               tr("De cero a cien. Solo con el GPS en su propia voz de Windows. Al cambiarlo, el GPS dice una frase de muestra.")),
    ]
