"""Issue 156: carreteras que se conducen, tráileres con encargos de carga, el parque de rampas y el piloto del GPS en
barcos y aeronaves.

- Las carreteras entre localidades se conducen de verdad (juego/carretera_viaje.py): tramos con carriles, cuestas y
  tierra, tráfico al que se adelanta, sucesos, paradas (descanso, gasolinera, báscula, mirador y venta) y piloto automático.
- El tráiler (juego/carretera.py): se compra o se coge de la empresa en las centrales de cargas; los encargos se cargan,
  se llevan por carretera y se cobran al descargar. La carga pesa en las cuestas y en los frenos; la frágil se rompe, la
  refrigerada se estropea y la peligrosa se derrama. Las básculas multan el sobrepeso y a quien se las salta.
- El parque de rampas (juego/parque_rampas.py): un recinto con solo rampas, tandas pagadas y récord.
- El piloto del GPS lleva también barcos y aeronaves sin trucos (juego/piloto_vehiculos.py).
- Nada de esto cambia la huella del mundo de los servidores.
"""
import random

import pygame

from juego import carretera as C, carretera_viaje as CV, config, menus_carretera, menus_lugares, mundo as M, parque_rampas as PR, sintesis, sistemas
from juego import catalogo_sonidos, opciones_dep as dep, packs, rutas
from juego.enlinea import huella_datos
from juego.menus import Menu
from ayudas import al_juego, elegir, partida, texto
from ayudas.menus import cambiar_opciones

SONIDOS_NUEVOS = ("motor_trailer", "freno_aire", "marcha_atras", "bascula_camion", "grava_ruedas")
OPCIONES = ("carretera_conducir", "carretera_largo", "carretera_trafico", "trailers", "trailer_peso", "basculas", "piloto_todos", "parque_rampas")


def _textos(robot):
    m = robot.app.pila[-1]
    assert isinstance(m, Menu), robot.dicho()[-300:]
    return [texto(o) for o in m.opciones]


def _oir(p):
    """Apunta los sonidos que suenan en la partida."""
    oidos = []
    original = p.son

    def son(nombre, xy=None, **kw):
        oidos.append(nombre)
        return original(nombre, xy, **kw)
    p.son = son
    return oidos


def _al_volante(p, modelo="sedan", lugar=None):
    x, y = (lugar.x, lugar.y) if lugar is not None else p.pos()
    v = p.crear_vehiculo(modelo, x, y, 0, None)
    p.j.x, p.j.y = x, y
    p._subir(v, False, callar=True)
    return v


def _encargo(p, tipo="normal", ton=20, sobrepeso=False, destino="vs_salida_sur", mapa="villaseca", paga=1000):
    p.j.carretera.encargo = {"carga": "prueba", "nombre": "cajas de prueba", "tipo": tipo, "ton": ton, "destino": destino, "mapa": mapa,
                             "km": 30, "paga": paga, "sobrepeso": sobrepeso, "estado": 100.0, "desde": 0, "plazo": None, "empresa": False,
                             "saltadas": 0, "pesado": False}
    return p.j.carretera.encargo


def _viaje(robot, p, v, de="puerto_bravo", salida="salida_norte", km=None, abrir=True):
    """Un viaje por la carretera de `salida`, sin tráfico ni sucesos, con el azar fijo."""
    C.AJ.n["suceso_cada_km"] = 0
    p.cfg["carretera_trafico"] = "sin"
    l = p.lug(salida)
    dest = p.lug(l.get("a_lugar"))
    vj = CV.Viaje(p, v, l, dest, p.mapas[dest.mapa], km or float(l.get("km", 20)), azar=random.Random(7))
    if abrir:
        robot.app.abrir(vj)
    return vj


def _tramo(vj, tipo):
    """Lleva el viaje al principio del tramo de ese tipo."""
    t = next(t for t in vj.ruta["tramos"] if t["tipo"] == tipo)
    vj.km = t["ini"] + 0.01
    vj.tramo_i = vj.ruta["tramos"].index(t)
    vj.parada_sig = len([q for q in vj.ruta["paradas"] if q["km"] < vj.km])
    return t


