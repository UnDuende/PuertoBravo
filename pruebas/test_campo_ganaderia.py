"""La ganadería de la granja de Villaseca y la vida rural (ganaderia.py y campo_vida.py): se llega desde la cooperativa, se
compra y se paga de verdad, el ganado come, da y cría con los tiempos del calendario del juego, el pastoreo ahorra pienso y
el perro pastor (uno de tus perros) para a los lobos, el seguro paga lo perdido, la ayuda se pide una vez por temporada,
la casa rural es una casa tuya con sus gastos y sus huéspedes, la verbena se moja si llueve de verdad, el concurso mira tu
ganado, el obrador puede sacar leche del almacén, el móvil dice cómo está, las opciones lo apagan y todo se guarda."""
import pygame

from juego import ganaderia as G, menus_campo, menus_juego, menus_trabajos_mundo as MT, ocio, perros_guardia as PG, trabajos_mundo as TM
from juego.entidades import Jugador
from ayudas import elegir, partida, texto
from ayudas.menus import cambiar_opcion


class Azar:
    """Un azar de prueba: random() devuelve lo que se le diga, en orden, y repite el último; uniform da el punto medio."""
    def __init__(self, *valores):
        self.valores, self.i = list(valores) or [0.99], 0

    def random(self):
        v = self.valores[min(self.i, len(self.valores) - 1)]
        self.i += 1
        return v

    def uniform(self, a, b):
        return (a + b) / 2.0

    def choice(self, seq):
        return list(seq)[0]

    def randint(self, a, b):
        return a


def _granja(robot, dinero=50000, **opciones):
    p = partida(robot, dinero=dinero, **opciones)
    p.lluvia = False
    p.j.mundo_vida.granja = True
    return p


def _ir(robot, p, ident):
    l = p.lugares[ident]
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    p.j.x, p.j.y = l.x, l.y
    p.personas = []
    robot.frames(1)
    return l


def _textos(robot):
    return [texto(o) for o in robot.app.pila[-1].opciones]


def test_el_tiempo_del_ganado_sigue_el_calendario_del_juego():
    """La preñez y la madurez van en días de la vida real y se pasan al año del juego (4 estaciones de 7 días de serie)."""
    assert G.dias_ano() == 28
    assert G.dias_juego(283) == 22                    # la vaca: nueve meses largos son unos tres cuartos del año
    assert G.dias_juego(150) == 12                    # la oveja y la cabra
    assert G.dias_juego(21) == 2                      # los huevos de la gallina
    vaca = G.especie("vaca")
    assert vaca["uno"] == "una vaca" and G.cuantos(vaca, 3) == "3 vacas" and G.producto_txt(vaca, 22) == "22 litros de leche"
    assert G.kilos(1, "carne de ternera") == "1 kilo de carne de ternera"


def test_desde_la_cooperativa_se_compra_ganado_y_pienso_y_se_paga(robot):
    p = _granja(robot)
    l = _ir(robot, p, "vs_cooperativa")
    menus_juego.lugar(p, l)
    elegir(robot, "Tu granja")
    assert robot.app.pila[-1].titulo == "Tu granja"
    elegir(robot, "El ganado: todavía ninguno")
    assert robot.app.pila[-1].titulo == "Tu ganado"
    elegir(robot, "Comprar animales")
    elegir(robot, "una vaca")
    assert p.j.dinero == 50000 - 1400 and p.sis.ganaderia.adultos("vaca") == 1
    assert "1400 euros" in robot.dicho()
    elegir(robot, "Comprar pienso")
    elegir(robot, "10 sacos")
    assert p.j.ganaderia.pienso == 400 and p.j.dinero == 50000 - 1400 - 140
    assert "400 kilos por 140 euros" in robot.dicho()


def test_sin_granja_o_con_la_opcion_apagada_no_hay_ganado_en_la_cooperativa(robot):
    """El ganado no tiene entrada propia en la cooperativa: sale en el menú de Tu granja (menus_granja.py), y solo con la opción."""
    p = _granja(robot)
    p.j.mundo_vida.granja = False
    l = _ir(robot, p, "vs_cooperativa")
    menus_juego.lugar(p, l)
    assert not any(t.startswith("Tu granja") or t.startswith("El ganado") for t in _textos(robot))
    robot.app.cerrar(robot.app.pila[-1])
    p.j.mundo_vida.granja = True
    menus_juego.lugar(p, l)
    assert [t for t in _textos(robot) if t.startswith("Tu granja")] == ["Tu granja"]
    elegir(robot, "Tu granja")
    assert any(t.startswith("El ganado") for t in _textos(robot))
    robot.app.cerrar(robot.app.pila[-1])
    p.cfg["ganaderia"] = False
    elegir(robot, "Tu granja")
    assert not any(t.startswith("El ganado") for t in _textos(robot))
    assert p.sis.ganaderia.opciones_granja(lambda *a, **k: a) == []
    assert p.sis.ganaderia.opciones_campo(lambda *a, **k: a) == []


