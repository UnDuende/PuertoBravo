"""Issue 224: las aficiones piden su material, el instituto y el permiso para salir de los hijos adolescentes, y la grúa
que se alquila con sus llaves como el taxi."""
from ayudas import elegir, partida, texto
from juego import config, familia as F, familia_vida as FV, instituto as I, menus_familia, menus_lugar
from test_183_familia_peligro import _pareja, _partida


def test_opciones_de_serie():
    assert config.POR_DEFECTO["aficiones_material"] is True and config.POR_DEFECTO["grua_llaves"] is True
    assert config.POR_DEFECTO["instituto"] == "normal" and config.OPCIONES["instituto"] == ["normal", "suave", "no"]
    assert config.POR_DEFECTO["permiso_salir"] == "normal" and config.OPCIONES["permiso_salir"] == ["normal", "rebeldes", "tranquilos", "no"]


# ------------------------------------------------------------------ las aficiones y su material
def test_tocar_la_guitarra_pide_una_guitarra_y_dice_donde_se_vende(robot):
    p = partida(robot, dinero=1000)
    s = p.sis.vida_mas
    p.j.objetos.pop("guitarra", None)
    t = s.practicar("guitarra")
    assert "te hace falta" in t and "Guitarra española" in t and "Bazar Oriental" in t
    assert s.st().aficiones.get("guitarra", 0) == 0                  # sin guitarra no se practica
    bazar = p.lug("bazar")
    menus_lugar._tienda(p, bazar)                                    # se compra en el bazar
    elegir(robot, "Guitarra española")
    assert p.j.objetos.get("guitarra") == 1
    robot.app.cerrar(robot.app.pila[-1])
    assert "nivel 1" in s.practicar("guitarra") and s.st().aficiones["guitarra"] == 1
    assert p.j.objetos.get("guitarra") == 1                          # la guitarra no se gasta
    assert s.falta("cocina") == "" and "nivel 1" in s.practicar("cocina")       # cocinar no pide nada


def test_las_pinturas_se_gastan_y_sin_la_opcion_no_hace_falta_nada(robot):
    p = partida(robot)
    s = p.sis.vida_mas
    p.j.objetos["pinturas"] = 2
    assert "Te quedan 1" in s.practicar("pintura")
    assert "Se te ha acabado" in s.practicar("pintura") and "pinturas" not in p.j.objetos
    assert "te hace falta" in s.practicar("pintura") and s.st().aficiones["pintura"] == 2
    p.cfg["aficiones_material"] = False                               # como antes
    assert "nivel 3" in s.practicar("pintura")
    p.cfg["aficiones_material"] = True
    p.j.objetos.pop("semillas", None)
    assert "Mercado Central" in s.donde_se_vende("semillas") and "te hace falta" in s.practicar("jardinería")


# ------------------------------------------------------------------ el instituto
def _adolescente(p, nombre="Lucía", sexo="m"):
    h = p.fam_nacer(nombre, sexo=sexo, via="parto", pareja=p.j.pareja)
    h["nacio"] -= p._fam_duracion(F.etapa("bebe")) + p._fam_duracion(F.etapa("nino")) + 1
    h["cumple"] = p.fam_anios(h)
    h["etapa"] = p.fam_etapa(h)["id"]
    assert p.fam_etapa(h)["id"] == "adolescente"
    return h


def _laborable(p, hora=8, viernes=False):
    while (p.dia - 1) % 7 != (4 if viernes else 0):                  # el primer día de la partida es lunes
        p.dia += 1
    p.reloj = hora * 60.0


def test_el_adolescente_va_al_instituto_le_despiertas_y_llegan_las_notas(robot):
    p = _partida(robot)
    _pareja(p)
    h = _adolescente(p)
    _laborable(p, viernes=True)
    s = p.sis.instituto
    s._hora_llega(I.AJ.entero("manana_desde"), p.dia)
    assert "instituto" in robot.dicho()
    p.reloj = (I.AJ.entero("manana_desde") + 0.5) * 60
    casa = p.fam_casa(h)
    menus_familia.menu_hijo(p, h, casa)
    elegir(robot, "Despertar a Lucía")
    assert s._hoy(h)["estado"] == "despertado"
    p.reloj = 11 * 60
    assert "instituto" in FV.motivo_salida(p, h)                     # en clase no se sale de paseo
    FV.crianza(h)["estudios"] = 90.0
    s._hora_llega(I.AJ.entero("entrada"), p.dia)
    assert s._hoy(h)["estado"] == "despertado"                       # despertado, ya no decide
    s._hora_llega(I.AJ.entero("salida"), p.dia)                      # viernes: las notas
    assert h["notas"]["nota"] >= I.AJ("notas_buenas") and "notas" in robot.dicho()
    p.cfg["instituto"] = "no"
    p.reloj = 11 * 60
    assert FV.motivo_salida(p, h) == ""                              # sin instituto, sin aviso de clase


