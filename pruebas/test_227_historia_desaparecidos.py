"""«El secreto de los niños desaparecidos», la historia de Marli (misiones_marli.json, marli_historia.py), gracias a una
propuesta en el foro: el aviso del contenido y dejarla para otro momento, el sueño que queda en el diario, la turba, la
grabación, el rescate antes del amanecer, el soborno, el juicio y el final. Jugada de principio a fin como una persona:
llega a cada sitio, pulsa Intro, lee los diálogos y elige en los menús. Con su opción apagada no aparece; solo sin conexión
(contenido_en_linea.json, nunca_en_linea: desaparecidos) y fuera de la huella del mundo."""
import math
import random

import pygame

from juego import marli as MR, marli_historia as MH, marli_menus as MM
from juego.grabaciones import PantallaGrabacion
from juego.menus import Dialogo, Menu
from ayudas import partida, al_juego, camino_corto, texto

MISIONES = ("mrl1", "mrl2", "mrl3", "mrl4", "mrl5", "mrl6", "mrl7")
# Lo que elige quien juega en cada menú de la historia: el primero que empiece por uno de estos textos
ELIGE = ("Seguir con la historia", "Llevártela a una casa tuya", "En la vieja embotelladora", "Con Olmedo",
         "Abrir los candados con calma", "Agacharte", "Llevarte a la chica y el cuaderno", "Prometerle",
         "Dejarle hablar", "Sí: que lo publiquen")


def _p(robot):
    p = partida(robot, dinero=3000)
    camino_corto(robot.app)
    st = p.j.marli
    st.conocida, st.amistad = True, 30
    return p


def _a(p, l, x=None, y=None):
    if l.mapa != p.mundo.id:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    if p.j.veh:
        p.salir_vehiculo(forzado=True)
    p.j.x, p.j.y = (l.x + 1.0, l.y) if x is None else (x, y)


def _a_la_cabana(robot, p):
    al_juego(robot)
    _a(p, p.lugares[MR.LUGAR])
    robot.tecla(pygame.K_RETURN)
    robot.frames(2)


def _menu(robot, m):
    """Elige en un menú lo que elegiría quien juega esta historia."""
    for k, o in enumerate(m.opciones):
        if any(texto(o).startswith(t) for t in ELIGE):
            m.i = k
            break
    else:
        m.i = 0
    robot.tecla(pygame.K_RETURN)


def _actuar(p, ms):
    q = ms["def"]["pasos"][ms["paso"]]
    tipo, l, j = q["tipo"], p._lugar_paso(q), p.j
    if tipo in ("ir", "vigilar", "sigilo") and l is not None:
        _a(p, l, l.x + 3, l.y)
        j.agachado = tipo != "ir"
    elif tipo == "recoger":
        o = ms.get("objeto")
        if o is not None and not ms.get("recogido"):
            _a(p, p.lugares[ms["def"]["lugar"]], o.x, o.y)
            p.recoger(o)
    elif tipo == "escoltar":
        e, dest = ms.get("escolta"), p.lugares[q["destino"]]
        if not e:
            return
        if not e["contigo"]:
            _a(p, l, e["x"] + 2, e["y"])
            return
        _a(p, dest)
        e["x"], e["y"] = dest.x + 1, dest.y
    elif tipo == "seguir":
        o = ms.get("movil")
        if not o:
            return
        x, y = p.pos()
        if not o.get("visto", True):
            j.x, j.y = o["x"] + 25, o["y"]
        elif not 10 <= math.hypot(o["x"] - x, o["y"] - y) <= 20:
            k = max(0, min(o["i"], len(o["ruta"])) - 1)
            tx, ty = o["ruta"][k] if o["ruta"] else (o["x"] + 15, o["y"])
            r = math.hypot(tx - o["x"], ty - o["y"]) or 1.0
            j.x, j.y = o["x"] + (tx - o["x"]) / r * 15, o["y"] + (ty - o["y"]) / r * 15


