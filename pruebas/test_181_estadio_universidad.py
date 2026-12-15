"""El estadio, la universidad y la biblioteca (1.8.1): el Atlético Bravo con su liga que se juega sola, el partido vivido
desde la grada con su sonido y con quien va contigo, la radio en la casa de apuestas, las apuestas y el final de
temporada con ascenso; la universidad con matrícula, clase, examen, beca, compañeros, fiesta y graduación, y lo que el
grado abre en la vida honrada; la biblioteca con carné, audiolibros que se oyen de verdad, libros que enseñan con efecto
en el juego y préstamos con multa; el servidor, las opciones apagadas, las partidas antiguas, el editor y los sonidos."""
import os

import pygame

from juego import biblioteca as B, catalogo_sonidos, ciudad_viva, estadio as E, menus_estadio as ME, menus_juego, mundo as M, rutas, sintesis, universidad as U
from juego.entidades import Jugador
from juego.menus import Menu

NUEVOS = ("estadio_publico", "estadio_canticos", "silbato_arbitro", "estadio_gol", "estadio_ocasion", "estadio_pitos", "balon_poste", "megafonia_estadio",
          "aula_clase", "tiza_pizarra", "timbre_clase", "examen_aprobado", "examen_suspenso", "graduacion",
          "biblioteca_sala", "pasar_pagina", "sello_biblioteca", "audiolibro")


def _partida(robot, **opciones):
    p = robot.nueva_partida()
    for k, v in dict(dict(sucesos=False, patrullas_calle=False, ambulancias=False, charla_peatones="nada"), **opciones).items():
        p.cfg[k] = v
    p.t_evento = 1e9
    for v in [v for v in p.vehiculos if v is not p.j.veh]:
        p.quitar_vehiculo(v)
    p.personas = []
    p.t_poblar = 1e9
    return p


def _ir(robot, p, ident, hora=None, dia=None):
    l = p.lugares[ident]
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    p.j.x, p.j.y = l.x, l.y
    if dia is not None:
        p.dia = dia
    if hora is not None:
        p.reloj = float(hora)
    robot.frames(1)
    return l


def _entrar(robot, p, l):
    menus_juego.lugar(p, l)
    return robot.app.pila[-1]


def _elegir(robot, empieza):
    m = robot.app.pila[-1]
    assert isinstance(m, Menu), m
    idx = next((k for k, o in enumerate(m.opciones) if o.texto.startswith(empieza)), None)
    assert idx is not None, (empieza, [o.texto for o in m.opciones])
    m.i = idx
    robot.tecla(pygame.K_RETURN)


def _textos(robot):
    return [o.texto for o in robot.app.pila[-1].opciones]


def _hasta_elegir(robot, tope=120):
    """Deja pasar la escena con Intro hasta que pide elegir algo o se acaba."""
    for _ in range(tope):
        cima = robot.app.pila[-1]
        if not isinstance(cima, ciudad_viva.Escena):
            return cima
        robot.tecla(pygame.K_RETURN)
        robot.frames(1)
    return robot.app.pila[-1]


def _hasta_el_final(robot, tope=60):
    """Pasa la escena entera: en cada momento de elegir, la primera opción."""
    for _ in range(tope):
        cima = _hasta_elegir(robot)
        if isinstance(cima, Menu) and any(isinstance(x, ciudad_viva.Escena) for x in robot.app.pila):
            cima.i = 0
            robot.tecla(pygame.K_RETURN)
            robot.frames(1)
            continue
        return cima
    return robot.app.pila[-1]


def _dia_de_partido_en_casa(p):
    for k in range(p.est_jornadas()):
        par = p.est_partido_propio(k)
        if par and par[0] == 0:
            return k, par
    raise AssertionError("sin partidos en casa")


def _dia_de_partido_fuera(p):
    for k in range(p.est_jornadas()):
        par = p.est_partido_propio(k)
        if par and par[1] == 0:
            return k, par
    raise AssertionError("sin partidos fuera")


# ====================================================================== la liga
def test_la_liga_se_juega_sola_y_siempre_igual(robot):
    p = _partida(robot)
    assert E.LIGAS and len(E.LIGAS) == 4 and E.activo(p)
    st = p.est()
    assert st["temporada"] == 1 and st["liga"] == 0 and st["inicio"] == p.dia
    n = p.est_jornadas()
    assert n == 2 * (len(p.est_equipos()) - 1)
    for k in range(n):                                       # el Atlético juega todas las jornadas (diez equipos: nadie descansa)
        assert p.est_partido_propio(k) is not None
    r1 = [p.est_resultado(0, a, b) for a, b in p.est_calendario()[0]]
    r2 = [p.est_resultado(0, a, b) for a, b in p.est_calendario()[0]]
    assert r1 == r2
    assert all(f["pj"] == 0 for f in p.est_clasificacion())
    p.dia = p.est_dia(5) + 1
    tabla = p.est_clasificacion()
    assert all(f["pj"] == 6 for f in tabla) and sum(f["pts"] for f in tabla) > 0
    assert p.est_resumen().startswith("Atlético Bravo, temporada 1 en Regional Preferente: va ")


