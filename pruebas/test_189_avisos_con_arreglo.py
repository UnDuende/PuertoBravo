"""Lo que el juego te echa en cara tiene que poder arreglarse, y el aviso dice dónde (1.8.9, a partir de dos avisos del
foro). Cada prueba reproduce un hueco que había: un aviso sin arreglo, o un arreglo que el aviso no decía.

- La avería de un negocio que dejabas «para otro día» no se arreglaba nunca: ahora, desde el menú del local.
- El silenciador gastado no se podía cambiar hasta que se rompía: ahora la armería ofrece uno nuevo.
- El motor que fallaba: «Reparar» en el taller decía «está perfecto»; ahora lo arregla, y la bici ya no tiene motor que falle.
- «Quedan X a deber» de una multa no se apuntaba en ninguna parte: ahora es deuda de verdad, o el aviso dice que no.
- Los seguros se cobraban dejando el banco en negativo: ahora, sin saldo, te dan de baja y se avisa.
- Los hábitos de afrontar el estrés no se podían dejar: ahora, desde el móvil.
- El mono sin el modo adulto no se curaba en ninguna parte: ahora, sin el modo adulto, no hay mono.
"""
import pygame

from juego import clientela, desgaste, enfermedades_cronicas, familia, heridas, menus_juego, mente as MN, menus_mente_vida, ropa_hijos, vida_mas
from pruebas.ayudas import al_juego, elegir, partida, texto


def _ir(robot, p, ident):
    l = p.lugares[ident]
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    p.j.x, p.j.y = l.x, l.y
    robot.frames(1)
    return l


def _textos(robot):
    return [texto(o) for o in robot.app.pila[-1].opciones]


def test_la_averia_dejada_para_otro_dia_se_arregla_desde_el_menu_del_local(robot):
    p = partida(robot, dinero=2000)
    l = p.lugares["bar_puerto"]
    p.j.propiedades.append(l.id)
    a = {"local": l.id, "tipo": "averia", "hasta": 0}
    p.j.clientela.avisos.append(a)
    assert "menú del local" in p.sis.clientela._dejar_averia(a)
    assert l.id in p.j.clientela.averias
    _ir(robot, p, l.id)
    menus_juego.lugar(p, l)
    precio = clientela.AJ.entero("averia_precio")
    assert any(t.startswith("Arreglar la avería del local") for t in _textos(robot)), _textos(robot)
    antes = p.j.dinero
    elegir(robot, "Arreglar la avería del local")
    assert l.id not in p.j.clientela.averias and p.j.dinero == antes - precio
    al_juego(robot)


def test_el_silenciador_gastado_se_cambia_en_la_armeria(robot):
    p = partida(robot, dinero=5000)
    a = next(x for x in p.datos["armas"] if x["tipo"] == "fuego" and x.get("ruido", 2) > 0 and x["precio"] > 0)
    p.j.armas[a["id"]] = {"cargador": 1, "reserva": 0, "silenciador": True, "silenciador_usos": heridas.AJ.entero("silenciador_aviso")}
    assert "armería" in heridas.AJ.frase("frases_silenciador_aviso", arma="x")
    l = _ir(robot, p, "armeria_centro")
    menus_juego.lugar(p, l)
    elegir(robot, "Silenciador nuevo para " + a["nombre"])
    assert "silenciador_usos" not in p.j.armas[a["id"]] and p.j.armas[a["id"]]["silenciador"] is True
    assert not any(t.startswith("Silenciador nuevo para " + a["nombre"]) for t in _textos(robot))
    al_juego(robot)