def _jugar(robot, p, ident, tope=40000):
    """Empieza la misión en su sitio, con Intro, y la juega hasta el final. Devuelve los menús de la historia que ha visto."""
    m = next(x for x in p.datos["misiones"] if x["id"] == ident)
    al_juego(robot)
    _a(p, p.lugares[m["lugar"]])
    robot.tecla(pygame.K_RETURN)
    robot.frames(2)
    assert p.mision is not None and p.mision["def"]["id"] == ident, robot.dicho()[-400:]
    vistos = []
    for f in range(tope):
        robot.frames(1)
        cima = robot.app.pila[-1]
        if cima is not p:
            if isinstance(cima, Menu):
                vistos.append(str(cima.titulo))
                _menu(robot, cima)
            elif isinstance(cima, PantallaGrabacion):
                robot.tecla(pygame.K_ESCAPE)
            elif isinstance(cima, (Dialogo, MH.PantallaSuenoHistoria)):
                robot.tecla(pygame.K_RETURN)
            else:
                robot.tecla(pygame.K_ESCAPE)
            continue
        if p.mision is None:
            break
        if f % 5 == 0 and 0 <= p.mision["paso"] < len(p.mision["def"]["pasos"]):
            _actuar(p, p.mision)
    assert p.mision is None and ident in p.completadas, (ident, p.mision and p.mision["paso"], robot.dicho()[-600:])
    return vistos


# ====================================================================== cuándo aparece
def test_solo_aparece_con_su_opcion_conociendo_a_marli_y_sin_conexion(robot):
    p = _p(robot)
    disponibles = lambda: [m["id"] for m in p.misiones_disponibles() if m["id"].startswith("mrl")]      # noqa: E731
    assert disponibles() == ["mrl1"]
    p.j.marli.amistad = 5
    assert disponibles() == []
    p.j.marli.amistad = 30
    p.cfg["historias_delicadas"] = False
    assert disponibles() == []
    p.cfg["historias_delicadas"] = True
    p.cfg["marli"] = False
    assert disponibles() == []
    p.cfg["marli"] = True
    assert all(m.get("capitulo") == 19 for m in p.datos["misiones"] if m["id"].startswith("mrl"))
    from juego import mundo
    assert set(MISIONES) <= mundo.solo_sin_conexion(p.datos, "misiones")


def test_el_aviso_deja_la_historia_para_otro_momento_y_se_retoma_en_la_cabana(robot):
    p = _p(robot)
    _a_la_cabana(robot, p)
    assert p.mision is not None and p.mision["def"]["id"] == "mrl1"
    robot.frames(2)
    m = robot.app.pila[-1]
    assert isinstance(m, Menu) and "trata de personas" in robot.dicho() and not m.escapable
    assert all(o.ayuda for o in m.opciones)
    m.i = next(k for k, o in enumerate(m.opciones) if texto(o).startswith("Dejarla para otro momento"))
    robot.tecla(pygame.K_RETURN)
    robot.frames(2)
    assert p.mision is None and p.j.marli.historia.get("saltada")
    assert "mrl1" not in [x["id"] for x in p.misiones_disponibles()]
    _a_la_cabana(robot, p)                                        # sin la historia, Intro abre la cabaña
    robot.saltar_dialogos()                                       # el saludo de Marli, con su voz grabada
    cab = robot.app.pila[-1]
    assert isinstance(cab, Menu) and "Marli" in str(cab.titulo)
    cab.i = next(k for k, o in enumerate(cab.opciones) if texto(o).startswith("Decirle que quieres ayudar"))
    robot.tecla(pygame.K_RETURN)
    assert "mrl1" in [x["id"] for x in p.misiones_disponibles()]


def test_apagar_estas_historias_desde_el_aviso(robot):
    p = _p(robot)
    _a_la_cabana(robot, p)
    robot.frames(2)
    m = robot.app.pila[-1]
    m.i = next(k for k, o in enumerate(m.opciones) if texto(o).startswith("Apagar estas historias"))
    robot.tecla(pygame.K_RETURN)
    assert p.mision is None and p.cfg["historias_delicadas"] is False and "Opciones" in robot.dicho()[-300:]