# ====================================================================== lo que no cambia
def test_la_huella_del_servidor_no_cambia_y_lo_nuevo_es_sin_conexion():
    d = M.cargar_datos(traducir=False)
    assert huella_datos(d) == "1d0b33876ae40ff3"
    assert "trailer" in M.solo_sin_conexion(d, "vehiculos")
    assert {"pb_cargas", "mf_cargas", "sl_cargas", "pb_parque_rampas"} <= M.solo_sin_conexion(d, "lugares")
    assert next(m for m in d["mapas"] if m["id"] == "parque_rampas")["tipo"] == "recinto"     # los recintos no entran en la huella


def test_las_opciones_existen_viajan_con_la_partida_y_se_cambian_en_el_menu(robot):
    for k in OPCIONES:
        assert k in config.POR_DEFECTO and k in dep.FOTO, k
    assert config.POR_DEFECTO["carretera_conducir"] == "preguntar" and config.POR_DEFECTO["piloto_todos"] is True
    partida(robot)
    cambios = cambiar_opciones(robot, OPCIONES)
    for k, c in cambios.items():
        assert c.ayuda and len(c.ayuda) > 60, k                 # cada una con su ayuda F1
        assert c.seccion.startswith("Movimiento y conducción"), (k, c.seccion)


def test_los_sonidos_nuevos_estan_en_la_sintesis_el_catalogo_y_todos_los_packs():
    S = sintesis.generar()
    nombres = {n for grupo in catalogo_sonidos.SONIDOS.values() for n, _, _ in grupo}
    import os
    carpetas = [os.path.join(rutas.PACKS, p) for p in ("alternativo", "envolvente", "realista", "retro")]
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    carpetas += [os.path.join(raiz, "componentes_extra", c, "pack") for c in ("sonidos_genny", "sonidos_modelado_fisico", "sonidos_alquimia")]
    for n in SONIDOS_NUEVOS:
        assert n in S and len(S[n]) > 1000 and n in nombres, n
        for c in carpetas:
            assert os.path.exists(os.path.join(c, n + ".flac")), (n, c)
    assert sintesis.es_bucle("motor_trailer") and sintesis.es_bucle("grava_ruedas")
    assert packs is not None


# ====================================================================== la ruta
def test_la_carretera_tiene_tramos_paradas_y_al_reves_las_subidas_son_bajadas():
    d = M.cargar_datos()
    ida = C.ruta(d, "villaseca", "monteferro", 60)
    vuelta = C.ruta(d, "monteferro", "villaseca", 60)
    assert abs(ida["tramos"][-1]["fin"] - 60) < 1e-6 and ida["tramos"][0]["ini"] == 0
    sube = next(t for t in ida["tramos"] if t["tipo"] == "puerto_sube")
    assert sube["pendiente"] > 0 and sube["carriles"] == 2
    baja = next(t for t in vuelta["tramos"] if t["nombre"] == "la bajada del Puerto del Cuervo")
    assert baja["tipo"] == "puerto_baja" and baja["pendiente"] < 0
    assert [q["tipo"] for q in ida["paradas"]] == list(reversed([q["tipo"] for q in vuelta["paradas"]]))
    assert {q["tipo"] for q in ida["paradas"]} == {"gasolinera", "bascula", "mirador", "descanso"}
    tierra = C.ruta(d, "fuentefria", "monteferro", 30)
    assert any(t["firme"] == "tierra" for t in tierra["tramos"])
    autovia = C.ruta(d, "puerto_bravo", "villaseca", 36)
    assert max(t["carriles"] for t in autovia["tramos"]) == 3
    otra = C.ruta(d, "no_existe", "tampoco", 20)                   # la de un mod sin carretera en los datos: se inventa una
    assert otra["tramos"] and otra["paradas"]


