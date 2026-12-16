"""Las tildes, la eñe, la ce con cedilla y los diacríticos de otros idiomas en los cuadros de texto del juego (foro 1314).

Los eventos son los que manda Windows de verdad (se han mirado con el teclado español, mandando las teclas a una ventana
de pygame): con una tecla muerta, la pulsación del acento trae el signo en «unicode» aunque no se escribe nada, y la
letra acentuada llega con la tecla siguiente, en la pulsación y como texto (TEXTINPUT). El juego escribía «`à» en vez de
«à». Aquí se le dan al bucle del juego (App.atender) tal cual, un fotograma cada vez.
"""
import pygame

from juego.app import sin_letras_que_no_llegan
from juego.menus import EntradaTexto

ALTGR = pygame.KMOD_LCTRL | pygame.KMOD_RALT          # AltGr en Windows: Control izquierdo y Alt derecho


def _tecla(key, unicode="", mod=0):
    return pygame.event.Event(pygame.KEYDOWN, key=key, mod=mod, unicode=unicode, scancode=0)


def _suelta(key, mod=0):
    return pygame.event.Event(pygame.KEYUP, key=key, mod=mod, unicode="", scancode=0)


def _texto(t):
    return pygame.event.Event(pygame.TEXTINPUT, text=t)


def _letra(key, c, mod=0):
    """Una tecla normal: la pulsación, el texto y la tecla soltada, en el mismo fotograma."""
    return [_tecla(key, c, mod), _texto(c), _suelta(key, mod)]


def _muerta(key, signo):
    """Una tecla muerta: la pulsación (con su signo, o sin nada) y la tecla soltada, sin texto."""
    return [_tecla(key, signo), _suelta(key)]


def _cuadro(robot):
    app = robot.app
    app.cfg["cuadro_windows"] = "no"
    m = EntradaTexto(app, "Nombre", lambda t: None, maximo=60)
    app.abrir(m)
    return m


def _escribir(robot, fotogramas):
    m = _cuadro(robot)
    for eventos in fotogramas:
        robot.app.atender(eventos)
        robot.frames(1)
    return m.texto


def test_acento_grave_y_agudo_con_tecla_muerta(robot):
    grave, agudo = 96, 180                              # las teclas muertas del teclado español: ` (y ^ con Mayúsculas) y ´
    fotogramas = [_letra(pygame.K_c, "c"), _letra(pygame.K_a, "a"), _letra(pygame.K_m, "m"), _letra(pygame.K_i, "i"),
                  _muerta(agudo, ""), _letra(pygame.K_o, "ó"), _letra(pygame.K_n, "n"),
                  _letra(pygame.K_SPACE, " "), _muerta(grave, "`"), _letra(pygame.K_a, "à")]
    assert _escribir(robot, fotogramas) == "camión à"


def test_la_tecla_muerta_y_su_letra_en_el_mismo_fotograma(robot):
    eventos = _muerta(96, "`") + _letra(pygame.K_e, "è") + _muerta(94, "^") + _letra(pygame.K_o, "ô") + _muerta(126, "~") + _letra(pygame.K_a, "ã")
    assert _escribir(robot, [eventos]) == "èôã"


def test_dos_veces_el_acento_o_acento_y_espacio_escriben_el_signo(robot):
    # Dos veces la tecla del acento: Windows manda el signo dos veces como texto. Acento y espacio: el signo solo.
    dos = [_tecla(180, ""), _suelta(180), _tecla(180, "´"), _texto("´"), _texto("´"), _suelta(180)]
    espacio = _muerta(96, "`") + [_tecla(pygame.K_SPACE, "`"), _texto("`"), _suelta(pygame.K_SPACE)]
    assert _escribir(robot, [dos, espacio]) == "´´`"


def test_enye_cedilla_y_letras_con_altgr(robot):
    fotogramas = [_letra(241, "ñ"), _letra(231, "ç"), _letra(pygame.K_a, "ą", ALTGR), _letra(pygame.K_l, "ł", ALTGR),
                  _letra(pygame.K_z, "ż", ALTGR), _letra(pygame.K_a, "Ą", ALTGR | pygame.KMOD_LSHIFT)]
    assert _escribir(robot, fotogramas) == "ñçąłżĄ"


def test_metodo_de_entrada_vietnamita_y_chino(robot):
    # Con un método de entrada (Telex, el pinyin), lo que se compone llega solo como texto, sin pulsación; Telex borra
    # antes la vocal que acaba de escribir y la manda con su tilde.
    fotogramas = [_letra(pygame.K_v, "v"), _letra(pygame.K_i, "i"), _letra(pygame.K_e, "e"),
                  [_tecla(pygame.K_BACKSPACE), _suelta(pygame.K_BACKSPACE), _texto("ê")],
                  [_tecla(pygame.K_BACKSPACE), _suelta(pygame.K_BACKSPACE), _texto("ệ")],
                  _letra(pygame.K_t, "t"), [_texto(" ")], [_texto("你好")]]
    assert _escribir(robot, fotogramas) == "việt 你好"


def test_una_pulsacion_sin_texto_detras_no_escribe():
    ev = sin_letras_que_no_llegan(_muerta(96, "`") + _letra(pygame.K_a, "à"))
    assert ev[0].unicode == "" and ev[2].unicode == "à"
    assert sin_letras_que_no_llegan([_tecla(pygame.K_a, "a"), _texto("a")])[0].unicode == "a"