def test_final_de_temporada_con_ascenso_y_nueva_temporada(robot):
    p = _partida(robot)
    st = p.est()
    st["fuerza"] = 99.0                                       # el equipo de su vida: lo gana todo
    n = p.est_jornadas()
    p.dia = p.est_dia(n - 1) + 1
    tabla = p.est_clasificacion()
    assert p.est_puesto(tabla) <= 2 and p.est_zona(p.est_puesto(tabla)) == "ascenso"
    dicho = p.est_resolver(decir=False)
    st = p.est()
    assert st["temporada"] == 2 and st["liga"] == 1 and st["historial"][-1]["zona"] == "ascenso"
    assert any("sube de categoría" in t for t in dicho) and any("Empieza la temporada 2" in t for t in dicho)
    assert p.j.stats.get("ascensos_atletico") == 1
    assert p.est_dia(0) > p.dia - 1 and all(f["pj"] == 0 for f in p.est_clasificacion())
    assert p.est_liga()["nombre"] == "Tercera Federación"


def test_descenso_y_varias_temporadas_seguidas(robot):
    p = _partida(robot)
    st = p.est()
    st["liga"] = 1
    st["fuerza"] = 5.0
    p.dia = p.est_dia(p.est_jornadas() - 1) + 1
    p.est_resolver(decir=False)
    st = p.est()
    assert st["liga"] == 0 and st["historial"][-1]["zona"] == "descenso"
    p.dia += 400                                             # una partida que vuelve después de mucho: varias temporadas de golpe
    p.est_resolver(decir=False)
    assert p.est()["temporada"] > 3 and len(p.est()["historial"]) == p.est()["temporada"] - 1


def test_la_radio_y_el_periodico_cuentan_la_temporada(robot):
    p = _partida(robot)
    p.dia = p.est_dia(2) + 1
    noticias = p.est_noticias()
    assert any("Atlético Bravo" in t for t in noticias)
    vistas = {p.noticia() for _ in range(200)}
    assert "El Atlético Bravo empata a cero y sigue soñando con el ascenso." not in vistas
    assert any(t in vistas for t in noticias)
    assert p.est_titular().startswith("Deportes: ")
    l = next(x for x in p.lugares.values() if x.tipo == "periodico" and x.mapa == p.mundo.id)
    menus_juego._periodico(p, l)
    assert "Deportes: " in robot.dicho()
    p.cfg["vida_estadio"] = False
    assert p.est_noticias() == []
    assert "El Atlético Bravo empata a cero y sigue soñando con el ascenso." in {p.noticia() for _ in range(200)}


# ====================================================================== el estadio
def test_estadio_sin_partido_tiene_su_menu(robot):
    p = _partida(robot)
    l = _ir(robot, p, "estadio", hora=11 * 60)
    m = _entrar(robot, p, l)
    assert isinstance(m, Menu) and m.titulo.startswith("Estadio Municipal")
    t = _textos(robot)
    assert t[0].startswith("Atlético Bravo, temporada 1")
    assert "La clasificación" in t and any(x.startswith("Los partidos del Atlético") for x in t) and "Apostar al próximo partido del Atlético" in t
    assert p.interior is not None and p.interior.nombre.startswith("estadio_publico")
    _elegir(robot, "La clasificación")
    assert robot.app.pila[-1].titulo.startswith("Clasificación de Regional Preferente")
    assert len(robot.app.pila[-1].opciones) >= 10


