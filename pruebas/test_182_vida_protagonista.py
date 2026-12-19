"""La vida del protagonista (issue 60, 1.8.2): la peluquería, la barbería y los tatuajes (con su zona, su dolor y el láser),
el pelo y la barba que crecen, lo que comentan la gente, tu pareja, tu banda y la entrevista de trabajo; el cuerpo que
cambia (peso, forma, velocidad y golpes); la tele por canales (informativo con lo que has hecho, concurso, fútbol y
películas) y la consola con sus dos juegos; la red social y la aplicación de citas; los varios protagonistas (crear,
cambiar, cruzarse y trabajar juntos); las opciones apagadas, las partidas antiguas, el servidor, el editor y los sonidos."""
import json
import os

import pygame

from juego import catalogo_sonidos, menus_juego, menus_vida_prot as MV, mundo as M, rutas, sintesis, sistemas, vida_protagonista as V
from juego.ciudad_viva import Escena
from juego.entidades import Jugador
from juego.menus import Menu
from pruebas.cuentas import SONIDOS

NUEVOS = ("tijeras_pelo", "maquinilla_pelo", "aguja_tatuaje", "laser_tatuaje", "tele_encender", "tele_noticias", "tele_concurso", "concurso_acierto",
          "concurso_fallo", "tele_pelicula", "consola_encender", "consola_nota", "consola_choque", "consola_victoria", "red_notificacion", "red_publicar",
          "citas_match", "citas_deslizar", "bascula", "cambio_protagonista")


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


def _ir(robot, p, ident):
    l = p.lugares[ident]
    if p.mundo.id != l.mapa:
        p.cambiar_mapa(l.mapa, l.x, l.y)
    p.j.x, p.j.y = l.x, l.y
    robot.frames(1)
    return l


def _elegir(robot, empieza):
    m = robot.app.pila[-1]
    assert isinstance(m, Menu), m
    m.i = next(k for k, o in enumerate(m.opciones) if o.texto.startswith(empieza))
    robot.tecla(pygame.K_RETURN)


def _textos(robot):
    return [o.texto for o in robot.app.pila[-1].opciones]


def _vivir(robot, elige=None, tope=120):
    """Deja pasar una escena con Intro. Cuando pide elegir, elige la opción que empieza por `elige` (o la última)."""
    for _ in range(tope):
        cima = robot.app.pila[-1]
        if isinstance(cima, Escena):
            robot.tecla(pygame.K_RETURN)
            robot.frames(1)
            continue
        if isinstance(cima, Menu) and any(isinstance(x, Escena) for x in robot.app.pila):
            k = next((i for i, o in enumerate(cima.opciones) if elige and o.texto.startswith(elige)), len(cima.opciones) - 1)
            cima.i = k
            robot.tecla(pygame.K_RETURN)
            robot.frames(1)
            continue
        return cima
    return robot.app.pila[-1]


def _cerrar_menus(robot):
    while robot.app.pila[-1] is not robot.p:
        robot.app.cerrar(robot.app.pila[-1])


# ====================================================================== los datos
def test_los_datos_estan_y_los_estudios_van_en_lugares_que_ya_existen(robot):
    p = _partida(robot)
    assert len(V.PEINADOS) >= 6 and len(V.BARBAS) >= 4 and len(V.TATUAJES) >= 6 and len(V.ZONAS) >= 6
    assert {c["tipo"] for c in V.CANALES} == set(V.TIPOS_CANAL) and len(V.PREGUNTAS) >= 10 and len(V.JUEGOS) == 2
    assert V.SUCESOS and V.PUBLICACIONES and len(V.PERFILES) >= 10 and V.TRABAJOS and V.PROGRAMAS
    servicios = set()
    for e in V.ESTUDIOS:
        assert e["lugar"] in p.lugares, e["id"]                   # ni un lugar nuevo: la huella del servidor no cambia
        servicios |= set(e["servicios"])
    assert servicios == set(V.TIPOS_SERVICIO)
    assert p.cfg["aspecto_personal"] and not p.cfg["cuerpo_cambia"] and p.cfg["red_social_movil"] and p.cfg["varios_protagonistas"]


# ====================================================================== la peluquería
def test_cortarse_el_pelo_en_la_tienda_de_ropa_lo_nota_la_gente_y_crece(robot):
    p = _partida(robot)
    p.j.dinero = 500
    l = _ir(robot, p, "ropa_pb")
    menus_juego.lugar(p, l)
    assert any(t.startswith("La peluquería de Modas Carmela: cortarte el pelo") for t in _textos(robot))
    _elegir(robot, "La peluquería de Modas Carmela")
    _elegir(robot, "Cortarte el pelo")
    assert any(t.startswith("Rapado al cero: 12 euros") for t in _textos(robot))
    _elegir(robot, "Rapado al cero")
    assert isinstance(robot.app.pila[-1], Escena)
    _vivir(robot)
    assert p.vp()["pelo"] == "rapado" and p.j.dinero == 488 and p.vp_pelo_fase() == 0
    assert "rapado al cero" in p.vp_aspecto_txt() and "Listo: rapado al cero" in robot.dicho()
    assert p.vp_novedad("calle")["dicho"] == "ese rapado"
    assert p.vp_impresion("calle")[0] == 1 and p.vp_impresion("entrevista")[0] == -1
    # el pelo crece
    p.dia += 11
    assert p.vp_pelo_fase() == 1 and "pide un repaso" in p.vp_aspecto_txt()
    p.dia += 10
    p.dia_vida_prot()
    assert p.vp_pelo_fase() == 2 and "Te ha crecido el pelo" in robot.dicho()
    assert p.vp_impresion("entrevista")[0] == -3                 # rapado, sin arreglar y la barba descuidada de tres semanas
    p.vp_afeitarse()
    assert p.vp_impresion("entrevista")[0] == -1                 # afeitado a navaja suma uno


