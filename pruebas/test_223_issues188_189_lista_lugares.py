"""Los grupos de la lista de lugares, la L (issues 188 y 189).

- 189: todos los tipos de lugar del juego salen en algún grupo de tipos (también los de la 1.8.6 y la 1.8.7, las sedes de
  las bandas, la casa de tu pareja y las obras), las pescaderías y las tabernas van con las tiendas y la comida, el
  hospital tiene su grupo de salud, el tren, el tranvía y los aviones van en Viajes, y lo que no encaja en ningún grupo
  sale en Otros lugares, que solo aparece cuando tiene algo.
- 188: los grupos están en los datos (categorias_lugar en vida.json), con su ámbito: un mod añade un grupo, pone sus tipos
  en uno, quita otro en su localidad, y la lista de cada localidad usa los suyos. Los grupos de siempre van en el mismo
  orden y con el mismo nombre (menos Ocio y Viajes, que ahora nombran lo que llevan).
"""
import pygame
import pytest

from juego import ambito, categorias_lugar as CL, menus_juego, tipos_lugar
from juego import mundo as M

# Los tipos que no están en los mapas de los datos: los crea el juego al jugar (constructor.py, mudanza.py, sedes_banda.py).
TIPOS_DEL_JUEGO = {"solar", "urbanismo", "inmobiliaria", "materiales", "obra_ajena", "edificio_ajeno", "casa_pareja", "sede_banda", "base_rival"}
# Los de siempre, en su orden; Ocio y Viajes cambian de nombre porque ahora llevan las ferias, los clubes, el tren y los aviones.
ANTES = ["Todos los lugares", "Mis casas y negocios", "Sin visitar", "Tiendas y comida", "Armerías", "Talleres y desguace", "Casas y negocios en venta",
         "Servicios: hospital, comisaría y taxi", "Ocio: casino, carreras, ferias y clubes", "Tiempo libre: bolera, deporte, apuestas y caza",
         "Monumentos y sitios de interés", "Viajes: carreteras, autobuses, trenes, tranvías, aviones y embarcaderos",
         "Bancos, gimnasios, cines y otros servicios", "Negocios del crimen: nave, almacén y taller", "Obras: parcelas, urbanismo y materiales"]
NUEVOS = ["Salud: hospitales y farmacias", "Todas las casas y negocios, tuyos o no", "Trabajo, estudios y ayuda: empleo, academias, ONG y protectoras",
          "Bajos fondos: escondites, trastiendas y bandas"]
# Los que solo salían en Todos los lugares (la tabla de la issue 189), y dónde van ahora.
OCULTOS = {"ong": "trabajo_ayuda", "negocio": "casas", "tranvia": "viajes", "academia": "trabajo_ayuda", "casa": "casas", "feria": "ocio",
           "empleo": "trabajo_ayuda", "club": "ocio", "tren": "viajes", "protectora": "trabajo_ayuda", "aeropuerto": "viajes", "helipuerto": "viajes",
           "casa_pareja": "casas", "tesoro": "tiempo_libre", "proveedor": "bajos_fondos", "escondite": "bajos_fondos", "ring": "tiempo_libre",
           "galeria": "tiempo_libre"}


class _Lugar:
    def __init__(self, tipo, ident="x", **d):
        self.tipo, self.id, self.d = tipo, ident, dict(d, tipo=tipo, id=ident)

    def get(self, k, defecto=None):
        return self.d.get(k, defecto)


class _J:
    propiedades, visitados = set(), set()


class _P:
    j = _J()


class _Mapa:
    def __init__(self, ident, epoca=None, perfil=None):
        self.id, self.epoca, self.perfil = ident, epoca, perfil


@pytest.fixture(scope="module")
def datos():
    """Los datos del juego como vienen, con los mods de serie (los mismos que carga pruebas/conftest.py al empezar)."""
    return M.cargar_datos()


def _grupos(cats, l):
    return {c["id"] for c in cats if not CL.filtro(c) and CL.en(_P(), c, l, cats)}


