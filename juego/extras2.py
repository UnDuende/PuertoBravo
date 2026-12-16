"""Segunda ampliación: habilidades, logros, eventos callejeros, encargos repetibles y noticias."""
from .i18n import tr
from . import presente_pausa
import math
import random

from . import gente as G, vuelo
from . import mundo as M
from . import ambito, epocas, inicio_personaje, mochila, noqueo, sucesos_entorno
from .entidades import Objeto, Persona

HABILIDADES = {
    "conduccion": (tr("Conducción"), tr("Cada nivel sube un uno por ciento la velocidad máxima y reduce los daños de tu vehículo.")),
    "punteria": (tr("Puntería"), tr("Cada nivel sube tu probabilidad de acertar.")),
    "resistencia": (tr("Resistencia"), tr("Cada nivel te hace correr más y recibir menos daño.")),
    "pesca": (tr("Pesca"), tr("Cada nivel hace que piquen antes y que tus capturas valgan más.")),
}

def _decision_posible(p, m):
    """¿Puede valer todavía esta misión con lo que has decidido? Lo que aún no has decidido, puede."""
    from .misiones import pares_cruce
    dec = p.decisiones
    clave = m.get("si_clave")
    if clave and isinstance(dec.get(clave), dict) and dec[clave].get("opcion") != int(m.get("si_opcion", 1)):
        return False
    pares = pares_cruce(m.get("si_cruce"))
    if pares:
        si = sum(1 for c, o in pares if isinstance(dec.get(c), dict) and dec[c].get("opcion") == o)
        abiertas = sum(1 for c, o in pares if not isinstance(dec.get(c), dict))
        minimo, maximo = m.get("si_cruce_min"), m.get("si_cruce_max")
        if minimo is None and maximo is None:
            minimo = len(pares)
        if minimo is not None and si + abiertas < int(minimo):
            return False
        if maximo is not None and si > int(maximo):
            return False
    return True


def misiones_por_hacer(p):
    """Las misiones que te quedan y que todavía puedes jugar: ni cerradas por una decisión (la tuya o la de una misión que
    piden antes), ni de adultos sin la opción, ni de las que solo se juegan sin conexión estando en un servidor. El logro
    de completarlas todas pedía antes tantas como hay, y eso no se puede: cada decisión cierra una rama (1.8.4)."""
    from .misiones import grupos_alguna
    hechas = set(p.completadas)
    por_id = {m["id"]: m for m in p.datos["misiones"]}
    servidor = bool(getattr(p, "en_servidor", False))
    sin_conexion = set(M.solo_sin_conexion(p.datos, "misiones")) if servidor else set()
    memo = {}

    def posible(mid, pila=()):
        if mid in hechas:
            return True
        if mid in memo:
            return memo[mid]
        m = por_id.get(mid)
        if m is None or mid in pila:
            return False
        ok = ((p.cfg["adultos"] or not m.get("adultos")) and m.get("lugar") in p.lugares and _decision_posible(p, m)
              and inicio_personaje.vale_mision(p, m)
              and not (servidor and (mid in sin_conexion or m.get("honrada"))))
        ok = ok and all(posible(r, pila + (mid,)) for r in m.get("requiere", []))
        ok = ok and all(any(posible(r, pila + (mid,)) for r in g) for g in grupos_alguna(m.get("requiere_alguna")))
        memo[mid] = ok
        return ok
    return [m for m in p.datos["misiones"] if m["id"] not in hechas and posible(m["id"])]


MODELOS_ENCARGO = ["sedan", "deportivo", "todoterreno", "furgoneta", "moto", "descapotable", "pickup", "utilitario", "buggy", "limusina"]
ARENA = "arena"                  # el pabellón de los combates del gimnasio (data/datos/mapas/arena.json)
ARENA_RING = "arena_ring"
SALIDA_RECINTO = {"galeria_tiro": "club_tiro", "parque_rampas": "pb_parque_rampas"}   # a qué puerta se sale de cada recinto si no se sabe de dónde venías

