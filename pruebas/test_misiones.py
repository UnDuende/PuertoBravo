"""Juega todas las misiones del juego de principio a fin (con atajos) para validar datos y motor."""
import math

import pygame

from juego.menus import Dialogo, Menu


def _ir_a(robot, l):
    """Coloca al jugador junto a un lugar, cambiando de mapa (y de vehículo) si hace falta."""
    p = robot.p
    j = p.j
    destino = p.mapas[l.mapa]
    if destino.tipo == "mar":
        if p.mundo.id != "mar":
            if j.veh:
                v = j.veh
                p.salir_vehiculo(forzado=True)
                p.quitar_vehiculo(v)
            p.cambiar_mapa("mar", l.x, l.y - 30)
        if not j.veh:
            v = p.crear_vehiculo("lancha", l.x, l.y - 30, 0, None)
            p._subir(v, False, callar=True)
        j.veh.x, j.veh.y = destino.punto_libre(l.x, l.y - 12)
        j.veh.vel = 0
        return
    if p.mundo.id != l.mapa:
        if j.veh and (p.mundo.tipo == "mar" or j.veh.modelo.get("barco")):
            v = j.veh
            p.salir_vehiculo(forzado=True)
            p.quitar_vehiculo(v)
        if j.veh:
            x, y, d = destino.plaza_junto_a(l)
            p.cambiar_mapa(l.mapa, x, y, d * 90.0)
        else:
            p.cambiar_mapa(l.mapa, l.x, l.y)
    if j.veh and j.veh.modelo.get("vuela"):
        j.veh.x, j.veh.y, j.veh.vel = l.x, l.y, 0.0
    elif j.veh:
        x, y, d = p.mundo.plaza_junto_a(l)
        j.veh.x, j.veh.y, j.veh.vel = x, y, 0.0
    else:
        j.x, j.y = l.x, l.y


