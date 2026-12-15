"""Tu pareja, que cambia (propuestas en el foro): los altibajos de cada día (los climas, la rutina, el descuido, los
sucesos pequeños y hablar de lo vuestro), que te sea infiel (pistas, preguntárselo, el detective, confesarlo, decidir qué
haces, irse con otra persona), proponerle entrar en tu banda según su carácter, y cómo vive tu oficio arriesgado. Todo
jugado por los menús de una partida real; las opciones, los datos, el editor y las partidas antiguas."""
import random

from ayudas import al_juego, elegir, partida, texto
from ayudas.menus import cambiar_opciones
from juego import config, menus_adultos, opciones_dep as dep
from juego import pareja_altibajos as PA, pareja_banda as PB
from juego.entidades import Jugador
from juego.menus import Menu
from pruebas.test_185_sedes import _banda

OPCIONES = (("pareja_altibajos", "normales", ["normales", "suaves", "no"]), ("pareja_infiel", "rara_vez", ["rara_vez", "a_veces", "no"]),
            ("pareja_banda", "si", ["si", "sin_enfados", "no"]), ("pareja_oficio", "normal", ["normal", "suave", "no"]))


class Azar(random.Random):
    """Un azar fijo: random() siempre da `valor`; sin vaivén al azar, y la ocasión, la que se diga."""

    def __init__(self, valor, ocasion=1.0):
        super().__init__(1)
        self.valor = valor
        self.ocasion = ocasion

    def random(self):
        return self.valor

    def gauss(self, mu=0.0, sigma=1.0):
        return 0.0

    def expovariate(self, lambd=1.0):
        return self.ocasion


def _partida(robot, **opciones):
    base = dict(pareja_familiar=True, vida_en_persona=False, adultos=True, pareja_altibajos="normales", pareja_infiel="rara_vez")
    return partida(robot, dinero=50000, **dict(base, **opciones))


def _pareja(p, pid, afinidad=70):
    r = p.relacion(pid)
    r.update(afinidad=afinidad, citas=10, estado="pareja", ultimo=p.dia)
    p.j.pareja = pid
    return r


def _ficha(robot, p, pid):
    al_juego(robot)
    menus_adultos.vida_social(p, directo=pid)
    m = robot.app.pila[-1]
    assert isinstance(m, Menu) and m.titulo == p.persona_social(pid)["nombre"], m
    return m


def _textos(robot):
    return [texto(o) for o in robot.app.pila[-1].opciones]


def _dia(p, n=1):
    for _ in range(n):
        p.dia += 1
        p.eventos.emitir("dia_nuevo", dia=p.dia)


# ====================================================================== las opciones y las partidas antiguas
def test_las_opciones_nuevas_en_el_menu(robot):
    hechos = cambiar_opciones(robot, [k for k, _v, _o in OPCIONES])
    for k, v, ops in OPCIONES:
        assert config.POR_DEFECTO[k] == v and k in dep.FOTO and config.OPCIONES[k] == ops, k
        assert hechos[k].despues == ops[1], k


def test_una_partida_antigua_se_lee_sin_nada_de_esto():
    j = Jugador()
    j.de_dict({})
    assert j.pareja_viva.climas == {} and j.pareja_viva.aventuras == {} and j.pareja_viva.banda == {}
    j.pareja_viva.climas["lucia"] = {"chispa": 40}
    otro = Jugador()
    otro.de_dict(j.a_dict())
    assert otro.pareja_viva.climas == {"lucia": {"chispa": 40}}


# ====================================================================== los altibajos
def test_una_mala_racha_se_dice_baja_la_relacion_y_hablar_ayuda(robot):
    p = _partida(robot, pareja_infiel="no")
    r = _pareja(p, "lucia", afinidad=100)
    pa = p.sis.pareja_altibajos
    pa.azar = Azar(0.999)                                        # sin sucesos pequeños
    _dia(p)
    assert pa.clima("lucia")["id"] == "racha"                    # con mucha relación, empieza en una buena racha
    pa.estado("lucia")["chispa"] = 5
    antes = r["afinidad"]
    _dia(p)
    assert pa.clima("lucia")["id"] == "crisis" and r["afinidad"] == antes - 2, (pa.estado("lucia"), r["afinidad"])
    assert "Lucía" in robot.dicho() and "crisis" in robot.dicho()
    _ficha(robot, p, "lucia")
    assert any("Ahora, estáis en crisis" in x for x in _textos(robot)), _textos(robot)
    chispa = pa.chispa("lucia")
    elegir(robot, "Hablar de lo vuestro")
    ultimo = robot.dicho().split(" | ")[-1]
    assert pa.chispa("lucia") > chispa and "Lucía" in ultimo and "discusión" not in ultimo, ultimo
    elegir(robot, "Hablar de lo vuestro", refrescar=True)
    assert "Hoy ya habéis hablado" in robot.dicho()
    assert "Últimamente " + pa.clima_txt("lucia") in p.relacion_ia_txt("lucia")      # la conversación con la IA lo sabe


