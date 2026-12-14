"""Avisos y propuestas de un jugador que hace un mod de mapa (foro), y propuestas de bandas:

- tirarse al agua respeta la localidad donde estás: apareces junto a su puerto, no en la bocana de Puerto Bravo, y al
  volver nadando sales en ella (salida_agua.py); un mod puede decir dónde (salida_agua del mapa);
- las bandas de la ciudad de un mod solo operan allí, y cada banda tiene su base solo donde manda (gente.py, sedes_banda.py);
- la universidad: el aulario son cursos; las carreras, en la universidad, también la de un mod (universidad.py);
- elegir y trasladar el barrio de tu sede (sedes_banda.py);
- las coaliciones de bandas contra ti y la llamada a gran escala (coaliciones.py);
- la asociación de bandas: inscripción, cuota, congresos, acuerdos y el fondo para la policía (asociacion_bandas.py).

Todo en partidas de verdad, con los mapas y los mods de serie (Rocaviva es un mod de serie)."""
import math
import random

import pytest

from juego import asociacion_bandas as AS, banda_propia as BP, coaliciones as CO, gente as G, salida_agua, sedes_banda, sistemas, universidad
from juego import ciudad_viva, menus_vida, mundo as M
from juego.menus import Menu
from ayudas import partida, al_juego, texto

ROCAVIVA = ("Los Canteros", "Los del Horno", "Los Ribereños")


class Siempre(random.Random):
    """Un azar cuyas tiradas de random() dan siempre lo mismo: 0.0, pasa todo; 0.999, nada."""

    def __init__(self, valor):
        super().__init__(7)
        self.valor = valor

    def random(self):
        return self.valor


def _ir(robot, p, mapa, lugar):
    l = p.mapas[mapa].lugares_todos[lugar]
    p.cambiar_mapa(mapa, l.x, l.y)
    al_juego(robot)
    assert p.mundo.id == mapa
    return l


def _cerca(p):
    """El lugar del mar más cercano a ti y a cuántos metros."""
    x, y = p.pos()
    l = min(p.mundo.lugares.values(), key=lambda l: math.hypot(l.x - x, l.y - y))
    return l.id, math.hypot(l.x - x, l.y - y)


# ====================================================================== 1. el agua
def test_en_la_ciudad_de_un_mod_caes_junto_a_su_puerto_y_vuelves_a_ella_nadando(robot):
    p = partida(robot)
    emb = p.mapas["rocaviva"].lugares_todos["rv_embarcadero"]
    emb.d["a_lugar"] = "mar_puerto"                     # un embarcadero de mod que lleva a la bocana de Puerto Bravo
    _ir(robot, p, "rocaviva", "rv_embarcadero")
    assert p.caer_al_agua()
    assert p.mundo.tipo == "mar"
    cual, metros = _cerca(p)
    assert cual == "mar_rocaviva" and metros < 40, (cual, metros)
    muelle = p.mundo.lugares["mar_rocaviva"]
    p.j.x, p.j.y = muelle.x + 3, muelle.y
    assert p.nadar(0.02)
    assert p.mundo.id == "rocaviva"


def test_la_localidad_puede_decir_donde_caes(robot):
    p = partida(robot)
    p.mapas["rocaviva"].salida_agua = "mar_isla"
    _ir(robot, p, "rocaviva", "rv_embarcadero")
    assert p.caer_al_agua()
    assert _cerca(p)[0] == "mar_isla"


def test_en_los_mapas_de_serie_cada_uno_por_su_puerto(robot):
    p = partida(robot)
    for mapa, lugar, mar in (("cala_brava", "cb_embarcadero", "mar_cala"), ("puerto_bravo", "emb_playa", "mar_playa"),
                             ("san_lucero", "sl_embarcadero", "mar_sanlucero")):
        _ir(robot, p, mapa, lugar)
        assert p.caer_al_agua()
        assert _cerca(p)[0] == mar, mapa
        p.nadando = False