def _jugar_mision(robot, m):
    p = robot.p
    j = p.j
    j.salud = j.salud_max
    if j.veh:
        v = j.veh
        p.salir_vehiculo(forzado=True)
        p.quitar_vehiculo(v)
    _ir_a(robot, p.lugares[m["lugar"]])
    robot.frames(15)
    assert p.mision_en_lugar(m["lugar"]) is not None or m.get("tutorial"), f"{m['id']}: no disponible"      # los tutoriales se empiezan desde el móvil
    p.iniciar_mision(m)
    for vuelta in range(400):
        robot.saltar_dialogos()
        if p.mision is None:
            break
        assert p.mision["def"]["id"] == m["id"]
        ms = p.mision
        paso = ms["def"]["pasos"][ms["paso"]]
        tipo = paso["tipo"]
        l = p.lugares.get(paso.get("lugar", ""))
        j.salud = j.salud_max
        if tipo == "ir":
            _ir_a(robot, l)
            if paso.get("exige") == "radar":                     # el ejercicio del radar del primer tutorial: hay que usarlo
                robot.frames(3)
                assert p.mision and p.mision["paso"] == ms["paso"], f"{m['id']}: el paso del radar se cumple sin usar el radar"
                robot.tecla(pygame.K_TAB)
        elif tipo == "robar":
            if ms.get("pendiente"):
                _ir_a(robot, l)
                robot.frames(3)
            v = ms["veh"]
            assert v is not None, f"{m['id']}: no se creó el vehículo"
            v.cerrado = False
            j.x, j.y = p.mundo.punto_libre(v.x + 2, v.y)
            robot.tecla(pygame.K_f)
            assert j.veh is v, f"{m['id']}: no pudo subir. {robot.dicho()}"
        elif tipo == "entregar":
            assert j.veh is ms["veh"]
            _ir_a(robot, l)
        elif tipo == "eliminar":
            if not ms["generado"]:
                _ir_a(robot, l)
                robot.frames(4)
            assert ms["generado"], f"{m['id']}: no aparecen enemigos. {robot.dicho()}"
            for e in list(ms["enemigos"]):
                if getattr(e, "intimidar", False):              # al que solo hay que asustar se le hace rendirse, no se le mata
                    p.rendir_persona(e)
                else:
                    p.danar_persona(e, 9999)
        elif tipo == "recoger":
            if ms.get("pendiente"):
                _ir_a(robot, l)
                robot.frames(3)
            o = ms["objeto"]
            assert o is not None, f"{m['id']}: no hay objeto"
            if j.veh and p.mundo.tipo != "mar":
                v = j.veh
                p.salir_vehiculo(forzado=True)
            if j.veh:
                j.veh.x, j.veh.y = o.x, o.y
            else:
                j.x, j.y = o.x, o.y
            robot.tecla(pygame.K_RETURN)
        elif tipo == "seguir":
            if ms.get("pendiente"):
                _ir_a(robot, l)
                robot.frames(3)
            o = ms["movil"]
            o["espera"], o["i"] = 0, len(o["ruta"])                  # el seguido llega a su destino...
            o["x"], o["y"] = o["ruta"][-1]
            p.teletransportar(*p.mundo.punto_libre(o["x"] + 14, o["y"]))    # ...y tú detrás, a buena distancia
        elif tipo == "escoltar":
            if ms.get("pendiente"):
                _ir_a(robot, l)
                robot.frames(3)
            e = ms["escolta"]
            j.x, j.y = e["x"], e["y"]
            robot.frames(3)
            assert e["contigo"], f"{m['id']}: no se une. {robot.dicho()}"
            _ir_a(robot, p.lugares[paso["destino"]])
            e["x"], e["y"] = p.pos()
        elif tipo == "sigilo":
            if ms.get("pendiente"):
                _ir_a(robot, l)
                robot.frames(2)
            for g in ms["guardias"]:
                g["x0"] += 60                                          # los vigilantes, lejos
            if j.veh:
                p.salir_vehiculo(forzado=True)
            j.agachado = True
            j.x, j.y = l.x, l.y
        elif tipo == "ruta":
            for ident in paso["puntos"][ms.get("ruta_i", 0):]:
                _ir_a(robot, p.lugares[ident])
                if j.veh:
                    j.veh.vel = 0
                robot.frames(4)
        elif tipo == "vigilar":
            if ms.get("pendiente"):
                _ir_a(robot, l)
                robot.frames(2)
            if j.veh:
                p.salir_vehiculo(forzado=True)
            j.x, j.y = p.mundo.punto_libre(l.x + 8, l.y)
            robot.frames(3)
            assert ms["vigia"]["dentro"], f"{m['id']}: no entra en el puesto"
            ms["vigia"]["t"] = float(paso.get("segundos", 45)) - 0.2        # el tiempo de espera, de golpe
        elif tipo == "carrera":
            if ms.get("pendiente"):
                _ir_a(robot, l)
                robot.frames(2)
            if not j.veh:
                v = p.crear_vehiculo("deportivo", j.x, j.y, 0, None)
                p._subir(v, False, callar=True)
            j.veh.x, j.veh.y = p.mundo.punto_libre(l.x + 5, l.y)
            j.veh.vel = 0
            robot.frames(30 * 4)
            assert ms["carrera"]["fase"] == "corre", f"{m['id']}: la carrera no arranca"
            for ident in paso["puntos"]:
                q = p.lugares[ident]
                j.veh.x, j.veh.y = p.mundo.punto_libre(q.x + 5, q.y)
                j.veh.vel = 0
                robot.frames(3)
        elif tipo == "policia":
            robot.frames(3)
            if ms.get("policia_en") is not None:                 # la policía de este paso tarda en llegar («retraso»): la espera, de golpe
                assert j.estrellas == 0 and p.mision is ms, f"{m['id']}: con la policía de camino, el paso no se cumple solo"
                ms["policia_en"] = p.t
                robot.frames(3)
            assert j.estrellas >= 1
            p.limpiar_busqueda()
        elif tipo == "practica":                                 # los tutoriales que comprueban lo que haces (1.7.1)
            que = paso["que"]
            if que == "zarpar":
                _ir_a(robot, p.lugares["mar_puerto"])            # al mar, a bordo de una lancha
            elif que == "timon":
                for _ in range(1200):
                    robot.frames(1, mantener=(pygame.K_UP, pygame.K_RIGHT))
                    if not p.practica_de("timon"):
                        break
            elif que == "atracar":
                _ir_a(robot, p.lugares["mar_puerto"])
                robot.frames(5)
                robot.tecla(pygame.K_RETURN)
                menu = robot.app.pila[-1]
                assert isinstance(menu, Menu), f"{m['id']}: el muelle no abre su menú"
                menu.i = next(k for k, o in enumerate(menu.opciones) if o.texto.startswith("Atracar"))
                robot.tecla(pygame.K_RETURN)
            elif que == "trabajar":
                robot.tecla(pygame.K_j)
            elif que == "servicio":
                for _ in range(2):                               # recoger y llevar
                    q = p.trabajo["lugar"]
                    j.veh.x, j.veh.y = p.mundo.punto_libre(q.x + 4, q.y)
                    j.veh.vel = 0
                    robot.frames(5)
                    if not p.practica_de("servicio"):
                        break
        elif tipo == "perseguir":
            if ms.get("pendiente"):
                _ir_a(robot, l)
                robot.frames(3)
            vo = ms.get("veh_objetivo")
            assert vo is not None, f"{m['id']}: no hay vehículo objetivo"
            robot.frames(10)
            p.danar_vehiculo(vo, 99999)
            robot.frames(30)
        robot.frames(6)
    assert p.mision is None, f"{m['id']} atascada en el paso {p.mision['paso']}: {robot.dicho()}"
    assert m["id"] in p.completadas, f"{m['id']} no se completó: {robot.dicho()}"


