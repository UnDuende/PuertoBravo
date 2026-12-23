"""Issue 53: más variedad en las noches con la pareja, sin ser explícito (juego/noches.py, data/datos/noches.json).

Los tipos de noche y la tienda íntima en los datos, las fantasías, los ambientes según el sitio, la hora y el tiempo, los
gustos de cada persona, preguntarle qué le gustaría probar, los objetos nuevos, las consecuencias, la pareja que propone y
las frases en rueda. Siempre con el contenido para adultos, nunca con menores y siempre con consentimiento."""
import contextlib
import json
import os
import random

import pygame

from juego import intimidad, menus_adultos, noches
from juego.menus import Dialogo, Menu

EXPLICITO = ("pene", "vagina", "follar", "polla", "coño", "orgasmo", "desnud", "sexo oral", "penetr", "eyacul")


def _elegir(robot, texto):
    m = robot.app.pila[-1]
    assert isinstance(m, Menu), robot.dicho()
    m.refrescar(False)
    for k, o in enumerate(m.opciones):
        if texto.lower() in o.texto.lower():
            m.i = k
            robot.tecla(pygame.K_RETURN)
            return
    raise AssertionError(f"no hay opción «{texto}» en {[o.texto for o in m.opciones]}")


def _textos(m):
    m.refrescar(False)
    return [o.texto for o in m.opciones]


@contextlib.contextmanager
def _adultos(robot, **cfg):
    """Una partida con el contenido para adultos y la noche contada (no paso a paso); deja las opciones como venían."""
    p = robot.nueva_partida()
    claves = ("adultos", "noche_por_pasos", "escenas_directas") + tuple(cfg)
    antes = {k: p.cfg[k] for k in claves}
    for k, v in dict({"adultos": True, "noche_por_pasos": False, "escenas_directas": False}, **cfg).items():
        p.cfg[k] = v
    robot.app.aplicar_adultos()
    numeros = dict(noches.AJ.n)
    try:
        yield p
    finally:
        noches.AJ.n.update(numeros)
        while len(robot.app.pila) > 1 and robot.app.pila[-1] is not p:
            robot.app.pila.pop()
        for k, v in antes.items():
            p.cfg[k] = v
        robot.app.aplicar_adultos()


def _lucia(robot, p, afinidad=70):
    """Abre la ficha de Lucía en Vida social, estando en su chiringuito, con esa afinidad."""
    l = p.lugares["chiringuito"]
    p.j.x, p.j.y = l.x, l.y
    p.j.dinero = 100000
    robot.frames(5)
    menus_adultos.vida_social(p)
    _elegir(robot, "Lucía")
    p.relacion("lucia")["afinidad"] = afinidad
    return p.relacion("lucia")


def _noche(robot, p):
    """Desde la ficha de Lucía, el menú de la noche. En la puerta del sitio: desde la 1.8.6 no se llega de un salto (foro 1075)."""
    from juego import encuentros, noches
    base = encuentros.base(p, p.persona_social("lucia"))
    if base is not None and not p.acompanante:
        p.j.x, p.j.y = base.x, base.y                                  # donde está ella
    _elegir(robot, "Pasar la noche juntos")
    if not robot.app.pila[-1].titulo.startswith("La noche con"):      # no estabais en la puerta: os vais juntos
        assert p.acompanante and "id juntos" in robot.dicho()
        sitio = noches.sitio_noche_detalle(p, p.acompanante["pid"])["lugar"]
        p.j.x, p.j.y = sitio.x, sitio.y
        p.acompanante["x"], p.acompanante["y"] = sitio.x, sitio.y
        _elegir(robot, "Pasar la noche juntos")
    assert robot.app.pila[-1].titulo.startswith("La noche con Lucía"), robot.dicho()