def test_la_salida_ofrece_conducir_y_la_opcion_decide(robot):
    p = partida(robot)
    l = p.lug("salida_norte")
    _al_volante(p, lugar=l)
    menus_lugares.salida(p, l)
    ops = _textos(robot)
    assert ops[0].startswith("Tomar la carretera") and any(o.startswith("Conducir la carretera hasta Villaseca: 36 kilómetros") for o in ops), ops
    al_juego(robot)
    p.cfg["carretera_conducir"] = "siempre"
    menus_lugares.salida(p, l)
    assert _textos(robot)[0].startswith("Conducir la carretera")
    al_juego(robot)
    p.cfg["carretera_conducir"] = "nunca"
    menus_lugares.salida(p, l)
    assert not any(o.startswith("Conducir") for o in _textos(robot))
    al_juego(robot)


# ====================================================================== conducir la carretera
def test_con_el_piloto_automatico_se_llega_a_la_otra_localidad(robot):
    p = partida(robot)
    l = p.lug("salida_norte")
    v = _al_volante(p, lugar=l)
    p.cfg["carretera_largo"] = "normal"
    C.AJ.n["suceso_cada_km"] = 0
    C.AJ.n["compresion"] = 200
    menus_lugares.salida(p, l)
    elegir(robot, "Conducir la carretera")
    vj = robot.app.pila[-1]
    assert isinstance(vj, CV.Viaje) and "Tomas la Autovía del Norte" in robot.dicho()
    reloj, dia = p.reloj, p.dia
    robot.tecla(pygame.K_TAB)
    assert vj.auto and "Piloto automático puesto" in robot.dicho()
    for _ in range(40):
        robot.frames(20)
        if p.mundo.id == "villaseca":
            break
    assert p.mundo.id == "villaseca" and p.j.veh is v and vj.hecho
    assert "llegas a Villaseca" in robot.dicho()
    assert p.j.carretera.km >= 17 and (p.dia, p.reloj) != (dia, reloj)


def test_intro_dice_como_va_y_f1_lo_explica(robot):
    p = partida(robot)
    v = _al_volante(p)
    vj = _viaje(robot, p, v)
    robot.tecla(pygame.K_RETURN)
    assert "Kilómetro 0 de 18: faltan 18 kilómetros para Villaseca" in robot.dicho() and "Villaseca" in robot.dicho() and "carriles por sentido" in robot.dicho()
    robot.tecla(pygame.K_F1)
    assert "Tabulador" in robot.dicho() and "freno motor" in robot.dicho()
    robot.tecla(pygame.K_ESCAPE)
    assert any(t.startswith("Dar la vuelta") for t in _textos(robot))
    elegir(robot, "Dar la vuelta")
    assert vj.hecho and robot.app.pila[-1] is p and p.mundo.id == "puerto_bravo"


def test_cambiar_de_carril_y_no_si_viene_alguien(robot):
    p = partida(robot)
    vj = _viaje(robot, p, _al_volante(p))
    _tramo(vj, "autovia")
    robot.tecla(pygame.K_LEFT)
    assert vj.carril == 1 and "carril central" in robot.dicho()
    vj.trafico.append({"km": vj.km + 0.01, "carril": 2, "vel": 90, "camion": False, "dicho": False, "que": "un coche"})
    robot.tecla(pygame.K_LEFT)
    assert vj.carril == 1 and "No puedes cambiar de carril" in robot.dicho()
    robot.tecla(pygame.K_RIGHT)
    robot.tecla(pygame.K_RIGHT)
    assert vj.carril == 0 and "No hay más carriles" in robot.dicho()


def test_alcanzar_al_de_delante_avisa_y_chocar_dana(robot):
    p = partida(robot)
    v = _al_volante(p)
    vj = _viaje(robot, p, v)
    _tramo(vj, "autovia")
    oidos = []
    original = robot.app.son
    robot.app.son = lambda n, **kw: (oidos.append(n), original(n, **kw))[1]
    vj.vel = 110.0
    lento = {"km": vj.km + 0.1, "carril": 0, "vel": 60.0, "camion": True, "dicho": False, "que": "un camión"}
    vj.trafico.append(lento)
    robot.frames(3, mantener=(pygame.K_UP,))
    assert "Un camión delante, en tu carril" in robot.dicho()
    assert "sonar" in oidos                                       # el pitido que se acelera al acercarte
    salud = v.salud
    lento["km"] = vj.km + 0.005
    robot.frames(1, mantener=(pygame.K_UP,))
    assert v.salud < salud and "Golpeas por detrás" in robot.dicho() and vj.vel <= 60