def test_cada_dia_come_da_leche_y_estiercol_y_se_vende_con_su_palabra(robot):
    p = _granja(robot)
    g = p.sis.ganaderia
    g.comprar_animal("vaca", 2)
    g.comprar_animal("gallina", 10)
    g.comprar_pienso(5)
    come = 2 * 9 + 10 * 0.12
    g._al_dia(dia=p.dia + 1, azar=Azar(0.99))
    assert abs(p.j.ganaderia.pienso - (200 - come)) < 0.01
    assert g.existencias("leche") > 30 and g.existencias("huevos") > 5 and g.existencias("estiercol") >= 90
    g._al_dia(dia=p.dia + 1, azar=Azar(0.99))                     # el mismo día no vuelve a pasar
    assert abs(p.j.ganaderia.pienso - (200 - come)) < 0.01
    antes = p.j.dinero
    t = g.vender_productos()
    cobrado = p.j.dinero - antes
    assert cobrado > 10 and f"{cobrado} euros" in t and "litros de leche" in t and "huevos" in t
    assert g.existencias("leche") == 0


def test_sin_pienso_pasa_hambre_y_no_da(robot):
    p = _granja(robot)
    g = p.sis.ganaderia
    g.comprar_animal("vaca", 1)
    for k in range(1, 6):
        g._al_dia(dia=p.dia + k, azar=Azar(0.99))
    r = p.j.ganaderia.rebano["vaca"]
    assert r["hambre"] >= 80 and r["salud"] < 100
    assert "pienso" in robot.dicho()


def test_el_obrador_saca_leche_del_almacen(robot):
    """La interfaz para otras partes del juego: existencias y quitar, lo mejor primero."""
    p = _granja(robot)
    g = p.sis.ganaderia
    p.j.ganaderia.productos = {"vaca": 30.0, "cabra": 5.0}
    p.j.ganaderia.calidad = {"vaca": {"excelente": 10.0, "buena": 10.0}}
    assert g.existencias("leche") == 35 and g.existencias("leche_cabra") == 5        # «leche» es toda: la de vaca y la de cabra
    assert g.quitar("leche", 12) == 12
    assert g.existencias("leche") == 23 and p.j.ganaderia.calidad["vaca"] == {"excelente": 0.0, "buena": 8.0}
    assert g.quitar("leche_cabra", 2) == 2 and p.j.ganaderia.productos == {"vaca": 18.0, "cabra": 3.0}
    assert g.quitar("leche", 100) == 21 and g.existencias("leche") == 0
    p.j.ganaderia.estiercol = 50.0
    assert g.quitar("estiercol", 20) == 20 and g.existencias("estiercol") == 30


def test_la_prenez_y_las_crias_siguen_su_tiempo(robot):
    p = _granja(robot)
    g = p.sis.ganaderia
    p.dia = 1                                                  # primavera: las ovejas crían en verano y otoño, las vacas todo el año
    g.comprar_animal("vaca", 2)
    g.comprar_pienso(20)
    g._al_dia(dia=2, azar=Azar(0.5, 0.01, 0.99))              # sin enfermar, una se queda preñada, y esa noche no hay lobos
    assert p.j.ganaderia.rebano["vaca"]["gestantes"] == [G.dias_juego(283)]
    assert "Una de tus vacas está preñada: parirá dentro de 22 días." in robot.dicho()
    p.j.ganaderia.rebano["vaca"]["gestantes"] = [1]
    p.j.ganaderia.rebano["vaca"]["enfermo"] = 0
    g._al_dia(dia=3, azar=Azar(0.99))
    r = p.j.ganaderia.rebano["vaca"]
    assert len(r["crias"]) == 1 and r["crias"][0] == G.dias_juego(24 * 30.4)
    assert "Ha nacido un ternero" in robot.dicho()
    r["crias"] = [1]
    g._al_dia(dia=4, azar=Azar(0.99))
    assert p.j.ganaderia.rebano["vaca"]["adultos"] == 3