def _tipos_de_los_mapas(d):
    return {str(l["tipo"]) for c in d["mapas"] if isinstance(c, dict) for l in c.get("lugares") or [] if isinstance(l, dict) and l.get("tipo")}


def test_cada_tipo_de_lugar_del_juego_sale_en_algun_grupo_de_tipos(datos):
    cats = CL.para(datos)
    todos = set(tipos_lugar.TIPOS_DE_SERIE) | TIPOS_DEL_JUEGO | _tipos_de_los_mapas(datos)
    de_mod = {t["tipo"]: t.get("categoria") for t in datos["tipos_lugar"]}           # un tipo de un mod dice él mismo su grupo
    assert set(de_mod.values()) <= {c["id"] for c in cats}
    sin = sorted(t for t in todos if not _grupos(cats, _Lugar(t)) and not de_mod.get(t))
    assert not sin, f"Estos tipos de lugar no salen en ningún grupo de la lista de lugares (data/datos/vida.json, categorias_lugar): {sin}"


@pytest.mark.parametrize("tipo, grupo", sorted(OCULTOS.items()))
def test_los_que_solo_salian_en_todos_tienen_su_grupo(datos, tipo, grupo):
    assert grupo in _grupos(CL.para(datos), _Lugar(tipo))


def test_los_servicios_van_donde_toca(datos):
    cats = CL.para(datos)
    for t in ("pescaderia", "taberna"):
        assert "tiendas" in _grupos(cats, _Lugar(t)) and "otros_servicios" not in _grupos(cats, _Lugar(t))
    assert {"salud", "servicios"} <= _grupos(cats, _Lugar("hospital"))
    assert {"salud", "tiendas"} <= _grupos(cats, _Lugar("farmacia"))
    assert _grupos(cats, _Lugar("comisaria")) == {"servicios"}
    for t in ("salida", "estacion", "embarcadero", "muelle", "nautica", "tren", "tranvia", "aeropuerto", "helipuerto"):
        assert "viajes" in _grupos(cats, _Lugar(t)), t


def test_los_grupos_de_siempre_van_en_su_orden_y_los_nuevos_detras(datos):
    nombres = [c["nombre"] for c in CL.para(datos)]
    assert nombres == ANTES + NUEVOS + ["Otros lugares"]


def test_lo_que_no_encaja_va_en_otros_lugares(datos):
    cats = CL.para(datos)
    otros = next(c for c in cats if c["id"] == "otros")
    raro = _Lugar("tipo_que_nadie_conoce")
    assert not CL.clasificado(raro, cats) and CL.en(_P(), otros, raro, cats)
    assert not CL.en(_P(), otros, _Lugar("tienda"), cats)


def test_un_mod_pone_su_tipo_en_un_grupo_y_añade_otro_en_su_localidad(datos):
    base = list(ambito.completa(datos, CL.SECCION))
    d = {CL.SECCION: base + [
        {"id": "salud", "tipos": ["botica"], "mapas": ["villa_1880"]},                     # en su localidad, se suma al grupo del juego
        {"id": "diligencias", "nombre": "Diligencias del oeste", "orden": 125, "tipos": ["diligencia"], "mapas": ["villa_1880"]},
        {"id": "viajes", "oculta": True, "epocas": [1880]}],                               # en 1880 no hay trenes ni aviones
        "tipos_lugar": [{"tipo": "biblioteca_1880", "menu": "biblioteca"},
                        {"tipo": "cantina", "menu": "bar", "categoria": "bajos_fondos"}]}
    hoy, oeste = _Mapa("puerto_bravo"), _Mapa("villa_1880", epoca=1880)
    aqui, alla = CL.para(d, hoy), CL.para(d, oeste)
    assert [c["nombre"] for c in aqui][:len(ANTES)] == ANTES and "diligencias" not in {c["id"] for c in aqui}
    ids = [c["id"] for c in alla]
    assert "viajes" not in ids and ids[ids.index("monumentos") + 1:ids.index("monumentos") + 3] == ["diligencias", "otros_servicios"]
    assert "salud" in _grupos(alla, _Lugar("botica")) and "salud" not in _grupos(aqui, _Lugar("botica"))
    assert next(c for c in alla if c["id"] == "salud")["nombre"] == "Salud: hospitales y farmacias" and "hospital" in CL.tipos(next(c for c in alla if c["id"] == "salud"))
    # Los tipos que declara un mod: el de su menú, o el grupo que dice
    lib, can = _Lugar("biblioteca_1880"), _Lugar("cantina")
    tipos_lugar.aplicar({"m": type("Mapa", (), {"id": "villa_1880", "epoca": 1880, "perfil": None, "lugares": {"a": lib, "b": can}})()}, d)
    assert lib.tipo_mod == "biblioteca_1880" and {"monumentos", "trabajo_ayuda"} <= _grupos(alla, lib)
    assert can.tipo == "bar" and _grupos(alla, can) == {"bajos_fondos"}
    # Y el propio lugar puede decir su grupo
    assert _grupos(aqui, _Lugar("tienda", categoria="salud")) == {"salud"}


