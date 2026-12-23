"""La voz habla menos y dice antes lo que importa: las instrucciones que quita «poco», los avisos cortos, la prioridad al
conducir y en las persecuciones, la voz de Windows aparte para cruces, avisos y combate, elegir qué voz es cada una, lo que
no se repite en el historial y la etiqueta del tono que algunas voces leían."""
import types

import pygame
import pytest

from ayudas import partida
from ayudas.menus import cambiar_opcion
from juego import avisos_voz, clima, emergencias, lector, sapi, vestuario
from juego import voz as V
from juego.config import OPCIONES, POR_DEFECTO
from juego.entidades import Persona
from test_voz_canales import LectorFalso, SapiFalsa, voz_con_lector      # noqa: F401  (el fixture y las voces de mentira)


# ------------------------------------------------------------------ «poco» quita todas las instrucciones
@pytest.mark.parametrize("entera, queda", [
    ("Caminas solo hacia el puerto. Mantén Mayúsculas para correr. Cualquier flecha te detiene.", "Caminas solo hacia el puerto."),
    ("Te queda poco aire. Con la X vuelves a subir.", "Te queda poco aire."),
    ("Estás agachado y por eso vas despacio. Pulsa X para levantarte.", "Estás agachado y por eso vas despacio."),
    ("No hay nadie. Usa el radar con Tabulador para encontrar uno.", "No hay nadie."),
    ("Se abre la puerta. Intro lo confirma. Escape sale.", "Se abre la puerta."),
    ("Suena la emisora. La T la apaga. También con Control F7.", "Suena la emisora."),
    ("Un corzo entre la maleza. Acércate y pulsa Intro para fotografiarlo.", "Un corzo entre la maleza."),
])
def test_poco_quita_todas_las_instrucciones(entera, queda):
    assert V.resumir(entera) == queda


@pytest.mark.parametrize("texto", [
    "Control de la policía en la salida, a 50 metros. Frena.",
    "Control a 50 metros, en la calle Mayor.",
    "Ana: No te rindas. Mantén la calma y todo irá bien.",
    "¡El vehículo está ardiendo! ¡Pulsa F para salir, va a explotar!",
    "Usan armas largas. La banda viene a por ti. Con la policía no se juega.",
    "Entras en el Ensanche. La avenida está cortada.",
])
def test_poco_no_quita_lo_que_no_es_una_instruccion(texto):
    assert V.resumir(texto) == texto


def test_en_chino_tambien_se_separan_las_frases():
    assert V.partir_frases("开始下雨。路面很滑！快走。") == ["开始下雨。", "路面很滑！", "快走。"]


def test_un_dialogo_de_la_historia_se_oye_entero_con_poco(robot):
    from juego.menus import Dialogo
    p = partida(robot)
    p.cfg["detalle_voz"] = "poco"
    p.app.abrir(Dialogo(p.app, [("Ana", "Escúchame. Recuerda lo que te dije. Puedes confiar en mí.")]))
    assert any("Recuerda lo que te dije. Puedes confiar en mí." in t for t in robot.app.voz.registro[-3:]), robot.app.voz.registro[-3:]


def test_la_frase_de_caminar_solo_dice_como_corres_de_verdad(robot):
    p = partida(robot)
    p.gps = {"nombre": "el puerto", "dest": (0, 0), "ruta": []}
    p.cfg["correr_alternar"] = True
    p.alternar_paseo()
    assert "Mantén" not in robot.app.voz.registro[-1] and "Pulsa Mayúsculas para correr" in robot.app.voz.registro[-1]
    p.alternar_paseo()
    p.cfg["correr_alternar"] = False
    p.alternar_paseo()
    assert "Mantén Mayúsculas para correr" in robot.app.voz.registro[-1]
    p.alternar_paseo()
    p.cfg["detalle_voz"] = "poco"
    p.alternar_paseo()
    assert robot.app.voz.registro[-1] == "Caminas solo hacia el puerto."


# ------------------------------------------------------------------ la etiqueta del tono y el nombre de la ropa
class _ObjetoSapi:
    def __init__(self):
        self.dicho = []

    def Speak(self, texto, marcas):
        self.dicho.append((texto, marcas))


@pytest.fixture
def voz_windows():
    v = sapi.clase().__new__(sapi.clase())
    v.object, v._pitch = _ObjetoSapi(), 0
    return v


