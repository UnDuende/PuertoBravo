"""Issue 171, apartado 3.4: el taller de armas y el armero de las bandas de jugadores, y los golpes grandes en grupo, en un
servidor en línea. Todo lo lleva el servidor (servidor/arsenal_bandas.py y servidor/golpes_grandes.py); el juego pide y
dice lo que contesta (juego/arsenal_red.py y juego/golpes_red.py).

Lo de protocolo, con un servidor de verdad (Banco) y clientes de protocolo (Cli), como test_195_contenido_servidor.py: se
fabrica un arma, se ve en el armero, se da a un miembro y sigue ahí tras volver a entrar y tras reiniciar el servidor; un
golpe de dos en una escena privada con el botín, el dinero y la búsqueda que pone el servidor; y un reinicio o una
desconexión en pleno golpe lo cierran sin dejarlo colgado. Lo del juego, con el juego abierto (robot) y conectado."""
import time

from juego import contenido
from servidor import contenido as SC
from servidor import opciones as SO
from test_195_contenido_en_linea import _perfil
from test_199_issue154_pendiente import ECO, jug, nuevo, saldo_tras
from test_servidor import Banco, mundo

BANCO = next(l for l in mundo()["mapas"]["puerto_bravo"]["lugares"] if l["id"] == "banco")


def cn(c, que, espera=5, **campos):
    return c.leer("cn", filtro=lambda m: m.get("que") == que and all(m.get(k) == v for k, v in campos.items()), espera=espera)


def ultimo(c, que="arsenal"):
    """El último de esos mensajes que le ha llegado: cada cambio en el armero se manda a todos los de la banda."""
    time.sleep(0.4)
    m = cn(c, que)
    while True:
        try:
            m = c.leer("cn", filtro=lambda x: x.get("que") == que, espera=0.2)
        except AssertionError:
            return m


def hasta(c, cumple, que="arsenal", espera=10):
    """El primer mensaje de esos que cumple lo que se espera: en una máquina lenta, el último que ha llegado aún puede ser
    el de antes del cambio."""
    return c.leer("cn", filtro=lambda x: x.get("que") == que and cumple(x), espera=espera)


def arsenal(c, op, **mas):
    c.enviar(dict(mas, t="cn", que="arsenal", op=op))


def golpe(c, op, **mas):
    c.enviar(dict(mas, t="cn", que="golpe", op=op))


def _banda(b, jefe, otro, nombre="Los del Torno"):
    """jefe funda una banda, mete a otro y deja dinero en la caja."""
    jefe.estado(x=600.0, y=600.0, di=5000)
    otro.estado(x=600.0, y=600.0, di=5000)
    time.sleep(0.2)
    jefe.enviar({"t": "banda_crear", "nombre": nombre})
    jefe.leer("banda")
    jefe.enviar({"t": "banda_invitar", "a": otro.id})
    otro.leer("banda_invita")
    otro.enviar({"t": "banda_resp", "si": True})
    otro.leer("banda")
    jefe.enviar({"t": "banda_ingresar", "n": 2000})
    time.sleep(0.3)
    return b.hacer(lambda: jug(b, jefe).banda)


# ------------------------------------------------------------------ las opciones y el contrato
def test_las_opciones_del_servidor_tienen_su_seccion_y_el_perfil_lo_dice():
    claves = [o.clave for o in SO.de_seccion("bandas_golpes")]
    assert claves == ["taller_bandas", "taller_horas_dia", "taller_cola_max", "armero_max", "golpes_grandes", "golpe_grupo_min", "golpe_botin_pct",
                      "golpe_espera_minutos", "golpe_segundos_min"]
    serie = SO.valores_de_serie()
    assert serie["taller_bandas"] == serie["golpes_grandes"] == "si" and serie["golpe_grupo_min"] == 2
    assert SO.validar({"golpe_grupo_min": 0})[1]                                   # fuera de su rango: se dice
    t = mundo()["techos"]
    assert t["taller_armas"]["modelos"]["pistola"] == {"material": 2, "horas": 2} and t["taller_armas"]["balas"] > 0
    assert t["golpes"]["locales"]["banco"]["maximo"] >= t["golpes"]["locales"]["banco"]["minimo"] > 0 and "vigilante" in t["golpes"]["papeles"]
    assert mundo()["huella"] == "1d0b33876ae40ff3"                                 # el mundo exportado de nuevo no cambia de huella
    assert contenido.SISTEMAS["golpes_grandes"] == "delitos" and contenido.FUENTES["golpes"] == "delitos"


