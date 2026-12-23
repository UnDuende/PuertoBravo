"""Subsistemas y estados: cómo se añade una mecánica nueva desde la 1.8.5 (issue 102).

La norma del proyecto, desde la 1.8.5:

1. Ninguna mecánica nueva se añade como otra clase base de Partida (otro «mixin»). Cada una es un subsistema: un objeto
   con su propio código y unos pocos métodos públicos, que vive en p.sis.<nombre>. La partida lo crea al empezar y él se
   apunta a los eventos que le interesan (p.eventos, en eventos.py). Para hablar con otro, lo llama por p.sis.<nombre>.
2. Lo que una mecánica guarda del jugador no se añade suelto a Jugador: va en un Estado, un objeto pequeño que vive en
   j.<nombre> y sabe pasarse a la partida guardada y leerse de ella, también de las partidas antiguas.
3. Ningún archivo de juego/ pasa de 2000 líneas; los que ya pasaban no crecen. Para partir uno, herramientas/partir_modulo.py.

pruebas/test_arquitectura.py comprueba las tres cosas. Las mecánicas antiguas se pasan a este modelo cuando haya que
tocarlas de todas formas; la primera fue la lotería (loteria.py y estado_loteria.py).

Para añadir un subsistema:

    from .subsistemas import Subsistema, registrar

    @registrar
    class MiCosa(Subsistema):
        nombre = "mi_cosa"                      # se usa como p.sis.mi_cosa

        def conectar(self, eventos):
            eventos.escuchar("dia_nuevo", self._al_dia)

        def _al_dia(self, dia):
            ...                                 # self.p es la partida; self.j, el jugador de ahora

y se añade el módulo a MODULOS, aquí abajo, para que la partida lo cargue.
"""

# Los módulos que traen subsistemas: la partida los importa al empezar, y cada uno se apunta con @registrar.
MODULOS = ("loteria", "presente_pausa", "ventanillas", "desarme", "votar", "bano", "muelle_gente", "esquiva",
           "joyas_puestas", "arsenal_banda", "taller_modelos", "ascensos", "avisos_juego", "apagones", "sedes_banda", "seguridad_privada", "instituto",
           "habilidades_mas", "mascotas_mas", "desgaste", "mercado_vivo", "negocios_vida", "mundo_abierto", "novatos", "banda_heridos", "ninera", "ropa_hijos", "clientela", "afluencia", "negocios_mas", "banda_negocios", "banda_viva", "banda_tareas", "banda_encargos", "proteccion_vecinos", "banda_romance", "banda_chofer", "salud", "movil_vivo", "fiestas_mas", "carnes", "oficios_jugados", "deportes", "metas", "alquileres", "familia_prota", "vigia", "reglas", "robo_casas", "bajos_fondos", "tratos_hampa", "heridas", "combate_mas", "vehiculos_mas", "negocios_vivos", "pesca_mas", "acuicultura", "conservera", "bosque", "silvicultura", "litoral", "criptas", "ring_calle", "ciudad_mas", "vida_mas", "mundo_vida", "sonido_mas", "historia_mas", "adultos_ciudad", "noqueo",
           "calle_ausencia", "agente_servicio", "policia_equipo", "patrulla_ordenes", "academia_policia", "policia_dureza", "carretera", "contrabando_pesado", "parque_rampas", "contenido_red",
           "suenos_noche", "voluntad", "tiempo_real", "palmares", "clasif_partida", "llamar_encargado", "torre",
           "coche_funebre", "sepulturero", "carpinteria_ataudes", "funeraria_propia", "mercado_precios", "alcaldia_red",
           "arsenal_red", "golpes_red", "jurisdiccion", "marli",
           "plantilla_oficina", "licitaciones", "charla_pasajeros", "puesto_mercado",
           "emergencias", "juicios_orales", "informante", "vida_civica", "estilos", "gestion_locales", "produccion_legal",
           "adicciones_pareja", "pareja_complice", "conocidos_mas", "padrinos", "pareja_altibajos", "pareja_banda",
           "radio_propia", "naturaleza", "casa_encargo", "coaliciones", "asociacion_bandas", "prestigio_vivo", "grada", "sucesos_entorno",
           "periodismo", "furgon_blindado", "sucesos_volante", "agresion_social", "policia_pruebas", "patrulla_operacion",
           "embarazo_imprevisto", "amistades", "agronomia", "sanidad_cultivos", "huerto", "agroindustria", "registro_productos", "certificacion_campo", "agua_campo", "despensa_campo", "encargos_caza", "rastreo_caza", "caza_mayor", "caza_furtiva",
           "ganaderia", "ganado_aprovecha", "apicultura", "riesgos_campo", "campo_vida", "campo_conflictos", "campo_crimen",
           "maquinaria_campo", "servicios_rurales", "emergencias_campo",      # la maquinaria de la granja; el voluntariado y las emergencias del pueblo
           "sucesos_fases", "acciones_lugar",      # lo que dura varios días, y las acciones de los sitios escritas en los datos
           "farmacia_clinica",      # el botiquín y las medicinas, encima de la salud
           "peinado", "ropa_usada", "plazos_fijos",      # peinarse, y la ropa gastada: renovarla, arreglarla, tirarla o donarla
           "dinero_movimientos",      # los últimos movimientos de tu dinero
           "avisar", "por_contestar", "donde_tengo",      # los niveles de los avisos del móvil, lo que espera tu respuesta y dónde tienes cada cosa
           "encargos_red",      # los encargos con depósito entre jugadores de un servidor
           "cesta_ropa", "casa_limpia", "puerta_sucio", "ventanilla_comida",      # la cesta de la ropa, limpiar la casa, ir con mala pinta y la comida desde el coche
           "fin_cita", "vida_en_casa", "prision_fuera",      # cómo acaba una cita, la vida en casa con los hijos y lo tuyo mientras estás en la cárcel
           "avisos_voz",      # hablar menos y decir antes lo que importa
           "descarga_obra",      # descargar los materiales en tu obra con la X
           "aviso_pendientes", "fijar_filtro", "helicoptero_ataque", "cielo_ambiente", "nombres_gente", "gente_conocida",      # la calle, la policía y el cielo
           )