LOGROS = [
    ("primera", tr("De vuelta a casa"), tr("Completa tu primera misión."), lambda p: len(p.completadas) >= 1),
    ("historia", tr("Ley del asfalto"), tr("Completa la historia principal."), lambda p: "m20" in p.completadas),
    ("todas", tr("Leyenda de la comarca"), tr("Completa todas las misiones que dejan abiertas tus decisiones."), lambda p: bool(p.completadas) and not misiones_por_hacer(p)),
    ("rico", tr("Primer millón de céntimos"), tr("Reúne 10000 euros entre efectivo y banco."), lambda p: p.j.dinero + p.j.banco >= 10000),
    ("millonario", tr("Magnate"), tr("Reúne 250000 euros entre efectivo y banco."), lambda p: p.j.dinero + p.j.banco >= 250000),
    ("casero", tr("Casero"), tr("Ten tres viviendas."), lambda p: sum(1 for i in p.j.propiedades if p.lug(i) and p.lug(i).tipo == "casa") >= 3),
    ("empresario", tr("Empresario"), tr("Ten tres negocios."), lambda p: sum(1 for i in p.j.propiedades if p.lug(i) and p.lug(i).tipo == "negocio") >= 3),
    ("viajero", tr("Trotamundos"), tr("Visita todas las localidades."), lambda p: all(any(b["id"] in p.j.barrios_vistos for b in m.barrios) for m in p.mapas.values() if m.tipo != "recinto")),
    ("explorador", tr("Explorador"), tr("Visita cien lugares."), lambda p: len(p.j.visitados) >= 100),
    ("cartografo", tr("Cartógraf[o|a]"), tr("Visita todos los lugares del juego."), lambda p: len(p.j.visitados) >= sum(1 for l in p.lugares.values() if p.mapas[l.mapa].tipo != "recinto")),
    ("coleccionista", tr("Coleccionista"), tr("Encuentra diez objetos de colección."), lambda p: len(p.j.casetes) >= 10),
    ("completista", tr("Lo tengo todo"), tr("Encuentra todos los objetos de colección."), lambda p: len(p.j.casetes) >= p.total_casetes()),
    ("pescador", tr("Lobo de mar"), tr("Pesca veinticinco peces."), lambda p: p.j.stats.get("peces", 0) >= 25),
    ("capitan", tr("Armador[|a]"), tr("Ten dos barcos."), lambda p: len(p.j.barcos) >= 2),
    ("piloto", tr("Piloto"), tr("Recorre cien kilómetros al volante."), lambda p: p.j.stats["metros_coche"] >= 100000),
    ("caminante", tr("Caminante"), tr("Recorre diez kilómetros a pie."), lambda p: p.j.stats["metros_pie"] >= 10000),
    # la exploración de los barrios (orientacion.py, 1.8.3)
    ("callejero", tr("Te conoces el barrio"), tr("Recorre enteras todas las calles de un barrio."), lambda p: p.expl_completos() >= 1),
    ("callejero_mayor", tr("Callejero andante"), tr("Recorre enteros muchos barrios, de una localidad o de varias."),
     lambda p: p.expl_completos() >= __import__("juego.orientacion", fromlist=["x"]).AJX.entero("barrios_cartografo")),
    ("ladron", tr("Manos rápidas"), tr("Roba veinticinco vehículos."), lambda p: p.j.stats["vehiculos_robados"] >= 25),
    ("taxista", tr("Taxista de toda la vida"), tr("Completa veinte servicios de trabajo."), lambda p: p.j.stats.get("servicios", 0) >= 20),
    ("campeon", tr("[Campeón|Campeona]"), tr("Gana todas las carreras."), lambda p: len(p.j.stats["carreras"]) >= len(p.datos["carreras"])),
    ("boxeador", tr("Guantes de oro"), tr("Gana cinco combates de boxeo."), lambda p: p.j.stats.get("boxeo", 0) >= 5),
    ("sicario", tr("Profesional"), tr("Cumple cinco contratos del tablón."), lambda p: p.j.stats.get("contratos", 0) >= 5),
    ("butron", tr("Butroner[o|a]"), tr("Atraca un banco."), lambda p: p.j.stats.get("atracos", 0) >= 1),
    ("forzudo", tr("En plena forma"), tr("Sube tu salud máxima a 150."), lambda p: p.j.salud_max >= 150),
    ("maestro", tr("Maestría"), tr("Sube una habilidad al nivel diez."), lambda p: any(p.nivel(h) >= 10 for h in HABILIDADES)),
    ("heroe", tr("Buen[|a] vecin[o|a]"), tr("Resuelve diez sucesos callejeros."), lambda p: p.j.stats.get("eventos", 0) >= 10),
    ("arsenal", tr("Arsenal"), tr("Ten quince armas distintas."), lambda p: len(p.j.armas) >= 15),
    ("amigo", tr("Amistad de cuatro patas"), tr("Adopta un perro."), lambda p: bool(p.j.perro)),
    ("jefe", tr("[Jefe|Jefa] de barrio"), tr("Conquista tres territorios."), lambda p: len(p.j.territorios) >= 3),
    ("amo", tr("La comarca es tuya"), tr("Conquista todos los barrios de todas las ciudades."), lambda p: len(p.j.territorios) >= sum(len(m.barrios) for m in p.mapas.values() if m.tipo == "ciudad")),
    ("buzo", tr("Cazatesoros"), tr("Encuentra cinco tesoros buceando o con el detector."), lambda p: p.j.stats.get("tesoros", 0) >= 5),
    ("memoria", tr("Memoria de elefante"), tr("Aguanta ocho rondas en la máquina de memoria de sonidos."), lambda p: p.j.stats.get("simon", 0) >= 8),
    ("inversor", tr("Lobo de la bolsa"), tr("Ten acciones por valor de 20000 euros."), lambda p: sum(n * p.precio_accion(i) for i, n in p.j.acciones.items()) >= 20000),
    # la vida honrada, la doble vida y sus consecuencias (versión 1.7.1)
    ("ficha_limpia", tr("Ficha limpia"), tr("Llega al día treinta sin una sola condena en toda la partida."), lambda p: p.dia >= 30 and not p.en_servidor and p.cfg["antecedentes"] and not p.j.stats.get("antecedentes") and not p.j.stats["detenciones"]),
    ("ejemplar", tr("Ciudadan[o|a] ejemplar"), tr("Alcanza los 90 de prestigio entre los vecinos sin antecedentes en vigor."), lambda p: p.j.ciudadania >= 90 and not p.hon_antecedentes()),
    ("doble_vida", tr("Dos caras"), tr("Ten a la vez 60 de prestigio y 50 de fama en la calle, sin antecedentes en vigor y sin que te hayan descubierto nunca."),
     lambda p: p.j.ciudadania >= 60 and p.j.reputacion >= 50 and not p.hon_antecedentes() and not p.j.stats.get("descubierto") and p.hon_nivel() > 0),
    ("gran_empresa", tr("Casa con nombre"), tr("Lleva un negocio tuyo al nivel más alto."), lambda p: any(int(e.get("nivel", 1)) >= 1 + len(p.hon_mejoras()) for e in p.j.empresa.values()) and len(p.hon_mejoras()) > 0),
    ("carrera", tr("Carrera completa"), tr("Llega al puesto más alto de un empleo fijo."), lambda p: bool(p.j.contrato) and p.hon_empleo() is not None and int(p.j.contrato.get("puesto", 0)) >= len(p.hon_empleo()["puestos"]) - 1),
    ("titulado", tr("Con todas las letras"), tr("Consigue tres títulos."), lambda p: len(p.hon_titulos()) >= 3),
    ("buen_camino", tr("El buen camino"), tr("Termina la historia del buen camino con el final honrado."), lambda p: (p.decisiones.get("_final_honrado") or {}).get("clase") == "honrado"),
    ("samaritano", tr("Buen[|a] samaritan[o|a]"), tr("Haz diez buenas acciones por la calle."), lambda p: p.j.stats.get("buenas_acciones", 0) >= 10),
    # más para los vehículos (issue 58, versión 1.8.0)
    ("acrobata", tr("Especialista de cine"), tr("Haz limpios todos los saltos con rampa."), lambda p: _todos(p.j.saltos, "acrobacias", "RAMPAS")),
    ("paracaidista", tr("Justo en el centro"), tr("Toma tierra en el centro de una diana con el paracaídas."), lambda p: any(int(n) >= _puntos_max() for n in p.j.paracaidismo.values())),
    ("medallista", tr("Alumn[o|a] de oro"), tr("Saca la medalla de oro en todos los retos de las escuelas de vuelo y de navegación."),
     lambda p: _todos([k for k, e in p.j.retos.items() if (e or {}).get("m") == 3], "escuelas", "RETOS")),
    ("as_del_aire", tr("As del aire"), tr("Gana todas las carreras aéreas."), lambda p: bool([c for c in p.datos["carreras"] if c.get("tipo") == "aire"])
     and all(c["id"] in p.j.stats["carreras"] for c in p.datos["carreras"] if c.get("tipo") == "aire")),
    ("pecios", tr("Buzo de los pecios"), tr("Saca todo lo que guardan los pecios del fondo del mar."),
     lambda p: bool(__import__("juego.pecios", fromlist=["x"]).PECIOS) and all(pe["id"] + ":" + c["id"] in p.j.pecios for pe in __import__("juego.pecios", fromlist=["x"]).PECIOS for c in pe["cosas"])),
    ("agua_limpia", tr("[Guardián|Guardiana] del agua"), tr("Saca cien kilos de basura del mar, de los ríos y de los lagos."), lambda p: p.j.stats.get("basura_kilos", 0) >= 100),
    ("aficion", tr("De la grada de toda la vida"), tr("Ve diez partidos del Atlético Bravo en el Estadio Municipal."), lambda p: p.j.stats.get("partidos_vistos", 0) >= 10),
    ("graduado", tr("[Graduado|Graduada] en San Lucero"), tr("Gradúate en una carrera de la universidad."), lambda p: p.j.stats.get("grados", 0) >= 1),
    ("lector", tr("Ratón de biblioteca"), tr("Termina tres libros de la biblioteca."), lambda p: p.j.stats.get("libros_terminados", 0) >= 3),
    ("museos", tr("Amig[o|a] de los museos"), tr("Escucha todas las piezas de los dos museos y lleva flores a la tumba de tu padre."),
     lambda p: bool(__import__("juego.museos", fromlist=["x"]).PIEZAS) and p.j.stats.get("flores_tumba", 0) >= 1
     and {x["id"] for x in __import__("juego.museos", fromlist=["x"]).PIEZAS if not x["decision"]} <= set((p.j.museo or {}).get("oidas", []))),
    ("reinsercion", tr("Segunda oportunidad"), tr("Cumple una condena en Monteferro y sal con el certificado del taller."),
     lambda p: bool((p.j.justicia or {}).get("certificado")) and int((p.j.justicia or {}).get("salida", -999)) > 0),
    ("mecanico", tr("Manos de mecánic[o|a]"), tr("Arregla veinte coches bien arreglados en un taller y restaura un coche del desguace."),
     lambda p: p.j.stats.get("coches_reparados", 0) >= 20 and p.j.stats.get("coches_restaurados", 0) >= 1),
    ("familia", tr("[Padre|Madre] de familia"), tr("Ten un hijo o una hija, por nacimiento o por adopción, y comparte diez momentos con él."),
     lambda p: p.j.stats.get("hijos", 0) >= 1 and p.j.stats.get("momentos_hijos", 0) >= 10),
    ("parroquia", tr("Parroquian[o|a]"), tr("Oye diez misas enteras y acompaña una procesión."), lambda p: p.j.stats.get("misas", 0) >= 10 and p.j.stats.get("procesiones", 0) >= 1),
    ("de_sol_a_sol", tr("De sol a sol"), tr("Cumple un turno entero en la mina, un jornal en el campo, vende una cosecha de tu parcela y haz una travesía de marinero o de patrón."),
     lambda p: p.j.stats.get("mina_turnos", 0) >= 1 and p.j.stats.get("jornales_campo", 0) >= 1 and p.j.stats.get("cosecha_vendida", 0) > 0
     and (p.j.stats.get("travesias_marinero", 0) + p.j.stats.get("travesias_patron", 0)) >= 1),
    ("esquiva_numero", tr("Su número"), tr("Consigue que te dé su número quien no se lo da a nadie."), lambda p: p.j.stats.get("esquiva_numero", 0) >= 1),
    ("esquiva_boda", tr("Lo imposible"), tr("Cásate con quien no se deja conquistar."), lambda p: p.j.stats.get("esquiva_boda", 0) >= 1),
]