# ------------------------------------------------------------------ el taller y el armero
def test_el_taller_fabrica_el_armero_lo_ven_todos_se_da_y_sigue_al_volver_y_al_reiniciar(tmp_path):
    b = Banco(tmp_path, perfil_contenido="rol_completo", precio_banda=100)
    try:
        jefe, beto = nuevo(b, "Jefa"), nuevo(b, "Beto")
        banda = _banda(b, jefe, beto)
        assert banda is not None
        arsenal(beto, "encargar", modelo="pistola", n=1)                           # un miembro no encarga
        assert "jefe" in cn(beto, "arsenal_no")["motivo"]
        arsenal(jefe, "encargar", modelo="pistola", n=1, calidad="normal", destino="armero")
        arsenal(jefe, "encargar", modelo="tanque_inventado", n=1)
        assert "no sabe hacer" in cn(jefe, "arsenal_no")["motivo"]
        b.hacer(b.srv.arsenal_avanzar, 3.0)                                        # sin material, el banco se para y lo dice
        assert cn(jefe, "arsenal_parado")["modelo"] == "pistola"
        arsenal(jefe, "material", n=10)
        estado = ultimo(jefe)
        precio = mundo()["techos"]["taller_armas"]["material_precio"]
        assert estado["material"] == 10 and estado["caja"] == 2000 - 10 * precio
        b.hacer(b.srv.arsenal_avanzar, 1.0)                                        # una hora de las dos que pide
        assert b.hacer(lambda: b.srv.ar_bandas[str(banda)]["armas"]) == {}
        b.hacer(b.srv.arsenal_avanzar, 1.0)
        assert cn(beto, "arsenal_hecho")["hechas"] == {"pistola": 1}
        visto_jefe, visto_beto = ultimo(jefe), ultimo(beto)
        balas = mundo()["techos"]["taller_armas"]["balas"]
        for v in (visto_jefe, visto_beto):                                         # todos ven lo mismo
            assert v["armas"] == {"pistola": 1} and v["balas"] == {"pistola": balas} and v["material"] == 8 and v["cola"] == []
        cuenta_beto = b.hacer(lambda: jug(b, beto).cuenta)
        arsenal(jefe, "asignar", a=cuenta_beto, arma="pistola")
        r = beto.leer("recibe", filtro=lambda m: m.get("clase") == "arma")
        assert r["id"] == "pistola" and beto.leer("recibe", filtro=lambda m: m.get("clase") == "balas")["n"] == balas
        assert ultimo(beto)["tuya"]["arma"] == "pistola"
        arsenal(jefe, "asignar", a=cuenta_beto, arma="pistola")                    # ya lleva una
        assert "ya lleva" in cn(jefe, "arsenal_no")["motivo"]
        # vuelve a entrar: el servidor le dice qué arma suya es del armero
        beto.cerrar()
        time.sleep(0.3)
        beto = nuevo(b, "Beto")
        assert cn(beto, "arsenal", ok=True)["tuya"]["arma"] == "pistola"
        beto.cerrar()
        jefe.cerrar()
    finally:
        b.parar()
    b = Banco(tmp_path, perfil_contenido="rol_completo", precio_banda=100)        # el mismo disco: el armero sigue ahí
    try:
        beto, jefe = nuevo(b, "Beto"), nuevo(b, "Jefa")
        v = ultimo(beto)
        assert v["tuya"]["arma"] == "pistola" and v["armas"] == {} and v["material"] == 8
        assert [x["nombre"] for x in v["llevan"]] == ["Beto"]
        # cae: su juego lo dice y el arma vuelve al armero, sin sus balas
        arsenal(beto, "devolver", por="muerte")
        v = hasta(jefe, lambda x: x.get("armas") == {"pistola": 1})
        assert v["armas"] == {"pistola": 1} and v["llevan"] == [] and v["balas"] == {}
        ultimo(beto)
        assert all(m.get("que") != "arsenal_quita" for m in beto.cola)          # su juego ya se la ha quitado: no hace falta decírselo
        # la coge otra vez y deja la banda: su juego se la quita y vuelve al armero
        arsenal(beto, "coger", arma="pistola")
        beto.leer("recibe", filtro=lambda m: m.get("clase") == "arma")
        beto.enviar({"t": "banda_salir"})
        q = cn(beto, "arsenal_quita")
        assert q["arma"] == "pistola" and q["por"] == "fuera"
        assert b.hacer(lambda: b.srv.ar_bandas[str(banda)]["armas"]) == {"pistola": 1}
        assert "Armeros de las bandas: 1 bandas, 1 armas" in b.hacer(b.srv.orden, "instancias")
        # para quien lo encarga, y apagado por quien lleva el servidor
        arsenal(jefe, "encargar", modelo="pistola", n=1, destino="yo")
        assert ultimo(jefe)["cola"][0]["destino"] == "yo"
        b.hacer(b.srv.arsenal_avanzar, 2.0)
        assert jefe.leer("recibe", filtro=lambda m: m.get("clase") == "arma")["id"] == "pistola"
        b.hacer(b.srv.cfg.update, {"taller_bandas": "no"})
        arsenal(jefe, "ver")
        no = ultimo(jefe)
        assert no["ok"] is False
        assert "apagados el taller" in no["motivo"]
        assert jefe.ok["servidor"]["contenido"]["bandas"]["taller"] is True
    finally:
        b.parar()