def test_ver_un_partido_en_casa_con_tu_amigo(robot):
    p = _partida(robot)
    k, (a, b) = _dia_de_partido_en_casa(p)
    p.j.conocidos.append({"nombre": "Germán", "genero": "h", "edad": 30, "oficio": "pescador", "caracter": "amistoso", "mapa": p.mundo.id, "dia": 1, "ultimo": 0, "amistad": 40})
    l = _ir(robot, p, "estadio", hora=p.est_minuto() - 30, dia=p.est_dia(k))
    m = _entrar(robot, p, l)
    assert m.opciones[0].texto.startswith("Comprar entrada y ver el partido: Atlético Bravo contra ")
    dinero = p.j.dinero = 500
    E.AJ.n["viene_pct"] = 100
    try:
        _elegir(robot, "Comprar entrada")
        assert robot.app.pila[-1].titulo.startswith("Taquilla: ")
        _elegir(robot, "Llamar a Germán")
    finally:
        E.AJ.n["viene_pct"] = E.AJ._n["viene_pct"]
    assert p.j.dinero == dinero - 2 * p.est_liga()["precio"]
    assert isinstance(robot.app.pila[-1], ciudad_viva.Escena) and abs(p.reloj - p.est_minuto()) < 1
    robot.tecla(pygame.K_TAB)
    assert "Partido en el Estadio Municipal" in robot.dicho()
    robot.tecla(pygame.K_F1)
    assert "Intro" in robot.dicho() and "Escape" in robot.dicho()
    fin = _hasta_el_final(robot)
    assert not isinstance(fin, ciudad_viva.Escena)
    assert p.j.stats.get("partidos_vistos") == 1 and f"1:{k}" in p.est()["vistos"] and p.est()["apoyo"] == 1.0
    assert p.est_jugada(k)
    assert next(c for c in p.j.conocidos if c["nombre"] == "Germán")["amistad"] == 40 + E.AJ.entero("amistad_partido")
    assert "Con este resultado, el Atlético Bravo va" in robot.dicho()
    m = _entrar(robot, p, l)                                 # ya no se puede volver a ver
    assert not any(t.startswith("Comprar entrada") for t in _textos(robot))


def test_salir_del_partido_antes_y_con_la_pareja(robot):
    p = _partida(robot)
    k, (a, b) = _dia_de_partido_en_casa(p)
    pers = next(iter(p.dato_adulto("personas")), None)
    assert pers is not None
    p.j.pareja = pers["id"]
    p.relacion(pers["id"])["estado"] = "pareja"
    l = _ir(robot, p, "estadio", hora=p.est_minuto(), dia=p.est_dia(k))
    _entrar(robot, p, l)
    p.j.dinero = 500
    _elegir(robot, "Comprar entrada")
    _elegir(robot, "Con tu pareja")
    assert isinstance(robot.app.pila[-1], ciudad_viva.Escena)
    robot.frames(2)
    robot.tecla(pygame.K_ESCAPE)
    while not isinstance(robot.app.pila[-1], ciudad_viva.Escena) and any(isinstance(x, ciudad_viva.Escena) for x in robot.app.pila):
        robot.tecla(pygame.K_ESCAPE)
    if isinstance(robot.app.pila[-1], ciudad_viva.Escena):
        robot.tecla(pygame.K_ESCAPE)
    assert not any(isinstance(x, ciudad_viva.Escena) for x in robot.app.pila)
    assert p.j.stats.get("partidos_vistos", 0) == 0


def test_el_partido_de_fuera_por_la_radio_y_las_apuestas(robot):
    p = _partida(robot)
    k, (a, b) = _dia_de_partido_fuera(p)
    l = _ir(robot, p, "hipodromo", hora=p.est_minuto() - 10, dia=p.est_dia(k))
    p.j.dinero = 1000
    assert p.est_apostar(k, a, b, "2", 20)
    assert p.j.dinero == 980 and len(p.est()["apuestas"]) == 1
    cuotas = p.est_cuotas(k, a, b)
    assert all(c >= 1.1 for c in cuotas.values())
    _entrar(robot, p, l)
    _elegir(robot, "Apostar a las carreras de caballos") if robot.app.pila[-1].opciones[0].texto.startswith("Apostar a las carreras de caballos") else None
    t = _textos(robot)
    assert any(x.startswith("Oír por la radio el partido del Atlético") for x in t), t
    _elegir(robot, "Oír por la radio")
    assert isinstance(robot.app.pila[-1], ciudad_viva.Escena) and "radio" in robot.app.pila[-1].titulo
    _hasta_el_final(robot)
    assert p.j.stats.get("partidos_radio") == 1 and not p.est()["apuestas"]
    ga, gb = p.est_resultado(k, a, b)
    assert (p.j.dinero > 980) == (gb > ga)


def test_no_se_apuesta_con_el_partido_empezado(robot):
    p = _partida(robot)
    k, (a, b) = _dia_de_partido_en_casa(p)
    p.dia = p.est_dia(k)
    p.reloj = p.est_minuto() + 5
    p.j.dinero = 100
    assert not p.est_apostar(k, a, b, "1", 20) and p.j.dinero == 100