def _todos(hechos, modulo, lista):
    """¿Están hechos todos los de esa lista de los datos? Con la lista vacía, no."""
    todos = getattr(__import__("juego." + modulo, fromlist=["x"]), lista)
    return bool(todos) and all(x["id"] in hechos for x in todos)


def _puntos_max():
    from .acrobacias import AJP
    return AJP.entero("puntos_1")


# Las clases de suceso callejero que sabe llevar el juego; cada suceso de los datos (sección sucesos) es de una.
CLASES_SUCESO = ("objeto", "atraco", "banda", "acoso") + sucesos_entorno.CLASES      # acoso: de noche, alguien te sigue (defensa.py)
SUCESO_OBJETO = "suceso_objeto"  # lo que se encuentra en un suceso y va a lo que llevas encima (objeto_id del suceso)


def _num(v, serie):
    try:
        return float(v)
    except (TypeError, ValueError):
        return serie


def _rango(v, lo, hi):
    """Un [mínimo, máximo] de los datos como dos enteros, o los de serie si no vale."""
    try:
        a, b = int(v[0]), int(v[1])
        return (a, b) if a <= b else (b, a)
    except (TypeError, ValueError, IndexError, KeyError):
        return lo, hi


class Extras2:
    # -------------------------------------------------------------- habilidades
    def nivel(self, hab):
        return min(10, int((self.j.hab.get(hab, 0.0) / 60.0) ** 0.5))

    def ganar_xp(self, hab, n):
        antes = self.nivel(hab)
        n *= (1.0 + 0.25 * sum(1 for k in ("mod_enemigos", "mod_policia", "mod_dinero") if self.cfg[k])) * self.sis.habilidades.ritmo()      # y el ritmo de Opciones (1.8.5)
        self.j.hab[hab] = self.j.hab.get(hab, 0.0) + n
        ahora = self.nivel(hab)
        if ahora > antes:
            self.son("nivel", cat="interfaz")
            self.decir(tr('Tu habilidad de {lower} sube al nivel {ahora}.').format(lower=(HABILIDADES[hab][0].lower()), ahora=(ahora)))
            self.sis.habilidades.al_subir(hab, antes, ahora)        # el talento que toca (habilidades_mas.py)

    # ------------------------------------------------------------------- logros
    def comprobar_logros(self):
        if self.trucos_marcada():                                # una partida con trucos no gana logros (trucos.py)
            return
        for ident, nombre, desc, cond in LOGROS:
            if ident in self.j.logros:
                continue
            try:
                ok = cond(self)
            except Exception:
                ok = False
            if ok:
                self.j.logros.append(ident)
                self.sis.avisos.sonar_y_decir("logro", tr('Logro conseguido: {nombre}. {desc}').format(nombre=(nombre), desc=(desc)))      # primero el sonido (avisos_juego.py)

    # -------------------------------------------------------- actualización
    def actualizar_extras(self, dt):
        self.t_logros -= dt
        if self.t_logros <= 0:
            self.t_logros = 4.0
            self.comprobar_logros()
        self._noticias(dt)
        self._eventos(dt)

    # ----------------------------------------------------------------- noticias
    def _noticias(self, dt):
        """El Faro Noticias: en el vehículo, con los auriculares y, a pie, por el móvil si la opción lo dice (radio_propia.py)."""
        por = self.sis.radio_propia.noticias_por()
        if por is None or presente_pausa.pausado(self):
            return                                               # en otra época, ni una noticia de hoy (foro 965)
        self.t_noticia -= dt
        if self.t_noticia > 0:
            return
        if por == "movil":
            self.t_noticia = self.sis.radio_propia.espera_movil()
            self.sis.radio_propia.noticia_al_movil(self.noticia())
            return
        self.t_noticia = random.uniform(18, 28)
        if self.pe_tertulia_ahora():                             # de noche, la tertulia: llaman los oyentes (periodico.py)
            self.son("tertulia_llamada", cat="interfaz", vol=0.4)
            self.decir(self.pe_tertulia_linea())
            return
        self.decir(tr("El Faro Noticias. ") + self.noticia())

    def noticia(self):
        j = self.j
        s = j.stats
        ops = [
            tr('Son las {hora_txt}. ').format(hora_txt=(self.hora_txt())) + (tr("Llueve en toda la comarca: precaución en las carreteras.") if self.lluvia else tr("Cielos despejados en toda la comarca.")) + (" " + self.dia_txt() if self.dia_txt() else ""),
            tr("El Atlético Bravo empata a cero y sigue soñando con el ascenso."),
            tr("El Ayuntamiento de Puerto Bravo promete arreglar el reloj de la plaza. Otra vez."),
            tr("Los pescadores de Cala Brava denuncian que cada vez hay más botas viejas en el mar."),
            tr("El balneario de Fuentefría cuelga el cartel de completo."),
            tr("La Universidad de San Lucero investiga por qué los estudiantes duermen tan poco."),
        ]
        if s["vehiculos_robados"] > 5:
            ops.append(tr('Ola de robos de vehículos: ya van {vehiculos_robados} denuncias. La policía busca a un único sospechoso.').format(vehiculos_robados=(s['vehiculos_robados'])))
        if s.get("atracos", 0):
            ops.append(tr("Los bancos refuerzan su seguridad tras los últimos atracos."))
        if s.get("eventos", 0) > 2:
            ops.append(tr("Vecinos de la comarca hablan de una persona misteriosa que aparece cuando hay problemas y se va sin decir su nombre."))
        if j.estrellas:
            ops.append(tr("Última hora: la policía persigue a un individuo peligroso. Se recomienda no salir a la calle."))
        if "m20" in self.completadas:
            ops.append(tr("Octavio Belmonte pasa su primera semana en prisión. Sus empresas, intervenidas por la jueza."))
        elif "m10" in self.completadas:
            ops.append(tr("El empresario Octavio Belmonte niega cualquier relación con la banda de Los Calaveras."))
        if "t06" in self.completadas:
            ops.append(tr("Monteferro celebra el fin de la huelga minera con una verbena en la plaza."))
        if "s06" in self.completadas:
            ops.append(tr("San Lucero respira tranquila tras la caída de la banda de Los Lagartos."))
        if s.get("peces", 0) > 10:
            ops.append(tr("La lonja registra capturas récord esta semana."))
        futbol = self.est_noticias()                             # el Atlético Bravo, con su temporada de verdad (estadio.py)
        if futbol:
            ops = [o for o in ops if o != tr("El Atlético Bravo empata a cero y sigue soñando con el ascenso.")] + futbol
        agua = self.limpieza_noticias()                          # el agua: quien limpia y lo que está sucio (limpieza.py)
        if agua:
            botas = tr("Los pescadores de Cala Brava denuncian que cada vez hay más botas viejas en el mar.")
            ops = [o for o in ops if o != botas] + agua          # la queja de siempre la dice ya la zona, si está sucia
        ops += self.trucos_noticias()                            # lo que ha pasado en tu partida, con el truco de las noticias (trucos.py)
        ops += self.po_noticias() * 2                           # la campaña, el recuento, el pleno y los escándalos (politica.py)
        ops += __import__("juego.constructor", fromlist=["x"]).noticias(self) * 2      # tus obras en la prensa: el permiso del alcalde, los derribos (issue 91)
        return random.choice(ops)

    # --------------------------------------------------------- sucesos callejeros
    def _punto_cercano(self, minimo, maximo, acera=True):
        x, y = self.pos()
        for _ in range(30):
            a = random.uniform(0, 2 * math.pi)
            d = random.uniform(minimo, maximo)
            px, py = x + math.sin(a) * d, y + math.cos(a) * d
            s = self.mundo.superficie(px, py)
            if s == "acera" or (not acera and s not in ("pared", "fuera", "calzada", "agua")):
                return px, py
        return None

    def _fin_evento(self, texto=None, premio=0):
        ev = self.evento
        self.evento = None
        self.t_evento = self.nar_espera(random.uniform(100, 220))          # el ritmo, según el narrador (narrador.py)
        if not ev:
            return
        for p in ev.get("personas", []):
            if p in self.personas and (not p.muerto or p.tipo == "civil"):
                p.tag = None
                if p.tipo != "civil" and not noqueo.fuera_de_combate(p):      # KO o reducido, se queda en el suelo (noqueo.py)
                    self.personas.remove(p)
        o = ev.get("objeto")
        if o is not None and o in self.objetos:
            if o.canal:
                o.canal.parar()
            self.objetos.remove(o)
        if premio:
            self.j.stats["eventos"] = self.j.stats.get("eventos", 0) + 1
            self.dar_dinero(premio)
            self.cambiar_ciudadania(2.0)
        if texto:
            self.decir(texto)

    def objeto_de_suceso(self, s, x, y):
        """Lo que se encuentra en un suceso de la clase «objeto»: con «objeto_id», ese objeto de los datos («cantidad», cuántos),
        un objeto de tienda o un objeto de valor de la mochila; sin él, o si no existe, dinero, como siempre."""
        nombre = str(s.get("objeto") or s.get("nombre") or tr("Maletín perdido"))
        ident = str(s.get("objeto_id") or "")
        cantidad = max(1, min(99, int(_num(s.get("cantidad"), 1))))
        if ident and any(isinstance(ob, dict) and ob.get("id") == ident for ob in self.datos.get("objetos") or []):
            o = Objeto(SUCESO_OBJETO, nombre, x, y)
            o.item, o.cantidad = ident, cantidad
            return o
        if ident and ident in mochila.CATALOGO:
            o = Objeto("valor", nombre, x, y)                   # a la mochila, si cabe (mochila.py)
            o.item = ident
            return o
        return Objeto("dinero", nombre, x, y)

    def dar_objeto_de_suceso(self, o):
        ficha = next((x for x in self.datos.get("objetos") or [] if isinstance(x, dict) and x.get("id") == o.item), {})
        if o.item == "chaleco":
            self.j.blindaje = 100.0
        else:
            self.j.objetos[o.item] = self.j.objetos.get(o.item, 0) + o.cantidad
        self.decir(tr("Te lo quedas: {nombre}. Tienes {n}.").format(nombre=ficha.get("nombre") or o.nombre, n=self.j.objetos.get(o.item, 1)))

    def sucesos_posibles(self):
        """Los sucesos callejeros que pueden salir aquí (issue 41): los de la sección sucesos de los datos, donde un mod añade
        los suyos, menos los que el jugador ha quitado en Opciones, los que esta localidad no admite (su campo sucesos) y
        los que son de otras localidades (el campo mapas del suceso)."""
        apagados = set(self.cfg["sucesos_apagados"] or [])
        admite = getattr(self.mundo, "sucesos", None)
        out = []
        for s in self.datos.get("sucesos") or []:
            if not isinstance(s, dict) or s.get("clase") not in CLASES_SUCESO or s.get("id") in apagados:
                continue
            if admite is not None and s.get("id") not in admite:
                continue
            if (s.get("mapas") or s.get("epocas") or s.get("perfil")) and not ambito.encaja(s, self.mundo.id, epocas.actual(self), getattr(self.mundo, "perfil", None)):
                continue                                         # los que son de otras localidades, épocas o perfiles (ambito.py)
            if s.get("clase") == "acoso" and not self.acoso_posible():      # solo de noche y a pie
                continue
            if not self.sis.sucesos_entorno.vale(s):             # solo en sus entornos: la calle, el campo, el mar (sucesos_entorno.py)
                continue
            out.append(s)
        return out

    def _eventos(self, dt):
        j = self.j
        ev = self.evento
        if ev:
            ev["t"] -= dt
            s = ev.get("suceso") or {}
            if ev.get("clase") == "acoso":                       # de noche, alguien te sigue: lo lleva defensa.py
                self.acoso_paso(ev, dt)
                return
            if ev.get("clase") in sucesos_entorno.CLASES:        # un animal extraviado o una llamada de auxilio (sucesos_entorno.py)
                self.sis.sucesos_entorno.paso(ev, dt)
                return
            malos = [p for p in ev.get("personas", []) if p.tipo == "enemigo"]
            if ev.get("clase", ev["tipo"]) in ("atraco", "banda") and malos and all(p.muerto or noqueo.fuera_de_combate(p) for p in malos):
                self._fin_evento(s.get("gracias") or tr("Los vecinos, agradecidos, hacen una colecta para ti."), ev["premio"])
            elif ev.get("clase", ev["tipo"]) in ("objeto", "maletin") and ev["objeto"] not in self.objetos:
                self.j.stats["eventos"] = self.j.stats.get("eventos", 0) + 1
                if ev["objeto"].tipo == SUCESO_OBJETO:            # lo que se encuentra va a lo que llevas encima
                    self.dar_objeto_de_suceso(ev["objeto"])
                self._fin_evento()
            elif ev["t"] <= 0:
                self._fin_evento(s.get("pierdes") or tr("Ya no hay nada que hacer: el suceso ha terminado."))
            return
        if self.mision or self.trabajo or self.guerra or j.estrellas or self.transicion or not self.cfg["sucesos"]:
            return
        if self.volando() and self.vuelo_real() and self.vuelo_alt() >= vuelo.AJ("alt_alta"):
            return                                               # volando alto no te enteras de lo que pasa en la calle
        self.t_evento -= dt
        if self.t_evento > 0:
            return
        if self.nar_bloquea():                                   # la calma después del peligro, o el respiro de la escalada (narrador.py)
            self.t_evento = 10
            return
        posibles = self.sucesos_posibles()
        if not posibles:
            self.t_evento = 60
            return
        s = random.choices(posibles, weights=[self.nar_peso(x) * self.sis.sucesos_entorno.peso(x) for x in posibles])[0]      # el peso de los datos, o el que pone el narrador
        if s.get("clase") in sucesos_entorno.CLASES:            # los del campo y los del mar, con sus grados (sucesos_entorno.py)
            if self.sis.sucesos_entorno.saltar(s) or not self.sis.sucesos_entorno.empezar(s):
                self.t_evento = 30
            return
        pos = self._punto_cercano(45, 80)
        if pos is None:
            self.t_evento = 20
            return
        x, y = pos
        tipo = s["clase"]
        if tipo == "acoso":                                      # suena y se anuncia en defensa.py
            self.empezar_acoso(s)
            return
        self.son(s.get("sonido") or "evento", cat="interfaz")
        if self.cfg["paseo_sucesos"]:
            self.parar_paseo(tr("Dejas de caminar solo: pasa algo cerca."))      # no sigues de largo (foro 1023); con su opción (foro 1054)
        self.sis.sucesos_volante.al_suceso(tipo)                 # y en un vehículo, el piloto se para o frenas, con su opción (sucesos_volante.py)
        lo, hi = _rango(s.get("premio"), 150, 400)
        aviso = str(s.get("aviso") or s.get("nombre") or "")
        if tipo == "objeto":
            o = self.objeto_de_suceso(s, x, y)                   # el objeto de verdad («objeto_id»), o dinero (issue 176)
            o.valor = random.randint(lo, hi)
            self.objetos.append(o)
            self.evento = {"tipo": s.get("id", tipo), "clase": tipo, "t": float(s.get("duracion", 150)), "objeto": o, "suceso": s}
            self.decir(aviso.replace("{situar}", self.situar(x, y, str(s.get("situar") or tr("Está")))))
            return
        personas = []
        if tipo == "atraco":
            v = Persona("civil", x, y, str(s.get("victima") or tr("Víctima del atraco")))
            v.estado = "quieto"
            v.tag = "evento"
            personas.append(v)
        a, b = _rango(s.get("cuantos"), 1 if tipo == "atraco" else 2, 1 if tipo == "atraco" else 3)
        n = max(1, min(6, random.randint(a, b)))
        clase = str(s.get("enemigo") or ("atracador" if tipo == "atraco" else "pandillero_calle"))
        nombre = str(s.get("nombre_enemigo") or (tr("Atracador") if tipo == "atraco" else tr("Pandillero")))
        armas = [x for x in (s.get("armas") or ["navaja", "pistola", "bate"]) if x in self.armas_d] or ["navaja"]
        for _ in range(n):
            f = G.enemigo(G.grupo(clase, tipo=nombre, arma=random.choice(armas), salud=int(s.get("salud", 55))))
            e = G.vestir(Persona("enemigo", *self.mundo.punto_libre(x + random.uniform(-3, 3), y + random.uniform(-3, 3)), f["nombre"]), f)
            e.hostil = True
            e.estado = "ataca"
            e.activo = False
            e.tag = "evento"
            e.agresor = True                                     # están atracando o amenazando a alguien: pararles los pies no es delito
            personas.append(e)
        self.personas += personas
        self.evento = {"tipo": s.get("id", tipo), "clase": tipo, "t": float(s.get("duracion", 110)), "personas": personas, "premio": random.randint(lo, hi) * n, "suceso": s}
        if tipo == "atraco":
            self.son("grito", xy=(x, y), ref=10, maxd=120)
        self.decir(aviso.replace("{situar}", self.situar(x, y, str(s.get("situar") or tr("Ocurre")))))

    # ------------------------------------------------------ encargos repetibles
    def _empezar_repetible(self, m):
        while len(self.app.pila) > 1 and self.app.pila[-1] is not self:
            self.app.pila.pop()
        self.app.teclas.clear()
        m["repetible"] = True
        m.setdefault("requiere", [])
        self.iniciar_mision(m)

    def empezar_contrato(self, l):
        dest = self._destino_azar(150, 900, l)
        n = min(5, 1 + self.j.stats.get("contratos", 0) // 2)
        quien = random.choice(G.lista("apodos"))
        armas = ["pistola", "pistola", "subfusil", "escopeta", "navaja"]
        objetivo = dict(G.grupo("objetivo_contrato", arma="pistola", salud=95), tipo=tr('Objetivo, {quien}').format(quien=(quien)))
        # con escolta numerosa, a veces parte de ella llega en un vehículo
        moto = G.tipo_enemigo("escolta_motorizada") if n >= 3 and random.random() < 0.5 else None
        en_coche = min(n - 1, int(moto.get("ocupantes", 3) or 3)) if moto and moto.get("vehiculo") in self.modelos and not self.en_servidor else 0
        escolta = [G.grupo("guardaespaldas", tipo=tr("Guardaespaldas"), arma=random.choice(armas), salud=70) for _ in range(n - en_coche)]
        if en_coche:
            escolta.append({"n": en_coche, "clase": "escolta_motorizada"})
        self._empezar_repetible({
            "id": "contrato", "titulo": tr('Contrato: {quien}').format(quien=(quien)), "lugar": l.id, "contador": "contratos",
            "pasos": [
                {"tipo": "eliminar", "lugar": dest.id, "texto": tr('El objetivo, {quien}, está en {nombre} con {n} guardaespaldas. Ve allí y cumple el contrato.').format(quien=(quien), nombre=(dest.nombre), n=(n))
                 + (tr(" Parte de la escolta ronda la zona en un vehículo.") if en_coche else ""),
                 "enemigos": [objetivo] + escolta},
                {"tipo": "ir", "lugar": l.id, "texto": tr('Contrato cumplido. Vuelve a {nombre} a cobrar.').format(nombre=(l.nombre))}],
            "recompensa": {"dinero": 600 + 380 * n}})

    def empezar_atraco_banco(self, l, golpe=None):
        caja = self.caja_de_local(l) or {"dinero": random.randint(7000, 13000), "guardias": 5, "busqueda": 4}
        self.atracadas["banco:" + l.id] = self.dia
        if not golpe:
            self.cm_suceso("atraco_banco", lugar=l)              # pruebas, rumores, grupos y vigilancia (crimen_memoria.py)
        n = max(1, int(caja["guardias"]) or 5)
        armados = n * 2 // 5                                     # de cada cinco vigilantes, dos llevan subfusil
        m = {
            "id": "atraco_banco", "titulo": tr('Atraco a {nombre}').format(nombre=(l.nombre)), "lugar": l.id, "contador": "atracos",
            "pasos": [
                {"tipo": "eliminar", "lugar": l.id, "ya": True, "texto": tr("¡Esto es un atraco! Acaba con los vigilantes de seguridad."),
                 "enemigos": [g for g in (G.grupo(caja.get("guardia") or "vigilante", n - armados, tipo=tr("Vigilante de seguridad"), arma="pistola", salud=80),
                                          G.grupo("vigilante_armado", armados, tipo=tr("Vigilante de seguridad"), arma="subfusil", salud=85)) if g["n"] > 0]},
                {"tipo": "recoger", "lugar": l.id, "objeto": tr("Botín de la cámara acorazada"), "texto": tr("La cámara acorazada está abierta. Recoge el botín.")},
                {"tipo": "policia", "nivel": max(1, int(caja["busqueda"]) or 4), "texto": tr("¡Ha saltado la alarma silenciosa! Despista a la policía para quedarte el botín.")}],
            "recompensa": {"dinero": int(caja["dinero"])},
            "al_completar": lambda: self.bolsa_golpe(l.id, "banco")}       # un buen golpe a un banco hunde las acciones de su dueña (bolsa.py)
        if golpe:
            self.golpe_adaptar(m, l, golpe)                      # preparado con la banda: la cámara tarda en abrirse y cada uno hace su papel
        self._empezar_repetible(m)

    def caja_de_local(self, l):
        """Lo que hay hoy en la caja de un local y quién la guarda, según los datos (sección «Caja de los locales»).

        Devuelve None si ese tipo de local no tiene caja que llevarse, o un diccionario con: «dinero», lo que hay hoy (la
        misma cifra todo el día, distinta cada día, cada local y cada partida); «guardias», cuántos la guardan; «guardia»,
        su tipo de enemigo; «busqueda», el nivel de búsqueda que cae al atracarla; y «enemigos», los grupos ya listos para
        un paso «eliminar» de una misión (vacío si no hay guardia)."""
        c = G.caja_local(getattr(l, "tipo", l))
        if c is None:
            return None
        rng = random.Random(f"caja:{self.j.semilla}:{self.dia}:{getattr(l, 'id', l)}")
        c = dict(c, dinero=rng.randint(c["minimo"], c["maximo"]))
        c["enemigos"] = [{"n": c["guardias"], "clase": c["guardia"]}] if c["guardias"] and c["guardia"] else []
        return c

    def empezar_encargo_coche(self, l):
        from . import desguace
        ids = [i for i in desguace.AJ.lista("modelos_encargo") if i in self.modelos] or [i for i in MODELOS_ENCARGO if i in self.modelos]
        mo = self.modelos[random.choice(ids)]
        donde = self._destino_azar(150, 800, l)
        self._empezar_repetible({
            "id": "encargo_coche", "titulo": tr('Encargo: {nombre}').format(nombre=(mo['nombre'])), "lugar": l.id, "contador": "encargos",
            "pasos": [
                {"tipo": "robar", "modelo": mo["id"], "lugar": donde.id, "nombre": tr('{nombre} de encargo').format(nombre=(mo['nombre'])), "busqueda": 1,
                 "texto": tr('Un cliente quiere un {nombre}. Hay uno aparcado junto a {nombre2}. Róbalo.').format(nombre=(mo['nombre']), nombre2=(donde.nombre))},
                {"tipo": "entregar", "lugar": l.id, "salud_min": 50, "texto": tr('Lleva el vehículo a {nombre} en buen estado.').format(nombre=(l.nombre))}],
            "recompensa": {"dinero": int(mo["valor"] * 1.5) + 350}})

    def combate_def(self, ident):
        return next((c for c in self.datos.get("combates", []) if c.get("id") == ident), None)

    def empezar_combate(self, l, c):
        """Un combate del gimnasio, definido en los datos: uno o varios asaltos seguidos, solo con los puños."""
        # Cada victoria sube el premio y la dureza del rival, hasta un tope (victorias_tope, en los datos): después, ya no.
        g = min(self.j.stats.get(c["id"], 0), max(0, int(c.get("victorias_tope", 10))))
        asaltos = max(1, int(c.get("asaltos", 1)))
        nombres = list(c.get("rivales") or [tr("el Rival")])
        rivales = random.sample(nombres, asaltos) if len(nombres) >= asaltos else [random.choice(nombres) for _ in range(asaltos)]
        self.j.arma = "punos"
        pasos = []
        for n, rival in enumerate(rivales):
            if asaltos == 1:
                entrada = tr("¡Suena la campana!")
            else:
                entrada = tr("¡Se cierra la jaula! Primer asalto.") if n == 0 else tr("Último asalto: el combate estelar.") if n == asaltos - 1 else tr('Asalto {v}, sin descanso.').format(v=(n + 1))
            pasos.append({"tipo": "eliminar", "lugar": l.id, "ya": True,
                          "texto": tr('{entrada} Tu rival es {rival}. Pulsa Q para fijarlo y Espacio para golpear.').format(entrada=(entrada), rival=(rival)),
                          "enemigos": [{"n": 1, "tipo": rival[0].upper() + rival[1:], "arma": "punos", "deportivo": bool(c.get("deportivo", True)),
                                        "salud": int(c.get("salud", 60)) + int(c.get("salud_asalto", 0)) * n + int(c.get("salud_victoria", 20)) * g}]})
        m = {"id": c["id"], "titulo": tr('{nombre} contra {v}').format(nombre=(c['nombre']), v=(rivales[0])) if asaltos == 1 else c["nombre"], "lugar": l.id, "contador": c["id"],
             "pasos": pasos, "solo_punos": True, "recompensa": {"dinero": int(c.get("premio", 150)) + int(c.get("premio_victoria", 100)) * g}}
        if c.get("deportivo", True) and self.cfg["combates_gimnasio"] != "calle":
            m["club"] = {"prestigio": c.get("prestigio", 1), "forma": c.get("forma", 2), "fama": c.get("fama", 0),
                         "frases": [str(x) for x in c.get("frases_victoria") or [] if str(x).strip()], "id": c["id"]}
        if self.hay_arena() and c.get("deportivo", True):        # se pelea en el pabellón, sin nadie que pase por al lado. Una pelea
                                                                 # ilegal de un mod (deportivo: no) sigue en la calle, con sus testigos
            for paso in pasos:
                paso["lugar"] = ARENA_RING
            m["arena"] = {"mapa": l.mapa, "x": l.x, "y": l.y}
        self._empezar_repetible(m)
        self.son("campana_ring", cat="interfaz")

    # ------------------------------------------------------------- el pabellón
    # Los combates del gimnasio se pelean en un mapa aparte (data/datos/mapas/arena.json): sin tráfico, sin peatones y sin
    # policía. Al aporrear el golpe con el rival lejos ya no se le da al que pasa, que se quedaba en una agresión con la
    # policía en mitad del combate. Se entra al empezar el combate y se vuelve a la puerta del gimnasio al terminar, de
    # cualquier manera: ganando, perdiendo, dejándolo o cayendo. En un servidor, y en las peleas ilegales de los mods, se
    # sigue peleando en la calle.
    def combate_en_ring(self, paso):
        """¿Es este paso un asalto de un combate del gimnasio? El rival está delante desde la campana, así que el GPS no
        marca nada ni pita (al terminar, la vuelta a la puerta del gimnasio es automática)."""
        return bool(self.mision and self.mision["def"].get("solo_punos") and paso.get("tipo") == "eliminar" and paso.get("ya"))

    def hay_arena(self):
        return ARENA in self.mapas and ARENA_RING in self.lugares and not getattr(self, "en_servidor", False)

    def entrar_arena(self, m):
        if not m.get("arena") or not self.hay_arena() or self.mundo.id == ARENA:
            return
        if self.j.veh:
            self.salir_vehiculo(forzado=True)
        self.salir_interior(silencio=True)
        ring = self.lugares[ARENA_RING]
        self.cambiar_mapa(ARENA, ring.x, ring.y)
        self.teletransportar(ring.x, ring.y)
        self.decir(tr("Pasas al pabellón de los combates: aquí no hay nadie de la calle, solo tu rival y los tuyos."))

    def vuelta_arena(self):
        """A dónde se vuelve del pabellón: (mapa, x, y). La puerta del gimnasio del combate o, si no se sabe, un gimnasio."""
        r = (self.mision or {}).get("def", {}).get("arena") if self.mision else None
        r = r or getattr(self, "_arena_vuelta", None)
        if r and r.get("mapa") in self.mapas:
            return r["mapa"], float(r["x"]), float(r["y"])
        if self.mundo.id in SALIDA_RECINTO and SALIDA_RECINTO[self.mundo.id] in self.lugares:
            l = self.lugares[SALIDA_RECINTO[self.mundo.id]]
            return l.mapa, l.x, l.y
        l = next((l for l in self.lugares.values() if l.tipo == "gimnasio" and l.mapa == "puerto_bravo"), None) \
            or next((l for l in self.lugares.values() if l.tipo == "gimnasio"), None)
        if l is not None:
            return l.mapa, l.x, l.y
        l = next(iter(self.app.mundo.lugares.values()))
        return l.mapa, l.x, l.y

    def salir_arena(self, m=None):
        if getattr(self.mundo, "tipo", "") != "recinto":        # el pabellón o la galería del club de tiro
            return
        pabellon = self.mundo.id == ARENA
        if m and m.get("arena"):
            self._arena_vuelta = m["arena"]
        mapa, x, y = self.vuelta_arena()
        self._arena_vuelta = None
        ms, self.mision = self.mision, None                      # salir no cuenta como abandonar el combate
        try:
            self.cambiar_mapa(mapa, x, y)
            self.teletransportar(x, y)
        finally:
            self.mision = ms
        self.decir(tr("Sales del pabellón a la puerta del gimnasio.") if pabellon else tr("Sales de la galería a la puerta del club de tiro."))

    def combate_club_ganado(self, m):
        """Ganar un combate del gimnasio (issue 96). Es deporte reglado, en un club, con árbitro y guantes: lo que da es
        reconocimiento en el barrio (prestigio), forma física y el nombre en el club, no fama en la calle, que es de las
        peleas sin reglas (las clandestinas de las misiones y las de los mods marcadas «deportivo: no»). Cuánto de cada
        cosa, en los datos (vida.json, combates: prestigio, forma, fama y frases_victoria). Con la opción «Lo que dan los
        combates del gimnasio» en «fama en la calle», como antes."""
        def num(v, serie):
            try:
                return float(v)
            except (TypeError, ValueError):
                return serie
        c = m.get("club") if isinstance(m.get("club"), dict) else {}
        self.j.stats["victorias_club"] = self.j.stats.get("victorias_club", 0) + 1
        partes = []
        if c.get("frases"):
            from .ajustes import quien_es
            partes.append(quien_es(random.choice(c["frases"]).replace("{n}", str(self.j.stats.get(c.get("id") or "boxeo", 0)))))
        forma = num(c.get("forma"), 2)
        if forma > 0 and hasattr(self, "vp_cuerpo_activo") and self.vp_cuerpo_activo():
            d = self.vp()
            antes = d["forma"]
            d["forma"] = min(100.0, d["forma"] + forma)
            if int(d["forma"]) != int(antes):
                partes.append(tr("Tu forma física pasa de {a} a {b} sobre cien.").format(a=int(antes), b=int(d["forma"])))
        if partes:
            self.decir(" ".join(partes))
        if num(c.get("prestigio"), 1):
            self.cambiar_ciudadania(num(c.get("prestigio"), 1))
        if num(c.get("fama"), 0):
            self.cambiar_reputacion(num(c.get("fama"), 0))

    def empezar_boxeo(self, l):
        self.empezar_combate(l, self.combate_def("boxeo") or {"id": "boxeo", "nombre": tr("Combate de boxeo")})

    def empezar_mma(self, l):
        self.empezar_combate(l, self.combate_def("mma") or {"id": "mma", "nombre": tr("Velada de artes marciales mixtas"), "asaltos": 3})

    # --------------------------------------------------------------- servicios
    def plaza_cercana(self):
        """Hueco junto al bordillo de la calle más cercana al jugador."""
        x, y = self.pos()
        return self.mundo.plaza_en(x, y)