_CLASES = []


def registrar(cls):
    """Decorador: apunta la clase para que cada partida tenga uno de estos en p.sis."""
    if not getattr(cls, "nombre", ""):
        raise ValueError(f"{cls.__name__} necesita un nombre")
    if any(c.nombre == cls.nombre and c is not cls for c in _CLASES):
        raise ValueError(f"Ya hay un subsistema llamado {cls.nombre}")
    if cls not in _CLASES:
        _CLASES.append(cls)
    return cls


def clases():
    import importlib
    for m in MODULOS:
        importlib.import_module("juego." + m)
    return list(_CLASES)


class Subsistema:
    """Una mecánica del juego, con su código aparte de Partida."""
    nombre = ""

    def __init__(self, p):
        self.p = p

    @property
    def j(self):
        return self.p.j                          # siempre el de ahora: al cambiar de protagonista, la partida cambia de jugador

    def conectar(self, eventos):
        """Apúntate aquí a los eventos que te interesan."""


class Sistemas:
    """p.sis: los subsistemas de una partida, por su nombre."""

    def __init__(self, p, eventos):
        self._todos = []
        for cls in clases():
            s = cls(p)
            setattr(self, cls.nombre, s)
            self._todos.append(s)
            s.conectar(eventos)

    def __iter__(self):
        return iter(self._todos)


class Estado:
    """Lo que una mecánica guarda del jugador, en j.<nombre>.

    CAMPOS dice cada atributo con su clave en la partida guardada y su valor de una partida nueva. En el archivo se guarda
    con esas mismas claves, sueltas dentro de "jugador", como antes de la 1.8.5: así las partidas y los personajes de los
    servidores se leen igual con cualquier versión del juego."""
    CAMPOS = ()                                  # ((atributo, clave en el guardado, valor inicial), ...)

    def __init__(self):
        import copy
        for atributo, _, inicial in self.CAMPOS:
            setattr(self, atributo, copy.deepcopy(inicial))

    def a_dict(self):
        return {clave: getattr(self, atributo) for atributo, clave, _ in self.CAMPOS}

    def de_dict(self, d):
        """Lee lo suyo de la partida guardada; lo que no esté, se queda como en una partida nueva."""
        for atributo, clave, _ in self.CAMPOS:
            if clave in d:
                setattr(self, atributo, d[clave])

    def claves(self):
        return [clave for _, clave, _ in self.CAMPOS]