def test_en_la_de_un_carril_el_contrario_trae_gente_de_frente(robot):
    p = partida(robot)
    v = _al_volante(p)
    vj = _viaje(robot, p, v, salida="salida_este")               # la Autovía de la Costa acaba en nacional
    _tramo(vj, "nacional")
    robot.tecla(pygame.K_LEFT)
    assert vj.carril == 1 and "carril contrario" in robot.dicho()
    vj.frente = {"km": vj.km + 0.2, "dicho": False, "vel": 80.0, "que": "un tráiler"}
    vj.vel = 80.0
    robot.frames(1)
    assert "Viene un tráiler de frente" in robot.dicho()
    salud = v.salud
    vj.frente["km"] = vj.km + 0.0001
    robot.frames(1)
    assert v.salud < salud - 30 and "Choque de frente" in robot.dicho() and vj.carril == 0


def test_las_obras_y_los_animales(robot):
    p = partida(robot)
    v = _al_volante(p)
    vj = _viaje(robot, p, v)
    _tramo(vj, "autovia")
    vj.vel = 100.0
    vj.suceso = {"tipo": "animal", "km": vj.km + 0.0001, "hasta": vj.km + 0.5, "dicho": False, "vel": 30.0, "carril": 0}
    salud = v.salud
    robot.frames(1)
    assert v.salud < salud and vj.vel < 100
    vj.suceso = {"tipo": "obras", "km": vj.km + 0.0001, "hasta": vj.km + 0.5, "dicho": False, "vel": 20.0, "carril": 0}
    salud = v.salud
    robot.frames(1)
    assert v.salud < salud and vj.carril == 1                    # te comes los conos y te apartas
    robot.tecla(pygame.K_RIGHT)
    assert vj.carril == 1                                         # el carril cortado no se puede coger


def test_la_tierra_frena_suena_a_grava_y_tiene_baches(robot):
    p = partida(robot)
    v = _al_volante(p)
    vj = _viaje(robot, p, v, salida="salida_este")
    asfalto = vj.vel_max()
    vj.ruta["tramos"][-1]["firme"] = "tierra"
    _tramo(vj, vj.ruta["tramos"][-1]["tipo"])
    vj.tramo_i = 0                                                # venía de la autovía
    vj._tramo_nuevo()
    assert vj.vel_max() < asfalto and "camino de tierra" in robot.dicho()
    vj.vel = 40.0
    vj.km_bache = vj.km
    salud = v.salud
    vj._baches(vj.tramo(), 0.01)
    assert v.salud < salud and "bache" in robot.dicho()


def test_la_carga_se_nota_en_la_cuesta(robot):
    p = partida(robot)
    v = _al_volante(p, "trailer")

    def velocidad(con_carga, peso="realista"):
        p.cfg["trailer_peso"] = peso
        p.j.carretera.encargo = {}
        if con_carga:
            _encargo(p, ton=25)
        vj = _viaje(robot, p, v, de="villaseca", salida="vs_salida_norte")
        _tramo(vj, "puerto_sube")
        vj.vel = 40.0
        robot.frames(60, mantener=(pygame.K_UP,))
        vj.hecho = True                                           # se cierra sin llegar
        vj._callar()
        robot.app.cerrar(vj)
        return vj.vel
    vacio, cargado, sin_peso = velocidad(False), velocidad(True), velocidad(True, "no")
    assert cargado < vacio - 3, (cargado, vacio)
    assert abs(sin_peso - vacio) < 1, (sin_peso, vacio)


def test_bajando_con_carga_los_frenos_se_calientan_y_el_freno_motor_no(robot):
    p = partida(robot)
    v = _al_volante(p, "trailer")
    _encargo(p, ton=24)
    vj = _viaje(robot, p, v, de="villaseca", salida="vs_salida_norte")
    vj.ruta["tramos"][1]["pendiente"] = -6.0                      # la subida del puerto, puesta de bajada
    _tramo(vj, "puerto_sube")
    vj.vel = 70.0
    robot.frames(300, mantener=(pygame.K_DOWN,))
    assert vj.calor >= C.AJ("calor_aviso") and "Los frenos se calientan" in robot.dicho()
    vj.calor = 0.0
    robot.tecla(pygame.K_b)
    assert vj.freno_motor and "Freno motor puesto" in robot.dicho()
    vj.vel = 60.0
    robot.frames(60)
    assert vj.calor == 0.0