def test_al_cargar_se_avisa_del_embarcadero_que_lleva_a_otra_localidad():
    d = {"mapas": [
        {"id": "mar", "tipo": "mar", "lugares": [{"id": "mar_puerto", "nombre": "Bocana", "a_mapa": "puerto_bravo"}]},
        {"id": "puerto_bravo", "nombre": "Puerto Bravo", "lugares": [{"id": "emb", "nombre": "Embarcadero", "a_mapa": "mar", "a_lugar": "mar_puerto"}]},
        {"id": "mi_ciudad", "nombre": "Mi Ciudad", "lugares": [{"id": "mc_emb", "nombre": "Mi muelle", "a_mapa": "mar", "a_lugar": "mar_puerto"}]}]}
    avisos = salida_agua.revisar(d)
    assert len(avisos) == 1 and "Mi Ciudad" in avisos[0] and "Puerto Bravo" in avisos[0]
    d["mapas"][2]["salida_agua"] = "no_existe"
    assert "no es un lugar de ningún mar" in salida_agua.revisar(d)[0]
    d["mapas"][2]["salida_agua"] = "mar_puerto"
    assert salida_agua.revisar(d) == []


# ====================================================================== 2. las bandas de un mod, solo en su ciudad
def _banda(p, n=2, miembros=3):
    p.j.territorios = [b["id"] for b in p.mundo.barrios[:n]]
    p.j.banda, p.j.banda_nombre = miembros, "Los Nuestros"
    p.j.reputacion = 90
    p.j.banda_gente = [{"id": k + 1, "n": f"Miembro {k + 1}", "g": "h", "punteria": 5, "conduccion": 5, "nervios": 5, "lealtad": 50, "exp": 0, "rango": "soldado"}
                       for k in range(miembros)]
    p.j.dinero = 500000
    return p


def test_las_bandas_de_un_mod_solo_operan_en_su_ciudad(robot):
    p = partida(robot)
    assert all(G.mapas_banda(b) == frozenset({"rocaviva"}) for b in ROCAVIVA)
    assert not G.mapas_banda("Los Calaveras")
    assert not set(ROCAVIVA) & set(G.nombres_bandas())                      # en Puerto Bravo
    p.cfg["guerra_calle"] = True
    assert not {p.banda_de_barrio(b) for b in p.mundo.barrios} & set(ROCAVIVA)
    _ir(robot, p, "rocaviva", "rv_embarcadero")
    assert set(ROCAVIVA) <= set(G.nombres_bandas())


def test_cada_banda_tiene_su_base_solo_donde_manda(robot):
    p = _banda(partida(robot), n=1)
    p.j.territorios = ["playa"]
    p.sis.sedes.colocar(forzar=True)
    bases = [l for l in p.lugares.values() if l.tipo == "base_rival"]
    assert [l.d["banda"] for l in bases] == ["Los Calaveras"]               # sin guerra en la calle, solo quien manda en un barrio
    assert p.mundo.barrio(bases[0].x, bases[0].y)["id"] == "puerto"
    p.cfg["guerra_calle"] = True
    p.sis.sedes.colocar(forzar=True)
    bases = [l for l in p.lugares.values() if l.tipo == "base_rival"]
    assert bases and not {l.d["banda"] for l in bases} & set(ROCAVIVA)
    for l in bases:
        assert p.banda_de_barrio(p.mundo.barrio(l.x, l.y)) == l.d["banda"]


# ====================================================================== 3. la universidad
def test_el_aulario_lleva_a_la_universidad_y_un_mod_puede_tener_la_suya(robot):
    p = partida(robot, vida_universidad=True)
    _ir(robot, p, "san_lucero", "sl_aulario")
    aulario = p.lug("sl_aulario")
    menus_vida.academia(p, aulario)
    m = robot.app.pila[-1]
    o = next(o for o in m.opciones if texto(o).startswith("Las carreras están en Universidad de San Lucero"))
    o.accion()
    assert p.gps and p.gps["nombre"] == "Universidad de San Lucero"
    al_juego(robot)
    rv = p.mapas["rocaviva"]
    u = M.Lugar({"id": "rv_uni_prueba", "nombre": "Universidad de Rocaviva", "tipo": "universidad", "xy": [100.0, 100.0]}, rv)
    assert ciudad_viva.es_suyo(p, u) and universidad.en_la_localidad(p, rv) == []
    rv.lugares[u.id] = rv.lugares_todos[u.id] = u
    assert universidad.en_la_localidad(p, rv) == [u]
    universidad.menu_lugar(p, u)
    m = robot.app.pila[-1]
    assert isinstance(m, Menu) and "Llegas a Universidad de Rocaviva" in robot.dicho()
    assert any("asignaturas" in texto(o) for o in m.opciones)