def test_con_el_tono_normal_no_se_manda_ninguna_marca(voz_windows):
    voz_windows.speak("Radio: a menos de 5 < 6 & sigue.")
    texto, marcas = voz_windows.object.dicho[-1]
    assert texto == "Radio: a menos de 5 < 6 & sigue." and marcas & sapi.SIN_XML and not marcas & sapi.CON_XML


def test_con_otro_tono_la_marca_no_lleva_cierre_que_leer(voz_windows):
    voz_windows.set_pitch(4)
    voz_windows.speak("Uno < dos & tres.")
    texto, marcas = voz_windows.object.dicho[-1]
    assert "</" not in texto and 'absmiddle="4"' in texto and "Uno &lt; dos &amp; tres." in texto and marcas & sapi.CON_XML


def test_todas_las_voces_de_windows_del_juego_son_la_que_no_lee_marcas():
    from accessible_output2.outputs.sapi5 import SAPI5
    clases = lector._clases()
    assert SAPI5 not in clases and sapi.clase() in clases


def test_la_radio_dice_bien_el_nombre_del_equipo(robot, monkeypatch):
    p = partida(robot)
    p.datos["prendas"] = [{"id": "x", "nombre": "Camiseta del Atlético Bravo", "precio": 1}]
    p.j.ropa = "camiseta del atlético bravo"
    assert vestuario.ropa_txt(p) == "camiseta del Atlético Bravo"
    dichas = []
    monkeypatch.setattr(p, "pol_radio", lambda clave, *a, **kw: dichas.append((clave, kw)) or True)
    monkeypatch.setattr(p, "pol_hay_contacto", lambda: True)
    p.pol_radio_describir()
    x, y = p.pos()
    p.pol_ultimo = (x - 20, y)
    p.pol_radio_describir()
    assert dichas[-1][0] == "radio_pie" and dichas[-1][1]["ropa"] == "camiseta del Atlético Bravo"


# ------------------------------------------------------------------ el historial, sin repetidas
def test_el_rescate_no_llena_el_historial_de_animos(robot):
    p = partida(robot)
    esc = next(e for e in emergencias.lista(p, "rescates") if e.get("victimas")) if emergencias.lista(p, "rescates") else {"nombre": "Prueba", "victimas": [{"quien": "alguien"}]}
    f = emergencias.EscenaRescate(p, esc, {"nombre": "el puerto"})
    p.app.abrir(f)
    f.ocupado = 30.0
    frase = emergencias.AJ.lista("frases_ocupado")[0]
    n = len(p.voz.registro)
    for _ in range(12):
        f.tecla_propia(pygame.K_LEFT)
    assert p.voz.registro[n:].count(frase) == 1                              # se oye una vez, no con cada tecla
    assert frase not in p.voz.historial


def test_lo_mismo_dos_veces_seguidas_entra_una_vez_en_el_historial(robot):
    p = partida(robot)
    p.decir("Pared.")
    for _ in range(5):
        p.decir("Pared.")
    assert list(p.voz.historial).count("Pared.") == 1
    assert p.voz.registro[-6:] == ["Pared."] * 6                             # oírse, se oye igual
    p.decir("Sigues andando.")
    p.decir("Pared.")
    assert list(p.voz.historial)[-3:] == ["Pared.", "Sigues andando.", "Pared."]


# ------------------------------------------------------------------ avisos completos o cortos
def test_el_tiempo_corto_dice_solo_lo_que_cambia_y_el_historial_guarda_todo(robot):
    p = partida(robot)
    assert POR_DEFECTO["avisos_detalle"] == "completos" and OPCIONES["avisos_detalle"] == ["completos", "cortos"]
    p.cl_empezar("lluvia")
    assert robot.app.voz.registro[-1] == clima.TIEMPOS["lluvia"]["anuncio"][0]
    p.cfg["avisos_detalle"] = "cortos"
    cortos = {"lluvia": "Empieza a llover.", "niebla": "Entra la niebla.", "levante": "Se levanta el levante.", "calor": "Aprieta el calor.",
              "temporal": "Temporal en la costa.", "gota_fria": "¡Gota fría!"}
    for ident, corto in cortos.items():
        p.cl_empezar(ident)
        assert robot.app.voz.registro[-1] == corto
        assert p.voz.historial[-1] == clima.TIEMPOS[ident]["anuncio"][0]
    p._cl_acabar({"id": "temporal"})
    assert robot.app.voz.registro[-1] == "El temporal amaina."