# ========================================================================== 1. los datos
def test_tipos_y_tienda_en_los_datos_con_su_copia_de_serie(robot):
    p = robot.nueva_partida()
    datos = json.load(open(os.path.join("data", "datos", "noches.json"), encoding="utf-8"))
    assert list(intimidad.ENCUENTROS) == ["romantico", "apasionado", "jugueton", "tranquilo"]
    for t in datos["tipos_noche"]:
        titulo, frases, animo, horas = intimidad.ENCUENTROS[t["id"]]
        assert titulo == t["nombre"] and len(frases) >= 8 and frases == t["frases"] and animo == t["animo"]
    assert intimidad.MEJORA == {"romantico": "velas", "apasionado": "lenceria", "jugueton": "juguete", "tranquilo": "aceite"}
    ids = [a["id"] for a in p.articulos_intimos()]
    assert ids[:5] == ["preservativos", "lenceria", "aceite", "velas", "juguete"] and {"venda", "esposas", "disfraces"} <= set(ids)
    assert p.articulo_intimo("venda")["duradero"] and not p.articulo_intimo("aceite").get("duradero")
    # sin los datos, la copia de serie: los cuatro tipos y los preservativos
    noches.configurar({})
    try:
        assert list(intimidad.ENCUENTROS) == ["romantico", "apasionado", "jugueton", "tranquilo"] and [a["id"] for a in intimidad.ARTICULOS] == ["preservativos"]
    finally:
        noches.configurar(p.datos)
    # todo sugerente, nada explícito
    texto = json.dumps(datos, ensure_ascii=False).lower()
    for palabra in EXPLICITO:
        assert palabra not in texto, palabra


def test_fantasias_ambientes_y_gustos_de_la_issue(robot):
    p = robot.nueva_partida()
    fant = {f["id"]: f for f in noches.fantasias(p)}
    assert {"pies", "venda", "esposas", "dar_control", "tomar_control", "rol_bar", "rol_jefe", "rol_medico", "striptease", "masaje", "nuevo"} <= set(fant)
    for f in fant.values():
        assert f["tipo"] in intimidad.ENCUENTROS and len(f["frases"]) >= 3 and f["cuenta"] and f["propuesta"]
        assert not f.get("articulo") or p.articulo_intimo(f["articulo"]), f["id"]
    assert fant["venda"]["articulo"] == "venda" and fant["esposas"]["articulo"] == "esposas" and fant["masaje"]["articulo"] == "aceite"
    amb = {a["id"] for a in noches.ambientes(p)}
    assert {"playa", "barco", "suite", "bano", "tormenta", "velas_musica", "antes_trabajo", "manana_lenta"} <= amb
    for pers in json.load(open(os.path.join("data", "datos", "adultos.json"), encoding="utf-8"))["personas"]:      # las de los mods se sortean
        listas = [set(pers[k]) for k in ("encanta", "curiosidad", "no_quiere")]
        assert all(listas) and not (listas[0] & listas[1] or listas[0] & listas[2] or listas[1] & listas[2]), pers["id"]
        assert all(x in fant for s in listas for x in s)


def test_un_mod_cambia_tipos_fantasias_y_tienda(monkeypatch, tmp_path):
    from juego import mundo as M, rutas
    mod = {"tipos_noche": [{"id": "romantico", "nombre": "Una noche del mod", "frases": ["Frase del mod."]}],
           "fantasias": [{"id": "del_mod", "nombre": "Fantasía del mod", "propuesta": "algo del mod", "tipo": "tranquilo", "frases": ["Pasa algo."]}],
           "articulos_intimos": [{"id": "plumas", "nombre": "Unas plumas", "precio": 5}],
           "ambientes_noche": [{"id": "playa", "nombre": "Playa del mod", "sitios": ["playa"], "frases": ["Arena del mod."]}]}
    with open(os.path.join(tmp_path, "noches.json"), "w", encoding="utf-8") as fh:
        json.dump(mod, fh)
    monkeypatch.setattr(rutas, "MODS", str(tmp_path))
    try:
        d = M.cargar_datos(traducir=False)
        assert intimidad.ENCUENTROS["romantico"][0] == "Una noche del mod" and len(intimidad.ENCUENTROS["tranquilo"][1]) >= 8
        assert any(f["id"] == "del_mod" for f in d["fantasias"]) and any(f["id"] == "pies" for f in d["fantasias"])
        assert intimidad.ARTICULOS[-1]["id"] == "plumas" and intimidad.ARTICULOS[0]["id"] == "preservativos"
        assert next(a for a in d["ambientes_noche"] if a["id"] == "playa")["frases"] == ["Arena del mod."]
    finally:
        monkeypatch.undo()
        M.cargar_datos()