def test_si_nadie_le_despierta_puede_hacer_novillos_y_con_suave_no(robot):
    p = _partida(robot)
    _pareja(p)
    h = _adolescente(p, "Hugo", "h")
    _laborable(p)
    I.AJ.n["va_solo_pct"] = 0
    FV.crianza(h).update(estudios=0.0, valores=0.0)
    cuidado = h["cuidado"]
    p.sis.instituto._hora_llega(I.AJ.entero("entrada"), p.dia)
    assert p.sis.instituto._hoy(h)["estado"] == "novillos" and h["cuidado"] < cuidado and "no ha ido" in robot.dicho()
    p.dia += 1
    p.cfg["instituto"] = "suave"
    p.sis.instituto._hora_llega(I.AJ.entero("entrada"), p.dia)
    assert p.sis.instituto._hoy(h)["estado"] == "va"


# ------------------------------------------------------------------ el permiso para salir
def test_te_pide_permiso_y_si_se_lo_niegas_a_veces_se_escapa(robot):
    p = _partida(robot)
    _pareja(p)
    h = _adolescente(p)
    s = p.sis.instituto
    I.AJ.n["permiso_pct"] = I.AJ.n["permiso_finde_pct"] = 100
    p.reloj = (I.AJ.entero("permiso_hasta") - 0.5) * 60
    s._quizas_pedir()
    assert "Darle permiso" in texto(robot.app.pila[-1].opciones[0])  # el menú, con lo que puedes decirle
    I.AJ.n["rebelde_pct"] = 0
    carino = h["carino"]
    elegir(robot, "Negárselo")
    dicho = robot.dicho()
    assert h["carino"] < carino and s.fuera(h) is None and ("portazo" in dicho or "música" in dicho)
    h.pop("permiso")
    I.AJ.n["rebelde_pct"] = 100
    t = s.decidir(h, "no")
    assert "se ha ido igualmente" in t and s.fuera(h) is not None
    confianza = FV.crianza(h)["confianza"]
    vuelta = h["permiso"]["vuelta_abs"]
    s._hora_permiso(h, vuelta + 1, True)
    assert s.fuera(h) is None and FV.crianza(h)["confianza"] < confianza and "a escondidas" in robot.dicho()


def test_con_permiso_vuelve_a_su_hora_o_vas_a_recogerle(robot):
    p = _partida(robot)
    _pareja(p)
    h = _adolescente(p)
    s = p.sis.instituto
    I.AJ.n["tarde_pct"] = 0
    p.reloj = 19 * 60
    h["permiso"] = {"dia": p.dia, "tipo": "", "vuelta_abs": p.dia * 24 + 22}
    s.decidir(h, "si")
    assert s.fuera(h) == 22 and "amigos" in FV.motivo_salida(p, h)
    s._hora_permiso(h, p.dia * 24 + 22, True)
    assert s.fuera(h) is None and "en punto" in robot.dicho()
    h["permiso"] = {"dia": p.dia, "tipo": "", "vuelta_abs": p.dia * 24 + 22}
    s.decidir(h, "recoge")
    p.reloj = 21.5 * 60
    menus_familia.menu_hijo(p, h, None)
    elegir(robot, "Ir a recoger a Lucía")
    assert h["permiso"]["recogido"] and s.fuera(h) is None
    p.cfg["permiso_salir"] = "no"
    h.pop("permiso")
    p.reloj = (I.AJ.entero("permiso_hasta") - 0.5) * 60
    s._quizas_pedir()
    assert "permiso" not in h                                        # con no, no pide nada


# ------------------------------------------------------------------ la grúa con sus llaves
def test_la_grua_se_alquila_con_sus_llaves_y_se_devuelve(robot):
    p = partida(robot, dinero=2000)
    gruas = p.lug("pb_gruas")
    p.j.x, p.j.y = gruas.x, gruas.y
    menus_lugar._negocio(p, gruas)
    elegir(robot, "Alquilar una grúa con sus llaves")
    v = p.j.veh
    precio, fianza = p.precio("alquiler_grua", 60), p.precio("fianza_grua", 150)
    assert v is not None and v.modelo["id"] == "grua" and v.fianza_taxi == fianza and v.propio
    assert p.j.dinero == 2000 - precio - fianza and p.trabajo and p.trabajo["tipo"] == "grua"
    menus_lugar._negocio(p, gruas)                                   # montado en ella, en el negocio: se devuelve
    elegir(robot, "Devolver la grúa")
    assert p.j.veh is None and v.muerto and p.trabajo is None and p.j.dinero == 2000 - precio
    p.cfg["grua_llaves"] = False                                     # como antes: solo comprando el negocio
    menus_lugar._negocio(p, gruas)
    assert not any("Alquilar una grúa" in texto(o) for o in robot.app.pila[-1].opciones)