def test_un_tiempo_de_un_mod_sin_frase_corta_dice_su_primera_frase(robot, monkeypatch):
    p = partida(robot)
    p.cfg["avisos_detalle"] = "cortos"
    monkeypatch.setitem(clima.TIEMPOS, "granizo", dict(clima.TIEMPOS["lluvia"], id="granizo", anuncio=["Cae granizo. Métete en un portal."], anuncio_corto=[]))
    p.cl_empezar("granizo")
    assert robot.app.voz.registro[-1] == "Cae granizo."


def test_la_ambulancia_de_lejos_solo_al_historial(robot):
    p = partida(robot)
    x, y = p.pos()
    n = len(p.voz.registro)
    p.sis.avisos_voz.entorno("Se oye una ambulancia.", x + 200, y)
    assert p.voz.registro[n:] == ["Se oye una ambulancia."]                  # completos, como siempre
    p.cfg["avisos_detalle"] = "cortos"
    p.sis.avisos_voz.entorno("Llega la ambulancia.", x + 200, y)
    assert p.voz.registro[n:] == ["Se oye una ambulancia."] and p.voz.historial[-1] == "Llega la ambulancia."
    p.sis.avisos_voz.entorno("Llega la ambulancia aquí.", x + 5, y)
    assert robot.app.voz.registro[-1] == "Llega la ambulancia aquí."


# ------------------------------------------------------------------ la prioridad
class Reloj:
    def __init__(self):
        self.t = 100.0

    def __call__(self):
        return self.t


@pytest.fixture
def con_prisa(voz_con_lector):
    v, nvda = voz_con_lector
    v.turnos.reloj = Reloj()
    v.cfg["voz_prioridad"] = "conducir"
    v.turnos.estado = lambda: "prisa"
    return v, nvda, v.turnos.reloj


def test_de_serie_nada_cambia_aunque_haya_prisa(voz_con_lector):
    v, nvda = voz_con_lector
    v.turnos.estado = lambda: "prisa"
    assert POR_DEFECTO["voz_prioridad"] == "no"
    for prio in ("secundario", "normal", "urgente"):
        v.decir("Aviso %s." % prio, prioridad=prio)
    assert nvda.dicho == ["Aviso secundario.", "Aviso normal.", "Aviso urgente."] and nvda.cortes == 0


def test_lo_urgente_corta_y_lo_normal_no_se_pierde(con_prisa):
    v, nvda, reloj = con_prisa
    largo = "Los sanitarios bajan de la ambulancia y atienden a los heridos en la acera de enfrente."
    v.decir(largo)
    v.decir("Otro aviso normal.")
    assert nvda.dicho == [largo]                                             # el segundo espera
    v.decir("¡Pinchos a 40 metros!", prioridad="urgente")
    assert nvda.dicho[-1] == "¡Pinchos a 40 metros!" and nvda.cortes == 1
    v.decir("¡Curva cerrada!", prioridad="urgente")
    assert nvda.dicho[-1] == "¡Pinchos a 40 metros!"                         # lo urgente no corta a lo urgente
    for _ in range(40):
        reloj.t += 0.5
        v.paso()
    assert nvda.dicho[2] == "¡Curva cerrada!" and "Otro aviso normal." in nvda.dicho
    assert nvda.dicho.count(largo) == 2                                      # se cortó al empezar: se vuelve a decir
    assert nvda.cortes == 1
    assert [t for t in v.historial] == [largo, "Otro aviso normal.", "¡Pinchos a 40 metros!", "¡Curva cerrada!"]


def test_lo_secundario_espera_y_si_ya_no_vale_se_queda_en_el_historial(con_prisa):
    v, nvda, reloj = con_prisa
    giro = "Gira a la derecha por la avenida del Puerto, detrás de la gasolinera."
    v.decir(giro, canal="gps")
    v.decir("Los tuyos se levantan.", prioridad="secundario")
    assert nvda.dicho == [giro]
    for k in range(12):                                                      # la carretera no para de hablar
        reloj.t += 2.0
        v.paso()
        v.decir("Curva %d a la izquierda, muy cerrada, cuidado con ella." % k, prioridad="urgente")
    for _ in range(60):                                                      # y acaba de decir las curvas: lo urgente no se pierde
        reloj.t += 0.5
        v.paso()
    assert "Los tuyos se levantan." not in nvda.dicho and "Los tuyos se levantan." in v.historial
    v.decir("Anochece.", prioridad="secundario")                             # con un hueco, se dice
    assert nvda.dicho[-1] == "Anochece."


