"""La norma de arquitectura del proyecto, desde la 1.8.5 (issue 102). Está explicada en juego/subsistemas.py, en
CONTRIBUTING.md y en el README.

1. Partida no gana clases base: lo nuevo es un subsistema (p.sis.<nombre>), no otro mixin.
2. Jugador no gana atributos sueltos: lo que guarda una mecánica nueva va en un Estado (j.<nombre>).
3. Ningún archivo de juego/ ni de servidor/ pasa de 2000 líneas; los que ya pasaban no crecen. Y ninguna línea es más
   larga que la más larga de hoy en cada carpeta.
4. Los subsistemas y los eventos están bien apuntados.

Si una de estas pruebas falla por algo nuevo, no se cambia la lista de aquí: se hace como dice la norma."""
import glob
import os
import re

from juego import eventos, subsistemas
from juego.entidades import Jugador
from juego.partida import Partida

# Las 102 clases base que tenía Partida al aprobarse la norma. Se pueden quitar (al pasarlas a subsistemas); no añadir.
BASES_PARTIDA = {
    "Acrobacias", "Adultos", "Agenda", "Agente", "Aliento", "Alquiler", "Amenazas", "Astillero", "Atracos", "AyudasJuego", "Azar",
    "BandaPropia", "Biblioteca", "Bolsa", "Calle", "Capo", "Ceder", "Charla", "Combate", "Combustible", "Compra", "Conduccion",
    "Conspiraciones", "Contratos", "Convivencia", "CrimenMemoria", "Defensa", "Destinos", "Detenidos", "Divorcio", "Domicilio",
    "EnLinea", "Escolta", "Escuelas", "Espectaculos", "Estadio", "Extras", "Extras2", "Extras3", "Familia", "FamiliaPeligro",
    "ForoBanda", "Funeraria", "Golpes", "GolpesOficios", "GruposCiudad", "Guerra", "Honrado", "Iglesias", "Imperio", "Intimidad",
    "Justicia", "Limpieza", "Marcadores", "Mascotas", "Mente", "MercadoSemana", "MisVehiculos", "Misiones", "Mochila", "Motos",
    "Mudanza", "MundoCuenta", "Museos", "Necesidades", "Online", "Orientacion", "Pactos", "Pasajeros", "Pecios", "Persecucion",
    "Poder", "PoliciaGolpes", "Politica", "PruebasCrimen", "Reacciones", "Realismo", "Recompensas", "Reconquista", "Rivales",
    "RoboGuardias", "Rumores", "SocialForo", "SocialRed", "Suplantacion", "Tactica", "TallerRed", "Talleres", "Testigos",
    "Torneos", "Trabajos", "TrabajosMundo", "Trucos", "Tuneo", "Universidad", "VehiculosCalle", "Vida", "VidaProtagonista",
    "VidaSigue", "Vigilancia", "Volante", "Vuelo",
}