def test_pastar_ahorra_pienso_y_el_perro_pastor_para_a_los_lobos(robot):
    p = _granja(robot)
    g = p.sis.ganaderia
    p.dia = next(d for d in range(1, 29) if ocio.estacion(p, d)[0] == "primavera")      # en primavera pastar ahorra el 60 por ciento
    g.comprar_animal("oveja", 10)
    g.comprar_pienso(5)
    t = g.pastar(Azar(0.99))
    assert "60 por ciento" in t and p.j.ganaderia.pasto == p.dia
    assert g.pastar() == "Hoy ya has sacado el ganado al monte."
    g._al_dia(dia=p.dia + 1, azar=Azar(0.99))
    assert abs(p.j.ganaderia.pienso - (200 - 10 * 0.8 * 0.4)) < 0.01
    # sin perro, los lobos matan; con uno de tus perros guardando la granja, los para
    p.dia += 2
    t = g.pastar(Azar(0.0, 0.0))
    assert "Lobos" in t and g.adultos("oveja") < 10
    p.cfg["mascotas_mas"] = True
    PG.lista(p).append(PG.nuevo("Canela", "mastin", "m"))
    assert any(pu["tipo"] == "granja" for pu, _ in PG.puestos(p))
    g.mandar_perro(PG.lista(p)[-1])
    assert g.perro_pastor_txt() == "Canela" and "el ganado de tu granja" in PG.puesto_txt(p, PG.lista(p)[-1]["puesto"])
    ovejas = g.adultos("oveja")
    p.dia += 1
    t = g.pastar(Azar(0.0, 0.0))
    assert "Canela" in t and g.adultos("oveja") == ovejas


def test_el_seguro_paga_lo_perdido_y_la_ayuda_es_una_por_temporada(robot):
    p = _granja(robot)
    g = p.sis.ganaderia
    g.comprar_animal("vaca", 3)
    dinero = p.j.dinero
    assert "cada semana" in g.seguro() and g.asegurado() and p.j.dinero == dinero - g.cuota_seguro()
    banco = p.j.banco
    g.bajas("vaca", 1, "robo")
    assert p.j.banco == banco + int(round(1400 * 0.7)) and "980 euros" in robot.dicho()
    banco = p.j.banco
    t = g.pedir_ayuda()
    assert p.j.banco == banco + 50 and "50 euros" in t
    assert "ya la has pedido" in g.pedir_ayuda() and p.j.banco == banco + 50


def test_casa_rural_en_una_casa_tuya_con_huespedes_y_gastos(robot):
    p = _granja(robot)
    cv = p.sis.campo_vida
    l = p.lugares["vs_granja"]
    assert "casa tuya" in cv.abrir_casa(l)                     # sin la casa, nada de renta
    p.j.propiedades.append("vs_granja")
    _ir(robot, p, "vs_granja")
    menus_juego.lugar(p, l)
    elegir(robot, "Abrir esta casa como casa rural")
    assert cv.es_casa_rural("vs_granja") and p.j.dinero == 50000 - cv.coste_obras(l)
    assert cv.habitaciones(l) == 2
    banco = p.j.banco
    cv._casa_noche(Azar(0.0, 0.0, 0.99))                      # las dos llenas, sin reseñas malas ni nada roto
    assert p.j.banco == banco + 2 * (35 - 8) - 6
    banco = p.j.banco
    cv._casa_noche(Azar(0.99))                                 # ninguna: los gastos de la casa corren de tu cuenta
    assert p.j.banco == banco - 6 and "6 euros" in robot.dicho()
    assert "casa rural" in p.alquiler_motivo(l)               # con huéspedes no se alquila a un inquilino


def test_la_verbena_se_moja_si_llueve_de_verdad(robot):
    p = _granja(robot)
    cv = p.sis.campo_vida
    p.lluvia = False
    p.dia = 30
    dinero = p.j.dinero
    t = cv.verbena(Azar(0.5))
    seco = p.j.banco
    assert "redonda" in t and p.j.dinero == dinero - 600 and seco > 600
    p.dia = 60
    p.lluvia = True
    t = cv.verbena(Azar(0.5))
    assert "llover" in t and p.j.banco - seco < seco * 0.5