def test_el_publico_se_oye_desde_la_calle(robot):
    p = _partida(robot)
    k, (a, b) = _dia_de_partido_en_casa(p)
    l = _ir(robot, p, "estadio", hora=p.est_minuto() + 20, dia=p.est_dia(k))
    p.j.x, p.j.y = l.x + 40, l.y
    p._t_est = 0
    p.actualizar_estadio(0.1)
    assert p._est_publico is not None and "público" in robot.dicho()
    p.reloj = p.est_minuto() + 200
    p._t_est = 0
    p.actualizar_estadio(0.1)
    assert p._est_publico is None


# ====================================================================== la universidad
def _uni(robot, p, hora=10 * 60, dia=2):
    return _ir(robot, p, "sl_universidad", hora=hora, dia=dia)


def test_matricula_clase_y_compañeros(robot):
    p = _partida(robot)
    p.j.ciudadania = 30
    l = _uni(robot, p)
    m = _entrar(robot, p, l)
    assert isinstance(m, Menu) and p.interior.nombre.startswith("aula_clase")
    assert any(t.startswith("Grado en Enfermería") for t in _textos(robot))
    _elegir(robot, "Grado en Enfermería")
    _elegir(robot, "Matricularte")
    assert p.uni()["carrera"] == "grado_enfermeria"
    p.j.dinero = 1000
    _elegir(robot, "Pagar la matrícula de Anatomía")
    assert p.j.dinero == 1000 - U.carrera("grado_enfermeria")["precio"]
    _elegir(robot, "Ir a clase de Anatomía")
    assert isinstance(robot.app.pila[-1], ciudad_viva.Escena)
    menu = _hasta_elegir(robot)
    assert "¿Qué haces?" in menu.titulo
    _elegir(robot, "Charlar bajito")
    _hasta_el_final(robot)
    pr = p.uni_prog("grado_enfermeria")
    assert pr["clases"] == 1 and pr["prep"] == U.AJ("prep_charlar")
    assert any(c["amistad"] == U.AJ.entero("amistad_charla") for c in p.uni_companeros(U.carrera("grado_enfermeria")))
    assert p.uni_motivo_clase(U.carrera("grado_enfermeria")) == "Hoy ya has ido a clase. Una al día."
    p.dia = 6                                                 # sábado
    assert "fin de semana" in p.uni_motivo_clase(U.carrera("grado_enfermeria"))


def test_compañero_que_te_da_su_numero(robot):
    p = _partida(robot)
    c = U.carrera("grado_derecho")
    comp = p.uni_companeros(c)[0]
    comp["amistad"] = U.AJ.entero("amistad_numero") - 1
    t = p.uni_charlar(c, comp)
    assert "te da su número" in t and comp["numero"]
    assert any(k["nombre"] == comp["nombre"] and k["oficio"] == "estudiante" for k in p.j.conocidos)


def test_examen_aprobado_suspenso_beca_y_graduacion(robot):
    p = _partida(robot)
    c = U.carrera("grado_turismo")
    p.uni_matricular(c)
    p.j.dinero = 5000
    pr = p.uni_prog(c["id"])
    assert p.uni_motivo_examen(c).startswith("Antes hay que pagar")
    p.uni_pagar(c)
    assert p.uni_motivo_examen(c).startswith("Para presentarte al examen hay que ir a")
    pr["clases"] = c["clases"]
    assert p.uni_motivo_examen(c) == ""
    assert p.uni_nota(c, 0, 3) == 0 and p.uni_nota(c, 3, 3) == 7.0
    pr["prep"] = 100
    assert p.uni_nota(c, 3, 3) == 10.0 and p.uni_nota(c, 0, 3) == 3.0
    t = p.uni_corregir(c, 2.0)
    assert "Suspenso" in t and pr["suspenso"] == p.dia and pr["prep"] == 50
    assert p.uni_motivo_examen(c).startswith("Has suspendido hace poco")
    p.dia += U.AJ.entero("recuperar_dias")
    l = _uni(robot, p, hora=10 * 60, dia=p.dia)
    _entrar(robot, p, l)
    _elegir(robot, "Presentarte al examen")
    for _ in range(10):                                      # contesta bien cada pregunta
        cima = _hasta_elegir(robot)
        if not isinstance(cima, Menu) or not cima.titulo.startswith("Pregunta"):
            break
        q = next(x for x in c["preguntas"] if x["pregunta"] in cima.titulo)
        cima.i = next(k for k, o in enumerate(cima.opciones) if o.texto == q["opciones"][q["correcta"]])
        robot.tecla(pygame.K_RETURN)
        robot.frames(1)
    assert pr["asig"] == 1 and pr["notas"] == [10.0] and "Aprobado" in robot.dicho()
    assert p.uni_beca_ok(c) and p.uni_pedir_beca(c) and pr["beca"]
    dinero = p.j.dinero
    p.uni_pagar(c)
    assert p.j.dinero == dinero and pr["pagada"] == 1
    pr["asig"] = len(c["asignaturas"])
    assert p.uni_acabada(c)
    _entrar(robot, p, l)
    _elegir(robot, "La ceremonia de graduación")
    _hasta_el_final(robot)
    assert "grado_turismo" in p.uni()["graduados"] and p.j.titulos["grado_turismo"]["ok"] == p.dia and p.uni()["carrera"] == ""
    assert "¡Te has graduado!" in robot.dicho() and p.j.stats.get("grados") == 1