def test_la_barba_se_afeita_en_casa_y_crece_descuidada(robot):
    p = _partida(robot)
    assert p.vp_puede_barba()
    p.vp()["barba_dia"] = p.dia - 30
    assert p.vp_barba_fase() == 2 and "barba descuidada" in p.vp_aspecto_txt()
    casa = p.lugares["casa_abuela"]
    interior = sistemas.Interior(p, casa, {"descansar": lambda: None, "garaje": lambda: None})
    robot.app.abrir(interior)
    interior.i = next(k for k, h in enumerate(interior.habitaciones) if h[2] == "bano")
    robot.tecla(pygame.K_RETURN)
    assert robot.app.pila[-1].titulo == "El baño"
    _elegir(robot, "Afeitarte")
    assert p.vp_barba_fase() == 0 and "recién afeitad" in p.vp_aspecto_txt()
    _elegir(robot, "Mirarte al espejo")
    assert "Llevas puesto" in robot.dicho()
    _elegir(robot, "Ducharte")
    assert robot.app.pila[-1] is interior and "Sales como nuev" in robot.dicho()
    robot.app.cerrar(interior)
    # una protagonista no tiene barba
    p.j.genero = "m"
    assert not p.vp_puede_barba() and p.vp_barba_fase() == 0 and "barba" not in p.vp_aspecto_txt()


# ====================================================================== los tatuajes
def test_un_tatuaje_duele_se_puede_dejar_a_medias_y_se_quita_con_laser(robot):
    p = _partida(robot)
    p.j.dinero = 2000
    p.j.animo = 60.0
    l = _ir(robot, p, "tienda_playa")
    menus_juego.lugar(p, l)
    _elegir(robot, "Tinta de Mar, en el Bazar Las Olas: hacerte un tatuaje")
    _elegir(robot, "Una calavera")
    assert any(t.startswith("La cara: ") and "duele mucho" in t for t in _textos(robot))
    _elegir(robot, "El antebrazo")
    _vivir(robot, elige="Dejarlo a medias")
    tats = p.vp_tatuajes()
    assert len(tats) == 1 and tats[0][2]["medias"] and "a medio hacer" in p.vp_aspecto_txt()
    assert p.j.dinero == 2000 - 120 + 60                         # te devuelven la mitad
    assert p.vp_impresion("calle")[0] == 1                       # la calavera suma dos, a medias resta uno
    # se termina otro día por la mitad
    _cerrar_menus(robot)
    menus_juego.lugar(p, l)
    _elegir(robot, "Tinta de Mar, en el Bazar Las Olas: hacerte un tatuaje")
    _elegir(robot, "Una calavera")
    assert any("para terminar el que tienes a medias" in t for t in _textos(robot))
    _elegir(robot, "El antebrazo")
    animo = p.j.animo
    _vivir(robot, elige="Aguantar")
    assert not p.vp_tatuajes()[0][2]["medias"] and len(p.vp_tatuajes()) == 1 and p.j.dinero == 2000 - 120 + 60 - 60
    assert p.j.animo != animo and p.j.stats["tatuajes"] == 1
    # el láser lo quita
    _cerrar_menus(robot)
    menus_juego.lugar(p, l)
    _elegir(robot, "Tinta de Mar, en el Bazar Las Olas: quitarte un tatuaje con láser")
    _elegir(robot, "la calavera del antebrazo: 180 euros")
    _vivir(robot)
    assert p.vp_tatuajes() == [] and p.j.stats["tatuajes_quitados"] == 1


def test_un_tatuaje_que_no_se_ve_no_cuenta_en_la_entrevista(robot):
    p = _partida(robot)
    calavera, espalda, cara = V.de_lista(V.TATUAJES, "calavera"), V.de_lista(V.ZONAS, "espalda"), V.de_lista(V.ZONAS, "cara")
    p.vp_tatuar(calavera, espalda)
    assert p.vp_impresion("entrevista")[0] == 0 and p.vp_impresion("calle")[0] == 2
    p.vp_tatuar(calavera, cara)
    v, que = p.vp_impresion("entrevista")
    assert v == -3 and que == "la calavera de la cara"
    assert {z["id"] for z in p.vp_zonas_libres()} == {z["id"] for z in V.ZONAS} - {"espalda", "cara"}