# ------------------------------------------------------------------ el golpe grande
def _al_banco(*clis):
    for c in clis:
        c.estado(x=BANCO["x"] + 5, y=BANCO["y"] + 5, di=1000)
    time.sleep(0.3)


def _en_grupo(a, c):
    a.enviar({"t": "grupo_invitar", "a": c.id})
    c.leer("grupo_invita")
    c.enviar({"t": "grupo_resp", "si": 1})
    a.leer("grupo")


def _golpe_de_dos(b, a, c, papel="vigilante"):
    golpe(a, "crear", lugar="banco", con=[c.id], papeles={str(c.id): papel})
    assert cn(a, "golpe_espera")["faltan"] == ["Carla"]
    prop = cn(c, "golpe_propuesta")
    assert prop["papel"] == papel and prop["lugar"] == "banco"
    golpe(c, "responder", si=True)
    ok_a, ok_c = cn(a, "golpe_ok"), cn(c, "golpe_ok")
    assert ok_a["id"] == ok_c["id"] and ok_a["lo_llevas"] and not ok_c["lo_llevas"]
    return ok_a


def test_un_golpe_de_dos_en_su_escena_con_el_botin_el_dinero_y_la_busqueda_del_servidor(tmp_path):
    b = Banco(tmp_path, perfil_contenido="rol_completo", golpe_segundos_min=30, **ECO)
    try:
        a, c, otro = nuevo(b, "Ana"), nuevo(b, "Carla"), nuevo(b, "Otro")
        _al_banco(a, c, otro)
        golpe(a, "crear", lugar="banco", con=[])                                   # solo: hacen falta dos
        assert "hacen falta 2" in cn(a, "golpe_no")["motivo"]
        golpe(a, "crear", lugar="banco", con=[otro.id])                            # quien no va contigo no entra
        assert "ni en tu banda" in cn(a, "golpe_no")["motivo"]
        _en_grupo(a, c)
        _al_banco(a, c)
        golpe(a, "crear", lugar="tienda_paco", con=[c.id])                         # lejos de la puerta
        assert "puerta del local" in cn(a, "golpe_no")["motivo"]
        ok = _golpe_de_dos(b, a, c)
        assert otro.nada("cn")                                                     # nadie más ve nada
        ja, jc, jo = jug(b, a), jug(b, c), jug(b, otro)
        assert b.hacer(b.srv.instancia_de, ja) == b.hacer(b.srv.instancia_de, jc) == ok["id"]
        assert b.hacer(b.srv.a_salvo, ja) and not b.hacer(b.srv.a_salvo, jo)
        botin = b.hacer(lambda: b.srv.cn_ins[ok["id"]]["golpe"]["botin"])
        caja = mundo()["techos"]["golpes"]["locales"]["banco"]
        assert caja["minimo"] * 1.5 <= botin <= caja["maximo"] * 1.5               # lo valora el servidor: la caja del banco, por 150
        for fase in ("entrada", "control", "caja"):
            golpe(a, "fase", id=ok["id"], fase=fase)
            assert cn(c, "golpe_fase")["fase"] == fase                             # los demás lo oyen por la radio
        golpe(c, "fin", id=ok["id"], res="ok")                                     # solo lo acaba quien lo lleva
        golpe(a, "fase", id=ok["id"], fase="control")                              # hacia atrás no cuenta
        assert b.hacer(lambda: b.srv.cn_ins[ok["id"]]["golpe"]["fase"]) == 2
        golpe(a, "fase", id=ok["id"], fase="huida")
        cn(c, "golpe_fase", fase="huida")
        b.reloj.t += 40
        golpe(a, "fin", id=ok["id"], res="ok", valor=10 ** 9)                      # lo que diga el juego del botín no cuenta
        fa, fc = cn(a, "golpe_fin"), cn(c, "golpe_fin")
        assert fa["res"] == fc["res"] == "ok" and fa["reparto"] == fc["reparto"] == botin // 2 and fa["botin"] == botin
        assert fa["estrellas"] == fc["estrellas"] == caja["busqueda"] - 1          # con un vigilante, una estrella menos
        assert saldo_tras(b, a, 1000 + botin // 2, x=BANCO["x"], y=BANCO["y"]) == 1000 + botin // 2      # dinero justificado
        assert saldo_tras(b, c, 1000 + botin, x=BANCO["x"], y=BANCO["y"]) == 1000 + botin // 2           # y ni un euro más
        assert b.hacer(b.srv.instancias_cuantas) == 0 and not b.hacer(b.srv.a_salvo, ja)
        assert any(f["fuente"] == "ins:golpe:ok" for f in b.hacer(b.srv.alm.liquidaciones, None, 5))
        golpe(a, "crear", lugar="banco", con=[c.id])                               # el local y cada uno, en espera
        assert "en alerta" in cn(a, "golpe_no")["motivo"]
        # el juego no puede justificar por su cuenta el botín de un golpe
        a.enviar({"t": "cn", "que": "ing", "f": "golpes", "n": 5000})
        assert saldo_tras(b, a, 1000 + botin // 2 + 5000, x=BANCO["x"], y=BANCO["y"]) == 1000 + botin // 2
    finally:
        b.parar()


def test_un_golpe_acabado_demasiado_pronto_no_se_paga_y_uno_que_sale_mal_trae_busqueda(tmp_path):
    b = Banco(tmp_path, perfil_contenido="rol_completo", golpe_espera_minutos=0, golpe_segundos_min=30, policia="si")
    try:
        a, c = nuevo(b, "Ana"), nuevo(b, "Carla")
        _en_grupo(a, c)
        _al_banco(a, c)
        ok = _golpe_de_dos(b, a, c, papel="conductor")
        golpe(a, "fase", id=ok["id"], fase="huida")
        golpe(a, "fin", id=ok["id"], res="ok")                                     # nada más empezar
        assert cn(a, "golpe_fin")["res"] == cn(c, "golpe_fin")["res"] == "no_vale"
        assert b.hacer(lambda: jug(b, c).estrellas) == mundo()["techos"]["golpes"]["locales"]["banco"]["busqueda"]     # la policía del servidor
        ok = _golpe_de_dos(b, a, c, papel="conductor")
        golpe(a, "fin", id=ok["id"], res="policia")
        fin = cn(c, "golpe_fin")
        assert fin["res"] == "policia" and fin["reparto"] == 0
        b.hacer(b.srv.cfg.update, {"golpes_grandes": "no"})
        golpe(a, "crear", lugar="banco", con=[c.id])
        assert "apagados" in cn(a, "golpe_no")["motivo"]
        assert a.ok["servidor"]["contenido"]["bandas"]["golpes"] is True
    finally:
        b.parar()


def test_un_reinicio_o_una_desconexion_en_pleno_golpe_lo_cierran_sin_dejarlo_colgado(tmp_path):
    cfg = dict(perfil_contenido="rol_completo", golpe_espera_minutos=0, instancia_minutos=5, **ECO)
    b = Banco(tmp_path, **cfg)
    a, c = nuevo(b, "Ana"), nuevo(b, "Carla")
    _en_grupo(a, c)
    _al_banco(a, c)
    ok = _golpe_de_dos(b, a, c)
    golpe(a, "fase", id=ok["id"], fase="control")
    time.sleep(0.2)
    a.cerrar()
    c.cerrar()
    b.parar()
    b = Banco(tmp_path, **cfg)                                                     # se cae el servidor con el golpe a medias
    try:
        assert "golpe %d en banco, 2 personas, fase control, por recuperar" % ok["id"] in b.hacer(b.srv.orden, "instancias")
        a = nuevo(b, "Ana")
        r = cn(a, "recuperar")
        assert r["id"] == ok["id"] and r["tipo"] == "golpe" and r["lider"] is True
        golpe(a, "fin", id=ok["id"], res="cortado")                               # su juego ya no lo estaba jugando: se da por perdido
        fin = cn(a, "golpe_fin")
        assert fin["res"] == "cortado" and fin["reparto"] == 0 and fin["estrellas"] == 0
        assert b.hacer(b.srv.instancias_cuantas) == 0 and not b.hacer(lambda: b.srv.cn_ins)
        c = nuevo(b, "Carla")                                                      # quien no estaba lo oye al volver
        assert "se quedó a medias" in c.leer("aviso", filtro=lambda m: "golpe grande" in m.get("texto", ""))["texto"]
        # quien lo lleva se desconecta y no vuelve: se cierra al caducar, sin botín ni búsqueda
        _en_grupo(a, c)
        _al_banco(a, c)
        ok = _golpe_de_dos(b, a, c)
        a.cerrar()
        assert cn(c, "golpe_pausa")["quien"] == "Ana"
        b.reloj.t += 6 * 60
        b.hacer(b.srv.instancias_paso)
        fin = cn(c, "golpe_fin")
        assert fin["res"] == "caducada" and fin["reparto"] == 0
        assert b.hacer(b.srv.instancias_cuantas) == 0 and not b.hacer(lambda: b.srv.cn_ins)
        a = nuevo(b, "Ana")
        assert "se ha dado por perdido" in a.leer("aviso", filtro=lambda m: "golpe grande" in m.get("texto", ""))["texto"]
        # una propuesta a la que nadie contesta caduca
        _en_grupo(a, c)
        _al_banco(a, c)
        golpe(a, "crear", lugar="banco", con=[c.id])
        cn(c, "golpe_propuesta")
        b.hacer(lambda: [p.update(hasta=0) for p in b.srv.gg_prop.values()])
        b.hacer(b.srv.golpes_paso)
        assert "Nadie ha contestado" in cn(a, "golpe_no")["motivo"] and not b.hacer(lambda: b.srv.gg_prop)
    finally:
        b.parar()


# ------------------------------------------------------------------ el juego
def test_el_juego_dice_por_que_no_y_aplica_lo_que_dice_el_servidor(robot):
    p = robot.nueva_partida()
    sv_antes = p.sv
    try:
        ar, gr = p.sis.arsenal_red, p.sis.golpes_red
        assert gr.opciones_local(p.lugares.get("banco"), lambda *a, **k: a) == []          # sin conexión, nada nuevo en el local
        p.en_servidor = True
        p.sv = {"info": {"contenido": _perfil("rol_completo")}, "funciones": ["contenido"], "banda": None, "grupo": None, "miembros": []}
        assert "versión anterior" in ar.motivo() and "versión anterior" in gr.motivo()
        p.sv["info"]["contenido"]["bandas"] = {"taller": False, "golpes": False, "grupo_min": 2}
        ops = ar.opciones_banda(lambda texto, accion, ayuda: (texto, accion, ayuda))
        assert "no se juegan en este servidor" in ops[0][0] and "apagados el taller" in ops[0][2]
        ops = gr.opciones_local(p.lugares.get("banco"), lambda texto, accion, ayuda: (texto, accion, ayuda))
        assert "no se juega en este servidor" in ops[0][0] and "apagados los golpes" in ops[0][2]
        p.sv["info"]["contenido"] = dict(_perfil("basico"), bandas={"taller": True, "golpes": True, "grupo_min": 2})
        assert "delitos" in gr.motivo()                                            # sin los delitos encendidos, por qué
        p.sv["info"]["contenido"] = dict(_perfil("rol_completo"), bandas={"taller": True, "golpes": True, "grupo_min": 3})
        assert ar.motivo() == "" and gr.motivo() == ""
        assert "3 como poco" in gr.opciones_local(p.lugares.get("banco"), lambda texto, accion, ayuda: (texto, accion, ayuda))[0][2]
        # el armero: lo que dice el servidor, el arma que vuelve al armero
        p.dar_arma("pistola", 10)
        ar.mensaje({"t": "cn", "que": "arsenal", "ok": True, "rango": "miembro", "banda": "B", "caja": 0, "armas": {}, "balas": {}, "material": 0, "cola": [],
                    "llevan": [], "tuya": {"arma": "pistola", "balas": 24}, "modelos": [], "hist": [[3, "El taller deja pistola en el armero."]]})
        assert "Llevas del armero pistola" in ar.tuya_txt()
        ar.mensaje({"t": "cn", "que": "arsenal_quita", "arma": "pistola", "por": "fuera"})
        assert "pistola" not in p.j.armas and "vuelve a su armero" in robot.dicho()
        # el golpe: el dinero y la búsqueda que pone el servidor
        dinero = p.j.dinero
        gr.g = {"id": 7, "lider": False}
        p.sis.contenido.mensaje({"t": "cn", "que": "golpe_fin", "id": 7, "res": "ok", "reparto": 4321, "estrellas": 3, "botin": 8642})
        assert p.j.dinero == dinero + 4321 and p.j.puntos_busqueda >= 8 and gr.g is None          # nivel 3
        assert "te tocan 4321 euros" in robot.dicho()
        p.cfg["golpes_en_linea"] = "no"
        enviados = []
        def enviar(que, **mas):
            enviados.append((que, mas))
            return True
        p.sis.contenido.enviar = enviar
        p.sis.contenido.mensaje({"t": "cn", "que": "golpe_propuesta", "lider": "Ana", "nombre": "Banco", "papel": "vigilante", "miembros": ["Ana", "Tú"]})
        assert enviados == [("golpe", {"op": "responder", "si": False})]
    finally:
        p.en_servidor = False
        p.sv = sv_antes
        p.cfg["golpes_en_linea"] = "preguntar"
        p.sis.contenido.__dict__.pop("enviar", None)
        p.j.estrellas, p.j.puntos_busqueda = 0, 0.0