# ====================================================================== 4. el barrio de la sede
def test_al_comprar_eliges_el_barrio_y_luego_la_trasladas(robot):
    p = _banda(partida(robot), n=3)
    s = next(x for x in BP.SEDES if x["id"] == "piso_franco")
    ok, txt = p.bp_comprar_sede(s)
    assert ok
    m = p.sis.sedes.tras_comprar(txt)
    assert m is robot.app.pila[-1] and m.titulo.startswith("¿En cuál de tus barrios")
    x = p.j.sedes.lista[-1]
    antes = x["barrio"]
    o = next(o for o in m.opciones if not texto(o).startswith(("Dejarla", p.sis.sedes.nombre_barrio(x))))
    destino = next(b["id"] for b in p.mundo.barrios if texto(o).startswith(b["nombre"]))
    dinero = p.j.dinero
    o.accion()
    assert x["barrio"] == destino != antes and p.j.dinero == dinero                     # elegirlo al comprar es gratis
    l = p.lugares[sedes_banda.PREFIJO + str(x["uid"])]
    assert p.mundo.barrio(l.x, l.y)["id"] == destino
    # trasladarla desde dentro: cuesta, la puerta pierde refuerzos y hay que esperar para otra
    x["resistencia"] = 100
    al_juego(robot)
    p.sis.sedes.menu_lugar(p, l)
    sm = robot.app.pila[-1]
    next(o for o in sm.opciones if texto(o).startswith("Trasladar la sede")).accion()
    tm = robot.app.pila[-1]
    next(o for o in tm.opciones if not texto(o).startswith("Volver")).accion()
    assert x["barrio"] != destino and p.j.dinero == dinero - sedes_banda.AJ.entero("traslado_precio")
    assert x["resistencia"] == 100 * sedes_banda.AJ("traslado_resistencia_pct") / 100 and x["trasladada"] == p.dia
    assert p.sis.sedes.motivo_traslado(x).startswith("La trasladasteis hace poco")
    p.cfg["sedes_barrio"] = "auto"
    assert p.sis.sedes.tras_comprar() is None


# ====================================================================== 5. las coaliciones
def test_cuantos_mas_barrios_mas_bandas_se_alian_contra_ti(robot):
    p = _banda(partida(robot, reconquista="normal"), n=8, miembros=12)
    co = p.sis.coaliciones
    assert co.tamano(5) == 1 and co.probabilidad(5) == 0
    assert co.tamano(10) == 3 and co.tamano(20) == 6
    assert co.probabilidad(10) > co.probabilidad(7) > 0
    p.cfg["coaliciones_bandas"] = "no"
    assert co.probabilidad(10) == 0
    p.cfg["coaliciones_bandas"] = "normales"
    # la reconquista prepara un asalto de una coalición de las bandas de Puerto Bravo, ninguna de Rocaviva
    CO.AJ.n["bandas_tramo"] = 5                                             # ocho barrios: cuatro bandas juntas
    p.reconquista_revisar()
    r = p.rec()
    r["calma"] = p.dia - 1
    for n in G.nombres_bandas(mapa=None):
        p.rec_banda(n).update(fuerza=60.0, umbral=50.0)
    p.dia += 1
    p.dia_reconquista(Siempre(0.0))
    a = r["asalto"]
    assert a and len(a["bandas"]) == 4 and not set(a["bandas"]) & set(ROCAVIVA)
    assert co.es_gran(a["bandas"])
    # empieza: se avisa como gran asalto, trae una oleada más y al llamar a los tuyos acuden más de lo normal
    a["dia"], a["hora"] = p.dia, 0
    p.reloj = 60
    p._rec_empezar_asalto(0.0)
    assert a["estado"] == "en_curso" and ("aliado contra ti" in robot.dicho() or "coalición" in robot.dicho())
    assert co.oleadas_de_mas(a["bandas"]) == 1 and co.oleadas_de_mas(a["bandas"][:2]) == 0
    BP.AJ.n["acompanan_max"] = 4
    for f in p.banda_fichas()[:3]:
        f["tarea"] = "vigilar:" + p.j.territorios[0]
    llegan, frase = sistemas.llamar(p)
    assert llegan == 4 + CO.AJ.entero("llamada_extra") and "gran escala" in frase
    sistemas.despedir(p)
    p.cfg["llamada_excepcional"] = False
    llegan, _ = sistemas.llamar(p)
    assert llegan == 4