def test_el_grado_abre_mejores_trabajos_y_ascensos(robot):
    p = _partida(robot)
    assert "hosteleria" not in p.hon_titulos()
    p.uni()["graduados"].append("grado_turismo")
    p.j.titulos["grado_turismo"] = {"s": 4, "ok": p.dia, "universidad": True}
    tit = p.hon_titulos()
    assert "grado_turismo" in tit and "hosteleria" in tit and "comercio" in tit
    assert p.hon_titulo_nombre("grado_turismo") == "Grado en Turismo"
    hos = p.hon_empleo("hosteleria")
    assert U.plus_nomina(p, hos) == U.AJ("plus_nomina") and U.atajo_ascenso(p, hos) == 1 and U.plus_nomina(p, p.hon_empleo("industria")) == 0
    assert U.jornadas_titulado(p) == [("titulado_grado_turismo", "Jornada de guía turístico por la costa", 150)]
    assert U.cuenta_turno(p, hos, "jornada:titulado_grado_turismo") and not U.cuenta_turno(p, p.hon_empleo("industria"), "jornada:titulado_grado_turismo")
    l = next(x for x in p.lugares.values() if x.tipo == "empleo")
    _ir(robot, p, l.id, hora=11 * 60)
    _entrar(robot, p, l)
    assert any(t.startswith("Jornada de guía turístico por la costa") for t in _textos(robot))
    antes = p.hon_abogado_precio({"g": 2})
    p.uni()["graduados"].append("grado_derecho")
    assert p.hon_abogado_precio({"g": 2}) < antes
    p.cfg["vida_universidad"] = False                        # con la opción apagada, el grado no cuenta
    assert "grado_turismo" not in p.hon_titulos() and "hosteleria" not in p.hon_titulos() and U.jornadas_titulado(p) == []


def test_fiesta_de_la_facultad(robot):
    p = _partida(robot)
    c = U.carrera("grado_ingenieria")
    p.uni_matricular(c)
    l = _uni(robot, p, hora=22 * 60, dia=5)                    # viernes por la noche
    _entrar(robot, p, l)
    _elegir(robot, "Ir a la fiesta de la facultad")
    menu = _hasta_elegir(robot)
    _elegir(robot, "Charlar con tus compañeros")
    _hasta_el_final(robot)
    assert p.j.stats.get("fiestas_universidad") == 1
    assert all(x["amistad"] >= U.AJ.entero("amistad_fiesta") for x in p.uni_companeros(c))


def test_universidad_cerrada_y_en_el_servidor(robot):
    p = _partida(robot)
    l = _uni(robot, p, hora=23 * 60, dia=2)
    _entrar(robot, p, l)
    assert "cerrada" in robot.dicho()
    p.en_servidor = True
    try:
        assert p.uni_motivo().startswith("En un servidor en línea no hay matrícula")
        assert not p.uni_matricular(U.carrera("grado_derecho"))
    finally:
        p.en_servidor = False


# ====================================================================== la biblioteca
def _biblio(robot, p, hora=11 * 60, dia=2):
    return _ir(robot, p, "biblioteca", hora=hora, dia=dia)


def test_carne_audiolibro_y_animo(robot):
    p = _partida(robot)
    l = _biblio(robot, p)
    m = _entrar(robot, p, l)
    assert isinstance(m, Menu) and p.interior.nombre.startswith("biblioteca_sala")
    _elegir(robot, "Sacar el carné")
    assert p.bib()["carne"] and "Tu carné, el número" in robot.dicho()
    _elegir(robot, "La sala de audiolibros")
    _elegir(robot, "La farera de Punta Gris")
    p.j.animo = 50
    _elegir(robot, "Escuchar el capítulo 1 de 3")
    e = robot.app.pila[-1]
    assert isinstance(e, ciudad_viva.Escena) and e.titulo == "Audiolibro: La farera de Punta Gris"
    robot.tecla(pygame.K_RETURN)
    robot.frames(1)
    robot.tecla(pygame.K_RETURN)
    robot.frames(1)
    assert "Rosario llevaba treinta años" in robot.dicho()
    _hasta_el_final(robot)
    assert p.bib()["progreso"]["farera"] == 1 and p.j.animo == 50 + B.AJ("capitulo_animo")
    assert p.j.stats.get("capitulos_escuchados") == 1