def test_el_motor_que_falla_se_arregla_al_reparar_y_la_bici_no_tiene_motor(robot):
    p = partida(robot, dinero=5000, averias=True)
    l = _ir(robot, p, "taller_chispas")
    x, y, d = p.plaza_cercana()
    v = p.crear_vehiculo("sedan", x, y, d, None)
    p.j.x, p.j.y = x + 2, y
    p._subir(v, False, callar=True)
    v.salud = v.salud_max
    v.motor_roto = True
    assert "taller" in p.averias_txt(v)
    d = p.averias_a_dict(v, {})
    assert d.get("motor_roto") is True                           # se guarda: no desaparece al cargar
    v.motor_roto = False
    p.averias_de_dict(v, d)
    assert v.motor_roto is True
    menus_juego.lugar(p, l)
    antes = p.j.dinero
    elegir(robot, "Reparar", contiene=True)
    assert not v.motor_roto and p.j.dinero < antes and "motor incluido" in robot.dicho()
    al_juego(robot)
    # la bici no tiene motor que avise ni falle
    bici = next(m for m in p.datos["vehiculos"] if m.get("id") == "bici")
    class V:
        modelo = bici
        km = desgaste.AJ("motor_km") * 5
        nombre = "bici"
        x = y = 0
    vb = V()
    for _ in range(50):
        p.sis.desgaste.rodar(vb, 1000.0 * desgaste.AJ("motor_km"))
    assert not getattr(vb, "motor_aviso", False) and not getattr(vb, "motor_roto", False)


def test_la_multa_que_no_llega_queda_a_deber_de_verdad(robot):
    p = partida(robot)
    p.j.dinero, p.j.banco = 10, 0
    p.hon()["deuda"] = 0
    p.multar("saltarte un semáforo", 200, 0)
    assert p.hon()["deuda"] > 190 and "a deber" in robot.dicho()
    assert any("deuda atrasada" in c for c, _ in p.hon_cobro_detalle())
    p.cfg["impuestos_facturas"] = False
    p.j.dinero = 0
    p.hon()["deuda"] = 0
    p.multar("saltarte un semáforo", 200, 0)
    assert p.hon()["deuda"] == 0 and "Nadie te los va a cobrar" in robot.dicho()


def test_sin_saldo_te_dan_de_baja_del_seguro_sin_dejar_el_banco_en_negativo(robot):
    p = partida(robot, seguros=True)
    st = p.j.vida_mas
    st.seguros = ["hogar"]
    p.j.banco = 0
    p.sis.vida_mas._cobrar_semana()
    assert p.j.banco == 0 and "hogar" not in st.seguros
    assert "sucursal del banco" in vida_mas.AJ.frase("frases_seguro_baja")


def test_un_habito_de_estres_se_deja_desde_el_movil(robot):
    p = partida(robot, estres="normal")
    a = next(x for x in MN.AFRONTAR if x.get("habito"))
    p.mv()["habitos"][a["id"]] = p.dia
    p.mv()["afronta"][a["id"]] = 9
    estres = p.mv()["estres"]
    ops = menus_mente_vida.opciones_movil(p)
    o = next(o for o in ops if texto(o).startswith("Dejar un hábito"))
    o.accion()
    elegir(robot, "Dejar lo de " + a["habito"])
    assert a["id"] not in p.mv()["habitos"] and p.mv()["afronta"][a["id"]] == 0 and p.mv()["estres"] > estres
    assert "Dejar un hábito" in MN.AJE.frase("frases_habito")
    al_juego(robot)


def test_sin_el_modo_adulto_no_hay_mono_sin_cura(robot):
    p = partida(robot)
    p.j.adiccion["alcohol"] = 80.0
    p.j.ultima_dosis["alcohol"] = p.dia - 5
    p.cfg["adultos"] = True
    con = p._abstinencia()
    p.cfg["adultos"] = False
    assert con is True and p._abstinencia() is False


def test_los_avisos_dicen_donde_se_arregla():
    assert "armario de casa" in desgaste.AJ.frase("frases_aviso_arma", arma="x") and "armería" in desgaste.AJ.frase("frases_aviso_arma", arma="x")
    assert "revisión" in desgaste.AJ.frase("frases_motor", coche="x")
    assert "Tu caja de herramientas" in __import__("juego.mecanico_mas", fromlist=["x"]).AJ.frase("frases_herramienta_rota", herramienta="x")
    assert "Ropa para tus hijos" in ropa_hijos.AJ.frase("frases_pequena")
    assert "menú de" in familia.AJ.frase("frases_recordar_colegio")
    assert "hospital" in enfermedades_cronicas.AJ.frase("frases_sintoma", sintoma="")