# ====================================================================== lo que dice la gente
def test_la_gente_tu_pareja_y_tu_banda_comentan_tu_cambio(robot, monkeypatch):
    p = _partida(robot, pareja_familiar=True)
    monkeypatch.setitem(V.AJ.n, "comentario_pct", 100)
    p.vp_cortar_pelo(V.de_lista(V.PEINADOS, "rapado"))
    # al saludar a alguien de la calle
    from juego.charla import ficha
    from juego.entidades import Persona
    q = Persona("civil", p.j.x + 2, p.j.y)
    p.personas.append(q)
    f = ficha(q)
    antes = f["confianza"]
    texto = p.responder(q, "saludar")
    assert "ese rapado" in texto and f["confianza"] > antes
    # tu pareja, una vez
    pers = p.persona_social("lucia")
    p.j.pareja = pers["id"]
    p.relacion(pers["id"]).update(estado="pareja", afinidad=50)
    t = p.vp_comentario("pareja", pers["nombre"], pers)
    assert pers["nombre"] in t and "ese rapado" in t.lower()
    assert p.vp_comentario("pareja", pers["nombre"], pers) == ""
    # tu banda, al llamarla
    p.j.territorios = [b["id"] for m in p.mapas.values() if m.tipo == "ciudad" for b in m.barrios][:3]
    p.j.banda_nombre, p.j.banda, p.j.banda_gente = "Los Mirlos", 2, []
    for fb in p.banda_fichas():
        fb["lealtad"] = 50
    n, frase = sistemas.llamar(p)
    assert n and "ese rapado" in frase.lower()
    assert all(fb["lealtad"] == 50 + V.AJ.entero("banda_lealtad") for fb in p.banda_fichas())
    # pasado un tiempo, ya no es novedad
    p.dia += V.AJ.entero("novedad_dias") + 1
    assert p.vp_novedad("calle") is None


def test_la_imagen_cuenta_en_la_fama_y_en_la_entrevista_de_trabajo(robot, monkeypatch):
    p = _partida(robot)
    p.vp_tatuar(V.de_lista(V.TATUAJES, "dragon"), V.de_lista(V.ZONAS, "espalda"))
    assert p.vp_factor_fama() > 1.0
    p.j.reputacion = 0.0
    p.cambiar_reputacion(10)
    assert p.j.reputacion > 10
    c = p.hon_empleos()[0]
    for k in ("prestigio",):
        c["puestos"][0].pop(k, None)
    # mala impresión: no te cogen y te vetan un par de días
    p.vp_tatuar(V.de_lista(V.TATUAJES, "telarana"), V.de_lista(V.ZONAS, "cara"))
    monkeypatch.setitem(V.AJ.n, "entrevista_rechazo_pct", 100)
    p.j.ciudadania = 100
    assert p.hon_firmar(c) is False and "no les ha convencido" in robot.dicho() or "no te ven" in robot.dicho()
    assert p.hon()["vetos"][c["id"]] == p.dia + 2 and not p.j.contrato
    # buena impresión: empiezas con un mérito
    p.vp()["tatuajes"] = []
    p.vp_cortar_pelo(V.de_lista(V.PEINADOS, "clasico"))
    p.hon()["vetos"].clear()
    assert p.hon_firmar(c) is True
    assert "das buena impresión" in robot.dicho() or "La primera impresión es buena" in robot.dicho()
    assert p.j.contrato["meritos"] == V.AJ.entero("entrevista_merito")


def test_la_ia_y_los_demas_jugadores_saben_como_vas(robot):
    p = _partida(robot)
    p.vp_cortar_pelo(V.de_lista(V.PEINADOS, "cresta"))
    p.vp_tatuar(V.de_lista(V.TATUAJES, "ancla"), V.de_lista(V.ZONAS, "cuello"))
    p.vp_tatuar(V.de_lista(V.TATUAJES, "rosa"), V.de_lista(V.ZONAS, "pecho"))
    corto = p.aspecto_corto()                                    # lo que va al servidor con el mensaje de aspecto, sin tocar la huella
    assert "cresta teñida" in corto and "el ancla del cuello" in corto and "rosa" not in corto and len(corto) <= 200
    from juego import ia
    sit = ia._situacion(p, None, {"nombre": "Ana", "genero": "m", "edad": 30, "oficio": "panadera", "caracter": "amable", "confianza": 0})
    assert "cresta teñida" in sit["jugador"]["su_aspecto"]
    assert "Su aspecto: " in ia.texto_local(dict(sit["personaje"], caracter="amable"), sit, "hola")


def test_con_el_aspecto_apagado_no_hay_peluqueria_ni_comentarios(robot):
    p = _partida(robot, aspecto_personal=False)
    l = _ir(robot, p, "ropa_pb")
    menus_juego.lugar(p, l)
    assert not any("peluquería" in t for t in _textos(robot))
    _cerrar_menus(robot)
    p.vp_cortar_pelo(V.de_lista(V.PEINADOS, "rapado"))
    assert p.vp_comentario("calle", "Ana") == "" and p.vp_impresion("calle") == (0, "") and p.vp_factor_fama() == 1.0
    assert p.vp_entrevista({}) == (False, "") and p.vp_aspecto_corto() == ""