def test_las_paradas_avisan_y_se_entra_despacio_por_la_derecha(robot):
    p = partida(robot, dinero=500)
    v = _al_volante(p)
    vj = _viaje(robot, p, v)
    q = vj.ruta["paradas"][0]
    assert q["tipo"] == "descanso"
    vj.km = q["km"] - 1.0
    vj.vel = 25.0
    robot.frames(1)
    assert "El Área de descanso El Pinar a 1 kilómetro, por la derecha" in robot.dicho()
    vj.km = q["km"] - 0.05
    robot.frames(1)
    m = robot.app.pila[-1]
    assert isinstance(m, Menu) and vj.en_parada == 0 and "Entras en el Área de descanso El Pinar" in robot.dicho()
    ops = _textos(robot)
    assert any(o.startswith("Descansar un rato") for o in ops) and any(o.startswith("Dormir en la cabina") for o in ops)
    hora = (p.dia, p.reloj)
    elegir(robot, "Descansar un rato")
    assert (p.dia, p.reloj) != hora
    elegir(robot, "Seguir el viaje")
    assert robot.app.pila[-1] is vj and vj.en_parada is None and vj.parada_sig == 1


def test_en_la_gasolinera_se_llena_de_gasoleo_profesional(robot):
    p = partida(robot, dinero=2000, combustible=True)
    v = _al_volante(p, "trailer")
    vj = _viaje(robot, p, v, salida="salida_este")
    v.litros = 50.0
    q = vj.ruta["paradas"][0]
    assert q["tipo"] == "gasolinera"
    vj.km, vj.vel = q["km"], 20.0
    robot.frames(1)
    elegir(robot, "Llenar el depósito")
    assert v.litros > 390 and p.j.dinero < 2000 and "gasóleo profesional" in robot.dicho()
    al_juego(robot)


def test_la_bascula_pesa_y_multa_el_sobrepeso(robot):
    p = partida(robot, dinero=5000)
    v = _al_volante(p, "trailer")
    _encargo(p, ton=30, sobrepeso=True)
    vj = _viaje(robot, p, v, salida="salida_este")
    q = next(q for q in vj.ruta["paradas"] if q["tipo"] == "bascula")
    q["abierta"] = True
    oidos = _oir(p)
    vj.km, vj.vel = q["km"], 20.0
    vj.parada_sig = vj.ruta["paradas"].index(q)
    robot.frames(1)
    elegir(robot, "Pasar por la báscula")
    assert "bascula_camion" in oidos and "46 toneladas" in robot.dicho()
    assert p.j.dinero == 5000 - C.AJT.entero("multa_sobrepeso") and "sobrepeso" in robot.dicho()
    elegir(robot, "Seguir el viaje")
    assert p.j.carretera.encargo["saltadas"] == 0                 # pasó por ella: no se la ha saltado


def test_saltarse_la_bascula_abierta_y_el_control_al_llegar(robot):
    p = partida(robot, dinero=5000)
    v = _al_volante(p, "trailer")
    _encargo(p, ton=20)
    vj = _viaje(robot, p, v, salida="salida_este")
    q = next(q for q in vj.ruta["paradas"] if q["tipo"] == "bascula")
    q["abierta"] = True
    vj.parada_sig = vj.ruta["paradas"].index(q)
    vj.km, vj.vel = q["km"] + C.AJ("ventana_parada") + 0.01, 90.0
    robot.frames(1)
    assert p.j.carretera.encargo["saltadas"] == 1 and "Te has saltado la báscula" in robot.dicho()

    class Siempre:
        def random(self):
            return 0.0
    assert p.sis.carretera.control_al_llegar(azar=Siempre())
    assert p.j.dinero == 5000 - C.AJT.entero("multa_bascula") and "control de tráfico" in robot.dicho()
    assert p.j.carretera.encargo["saltadas"] == 0
    p.cfg["basculas"] = False                                     # con las básculas que no multan, no hay control
    p.j.carretera.encargo["saltadas"] = 2
    assert not p.sis.carretera.control_al_llegar(azar=Siempre())