def test_el_editor_lo_edita_todo():
    from editor import modelo
    from editor.esquema import ESQUEMAS, SECCIONES
    secs = {c: e for c, _, e in SECCIONES}
    for sec, esq in (("tipos_noche", "tipo_noche"), ("articulos_intimos", "articulo_intimo"), ("fantasias", "fantasia"),
                     ("ambientes_noche", "ambiente_noche"), ("ajustes_noches", "ajuste_noches")):
        assert secs[sec] == esq and esq in ESQUEMAS
    campos = {c["k"] for c in ESQUEMAS["ajuste_noches"]["campos"]}
    assert campos == set(noches.AJ._n) | set(noches.AJ._l) | {"id"}
    persona = {c["k"] for c in ESQUEMAS["persona"]["campos"]}
    assert {"encanta", "curiosidad", "no_quiere", "noche"} <= persona
    for c in ESQUEMAS["ajuste_noches"]["campos"] + ESQUEMAS["fantasia"]["campos"]:
        assert c["e"]                                               # cada campo con su etiqueta
    cat = modelo.Catalogo()
    assert ("pies", "Juegos con los pies") in cat.opciones("fantasia") and dict(cat.opciones("sitio_noche"))["barco"]


def test_sonidos_nuevos():
    from juego import catalogo_sonidos as cat, rutas, sintesis
    S = sintesis.generar()
    for n in ("susurro", "noche_para"):
        assert 0.5 < len(S[n]) / sintesis.SR < 2.0 and cat.DESCRIPCIONES[n]
        assert any(f.startswith(n + ".") for f in os.listdir(os.path.join(rutas.PACKS, "por_defecto")))
        assert os.path.exists(os.path.join("componentes_extra", "sonidos_genny", "pack", n + ".flac"))


# ========================================================================== 2. las frases en rueda
def test_las_frases_no_se_repiten_hasta_salir_todas(robot):
    with _adultos(robot) as p:
        frases = intimidad.ENCUENTROS["romantico"][1]
        vistas = [noches.frase_de(p, "noche:romantico", frases, "Lucía") for _ in frases]
        assert len(set(vistas)) == len(frases)
        p.cargar_dict(json.loads(json.dumps(p.a_dict())))           # la rueda se guarda con la partida
        assert noches.frase_de(p, "noche:romantico", frases, "Lucía") in vistas