def test_libro_para_aprender_con_efecto_real(robot):
    p = _partida(robot)
    lib = B.libro("mecanica")
    p.j.dinero = 1000
    assert B.factor_taller(p) == 1.0 and B.extra_botiquin(p) == 0 and B.plus_idiomas(p) == 0
    t = p.bib_terminar_capitulo(lib)
    assert "mecánica: 12 de 100" in t and B.factor_taller(p) < 1.0
    p.bib_terminar_capitulo(B.libro("auxilios"))
    assert B.extra_botiquin(p) > 0
    p.j.salud = 10
    p.j.objetos["botiquin"] = 1
    p.usar_botiquin()
    assert p.j.salud == 10 + 50 + B.extra_botiquin(p)
    antes = p.mult_trabajo("jornada")
    p.bib_terminar_capitulo(B.libro("ingles"))
    assert p.mult_trabajo("jornada") > antes
    coc = p.j.cocina_practica
    p.bib_terminar_capitulo(B.libro("cocina"))
    assert p.j.cocina_practica == coc + B.libro("cocina")["puntos"]
    hab = p.j.hab.get("pesca", 0)
    p.bib_terminar_capitulo(B.libro("pesca_costa"))
    assert p.j.hab.get("pesca", 0) > hab
    assert p.bib_motivo_leer(lib).startswith("Hoy ya has estudiado")       # dos lecciones al día como mucho
    p.cfg["vida_biblioteca"] = False
    assert B.factor_taller(p) == 1.0 and B.extra_botiquin(p) == 0


def test_repasar_un_libro_terminado_enseña_la_mitad(robot):
    p = _partida(robot)
    lib = B.libro("ingles")
    for _ in range(len(lib["capitulos"])):
        p.bib()["hoy"].pop("lecciones", None)
        p.bib_terminar_capitulo(lib)
    assert p.bib()["leidos"]["ingles"] == 1 and p.bib()["progreso"]["ingles"] == 0
    antes = p.bib()["saber"]["idiomas"]
    p.bib()["hoy"].pop("lecciones", None)
    p.bib_terminar_capitulo(lib)
    assert p.bib()["saber"]["idiomas"] == antes + lib["puntos"] * B.AJ("repaso_pct") / 100.0


def test_prestamo_plazo_aviso_y_multa(robot):
    p = _partida(robot)
    lib = B.libro("relampago")
    assert p.bib_motivo_prestamo(lib).startswith("Para llevarte libros hace falta el carné")
    p.bib_sacar_carne()
    assert p.bib_prestar(lib)
    x = p.bib_prestado("relampago")
    assert x["hasta"] == p.dia + B.AJ.entero("prestamo_dias")
    l = _biblio(robot, p)
    menu_movil = [o for o in ciudad_viva.opciones_movil(p, menus_juego.Opcion) if o.texto.startswith("Biblioteca.")]
    assert menu_movil and "Tienes 1 en préstamo" in menu_movil[0].texto
    p.dia = x["hasta"] - 1
    p.dia_biblioteca()
    assert "Mañana vence el préstamo de La última carrera de Relámpago" in robot.dicho()
    p.dia = x["hasta"] + 5
    p.j.dinero = 2
    l = _biblio(robot, p, dia=p.dia + 0)
    if __import__("juego.encuentros", fromlist=["x"]).dia_semana(p) == 6:
        p.dia += 1
        x["hasta"] += 1
    p.bib_devolver("relampago")
    assert p.bib()["multa"] == 5 * B.AJ("multa_dia") and not p.bib()["prestados"]
    assert p.bib_motivo_prestamo(lib).startswith("Tienes una multa sin pagar")
    p.j.dinero = 100
    assert p.bib_pagar_multa() and p.bib()["multa"] == 0 and p.j.dinero == 95


def test_audiolibro_desde_el_movil_y_estudiar_para_la_universidad(robot):
    p = _partida(robot)
    p.bib_sacar_carne()
    p.bib_prestar(B.libro("reloj"))
    B.menu_movil(p)
    _elegir(robot, "El reloj de la plaza")
    _elegir(robot, "Escuchar el capítulo 1")
    _hasta_el_final(robot)
    assert p.bib()["progreso"]["reloj"] == 1
    c = U.carrera("grado_empresa")
    p.uni_matricular(c)
    l = _biblio(robot, p)
    _entrar(robot, p, l)
    _elegir(robot, "Estudiar Contabilidad para la universidad")
    assert p.uni_prog(c["id"])["prep"] == U.AJ("prep_estudio")
    assert not p.uni_estudiar()                              # una vez al día