# ====================================================================== el tráiler en la ciudad
def test_el_trailer_cargado_acelera_y_frena_peor(robot):
    p = partida(robot)
    v = _al_volante(p, "trailer")
    robot.frames(1)
    vacio = (p.sis.vehiculos_mas.factor_acel(v), sistemas.factor_frenada(v))
    _encargo(p, ton=20)
    robot.frames(1)
    cargado = (p.sis.vehiculos_mas.factor_acel(v), sistemas.factor_frenada(v))
    assert cargado[0] < vacio[0] * 0.6 and cargado[1] < vacio[1] * 0.6
    p.cfg["trailer_peso"] = "no"
    robot.frames(1)
    assert sistemas.factor_frenada(v) == vacio[1]


def test_el_trailer_pita_marcha_atras_y_suelta_el_aire_del_freno(robot):
    p = partida(robot)
    v = _al_volante(p, "trailer")
    assert v.modelo["motor"] == "motor_trailer" and v.modelo["claxon"] == "claxon_trompeta"
    oidos = _oir(p)
    v.vel = -3.0
    robot.frames(2)
    assert "marcha_atras" in oidos
    v.vel = 10.0
    robot.frames(3, mantener=(pygame.K_DOWN,))
    assert "freno_aire" not in oidos
    robot.frames(1)
    assert "freno_aire" in oidos


# ====================================================================== la central y los encargos
def test_la_central_compra_el_trailer_y_carga_un_encargo_que_se_cobra_al_descargar(robot):
    p = partida(robot, dinero=100000)
    l = p.lug("pb_cargas")
    p.j.x, p.j.y = l.x, l.y
    menus_carretera.central(p, l)
    ops = _textos(robot)
    ofertas = [o for o in ops if " toneladas de " in o]
    assert len(ofertas) == C.AJT.entero("ofertas") and any(o.startswith("Comprar un Tráiler Mastín") for o in ops)
    elegir(robot, "Comprar un Tráiler Mastín")
    mio = next(v for v in p.vehiculos if v.modelo["id"] == "trailer")
    assert p.es_mio(mio) and p.j.dinero == 100000 - C.AJT.entero("trailer_precio")
    al_juego(robot)
    p.j.x, p.j.y = mio.x, mio.y
    p._subir(mio, False, callar=True)
    o = p.sis.carretera.ofertas(l)[0]
    texto_carga = p.sis.carretera.aceptar(o)
    enc = p.j.carretera.encargo
    assert enc and enc["ton"] == o["ton"] and "toneladas" in texto_carga and p.gps is not None
    dest = p.lug(o["destino"])
    p.cambiar_mapa(dest.mapa, dest.x, dest.y, 0.0, "")
    mio.x, mio.y, mio.vel = dest.x, dest.y, 0.0
    dinero = p.j.dinero
    robot.frames(3)
    assert not p.j.carretera.encargo and p.j.carretera.entregas == 1
    assert p.j.dinero == dinero + o["paga"] and "Descargas en" in robot.dicho()


def test_sin_trailer_se_coge_uno_de_la_empresa_y_se_cobra_la_mitad(robot):
    p = partida(robot, dinero=1000)
    l = p.lug("pb_cargas")
    p.j.x, p.j.y = l.x, l.y
    menus_carretera.central(p, l)
    o = p.sis.carretera.ofertas(l)[0]
    elegir(robot, p.sis.carretera.oferta_txt(o))
    assert "No llevas un tráiler" in robot.app.pila[-1].titulo
    elegir(robot, "Coger un tráiler de la empresa")
    assert C.es_trailer(p.j.veh) and p.j.veh.empresa and not p.es_mio(p.j.veh)
    assert p.j.carretera.encargo["paga"] == int(round(o["paga"] * C.AJT("empresa_pct") / 100.0))