def test_la_rutina_y_el_descuido_apagan_la_chispa_y_los_detalles_la_encienden(robot):
    p = _partida(robot, pareja_infiel="no")
    r = _pareja(p, "noa", afinidad=80)
    pa = p.sis.pareja_altibajos
    pa.azar = Azar(0.999)
    _dia(p)
    alta = pa.chispa("noa")
    for _ in range(PA.AJ.entero("rutina_dias") + 3):             # ni un detalle en días, y sin veros
        _dia(p)
    assert pa.chispa("noa") < alta - 10, (alta, pa.estado("noa"))
    baja = pa.chispa("noa")
    r["ultimo"] = p.dia
    p.sumar_afinidad("noa", 10)                                  # una cita, un regalo
    _dia(p)
    assert pa.chispa("noa") > baja


def test_suaves_es_la_mitad_y_no_te_lleva_a_romper_y_sin_altibajos_nada(robot):
    p = _partida(robot, pareja_altibajos="suaves", pareja_infiel="no")
    r = _pareja(p, "ruben", afinidad=PA.AJ.entero("suelo_suaves"))
    pa = p.sis.pareja_altibajos
    pa.azar = Azar(0.999)
    pa.estado("ruben")["chispa"] = 0
    _dia(p, 3)
    assert r["afinidad"] == PA.AJ.entero("suelo_suaves") and p.j.pareja == "ruben"
    p.cfg["pareja_altibajos"] = "no"
    r["afinidad"] = 90
    pa.estado("ruben")["chispa"] = 0
    _dia(p, 3)
    assert r["afinidad"] == 90 and pa.clima_txt("ruben") == ""
    _ficha(robot, p, "ruben")
    assert "Hablar de lo vuestro" not in _textos(robot)


def test_un_suceso_pequeno_mueve_la_chispa(robot):
    p = _partida(robot, pareja_infiel="no")
    _pareja(p, "andres", afinidad=70)
    pa = p.sis.pareja_altibajos
    pa.azar = Azar(0.0)                                          # hoy pasa algo
    p.datos["sucesos_pareja"] = [{"id": "nota", "chispa": 20, "desde": 0, "hasta": 100, "frases": ["{n} te deja una nota de prueba."]}]
    try:
        chispa = pa.chispa("andres")
        _dia(p)
        assert pa.chispa("andres") > chispa + 10 and "Andrés Robledo te deja una nota de prueba." in robot.dicho()
    finally:
        del p.datos["sucesos_pareja"]


def test_lo_que_pasa_en_tu_vida_os_afecta(robot):
    p = _partida(robot)
    _pareja(p, "sole", afinidad=70)
    pa = p.sis.pareja_altibajos
    chispa = pa.chispa("sole")
    p.eventos.emitir("detenido")
    assert pa.chispa("sole") == chispa - PA.AJ("detenido_chispa")


# ====================================================================== que te sea infiel
def test_te_es_infiel_notas_pistas_se_lo_preguntas_y_le_perdonas(robot):
    p = _partida(robot, pareja_altibajos="no", pareja_infiel="a_veces")
    r = _pareja(p, "teo", afinidad=80)
    pa = p.sis.pareja_altibajos
    assert PA.temperamento_de(p, p.persona_social("teo"))["id"] == "inquieto"
    pa.azar = Azar(0.0, ocasion=1000)                            # la ocasión llega
    _dia(p)
    a = pa.aventura("teo")
    assert a is not None and a["otro"] and not a["sabida"]
    pa.azar = Azar(0.0)
    pa.azar.random = iter([0.999, 0.999, 0.999, 0.0] + [0.999] * 10).__next__      # no repite, ni lo confiesa ni te lo cuentan: una pista
    _dia(p)
    assert a["pistas"] == 1 and not a["sabida"], robot.dicho()
    _ficha(robot, p, "teo")
    pa.azar = Azar(0.0)                                          # se lo preguntas y lo confiesa
    elegir(robot, "Preguntarle si hay alguien más")
    assert a["sabida"] and a["decidir"] and a["otro"] in robot.dicho() and "Teo" in robot.dicho()
    t = _textos(robot)
    assert any(x.startswith("Decidir qué haces: Teo Barrios ha estado con") for x in t), t
    assert "Preguntarle si hay alguien más" not in t
    antes = r["afinidad"]
    elegir(robot, "Decidir qué haces")
    elegir(robot, "Perdonarle")
    assert pa.aventura("teo") is None and r["afinidad"] < antes and p.j.pareja == "teo"
    assert "Le perdonas" in robot.dicho() or "perdonarle" in robot.dicho()