def test_se_avisa_de_un_grupo_que_no_existe(datos):
    d = {CL.SECCION: [{"id": "x", "nombre": "X", "filtro": "raro"}, {"id": "y", "nombre": "Y"}],
         "tipos_lugar": [{"tipo": "cantina", "menu": "bar", "categoria": "no_hay"}],
         "mapas": [{"id": "m", "lugares": [{"id": "l1", "nombre": "La uno", "tipo": "tienda", "categoria": "tampoco"}]}]}
    avisos = " ".join(CL.revisar(d))
    assert "raro" in avisos and "«y»" in avisos and "no_hay" in avisos and "La uno" in avisos
    assert not CL.revisar({CL.SECCION: datos[CL.SECCION], "mapas": datos["mapas"], "tipos_lugar": datos["tipos_lugar"]})


def _textos(robot):
    return [o.texto if isinstance(o.texto, str) else o.texto() for o in robot.app.pila[-1].opciones]


def test_la_lista_de_lugares_del_juego(robot):
    p = robot.nueva_partida()
    p.mision = p.trabajo = None
    menus_juego.lista_lugares(p)
    textos = _textos(robot)
    assert textos[:len(ANTES) + len(NUEVOS)] == ANTES + NUEVOS and "Otros lugares" not in textos
    # Trabajo, estudios y ayuda lleva la oficina de empleo, que antes solo salía en Todos los lugares
    robot.app.pila[-1].i = textos.index(NUEVOS[2])
    robot.tecla(pygame.K_RETURN)
    assert any("Oficina de empleo" in t for t in _textos(robot))
    robot.tecla(pygame.K_ESCAPE)
    robot.tecla(pygame.K_ESCAPE)
    # Un lugar de un tipo que nadie conoce: sale Otros lugares, con él dentro
    raro = M.Lugar({"id": "prueba_raro", "nombre": "Caseta misteriosa", "tipo": "tipo_que_nadie_conoce", "xy": [p.j.x + 5, p.j.y]}, p.mundo)
    p.mundo.lugares[raro.id] = raro
    try:
        menus_juego.lista_lugares(p)
        textos = _textos(robot)
        assert textos[len(ANTES) + len(NUEVOS)] == "Otros lugares"
        robot.app.pila[-1].i = textos.index("Otros lugares")
        robot.tecla(pygame.K_RETURN)
        assert [t for t in _textos(robot) if not t.startswith("Volver")][0].startswith("Caseta misteriosa")
        robot.tecla(pygame.K_ESCAPE)
        robot.tecla(pygame.K_ESCAPE)
        # Con la opción, cada grupo dice cuántos lugares tiene
        p.cfg["cuenta_lugares"] = True
        menus_juego.lista_lugares(p)
        textos = _textos(robot)
        assert textos[0] == f"Todos los lugares, {len(p.mundo.lugares)}" and "Otros lugares, 1" in textos
    finally:
        p.cfg["cuenta_lugares"] = False
        p.mundo.lugares.pop(raro.id, None)