# ====================================================================== de principio a fin
def test_la_historia_entera_de_principio_a_fin(robot, datos_de_serie):
    p = _p(robot)
    for e in MR.lista(p, "marli_escenas"):                        # sin azar en el ruido del rescate: lo que se mide es lo que eliges
        for s in e.get("salas") or []:
            for o in s.get("opciones") or []:
                o["riesgo"] = 0
    prestigio = p.j.ciudadania
    dinero0 = p.j.dinero
    p.reloj, dia = 10 * 60, p.dia                                 # por la mañana: el sueño es esa noche, y se duerme hasta las siete
    vistos = _jugar(robot, p, "mrl1")
    assert "Antes de empezar" in vistos
    diario = p.j.suenos_noche.diario
    assert diario and diario[-1]["id"] == MH.ID_SUENO and "todavía estoy aquí" in diario[-1]["texto"]
    assert diario[-1]["dia"] == dia + 1 and len(diario) == 1      # el sueño de la historia, al despertar, y ningún otro esa noche
    assert p.dia == dia + 1 and 7 * 60 <= p.reloj < 10 * 60, (p.dia, p.reloj)
    assert "Duermes" in robot.dicho() and p.j.marli.historia.get("aviso_visto")

    p.reloj = 11 * 60
    vistos = _jugar(robot, p, "mrl2")
    assert "La turba, en la puerta" in vistos
    assert p.reloj >= 21 * 60 or p.reloj < 5 * 60                 # la turba sube de noche
    assert MH.opcion_de(p, "mrl_turba") == 4 and p.j.marli.historia.get("alojada")
    muro = p.sis.marli.muro(random.Random(1))
    assert any(t in muro for t in MR.AJ.lista("frases_alojada"))
    en_el_muelle = p.vp_muro()                                    # lo que la historia dice que arde en El Muelle, de verdad en el móvil
    assert any("puerta de la bruja" in t for t in en_el_muelle[:4]), en_el_muelle

    robot.frames(30)                                              # «Durante días...»: Rosario espera unos días
    assert "mrl3" not in [x["id"] for x in p.misiones_disponibles()]
    assert any("días desde lo último de la historia de Marli" in t for t in p.falta_vida(next(x for x in p.datos["misiones"] if x["id"] == "mrl3")))
    p.pasar_horas(48)
    p.sis.marli._cada_rato()
    assert "mrl3" in [x["id"] for x in p.misiones_disponibles()] and "Nueva misión disponible: Lo que dice el agua" in robot.dicho()

    _jugar(robot, p, "mrl3")
    assert MH.opcion_de(p, "mrl_grabacion") == 1
    _jugar(robot, p, "mrl4")
    assert MH.opcion_de(p, "mrl_plan") == 1

    p.reloj = 15 * 60                                             # de tarde: la escena espera a las cuatro de la madrugada
    dia = p.dia
    _jugar(robot, p, "mrl5")
    h = p.j.marli.historia
    assert p.dia == dia + 1 and h["salvados"] == 9 and h["total"] == 9 and MH.opcion_de(p, "mrl_rescate") == 1
    assert h["pruebas_rescate"] == 2

    assert h["rescate_dia"] == p.dia and p.reloj >= 7 * 60        # amanece en la ermita
    rescate = p.dia

    _jugar(robot, p, "mrl6")
    assert MH.opcion_de(p, "mrl_soborno") == 3 and MH.opcion_de(p, "mrl_prensa") == 1
    assert p.j.dinero < dinero0 + 50000                           # grabó la llamada: no cobró el soborno
    assert any(t.startswith("El Faro:") for t in p.vp_muro())      # la portada de El Faro, en El Muelle
    robot.frames(30)
    assert "mrl7" not in [x["id"] for x in p.misiones_disponibles()]      # el juicio, unos días después
    p.pasar_horas(72)

    _jugar(robot, p, "mrl7")
    assert MH.opcion_de(p, "mrl_juicio") == 1
    st = p.j.marli
    assert h["fin"] == p.dia and h["aniversario"] == rescate + 30   # un mes de aquella madrugada
    assert "amuleto_manantial" in st.sabe and st.preparados["amuleto_manantial"] == 1
    assert p.j.ciudadania > prestigio
    assert "Final de la historia" in robot.dicho()
    dinero = p.j.dinero
    assert MM.cobrar(p, 80) and p.j.dinero == dinero                # las consultas, gratis desde entonces
    assert MM.usar(p, "amuleto_manantial") and p.sis.marli.activa("premonicion")
    assert [m["id"] for m in p.misiones_disponibles() if m["id"].startswith("mrl")] == []