def test_si_no_hay_nada_y_se_lo_preguntas_se_ofende(robot):
    p = _partida(robot, pareja_infiel="a_veces")
    r = _pareja(p, "ibai", afinidad=70)
    _ficha(robot, p, "ibai")
    elegir(robot, "Preguntarle si hay alguien más")
    assert r["afinidad"] < 70 and p.sis.pareja_altibajos.aventura("ibai") is None
    elegir(robot, "Preguntarle si hay alguien más", refrescar=True)
    assert "Hoy ya se lo has preguntado" in robot.dicho()


def test_el_detective_te_trae_su_informe(robot):
    p = _partida(robot, pareja_infiel="a_veces")
    _pareja(p, "valeria", afinidad=70)
    pa = p.sis.pareja_altibajos
    pa.azar = Azar(0.999)                                        # no hay nada que descubrir
    _ficha(robot, p, "valeria")
    dinero = p.j.dinero
    elegir(robot, "Contratar a un detective")
    assert p.j.dinero == dinero - PA.AJ.entero("detective_precio") and pa.st.detective["pid"] == "valeria"
    assert "Un detective le está siguiendo" in _textos(robot)
    _dia(p, PA.AJ.entero("detective_dias"))
    assert "No hay nadie más" in robot.dicho() and pa.st.detective == {}


def test_lo_dejas_y_si_estais_en_crisis_te_deja_por_otra_persona(robot):
    p = _partida(robot, pareja_altibajos="normales", pareja_infiel="a_veces")
    _pareja(p, "lucia", afinidad=70)
    pa = p.sis.pareja_altibajos
    pa.st.aventuras["lucia"] = {"dia": p.dia, "ultimo": p.dia, "otro": "Mario", "veces": 1, "pistas": 0, "sigue": True, "sabida": False}
    pa.descubrir("lucia", p.persona_social("lucia"), "cuenta")
    _ficha(robot, p, "lucia")
    elegir(robot, "Decidir qué haces")
    elegir(robot, "Dejarlo")
    assert p.j.pareja == "" and p.relacion("lucia")["estado"] == "ex"
    _pareja(p, "noa", afinidad=70)
    pa.st.aventuras["noa"] = {"dia": p.dia, "ultimo": p.dia, "otro": "Sara", "veces": 1, "pistas": 0, "sigue": True, "sabida": False}
    pa.estado("noa")["chispa"] = 5                               # en crisis
    pa.azar = Azar(0.999)
    pa.azar.random = iter([0.999] * 4 + [0.0] + [0.999] * 20).__next__     # ni repite, ni confiesa, ni te lo cuentan, ni pista: se va
    pa._infiel_dia("noa", p.persona_social("noa"), p.relacion("noa"), [])
    assert p.j.pareja == "" and "Sara" in robot.dicho()


def test_sin_la_opcion_nunca_te_es_infiel(robot):
    p = _partida(robot, pareja_infiel="no")
    _pareja(p, "teo", afinidad=30)
    p.sis.pareja_altibajos.azar = Azar(0.0, ocasion=1000)
    _dia(p, 3)
    assert p.sis.pareja_altibajos.aventura("teo") is None
    _ficha(robot, p, "teo")
    assert "Preguntarle si hay alguien más" not in _textos(robot)