def test_una_coalicion_asalta_una_sede_con_mas_fuerza(robot):
    p = _banda(partida(robot), n=8)
    s = next(x for x in BP.SEDES if x["id"] == "piso_franco")
    assert p.bp_comprar_sede(s)[0]
    al_juego(robot)
    bandas = p.sis.coaliciones.contra_sede("Los Cuervos", G.nombres_bandas(), Siempre(0.0))
    assert len(bandas) >= 2 and bandas[0] == "Los Cuervos"
    assert p.sis.coaliciones.fuerza_sede(len(bandas)) > 1 and p.sis.coaliciones.enemigos_sede(len(bandas)) > 0
    assert p.sis.coaliciones.contra_sede("Los Cuervos", G.nombres_bandas(), Siempre(0.999)) == ["Los Cuervos"]


# ====================================================================== 6. la asociación de bandas
def _asociacion(robot, p):
    """Vas a la Taberna La Sirena y abres la trastienda."""
    l = _ir(robot, p, "puerto_bravo", "taberna_puerto")
    o = next(o for o in p.sis.asociacion.opciones_lugar(l))
    o.accion()
    m = robot.app.pila[-1]
    assert isinstance(m, Menu) and m.titulo == "La Mesa del Rompeolas"
    return l, m


def test_inscribirse_ir_al_congreso_y_los_acuerdos(robot, monkeypatch):
    p = _banda(partida(robot), n=2)
    st = p.j.asociacion
    p.bp()["caja"] = 3000
    l, m = _asociacion(robot, p)
    dinero = p.j.dinero
    next(o for o in m.opciones if texto(o).startswith("Inscribir a tu banda, con cuota mensual")).accion()
    total = AS.AJ.entero("inscripcion") + p.sis.asociacion.cuota()
    assert st.miembro and p.bp()["caja"] == 0 and p.j.dinero == dinero - (total - 3000)
    assert st.pagado == p.dia + AS.AJ.entero("dias_mes") - 1
    assert p.rep_banda("Los Cuervos") == AS.AJ("respeto_inscripcion")
    # el congreso: un día de congreso, por la noche
    al_juego(robot)
    p.dia += AS.AJ.entero("congreso_cada") - p.dia % AS.AJ.entero("congreso_cada")
    p.reloj = AS.AJ.entero("congreso_hora") * 60 + 10
    l, m = _asociacion(robot, p)
    monkeypatch.setattr(AS, "_AZAR", Siempre(0.0))
    next(o for o in m.opciones if texto(o) == "Entrar al congreso").accion()
    c = robot.app.pila[-1]
    assert c.titulo.startswith("El congreso de")
    op = next(o for o in c.opciones if texto(o).startswith("Proponer una tregua con Los Cuervos"))
    p.sis.asociacion.proponer("tregua", "Los Cuervos", Siempre(0.0))
    assert p.sis.asociacion.protegido_de("Los Cuervos") and not p.sis.asociacion.protegido_de("Los Lagartos")
    assert op is not None and st.congreso == p.dia
    assert "Los Cuervos" not in [n for n in G.nombres_bandas() if not p.sis.asociacion.protegido_de(n)]
    # no agresión: ni coaliciones
    p.j.territorios = [b["id"] for b in p.mundo.barrios]
    assert p.sis.coaliciones.probabilidad() > 0
    p.sis.asociacion.proponer("no_agresion", "", Siempre(0.0))
    assert p.sis.asociacion.no_agresion() and p.sis.coaliciones.probabilidad() == 0
    # reparto: los barrios pagan más
    assert p.sis.asociacion.factor_proteccion() == 1.0
    p.sis.asociacion.proponer("reparto", "", Siempre(0.0))
    assert p.sis.asociacion.factor_proteccion() == pytest.approx(1 + AS.AJ("reparto_proteccion_pct") / 100)
    # romperlo: ir a por un barrio de otra banda
    fama, respeto, dinero = p.j.reputacion, p.rep_banda("Los Lagartos"), p.j.dinero
    assert "Has roto el acuerdo" in p.sis.asociacion.al_conquistar("Los Lagartos")
    assert p.rep_banda("Los Lagartos") < respeto and p.j.reputacion < fama and p.j.dinero < dinero
    # una propuesta rechazada
    assert "no sale" in p.sis.asociacion.proponer("tregua", "Los Barrenos", Siempre(0.999))