# ========================================================================== 3. el sitio y el ambiente
def test_el_sitio_de_verdad_y_su_ambiente(robot, monkeypatch):
    with _adultos(robot) as p:
        j = p.j
        hotel = next(l for l in p.mundo.lugares.values() if l.tipo == "hotel")
        j.x, j.y = hotel.x, hotel.y
        assert noches.sitio_noche(p) == ("hotel", hotel.nombre, p.precio("hotel_cita", 70))
        casa = next(l for l in p.mundo.lugares.values() if l.tipo == "casa")
        j.propiedades.append(casa.id)
        j.x, j.y = casa.x, casa.y
        assert noches.sitio_noche(p)[:2] == ("casa", casa.nombre)
        # de noche en la playa
        l = p.lugares["chiringuito"]
        j.x, j.y = l.x, l.y
        p.reloj = 23 * 60
        assert p.mundo.barrio(l.x, l.y)["ambiente"] == "amb_playa" and noches.sitio_noche(p) == ("playa", "la playa", 0)
        assert [a["id"] for a in noches.ambientes_posibles(p, "playa")] == ["playa"]
        p.reloj = 12 * 60
        assert noches.sitio_noche(p)[0] == "casa"                  # de día, a casa
        # tormenta fuera, velas, una mañana lenta y uno rápido antes del trabajo
        p.reloj, p.lluvia = 23 * 60, True
        assert "tormenta" in {a["id"] for a in noches.ambientes_posibles(p, "casa")}
        p.lluvia = False
        assert "tormenta" not in {a["id"] for a in noches.ambientes_posibles(p, "casa")}
        j.intimos["velas"] = 1
        assert "velas_musica" in {a["id"] for a in noches.ambientes_posibles(p, "casa")}
        p.reloj = 7 * 60
        ids = {a["id"] for a in noches.ambientes_posibles(p, "casa")}
        assert "manana_lenta" in ids and "antes_trabajo" not in ids
        monkeypatch.setattr(type(p), "hon_empleo", lambda self, ident=None: {"id": "x"})
        assert "antes_trabajo" in {a["id"] for a in noches.ambientes_posibles(p, "casa")}
        # el ambiente se cuenta y cambia las horas: uno rápido es una hora
        noches.AJ.n["ambiente_pct"] = 100
        monkeypatch.setattr(noches, "ambientes_posibles", lambda p, sitio: [a for a in noches.ambientes(p) if a["id"] == "antes_trabajo"])
        robot.app.voz.registro.clear()
        assert p.encuentro("Lucía", "romantico", casa.nombre, pid="lucia", sitio="casa")
        texto = robot.dicho()
        assert any(f in texto for f in next(a for a in noches.ambientes(p) if a["id"] == "antes_trabajo")["frases"]), texto
        assert "7" in p.hora_txt()                               # primero se cuenta; las horas pasan al acabar (1.8.9, issue 157)
        robot.saltar_dialogos()
        assert "8" in p.hora_txt() and "son las 8" in robot.dicho().lower()
        # en un servidor en línea, ni sitios especiales ni ambientes
        monkeypatch.undo()
        p.en_servidor = True
        try:
            assert noches.ambientes_posibles(p, "casa") == [] and noches.sitio_noche(p)[0] == "casa"
        finally:
            p.en_servidor = False


# ========================================================================== 4 y 5. gustos y preguntar
def test_preguntarle_que_le_gustaria_probar_y_la_partida_lo_recuerda(robot):
    with _adultos(robot) as p:
        _lucia(robot, p)
        lucia = p.persona_social("lucia")
        assert "Aún no sabes qué le gusta" in " ".join(_textos(robot.app.pila[-1]))
        contados = []
        for dia in range(len(noches.fantasias(p)) + 2):
            p.dia += 1
            robot.app.voz.registro.clear()
            _elegir(robot, "Preguntarle qué le gustaría probar")
            contados.append(robot.dicho())
            _elegir(robot, "Preguntarle qué le gustaría probar")
            assert "Hoy ya habéis hablado de esto" in robot.dicho()      # una vez al día
        it = p.relacion("lucia")["intima"]
        # primero lo que le encanta, luego lo que le da curiosidad, luego lo que no quiere, y al final ya nada
        orden = [noches.GUSTOS.index(noches.gusto(p, "lucia", lucia, f)) for f in it["sabe"]]
        assert orden == sorted(orden) and orden[:2] == [0, 0] and 2 in orden
        assert set(it["deseos"]) == {f for f, g in it["sabe"].items() if g != "no"} and set(lucia["encanta"] + lucia["curiosidad"]) <= set(it["deseos"])
        assert it["sabe"]["esposas"] == "no"
        fant = {f["id"]: f for f in noches.fantasias(p)}
        primera = next(f for f in it["sabe"])
        assert it["sabe"][primera] == "encanta" and fant[primera]["cuenta"] in contados[0] and "te lo cuenta en voz baja" in contados[0]
        assert "Ya sabes todo lo que me gusta" in contados[-1] or "Ya te lo he contado todo" in contados[-1] or "ya te lo he contado" in contados[-1].lower()
        info = " ".join(_textos(robot.app.pila[-1]))
        encanta, no = info.split("Le encanta: ")[1].split(".")[0], info.split("No quiere: ")[1].split(".")[0]
        assert "desconocidos en un bar" in encanta and "un striptease" in encanta and "las manos atadas" in no
        # se guarda con la partida
        p.cargar_dict(json.loads(json.dumps(p.a_dict())))
        assert p.relacion("lucia")["intima"]["sabe"]["esposas"] == "no"