def test_un_aviso_normal_se_dice_siempre_aunque_no_haya_hueco(con_prisa):
    v, nvda, reloj = con_prisa
    v.decir("¡Curva!", prioridad="urgente")
    v.decir("Te están robando el coche.")
    for k in range(20):
        v.decir("¡Curva número %d, muy cerrada, a la izquierda y luego otra!" % k, prioridad="urgente")
        reloj.t += 1.0
        v.paso()
    assert "Te están robando el coche." in nvda.dicho


def test_lo_que_pides_con_una_tecla_se_oye_al_momento(con_prisa):
    v, nvda, reloj = con_prisa
    v.decir("¡Pinchos a 40 metros, en tu carril!", prioridad="urgente")
    v.decir("90 kilómetros por hora.", True)
    assert nvda.dicho[-1] == "90 kilómetros por hora."


def test_del_gps_solo_espera_la_ultima_indicacion(con_prisa):
    v, nvda, reloj = con_prisa
    v.decir("¡Una patrulla corta la calle delante de ti!", prioridad="urgente")
    v.decir("Cruce con la calle Mayor.", canal="cruces_gps")
    v.decir("Cruce con la calle Menor.", canal="cruces_gps")
    for _ in range(20):
        reloj.t += 0.5
        v.paso()
    assert nvda.dicho[1:] == ["Cruce con la calle Menor."]


def test_la_partida_sabe_cuando_hay_prisa(robot):
    p = partida(robot)
    s = p.sis.avisos_voz
    p.cfg["voz_prioridad"] = "persecuciones"
    assert s.estado() == "calma"
    p.j.estrellas = 2
    assert s.estado() == "prisa"
    p.j.estrellas = 0
    p.j.veh = types.SimpleNamespace(vel=15.0, x=p.j.x, y=p.j.y)
    assert s.estado() == "calma"
    p.cfg["voz_prioridad"] = "conducir"
    assert s.estado() == "prisa"
    p.j.veh = None
    enemigo = Persona("enemigo", p.j.x + 8, p.j.y, "Alguien")
    enemigo.hostil = True
    p.personas.append(enemigo)
    assert s.estado() == "prisa"
    p.personas.remove(enemigo)
    robot.tecla(pygame.K_ESCAPE)
    assert s.estado() == "pausa"


def test_en_la_partida_lo_secundario_no_se_oye_hasta_que_hay_hueco(robot):
    p = partida(robot)
    p.cfg["voz_prioridad"] = "persecuciones"
    p.j.estrellas = 1
    reloj = p.voz.turnos.reloj = Reloj()
    n = len(p.voz.registro)
    p.decir("¡Control a 60 metros!", prioridad="urgente")
    p.app.decir("Mensaje de tu casera.", prioridad="secundario")
    assert p.voz.registro[n:] == ["¡Control a 60 metros!"] and p.voz.historial[-1] == "Mensaje de tu casera."
    reloj.t += 6.0
    p.voz.paso()
    assert p.voz.registro[n:] == ["¡Control a 60 metros!", "Mensaje de tu casera."]


# ------------------------------------------------------------------ cruces, avisos y combate con su voz
def test_cruces_avisos_y_combate_eligen_su_voz(voz_con_lector):
    v, nvda = voz_con_lector
    for c in ("cruces", "avisos", "combate"):
        assert POR_DEFECTO["voz_canal_" + c] == "lector" and OPCIONES["voz_canal_" + c] == ["lector", "windows"]
    v.decir("Calle Mayor con avenida del Puerto.", canal="cruces")
    assert nvda.dicho == ["Calle Mayor con avenida del Puerto."] and not SapiFalsa.creadas
    v.cfg["voz_canal_cruces"] = v.cfg["voz_canal_combate"] = "windows"
    v.cfg["voz_canal_avisos_velocidad"] = 3
    v.decir("Cruce con la calle Menor.", canal="cruces")
    v.decir("Un pandillero abatido.", canal="combate")
    v.decir("Amanece.", canal="avisos")                                      # los avisos, por el lector: no se han elegido
    assert len(SapiFalsa.creadas) == 1                                       # una sola voz para los tres
    voz = SapiFalsa.creadas[0]
    assert voz.dicho == ["Cruce con la calle Menor."] and voz.ajustes["velocidad"] == 3 and nvda.dicho[-1] == "Amanece."
    voz.hablar(False)
    v.paso()
    assert voz.dicho[-1] == "Un pandillero abatido."