# Los atributos sueltos de Jugador al aprobarse la norma (sin los cuatro de la lotería, que ya están en j.loteria).
ATRIBUTOS_JUGADOR = {
    "x", "y", "rumbo", "salud", "salud_max", "mapa", "banco", "barcos", "barco_actual", "pescado", "loteria", "ropa", "calzado",
    "vestuario", "walkman", "accesorios", "guardaespaldas", "hab", "logros", "marcadores", "agenda", "agenda_vistos", "perro",
    "perro_hambre", "perro_confianza", "perro_en_casa", "perro_raza", "perro_adiestra", "cobro_negocios", "cajas", "animo",
    "personaje", "nombre", "apellido", "genero", "muebles", "voz", "nombre_dicho", "ciudadania", "jornada_dia", "curso_dia",
    "voluntario_dia", "reputacion", "relaciones", "turnos_escena", "ocultos_social", "conocidos", "intimos", "its", "semilla",
    "hambre", "sueno", "sed", "suciedad", "carne_puntos", "cargos_helicoptero", "pareja", "sustancias", "efectos", "adiccion",
    "ultima_dosis", "territorios", "barrios_banda", "banda", "banda_nombre", "alias", "cajero_ingresos", "laboratorios",
    "material", "ciclo", "amenaza", "oferta_pacto", "pacto_hasta", "redada", "rep_bandas", "foco", "dia_nevera", "acciones",
    "coste_acciones", "bolsa_ayer", "bolsa_noticias", "bolsa", "gimnasio_dia", "blindaje", "dinero", "armas", "arma", "objetos",
    "puntos_busqueda", "estrellas", "veh", "agachado", "t_ataque", "propiedades", "garajes", "casetes", "visitados",
    "barrios_vistos", "recordado", "pedido", "locales_vetados", "proveedores", "represalias", "banda_gente", "saltos",
    "paracaidas", "paracaidismo", "retos", "pecios", "equipo_buceo", "estadio", "universidad", "biblioteca", "oficios", "museo",
    "cementerio", "familia", "cesiones", "trucos", "vida_prot", "banda_propia", "espectaculos", "talleres", "mundo_cuenta",
    "mascotas", "social_foro", "foro_banda", "familia_peligro", "portatil", "caos", "cafeina", "joyeria", "constructor",
    "golpes_oficios", "poder", "mente", "mesa", "crimen", "explorado", "justicia", "iglesia", "tactica", "lesion", "limpieza",
    "hangares", "tributos", "tratos", "banda_paga", "deposito_hoy", "casino_hoy", "gestor_pend", "alquiladas", "quedadas",
    "mochila", "mochila_grande", "almacen", "desguace", "seguro_desde", "seguro_pend", "convive", "convive_casa",
    "convive_desde", "convive_hoy", "peticion_pareja", "mudanza", "despensa", "encima", "cocina_practica", "reconquista",
    "antecedentes", "contrato", "titulos", "locales", "empresa", "creditos", "honra", "policia", "imperio", "cortos",
    "bolsa_golpes", "caza", "caza_hechos", "arma_guardada", "baul_epoca", "ocio", "stats",
}

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))     # las rutas, desde aquí: valen se lance desde donde se lance
CARPETAS = ("juego", "servidor")

MAX_LINEAS = 2000
# Los archivos que ya pasaban de MAX_LINEAS, con las líneas que tenían: no pueden crecer. Al partirlos, se bajan.
# No se suben para hacer sitio: un arreglo en uno de estos archivos se hace sacando antes algo a otro módulo.
GRANDES = {
    "juego/partida.py": 3106,
    "juego/enlinea.py": 2777,
    "juego/alcaldia.py": 2326,
    "juego/constructor.py": 2047,
    "juego/menus_taller.py": 2017,
    "juego/honrado.py": 2015,
    "servidor/nucleo.py": 3575,
}

# La línea más larga de cada carpeta al poner la norma (issue 126, D4): no se pasa. Una línea muy larga es otra forma de
# meter más en un archivo sin que lo vea el tope de líneas.
MAX_ANCHO = {"juego": 1213, "servidor": 236}


def test_partida_no_gana_clases_base():
    nuevas = {b.__name__ for b in Partida.__bases__} - BASES_PARTIDA
    assert not nuevas, (f"Clases base nuevas en Partida: {sorted(nuevas)}. Desde la 1.8.5 una mecánica nueva es un subsistema "
                        "(juego/subsistemas.py), no otro mixin.")


def test_jugador_no_gana_atributos_sueltos():
    j = Jugador()
    sueltos = {k for k, v in vars(j).items() if not isinstance(v, subsistemas.Estado)}
    nuevos = sueltos - ATRIBUTOS_JUGADOR
    assert not nuevos, (f"Atributos nuevos en Jugador: {sorted(nuevos)}. Desde la 1.8.5 lo que guarda una mecánica nueva va en "
                        "un Estado (juego/subsistemas.py), en j.<nombre>.")