def test_sin_confianza_no_te_lo_cuenta(robot):
    with _adultos(robot) as p:
        _lucia(robot, p, afinidad=20)
        _elegir(robot, "Preguntarle qué le gustaría probar")
        assert "cuando nos conozcamos un poco más" in robot.dicho() and not p.relacion("lucia").get("intima", {}).get("sabe")


def test_los_gustos_de_la_gente_de_la_calle(robot):
    with _adultos(robot) as p:
        from juego.entidades import Persona
        from juego import charla
        q = Persona("civil", p.j.x + 1, p.j.y)
        f = charla.ficha(q, random.Random(4))
        f.update({"nombre": "Maite", "apellido": "Ruiz", "genero": "m", "edad": 34, "oficio": "panadera", "caracter": "amable", "disponible": True,
                  "le_atraen": "hm", "interes": True, "confianza": 80})
        p.cfg["mi_genero"] = "h"
        assert p.intercambiar_numero(q)
        pers = p.persona_social(f["contacto_id"])
        assert len(pers["encanta"]) == 2 and len(pers["curiosidad"]) == 3 and len(pers["no_quiere"]) == 2
        assert not set(pers["encanta"]) & set(pers["no_quiere"])
        # a quien no tiene gustos en su ficha se le sortean para cada partida, siempre igual
        sin = {"id": "x", "nombre": "X"}
        assert noches.gusto_base(p, sin, "pies") == noches.gusto_base(p, sin, "pies") in noches.GUSTOS


# ========================================================================== 6 y 7. proponer, consentimiento y consecuencias
def test_le_encanta_sube_mucho_y_preguntar_antes_cuenta(robot):
    with _adultos(robot) as p:
        r = _lucia(robot, p)
        noches.AJ.n["propone_pct"] = 0
        _noche(robot, p)
        _elegir(robot, "Proponerle una fantasía")
        _elegir(robot, "Desconocidos en un bar")                    # a Lucía le encanta
        _elegir(robot, "Preguntarle primero")
        assert isinstance(robot.app.pila[-1], Dialogo)
        antes = r["afinidad"]
        robot.app.voz.registro.clear()
        robot.saltar_dialogos()
        texto = robot.dicho()
        assert "Desconocidos en un bar con Lucía" in texto, texto
        assert r["afinidad"] >= min(100, antes + noches.AJ.entero("afinidad_noche") + noches.AJ.entero("afinidad_encanta"))
        assert r["intima"]["sabe"]["rol_bar"] == "encanta" and p.j.stats["noches"] == 1
        for palabra in EXPLICITO:
            assert palabra not in texto.lower()


def test_un_no_se_respeta_sin_castigo_y_la_noche_sigue_libre(robot):
    with _adultos(robot) as p:
        r = _lucia(robot, p)
        noches.AJ.n["propone_pct"] = 0
        p.comprar_articulo(p.articulo_intimo("esposas"))
        _noche(robot, p)
        noche = robot.app.pila[-1]
        _elegir(robot, "Proponerle una fantasía")
        _elegir(robot, "Las manos atadas")                          # Lucía no lo quiere
        antes = r["afinidad"]
        _elegir(robot, "Preguntarle primero")
        assert "Eso no es lo mío" in robot.dicho() or "eso no" in robot.dicho().lower()
        assert r["afinidad"] == antes + noches.AJ.entero("afinidad_respeto") and robot.app.pila[-1] is noche
        assert not p.j.stats.get("noches")                          # no ha pasado nada, y aún podéis elegir otra cosa
        # sin preguntar, también es que no, pero no suma
        _elegir(robot, "Proponerle una fantasía")
        assert "no quiere" in " ".join(_textos(robot.app.pila[-1]))  # ya lo sabes
        _elegir(robot, "Las manos atadas")
        antes = r["afinidad"]
        _elegir(robot, "Proponérselo sin preguntar")
        assert r["afinidad"] == antes and robot.app.pila[-1] is noche and not p.j.stats.get("noches")
        assert p.j.intimos["esposas"] == 1