def test_el_concurso_mira_tu_ganado_y_el_prestigio_sube_los_precios(robot):
    p = _granja(robot)
    g, cv = p.sis.ganaderia, p.sis.campo_vida
    g.comprar_animal("vaca", 2)
    banco = p.j.banco
    t = cv.concurso("vaca", Azar(0.0))
    assert "Primer premio" in t and p.j.banco == banco + 300 and p.j.campo_vida.coop >= 6
    assert "próximo concurso" in cv.concurso("vaca", Azar(0.0))
    p.j.campo_vida.coop = 100
    assert cv.bono_precio() == 10
    p.j.ganaderia.rebano["vaca"]["salud"] = 10.0
    p.dia += 30
    assert "Primer premio" not in cv.concurso("vaca", Azar(0.99))


def test_en_el_movil_el_campo_dice_como_esta_tu_ganado(robot):
    p = _granja(robot)
    p.sis.ganaderia.comprar_animal("vaca", 1)
    ops = menus_campo.opciones(p)
    o = next(o for o in ops if texto(o) == "Tu ganado")
    o.accion()
    assert "una vaca, con salud 100" in robot.dicho()


def test_las_opciones_estan_en_el_campo_la_caza_y_la_pesca(robot):
    p = _granja(robot)
    for clave, serie, valores in (("ganaderia", True, None), ("campo_vida", True, None), ("casa_rural", "normal", ["normal", "tranquila", "no"])):
        assert p.cfg[clave] == serie
        cambiar_opcion(robot, clave)


def test_todo_se_guarda_en_la_partida(robot):
    p = _granja(robot)
    p.sis.ganaderia.comprar_animal("cerdo", 2)
    p.j.ganaderia.pienso = 77.0
    p.j.campo_vida.casa = "vs_granja"
    p.j.campo_vida.coop = 12
    d = p.j.a_dict()
    assert d["gb_rebano"]["cerdo"]["adultos"] == 2 and d["gb_pienso"] == 77.0 and d["cv_casa"] == "vs_granja" and d["cv_coop"] == 12
    j = Jugador()
    j.de_dict(d)
    assert j.ganaderia.rebano["cerdo"]["adultos"] == 2 and j.ganaderia.pienso == 77.0 and j.campo_vida.coop == 12


def test_tecla_escape_vuelve_de_la_granja_a_la_cooperativa(robot):
    p = _granja(robot)
    l = _ir(robot, p, "vs_cooperativa")
    menus_juego.lugar(p, l)
    coop = robot.app.pila[-1]
    elegir(robot, "Tu granja")
    robot.tecla(pygame.K_ESCAPE)
    assert robot.app.pila[-1] is coop


def test_el_estiercol_abona_la_parcela_por_el_suelo_y_solo_se_gasta_lo_que_cabe(robot):
    """Una sola forma de abonar con estiércol: la del suelo de la parcela (sanidad_cultivos.abonar), desde el menú de la parcela."""
    p = _granja(robot)
    g, sc = p.sis.ganaderia, p.sis.sanidad_cultivos
    campo = next(c for c in TM.CAMPOS if c["id"] == "villaseca")
    assert p.parcela_alquilar(campo)
    p.j.ganaderia.estiercol = 5000.0
    cabe, fert = sc.cabe_abono(), sc.fert()
    assert 0 < cabe < 5000 and g.kilos_para_parcela() == cabe
    MT.menu_parcela(p, p.lugares["vs_cooperativa"], campo)
    elegir(robot, "Echar el estiércol de tu ganado: {n} kilos".format(n=cabe))
    assert p.j.ganaderia.estiercol == 5000 - cabe and sc.fert() > fert and sc.cabe_abono() == 0
    assert "estiércol de tu ganado" in robot.dicho()
    assert not any(t.startswith("Echar el estiércol") for t in _textos(robot))


def test_un_mismo_perro_no_guarda_el_ganado_y_caza_contigo_a_la_vez(robot):
    """El perro pastor es uno de tus perros que guardan (perros_guardia); el de caza del rastreo es el que va contigo."""
    p = _granja(robot)
    g = p.sis.ganaderia
    g.comprar_animal("vaca", 1)
    assert "cachorro" in g.comprar_perro(Azar(0.0))
    f = g.perros_pastores()[0]
    nombre = f["nombre"]
    PG.llevar_contigo(p, f)                                     # te lo llevas: deja de guardar la granja
    assert p.j.perro == nombre and g.perros_pastores() == []
    PG.compa_a_guardar(p, G.PUESTO_GRANJA)                     # vuelve a la granja: ya no va contigo ni rastrea
    assert p.j.perro == "" and [x["nombre"] for x in g.perros_pastores()] == [nombre]
    assert p.sis.rastreo_caza.perro_propio() is None