def test_los_estados_del_jugador_se_guardan_y_se_leen():
    j = Jugador()
    estados = {k: v for k, v in vars(j).items() if isinstance(v, subsistemas.Estado)}
    assert "loteria" in estados
    claves = [c for e in estados.values() for c in e.claves()]
    assert len(claves) == len(set(claves)), "Dos estados usan la misma clave"
    d = j.a_dict()
    for nombre, e in estados.items():
        assert nombre not in d, f"{nombre} se guarda con sus claves sueltas, no como objeto"
        for c in e.claves():
            assert c in d and c not in vars(j), c          # la clave no choca con un atributo suelto
    otro = Jugador()
    otro.de_dict(d)
    assert otro.a_dict() == d


def _archivos(carpeta):
    rutas = sorted(glob.glob(os.path.join(RAIZ, carpeta, "*.py")))
    assert rutas, f"No hay archivos en {carpeta}/: la prueba no miraría nada"
    return [(f"{carpeta}/{os.path.basename(r)}", r) for r in rutas]


def test_ningun_archivo_crece_de_la_cuenta():
    malos = []
    for carpeta in CARPETAS:
        for nombre, ruta in _archivos(carpeta):
            with open(ruta, encoding="utf-8") as f:
                n = sum(1 for _ in f)
            tope = GRANDES.get(nombre, MAX_LINEAS)
            if n > tope:
                malos.append(f"{nombre}: {n} líneas, tope {tope}")
    assert not malos, ("Archivos demasiado grandes: " + "; ".join(malos)
                       + ". Pártelos por responsabilidad con herramientas/partir_modulo.py.")


def test_ninguna_linea_pasa_del_ancho_de_hoy():
    malos = []
    for carpeta in CARPETAS:
        for nombre, ruta in _archivos(carpeta):
            with open(ruta, encoding="utf-8") as f:
                for i, linea in enumerate(f, 1):
                    ancho = len(linea.rstrip("\r\n"))
                    if ancho > MAX_ANCHO[carpeta]:
                        malos.append(f"{nombre}:{i} ({ancho} caracteres)")
    assert not malos, (f"Líneas más largas que el tope de su carpeta {MAX_ANCHO}: " + "; ".join(malos)
                       + ". Pártelas, o saca los textos a los datos.")


def test_los_grandes_de_la_lista_siguen_existiendo_y_pasando_del_tope():
    # Si uno se parte y baja de MAX_LINEAS, se quita de GRANDES; si baja algo, se baja su tope: así no vuelve a crecer.
    for nombre, tope in GRANDES.items():
        ruta = os.path.join(RAIZ, nombre)
        assert os.path.exists(ruta), nombre
        with open(ruta, encoding="utf-8") as f:
            n = sum(1 for _ in f)
        assert n > MAX_LINEAS, f"{nombre} ya no pasa de {MAX_LINEAS}: quítalo de GRANDES"


def test_los_subsistemas_estan_en_cada_partida(robot):
    p = robot.nueva_partida()
    clases = subsistemas.clases()
    assert clases and len({c.nombre for c in clases}) == len(clases)
    for c in clases:
        s = getattr(p.sis, c.nombre)
        assert isinstance(s, c) and s.p is p and s.j is p.j
    assert p.sis.loteria in list(p.sis)


def test_los_eventos_que_se_emiten_estan_explicados():
    doc = eventos.__doc__
    usados = set()
    for _, ruta in _archivos("juego"):
        with open(ruta, encoding="utf-8") as f:
            usados |= set(re.findall(r"eventos\.emitir\(\"(\w+)\"", f.read()))
    assert usados, "No se emite ningún evento"
    sin = [e for e in sorted(usados) if not re.search(rf"^\s+{e}\s", doc, re.M)]
    assert not sin, f"Eventos sin explicar en juego/eventos.py: {sin}"


