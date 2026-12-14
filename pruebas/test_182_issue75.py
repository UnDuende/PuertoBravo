"""Issue 75: con el juego en inglés, al entrar en un servidor que pide el mundo (uno de una versión anterior), la radio de
la policía y todo lo que sale de los datos pasaba a decirse en español. Armar el mundo del servidor lee los datos tal
cual y dejaba los ajustes sin traducir; ahora se vuelven a poner en el idioma del juego."""
from juego import enlinea
from test_172_idiomas import _en_ingles


def test_mandar_el_mundo_al_servidor_no_deja_el_juego_en_espanol():
    out = _en_ingles(
        "from juego import enlinea, mundo, persecucion, estadio\n"
        "mundo.cargar_datos()\n"
        "antes = (persecucion.AJ.lista('radio_perdido'), estadio.AJ.lista('frases_relleno'))\n"
        "enlinea.mundo_servidor()\n"
        "despues = (persecucion.AJ.lista('radio_perdido'), estadio.AJ.lista('frases_relleno'))\n"
        "print(antes == despues)\n"
        "print(any('hemos perdido' in x for x in despues[0]))\n"
        "print(despues[0][0])\n")
    lineas = out.strip().splitlines()
    assert lineas[0] == "True" and lineas[1] == "False", out
    assert lineas[2].startswith("Dispatch"), out


def test_el_mundo_del_servidor_sigue_saliendo_en_espanol_y_con_la_misma_huella():
    out = enlinea.mundo_servidor()
    assert out["huella"] == "1d0b33876ae40ff3"