def test_los_cruces_al_volante_siguen_con_el_gps_si_no_se_eligen(voz_con_lector):
    v, nvda = voz_con_lector
    v.cfg["voz_canal_gps"] = "windows"
    v.decir("Cruce con la calle Mayor.", canal="cruces_gps")
    assert v.canales["gps"].salida.dicho == ["Cruce con la calle Mayor."]
    v.cfg["voz_canal_cruces"] = "windows"
    v.decir("Cruce con la calle Menor.", canal="cruces_gps")
    assert v.canales["avisos"].salida.dicho == ["Cruce con la calle Menor."]


def test_la_partida_manda_los_avisos_a_su_voz_y_lo_que_pides_al_lector(robot, monkeypatch):
    p = partida(robot)
    vistos = []
    monkeypatch.setattr(p.voz, "decir", lambda texto, interrumpir=False, **kw: vistos.append((texto, kw.get("canal"))))
    p.decir("Amanece.")
    p.decir("Vas a 40.", True)
    p.decir("Radio.", canal="policia")
    assert vistos == [("Amanece.", "avisos"), ("Vas a 40.", None), ("Radio.", "policia")]


# ------------------------------------------------------------------ elegir la voz de Windows
class SapiConVoces(SapiFalsa):
    def set_voice(self, nombre):
        if nombre not in ("Marta", "Pablo"):
            raise KeyError(nombre)
        self.ajustes["voz"] = nombre


def test_cada_canal_con_su_voz(voz_con_lector):
    v, nvda = voz_con_lector
    v.crear_canal = SapiConVoces
    v.cfg.update({"voz_canal_gps": "windows", "voz_canal_policia": "windows", "voz_canal_gps_voz": "Marta", "voz_canal_policia_voz": "Pablo"})
    v.decir("Gira.", canal="gps")
    v.decir("Radio.", canal="policia")
    assert v.canales["gps"].salida.ajustes["voz"] == "Marta" and v.canales["policia"].salida.ajustes["voz"] == "Pablo"
    v.cfg["voz_canal_gps_voz"] = ""                                          # vuelve a la de Windows: se abre otra vez
    v.canales["gps"].salida.hablar(False)
    v.decir("Sigue recto.", canal="gps")
    assert "voz" not in v.canales["gps"].salida.ajustes and v.canales["gps"].salida.dicho == ["Sigue recto."]


def test_una_voz_que_ya_no_esta_no_deja_mudo_al_gps(voz_con_lector):
    v, nvda = voz_con_lector
    v.crear_canal = SapiConVoces
    v.cfg.update({"voz_canal_gps": "windows", "voz_canal_gps_voz": "Una que se desinstaló"})
    v.decir("Gira.", canal="gps")
    assert v.canales["gps"].salida.dicho == ["Gira."]


def test_opciones_en_el_menu(robot, monkeypatch):
    monkeypatch.setattr(sapi, "voces", lambda: ["Marta", "Pablo"])
    robot.nueva_partida()
    c = cambiar_opcion(robot, "voz_canal_gps_voz", con={"voz_canal_gps": "windows"})
    assert (c.antes, c.despues) == ("", "Marta")
    for clave in ("voz_canal_cruces", "voz_canal_avisos", "voz_canal_combate"):
        c = cambiar_opcion(robot, clave)
        assert (c.antes, c.despues) == ("lector", "windows")
    c = cambiar_opcion(robot, "voz_canal_avisos_velocidad", con={"voz_canal_combate": "windows"})
    assert c.despues == c.antes + 1
    assert cambiar_opcion(robot, "avisos_detalle").despues == "cortos"
    assert cambiar_opcion(robot, "voz_prioridad").despues == "persecuciones"
    assert cambiar_opcion(robot, "distancias").despues == "pies"


def test_los_numeros_estan_en_los_datos_y_en_el_editor():
    import json
    import os
    from editor.esquema import ESQUEMAS
    from juego import rutas
    d = json.load(open(os.path.join(rutas.DATOS, "accesibilidad.json"), encoding="utf-8"))["voz_avisos"][0]
    campos = {c["k"] for c in ESQUEMAS["ajuste_voz_avisos"]["campos"]}
    for k, v in avisos_voz.AJ._n.items():
        assert float(d[k]) == float(v) and k in campos