def test_anular_el_encargo_cuesta(robot):
    p = partida(robot, dinero=1000)
    _al_volante(p, "trailer")
    _encargo(p)
    t = p.sis.carretera.cancelar()
    assert not p.j.carretera.encargo and p.j.dinero == 1000 - C.AJT.entero("cancelar_multa") and "anulas" in t


def test_la_fragil_se_rompe_la_refrigerada_se_estropea_y_la_peligrosa_se_derrama(robot):
    p = partida(robot, dinero=10000)
    v = _al_volante(p, "trailer")
    enc = _encargo(p, tipo="fragil")
    robot.frames(1)
    p.danar_vehiculo(v, 30)
    robot.frames(1)
    assert enc["estado"] < 100 and "algo de la carga frágil se ha roto" in robot.dicho()
    enc = _encargo(p, tipo="refrigerada")
    enc["plazo"] = p.sis.carretera.ahora() - 1
    p.sis.carretera._vigilar_frio(120)
    assert enc["estado"] == 100 - 2 * C.AJT("frio_pct_hora") and "se está estropeando" in robot.dicho()
    enc = _encargo(p, tipo="peligrosa")
    robot.frames(1)
    v.salud = v.salud_max * 0.5
    robot.frames(1)
    p.danar_vehiculo(v, v.salud_max * 0.3)
    robot.frames(1)
    assert not p.j.carretera.encargo and p.j.dinero < 10000 and "se ha derramado" in robot.dicho()


def test_la_carga_danada_paga_menos(robot):
    p = partida(robot)
    v = _al_volante(p, "trailer")
    enc = _encargo(p, paga=1000, destino="pb_cargas", mapa="puerto_bravo")
    enc["estado"] = 60.0
    l = p.lug("pb_cargas")
    v.x, v.y, v.vel = l.x, l.y, 0.0
    dinero = p.j.dinero
    robot.frames(2)
    assert p.j.dinero == dinero + 600 and "al 60 por ciento" in robot.dicho()


def test_el_encargo_se_guarda_con_la_partida(robot):
    p = partida(robot)
    _encargo(p, tipo="fragil", ton=7)
    p.j.carretera.record_rampas = 4
    d = p.j.a_dict()
    assert d["cr_encargo"]["ton"] == 7 and d["cr_record_rampas"] == 4
    from juego.entidades import Jugador
    j2 = Jugador()
    j2.de_dict(d)
    assert j2.carretera.encargo["tipo"] == "fragil" and j2.carretera.record_rampas == 4


def test_sin_trailers_la_central_no_da_trabajo(robot):
    p = partida(robot)
    p.cfg["trailers"] = False
    menus_carretera.central(p, p.lug("pb_cargas"))
    assert robot.app.pila[-1] is p and "no te dan trabajo" in robot.dicho()


# ====================================================================== el parque de rampas
def test_el_parque_de_rampas_se_entra_se_salta_y_la_tanda_paga(robot):
    p = partida(robot, dinero=500)
    puerta = p.lug("pb_parque_rampas")
    v = _al_volante(p, "sedan", lugar=puerta)
    p.sis.parque_rampas.menu(puerta)
    elegir(robot, "Entrar en el parque")
    assert p.mundo.id == PR.MAPA and p.j.veh is v and p.j.dinero == 500 - PR.AJ.entero("entrada")
    rampas = p.sis.parque_rampas.rampas(PR.MAPA)
    assert len(rampas) == 8 and all(r["parque"] for r in rampas)
    caseta = next(q for q in p.mundo.lugares.values() if q.get("especial") == PR.CASETA)
    p.sis.parque_rampas.menu(caseta)
    ops = _textos(robot)
    assert any(o.startswith("La rampa de los novatos: a 45") for o in ops)
    elegir(robot, "Empezar una tanda")
    assert p.sis.parque_rampas.tanda is not None and "Empieza la tanda" in robot.dicho()
    # una rampa de verdad: bien alineado y deprisa, despega
    r = next(r for r in rampas if r["id"] == "pr_tablones")
    dx, dy = M.DIRS[r["dir"]]
    v.x, v.y = r["x"] - dx * 12, r["y"] - dy * 12
    v.rumbo, v.dir, v.vel = r["rumbo"], r["dir"], (r["velocidad"] + 15) / 3.6
    despega = False
    for _ in range(20):
        robot.frames(1, mantener=(pygame.K_UP,))
        despega = despega or p._salto is not None
    assert despega
    saltos = list(p.j.saltos)
    p._salto_limpio(r, 30)
    assert p.sis.parque_rampas.tanda["n"] >= 1 and p.j.saltos == saltos      # cuenta en la tanda, no en la colección
    n = p.sis.parque_rampas.tanda["n"]
    dinero = p.j.dinero
    p.sis.parque_rampas.tanda["hasta"] = p.t
    robot.frames(1)
    assert p.sis.parque_rampas.tanda is None and p.j.dinero >= dinero + n * PR.AJ.entero("premio_salto")
    assert p.j.carretera.record_rampas == n
    # guardar dentro te deja en la puerta, y salir también
    assert p.a_dict()["jugador"]["mapa"] == "puerto_bravo"
    p.sis.parque_rampas.menu(caseta)
    elegir(robot, "Salir del parque")
    assert p.mundo.id == "puerto_bravo" and p.j.veh is v