# ====================================================================== las cuentas de las escenas
def test_el_rescate_cuenta_los_que_salen_y_el_velo_baja_el_ruido(robot):
    p = _p(robot)
    e = MR.ficha(p, "marli_escenas", "rescate")
    r = MH.rescate_inicio(p, e)
    assert r["quedan"] == 35 and r["riesgo"] == 1.0
    p.decisiones["mrl_plan"] = {"opcion": 1}
    assert MH.rescate_inicio(p, e)["quedan"] == 45
    p.decisiones["mrl_plan"] = {"opcion": 3}
    p.sis.marli.activar("velo", 60)
    assert abs(MH.rescate_inicio(p, e)["riesgo"] - 0.6) < 1e-9

    class Azar:
        def __init__(self, v):
            self.v = v

        def uniform(self, a, b):
            return self.v
    salas = e["salas"]
    r = MH.rescate_inicio(p, e)
    MH.rescate_elegir(r, salas[0]["opciones"][2], Azar(99))       # que esperen: no sale nadie, se quedan tres esperando
    assert r["salvados"] == 0 and r["esperan"] == 3
    MH.rescate_elegir(r, salas[1]["opciones"][2], Azar(0))        # a la fuerza, con ruido: uno se queda atrás
    assert r["salvados"] == 3 and r["ruido"]
    MH.rescate_elegir(r, salas[2]["opciones"][1], Azar(99))
    MH.rescate_elegir(r, salas[3]["opciones"][1], Azar(99))       # volver a por los que esperaban
    assert r["salvados"] == 7 and r["esperan"] == 0 and MH.rescate_resultado(e, r) == 2


def test_el_juicio_sale_de_las_pruebas(robot):
    p = _p(robot)
    e = MR.ficha(p, "marli_escenas", "juicio")
    assert MH.pruebas_juicio(p, e) == 2                           # solo la testigo
    p.j.marli.historia["pruebas_soborno"] = -3                    # aceptaste el dinero
    p.decisiones["mrl_plan"] = {"opcion": 2}
    assert MH.pruebas_juicio(p, e) < MR.num(e["parcial"])
    p.j.marli.historia["pruebas_soborno"] = 2
    p.decisiones.update(mrl_plan={"opcion": 1}, mrl_grabacion={"opcion": 1}, mrl_rescate={"opcion": 1}, mrl_prensa={"opcion": 1})
    assert MH.pruebas_juicio(p, e) >= MR.num(e["condena"])


def test_la_turba_segun_tu_vida(robot):
    p = _p(robot)
    e = MR.ficha(p, "marli_escenas", "turba")
    banda = next(o for o in e["opciones"] if o["requiere"] == "banda")
    p.j.banda = 0
    assert not MH.turba_vale(p, banda)
    p.j.banda = 5
    assert MH.turba_vale(p, banda)
    hablar = e["opciones"][0]
    p.j.ciudadania = 0
    bajo = MH.turba_exito(p, hablar)
    p.j.ciudadania = 80
    assert MH.turba_exito(p, hablar) == bajo + 40