# ====================================================================== el cuerpo
def test_el_cuerpo_cambia_con_lo_que_comes_y_lo_que_entrenas(robot):
    p = _partida(robot)
    assert p.vp_factor_velocidad() == 1.0 and p.vp_fuerza() == 1.0      # apagado de serie
    p.cfg["cuerpo_cambia"] = True
    d = p.vp()
    peso0 = d["peso"]
    for _ in range(10):                                          # un día de atracones sin moverse
        p.son("comer", cat="interfaz")
    p.dia_vida_prot()
    assert d["peso"] > peso0
    d["peso"] = 80.0
    p.dia_vida_prot()                                            # sin comer nada, el peso no se mueve
    assert d["peso"] == 80.0 and p.vp_factor_velocidad() < 1.0 and "kilos de más" in p.vp_complexion()
    # el gimnasio
    p.j.dinero = 1000
    l = _ir(robot, p, "gimnasio_pb")
    p.j.salud_max = 150.0                                        # con la salud al máximo, entrenar sigue dando forma
    forma = d["forma"]
    menus_juego.lugar(p, l)
    _elegir(robot, "Entrenar dos horas")
    assert "forma física pasa de" in robot.dicho() and d["forma"] == forma + V.AJ("forma_gimnasio")
    _cerrar_menus(robot)
    d["forma"], d["peso"] = 90.0, 50.0
    assert p.vp_fuerza() > 1.3 and p.vp_factor_velocidad() > 1.0 and "muy fuerte" in p.vp_complexion()
    assert p.mod_velocidad() > 1.0 and p.vp_factor_aguante() < 1.0
    # de un día para otro: la forma sube de categoría, la gente lo comenta y la ropa lo nota
    d["forma"], d["gimnasio"] = V.AJ("forma_buena") - 1, 0
    d["pie0"] = p.j.stats["metros_pie"] - 5000
    d["comido"] = 0
    p.dia_vida_prot()
    assert d["cuerpo_nuevo"] == "fuerte" and "mejor forma" in robot.dicho()
    assert "gimnasio" in p.vp_comentario("calle", "Ana") or "toro" in robot.dicho() or p.vp().get("cuerpo_vistos") == ["calle"]
    # la báscula de casa
    interior = sistemas.Interior(p, p.lugares["casa_abuela"], {})
    robot.app.abrir(interior)
    interior.i = next(k for k, h in enumerate(interior.habitaciones) if h[2] == "bano")
    robot.tecla(pygame.K_RETURN)
    _elegir(robot, "Pesarte en la báscula")
    assert "La báscula marca" in robot.dicho()
    _cerrar_menus(robot)
    # en un servidor, el cuerpo no da ventaja
    p.en_servidor = True
    try:
        assert p.vp_fuerza() == 1.0 and p.vp_factor_velocidad() == 1.0
    finally:
        p.en_servidor = False


# ====================================================================== la tele y la consola
def _salon(robot, p, sofa=True):
    casa = p.lugares["casa_abuela"]
    if sofa:
        p.j.muebles.setdefault(casa.id, []).append("sofa")
    interior = sistemas.Interior(p, casa, {"descansar": lambda: None, "garaje": lambda: None})
    robot.app.abrir(interior)
    interior.i = next(k for k, h in enumerate(interior.habitaciones) if h[2] == "salon")
    robot.tecla(pygame.K_RETURN)
    return interior


def test_el_salon_da_a_elegir_canal_y_ver_un_rato_sigue_como_antes(robot):
    p = _partida(robot)
    p.j.animo = 40.0
    interior = _salon(robot, p)
    m = robot.app.pila[-1]
    assert m.titulo.startswith("El salón")
    textos = _textos(robot)
    assert textos[0] == "Ver un rato lo que echen" and any(t.startswith("Bravo Televisión") for t in textos) and any(t.startswith("Comprar una consola") for t in textos)
    _elegir(robot, "Ver un rato lo que echen")
    assert p.j.animo == 48.0 and robot.app.pila[-1] is interior


def test_el_informativo_cuenta_lo_que_has_hecho(robot):
    p = _partida(robot)
    p.actualizar_vida_prot(5.0)                                  # se apuntan las estadísticas de ahora
    p.j.stats["voluntariado"] = p.j.stats.get("voluntariado", 0) + 1
    p._vp_t = 0
    p.actualizar_vida_prot(5.0)
    assert any(h["id"] == "voluntariado" for h in p.vp()["hechos"])
    noticias = p.vp_noticias()
    assert any("Dani Roca" in t and "comedor social" in t for t in noticias)
    _salon(robot, p)
    _elegir(robot, "Bravo Televisión")
    assert isinstance(robot.app.pila[-1], Escena)
    _vivir(robot)
    assert "comedor social" in robot.dicho() or "comedor social" in " ".join(robot.app.voz.registro)
    # un atraco sin fama: no te nombran
    p.j.stats["atracado"] = p.j.stats.get("atracado", 0) + 1
    p._vp_t = 0
    p.actualizar_vida_prot(5.0)
    p.j.reputacion = 0
    t = " ".join(p.vp_noticias())
    assert "un individuo sin identificar" in t or "Otro atraco" in t


