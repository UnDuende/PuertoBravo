"""El botiquín y las medicinas (farmacia_clinica.py, encima de salud.py): se compra en la farmacia y se paga, lo que pide
receta solo con ella (y se gasta), caduca, se toma desde el inventario del móvil solo si tienes lo que cura, una dosis al
día, el sueño frena y las mezclas sientan mal, también con lo que se toma en la farmacia; la opción lo apaga."""
from juego import farmacia_clinica as F, menus_juego, salud as S
from juego.formato import euros
from juego.menus import Opcion
from ayudas import elegir, partida, texto


def _p(robot):
    p = partida(robot, dinero=1000)
    p.cfg["enfermedades"] = "normales"
    p.cfg["farmacia_clinica"] = True
    return p


def test_en_la_farmacia_se_compra_para_el_botiquin(robot):
    p = _p(robot)
    l = next(x for x in p.lugares.values() if x.tipo == "farmacia")
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    menus_juego.lugar(p, l)
    antigripal = S.enfermedad("resfriado")
    elegir(robot, "Para tu botiquín, " + antigripal["remedio"])
    assert p.j.dinero == 1000 - antigripal["precio"] and p.sis.farmacia_clinica.cajas("resfriado") == 1
    assert euros(antigripal["precio"]) in robot.dicho()


def test_la_receta_hace_falta_y_se_gasta(robot):
    p = _p(robot)
    fc = p.sis.farmacia_clinica
    gripe = S.enfermedad("gripe")
    assert "receta" in fc.comprar(gripe) and p.j.dinero == 1000
    p.j.salud_vida.receta = "gripe"
    fc.comprar(gripe)
    assert fc.cajas("gripe") == 1 and p.j.salud_vida.receta == "" and p.j.dinero == 1000 - gripe["precio"]
    assert "receta" in fc.comprar(gripe)


def test_tope_de_cajas_y_caducidad(robot):
    p = _p(robot)
    fc = p.sis.farmacia_clinica
    e = S.enfermedad("alergia")
    for _ in range(F.AJ.entero("max_cajas")):
        fc.comprar(e)
    assert "no hace falta más" in fc.comprar(e) and fc.cajas("alergia") == F.AJ.entero("max_cajas")
    p.dia += F.AJ.entero("caduca_dias")
    fc._al_dia()
    assert fc.cajas("alergia") == 0 and "caducado" in robot.dicho()


def test_solo_se_toma_si_hace_falta_una_al_dia_y_da_sueno(robot):
    p = _p(robot)
    fc = p.sis.farmacia_clinica
    e = S.enfermedad("resfriado")
    fc.comprar(e)
    fc.comprar(e)
    assert "por si acaso" in fc.tomar(e) and fc.cajas("resfriado") == 2
    p.sis.salud.enfermar("resfriado", hablar=False)
    t = fc.tomar(e)
    assert fc.cajas("resfriado") == 1 and p.j.salud_vida.enferma["hasta"] == p.dia + 1
    assert "sueño" in t and fc.factor_velocidad() == F.AJ("sueno_velocidad")
    assert abs(p.sis.salud.factor_velocidad() - S.enfermedad("resfriado").get("velocidad", 1.0) * F.AJ("sueno_velocidad")) < 1e-9
    assert "Hoy ya has tomado" in fc.tomar(e) and fc.cajas("resfriado") == 1
    p.dia += 1
    assert fc.factor_velocidad() == 1.0
    ops = fc.opciones_inventario(Opcion, lambda: None)
    assert len(ops) == 1 and "una caja" in texto(ops[0])


def test_la_mezcla_sienta_mal_tambien_con_lo_de_la_farmacia(robot):
    p = _p(robot)
    fc = p.sis.farmacia_clinica
    p.j.salud = 80
    p.sis.salud.enfermar("resaca", hablar=False)
    p.sis.salud.remedio(S.enfermedad("resaca"))()           # el analgésico, en la farmacia
    p.sis.salud.curar(hablar=False)
    p.sis.salud.enfermar("resfriado", hablar=False)
    fc.comprar(S.enfermedad("resfriado"))
    t = fc.tomar(S.enfermedad("resfriado"))
    assert "prospecto" in t and p.j.salud == 80 - F.AJ("mezcla_salud")


def test_la_opcion_lo_apaga(robot):
    p = _p(robot)
    p.cfg["farmacia_clinica"] = False
    assert p.sis.farmacia_clinica.opciones_farmacia() == [] and p.sis.farmacia_clinica.al_tomar(S.enfermedad("resfriado")) == ""
    p.cfg["farmacia_clinica"] = True
    p.cfg["enfermedades"] = "no"
    assert p.sis.farmacia_clinica.opciones_farmacia() == []