def test_lo_que_no_era_lo_suyo_pide_parar_y_se_para(robot):
    with _adultos(robot) as p:
        r = _lucia(robot, p)
        noches.AJ.n["propone_pct"] = 0
        noches.AJ.n["curiosidad_gusta_pct"] = 0                     # lo que le da curiosidad, esta vez, no le gusta
        _noche(robot, p)
        _elegir(robot, "Proponerle una fantasía")
        _elegir(robot, "Juegos con los pies")                       # a Lucía le da curiosidad
        _elegir(robot, "Preguntarle primero")
        robot.tecla(pygame.K_ESCAPE)                                # el sí, y empieza
        m = robot.app.pila[-1]
        assert isinstance(m, Menu) and not m.escapable and "para" in m.titulo.lower(), robot.dicho()
        assert all(o.texto.startswith("Parar") for o in m.opciones) and len(m.opciones) == 2      # no hay opción de seguir
        antes = r["afinidad"]
        _elegir(robot, "Parar en seco y preguntarle")
        robot.saltar_dialogos()
        assert r["afinidad"] == antes - noches.AJ.entero("afinidad_no_gusto") + noches.AJ.entero("afinidad_parar_preguntando")
        assert r["intima"]["probadas"]["pies"] == "no" and noches.gusto(p, "lucia", p.persona_social("lucia"), "pies") == "no"
        assert p.j.stats["noches"] == 1 and robot.app.pila[-1] is p


def test_lo_que_le_daba_curiosidad_puede_acabar_encantandole(robot):
    with _adultos(robot) as p:
        r = _lucia(robot, p)
        noches.AJ.n["propone_pct"] = 0
        noches.AJ.n["curiosidad_gusta_pct"] = 100
        _noche(robot, p)
        _elegir(robot, "Proponerle una fantasía")
        _elegir(robot, "Juegos con los pies")
        _elegir(robot, "Proponérselo sin preguntar")
        robot.saltar_dialogos()
        assert r["intima"]["probadas"]["pies"] == "encanta" and robot.app.pila[-1] is p


def test_los_objetos_abren_fantasias_y_los_duraderos_no_se_gastan(robot):
    with _adultos(robot) as p:
        _lucia(robot, p)
        noches.AJ.n["propone_pct"] = 0
        noches.AJ.n["curiosidad_gusta_pct"] = 100
        _noche(robot, p)
        _elegir(robot, "Proponerle una fantasía")
        assert "hace falta una venda de seda" in " ".join(_textos(robot.app.pila[-1]))
        _elegir(robot, "Con los ojos vendados")
        assert "Se vende en la tienda discreta" in robot.dicho() and robot.app.pila[-1].titulo.startswith("Qué le propones")
        robot.tecla(pygame.K_ESCAPE)                                # de vuelta al menú de la noche
        venda = p.articulo_intimo("venda")
        assert p.comprar_articulo(venda) and not p.comprar_articulo(venda) and p.j.intimos["venda"] == 1     # se compra una vez
        _elegir(robot, "Proponerle una fantasía")
        _elegir(robot, "Con los ojos vendados")
        _elegir(robot, "Preguntarle primero")
        robot.saltar_dialogos()
        assert p.j.intimos["venda"] == 1 and p.j.stats["noches"] == 1  # la venda no se gasta
        # el aceite sí
        p.dia += 1
        p.j.intimos["aceite"] = 1
        p.persona_social("lucia")["encanta"].append("masaje")
        try:
            menus_adultos.vida_social(p)
            _elegir(robot, "Lucía")
            _noche(robot, p)
            _elegir(robot, "Proponerle una fantasía")
            _elegir(robot, "Un masaje que va a más")
            _elegir(robot, "Preguntarle primero")
            robot.saltar_dialogos()
            assert p.j.intimos["aceite"] == 0
        finally:
            p.persona_social("lucia")["encanta"].remove("masaje")