def test_el_concurso_se_juega_desde_el_sofa_y_da_premio(robot):
    p = _partida(robot)
    p.j.dinero = 100
    _salon(robot, p)
    _elegir(robot, "Canal Dos")
    c = robot.app.pila[-1]
    assert isinstance(c, Escena)
    for _ in range(80):
        cima = robot.app.pila[-1]
        if isinstance(cima, Escena):
            robot.tecla(pygame.K_RETURN)
            robot.frames(1)
        elif isinstance(cima, Menu) and cima.titulo.startswith("Pregunta"):
            texto = cima.titulo.split(": ", 1)[1]
            pr = next(x for x in V.PREGUNTAS if x["pregunta"] == texto)
            cima.i = int(pr["correcta"])
            robot.tecla(pygame.K_RETURN)
        else:
            break
    assert p.j.dinero == 100 - V.AJ.entero("concurso_llamada") + V.AJ.entero("concurso_premio")
    assert p.j.stats["concursos_ganados"] == 1 and "premio del espectador" in " ".join(robot.app.voz.registro)
    # el premio, una vez al día
    _cerrar_menus(robot)
    dinero = p.j.dinero
    MV.concurso(p, V.CANALES[1], None, False)
    for _ in range(80):
        cima = robot.app.pila[-1]
        if isinstance(cima, Escena):
            robot.tecla(pygame.K_RETURN)
            robot.frames(1)
        elif isinstance(cima, Menu) and cima.titulo.startswith("Pregunta"):
            pr = next(x for x in V.PREGUNTAS if x["pregunta"] == cima.titulo.split(": ", 1)[1])
            cima.i = int(pr["correcta"])
            robot.tecla(pygame.K_RETURN)
        else:
            break
    assert p.j.dinero == dinero


def test_el_futbol_en_la_tele_y_las_peliculas(robot):
    p = _partida(robot)
    casa = p.lugares["casa_abuela"]
    cn = next(c for c in V.CANALES if c["tipo"] == "futbol")
    p.est_resolver()
    prox = p.est_proximo()
    k, a, b = prox
    p.dia = p.est_dia(k)
    p.reloj = float(p.est_minuto() - 30)
    c = MV.futbol(p, casa, cn, None)
    assert isinstance(c, Escena) and c.titulo.startswith("Partido en la tele")
    _vivir(robot)
    assert p.j.stats.get("partidos_tele") == 1
    # sin partido hoy
    _cerrar_menus(robot)
    assert MV.futbol(p, casa, cn, None) is None and "Hoy no juega el Atlético Bravo" in robot.dicho()
    # una película, con tu pareja al lado
    p.cfg["pareja_familiar"] = True
    pers = p.persona_social("lucia")
    p.j.pareja = pers["id"]
    p.relacion(pers["id"]).update(estado="pareja", afinidad=40)
    cine = next(c for c in V.CANALES if c["tipo"] == "cine")
    MV.pelicula(p, cine, V.PROGRAMAS[0], pers, True)
    _vivir(robot)
    assert p.relacion(pers["id"])["afinidad"] > 40 and p.j.stats["peliculas_casa"] == 1


def test_la_consola_se_compra_y_sus_dos_juegos_se_juegan_de_oido(robot):
    p = _partida(robot)
    p.j.dinero = 1000
    _salon(robot, p)
    _elegir(robot, "Comprar una consola")
    d = p.vp()
    assert d["consola"] and d["juegos"] == [V.JUEGOS[0]["id"]] and p.j.dinero == 1000 - V.AJ.entero("consola_precio")
    _elegir(robot, "Jugar a la consola")
    _elegir(robot, "Comprar Carretera de la Costa")
    assert "carretera_costa" in d["juegos"]
    # el de ritmo: se pulsa la flecha del lado de cada nota
    _elegir(robot, "Jugar a Ritmo del Puerto")
    j = robot.app.pila[-1]
    assert isinstance(j, MV.JuegoRitmo)
    for _ in range(400):
        if j.acabado:
            break
        if j.nota is not None:
            robot.tecla(j.nota[0])
        robot.frames(3)
    assert j.acabado and j.puntos == j.rondas and d["records"]["ritmo_puerto"] == j.rondas
    # el de esquivar: se cambia de carril cuando algo viene por el tuyo
    _elegir(robot, "Jugar a Carretera de la Costa")
    e = robot.app.pila[-1]
    assert isinstance(e, MV.JuegoEsquivar)
    for _ in range(800):
        if e.acabado:
            break
        o = e.obstaculo
        if o is not None and o["c"] == e.carril:
            robot.tecla(pygame.K_LEFT if e.carril > 0 else pygame.K_RIGHT)
        robot.frames(3)
    assert e.acabado and e.vidas == 3 and e.puntos == e.rondas and p.j.stats["partidas_consola"] == 2