def test_biblioteca_en_el_servidor_y_cerrada(robot):
    p = _partida(robot)
    l = _biblio(robot, p, hora=22 * 60)
    _entrar(robot, p, l)
    assert "cerrada" in robot.dicho()
    p.en_servidor = True
    try:
        assert not p.bib_sacar_carne() and not p.bib()["carne"]
        assert p.bib_motivo_prestamo(B.libro("farera")).startswith("En un servidor en línea")
    finally:
        p.en_servidor = False


# ====================================================================== opciones, partidas antiguas, datos y sonidos
def test_con_las_opciones_apagadas_son_monumentos(robot):
    p = _partida(robot, vida_estadio=False, vida_universidad=False, vida_biblioteca=False)
    for ident in ("estadio", "biblioteca", "sl_universidad"):
        l = p.lugares[ident]
        assert not ciudad_viva.es_suyo(p, l) and not p.es_ciudad_activa(l)
    l = _ir(robot, p, "estadio", hora=11 * 60)
    _entrar(robot, p, l)
    assert robot.app.pila[-1] is p and "Atlético Bravo, eterno aspirante" in robot.dicho()
    assert ciudad_viva.opciones_movil(p, menus_juego.Opcion) == []


def test_partida_antigua_sin_nada_carga_y_empieza_su_temporada(robot):
    import json
    from juego.partida import Partida
    p = _partida(robot)
    p.dia = 50
    d = json.loads(json.dumps(p.a_dict()))
    for k in ("estadio", "universidad", "biblioteca"):
        d["jugador"].pop(k, None)
    q = Partida(robot.app, d)
    assert q.j.estadio == {} and q.j.universidad == {} and q.j.biblioteca == {}
    assert q.est()["inicio"] == 50 and q.est()["temporada"] == 1 and q.est_proximo()[0] == 0
    assert q.uni()["carrera"] == "" and q.bib()["carne"] == "" and "grado_turismo" not in q.hon_titulos()
    j = Jugador()
    assert j.estadio == {} and j.universidad == {} and j.biblioteca == {}


def test_todo_se_guarda_y_vuelve(robot):
    import json
    from juego.partida import Partida
    p = _partida(robot)
    p.j.dinero = 1000
    p.j.ciudadania = 50
    p.bib_sacar_carne()
    p.bib_prestar(B.libro("cartas"))
    p.uni_matricular(U.carrera("grado_derecho"))
    k, (a, b) = _dia_de_partido_en_casa(p)
    p.est_apostar(k, a, b, "1", 20)
    q = Partida(robot.app, json.loads(json.dumps(p.a_dict())))
    assert q.bib_prestado("cartas") and q.bib()["carne"] == p.bib()["carne"]
    assert q.uni()["carrera"] == "grado_derecho" and len(q.est()["apuestas"]) == 1


def test_los_datos_traen_todo_y_el_editor_lo_edita(robot):
    d = M.cargar_datos()
    for clave in M.SECCIONES_ESTADIO:
        assert d[clave], clave
    assert len(d["ligas"]) == 4 and len(d["carreras_universidad"]) == 6 and len([x for x in d["libros_biblioteca"] if x["tipo"] == "audiolibro"]) == 4
    for c in d["carreras_universidad"]:
        assert len(c["preguntas"]) >= U.AJ.entero("preguntas_examen") and all(0 <= q["correcta"] < len(q["opciones"]) for q in c["preguntas"])
    from editor import esquema
    claves = [s[0] for s in esquema.SECCIONES]
    for clave, tipo in (("vida_estadio", "ajuste_estadio"), ("ligas", "liga"), ("vida_universidad", "ajuste_universidad"),
                        ("carreras_universidad", "carrera_universidad"), ("vida_biblioteca", "ajuste_biblioteca"), ("libros_biblioteca", "libro_biblioteca")):
        assert clave in claves and tipo in esquema.ESQUEMAS, clave
    for tipo, aj in (("ajuste_estadio", E.AJ), ("ajuste_universidad", U.AJ), ("ajuste_biblioteca", B.AJ)):
        campos = {cp["k"] for cp in esquema.ESQUEMAS[tipo]["campos"]}
        assert set(aj._n) <= campos and set(aj._l) <= campos, set(aj._n) | set(aj._l) - campos