def test_lo_que_sale_de_un_modulo_partido_es_lo_mismo_en_los_dos():
    """Al partir un módulo, el original vuelve a importar lo que sacó. Si alguien cambiara una de esas variables en el
    original (menus_juego.X = ...), el módulo nuevo seguiría con la de antes sin avisar. Por eso lo que se cambia desde
    fuera vive en un solo sitio: la carpeta de las partidas, en menus_partidas.CARPETA, y menus_juego no la tiene."""
    import importlib
    from juego import menus_juego, sintesis
    for original, nuevos in ((menus_juego, ("menus_partidas", "menus_ajustes", "menus_opciones", "menus_movil", "menus_lugar")),
                             (sintesis, ("sintesis_base", "sintesis_ciudad", "sintesis_calle", "sintesis_epocas", "sintesis_vida",
                                         "sintesis_social", "sintesis_ocio"))):
        for n in nuevos:
            m = importlib.import_module("juego." + n)
            for nombre, valor in vars(m).items():
                if nombre in vars(original) and not nombre.startswith("__") and getattr(valor, "__module__", m.__name__) == m.__name__:
                    assert vars(original)[nombre] is valor, f"{original.__name__}.{nombre} ya no es {n}.{nombre}"
    assert not hasattr(menus_juego, "CARPETA"), "La carpeta de las partidas se cambia en menus_partidas.CARPETA"


def test_el_bus_de_eventos():
    ev = eventos.Eventos()
    oido = []

    def a(**d):
        oido.append(("a", d))

    def b(**d):
        oido.append(("b", d))
    ev.escuchar("x", a)
    ev.escuchar("x", b)
    ev.escuchar("x", a)                                       # dos veces la misma: cuenta una
    ev.emitir("x", n=1)
    ev.dejar("x", a)
    ev.emitir("x", n=2)
    ev.emitir("nadie")                                        # sin nadie escuchando, no pasa nada
    assert oido == [("a", {"n": 1}), ("b", {"n": 1}), ("b", {"n": 2})]


def test_la_loteria_de_una_partida_antigua_se_lee_igual():
    """Antes de la 1.8.5 la lotería eran cuatro atributos sueltos y «loteria» un número sin uso. Se guarda igual que
    entonces, para que cualquier versión del juego y cualquier servidor lo lean, y se lee a j.loteria."""
    vieja = {"loteria": 0, "boletos": [{"n": "04712", "sorteo": 3, "donde": "x"}], "lot_bote": 23000, "lot_ultimo": 2, "lot_botes": {"2": 21000},
             "dinero": 77}
    j = Jugador()
    j.de_dict(vieja)
    assert isinstance(j.loteria, subsistemas.Estado)
    assert (j.loteria.boletos, j.loteria.bote, j.loteria.ultimo, j.loteria.botes, j.dinero) == (vieja["boletos"], 23000, 2, {"2": 21000}, 77)
    d = j.a_dict()
    assert "loteria" not in d and (d["boletos"], d["lot_bote"], d["lot_ultimo"], d["lot_botes"]) == (vieja["boletos"], 23000, 2, {"2": 21000})
    # sin las claves, se queda lo que había (como con todo lo demás de Jugador.de_dict)
    j.de_dict({"dinero": 5})
    assert j.loteria.bote == 23000 and j.dinero == 5
    # los nombres antiguos siguen valiendo, y escriben en j.loteria
    j.lot_bote += 1
    j.boletos = []
    assert j.loteria.bote == 23001 and j.loteria.boletos == [] and "lot_bote" not in vars(j) and "boletos" not in vars(j)


def test_la_loteria_escucha_el_reloj_y_el_dia_nuevo_avisa(robot):
    p = robot.nueva_partida()
    assert p.sis.loteria._al_tiempo in p.eventos.oyentes("tiempo")
    dias = []
    p.eventos.escuchar("dia_nuevo", lambda dia: dias.append(dia))
    hoy = p.dia
    p.pasar_horas(24)
    assert dias == [hoy + 1] and p.dia == hoy + 1