# ====================================================================== la red social
def test_la_red_social_cuenta_lo_que_pasa_y_presumir_de_un_delito_trae_a_la_policia(robot, monkeypatch):
    p = _partida(robot)
    p.actualizar_vida_prot(5.0)
    p.j.stats["atracado"] = p.j.stats.get("atracado", 0) + 1
    p._vp_t = 0
    p.actualizar_vida_prot(5.0)
    muro = p.vp_muro()
    assert any("atracado un local" in t or "del atraco" in t for t in muro) and len(muro) >= 5
    posibles = {pu["id"]: motivo for pu, motivo in p.vp_publicaciones_posibles()}
    assert "atraco" in posibles and posibles["atraco"] == "" and "boda" not in posibles and posibles["pareja"]
    pu = V.de_lista(V.PUBLICACIONES, "atraco")
    monkeypatch.setitem(pu, "riesgo", 100)
    seg = p.vp()["red"]["seguidores"]
    ok, texto = p.vp_publicar(pu)
    assert ok and "Publicado" in texto and "policía" in texto and p.j.puntos_busqueda > 0
    assert p.vp()["red"]["seguidores"] > seg
    seg = p.vp()["red"]["seguidores"]
    ok, texto = p.vp_publicar(pu)                              # la segunda vez el mismo día se niega, también fuera del menú
    assert ok is False and "ya lo has publicado hoy" in texto and p.vp()["red"]["seguidores"] == seg
    assert dict((x["id"], m) for x, m in p.vp_publicaciones_posibles())["atraco"] == "ya lo has publicado hoy"
    # escribir lo que quieras: las palabras de un delito también
    p.j.puntos_busqueda = 0.0
    monkeypatch.setitem(V.AJ.n, "policia_pct", 100)
    monkeypatch.setitem(V.AJ.n, "publicar_dia", 10)
    ok, texto = p.vp_publicar(texto="Menudo botín el de hoy")
    assert ok and p.j.puntos_busqueda > 0
    # desde el móvil
    menus_juego.movil(p)
    _elegir(robot, "El Muelle, la red social")
    _elegir(robot, "Leer lo último")
    assert robot.app.pila[-1].titulo == "Lo último en El Muelle"
    _cerrar_menus(robot)
    # en un servidor se lee, pero no se publica
    p.en_servidor = True
    try:
        MV.menu_red(p)
        _elegir(robot, "Publicar")
        assert "no se publica" in robot.dicho()
    finally:
        p.en_servidor = False
        _cerrar_menus(robot)


# ====================================================================== la aplicación de citas
def test_brava_cita_coincide_se_chatea_y_acaba_en_la_vida_social(robot, monkeypatch):
    p = _partida(robot, pareja_familiar=True, atraccion="mujeres")
    perfiles = p.vp_perfiles()
    assert perfiles and all(pf["genero"] == "m" and not pf.get("adultos") for pf in perfiles)
    monkeypatch.setitem(V.AJ.n, "match_pct", 100)
    menus_juego.movil(p)
    _elegir(robot, "Brava Cita")
    _elegir(robot, "Ver perfiles")
    m = robot.app.pila[-1]
    pf = perfiles[0]
    assert m.titulo.startswith(pf["nombre"])
    _elegir(robot, "Me gusta")
    assert pf["id"] in p.vp()["citas"]["matches"] and "Coincidencia" in robot.dicho() or "chispa" in robot.dicho()
    _cerrar_menus(robot)
    # el chat: antes de quedar hay que escribirse
    pers, frase = p.vp_quedar(pf)
    assert pers is None
    for tono in ("pregunta", "cumplido", "broma", "pregunta"):
        p.vp_escribir(pf, tono)
    p.vp()["citas"]["matches"][pf["id"]]["af"] = 20
    MV.chat(p, pf)
    _elegir(robot, "Proponerle quedar")
    rel = p.j.relaciones.get("contacto_cita_" + pf["id"])
    assert rel and rel["contacto"]["perfil"] == pf["id"] and rel["afinidad"] >= V.AJ.entero("afinidad_inicial")
    assert p.persona_social("contacto_cita_" + pf["id"])["nombre"] == pf["nombre"]
    assert robot.app.pila[-1].titulo.startswith("Quedar con " + pf["nombre"])          # y se queda para un plan, como siempre
    assert pf["id"] not in [x["id"] for x in p.vp_perfiles()]
    _cerrar_menus(robot)
    # lo atrevido, solo con el contenido para adultos
    assert not any(x.get("adultos") for x in p.vp_perfiles())
    p.cfg["atraccion"] = "todos"
    p.vp()["citas"]["vistos"] = []
    monkeypatch.setitem(V.AJ.n, "perfiles_dia", 50)
    p.cfg["adultos"] = True
    assert any(x.get("adultos") for x in p.vp_perfiles())
    p.cfg["adultos"] = False
    # sin relaciones o en un servidor, no hay aplicación
    p.cfg["pareja_familiar"] = False
    assert not any(o.texto.startswith("Brava Cita") for o in MV.opciones_movil(p))
    p.cfg["pareja_familiar"] = True
    p.en_servidor = True
    try:
        MV.menu_citas(p)
        assert "no hay aplicación de citas" in robot.dicho()
    finally:
        p.en_servidor = False