# ====================================================================== las voces grabadas
def test_cada_frase_de_la_historia_y_de_marli_tiene_su_voz_en_espanol_y_en_ingles(robot):
    import os
    from juego import voces
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    p = _p(robot)
    for m in (x for x in p.datos["misiones"] if x["id"] in MISIONES):
        for k, paso in enumerate(m["pasos"]):
            if paso["tipo"] != "dialogo":
                continue
            for n, _ in enumerate(paso["lineas"]):
                for cod in ("es", "en"):
                    ruta = os.path.join(raiz, "data", "voces", f"historia_principal_{cod}", voces.nombre(m["id"], k, n) + ".ogg")
                    assert os.path.isfile(ruta), ruta
    for clave in ("frases_saludo_tormenta", "frases_llamada_cafe", "frases_primera"):
        for k, _ in enumerate(MR.AJ.lista(clave)):
            for cod in ("es", "en"):
                assert os.path.isfile(os.path.join(raiz, "data", "voces", f"marli_{cod}", voces.nombre("mrl_" + clave[7:], k, 0) + ".ogg")), (clave, k, cod)
    # y el juego las encuentra: la del saludo con tormenta suena al llegar
    p.cfg["voces_grabadas"] = True
    voces.refrescar()
    texto_ = MR.AJ.lista("frases_saludo_tormenta")[0]
    assert MR.voz(p, "saludo_tormenta", 0, 0, texto_) is not None
    assert voces.de_dialogo("mrl1", 1, next(x for x in p.datos["misiones"] if x["id"] == "mrl1")["pasos"][1]["lineas"], p.j)


# ====================================================================== el reloj sigue a la historia (foro, mensaje 1293)
def test_con_el_reloj_apagado_la_historia_no_mueve_la_hora_ni_hace_esperar(robot, datos_de_serie):
    p = _p(robot)
    p.cfg["marli_reloj"] = "no"
    p.reloj, dia = 10 * 60, p.dia
    _jugar(robot, p, "mrl1")
    assert p.dia == dia and p.reloj < 14 * 60                     # el sueño se cuenta, pero el reloj apenas se mueve
    _jugar(robot, p, "mrl2")
    robot.frames(30)
    assert "mrl3" in [x["id"] for x in p.misiones_disponibles()]  # sin esperar los días que cuenta la historia


def test_el_reloj_no_salta_por_encima_de_tu_agenda(robot):
    p = _p(robot)
    p.reloj = 10 * 60
    p.j.quedadas = [{"con": "x", "nombre": "Lucía", "min": p.dia * 1440 + 15 * 60, "estado": "pendiente"}]
    e = MR.ficha(p, "marli_escenas", "turba")
    minutos = MH.minutos_reloj(p, e["reloj"])
    assert minutos == 11 * 60                                     # de las diez de la mañana a las nueve de la noche
    dicho = MH.adelantar(p, minutos)
    assert p.reloj == 10 * 60 and "Lucía" in dicho and "no se adelanta" in dicho
    p.cfg["marli_reloj"] = "siempre"
    assert "Son las" in MH.adelantar(p, minutos) and p.reloj == 21 * 60
    assert MH.minutos_reloj(p, e["reloj"]) == 0                   # ya es de noche: no pasa nada


def test_si_tu_banda_asusta_mal_al_dia_siguiente_sale_en_el_muelle(robot):
    p = _p(robot)
    e = MR.ficha(p, "marli_escenas", "turba")
    banda = next(o for o in e["opciones"] if o["requiere"] == "banda")
    MH.publicar(p, dict(e, id="turba_mal"), [{"texto": banda["muelle_mal"]}], desde=1)
    assert not any("guardaespaldas" in t for t in p.vp_muro())
    p.pasar_horas(24)
    assert any("guardaespaldas" in t for t in p.vp_muro()[:3])
    p.pasar_horas(24 * 5)
    assert not any("guardaespaldas" in t for t in p.vp_muro())    # pasados sus días, ya no se lee