def test_un_mod_suma_una_liga_y_un_libro(robot):
    d = M.cargar_datos()
    import json
    assert set(M.SECCIONES_ESTADIO) <= set(d)
    E.configurar({"ligas": d["ligas"] + [{"id": "quinta", "nombre": "Segunda División", "nivel": 5, "equipos": [{"nombre": "Real Prueba", "fuerza": 90}]}]})
    try:
        assert E.LIGAS[-1]["nombre"] == "Segunda División"
    finally:
        E.configurar(d)
    B.configurar({"libros_biblioteca": [{"id": "x", "titulo": "Prueba", "capitulos": [{"titulo": "Uno", "partes": ["Hola."]}]}]})
    try:
        assert B.libro("x")["tipo"] == "audiolibro"
    finally:
        B.configurar(d)
    assert json.loads(json.dumps(d["ligas"]))


def test_los_sonidos_nuevos_estan_en_todos_los_packs_y_en_genny(robot):
    S = sintesis.generar()
    for n in NUEVOS:
        assert n in S, n
    grupos = {s for lista in catalogo_sonidos.SONIDOS.values() for s, _, _ in lista}
    for n in NUEVOS:
        assert n in grupos, n
    genny = os.path.join(rutas.base(), "componentes_extra", "sonidos_genny", "pack")
    for n in NUEVOS:
        for pack in ("por_defecto", "realista", "alternativo", "retro", "envolvente"):
            assert os.path.exists(os.path.join(rutas.PACKS, pack, n + ".flac")), (pack, n)
        assert os.path.exists(os.path.join(genny, n + ".flac")), n
    assert sintesis.es_bucle("estadio_publico") and sintesis.es_bucle("aula_clase") and sintesis.es_bucle("biblioteca_sala")
    assert sintesis.VERSION_CACHE >= 35


def test_menus_del_movil_calendario_apuestas_e_historial(robot):
    p = _partida(robot)
    p.j.dinero = 500
    textos = [o.texto for o in ciudad_viva.opciones_movil(p, menus_juego.Opcion)]
    assert any(t.startswith("El Atlético Bravo. Atlético Bravo, temporada 1") for t in textos)
    ME.menu_movil(p)
    assert robot.app.pila[-1].titulo == "El Atlético Bravo"
    ME.menu_calendario(p)
    t = _textos(robot)
    assert t[0].startswith("Jornada 1, ") and ("en casa" in t[0] or "fuera" in t[0])
    p.dia = p.est_dia(3) + 1
    ME.menu_calendario(p)
    assert _textos(robot)[0].startswith("Jornada 1: ")
    ME.menu_apostar(p)
    m = robot.app.pila[-1]
    assert m.titulo.startswith("Apuesta: ") and m.opciones[0].texto.startswith("A qué apuestas: gana el ")
    m.i = 0
    robot.tecla(pygame.K_RIGHT)
    assert "empate" in m.opciones[0].texto
    m.i = 2
    robot.tecla(pygame.K_RETURN)
    assert len(p.est()["apuestas"]) == 1 and "Apuesta hecha" in robot.dicho()
    ME.menu_mis_apuestas(p)
    assert "a que empate" in _textos(robot)[0]
    p.est()["historial"].append({"temporada": 0, "liga": "preferente", "puesto": 3, "zona": ""})
    ME.menu_historial(p)
    assert _textos(robot)[0].startswith("Temporada 0, en Regional Preferente: acabó 3.º")
    p.uni_matricular(U.carrera("grado_turismo"))
    U.menu_movil(p)
    assert robot.app.pila[-1].titulo == "Tus estudios en la universidad"


def test_esperar_a_que_abra_la_taquilla(robot):
    p = _partida(robot)
    k, (a, b) = _dia_de_partido_en_casa(p)
    l = _ir(robot, p, "estadio", hora=p.est_minuto() - E.AJ("abre_antes") - 60, dia=p.est_dia(k))
    _entrar(robot, p, l)
    _elegir(robot, "Hoy hay partido")
    assert abs(p.reloj - (p.est_minuto() - E.AJ("abre_antes"))) < 1
    assert any(t.startswith("Comprar entrada") for t in _textos(robot))


def test_el_grado_paga_mas_en_la_evaluacion(robot):
    p = _partida(robot)
    p.j.ciudadania = 60
    c = p.hon_empleo("hosteleria")
    assert p.hon_firmar(c)
    p.uni()["graduados"].append("grado_turismo")
    ct = p.j.contrato
    ct["turnos"] = 10
    ct["calidad"] = [100.0] * 10
    ct["fin"] = p.dia
    antes = p.j.dinero + p.j.banco
    p._hon_dia_contrato()
    base = int(c["puestos"][0]["sueldo"])
    assert p.j.dinero + p.j.banco - antes >= int(base * (1 + U.AJ("plus_nomina") / 100.0))