# ====================================================================== los protagonistas
def test_otro_protagonista_en_la_misma_partida_con_su_dinero_su_casa_y_su_historia(robot):
    p = _partida(robot)
    p.j.dinero = 777
    p.completadas.append("tut01")
    o, texto = p.vp_crear("alex", "m")
    assert o and "ya vive en la ciudad" in texto and len(p.vp_otros) == 1
    jd = o["jugador"]
    assert jd["nombre"] == "Álex" and jd["genero"] == "m" and jd["propiedades"] and "casa_abuela" not in jd["propiedades"]
    assert p.j.nombre == "Dani" and p.j.genero == "h"                # tú sigues siendo quien eras
    from juego import genero
    assert genero.actual == "h"
    # se guarda con la partida
    d = p.a_dict()
    assert d["protagonistas"][0]["id"] == o["id"]
    casa_suya = p.lugares[jd["propiedades"][0]]
    assert p.vp_dueno_casa(casa_suya) == "Álex " + jd.get("apellido", "").strip() or p.vp_dueno_casa(casa_suya).startswith("Álex")
    # cambiar a su vida
    ok, texto = p.vp_cambiar_a(o)
    assert ok
    q = robot.app.partida
    assert q is not p and q.j.nombre == "Álex" and q.j.dinero != 777 and q.completadas == [] and q.dia == p.dia
    assert "Álex" in robot.dicho() and "Tienes" in robot.dicho()
    assert len(q.vp_otros) == 1 and q.vp_otros[0]["jugador"]["nombre"] == "Dani" and q.vp_otros[0]["jugador"]["dinero"] == 777
    assert q.vp_otros[0]["historia"]["completadas"] == ["tut01"]
    # y volver
    ok, _ = q.vp_cambiar_a(q.vp_otros[0])
    r = robot.app.partida
    assert ok and r.j.nombre == "Dani" and r.j.dinero == 777 and "tut01" in r.completadas
    assert r.vp_otros[0]["jugador"]["nombre"] == "Álex"
    # no más de tres
    r.vp_crear("sam", "h")
    assert r.vp_crear("cris", "m")[0] is None


def test_te_cruzas_con_tu_otro_protagonista_le_hablas_y_trabajais_juntos(robot):
    p = _partida(robot)
    o, _ = p.vp_crear("alex", "m")
    jd = o["jugador"]
    jd["dinero"] = 1000
    l, x, y, mapa = p.vp_donde_esta(o)
    if mapa != p.mundo.id:
        p.cambiar_mapa(mapa, x, y)
    p.j.x, p.j.y = x + 3, y
    p._vp_t = 0
    p.actualizar_vida_prot(0.1)
    q = p._vp_npcs.get(o["id"])
    assert q is not None and q in p.personas and q.tag == "protagonista"
    assert "uno de tus protagonistas" in robot.dicho() or "otra de tus vidas" in robot.dicho()
    p.j.x, p.j.y = q.x + 1, q.y
    p.hablar()
    assert robot.app.pila[-1].titulo.startswith("Con Álex")
    p.j.dinero = 200
    _elegir(robot, "Darle 50 euros")
    assert p.j.dinero == 150 and jd["dinero"] == 1050
    _elegir(robot, "Pedirle dinero")
    assert p.j.dinero == 150 + int(1050 * V.AJ("pedir_pct") / 100) and o["pedido"] == p.dia
    _elegir(robot, "Hacer un trabajo juntos")
    _elegir(robot, "Una mudanza para un amigo")
    _vivir(robot)
    assert p.j.stats["trabajos_a_dos"] == 1
    _cerrar_menus(robot)
    # lejos, desaparece
    p.j.x, p.j.y = q.x + 400, q.y
    p._vp_t = 0
    p.actualizar_vida_prot(0.1)
    assert q not in p.personas


def test_las_casas_de_otro_protagonista_no_estan_en_venta_y_el_servidor_no_cambia(robot):
    p = _partida(robot)
    o, _ = p.vp_crear("alex", "m")
    casa = p.lugares[o["jugador"]["propiedades"][0]]
    _ir(robot, p, casa.id)
    menus_juego.lugar(p, casa)
    assert any("otro de tus protagonistas" in t for t in _textos(robot))
    _cerrar_menus(robot)
    p.en_servidor = True
    try:
        ok, texto = p.vp_cambiar_a(o)
        assert not ok and "servidor" in texto and robot.app.partida is p
        assert p.vp_crear("sam")[0] is None
    finally:
        p.en_servidor = False
    p.cfg["varios_protagonistas"] = False
    assert not any("Protagonistas" in o.texto for o in MV.opciones_movil(p))
    assert p.vp_cambiar_a(o)[0] is False


def test_una_partida_anterior_carga_sin_nada_de_esto(robot):
    p = _partida(robot)
    d = p.a_dict()
    d["jugador"].pop("vida_prot", None)
    d.pop("protagonistas", None)
    robot.app.empezar_partida(d)
    q = robot.app.partida
    assert q.vp_otros == [] and q.vp()["pelo"] == "" and q.vp()["peso"] == V.AJ("peso_inicial") and q.vp_prot_id() == "p1"
    assert q.vp_pelo_fase() == 0 and q.vp_barba_fase() == 0
    j = Jugador()
    j.de_dict({"nombre": "Viejo"})
    assert j.vida_prot == {}
    # una partida con protagonistas se guarda y se carga
    q.vp_crear("alex", "m")
    d = q.a_dict()
    robot.app.empezar_partida(json.loads(json.dumps(d)))
    assert len(robot.app.partida.vp_otros) == 1