def test_a_pie_te_dejan_un_buggy_y_sin_la_opcion_esta_cerrado(robot):
    p = partida(robot, dinero=500)
    puerta = p.lug("pb_parque_rampas")
    p.j.x, p.j.y = puerta.x, puerta.y
    p.sis.parque_rampas.menu(puerta)
    elegir(robot, "Entrar en el parque")
    caseta = next(q for q in p.mundo.lugares.values() if q.get("especial") == PR.CASETA)
    p.sis.parque_rampas.menu(caseta)
    elegir(robot, "Coger un buggy")
    assert p.j.veh is not None and p.j.veh.modelo["id"] == "buggy"
    p.sis.parque_rampas.salir()
    p.cfg["parque_rampas"] = False
    assert p.sis.parque_rampas.rampas(PR.MAPA) == []
    p.sis.parque_rampas.menu(puerta)
    assert robot.app.pila[-1] is p and "Está cerrado" in robot.dicho()


# ====================================================================== el piloto en todos los vehículos
def _en_el_mar(p):
    mar = next(m for m in p.mapas.values() if m.tipo == "mar")
    p.cambiar_mapa(mar.id, *mar.punto_libre(mar.ancho / 2, mar.alto / 2))
    barco = next(mo for mo in p.datos["vehiculos"] if mo.get("barco"))
    v = p.crear_vehiculo(barco["id"], p.j.x, p.j.y, 0, None)
    p._subir(v, False, callar=True)
    dx, dy = mar.punto_libre(v.x + 60, v.y)
    p.fijar_gps(dx, dy, "Boya", callar=True)
    return v


def test_el_piloto_del_gps_lleva_el_barco_sin_trucos(robot):
    p = partida(robot)
    v = _en_el_mar(p)
    robot.tecla(pygame.K_y)
    assert p.cfg["piloto_gps"] and "el barco navega solo" in robot.dicho()
    antes = (v.x, v.y)
    robot.frames(30)
    assert (v.x, v.y) != antes


def test_sin_la_opcion_el_barco_no_va_solo(robot):
    p = partida(robot)
    p.cfg["piloto_todos"] = False
    v = _en_el_mar(p)
    robot.tecla(pygame.K_y)
    assert "en el agua no conduce" in robot.dicho()
    antes = (v.x, v.y)
    robot.frames(30)
    assert (v.x, v.y) == antes


def test_el_piloto_del_gps_vuela_el_helicoptero_hasta_el_destino(robot):
    p = partida(robot)
    p.cfg["vuelo_real"] = False
    v = _al_volante(p, "helicoptero")
    x, y = v.x, v.y
    p.fijar_gps(x + 200, y, "Destino", callar=True)
    robot.tecla(pygame.K_y)
    assert "vuela solo hasta el destino" in robot.dicho()
    robot.frames(150)
    assert v.x > x + 20