# ====================================================================== tu pareja en tu banda
def test_quien_es_canalla_entra_en_tu_banda_y_se_va_si_rompeis(robot):
    p = _banda(_partida(robot))
    _pareja(p, "teo", afinidad=80)
    pb = p.sis.pareja_banda
    pb.azar = Azar(0.0)
    _ficha(robot, p, "teo")
    elegir(robot, "Proponerle que entre en tu banda")
    f = pb.ficha("teo")
    assert f is not None and f["n"] == "Teo Barrios" and f["pareja_pid"] == "teo" and p.j.banda == 4, robot.dicho()
    assert "Pensaba que no me lo ibas a pedir" in robot.dicho() and "Pedirle que deje tu banda" in _textos(robot)
    assert "También está en tu banda." in p.relacion_ia_txt("teo")
    assert p.sis.banda_romance.opciones_ficha(f, lambda t: t) == [] or "es tu pareja" in texto(p.sis.banda_romance.opciones_ficha(f, lambda t: t)[0])
    chispa = p.sis.pareja_altibajos.chispa("teo")
    p.eventos.emitir("banda_mengua", banda=3)
    assert p.sis.pareja_altibajos.chispa("teo") < chispa and "esa noche no duerme" in robot.dicho()
    p.j.pareja = ""
    p.relacion("teo")["estado"] = "ex"
    p.eventos.emitir("ruptura")
    assert pb.ficha("teo") is None and p.j.banda == 3 and "deja también tu banda" in robot.dicho()


def test_quien_es_recto_se_niega_y_le_sienta_mal_salvo_sin_enfados(robot):
    p = _banda(_partida(robot))
    r = _pareja(p, "ibai", afinidad=90)
    pb = p.sis.pareja_banda
    pb.azar = Azar(0.999)                                        # no acepta, y no te deja
    texto_ = pb.proponer("ibai", p.persona_social("ibai"))
    assert "Métete tu banda" in texto_ or "Cuando dejes esa vida" in texto_
    assert r["afinidad"] < 90 and not pb.en_banda("ibai") and p.j.pareja == "ibai"
    p.cfg["pareja_banda"] = "sin_enfados"
    r["hoy"].pop("pa_banda", None)
    antes = r["afinidad"]
    pb.proponer("ibai", p.persona_social("ibai"))
    assert r["afinidad"] == antes
    p.cfg["pareja_banda"] = "no"
    _ficha(robot, p, "ibai")
    assert "Proponerle que entre en tu banda" not in _textos(robot)


def test_sin_banda_no_se_ofrece(robot):
    p = _partida(robot)
    _pareja(p, "teo", afinidad=90)
    _ficha(robot, p, "teo")
    assert "Proponerle que entre en tu banda" not in _textos(robot)


# ====================================================================== tu oficio arriesgado
def test_tu_pareja_se_preocupa_por_tu_trabajo_de_policia_y_hablarlo_le_calma(robot):
    p = _partida(robot, oficio_policia=True)
    p.j.policia["alta"] = True
    assert p.es_agente()
    _pareja(p, "noa", afinidad=70)
    pb = p.sis.pareja_banda
    pb.azar = Azar(0.0)                                          # le preocupa y te lo pide
    chispa = p.sis.pareja_altibajos.chispa("noa")
    _dia(p)
    assert pb.st.oficio.get("exige") == p.dia and "tener cuidado" in robot.dicho()
    _ficha(robot, p, "noa")
    elegir(robot, "Hablar con Noa Castell de tu trabajo")
    assert pb.st.oficio == {} and "más tranquila" in robot.dicho()
    p.eventos.emitir("caes")
    assert p.sis.pareja_altibajos.chispa("noa") < chispa + 10
    p.cfg["pareja_oficio"] = "no"
    pb.st.oficio = {}
    _dia(p)
    assert pb.st.oficio == {}


# ====================================================================== el editor y los datos
def test_el_editor_tiene_todo_y_los_datos_traen_cada_temperamento():
    from editor import esquema
    for nombre in ("persona", "perfil_citas"):
        assert "temperamento" in [x["k"] for x in esquema.ESQUEMAS[nombre]["campos"]], nombre
    secciones = [s[0] for s in esquema.SECCIONES]
    for k in ("ajuste_pareja_altibajos", "climas_pareja", "temperamentos_pareja", "sucesos_pareja", "ajuste_pareja_banda", "oficios_riesgo_pareja"):
        assert k in secciones, k
    claves = [x["k"] for x in esquema.ESQUEMAS["caracter_complice"]["campos"]]
    assert "banda_acepta" in claves and "frases_oficio" in claves