def _cumplir_vida(p, m):
    """El buen camino (1.7.1) pide cosas de la vida del jugador antes de algunas misiones: aquí se le dan, sin jugarlas
    (cómo se ganan jugando lo prueba test_171_honrado.py)."""
    req = m.get("requiere_vida") or {}
    j = p.j
    if req.get("contrato") and not j.contrato:
        assert p.hon_firmar(p.hon_empleos()[0])
    if req.get("turnos"):
        j.stats["turnos_contrato"] = int(req["turnos"])
    if req.get("titulos"):
        for t in p.datos["titulos"][:int(req["titulos"])]:
            j.titulos[t["id"]] = {"s": int(t["sesiones"]), "ok": p.dia}
    if req.get("negocios"):
        l = next(l for l in p.lugares.values() if l.tipo == "negocio" and l.id not in j.propiedades)
        j.propiedades.append(l.id)
    j.ciudadania = max(j.ciudadania, float(req.get("prestigio", 0)))
    assert not p.falta_vida(m), p.falta_vida(m)


def test_todas_las_misiones(robot):
    p = robot.nueva_partida()
    total = sum(1 for m in p.datos["misiones"] if not m.get("adultos"))
    assert total >= 50 and not p.modo_adulto()
    for _ in range(total + 12):
        disp = p.misiones_disponibles()
        if not disp:
            siguiente, faltas, _, _ = p.hon_trama()              # ¿espera el buen camino a que el jugador tenga algo en su vida?
            if siguiente is None or not faltas:
                break
            _cumplir_vida(p, siguiente)
            continue
        _jugar_mision(robot, disp[0])
        assert robot.app.pila[-1] is p or isinstance(robot.app.pila[-1], (Dialogo, Menu))
        robot.saltar_dialogos()
    # Una partida solo recorre una rama de cada decisión: las misiones de las otras ramas no le salen nunca.
    otras_ramas = [m["id"] for m in p.datos["misiones"] if (m.get("si_clave") or m.get("si_cruce")) and not p.cumple_decision(m)]
    # La historia de Marli (1.8.7) empieza con un sueño y lleva escenas propias que esta partida automática no juega: la juega
    # entera, con sus menús, test_227_historia_desaparecidos
    import json as _json
    import os as _os
    from juego import rutas as _rutas
    with open(_os.path.join(_rutas.DATOS, "misiones_marli.json"), encoding="utf-8") as f:
        de_marli = {m["id"] for m in _json.load(f)["misiones"]}
    faltan = [m["id"] for m in p.datos["misiones"] if m["id"] not in p.completadas and not m.get("adultos") and m["id"] not in otras_ramas
              and m["id"] not in de_marli]
    assert not faltan, f"faltan: {faltan}"
    import json
    import os
    from juego import rutas
    with open(os.path.join(rutas.DATA, "mods", "rocaviva.json"), encoding="utf-8") as f:
        de_rocaviva = {m["id"] for m in json.load(f)["misiones"]}
    otras_rv = [i for i in otras_ramas if i in de_rocaviva]
    with open(os.path.join(rutas.DATA, "mods", "new_calder.json"), encoding="utf-8") as f:
        de_new_calder = {m["id"] for m in json.load(f)["misiones"]}
    otras_nc = [i for i in otras_ramas if i in de_new_calder]
    assert len(otras_nc) == 15 and {"nc_bando", "nc_libro"} <= set(p.decisiones)   # New Calder (1.8.3): dos de sus tres ramas, de cinco misiones, y cinco de sus seis finales
    assert len(p.completadas) == total - len(otras_ramas) - len(de_marli) and len(otras_ramas) - len(otras_rv) - len(otras_nc) == 11          # seis de las encrucijadas, dos de los tres finales cruzados, una de las dos ramas del buen camino y dos de los tres finales de La urna (1.8.3)
    assert len(otras_rv) == 14 and {"rv_bando", "rv_carta"} <= set(p.decisiones)     # Rocaviva (1.8.1): dos de sus tres bandos, de cinco misiones, y cuatro de sus cinco finales
    assert set(p.decisiones) >= {"concejal", "cooperativa", "trono", "oc_nombre", "_final"}          # ha pasado por las cuatro encrucijadas
    assert set(p.decisiones) >= {"cartera", "proteccion", "mordida", "_final_honrado"}               # y por el buen camino, hasta uno de sus finales
    assert p.j.dinero > 100000
    assert any(b["modelo"] == "lancha_rapida" for b in p.j.barcos)


def test_fallo_y_reintento(robot):
    p = robot.nueva_partida()
    m = p.misiones_disponibles()[0]
    _ir_a(robot, p.lugares[m["lugar"]])
    p.iniciar_mision(m)
    robot.saltar_dialogos()
    assert p.mision is not None
    p.danar_jugador(9999, None)
    assert isinstance(robot.app.pila[-1], Dialogo)
    robot.tecla(pygame.K_RETURN)
    menu = robot.app.pila[-1]
    assert isinstance(menu, Menu) and "fallida" in menu.titulo
    menu.i = 0
    robot.tecla(pygame.K_RETURN)
    robot.saltar_dialogos()
    assert p.mision is not None and p.mision["def"]["id"] == m["id"]
    assert p.j.salud == p.j.salud_max