def test_la_cuota_se_cobra_sola_y_si_no_pagas_te_echan(robot):
    p = _banda(partida(robot), n=2)
    st = p.j.asociacion
    assert p.sis.asociacion.inscribir("mensual").startswith("Firmas")
    p.j.dinero, p.j.banco, p.bp()["caja"] = 50000, 0, 0
    p.dia = st.pagado + 1
    p.sis.asociacion._al_dia(p.dia)
    assert st.miembro and st.pagado >= p.dia and p.j.dinero == 50000 - p.sis.asociacion.cuota()
    p.j.dinero = 0
    p.dia = st.pagado + 1
    p.sis.asociacion._al_dia(p.dia)
    assert st.miembro and "te reclama la cuota" in robot.dicho()
    p.dia = st.pagado + AS.AJ.entero("gracia_dias") + 1
    p.sis.asociacion._al_dia(p.dia)
    assert not st.miembro and st.vetado > p.dia and "te ha echado" in robot.dicho()
    assert p.sis.asociacion.motivo_inscribir().startswith("Te echaron")


def test_faltar_a_los_congresos_sube_la_cuota_y_el_estilo_la_cambia(robot):
    p = _banda(partida(robot), n=2)
    st = p.j.asociacion
    p.sis.asociacion.inscribir("anual")
    cada = AS.AJ.entero("congreso_cada")
    st.desde = -100
    base = p.sis.asociacion.cuota()
    for _ in range(AS.AJ.entero("faltas_subida")):
        dia = (p.dia // cada + 1) * cada                                     # un día de congreso al que no vas
        p.dia = dia + 1
        p.sis.asociacion._al_dia(p.dia, Siempre(0.999))
    assert st.cuota_pct == 100 + AS.AJ("subida_pct") and p.sis.asociacion.cuota() > base
    st.cuota_pct = 100
    p.cfg["estilos_juego"] = True
    p.j.estilos.elegidos["banda"] = "golpe"
    assert p.sis.asociacion.cuota() == round(AS.AJ("cuota_anual") * 1.3)


def test_el_fondo_para_la_policia_ayuda_y_puede_salir_a_la_luz(robot):
    p = _banda(partida(robot), n=2)
    p.sis.asociacion.inscribir("mensual")
    assert not p.sis.asociacion.fondo_activo()
    assert "fondo común" in p.sis.asociacion.aportar(1000)
    assert p.sis.asociacion.fondo_activo() and p.j.asociacion.fondo == p.dia - 1 + AS.AJ.entero("fondo_dias_mil")
    assert p.sis.asociacion.factor_registro() == AS.AJ("fondo_registro_pct") / 100
    t = float(p.t_policia)
    p.eventos.emitir("sube_busqueda", estrellas=1)
    assert p.t_policia == t + AS.AJ("fondo_retraso")
    p.cfg["asociacion_fondo"] = False
    assert not p.sis.asociacion.fondo_activo()
    p.cfg["asociacion_fondo"] = True
    AS.AJ.n["escandalo_pct"] = 100
    p.sis.asociacion._al_dia(p.dia, Siempre(0.0))
    assert not p.sis.asociacion.fondo_activo() and p.j.puntos_busqueda > 0 and "Sale a la luz" in robot.dicho()


def test_las_opciones_nuevas_con_su_ayuda_y_en_la_foto():
    from juego.config import POR_DEFECTO, OPCIONES
    from juego.opciones_dep import FOTO
    assert POR_DEFECTO["sedes_barrio"] == "elegir" and OPCIONES["sedes_barrio"] == ["elegir", "trasladar", "auto"]
    assert POR_DEFECTO["coaliciones_bandas"] == "normales" and POR_DEFECTO["llamada_excepcional"] is True
    assert POR_DEFECTO["asociacion_bandas"] is True and POR_DEFECTO["asociacion_fondo"] is True
    assert {"sedes_barrio", "coaliciones_bandas", "llamada_excepcional", "asociacion_bandas", "asociacion_fondo"} <= set(FOTO)