def test_a_veces_es_la_pareja_quien_propone_y_un_no_tuyo_tambien_vale(robot):
    with _adultos(robot) as p:
        r = _lucia(robot, p)
        noches.AJ.n["propone_pct"] = 100
        _noche(robot, p)
        primera = _textos(robot.app.pila[-1])[0]
        assert primera.startswith("Lucía Ferrer te propone algo para esta noche"), primera
        antes = r["afinidad"]
        _elegir(robot, "te propone algo")
        _elegir(robot, "Hoy no te apetece")
        assert r["afinidad"] == antes and not any("te propone" in t for t in _textos(robot.app.pila[-1]))      # no insiste hoy
        # otro día, le dices que sí
        p.dia += 1
        r["hoy"].pop("noche", None)
        robot.app.pila.pop()
        _noche(robot, p)
        _elegir(robot, "te propone algo")
        _elegir(robot, "Decir que sí")
        robot.saltar_dialogos()
        assert p.j.stats["noches"] == 1 and any(g == "encanta" for g in r["intima"]["sabe"].values())


def test_una_fantasia_con_la_noche_paso_a_paso(robot):
    with _adultos(robot, noche_por_pasos=True) as p:
        r = _lucia(robot, p)
        noches.AJ.n["propone_pct"] = 0
        _noche(robot, p)
        _elegir(robot, "Proponerle una fantasía")
        _elegir(robot, "Desconocidos en un bar")
        _elegir(robot, "Preguntarle primero")
        robot.tecla(pygame.K_ESCAPE)                                # el sí, y empieza la noche paso a paso
        for _ in range(12):
            cima = robot.app.pila[-1]
            if isinstance(cima, Menu) and not cima.escapable:
                cima.i = 0
                robot.tecla(pygame.K_RETURN)
            elif isinstance(cima, Dialogo):
                robot.app.voz.registro.clear()
                robot.tecla(pygame.K_ESCAPE)
            else:
                break
        assert robot.app.pila[-1] is p and p.j.stats["noches"] == 1 and r["intima"]["sabe"]["rol_bar"] == "encanta"


# ========================================================================== límites
def test_sin_contenido_para_adultos_ni_menores_ni_servidor(robot):
    with _adultos(robot) as p:
        _lucia(robot, p)
        # nunca con menores
        assert p.encuentro("Alguien", "romantico", "tu casa", perfil={"edad": 17}, fantasia="pies") is False
        menor = {"id": "menor", "nombre": "Menor", "edad": 17}
        robot.app.voz.registro.clear()
        noches.contar_deseo(p, "lucia", menor)
        assert noches.propuesta_de_hoy(p, "lucia", menor) is None and "te lo cuenta" not in robot.dicho()
        # en un servidor en línea, se dice que no se puede
        p.en_servidor = True
        try:
            noches.contar_deseo(p, "lucia", p.persona_social("lucia"))
            assert "En un servidor en línea no se pueden proponer fantasías" in robot.dicho()
            noches.menu_fantasias(p, "lucia", p.persona_social("lucia"), lambda f, pr: None)
            assert robot.app.pila[-1].titulo != "Qué le propones a Lucía"
            assert noches.propuesta_de_hoy(p, "lucia", p.persona_social("lucia")) is None
        finally:
            p.en_servidor = False
        # sin el contenido para adultos, nada de esto aparece
        robot.app.pila.pop()
        p.cfg["adultos"] = False
        menus_adultos.vida_social(p)
        _elegir(robot, "Lucía")
        textos = " ".join(_textos(robot.app.pila[-1]))
        assert "Preguntarle qué le gustaría probar" not in textos and "Pasar la noche juntos" not in textos and "sus gustos" not in textos


def test_las_partidas_viejas_cargan(robot):
    with _adultos(robot) as p:
        r = p.relacion("lucia")
        r.pop("intima", None)
        r["intima"] = "roto"                                        # unos datos raros no rompen nada
        assert noches.intima(r) == {"sabe": {}, "probadas": {}, "deseos": []}
        d = p.a_dict()
        for rel in d.get("relaciones", {}).values():
            rel.pop("intima", None)
        p.cargar_dict(json.loads(json.dumps(d)))
        assert noches.gustos_txt(p, "lucia", p.persona_social("lucia")).startswith("Aún no sabes")