# ====================================================================== el móvil, el editor, los mods y los sonidos
def test_el_movil_tiene_todo_y_cada_opcion_su_ayuda(robot):
    p = _partida(robot, cuerpo_cambia=True, pareja_familiar=True)
    ops = MV.opciones_movil(p)
    textos = [o.texto for o in ops]
    assert textos[0] == "Tu aspecto y tu cuerpo" and any(t.startswith("El Muelle") for t in textos) and any(t.startswith("Brava Cita") for t in textos)
    assert any(t.startswith("Protagonistas") for t in textos) and all(o.ayuda for o in ops)
    MV.menu_aspecto(p)
    t = _textos(robot)
    assert any(x.startswith("En una entrevista de trabajo") for x in t) and any("Velocidad a pie" in x for x in t)
    assert any(x.startswith("La peluquería de Modas Carmela, en") for x in t)
    _cerrar_menus(robot)
    MV.menu_protagonistas(p)
    assert _textos(robot)[0].startswith("Ahora eres Dani") and any(x.startswith("Empezar otra vida") for x in _textos(robot))


def test_las_opciones_tienen_su_ayuda(robot):
    robot.app.pila.append(robot.app.pila[-1])
    menus_juego.opciones(robot.app)
    _elegir(robot, "Vida, reputación y consecuencias")
    for nombre in ("Tu aspecto: peluquería", "Un cuerpo que cambia", "La red social y la aplicación de citas", "Varios protagonistas"):
        o = next(x for x in robot.app.pila[-1].opciones if x.texto.startswith(nombre))
        assert o.ayuda and "servidor" in o.ayuda


def test_el_editor_tiene_todas_las_secciones_y_los_mods_se_mezclan_por_id(app, tmp_path):
    from editor import esquema
    from juego import mundo
    claves = {s[0] for s in esquema.SECCIONES}
    assert set(M.SECCIONES_VIDA_PROT) <= claves
    campos = {cp["k"] for cp in esquema.ESQUEMAS["ajuste_vida_prot"]["campos"]}
    assert set(V.AJ._n) <= campos and set(V.AJ._l) <= campos
    for _, _, tipo in [s for s in esquema.SECCIONES if s[0] in M.SECCIONES_VIDA_PROT]:
        assert esquema.ESQUEMAS[tipo]["campos"][0]["k"] == "id"
    from editor.modelo import Catalogo
    cat = Catalogo.__new__(Catalogo)
    cat.base = {}
    assert ("tatuaje", "Tatuajes") in cat.opciones("servicio_imagen")
    # un mod que cambia un corte y añade otro
    mods = rutas.data("mods")
    ruta = os.path.join(mods, "prueba_vida_prot.json")
    try:
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump({"peinados": [{"id": "rapado", "nombre": "Rapado de prueba", "precio": 1}, {"id": "afro", "nombre": "Afro", "precio": 40}]}, f)
        d = mundo.cargar_datos()
        nombres = {x["id"]: x["nombre"] for x in d["peinados"]}
        assert nombres["rapado"] == "Rapado de prueba" and nombres["afro"] == "Afro" and "clasico" in nombres
    finally:
        os.remove(ruta)
        mundo.cargar_datos()


def test_los_sonidos_nuevos_estan_en_todos_los_packs_y_en_genny(app):
    S = sintesis.generar()
    assert sintesis.VERSION_CACHE >= 41 and set(NUEVOS) <= set(S) and len(S) == SONIDOS
    grupo = {s for _, _, g in catalogo_sonidos.GRUPOS for s in [g]}
    assert "vida_prot" in grupo and [x[0] for x in catalogo_sonidos.SONIDOS["vida_prot"] if x[0] not in ("depilacion_cera", "lima_unas", "maquillaje_brocha", "peine_pelo", "secador_pelo", "zurcir_ropa", "ropa_donar")] == list(NUEVOS)      # y la estética de la 1.8.3 y el peine, el secador, zurcir y donar ropa de la 1.8.9
    for carpeta in ("por_defecto", "realista", "alternativo", "retro", "envolvente"):
        archivos = {os.path.splitext(f)[0] for f in os.listdir(os.path.join(rutas.PACKS, carpeta)) if f.lower().endswith(rutas.EXT_AUDIO)}
        assert set(NUEVOS) <= archivos and len(archivos) == SONIDOS, carpeta
    genny = os.path.join(rutas.base(), "componentes_extra", "sonidos_genny")
    assert {os.path.splitext(f)[0] for f in os.listdir(os.path.join(genny, "pack"))} >= set(NUEVOS)
    assert str(len(S)) in open(os.path.join(genny, "componente.json"), encoding="utf-8").read()     # la descripción dice cuántos sonidos trae
    guia = open(rutas.data("docs", "cambiar_sonidos_es.html"), encoding="utf-8").read()
    assert all(n in guia for n in NUEVOS)


def test_la_huella_del_mundo_del_servidor_no_cambia(robot):
    from juego import enlinea
    p = _partida(robot)
    assert enlinea.huella_datos(p.datos) == "1d0b33876ae40ff3"
