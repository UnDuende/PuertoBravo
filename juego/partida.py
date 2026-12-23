"""La partida en curso: movimiento a pie, orientación, GPS, radar y ambiente."""
from .i18n import tr
import math
import random
import time

import pygame

from . import genero, gente, inicio_personaje, registro, teclado
from . import mundo as M
from .combate import Combate
from .conduccion import Conduccion
from .adultos import Adultos, reparar_contacto
from .azar import Azar
from .entidades import Jugador, Objeto, Persona, Vehiculo
from .extras import Extras
from .extras2 import Extras2
from .extras3 import Extras3
from .charla import Charla
from .intimidad import Intimidad
from .misiones import Misiones
from .necesidades import Necesidades
from .combustible import Combustible
from .realismo import Realismo
from .misvehiculos import MisVehiculos
from .calle import Calle
from .guerra import Guerra
from .domicilio import Domicilio
from .compra import Compra
from .atracos import Atracos
from .golpes import Golpes
from .vuelo import Vuelo
from .pactos import Pactos
from .reconquista import Reconquista
from .escolta import Escolta
from .honrado import Honrado
from .destinos import Destinos
from .contratos import Contratos
from .reacciones import Reacciones
from .convivencia import Convivencia
from .agente import Agente
from .persecucion import Persecucion
from .recompensas import Recompensas
from .alquiler import Alquiler
from . import desguace
from .mochila import Mochila
from .bolsa import Bolsa
from .capo import Capo
from .imperio import Imperio
from .online import Online
from .enlinea import EnLinea
from .trabajos import Trabajos
from .vida import Vida
from .tuneo import Tuneo
from .acrobacias import Acrobacias
from .escuelas import Escuelas
from .pecios import Pecios
from .limpieza import Limpieza
from .tactica import Tactica
from .defensa import Defensa
from .iglesias import Iglesias
from .estadio import Estadio
from .universidad import Universidad
from .biblioteca import Biblioteca
from .trabajos_mundo import TrabajosMundo
from .museos import Museos
from .justicia import Justicia
from .talleres import Talleres
from .taller_red import TallerRed
from .social_red import SocialRed
from .banda_propia import BandaPropia
from .vehiculos_calle import VehiculosCalle
from .vida_protagonista import VidaProtagonista
from .ceder import Ceder
from .divorcio import Divorcio
from .robo_guardias import RoboGuardias
from .trucos import Trucos
from .detenidos import Detenidos
from .astillero import Astillero
from .espectaculos import Espectaculos
from .funeraria import Funeraria
from .aliento import Aliento
from .motos import Motos, dos_ruedas
from .pasajeros import Pasajeros
from .agenda import Agenda
from .marcadores import Marcadores
from .ayudas_juego import AyudasJuego
from .familia import Familia
from .mascotas import Mascotas
from .social_foro import SocialForo
from .mudanza import Mudanza
from .familia_peligro import FamiliaPeligro
from .golpes_oficios import GolpesOficios
from .mente import Mente
from .vida_sigue import VidaSigue
from .torneos import Torneos
from .crimen_memoria import CrimenMemoria
from .testigos import Testigos
from .rivales import Rivales
from .pruebas_crimen import PruebasCrimen
from .rumores import Rumores
from .conspiraciones import Conspiraciones
from .mercado_semana import MercadoSemana
from .vigilancia import Vigilancia
from .grupos_ciudad import GruposCiudad
from .orientacion import Orientacion
from .volante import Volante
from .amenazas import Amenazas
from .mundo_cuenta import MundoCuenta
from .poder import Poder
from .politica import Politica
from .foro_banda import ForoBanda
from .policia_golpes import PoliciaGolpes      # la policía en los golpes (1.8.4, issue 90): va la primera, para mirarse antes que lo de siempre
from .suplantacion import Suplantacion         # el disfraz de policía y la placa de un agente muerto (1.8.4, foro)

UMBRAL_ESTRELLAS = [1, 4, 8, 13, 20]

# ------------------------------------------------------------------ formato de las partidas guardadas
# Cada vez que cambia lo que se guarda, sube el número y se añade aquí cómo convertir una partida del formato anterior.
FORMATO = 3


def _a_formato_3(d):
    """La 1.6.2 añade las decisiones tomadas, los fallos por misión, las misiones saltadas y el momento del guardado."""
    d.setdefault("fallos", {})
    d.setdefault("decisiones", {})
    d.setdefault("saltadas", [])
    j = d["jugador"] = dict(d.get("jugador") or {})        # una copia: la conversión no cambia lo leído del disco
    j.setdefault("rep_bandas", {})
    return d


CONVERSIONES = {2: _a_formato_3}


# Caminando solo (la U), a cuántos metros de la vía del tren ya no se para uno a esperar.
PASEO_MARGEN_VIA = M.CALZADA - 1.6 + 0.2       # toda la calzada por la que va la vía: se espera en la acera

class PartidaMasNueva(ValueError):
    """La partida se guardó con una versión del juego posterior a esta."""


def migrar(d):
    """Lleva una partida guardada al formato actual, paso a paso. Las anteriores a la 1.0 no llevaban número: cuentan como 2."""
    d = dict(d)
    try:
        v = int(d.get("version", 2))
    except (TypeError, ValueError):
        v = 2
    v = max(2, v)
    if v > FORMATO:
        raise PartidaMasNueva(tr('Esta partida es de una versión más nueva del juego, formato {v}. Actualiza el juego para cargarla.').format(v=(v)))
    while v < FORMATO:
        d = CONVERSIONES[v](d)
        v += 1
    d["version"] = FORMATO
    return d


class Partida(PoliciaGolpes, Suplantacion, Conduccion,Combate, Misiones, Trabajos, Extras, Extras2, Extras3, Adultos, Vida, Online, EnLinea, Charla, Intimidad, Necesidades, Azar, Combustible, Realismo, MisVehiculos, Calle, Guerra,
              Domicilio, Atracos, Golpes, Vuelo, Pactos, Contratos, Reacciones, Convivencia, Agente, Compra, Reconquista, Escolta, Destinos, Honrado,
              Alquiler, Mochila, Bolsa, Capo, Imperio, Persecucion, Recompensas, Tuneo, Acrobacias, Escuelas, Pecios, Limpieza, Tactica, Defensa, Iglesias, Estadio, Universidad, Biblioteca, TrabajosMundo, Museos, Justicia, Talleres, TallerRed, SocialRed, BandaPropia, VehiculosCalle, VidaProtagonista,
              Ceder, Divorcio, RoboGuardias, Trucos, Detenidos, Astillero, Espectaculos, Funeraria, Aliento, Motos, Pasajeros,
              Agenda, Marcadores, AyudasJuego, Familia, Mascotas, SocialForo, Mudanza, FamiliaPeligro, Torneos, Orientacion, Volante, Amenazas,
              CrimenMemoria, Testigos, Rivales, PruebasCrimen, Rumores, Conspiraciones, MercadoSemana, Vigilancia, GruposCiudad, Mente, VidaSigue, MundoCuenta, Poder, Politica, GolpesOficios, ForoBanda):
    pausa_mundo = False

    def __init__(self, app, guardado=None, personaje=None):
        self.app = app
        self.cfg = app.cfg
        self.voz = app.voz
        self.mez = app.mez
        self.datos = app.datos
        self.mapas = app.mapas
        __import__("juego.mudanza", fromlist=["x"]).limpiar_mapas(self.mapas)     # la casa de la pareja de otra partida, fuera (mudanza.py)
        __import__("juego.constructor", fromlist=["x"]).limpiar_mapas(self.mapas)  # las parcelas y edificios de otra partida, fuera (constructor.py, issue 91)
        self.lugares = {l.id: l for m in self.mapas.values() for l in m.lugares.values()}
        M.Lugar.cambiado = self.barrio_cambiado                 # los lugares que nombran a la banda del barrio preguntan si sigue mandando
        self.mundo = inicio_personaje.mundo_inicio(self, personaje) or app.mundo
        __import__("juego.epocas", fromlist=["x"]).situar(self)      # las bandas y los datos con ámbito de donde estás (epocas.py, ambito.py)
        self.pesca = None
        self.interior = None
        self.explosiones = []
        self.evento = None
        self.t_evento = random.uniform(90, 180)
        self.t_noticia = 6.0
        self.t_logros = 5.0
        self.sirena_propia = None
        self.atracadas = {}
        self.modelos = {m["id"]: m for m in self.datos["vehiculos"]}
        self.armas_d = {a["id"]: a for a in self.datos["armas"]}
        self.orden_armas = [a["id"] for a in self.datos["armas"]]
        self.j = Jugador()
        # Las mecánicas nuevas van en subsistemas (p.sis.<nombre>) y se hablan por eventos (p.eventos): issue 102, 1.8.5
        from .eventos import Eventos
        from .subsistemas import Sistemas
        self.eventos = Eventos()
        self.sis = Sistemas(self, self.eventos)
        self.t = 0.0
        self.reloj = 9 * 60.0
        self.dia = 1
        self.vehiculos = []
        self.personas = []
        self.t_acustica = self.t_multitud = 0.
        self.reflejos = []
        self.objetos = []
        self.mision = None
        self.completadas = []
        self.fallos = {}                # cuántas veces has fallado cada misión
        self.decisiones = {}            # lo que has decidido en la historia: clave -> opción elegida
        self.saltadas = []              # misiones que te has saltado
        self.resumen_pendiente = False
        self.lento = False              # tiempo lento en marcha
        self.cubierto = None            # el punto donde estás a cubierto, o None
        self.tranvias = []              # los tranvías que circulan por la localidad actual
        self.tren = None                # el tren que cruza ahora la localidad, si pasa alguno
        self._sonidos_transporte = []
        self._transporte_mapa = None
        self.t_tren = 40.0              # cuánto falta para que se oiga un tren en la estación
        self.t_avion = 55.0             # y un avión despegando en el aeropuerto
        self.nadando = False            # estás en el agua, sin barco
        self.buceando = False
        self.aguante = 100.0            # fuerzas para nadar
        self.aire = 100.0               # aire que te queda buceando
        self.t_brazada = 0.0
        self.t_fondo = 0.0
        self.agua_canal = None
        self.acompanante = None         # alguien de tu vida social que va contigo a dar una vuelta
        self.trabajo = None
        self.gps = None
        self.objetivo = None
        self.radar_lista = []
        self.online_iniciar()
        self.en_servidor = False        # la partida es de un servidor en línea
        self.sv = {}
        self.radar_idx = -1
        self.barrio_act = None
        self.cruce_act = None
        self.sup_act = None
        self.lugar_act = None
        self.canales_lugar = {}
        self.amb_canal = None
        self.amb_nombre = None
        self.noche_canal = None
        self.lluvia_canal = None
        self.lluvia_capa = None
        self.latido_canal = None
        self.lluvia = False
        self.mundo_cuenta = {}       # el tiempo, el registro, el periódico, sus efectos y la crónica (mundo_cuenta.py, 1.8.3)
        self.poder_ciudad = {}       # quién manda en el ayuntamiento, la campaña, el pleno y quién ocupa cada cargo (politica.py y poder.py, 1.8.3)
        self.plazas_activas = {}
        self.plazas_usadas = set()
        self.libre_temp = False
        self.oy_rumbo = 0.0
        self.forzando = None
        self.transicion = False
        self.t_poblar = 0.0
        self.t_lugares = 0.0
        self.t_pared = -9.0
        self.t_pared_voz = -9.0
        self.t_semaforo = 0.0
        self.t_baliza = 0.0
        self.t_gps = 0.0
        self.t_azar = 5.0
        self.t_sonar = 0.0
        self.t_bordillo = 0.0
        self.t_objetivo = 0.0
        self.t_evasion = 0.0
        self.t_buscando = 0.0
        self.t_policia = 0.0
        self.t_fuera_alcance = -9.0
        self.dist_paso = 0.0
        self.pie = 0
        self.hora_clima = -1
        self.intro_pendiente = guardado is None
        self.veh_guardado = None
        self.veh_fuera = None
        self.ultimo_veh = None           # el vehículo del que te acabas de bajar: no desaparece aunque te alejes
        self.mis_iniciar()               # tus vehículos: no desaparecen nunca (misvehiculos.py)
        self.calle_iniciar()             # patrullas, ambulancias, rendición y helicóptero (calle.py)
        self.pol_iniciar()               # controles, pinchos, perros, unidades especiales y la radio de la policía (persecucion.py)
        self.caza_iniciar()              # el trabajo de cazarrecompensas (recompensas.py)
        self.guerra_iniciar()            # la guerra de barrios en la calle, si el modo está encendido (guerra.py)
        self.reconquista_iniciar()       # las bandas vencidas intentan recuperar tus barrios (reconquista.py)
        self.agente_iniciar()            # el oficio de policía, si el modo está encendido (agente.py)
        self.reacciones_iniciar()        # gente que te sigue o te la guarda (reacciones.py)
        self.honrado_iniciar()           # la vida y sus consecuencias: prestigio, antecedentes, carrera, empresa y banco (honrado.py)
        self.golpes_iniciar()            # los golpes preparados con tu banda (golpes.py)
        self.vuelo_iniciar()             # volar de verdad: secuestros, vuelos comerciales y hangares (vuelo.py)
        self.tuneo_iniciar()             # nitro, turbo, escape, claxon, detector y compartimento oculto (tuneo.py)
        self.acrobacias_iniciar()        # saltos con rampa y paracaídas (acrobacias.py)
        self.escuelas_iniciar()          # retos de las escuelas de vuelo y de navegación (escuelas.py)
        self.pecios_iniciar()            # buceo con propulsor y pecios (pecios.py)
        self.limpieza_iniciar()          # el agua limpia: la basura, la limpieza y quien tira basura (limpieza.py)
        self.tactica_iniciar()           # información táctica, la ventanilla y el mercado negro (tactica.py)
        self.vc_iniciar()                # atropellos, coches parados, bomberos, manguera y grúa (vehiculos_calle.py)
        self.iglesias_iniciar()          # la vida en las iglesias: la procesión que suena y las campanas que llaman a misa (iglesias.py)
        self.estadio_iniciar()           # el Atlético Bravo: el público del estadio que se oye desde la calle (estadio.py)
        self.museos_iniciar()            # los museos y el cementerio (museos.py)
        self.justicia_iniciar()          # el juicio y la cárcel: el ambiente de la galería y el menú de la cárcel (justicia.py)
        self.talleres_iniciar()          # el oficio de mecánico y tu taller (talleres.py)
        self.banda_propia_iniciar()      # tu banda como organización: rangos, tareas, sede, caja y disolverla (banda_propia.py)
        self.vida_prot_iniciar()         # tu aspecto, tu cuerpo, la tele, el móvil y tus otros protagonistas (vida_protagonista.py)
        self.agenda_iniciar()            # la agenda del móvil y sus avisos (agenda.py, 1.8.3)
        self.ayudas_iniciar()            # la velocidad fija, la ráfaga con una pulsación y cómo va el fijado (ayudas_juego.py)
        self.trucos_iniciar()            # los trucos: sus armas y lo que se mueve solo (trucos.py)
        if guardado:
            self.cargar_dict(guardado)
        else:
            inicio_personaje.colocar(self, personaje)
        self.azar_iniciar()
        self._crear_casetes()
        self._hilo = False
        self.app.radio.pausa = bool(self.cfg["radio_pausa"])
        self.walkman_al_empezar()
        if self.veh_guardado:
            d = self.veh_guardado
            v = self.veh_guardado_de_dict(d)
            if d.get("mio"):
                v.mio, v.mio_n = True, int(d["mio"]) if isinstance(d["mio"], (int, float)) else 1
            elif any((d.get("mejoras") or {}).values()):         # el de una partida anterior, si lo habías mejorado, es tuyo
                self.hacer_mio(v, callar=True)
            v.red_guardado = d.get("red")                        # en un servidor, el número que tenía allí (enlinea.py, issue 94)
            self._subir(v, False, callar=True)
        elif self.mundo.tipo == "mar":
            self.naufragar(callar=True)
        self._reponer_veh_fuera()
        self._reponer_mis_vehiculos()
        for _ in range(int(self.j.guardaespaldas)):
            self.crear_aliado()
        if self.j.perro and self.mundo.tipo != "mar" and not self.j.perro_en_casa:
            self.crear_perro()

    def _reponer_veh_fuera(self):
        """Vuelve a poner en la calle el vehículo que dejaste aparcado en esta localidad, al cargar la partida o al volver a ella."""
        d = self.veh_fuera
        if not d or self.j.veh or d.get("mapa") != self.mundo.id or d.get("modelo") not in self.modelos:
            return None
        v = self._veh_de_dict(d)
        self.ultimo_veh = v
        self.veh_fuera = None
        return v

    def _veh_fuera_dict(self, u):
        d = {"modelo": u.modelo["id"], "salud": u.salud, "nombre": u.nombre, "rumbo": u.rumbo, "x": u.x, "y": u.y,
             "mapa": self.mundo.id, "mejoras": dict(getattr(u, "mejoras", {})), "donde": self.mundo.describir(u.x, u.y)}
        if getattr(u, "litros", None) is not None:
            d["litros"] = round(u.litros, 1)
        return self.averias_a_dict(u, d)

    def localizar_vehiculo(self):
        """Mayúsculas L, o desde el móvil: dónde está el vehículo del que te bajaste, y el GPS te lleva a él."""
        j = self.j
        if j.veh:
            self.decir(tr('Vas en {nombre}. Cuando te bajes, con Mayúsculas L sabrás dónde lo has dejado.').format(nombre=(j.veh.nombre)) + self.mas_vehiculos_txt(j.veh), True)
            return False
        w = self.veh_trabajo_fuera()
        if w is not None:                                        # el del trabajo, si es el último del que te bajaste (foro, 1.8.4)
            self.fijar_gps(w.x, w.y, w.nombre, desvio=True, cosa=w)
            t = tr('{situar}. {describir}. Es el vehículo del trabajo. Marcado en el GPS.').format(
                situar=self.situar(w.x, w.y, w.nombre), describir=self.mundo.describir(w.x, w.y))
            u = self.tu_vehiculo()
            if u is not None:
                t += " " + tr('Tu vehículo, {nombre}: {situar}.').format(nombre=u.nombre, situar=self.situar(u.x, u.y, tr("está")))
            self.decir(t, True)
            return True
        u = self.tu_vehiculo()
        if u is None:
            d = self.veh_fuera or next((x for x in self.mis_lejos if x.get("ultimo")), None)
            if d and d.get("mapa") in self.mapas and d.get("mapa") != self.mundo.id:
                self.decir(tr('Dejaste {v} en {nombre}, {v2}. Te espera allí.').format(v=(d.get('nombre') or tr('tu vehículo')), nombre=(self.mapas[d['mapa']].nombre), v2=(d.get('donde') or tr('en la calle'))) + self.mas_vehiculos_txt(d), True)
            else:
                self.app.son("error")
                self.decir(tr("No has dejado ningún vehículo aparcado, o ya no está donde lo dejaste.") + self.mas_vehiculos_txt(), True)
            return False
        self.fijar_gps(u.x, u.y, u.nombre, desvio=True, cosa=u)
        t = tr('{situar}. {describir}. Marcado en el GPS.').format(situar=(self.situar(u.x, u.y, u.nombre)), describir=(self.mundo.describir(u.x, u.y)))
        if getattr(u, "de_trabajo", False):
            t += " " + tr("Es el vehículo del trabajo.")
        elif getattr(u, "prestado_de", None) is not None:
            t += " " + tr("Es el vehículo que te han prestado.")
        antes = (self.gps or {}).get("anterior")
        if antes is not None:
            t += tr(' Al llegar, el GPS vuelve a {nombre}.').format(nombre=(antes['nombre']))
        self.decir(t + self.mas_vehiculos_txt(u), True)
        return True

    def proximo_cruce(self):
        """Mayúsculas N: qué calle es la siguiente que te vas a cruzar y a cuántos metros está."""
        m = self.mundo
        if m.tipo == "mar" or self.interior:
            self.decir(tr("Aquí no hay cruces."), True)
            return None
        x, y = self.pos()
        v = self.j.veh
        rumbo = (v.rumbo if v else self.j.rumbo) % 360
        d = int(((rumbo + 45) % 360) // 90)                     # 0 norte, 1 este, 2 sur, 3 oeste
        hacia = (tr("norte"), tr("este"), tr("sur"), tr("oeste"))[d]
        if d in (1, 3):                                          # vas de este a oeste o al revés: te cruzas con avenidas
            paso = 1 if d == 1 else -1
            i = int(math.floor(x / M.B)) + (1 if paso > 0 else 0)
            if abs(i * M.B - x) <= M.ACERA:
                i += paso
            if not 0 <= i < m.NX:
                self.decir(tr('Hacia el {hacia} ya no hay más cruces: se acaba {nombre}.').format(hacia=(hacia), nombre=(m.nombre)), True)
                return None
            dist, nombre, por = abs(i * M.B - x), m.avenidas[i], m.calles[m._idx(y, m.NY)]
        else:
            paso = 1 if d == 0 else -1
            jj = int(math.floor(y / M.B)) + (1 if paso > 0 else 0)
            if abs(jj * M.B - y) <= M.ACERA:
                jj += paso
            if not 0 <= jj < m.NY:
                self.decir(tr('Hacia el {hacia} ya no hay más cruces: se acaba {nombre}.').format(hacia=(hacia), nombre=(m.nombre)), True)
                return None
            dist, nombre, por = abs(jj * M.B - y), m.calles[jj], m.avenidas[m._idx(x, m.NX)]
        self.decir(tr('Siguiente cruce, hacia el {hacia}: {nombre}, a {metros}. Vas por {por}.').format(hacia=(hacia), nombre=(nombre), metros=(M.metros(dist)), por=(por)), True)
        return (nombre, dist)

    def lug(self, ident):
        return self.lugares.get(ident)

    def estado_registro(self):
        """Lo que se anota de la partida en el registro de la sesión. Nada personal."""
        j = self.j
        x, y = self.pos()
        v = j.veh
        m = self.mision
        d = {"partida": "sí", "mapa": self.mundo.id, "x": round(x, 1), "y": round(y, 1), "dia": self.dia, "hora": f"{int(self.reloj // 60) % 24:02d}:{int(self.reloj % 60):02d}",
             "llueve": bool(self.lluvia), "dia_tipo": getattr(self, "dia_azar", {}).get("id", "?"),
             "vehiculo": v.modelo["id"] if v else tr("a pie"), "velocidad": round(abs(v.vel), 1) if v else 0, "salud": round(j.salud), "salud_max": round(j.salud_max),
             "dinero": j.dinero, "busqueda": j.estrellas, "arma": j.arma,
             "mision": tr('{id} paso {get}').format(id=(m['def']['id']), get=(m.get('paso'))) if m else "ninguna", "completadas": len(self.completadas),
             "trabajo": (self.trabajo.get("tipo", "sí") if isinstance(self.trabajo, dict) else "sí") if self.trabajo else "no",
             "interior": getattr(self.interior, "id", "sí") if self.interior else "no",
             "vehiculos": len(self.vehiculos), "personas": len(self.personas), "objetos": len(self.objetos),
             "gps": "sí" if self.gps else "no", "adultos": bool(self.cfg["adultos"]), "vida_realista": bool(self.cfg["vida_realista"]),
             "red": (tr("anfitrión") if self.es_anfitrion() else tr("invitado")) + tr(' con {len}').format(len=(len(self.remotos))) if self.online_activo() else tr("no"),
             "actividad": (self.coop or {}).get("tipo", "no") if self.coop else "no"}
        return d

    def reconstruir_lugares(self):
        self.lugares = {l.id: l for m in self.mapas.values() for l in m.lugares.values()}
        for c in self.canales_lugar.values():
            c.parar()
        self.canales_lugar.clear()
        self.lugar_act = None
        self.radar_lista = []

    def total_casetes(self):
        return sum(len(m.casetes) for m in self.mapas.values())

    # ----------------------------------------------------------------- básicos
    def decir(self, texto, interrumpir=False, canal=None, prioridad="normal", completo=None):
        self.voz.detalle = self.cfg["detalle_voz"]      # canal: el que puede ir con su propia voz (voz.py); prioridad: «urgente», «normal» o «secundario» (voz_turnos.py)
        self.voz.decir(teclado.textos(self.cfg, self.app.mando.textos(texto)), interrumpir, canal=canal or (None if interrumpir else "avisos"), prioridad=prioridad, completo=completo)      # con tus botones y tus teclas

    def son(self, nombre, xy=None, **kw):
        nombre = self.mv_al_sonar(nombre, xy, kw) or nombre      # estresa o calma, mancha la ropa, habla una voz o es tu móvil (mente.py)
        if nombre == "comer":
            self.ha_comido()             # comer en cualquier sitio quita el hambre (vida realista)
        elif nombre in ("beber", "trago"):
            self.ha_bebido()
        canal = self.mez.sonar(self.variante_pack(nombre, xy), xy=xy, **kw)      # de lejos o desde dentro, si el pack es extendido (1.8.3)
        if not canal.fin and nombre.startswith(("disparo_", "explosion", "lanzagranadas")):
            import time
            oyente = self.pos()
            distancia = math.dist(oyente, xy or oyente)
            alcance = 22. if nombre == "explosion" else 8.
            fuerza = min(1., canal.vol) * max(0., 1. - distancia / alcance) * canal.transmision
            fuerza *= self.mez.vols["efectos"] * self.mez.vol_grupos["combate"] * self.mez.vols["maestro"]
            if nombre == "disparo_silenciado":
                fuerza *= .18
            ahora = time.monotonic()
            if self.mez.tinnitus and fuerza > .18:
                self.mez.oido_hasta = max(self.mez.oido_hasta, ahora + fuerza * 2.4)
            self.pitido_oidos(fuerza)                            # el pitido de oídos de un pack extendido (1.8.3)
            if distancia < 50 and self.mez.vol_grupos["combate"] * self.mez.vols["efectos"] > .01:
                self.mez.combate_hasta = ahora + 1.2
            if self.cfg["eco_lugares"] and len(self.reflejos) < 8:
                sala = self.mez.entorno
                from .acustica import eco
                cola = eco(sala)                                 # (demora, nivel) por tipo de sitio: acustica.json
                if cola:
                    demora, nivel = cola
                    origen = xy or oyente
                    imagen = origen
                    if sala in ("callejon", "calle", "industrial"):
                        from .acustica import imagen_fachada
                        imagen = imagen_fachada(self.mundo, origen)
                        extra = math.dist(oyente, imagen) - distancia
                        demora = max(.025, min(.16, extra / 343.)) if extra > 0 else demora
                    self.reflejos.append((self.t + demora, nombre, imagen, canal.vol * nivel, canal.maxd, canal.ref, canal.muestra))
        return canal

    UMBRAL_PITIDO = {"normal": .5, "solo_muy_cerca": .75, "a_menudo": .3}

    def variante_pack(self, nombre, xy):
        """Con un pack extendido (packs.py), el sonido que toca según dónde estás: dentro de un local, lo de fuera con su
        versión oída a través del muro; lejos, con su versión lejana. Sin pack extendido, o sin esa versión, el de siempre."""
        ext = getattr(self.mez, "extendido", None)
        if not ext or xy is None or not self.cfg["pack_extendido"]:
            return nombre
        if nombre in ext["interior"] and self.cfg["pack_ext_interior"] and getattr(self, "interior", None) is not None:
            return nombre + "_interior"
        if nombre in ext["lejos"] and self.cfg["pack_ext_lejos"] and math.dist(self.pos(), xy) >= self.cfg["pack_ext_lejos_m"]:
            return nombre + "_lejos"
        return nombre

    def pitido_oidos(self, fuerza):
        """Tras un estallido muy cercano, uno de los pitidos de oídos del pack extendido: al centro, sin eco, y solo uno a la vez."""
        ext = getattr(self.mez, "extendido", None)
        umbral = self.UMBRAL_PITIDO.get(self.cfg["pack_ext_pitido"])
        if not ext or not ext["pitidos"] or umbral is None or not self.cfg["pack_extendido"] or fuerza < umbral:
            return
        previo = getattr(self, "_pitido", None)
        if previo is not None and not previo.fin:
            return
        import random
        self._pitido = self.mez.sonar(random.choice(ext["pitidos"]), vol=min(1., .35 + fuerza * .5), cat="interfaz")

    def pos(self):
        v = self.j.veh
        return (v.x, v.y) if v else (self.j.x, self.j.y)

    def frente(self):
        """Rumbo hacia el que mira el oyente."""
        if self.j.veh:
            return self.oy_rumbo
        if self.cfg["movimiento"] == "giro":
            return self.j.rumbo
        return 0.0

    def direccion_txt(self, x, y):
        px, py = self.pos()
        rumbo = M.rumbo_a(x - px, y - py)
        modo = self.cfg["direcciones"]
        if modo == "reloj":
            return M.texto_reloj(M.norm180(rumbo - self.frente()))
        if modo == "relativa" and (self.j.veh or self.cfg["movimiento"] == "giro"):
            return M.texto_relativo(M.norm180(rumbo - self.frente()))
        return tr("al ") + M.cardinal(rumbo)

    def situar(self, x, y, nombre):
        px, py = self.pos()
        d = math.hypot(x - px, y - py)
        if d < 1.5:
            return tr('{nombre}, aquí mismo').format(nombre=(nombre))
        return f"{nombre}, {M.metros(d)}, {self.direccion_txt(x, y)}"

    def hora_txt(self):
        h = int(self.reloj // 60) % 24
        m = int(self.reloj % 60)
        franja = tr("de la madrugada") if h < 6 else tr("de la mañana") if h < 13 else tr("de la tarde") if h < 21 else tr("de la noche")
        h12 = h % 12 or 12
        if _pl():
            return f"{h}:{m:02d}"
        return tr('{h12} y {m:02d} {franja}').format(h12=(h12), m=(m), franja=(franja)) if m else tr('{h12} en punto {franja}').format(h12=(h12), franja=(franja))

    def estado_musica(self):
        """Qué música de ambiente corresponde a la situación."""
        if self.j.estrellas:
            return "tension"
        x, y = self.pos()
        if any(e.hostil and not e.muerto and e.activo and e.tipo != "policia" and (e.tipo != "banda" or e.avisado) and e.dist(x, y) < 45 for e in self.personas):
            return "tension"
        if self.mundo.tipo == "mar":
            return "mar"
        return "noche" if self.es_noche() else "exploracion"

    def es_noche(self):
        h = (self.reloj // 60) % 24
        return h >= 21 or h < 6

    def dificultad(self):
        return {"facil": 0.6, "normal": 1.0, "dificil": 1.4}[self.cfg["dificultad"]]

    def lugar_cercano(self, radio):
        px, py = self.pos()
        mejor = None
        for l in self.mundo.lugares.values():
            d = math.hypot(l.x - px, l.y - py)
            if d <= radio and (mejor is None or d < mejor[0]):
                mejor = (d, l)
        return mejor[1] if mejor else None

    def lugar_al_alcance(self):
        """El lugar con el que se trata al pulsar Intro. Al volante manda el destino del GPS si está a mano y, si no, una
        salida por carretera: que otro lugar quede un par de metros más cerca no debe impedir salir de la localidad."""
        j = self.j
        mar = self.mundo.tipo == "mar"
        radio = 26 if mar else 16 if j.veh else 7
        l = self.lugar_cercano(radio)
        if l is None or not j.veh or mar:
            return l
        px, py = self.pos()
        cerca = sorted((q for q in self.mundo.lugares.values() if math.hypot(q.x - px, q.y - py) <= radio), key=lambda q: math.hypot(q.x - px, q.y - py))
        g = self.gps
        if g:
            for q in cerca:
                if abs(q.x - g["dest"][0]) < 0.5 and abs(q.y - g["dest"][1]) < 0.5:
                    return q
        if not self.mision and self.mision_en_lugar(l.id):       # sin destino marcado, una misión que te espera en la puerta más cercana manda
            return l
        return next((q for q in cerca if q.tipo == "salida"), l)

    def pista_de_llegada(self, l):
        """Qué hay que hacer al llegar a un lugar desde el que se viaja: con qué tecla, y si hace falta vehículo o bajarse de él."""
        if l is None:
            return ""
        v = self.j.veh
        dest = self.lug(l.get("a_lugar")) if l.get("a_lugar") else None
        a = tr(' a {nombre}').format(nombre=(self.mapas[dest.mapa].nombre)) if dest is not None and dest.mapa in self.mapas else ""
        if l.tipo == "salida" and l.get("a_pie"):
            return tr("Bájate del vehículo con F y pulsa Intro.") if v else tr("Pulsa Intro.")
        if l.tipo == "salida":
            if v:
                return tr('Ya estás en el sitio: no hace falta acercarse más. Sin bajarte del vehículo, pulsa Intro para tomar la carretera{a}.').format(a=(a))
            return tr('Por esta carretera solo se sale en un vehículo: llega hasta aquí al volante y pulsa Intro sin bajarte. A pie se viaja en autobús, desde la estación.')
        if l.tipo in ("estacion", "tren", "tranvia", "aeropuerto"):
            return tr("Bájate del vehículo con F y pulsa Intro para sacar el billete.") if v else tr("Pulsa Intro para sacar el billete.")
        if l.tipo == "embarcadero":
            return tr("Bájate del vehículo con F y pulsa Intro para elegir barco.") if v else tr("Pulsa Intro para elegir barco y zarpar.")
        if l.tipo == "muelle":
            return tr('Pulsa Intro para atracar{v}.').format(v=(tr(' en') + a[2:] if a else ''))
        return ""

    def _lugar_del_gps(self):
        g = self.gps
        if not g:
            return None
        return next((q for q in self.mundo.lugares.values() if abs(q.x - g["dest"][0]) < 0.5 and abs(q.y - g["dest"][1]) < 0.5), None)

    def dar_dinero(self, n, motivo=None):
        self.j.dinero += n
        if n > 0:
            self.j.stats["dinero_ganado"] += n
            self.son("dinero", cat="interfaz")
        if motivo:
            self.decir(tr('{motivo}: {v} {abs} euros.').format(motivo=(motivo), v=(tr('más') if n >= 0 else tr('menos')), abs=(abs(n))))

    def pagar(self, n):
        if self.j.dinero < n:
            if self.hon_fiar(n):                                 # en un comercio donde te aprecian, te lo apuntan
                return True
            self.app.son("error")
            extra = (tr(' En el banco tienes {banco}: sácalo antes en un banco o en un cajero.').format(banco=(self.j.banco)) if self.j.banco >= n - self.j.dinero else "")
            self.decir(tr('No llevas suficiente dinero encima. Cuesta {n} euros y llevas {dinero}.{extra}').format(n=(n), dinero=(self.j.dinero), extra=(extra)), True)
            return False
        self.j.dinero -= n
        if n > 0:
            self.son("caja", cat="interfaz", vol=0.6)
        return True

    # ------------------------------------------------------------- guardado
    def a_dict(self):
        px, py = self.pos()
        j = self.j.a_dict()
        j["x"], j["y"] = px, py
        j["mapa"] = self.mundo.id
        if self.mundo.tipo == "recinto":                         # en el pabellón o la galería no se queda nadie: la partida te deja en su puerta
            j["mapa"], j["x"], j["y"] = self.vuelta_arena()
        j["guardaespaldas"] = sum(1 for p in self.personas if p.tipo == "aliado" and not p.muerto and not getattr(p, "de_banda", False))
        d = {"version": FORMATO, "jugador": j, "reloj": self.reloj, "dia": self.dia, "momento": time.time(),
             "fallos": dict(self.fallos), "decisiones": dict(self.decisiones), "saltadas": list(self.saltadas),
             "completadas": list(self.completadas), "lluvia": self.lluvia, "atracadas": self.atracadas,
             "mundo_cuenta": self.mc(),                                   # el tiempo, el periódico y la crónica (mundo_cuenta.py)
             "poder_ciudad": self.poc(),                                  # el alcalde, las elecciones, el pleno y los cargos (politica.py)
             "correr_fijo": bool(getattr(self, "correr_fijo", False)),       # andar o correr con Mayúsculas: como lo dejaste
             "lugar": f"{self.mundo.describir(px, py)}, {self.mundo.nombre}"}
        v = self.j.veh
        if v and not v.tag:
            d["veh"] = {"modelo": v.modelo["id"], "salud": v.salud, "nombre": v.nombre, "rumbo": v.rumbo, "mejoras": dict(getattr(v, "mejoras", {}))}
            if getattr(v, "litros", None) is not None:
                d["veh"]["litros"] = round(v.litros, 1)
            self.averias_a_dict(v, d["veh"])
            if self.es_mio(v):
                d["veh"]["mio"] = int(getattr(v, "mio_n", 0)) or 1
            if getattr(self, "en_servidor", False) and isinstance(getattr(v, "id_red", None), int):
                d["veh"]["red"] = v.id_red                       # su número en el servidor: al volver a entrar es el mismo (issue 94)
        u = self.tu_vehiculo()
        self.mis_a_dict(d, u)
        self.vp_a_dict(d)                                        # tus otros protagonistas, si los hay (vida_protagonista.py)
        if not v and u is not None and not self.es_mio(u):
            d["veh_fuera"] = self._veh_fuera_dict(u)
        elif self.veh_fuera and self.veh_fuera.get("mapa") != self.mundo.id:
            d["veh_fuera"] = dict(self.veh_fuera)             # lo dejaste en otra localidad y allí sigue
        return d

    def veh_trabajo_fuera(self):
        """El vehículo del trabajo (el coche patrulla del turno...) del que te has bajado el último, si sigue ahí (1.8.4)."""
        w = getattr(self, "ultimo_veh_trabajo", None)
        if w is None or w.muerto or w not in self.vehiculos or w is self.j.veh or w.ardiendo >= 0:
            return None
        return w

    def tu_vehiculo(self, radio=None):
        """El vehículo del que te has bajado, si sigue entero y en esta localidad. Con `radio`, solo si está así de cerca."""
        u = getattr(self, "ultimo_veh", None)
        if u is None or u.muerto or u.tag or u.ardiendo >= 0 or u not in self.vehiculos or u is self.j.veh:
            return None
        if radio is not None and u.dist(*self.pos()) > radio:
            return None
        return u

    def cargar_dict(self, d):
        d = migrar(d)
        from . import i18n
        jug = d.get("jugador", {})
        if isinstance(jug, dict):              # guardada en otro idioma: lo que se guarda por nombre, al de ahora
            d["jugador"] = i18n.al_idioma_de_ahora(jug, respetar=("nombre", "apellido", "dicho", "semilla", "invitacion", "ultimo_plan_propuesto", "contacto", "banda_paga"))
        self.j.de_dict(d.get("jugador", {}))
        for r in (self.j.relaciones.values() if isinstance(self.j.relaciones, dict) else ()):
            if isinstance(r, dict):                              # una partida de antes de la 1.7.7: sin invitaciones ni contactos
                r.setdefault("dia_invitacion", -999)
                if r.get("invitacion") is not None and not isinstance(r["invitacion"], dict):
                    r.pop("invitacion")
                reparar_contacto(r)                              # sus datos rotos fuera, y su nombre en la relación (adultos.py)
        genero.poner(self.j.genero)
        if self.j.personaje == "propio":
            registro.ocultar(self.j.nombre)
            if self.j.apellido:
                registro.ocultar(self.j.apellido)
        self.fallos = {str(k): int(v) for k, v in dict(d.get("fallos", {})).items()}
        self.decisiones = dict(d.get("decisiones", {}))
        self.saltadas = list(d.get("saltadas", []))
        self.id_partida = d.get("id_partida") or None        # quién es esta partida: así su guardado no pisa el de otra
        self.correr_fijo = bool(d.get("correr_fijo", False))     # si ibas corriendo con Mayúsculas, sigues corriendo
        fecha = d.get("momento") if isinstance(d.get("momento"), (int, float)) else None      # cuándo se guardó, en segundos del ordenador
        self.resumen_pendiente = fecha is not None and time.time() - fecha > 2 * 86400      # si hace días que no juegas, se te recuerda por dónde ibas
        self.sis.mundo_abierto.al_cargar(fecha)                  # tus negocios, mientras no estabas (mundo_abierto.py)
        self.sis.tiempo_real.al_cargar(fecha)                    # el reloj con la hora del ordenador, al abrirla (tiempo_real.py)
        self.mundo = self.mapas.get(self.j.mapa) or self.app.mundo
        self.j.mapa = self.mundo.id
        __import__("juego.epocas", fromlist=["x"]).situar(self)      # las bandas y los datos con ámbito de donde estás (epocas.py, ambito.py)
        self.veh_guardado = d.get("veh")
        self.veh_fuera = d.get("veh_fuera")
        self.mis_cargar(d)
        self.vp_cargar(d)                                        # tus otros protagonistas; una partida anterior no tiene (vida_protagonista.py)
        self.atracadas = dict(d.get("atracadas", {}))
        self.reloj = float(d.get("reloj", 540))
        self.dia = int(d.get("dia", 1))
        self.completadas = list(d.get("completadas", []))
        self.lluvia = bool(d.get("lluvia", False))
        self.mundo_cuenta = dict(d.get("mundo_cuenta") or {}) if isinstance(d.get("mundo_cuenta"), dict) else {}
        self.poder_ciudad = dict(d.get("poder_ciudad") or {}) if isinstance(d.get("poder_ciudad"), dict) else {}
        # si te buscaban al guardar, te siguen buscando al cargar (foro, 1.7.6): el nivel vuelve a subir y se dice, y las
        # patrullas salen como siempre. Antes se perdía, y guardar y cargar era una forma de quitarse a la policía.
        try:
            puntos = max(0.0, float(self.j.puntos_busqueda or 0))
        except (TypeError, ValueError):
            puntos = 0.0
        self.j.puntos_busqueda = 0.0 if self.cfg["sin_policia"] else puntos
        self.j.estrellas = 0
        self.j.x, self.j.y = self.mundo.punto_libre(self.j.x, self.j.y)
        if self.j.arma not in self.j.armas:
            self.j.arma = "punos"
        # una partida anterior a la reconquista que ya tiene barrios bastantes: calma inicial y su aviso, una vez
        self._rec_cargada = not self.j.reconquista.get("v") and bool(self.rec_fase())
        # una partida anterior a la vida con consecuencias: empieza en neutro, con su periodo de gracia y su aviso, una vez
        self._hon_cargada = not self.j.honra.get("v") and (len(self.j.propiedades) > 1 or self.dia > 2)
        self.mud_colocar()                                       # si vives en casa de tu pareja, su casa vuelve a estar en el mapa (mudanza.py)
        __import__("juego.constructor", fromlist=["x"]).colocar(self, forzar=True)     # tus parcelas, tus obras y tus edificios, en el mapa (constructor.py, issue 91)

    def saltos_por_tierra(self, origen, destino):
        """Cuántas localidades hay que cruzar por carretera para ir de una a otra: 1 si son vecinas. None si hay mar por medio."""
        def vecinos(mid):
            m = self.mapas.get(mid)
            if m is None or m.tipo == "mar":
                return set()
            return {l.get("a_mapa") for l in m.lugares.values() if l.tipo == "salida" and not l.get("a_pie") and l.get("a_mapa") in self.mapas and self.mapas[l.get("a_mapa")].tipo != "mar"}
        if origen == destino:
            return None
        nivel, vistos, n = {origen}, {origen}, 0
        while nivel:
            n += 1
            sig = set()
            for mid in nivel:
                for v in vecinos(mid):
                    if v == destino:
                        return n
                    if v not in vistos:
                        vistos.add(v)
                        sig.add(v)
            nivel = sig
        return None

    def km_por_tierra(self, origen):
        """Los kilómetros de carretera desde una localidad hasta cada una a la que se llega sin cruzar el mar, siguiendo las
        salidas como el viaje: {mapa: km}, con la de origen a 0. Una salida sin «km» cuenta 20, como en el viaje."""
        import heapq
        dist, cola = {origen: 0.0}, [(0.0, origen)]
        while cola:
            d, mid = heapq.heappop(cola)
            m = self.mapas.get(mid)
            if d > dist.get(mid, d) or m is None or m.tipo == "mar":
                continue
            for l in m.lugares.values():
                dest = l.get("a_mapa") if l.tipo == "salida" and not l.get("a_pie") else None
                if dest not in self.mapas or self.mapas[dest].tipo == "mar":
                    continue
                try:
                    km = max(0.1, float(l.get("km", 20)))
                except (TypeError, ValueError):
                    km = 20.0
                if d + km < dist.get(dest, float("inf")):
                    dist[dest] = d + km
                    heapq.heappush(cola, (d + km, dest))
        return dist

    def medio_por_rail(self, origen, destino):
        """Cómo se va por raíl de una localidad a otra: «tranvia» si son vecinas por carretera, «tren» si se llega por tierra
        aunque sea dando un rodeo, y None si hay mar por medio."""
        def vecinos(mid):
            m = self.mapas.get(mid)
            if m is None or m.tipo == "mar":
                return set()
            return {l.get("a_mapa") for l in m.lugares.values() if l.tipo == "salida" and not l.get("a_pie") and l.get("a_mapa") in self.mapas and self.mapas[l.get("a_mapa")].tipo != "mar"}
        if destino in vecinos(origen):
            return "tranvia"
        vistos, cola = {origen}, [origen]
        while cola:
            for v in vecinos(cola.pop()):
                if v == destino:
                    return "tren"
                if v not in vistos:
                    vistos.add(v)
                    cola.append(v)
        return None

    def resumen_historia(self):
        """Por dónde vas en la historia, en dos o tres frases."""
        por_id = {m["id"]: m for m in self.datos["misiones"]}
        hechas = [por_id[i] for i in self.completadas if i in por_id and not por_id[i].get("tutorial")]
        if not hechas:
            t = tr("Todavía no has hecho ninguna misión de la historia.")
        else:
            u = hechas[-1]
            t = (tr("Llevas 1 misión de la historia. La última fue {titulo}: {resumen}") if len(hechas) == 1 else
                 tr("Llevas {n} misiones de la historia. La última fue {titulo}: {resumen}")).format(n=len(hechas), titulo=u['titulo'], resumen=self.txt(u.get('resumen', ''))).rstrip()
        disp = [m for m in self.misiones_disponibles() if not m.get("tutorial")]
        if disp:
            m = disp[0]
            t += tr(" Lo siguiente: {titulo}, en {lugar}. {resumen}").format(titulo=m['titulo'], lugar=self.nombre_lugar(self.lugares[m['lugar']]), resumen=self.txt(m.get('resumen', ''))).rstrip()
        elif hechas:
            t += tr(" No te queda ninguna misión pendiente.")
        return t

    def _crear_casetes(self):
        for k, (x, y) in enumerate(self.mundo.casetes):
            clave = f"{self.mundo.id}:{k}"
            if clave in self.j.casetes:
                continue
            o = Objeto("casete", tr('{nombre_objeto} número {v}').format(nombre_objeto=(self.mundo.nombre_objeto), v=(k + 1)), x, y, "loc_casete")
            o.tag = clave
            self.objetos.append(o)

    # --------------------------------------------------------- cambio de mapa
    def conexion_hacia(self, mapa_dest):
        """Lugar del mapa actual por el que se empieza el viaje hacia otro mapa."""
        origen = self.mundo.id
        if mapa_dest == origen:
            return None
        en_coche = self.j.veh is not None and self.mundo.tipo != "mar"
        volando = self.j.veh is not None and bool(self.j.veh.modelo.get("vuela"))
        preferido = "helipuerto" if volando else "salida" if en_coche else "estacion"

        def aristas(mid):
            m = self.mapas[mid]
            out = []
            for l in m.lugares.values():
                if l.get("a_mapa") in self.mapas:
                    out.append((l, l.get("a_mapa")))
                elif l.tipo == "estacion" or (l.tipo == "helipuerto" and volando):
                    for otro in self.mapas.values():
                        if otro.id != mid and any(x.tipo == l.tipo for x in otro.lugares.values()):
                            out.append((l, otro.id))
            # al volante se prefieren las carreteras; a pie, el autobús; volando, los helipuertos
            out.sort(key=lambda e: (e[0].tipo != preferido, e[0].tipo == "embarcadero"))
            return out

        def buscar(solo=None):
            visto = {origen}
            cola = [(origen, None)]
            while cola:
                mid, primero = cola.pop(0)
                for l, dest in aristas(mid):
                    if dest in visto or (solo and l.tipo != solo):
                        continue
                    p = primero or l
                    if dest == mapa_dest:
                        return p
                    visto.add(dest)
                    cola.append((dest, p))
            return None
        # Al volante se va por carretera siempre que se pueda llegar así, aunque haya que cruzar más localidades: el
        # autobús parecía más corto, pero obliga a dejar el vehículo (y con el camión del trabajo, a perder la carga).
        return (buscar("salida") if en_coche and not volando else None) or buscar()

    def cambiar_mapa(self, mapa_id, x, y, rumbo=None, texto=None):
        j = self.j
        cerrada = self.sis.mundo_abierto.cerrada(mapa_id)            # el mundo que se abre poco a poco (mundo_abierto.py, 1.8.5)
        if not self.mapa_jugable(mapa_id) or cerrada:                # o una expansión que solo se juega sin conexión (enlinea.py)
            self.app.son("error")
            self.decir(cerrada or self.aviso_sin_conexion(mapa_id))
            return
        if self.trabajo and self.trabajo["tipo"] == "limpieza":      # la limpieza del agua: zarpar hacia la zona no la acaba (limpieza.py)
            if self.trabajo.get("fase") != "zarpar":
                self.terminar_trabajo(self.limpieza_resumen(self.trabajo, tr("Al salir de la localidad se acaba el trabajo.")))
        elif self.trabajo and self.trabajo["tipo"] != "camion":
            self.terminar_trabajo(tr("Al salir de la localidad se acaba el trabajo."))
        v = j.veh
        u = self.tu_vehiculo() if not v and not getattr(self, "en_servidor", False) else None
        if u is not None and not self.es_mio(u):
            self.veh_fuera = self._veh_fuera_dict(u)           # te vas a pie: el vehículo se queda aquí, y aquí estará cuando vuelvas
        self.mis_al_cambiar_mapa(u)                             # y los que son tuyos, todos: cada uno donde lo dejaste
        self.chofer_al_cambiar_mapa()
        self.ultimo_veh = None
        gps_final = self.gps.get("final") if self.gps else None
        gps_marca = self.gps.get("final_marca") if self.gps else None      # ibas a un marcador de esa localidad (marcadores.py)
        gps_auto = self.gps.get("auto") if self.gps else False
        for o in self.vehiculos:
            if o is not v:
                o.callar()
                o.muerto = True
        self.vehiculos = [v] if v else []
        self.personas = [p for p in self.personas if p.tipo in ("aliado", "perro") and not p.muerto]
        for p in self.personas:
            p.espera = None                                      # los que esperaban donde les dijiste se vienen contigo (foro_183c.py)
        for o in self.objetos:
            if o.canal:
                o.canal.parar()
        self.objetos = []
        for c in self.canales_lugar.values():
            c.parar()
        self.canales_lugar.clear()
        from . import transporte
        transporte.callar(self)                                 # los tranvías de la localidad que se deja
        self._transporte_mapa = None
        self.plazas_activas.clear()
        self.plazas_usadas.clear()
        self.objetivo = None
        self.pesca = None
        self.evento = None
        self.t_evento = random.uniform(90, 180)
        self.explosiones = []
        self.radar_lista = []
        if self.forzando:
            self.forzando["canal"].parar()
            self.forzando = None
        self.gps = None
        self.guerra_retirada(callar=True)                       # una guerra de barrio no sigue desde otra localidad
        busqueda = self.pol_al_salir(mapa_id)                   # la búsqueda al cambiar de localidad: por mar, sigue, un control o la frontera (persecucion.py)
        self._fin_persecucion()
        self.calle_cambio_mapa()
        self.vc_cambio_mapa()                                   # los fuegos, los bomberos y el coche remolcado (vehiculos_calle.py)
        self.reflejos.clear()
        self.mez.mapa_acustico = None
        antes_mapa = self.mundo.id
        self.mundo = self.mapas[mapa_id]
        j.mapa = mapa_id
        if busqueda:
            self.pol_al_llegar(busqueda)
        if v:
            v.x, v.y = x, y
            v.vel = 0.0
            if rumbo is not None:
                v.rumbo = float(rumbo)
            v.dir = M.dir_de_rumbo(v.rumbo)
            self.oy_rumbo = v.rumbo
            self.preparar_conduccion()
        else:
            j.x, j.y = self.mundo.punto_libre(x, y)
        for p in self.personas:
            p.x, p.y = self.mundo.punto_libre(x + random.uniform(-3, 3), y + random.uniform(-3, 3))
        if j.perro and not j.perro_en_casa and self.mundo.tipo != "mar" and self.perro() is None:
            self.crear_perro()                                   # el que se quedó en el barco vuelve contigo al pisar tierra (1.8.3)
        self._crear_casetes()
        if not getattr(self, "en_servidor", False):
            self._reponer_veh_fuera()
            self._reponer_mis_vehiculos()
        self.barrio_act = self.mundo.barrio(x, y)["id"]
        if self.barrio_act not in j.barrios_vistos and self.mundo.tipo != "recinto":      # el pabellón no es una localidad
            j.barrios_vistos.append(self.barrio_act)
        self.cruce_act = self.mundo.cruce(x, y)
        self.lugar_act = self.lugar_cercano(22)
        self.sup_act = None
        if texto:
            self.decir(texto)
        __import__("juego.epocas", fromlist=["x"]).al_cambiar_mapa(self, antes_mapa)      # otra época: el baúl, lo que te llevas y la guía (epocas.py, 1.8.4)
        self.mision_cambio_mapa()
        self.sv_poner_vehiculos()
        if gps_final and self.lug(gps_final) and (not self.gps or (self.gps["auto"] and not gps_auto)):      # tu viaje sigue, aunque la misión haya marcado lo suyo
            self.gps_a_lugar(self.lug(gps_final), auto=gps_auto, callar=True)
            if gps_marca:
                self.marc_al_cambiar_mapa(gps_marca)
            self.repetir_gps_suave()

    def repetir_gps_suave(self):
        if self.gps:
            clave, texto = self._instruccion()
            self.gps["clave"] = clave
            self.decir(texto, canal="gps")

    def naufragar(self, callar=False):
        """Te quedas sin barco en el mar: te rescatan y te dejan en el puerto más cercano."""
        j = self.j
        x, y = self.pos()
        muelles = [l for l in self.mundo.lugares.values() if l.get("a_mapa") in self.mapas and self.lug(l.get("a_lugar"))]
        if not muelles:
            dest = self.app.mundo.lugares.get("hospital") or next(iter(self.app.mundo.lugares.values()))
        else:
            m = min(muelles, key=lambda l: math.hypot(l.x - x, l.y - y))
            dest = self.lug(m.get("a_lugar"))
        remolque = self.remolcar_barco(dest.mapa, comprobar=not callar)
        self.cambiar_mapa(dest.mapa, dest.x, dest.y)
        if remolque:
            self.decir(remolque)
        if not callar:
            j.salud = max(10.0, j.salud - 30)
            self.pasar_horas(2)
            self.decir(tr('Te quedas a la deriva hasta que un pesquero te recoge medio ahogad[o|a] y te deja en {nombre}. Salud {int}.').format(nombre=(dest.nombre), int=(int(j.salud))))

    # --------------------------------------------------------------- entrada
    def al_entrar(self):
        self.salir_interior()
        if self.intro_pendiente:
            self.intro_pendiente = False
            from . import menus_juego
            menus_juego.intro(self)

    def tecla(self, ev):
        from . import menus_juego as mj
        k = ev.key
        mayus = bool(ev.mod & pygame.KMOD_SHIFT)
        ctrl = bool(ev.mod & pygame.KMOD_CTRL)
        if k != pygame.K_LSHIFT:
            self._mayus_sola = False                             # ha habido otra tecla: la Mayúsculas era para una combinación
        j = self.j
        if self.transicion:
            return
        if self.caida and self.tecla_caida(ev):                  # en el aire, con el paracaídas (acrobacias.py)
            return
        if k == pygame.K_ESCAPE:
            mj.pausa(self)
        elif k == pygame.K_F1 and mayus and self.cfg["pregunta_ayuda"]:
            self.sis.novatos.abrir()                             # pregúntale al juego (novatos.py, foro 1023)
        elif k == pygame.K_F1 and ctrl:
            __import__("juego.aprender_teclas", fromlist=["x"]).abrir(self)      # cada tecla dice lo que hace, sin hacerlo (1.8.3)
        elif k == pygame.K_F1:
            mj.ayuda_teclas(self.app, "coche" if j.veh else "pie", bool(getattr(ev, "mando", False)))      # con el mando, primero el mando
        elif ev.mod & pygame.KMOD_ALT and (self.sis.radio_propia.tecla_alt(k) or self.sis.fijar_filtro.tecla_alt(k)):
            pass                                                 # Alt R, Alt punto y Alt coma: la radio y tu música (radio_propia.py); Alt Q: a quién fija la Q (fijar_filtro.py)
        elif k == pygame.K_c:
            self.donde(mayus)
        elif k == pygame.K_v:
            if mayus:                                            # solo el cuerpo: hambre y sueño
                self.decir(self.necesidades_txt().strip() or tr("La vida realista está desactivada: no pasas hambre, sed ni sueño. Se activa en Opciones, Combate y dificultad."), True)
            else:
                self.estado()
        elif k == pygame.K_t and mayus:
            self.info_tactica()                                  # el semáforo, la patrulla más cercana y cuánto falta para perderla (tactica.py)
        elif k == pygame.K_t:
            self.decir(tr("Son las {hora}, {fecha}. {cielo} {dia_txt}").format(hora=self.hora_txt(), fecha=self.fecha_txt(), cielo=self.cl_cielo_txt(), dia_txt=self.dia_txt()).strip(), True)
        elif k == pygame.K_o:
            if mayus:
                self.enfocar_objetivo()
            else:
                self.decir_objetivo()
        elif k == pygame.K_n:
            if mayus:
                self.proximo_cruce()
            else:
                self.describir_aqui()
        elif k == pygame.K_k and mayus:
            self.cuatro_lados()                                  # lo que tienes a los cuatro lados, cada aviso desde su lado (orientacion.py, 1.8.3)
        elif k == pygame.K_k:
            x, y = self.pos()
            self.son("baliza_destino", xy=(x, y + 15), ref=8, maxd=60, cat="interfaz")     # un toque que suena desde el norte
            self.decir(self.rumbo_txt() + tr(". El tono suena desde el norte."), True)
        elif k == pygame.K_F10:
            from . import menus_online
            menus_online.escribir_mensaje(self, "ic" if mayus else "yo" if ctrl else None)      # en un servidor: en personaje, o una acción
        elif k == pygame.K_F9:
            from .pantallas import ExploradorMapa
            self.app.abrir(ExploradorMapa(self.app, self))
        elif k == pygame.K_m and mayus:
            __import__("juego.portatil", fromlist=["x"]).abrir(self)      # el ordenador portátil (portatil.py, 1.8.4)
        elif k == pygame.K_m:
            self.sis.movil.oir_ultima() if ctrl else (self.app.son("movil"), mj.movil(self))      # Control M: la última notificación
        elif k == pygame.K_l:
            if mayus:
                self.localizar_vehiculo()
            else:
                mj.lista_lugares(self)
        elif k == pygame.K_g:
            if ctrl:
                self.recuperar_gps()
            elif mayus:
                self.quitar_gps_jugador()
            elif not self.gps and self.mision and self.gps_mision(hablar=False):
                self.app.son("notificacion")
                self.repetir_gps()
            elif not self.gps and self.trabajo and self.trabajo_volver_gps():      # el destino del trabajo (o la limpieza), si se había quitado
                self.app.son("notificacion")
            elif not self.gps and not self.trabajo and self.caza_gps(callar=True):      # la zona de quien buscas por una recompensa (1.8.3)
                self.app.son("notificacion")
                self.repetir_gps()
            elif not self.gps and getattr(self, "gps_cancelado", None):
                self.recuperar_gps()                             # sin destino y sin misión: la G recupera el último que quitaste
            else:
                self.repetir_gps()
        elif k == pygame.K_TAB:
            self.radar(-1 if mayus else 1)
        elif k == pygame.K_b:
            self.baliza_radar()
        elif k == pygame.K_F6:
            ops = ["todo", "lugares", "vehiculos", "personas", "objetos", "marcadores"]
            self.cfg["radar_filtro"] = ops[(ops.index(self.cfg["radar_filtro"]) + (-1 if mayus else 1)) % len(ops)]      # Mayúsculas F6, hacia atrás
            self.radar_lista = []
            self.decir(tr("Radar: ") + {"todo": tr("todo"), "lugares": tr("solo lugares"), "vehiculos": tr("solo vehículos"), "personas": tr("solo personas"), "objetos": tr("solo objetos"), "marcadores": tr("solo tus marcadores")}[self.cfg["radar_filtro"]], True)
        elif k == pygame.K_F2:
            self.cfg["conduccion"] = "libre" if self.cfg["conduccion"] == "asistida" else "asistida"
            self.decir(tr("Conducción ") + (tr("libre") if self.cfg["conduccion"] == "libre" else tr("asistida")), True)
            if j.veh:
                self.preparar_conduccion()
        elif k == pygame.K_F3:
            self.cfg["movimiento"] = "giro" if self.cfg["movimiento"] == "brujula" else "brujula"
            self.decir(tr("Movimiento a pie: ") + (tr("con giros. Izquierda y derecha giran 45 grados.") if self.cfg["movimiento"] == "giro" else tr("brújula. Cada flecha camina hacia un punto cardinal.")), True)
        elif k == pygame.K_F4:
            self.cfg["baliza"] = not self.cfg["baliza"]
            self.decir(tr("Baliza sonora del GPS ") + (tr("activada") if self.cfg["baliza"] else tr("desactivada")), True)
        elif k == pygame.K_F5:
            mj.guardado_rapido(self)
        elif k in (pygame.K_F7, pygame.K_F8) and ev.mod & pygame.KMOD_CTRL:
            self.sis.avisos.silencio(k == pygame.K_F8)          # la música y el ambiente callan un rato (avisos_juego.py, 1.8.5)
        elif k in (pygame.K_F7, pygame.K_F8):
            v = max(0.0, min(1.0, self.cfg["vol_musica"] + (0.1 if k == pygame.K_F8 else -0.1)))
            self.cfg["vol_musica"] = round(v, 1)
            self.app.aplicar_volumenes()
            self.decir(tr('Música {int} por ciento').format(int=(int(v * 100))), True)
        elif k in (pygame.K_PAGEUP, pygame.K_PAGEDOWN) and ev.mod & pygame.KMOD_CTRL:
            self.voz.repasar_extremo(k == pygame.K_PAGEDOWN)
        elif k in (pygame.K_PAGEUP, pygame.K_PAGEDOWN, pygame.K_PERIOD) and ev.mod & pygame.KMOD_SHIFT:
            self.voz.repasar_mensajes({pygame.K_PAGEUP: -1, pygame.K_PAGEDOWN: 1}.get(k, 0))      # los del chat y del servidor, aparte
        elif k in (pygame.K_PAGEUP, pygame.K_PAGEDOWN):
            self.voz.repasar(-1 if k == pygame.K_PAGEUP else 1)
        elif k == pygame.K_PERIOD:
            self.voz.repasar(0)
        elif k == pygame.K_q:
            self.fijar(any_=mayus)
        elif k == pygame.K_SPACE:
            if self.pesca:
                self.tirar_pesca()
            elif not j.veh:         # al volante, Espacio es el freno de mano (tecla mantenida)
                self.pulsar_disparo()                            # con la opción, una pulsación empieza o para la ráfaga (ayudas_juego.py)
        elif k == pygame.K_p and not (mayus and self.sis.ventanillas.tecla()):     # Mayúsculas P, las ventanillas (ventanillas.py)
            if self.mundo.tipo == "mar":
                self.empezar_pesca()
            elif j.veh and (j.veh.modelo.get("sirena") or (self.res_cubierto() and not j.veh.modelo.get("vuela") and not j.veh.modelo.get("barco"))):
                self.alternar_sirena()
            else:
                self.decir(tr("La tecla P pesca cuando estás en el mar y enciende la sirena en los vehículos de emergencias, y en tu coche durante un encargo especial de la reserva."), True)
        elif k == pygame.K_i and mayus and not j.veh:
            self.mirar_ventanilla()                              # mirar por la ventanilla del coche aparcado de al lado (tactica.py)
        elif k == pygame.K_i:
            mj.menu_armas(self)
        elif k == pygame.K_LCTRL or k == pygame.K_RCTRL:
            if j.veh:
                self.pulsar_disparo()
        elif k == pygame.K_HOME:
            self.fijado_decir()                                  # cómo va el enemigo fijado (ayudas_juego.py, 1.8.3)
        elif k == pygame.K_END:
            self.crucero_tecla_fin(mayus)                        # la velocidad fija al volante (ayudas_juego.py, 1.8.3)
        elif k == pygame.K_z:
            # corriendo (Mayúsculas y las flechas) la Z es el botiquín: antes abría tus sustancias en plena huida (issue 229)
            moviendo = not j.veh and any(f in self.app.teclas for f in (pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT))
            if mayus and self.modo_adulto() and not moviendo:
                from . import menus_adultos
                menus_adultos.menu_sustancias(self)
            else:
                self.usar_botiquin()
        elif k == pygame.K_BACKSPACE:
            self.alternar_lento()
        elif k == pygame.K_x and self.nadando:
            self.alternar_buceo()
        elif k == pygame.K_x and mayus:
            self.alternar_cobertura()
        elif k == pygame.K_x and j.veh:
            self.vc_tecla_x()                                    # la manguera de los bomberos o el gancho de la grúa (vehiculos_calle.py)
        elif k == pygame.K_x:
            if not j.veh:
                if self.cubierto:
                    self.dejar_cobertura()
                self.amen_agacharse()                            # agacharse al oír que viene un golpe lo esquiva (amenazas.py, 1.8.3)
                j.agachado = not j.agachado
                self.son("agacharse" if j.agachado else "levantarse")
                self.decir(tr("Te agachas.") if j.agachado else tr("Te levantas."), True)
        elif k == pygame.K_0:
            self.enfundar_arma()
        elif pygame.K_1 <= k <= pygame.K_9:
            self.elegir_arma(k - pygame.K_1)
        elif k == pygame.K_COMMA:
            self.elegir_arma(None, -1 if mayus else 1)
        elif k == pygame.K_f:
            if mayus and self.en_servidor and not self.j.veh:    # en un servidor: sacar a otro jugador de su vehículo
                if not self.sv_asaltar_cerca():
                    self.decir(tr("No hay ningún jugador al volante a tu lado."), True)
            else:
                self.entrar_salir()
        elif k in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self.interactuar()
        elif k == pygame.K_h and mayus:
            self.rendirse()
        elif j.veh:
            self.tecla_coche(ev, mayus)
        else:
            self.tecla_pie(ev, mayus)

    # ------------------------------------------------------------------ nadar y bucear
    def empezar_a_nadar(self, antes=""):
        self.bano_en_el_mar()                                    # el agua del mar quita algo de suciedad (necesidades.py)
        self.nadando = True
        self.buceando = False
        self.aguante = 100.0
        self.aire = 100.0
        self.j.agachado = False
        self.son("salpicadura", vol=0.8)
        self.decir((antes + " " if antes else "") + tr("Estás en el agua. Nadas con las flechas. La X te sumerge para bucear y te vuelve a sacar. "
                   "Para subir a un barco, acércate y pulsa F. Si llegas nadando a un muelle, sales a tierra. No te quedes sin fuerzas: la V te dice cuántas te quedan."))

    def _fin_agua(self):
        self.nadando = self.buceando = False
        self.propulsor_sonido(False)
        if self.agua_canal is not None:
            self.agua_canal.parar()
            self.agua_canal = None

    def alternar_buceo(self):
        if self.buceando:
            self.buceando = False
            if self.agua_canal is not None:
                self.agua_canal.parar()
                self.agua_canal = None
            self.son("salpicadura", vol=0.7)
            self.decir(tr('Sales a la superficie. Aire {int} por ciento, fuerzas {int2}.').format(int=(int(self.aire)), int2=(int(self.aguante))), True)
        elif self.aire < 20:
            self.app.son("error")
            self.decir(tr("Aún no has recuperado el aliento."), True)
        else:
            self.buceando = True
            self.t_fondo = 5.0
            self.son("salpicadura", vol=0.6, tono=0.7)
            self.agua_canal = self.son("bajo_agua", bucle=True, vol=0.6, cat="ambiente")
            if self.j.equipo_buceo:                              # con el equipo de buceo con propulsor (pecios.py)
                from . import pecios
                self.decir(tr("Te sumerges con las botellas y el propulsor. Tienes aire para unos {s} segundos, y el sonar te lleva a los pecios. Con la X vuelves a subir.").format(s=pecios.AJ.entero("aire_segundos")), True)
            else:
                self.decir(tr("Te sumerges. Aguantas la respiración una media hora de reloj de arena: unos treinta segundos. Con la X vuelves a subir."), True)

    def nadar(self, dt):
        """Un fotograma en el agua sin barco. Devuelve True si ha cambiado el mapa (te has ahogado o has llegado a tierra)."""
        j = self.j
        if not self.nadando:
            self.empezar_a_nadar()
        t = self.app.teclas
        dx = (pygame.K_RIGHT in t) - (pygame.K_LEFT in t)
        dy = (pygame.K_UP in t) - (pygame.K_DOWN in t)
        se_mueve = bool(dx or dy)
        if se_mueve:
            n = math.hypot(dx, dy)
            from . import pecios
            vel = (pecios.AJ("vel_propulsor") if self.con_propulsor() else 1.1) if self.buceando else 1.7
            nx, ny = j.x + dx / n * vel * dt, j.y + dy / n * vel * dt
            if self.mundo.transitable(nx, ny):
                j.x, j.y = nx, ny
            j.rumbo = M.rumbo_a(dx, dy)
            j.stats["metros_nadando"] = j.stats.get("metros_nadando", 0.0) + vel * dt
            self.t_brazada -= dt
            if self.t_brazada <= 0:
                self.t_brazada = 0.85
                self.son("brazada", vol=0.3 if self.buceando else 0.7, tono=(0.6 if self.buceando else 1.0) * random.uniform(0.93, 1.07),
                         pan=-0.3 if int(self.t / 0.85) % 2 else 0.3)
        self.propulsor_sonido(se_mueve)                          # el zumbido del propulsor, buceando con el equipo (pecios.py)
        if self.con_propulsor():
            from . import pecios
            self.aguante -= (1.1 if se_mueve else 0.35) * dt * pecios.AJ("cansancio") / 100.0 * self.vp_factor_aguante()
            self.aire -= dt * 100.0 / max(30.0, pecios.AJ("aire_segundos"))
            self.pecios_paso(dt)
        else:
            self.aguante -= (1.1 if se_mueve else 0.35) * dt * self.vp_factor_aguante()      # con kilos de más te cansas antes (vida_protagonista.py)
        if self.buceando:
            if not self.con_propulsor():
                self.aire -= dt * 100.0 / 30.0
            self.t_fondo -= dt
            if self.t_fondo <= 0:                                # mirando el fondo, a veces aparece algo
                self.t_fondo = 5.0
                from . import mochila
                hallazgo = mochila.de("buceo") if random.random() * 100 < mochila.AJ("buceo_prob") else None
                if hallazgo is not None:                         # lo que encuentras va a la mochila, y se vende en una casa de empeños
                    if self.moc_meter(hallazgo["id"], False):
                        self.son("recoger", cat="interfaz")
                        self.decir(tr('En el fondo encuentras {nombre}. A la mochila: en una casa de empeños te lo compran.').format(nombre=(hallazgo['nombre'])))
                        j.stats["buceo"] = j.stats.get("buceo", 0) + 1
            if self.aire <= 25 and "aire" not in getattr(self, "_avisos_agua", set()):
                self._avisos_agua = {"aire"}
                self.decir(tr("Te queda poco aire. Sube con la X."))
            if self.aire <= 0:
                self.aire = 0.0
                self.alternar_buceo()
                self.danar_jugador(15, None)
                self.decir(tr("Subes a la superficie tragando agua."))
        else:
            self.aire = min(100.0, self.aire + 12.0 * dt)
            if self.aire > 60:
                self._avisos_agua = set()
        if self.aguante <= 25 and not getattr(self, "_aviso_fuerzas", False):
            self._aviso_fuerzas = True
            self.decir(tr("Te estás quedando sin fuerzas. Busca un barco o un muelle."))
        if self.aguante > 40:
            self._aviso_fuerzas = False
        if self.aguante <= 0 or j.salud <= 0:
            self._fin_agua()
            self.naufragar()
            return True
        if not self.buceando:
            for l in self.mundo.lugares.values():               # llegar nadando a un muelle te saca a tierra
                dest = self.lug(l.get("a_lugar")) if l.get("a_mapa") in self.mapas else None
                if dest is not None and math.hypot(l.x - j.x, l.y - j.y) < 14:
                    self._fin_agua()
                    remolque = self.remolcar_barco(dest.mapa)
                    self.cambiar_mapa(dest.mapa, dest.x, dest.y, None, tr('Llegas nadando a {nombre} y sales del agua, chorreando, en {nombre2}.').format(nombre=(l.nombre), nombre2=(dest.nombre))
                                      + (" " + remolque if remolque else ""))
                    return True
        return False

    # ------------------------------------------------------------------ tiempo lento
    def alternar_lento(self):
        j = self.j
        if self.lento:
            self.lento = False
            self.app.son("menu_atras")
            self.decir(tr('Tiempo normal. Concentración {int} por ciento.').format(int=(int(j.foco))), True)
        elif self.online_activo():
            self.decir(tr("Con amigos conectados no se puede frenar el tiempo."), True)
        elif j.foco < 15:
            self.app.son("error")
            self.decir(tr('Te falta concentración: {int} por ciento. Se recupera sola.').format(int=(int(j.foco))), True)
        else:
            self.lento = True
            self.app.son("pasan_horas", vol=0.5, tono=0.6)
            self.decir(tr('Tiempo lento. Concentración {int} por ciento.').format(int=(int(j.foco))), True)

    def _paso_lento(self, dt):
        """Gasta o recupera la concentración. Devuelve el tiempo de mundo que corresponde a este fotograma."""
        j = self.j
        dt = self.truco_tiempo(dt)                               # la concentración infinita y la velocidad del mundo (trucos.py)
        if not self.lento:
            j.foco = min(100.0, j.foco + 3.0 * dt)
            return dt
        j.foco -= 20.0 * dt
        if j.foco <= 0:
            j.foco = 0.0
            self.lento = False
            self.app.son("menu_atras")
            self.decir(tr("Se te acaba la concentración. Tiempo normal."))
            return dt
        return dt * 0.4

    # ------------------------------------------------------------------ cobertura
    def _hay_parapeto(self):
        j = self.j
        for a in range(0, 360, 45):
            r = math.radians(a)
            if not self.mundo.transitable(j.x + math.sin(r) * 2.2, j.y + math.cos(r) * 2.2):
                return tr("una pared")
        for v in self.vehiculos:
            if not v.muerto and v.dist(j.x, j.y) < 3.5 and abs(v.vel) < 1:
                return v.nombre
        return None

    def alternar_cobertura(self):
        j = self.j
        if j.veh:
            self.decir(tr("Dentro de un vehículo no puedes cubrirte."), True)
            return
        if self.cubierto:
            self.dejar_cobertura()
            return
        que = self._hay_parapeto()
        if not que:
            self.app.son("error")
            self.decir(tr("Aquí no hay nada tras lo que cubrirte. Pégate a una pared o a un vehículo parado."), True)
            return
        self.cubierto = (j.x, j.y)
        j.agachado = True
        self.son("agacharse")
        self.decir(tr('A cubierto tras {que}. Te alcanzan mucho menos, pero apuntas algo peor. Si te mueves, sales.').format(que=(que)), True)

    def dejar_cobertura(self, hablar=True):
        if self.cubierto:
            self.cubierto = None
            if hablar:
                self.decir(tr("Sales de la cobertura."), True)

    def corriendo_ahora(self):
        """¿Corre? Con la tecla mantenida o, si el jugador lo prefiere, encendido con una pulsación."""
        t = self.app.teclas
        if self.j.agachado or not self.vc_puede_correr() or self.al_sin_aliento():      # con una pierna o las costillas rotas no se corre (vehiculos_calle.py), ni sin aliento (aliento.py)
            return False
        if self.cfg["correr_alternar"]:
            return bool(getattr(self, "correr_fijo", False))
        return pygame.K_LSHIFT in t                              # solo la izquierda: la derecha queda para las combinaciones

    def tecla_pie(self, ev, mayus):
        k = ev.key
        j = self.j
        if k == pygame.K_LSHIFT and j.agachado and not self.cubierto and self.t - getattr(self, "t_aviso_agachado", -99) > 15:
            self.t_aviso_agachado = self.t
            self.decir(tr("Estás agachad[o|a] y por eso vas despacio. Pulsa X para levantarte."))
        if k == pygame.K_LSHIFT and self.cfg["correr_alternar"]:
            # No se cambia al pulsarla sino al soltarla, y solo si entre medias no se ha pulsado nada más: así Mayúsculas
            # con una letra es una combinación y no te pone a correr ni te para.
            self._mayus_sola = True
            return
        if k == pygame.K_r:
            if mayus:
                self.walkman()
            else:
                self.recargar()
        elif k in (pygame.K_a, pygame.K_d) and self.mira_girar(1 if k == pygame.K_d else -1):
            pass                                                 # apuntando a mano, la A y la D giran la mira (amenazas.py, 1.8.3)
        elif k in (pygame.K_w, pygame.K_a, pygame.K_s, pygame.K_d):
            base = {pygame.K_w: 0, pygame.K_d: 90, pygame.K_s: 180, pygame.K_a: 270}[k]
            self.mirar((base + self.frente()) % 360)
        elif self.cfg["movimiento"] == "giro" and k in (pygame.K_LEFT, pygame.K_RIGHT):
            j.rumbo = (round(j.rumbo / 45.0) * 45 + (45 if k == pygame.K_RIGHT else -45)) % 360
            self.app.son("menu_mover")
            self.decir(M.cardinal(j.rumbo).capitalize(), True)
        elif k == pygame.K_e:
            self.atracar_peaton()
        elif k == pygame.K_y:
            if mayus:
                from . import menus_extra
                menus_extra.menu_perro(self)
            else:
                self.perro_busca()
        elif k == pygame.K_u:
            if not self.truco_u():                               # con el truco, la U te lleva al momento (trucos.py)
                self.alternar_paseo()
        elif k == pygame.K_j:
            if mayus:                                            # las órdenes a los tuyos, también a pie (1.8.4, foro)
                from . import foro_183c
                foro_183c.mayus_j_a_pie(self)
            else:
                self.hablar()
        elif k == pygame.K_h:
            self.son("grito", vol=0.5)
            self.sv_ruido("grito")
            if self.dar_alto() or self.caza_alto():              # de servicio como policía, la H da el alto; y a quien buscas por una recompensa
                return
            for p in self.personas:
                if p.tipo == "civil" and not p.muerto and p.dist(j.x, j.y) < 15:
                    self.asustar(p, 6, grito=0.25)

    # ------------------------------------------------------------- información
    def rumbo_txt(self):
        v = self.j.veh
        if v:
            return tr('Vas hacia el {cardinal}').format(cardinal=(M.cardinal(v.rumbo)))
        return tr('Miras al {cardinal}').format(cardinal=(M.cardinal(self.j.rumbo)))

    def donde(self, detalle=False):
        x, y = self.pos()
        b = self.mundo.barrio(x, y)
        t = f"{self.mundo.describir(x, y)}. {b['nombre']}. {self.rumbo_txt()}."
        if detalle:
            t += tr(' Coordenadas: {int} este, {int2} norte, en una ciudad de {int3} por {int4} metros.').format(int=(int(x)), int2=(int(y)), int3=(int(self.mundo.ancho)), int4=(int(self.mundo.alto)))
        l = self.lugar_cercano(16)
        if l:
            t += " " + self.situar(l.x, l.y, l.nombre) + "."
        self.decir(t, True)

    def estado(self):
        j = self.j
        a = self.arma()
        t = tr('Salud {int}').format(int=(int(j.salud)))
        if j.salud_max > 100:
            t += tr(' de {int}').format(int=(int(j.salud_max)))
        if j.blindaje > 0:
            t += tr(', blindaje {int}').format(int=(int(j.blindaje)))
        t += tr('. {dinero} euros').format(dinero=(j.dinero)) + (tr(' y {banco} en el banco. ').format(banco=(j.banco)) if j.banco else ". ")
        if j.pescado:
            t += tr('{len} capturas de pesca. ').format(len=(len(j.pescado)))
        if j.estrellas:
            t += tr('Nivel de búsqueda {estrellas}. ').format(estrellas=(j.estrellas))
        if j.agachado and not j.veh:
            t += tr("Estás a cubierto. ") if self.cubierto else tr("Estás agachad[o|a]: caminas despacio. ")
        if j.foco < 99:
            t += tr('Concentración {int} por ciento. ').format(int=(int(j.foco)))
        if self.nadando:
            t += tr('Estás {v}. Fuerzas {int} por ciento, aire {int2}. ').format(v=(tr('buceando') if self.buceando else tr('nadando')), int=(int(self.aguante)), int2=(int(self.aire)))
        t += tr("Arma: ") + a["nombre"]
        if a["tipo"] in ("fuego", "explosivo", "defensa"):
            from .combate import municion_txt
            t += ", " + municion_txt(a, j.armas[j.arma])
        t += tr('. Botiquines: {get}. Ánimo {animo_txt}. Entre los vecinos, {ciudadania_txt}. En la calle, {reputacion_txt}.').format(get=(j.objetos.get('botiquin', 0)), animo_txt=(self.animo_txt()), ciudadania_txt=(self.ciudadania_txt()), reputacion_txt=(self.reputacion_txt()))
        if j.efectos:
            t += tr(" Bajo los efectos de: ") + ", ".join(sorted({(self.sustancia(e["id"]) or {"nombre": e["id"]})["nombre"].lower() + (tr(", con bajón") if e.get("bajon") else "") for e in j.efectos})) + "."
            if self.nivel_deterioro():
                t += tr(" Vas {deterioro_txt}.").format(deterioro_txt=self.deterioro_txt())
        if self._abstinencia():
            t += tr(" Tienes síndrome de abstinencia.")
        t += self.necesidades_txt()
        t += self.vc_estado_txt()                                # una pierna rota, una herida que sangra (vehiculos_calle.py)
        t += self.al_estado_txt()                                # el aliento, si te falta (aliento.py)
        t += self.vg_estado_txt()                                # la vigilancia de fondo, si se fijan en ti (vigilancia.py)
        if self.truco_espiritu_txt():                            # el Espíritu de los trucos (trucos.py)
            t += " " + self.truco_espiritu_txt()
        if self.modo_adulto() and self.estado_intimo_txt():
            t += " " + self.estado_intimo_txt()
        if j.veh:
            # el estado del vehículo entero está en Mayúsculas W: aquí, solo en qué vas, para no alargar la V
            t += tr(' Conduces {nombre}. Su estado, con Mayúsculas W.').format(nombre=j.veh.nombre)
        t += self.carne_txt()
        self.decir(t, True)

    def describir_aqui(self):
        x, y = self.pos()
        l = self.lugar_cercano(16)
        if l:
            self.decir(f"{l.nombre}. {l.desc}", True)
        else:
            b = self.mundo.barrio(x, y)
            self.decir(f"{b['nombre']}. {self.barrio_desc(b)}", True)

    def mirar(self, rumbo):
        """Escáner direccional: describe lo que hay en una dirección."""
        x, y = self.pos()
        rad = math.radians(rumbo)
        sx, sy = math.sin(rad), math.cos(rad)
        cosas = []
        cand = [(l.x, l.y, l.nombre) for l in self.mundo.lugares.values()]
        cand += [(p.x, p.y, p.nombre + (tr(", herido en el suelo") if getattr(p, "atrop_suelo", 0.0) > 0 else tr(", cadáver") if p.muerto else "")) for p in self.personas if not p.muerto or getattr(p, "queda", False)]
        cand += [(v.x, v.y, v.nombre) for v in self.vehiculos if v is not self.j.veh and not v.muerto]
        cand += [(o.x, o.y, o.nombre) for o in self.objetos]
        lugares = len(self.mundo.lugares)
        alcance = 60 * self.cl_alcance()                         # con niebla y su opción, la gente y los vehículos se encuentran más cerca (clima.py)
        for k, (cx, cy, nom) in enumerate(cand):
            a = (cx - x) * sx + (cy - y) * sy
            lat = abs((cx - x) * sy - (cy - y) * sx)
            if 1.0 < a <= (60 if k < lugares else alcance) and lat <= max(3.0, a * 0.2):
                cosas.append((a, nom))
        cosas.sort()
        partes = [tr('{nom} a {metros}').format(nom=(nom), metros=(M.metros(a))) for a, nom in cosas[:3]]
        s0 = self.mundo.superficie(x, y)
        d = 0.5
        cambio = None
        pared = None
        ant = s0
        while d <= 60:
            s = self.mundo.superficie(x + sx * d, y + sy * d)
            if s in ("pared", "fuera"):
                pared = (d, s)
                break
            if s != ant and cambio is None and s != s0:
                cambio = (d, s, x + sx * d, y + sy * d)
            ant = s
            d += 0.5
        if cambio:
            txt = M.SUPERFICIE_TXT[cambio[1]]
            if cambio[1] == "calzada":
                t, idx, _ = self.mundo.via_cercana(cambio[2], cambio[3])
                txt += tr(" de ") + self.mundo.nombre_via(t, idx)
            partes.append(tr('{txt} a {metros}').format(txt=(txt), metros=(M.metros(cambio[0]))))
        self.vc_mirar(x, y, sx, sy, pared[0] if pared else None)       # un vehículo parado delante de la pared, con su aviso (vehiculos_calle.py)
        if pared:
            partes.append(tr('{v} a {metros}').format(v=(M.SUPERFICIE_TXT[pared[1]]), metros=(M.metros(pared[0]))))
            dd = min(pared[0], 20)
            self.son("tono_pared", xy=(x + sx * dd, y + sy * dd), tono=max(0.6, 1.6 - pared[0] / 40), ref=6, maxd=60, cat="interfaz")
        else:
            partes.append(tr("despejado más de 60 metros"))
            self.son("tono_libre", xy=(x + sx * 15, y + sy * 15), ref=8, maxd=60, cat="interfaz")
        self.decir(tr('Al {cardinal}: ').format(cardinal=(M.cardinal(rumbo))) + "; ".join(partes) + ".", True)

    # ------------------------------------------------------------------ radar
    def _radar_construir(self):
        x, y = self.pos()
        f = self.cfg["radar_filtro"]
        k = self.cl_alcance()                                    # con niebla y su opción, menos alcance (clima.py)
        lista = []
        if f in ("todo", "lugares"):
            lista += [(l.nombre, l.x, l.y, l) for l in self.mundo.lugares.values() if math.hypot(l.x - x, l.y - y) <= 110]
        if f in ("todo", "vehiculos"):
            lista += [(v.nombre + (tr(", vehículo aparcado") if v.ia == "aparcado" else tr(", policía") if v.ia == "policia" else tr(", en marcha") if v.ia else tr(", vehículo parado")), v.x, v.y, v)
                      for v in self.vehiculos if v is not self.j.veh and not v.muerto and v.dist(x, y) <= 70 * k]
        if f in ("todo", "personas"):
            lista += [(_opis_radar(p) + (tr(", herido en el suelo") if getattr(p, "atrop_suelo", 0.0) > 0 else tr(", cadáver") if p.muerto else tr(" hostil") if p.hostil else ""), p.x, p.y, p) for p in self.personas if p.dist(x, y) <= self.sis.sucesos_volante.alcance(p, 60 * k) and (not p.muerto or getattr(p, "queda", False))]
            lista += [(tr("{n}, tu amigo, {como}").format(n=r.nombre, como=self.como_va(r)), r.x, r.y, r) for r in getattr(self, "remotos", {}).values()
                      if r.mapa == self.mundo.id and r.visto and r.dist(x, y) <= 200]
        if f in ("todo", "objetos"):
            lista += [(o.nombre, o.x, o.y, o) for o in self.objetos if o.dist(x, y) <= self.sis.sucesos_volante.alcance(o, 90 * k)]      # lo del suceso, más lejos
        lista += self.marc_radar(x, y, f)                        # tus marcadores, con su sonido (marcadores.py)
        lista.sort(key=lambda e: math.hypot(e[1] - x, e[2] - y))
        return lista

    def radar(self, delta):
        x, y = self.pos()
        if self.mision:
            self.mision["radar_usado"] = True                    # hay ejercicios de tutorial que piden haberlo usado
        actual = self.radar_lista[self.radar_idx][3] if 0 <= self.radar_idx < len(self.radar_lista) else None
        self.radar_lista = self._radar_construir()
        if not self.radar_lista:
            self.radar_idx = -1
            self.app.son("error")
            self.decir(tr("El radar no detecta nada cerca."), True)
            return
        idx = next((k for k, e in enumerate(self.radar_lista) if e[3] is actual), None)
        if idx is None:
            idx = 0 if delta > 0 else len(self.radar_lista) - 1
        else:
            idx = (idx + delta) % len(self.radar_lista)
        self.radar_idx = idx
        nom, ex, ey, cosa = self.radar_lista[idx]
        d = math.hypot(ex - x, ey - y)
        if d > 0.5:
            f = min(d, 18) / d
            self.son(getattr(cosa, "sonido_radar", "radar"), xy=(x + (ex - x) * f, y + (ey - y) * f), ref=6, maxd=60, cat="interfaz")
        self.decir(tr('{situar}. {v} de {len}.').format(situar=(self.situar(ex, ey, nom)), v=(idx + 1), len=(len(self.radar_lista))), True)

    def baliza_radar(self):
        if not (0 <= self.radar_idx < len(self.radar_lista)):
            self.decir(tr("Primero elige algo con el radar, pulsando Tabulador."), True)
            return
        nom, ex, ey, obj = self.radar_lista[self.radar_idx]
        sigue = obj if isinstance(obj, (Vehiculo, Persona)) else None
        # Si ya ibas a algún sitio, esto es un desvío: el destino de antes se guarda y vuelve solo al acabar con esto.
        self.fijar_gps(ex, ey, nom, sigue=sigue, desvio=True, cosa=obj)
        antes = (self.gps or {}).get("anterior")
        if antes is not None:
            como = tr("Al subir a él") if isinstance(obj, Vehiculo) else tr("Al llegar a su lado") if isinstance(obj, Persona) else tr("Al llegar")
            self.decir(tr('Desvío a {nom}. {como}, el GPS vuelve a {nombre}. Con Mayúsculas G cancelas el desvío y vuelves a lo que llevabas.').format(nom=(nom), como=(como), nombre=(antes['nombre'])))

    def _volver_del_desvio(self, texto=""):
        """Se acabó el desvío: el GPS vuelve al destino que esperaba debajo, y lo dice. False si no había ninguno."""
        antes = (self.gps or {}).get("anterior")
        if antes is None:
            return False
        if self.piloto_completo() and self._llegado_a(self.gps):
            self.pausar_piloto(antes["nombre"])                   # llegado al desvío: el piloto no se va solo a lo de antes (issue 62)
        self.gps = antes
        antes["clave"] = None
        self.t_gps = 0.0
        self.app.son("notificacion")
        self.decir(tr('{texto} El GPS vuelve a {nombre}.').format(texto=(texto), nombre=(antes['nombre'])).strip(), canal="gps")
        self._recalcular_gps()
        return True

    def _gps_cosa_acabada(self, g):
        """El destino era una cosa (un vehículo, una persona, un objeto) y ya no hay nada que buscar: te has subido a
        ese vehículo, has llegado junto a esa persona, has recogido el objeto, o ya no está. El destino se acaba y,
        si era un desvío, el GPS vuelve a lo de antes diciéndolo. True si se ha acabado."""
        c = g.get("cosa") if g.get("cosa") is not None else g.get("sigue")
        if c is None:
            return False
        if g["auto"]:                                            # lo que persigue una misión o un trabajo: solo si ha caído
            if not getattr(c, "muerto", False):
                return False
            if g is self.gps:
                self.gps = None
            return True
        if isinstance(c, Vehiculo):
            if self.j.veh is c:
                texto = tr('Ya estás en {nombre}.').format(nombre=(c.nombre))
            elif c.muerto or c not in self.vehiculos:
                texto = tr('{nombre} ya no está.').format(nombre=(c.nombre))
            else:
                return False
        elif isinstance(c, Persona):
            if c.muerto or c not in self.personas:
                texto = tr('{nombre} ya no está.').format(nombre=(c.nombre))
            elif g.get("anterior") is not None and c.dist(*self.pos()) <= (10 if self.j.veh else 3):
                texto = tr('Has llegado junto a {nombre}.').format(nombre=(c.nombre))
            else:
                return False
        elif isinstance(c, Objeto):
            if c in self.objetos:
                return False
            texto = tr('{nombre}: recogido.').format(nombre=(c.nombre)) if getattr(c, "recogido", False) else tr('{nombre} ya no está.').format(nombre=(c.nombre))
        else:
            return False
        if g is self.gps and not self._volver_del_desvio(texto):
            self.decir(texto + tr(" El GPS se queda sin destino."), canal="gps")
            self.gps = None
        return True

    # -------------------------------------------------------------------- GPS
    def fijar_gps(self, x, y, nombre, sigue=None, auto=False, radio=None, callar=False, desvio=False, cosa=None):
        """Marca un destino. El GPS tiene un solo destino, `self.gps`: de él salen la G, los pitidos, la baliza y el piloto.
        Debajo puede esperar otro (`anterior`), al que se vuelve, diciéndolo, cuando el de arriba se acaba:
        - lo que marcas tú mientras la misión o el trabajo tienen marcado lo suyo es un desvío: lo suyo espera debajo;
        - lo que marcas con la B del radar o con Mayúsculas L (`desvio`) es un desvío de lo que llevaras, fuera lo que fuera;
        - si la misión o el trabajo cambian de destino mientras estás en un desvío, cambia lo que espera debajo.
        `auto` es lo que marca el juego (misión o trabajo). `cosa` es el vehículo, la persona o el objeto al que se va.
        Devuelve el destino creado."""
        g = {"dest": (x, y), "nombre": nombre, "ruta": [], "clave": None, "recordado": None,
             "sigue": sigue, "auto": auto, "radio": radio, "cosa": cosa, "mapa": self.mundo.id}
        viejo = self.gps
        if viejo is not None and auto and not viejo["auto"] and viejo.get("sobre_auto"):
            viejo["anterior"] = g                                # estás en un desvío: lo nuevo de la misión espera debajo
            self.decir(tr('Sigues en el desvío a {nombre}. Cuando lo acabes, el GPS irá a {nombre2}.').format(nombre=(viejo['nombre']), nombre2=(nombre)))
            return g
        if viejo is not None and not auto:
            base = viejo.get("anterior") or (viejo if viejo["auto"] or desvio else None)
            if base is not None and math.hypot(base["dest"][0] - x, base["dest"][1] - y) >= 3:      # si es el mismo sitio, no hay desvío que valga
                g["anterior"] = base
                g["sobre_auto"] = bool(base["auto"] or base.get("sobre_auto"))      # un desvío de lo que marca la misión o el trabajo
        if auto and viejo is not None and self.piloto_completo() and self._llegado_a(viejo) and \
                math.hypot(viejo["dest"][0] - x, viejo["dest"][1] - y) > 30 and not self.piloto_sigue_solo():
            self.pausar_piloto(nombre)                           # el paso siguiente de una misión o un trabajo: el piloto espera (issue 62)
        elif not auto:
            self.piloto_en_pausa = False                         # lo has marcado tú: el piloto va adonde le dices
        self.gps = g
        self.t_gps = 0.0
        self._recalcular_gps()
        if self.gps is not g:                                    # lo que se iba a buscar ya no estaba
            return g
        if callar:
            g["clave"] = self._instruccion()[0]
        else:
            self.app.son("notificacion")
            if g.get("anterior") is not None and not desvio:
                self.decir(tr('Desvío a {nombre}. Al llegar, el GPS vuelve a {nombre2}.').format(nombre=(nombre), nombre2=(g['anterior']['nombre'])))
        return g

    def empezar_mision_aqui(self, m, l):
        self.mision_marcada = None
        if m.get("honrada"):                                     # el buen camino se ofrece: nadie está obligado a seguirlo para entrar en el sitio
            self.hon_ofrecer_mision(m, l)
            return
        self.iniciar_mision(m)

    def elegir_mision_aqui(self, l, ms):
        """Varias misiones empiezan en este sitio: se elige cuál, o se entra sin empezar ninguna."""
        from . import menus_juego as mj
        from .menus import Menu, Opcion
        app = self.app

        def empezar(m):
            def f():
                app.cerrar(menu)
                self.empezar_mision_aqui(m, l)
            return f

        def entrar():
            app.cerrar(menu)
            mj.lugar(self, l)
        ops = [Opcion(tr('{titulo}. {resumen}').format(titulo=m["titulo"], resumen=self.txt(m.get("resumen", ""))), empezar(m),
                      ayuda=self.mision_vehiculo_txt(m) or tr("Intro la empieza.")) for m in ms]
        ops.append(Opcion(tr('Entrar en {nombre} sin empezar ninguna').format(nombre=l.nombre), entrar, ayuda=tr("Abre el menú del sitio, como cualquier otro día.")))

        def entrar_callado():
            __import__("juego.mision_al_entrar", fromlist=["x"]).callar_hoy(self, l)
            entrar()
        ops.append(Opcion(tr("Entrar y no volver a preguntar aquí hoy"), entrar_callado,
                          ayuda=tr("Entras, y hasta medianoche Intro en este sitio entra sin preguntar. Las misiones siguen en el móvil, en Misiones: si marcas una allí, empieza al llegar.")))
        menu = Menu(app, tr('Aquí empiezan {n} misiones. ¿Cuál quieres hacer?').format(n=len(ms)), ops,
                    intro=tr("Si marcas una en el móvil, en Misiones, la próxima vez empieza esa sin preguntar."))
        app.abrir(menu)

    def gps_a_lugar(self, lugar, auto=False, callar=False, desvio=False):
        lugar = self.lug(lugar) if isinstance(lugar, str) else lugar      # un id en vez del sitio (foro 1097: la G en la limpieza cerraba el juego)
        if lugar is None:
            return
        if lugar.mapa != self.mundo.id:
            con = self.conexion_hacia(lugar.mapa)
            destino = self.mapas[lugar.mapa].nombre
            if con is None:
                self.decir(tr('{nombre} está en {destino}, pero no encuentro cómo llegar desde aquí.').format(nombre=(lugar.nombre), destino=(destino)))
                return
            como = {"salida": tr("Coge la carretera en un vehículo"), "estacion": tr("Toma el autobús"), "embarcadero": tr("Zarpa en barco"),
                    "muelle": tr("Atraca"), "helipuerto": tr("Vuela")}.get(con.tipo, tr("Ve"))
            g = self.fijar_gps(con.x, con.y, con.nombre, auto=auto, callar=True, radio=6 if con.tipo != "salida" else None, desvio=desvio)
            g["final"] = lugar.id
            if not callar:
                self.app.son("notificacion")
            self.decir(tr('{nombre} está en {destino}. {como}: te guío hasta {nombre2}.').format(nombre=(lugar.nombre), destino=(destino), como=(como), nombre2=(con.nombre)))
            return
        self.fijar_gps(lugar.x, lugar.y, lugar.nombre, auto=auto, callar=callar, desvio=desvio)

    def quitar_gps_auto(self, fin=False):
        """La misión o el trabajo ya no tienen ese destino: se quita el suyo, esté arriba o esperando debajo de un desvío.
        Lo que hayas marcado tú se queda. Con `fin`, la misión o el trabajo se han acabado: tu destino deja de ser un desvío."""
        g = self.gps
        if g is None:
            return
        if g["auto"]:
            self.gps = None
            return
        if (g.get("anterior") or {}).get("auto"):
            g["anterior"] = None
        if fin:
            g.pop("sobre_auto", None)

    def cancelar_gps(self, hablar=False):
        """Sin `hablar` lo quita el juego: se va todo, también lo que esperaba debajo. Con `hablar` lo quita el jugador
        (Mayúsculas G): primero el desvío y, a la siguiente, el destino. Lo que quita el jugador se recupera con Control G."""
        if hablar:
            return self.quitar_gps_jugador()
        self.gps = None


    def repetir_gps(self):
        if not self.gps:
            self.decir(tr("No hay destino marcado. Pulsa L para elegir un lugar o M para abrir el móvil."), True)
            return
        self._recalcular_gps()
        if not self.gps:                  # lo que buscabas ya está recogido o ya no está: _recalcular_gps lo ha dicho y ha quitado el destino
            return
        clave, texto = self._instruccion()
        self.gps["clave"] = clave
        self.decir(texto, True, canal="gps")

    def _recalcular_gps(self):
        g = self.gps
        if self._gps_cosa_acabada(g):
            return
        if g["sigue"] is not None:
            s = g["sigue"]
            g["dest"] = (s.x, s.y)
        x, y = self.pos()
        d = math.hypot(g["dest"][0] - x, g["dest"][1] - y)
        if not self.j.veh and (d < 6 or (d < 95 and self._linea_libre(x, y, g["dest"][0], g["dest"][1]))):       # recto solo si no hay un edificio en medio
            g["ruta"] = [g["dest"]]         # a pie y a la vista: directo al destino
        else:
            ruta = self.mundo.ruta(x, y, g["dest"][0], g["dest"][1])
            if self.j.veh and len(ruta) > 1 and self.destino_en_calzada(g) != tuple(g["dest"]):
                ruta.pop()                  # en vehículo, el último tramo hasta un sitio lejos de la calle no se puede hacer: se acaba en la calzada (1.8.4)
            cerca = 12 if not self.j.veh else 8
            # un cruce cuenta como alcanzado al llegar a él (a pie, a su esquina)
            while len(ruta) > 1 and math.hypot(ruta[0][0] - x, ruta[0][1] - y) < cerca:
                ruta.pop(0)
            vieja = [p for p in g["ruta"]] if g["sigue"] is None else []
            while len(vieja) > 1 and math.hypot(vieja[0][0] - x, vieja[0][1] - y) < cerca:
                vieja.pop(0)
            if len(vieja) > 1 and (abs(vieja[0][0] - x) < 12 or abs(vieja[0][1] - y) < 12) and                     vieja[-1] == ruta[-1] and self._largo(x, y, vieja) <= self._largo(x, y, ruta) + 15:
                ruta = vieja            # entre rutas igual de cortas, no se cambia de idea
            g["ruta"] = ruta

    @staticmethod
    def _largo(x, y, ruta):
        d = math.hypot(ruta[0][0] - x, ruta[0][1] - y)
        return d + sum(math.hypot(ruta[k + 1][0] - ruta[k][0], ruta[k + 1][1] - ruta[k][1]) for k in range(len(ruta) - 1))

    def _linea_libre(self, x0, y0, x1, y1):
        d = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int(d / 2.0))
        return all(self.mundo.transitable(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(1, n))

    def _instruccion(self):
        g = self.gps
        ruta = g["ruta"]
        x, y = self.pos()
        v = self.j.veh
        relativo = bool(v) or self.cfg["movimiento"] == "giro"
        d0 = math.hypot(g["dest"][0] - x, g["dest"][1] - y)
        if (v and d0 <= (g["radio"] or 16) and (g.get("final") or not g["auto"]) and g["sigue"] is None) or (not v and g.get("en_etapa") and d0 <= (g["radio"] or 5)):
            # al volante y ya en el sitio: nada de «queda al este», que con el coche no se puede acercar más; a pie en la parada, qué hay que hacer
            return ("fin", tr("Estás en {nombre}. {pista}").format(nombre=g['nombre'], pista=self.pista_de_llegada(self._lugar_del_gps()) or (tr('Pulsa Intro para continuar el viaje.') if g.get('final') else '')).strip())
        if v and self.volando(v) and self.vuelo_real():
            # en un helicóptero o una avioneta no se va por las calles (foro, 1.7.6: en tierra pedía giros que no se pueden
            # hacer): en tierra, despegar; en el aire, hacia dónde queda y a cuánto, en línea recta
            dx, dy = g["dest"]
            if getattr(v, "fase", "tierra") == "tierra":
                return ("tierra", tr('{nombre} queda a {metros}, {direccion}. En tierra no se rueda: despega con flecha arriba y vuela hacia allí.').format(
                    nombre=(g['nombre']), metros=(M.metros(d0)), direccion=(self.direccion_txt(dx, dy))))
            return (("aire", int(d0 // 150), M.cardinal(M.rumbo_a(dx - x, dy - y))), tr('{nombre}, a {metros} en línea recta, {direccion}.').format(
                nombre=(g['nombre']), metros=(M.metros(d0)), direccion=(self.direccion_txt(dx, dy))))
        if not ruta:
            return ("fin", tr('{nombre}: estás en el destino.').format(nombre=(g['nombre'])))
        if len(ruta) == 1:
            p1 = ruta[0]
            return ("fin", tr('Destino, {situar}.').format(situar=(self.situar(p1[0], p1[1], g['nombre']))))
        # se saltan los cruces en los que solo hay que seguir recto
        k = 0
        ant = (x, y)
        d1 = 0.0
        while True:
            p1, p2 = ruta[k], ruta[k + 1]
            d1 += math.hypot(p1[0] - ant[0], p1[1] - ant[1])
            r1 = M.rumbo_a(p1[0] - ant[0], p1[1] - ant[1]) if math.hypot(p1[0] - ant[0], p1[1] - ant[1]) > 4 else M.rumbo_a(p2[0] - p1[0], p2[1] - p1[1])
            if k == 0:
                r_ini = r1
            r2 = M.rumbo_a(p2[0] - p1[0], p2[1] - p1[1])
            giro = M.norm180(r2 - r1)
            if abs(giro) >= 30 or k + 2 >= len(ruta):
                break
            ant = p1
            k += 1
        ruta = ruta[k:]
        r1 = r_ini
        ultimo = len(ruta) == 2 and math.hypot(p2[0] - p1[0], p2[1] - p1[1]) < 12
        via = self.mundo.nombre_tramo(p1, p2)
        clave = (int(p1[0]), int(p1[1]), len(ruta))
        total = d1 + sum(math.hypot(ruta[k + 1][0] - ruta[k][0], ruta[k + 1][1] - ruta[k][1]) for k in range(len(ruta) - 1))
        pre = ""
        if v and self.hace_falta_vuelta(v, g["ruta"]):          # la misma cuenta que usa el piloto (issue 62)
            # si conduce el piloto, la media vuelta la da él y lo dice: nada de pedirte que frenes y pulses U
            pre = "" if self.piloto_completo() else tr("Da media vuelta: frena y pulsa U. ")
        elif not relativo:
            pre = tr('Ve hacia el {cardinal}. ').format(cardinal=(M.cardinal(r1)))
        if ultimo:
            if relativo:
                lado = tr("a la derecha") if giro > 0 else tr("a la izquierda")
            else:
                lado = tr("al ") + M.cardinal(r2)
            return (clave, tr('{pre}En {metros}, tu destino, {nombre}, queda {lado}.').format(pre=(pre), metros=(M.metros(d1)), nombre=(g['nombre']), lado=(lado)))
        if abs(giro) < 30:
            return (clave, tr('{pre}Sigue recto {metros} hasta {nombre}.').format(pre=(pre), metros=(M.metros(total)), nombre=(g['nombre'])))
        elif relativo:
            accion = (tr("gira a la derecha") if giro > 0 else tr("gira a la izquierda")) + tr(' por {via}').format(via=(via))
        else:
            accion = tr('gira hacia el {cardinal} por {via}').format(cardinal=(M.cardinal(r2)), via=(via))
        g["corto"] = (clave, tr('En {metros}, {accion}.').format(metros=(M.metros(d1)), accion=(accion)))     # para recordarlo en el cruce, en cualquier idioma (1.8.3)
        return (clave, tr('{pre}En {metros}, {accion}. Faltan {metros2} hasta {nombre}.').format(pre=(pre), metros=(M.metros(d1)), accion=(accion), metros2=(M.metros(total)), nombre=(g['nombre'])))

    def giro_gps(self):
        """Giro que pide el GPS en el próximo cruce: -1, 0 o 1 (para el piloto del GPS)."""
        g = self.gps
        if not g or len(g["ruta"]) < 2 or not self.j.veh:
            return 0
        x, y = self.pos()
        p1, p2 = g["ruta"][0], g["ruta"][1]
        if math.hypot(p1[0] - x, p1[1] - y) > 70:
            return 0
        if len(g["ruta"]) == 2 and math.hypot(p2[0] - p1[0], p2[1] - p1[1]) < 15:
            return 0            # lo siguiente ya es la puerta del destino, no un giro
        giro = M.norm180(M.rumbo_a(p2[0] - p1[0], p2[1] - p1[1]) - self.j.veh.rumbo)
        if abs(giro) < 45:
            return 0
        if abs(giro) > 135:
            return 2
        return 1 if giro > 0 else -1

    def _gps(self, dt):
        g = self.gps
        if not g:
            return
        self.t_gps -= dt
        if self.t_gps <= 0:
            self.t_gps = 0.7
            self._recalcular_gps()
            g = self.gps
            if not g:
                return
            x, y = self.pos()
            d = math.hypot(g["dest"][0] - x, g["dest"][1] - y)
            radio = g["radio"] or (16 if self.j.veh else 5)
            # a pie no se da por llegado en mitad de la calzada: el aviso llega al pisar la acera, delante de la puerta
            llegado = d <= radio and (self.j.veh is not None or d < 1.5 or self.mundo.tipo == "mar" or self.mundo.superficie(x, y) != "calzada")
            g["en_etapa"] = bool(llegado and g.get("final"))      # en la parada de un viaje más largo: el aviso basta, la baliza se calla
            if g["en_etapa"]:
                if g.get("avisado") != bool(self.j.veh):          # se repite si llegas de otra manera: lo que hay que hacer cambia
                    g["avisado"] = bool(self.j.veh)
                    self.app.son("llegada")
                    self.decir(tr('Has llegado a {nombre}. {v}').format(nombre=(g['nombre']), v=(self.pista_de_llegada(self._lugar_del_gps()) or tr('Pulsa Intro para continuar el viaje.'))), canal="gps")
                    g["clave"] = "fin"
                return
            elif llegado and not g["auto"] and g["sigue"] is None and (d < 1.5 or not isinstance(g.get("cosa"), Objeto)):       # a un objeto se llega al estar encima, o al recogerlo
                self.app.son("llegada")
                self.app.vibrar(0.2, 0.6, 150)
                if not self._volver_del_desvio(tr('Has llegado a {nombre}.').format(nombre=(g['nombre']))):
                    self.decir(tr('Has llegado a {nombre}. {pista_de_llegada}').format(nombre=(g['nombre']), pista_de_llegada=(self.pista_de_llegada(self._lugar_del_gps()))).strip(), canal="gps")
                    self.gps = None
                return
            if self.cfg["gps_voz"]:
                clave, texto = self._instruccion()
                if clave != g["clave"]:
                    g["clave"] = clave
                    self.decir(texto, canal="gps")
                    pre = tr("En ")                       # «En 40 metros...», en el idioma del juego
                    if texto.startswith(pre) or " " + pre in texto:
                        try:
                            if int(texto.split(pre, 1)[1].split(" ")[0]) < (60 if self.j.veh else 14):
                                g["recordado"] = clave
                        except (ValueError, IndexError):
                            pass
                elif isinstance(clave, tuple) and not isinstance(clave[0], str) and g["recordado"] != clave and g["ruta"]:     # un cruce; en el aire no los hay
                    p1 = (clave[0], clave[1])
                    if math.hypot(p1[0] - x, p1[1] - y) < (40 if self.j.veh else 10):
                        g["recordado"] = clave
                        corto = g.get("corto")
                        self.decir(corto[1] if corto and corto[0] == clave else texto, canal="gps")
        # baliza sonora hacia el siguiente punto
        if not self.cfg["baliza"] or not g["ruta"] or g.get("en_etapa"):
            return
        self.t_baliza -= dt
        if self.t_baliza <= 0:
            x, y = self.pos()
            bx, by = g["ruta"][0]
            final = len(g["ruta"]) == 1
            if not final and not self.j.veh:
                # a pie la baliza suena en la esquina de la acera, no en mitad del cruce
                bx += 7.5 if x >= bx else -7.5
                by += 7.5 if y >= by else -7.5
            d = math.hypot(bx - x, by - y)
            if d > 0.3:
                f = min(d, 22) / d
                self.son("baliza_destino" if final else "baliza", xy=(x + (bx - x) * f, y + (by - y) * f),
                         ref=8, maxd=70, vol=0.8, cat="interfaz")
                self.baliza_afinar(x + (bx - x) * f, y + (by - y) * f)      # de frente, un segundo tono limpio (orientacion.py, 1.8.3)
            self.t_baliza = max(0.3, min(1.6, d / 45.0))

    # ----------------------------------------------------------------- a pie
    def alternar_paseo(self):
        """Caminar solo: el personaje sigue a pie la ruta del GPS sin que haya que llevarlo."""
        if getattr(self, "paseo_auto", False):
            self.parar_paseo(tr("Dejas de caminar solo."))
        elif not self.gps:
            self.app.son("error")
            self.decir(tr("Para caminar solo, marca antes un destino en el GPS con la tecla L."), True)
        else:
            self.paseo_auto = True
            self.t_paseo_atasco = 0.0
            self.app.son("menu_ok")
            self.decir((tr('Caminas solo hacia {nombre}. Pulsa Mayúsculas para correr. Cualquier flecha te detiene.') if self.cfg["correr_alternar"] else
                        tr('Caminas solo hacia {nombre}. Mantén Mayúsculas para correr. Cualquier flecha te detiene.')).format(nombre=(self.gps['nombre'])), True)

    def parar_paseo(self, mensaje=None):
        if getattr(self, "paseo_auto", False):
            self.paseo_auto = False
            if mensaje:
                self.app.son("menu_atras")
                self.decir(mensaje, True)

    def paseo_puede_esperar(self):
        """Caminando solo, ¿se puede parar aquí a esperar? Solo con la opción puesta (paseo_esperar), sin que te busque la
        policía, y nunca encima de la vía del tren, pegad[o|a] a ella ni en medio de la calzada: si ya estás ahí, se termina
        de cruzar (foro, 1.8.2: el paseo se paraba sobre las vías a esperar a un coche y lo arrollaba el tren)."""
        m, j = self.mundo, self.j
        if not self.cfg["paseo_esperar"] or j.estrellas or m.tipo == "mar":
            return False
        if self.paseo_junto_a_via(j.x, j.y) or m.superficie(j.x, j.y) == "calzada":
            return False
        return True

    def paseo_junto_a_via(self, x, y, margen=PASEO_MARGEN_VIA):
        """¿Está el punto sobre la vía del tren o a menos de margen metros de ella (donde el tren te alcanza)?"""
        m = self.mundo
        eje = getattr(m, "tren_eje", None)
        if eje is None:
            return False
        from .mundo import B
        if m.en_via_tren(x, y):
            return True
        return abs((y if eje == "H" else x) - m.tren_n * B) <= 1.6 + margen

    def paseo_espera_tren(self, nx, ny):
        """Caminando solo, ¿hay que esperar antes de acercarse a la vía del tren? Sí si el paso siguiente entra en ella (o
        se pega a ella) y el tren viene por ese lado, o está parado al lado. Con los atropellos realistas, un tren mata: el
        paseo no se le echa encima. Nunca se espera ya en la vía: desde ahí se sigue hasta salir."""
        tren = getattr(self, "tren", None)
        m = self.mundo
        if not tren or getattr(m, "tren_eje", None) is None or not self.paseo_junto_a_via(nx, ny) or not self.paseo_puede_esperar():
            return False
        pos = nx if m.tren_eje == "H" else ny
        if tren.get("parado"):
            return abs(pos - tren["s"]) < 60
        return -10 < (pos - tren["s"]) * tren["sentido"] < 200

    def paseo_espera_trafico(self, nx, ny):
        """Caminando solo, ¿hay que esperar en el bordillo? Sí si el paso siguiente baja a la calzada y viene un vehículo
        por ella que llegaría en pocos segundos. Con los atropellos realistas un camión o un tractor matan: el paseo mira
        antes de cruzar, como haría cualquiera. Solo se espera en la acera, nunca en la calzada ni en la vía."""
        m = self.mundo
        if m.tipo == "mar" or m.superficie(nx, ny) != "calzada" or not self.paseo_puede_esperar():
            self.paseo_vistos = {}
            return False
        # Lo que de verdad viene llega en unos segundos y pasa. Se mira lo que el vehículo avanza de verdad, no solo la
        # velocidad que dice llevar: uno atascado contra algo, parado con el motor en marcha o pegado a ti no viene, y el
        # paseo no se queda en el bordillo para siempre esperándolo.
        vistos, ahora = getattr(self, "paseo_vistos", None) or {}, self.t
        self.paseo_vistos = nuevos = {}
        for v in self.vehiculos:
            if v is self.j.veh or abs(getattr(v, "vel", 0.0)) < 1.0:
                continue
            rx, ry = nx - v.x, ny - v.y
            alcance = max(60.0, abs(v.vel) * 5.0)                  # uno muy rápido (una moto deportiva) llega desde más lejos
            if rx * rx + ry * ry > alcance * alcance:
                continue
            x0, y0, t0, real = vistos.get(id(v)) or (v.x, v.y, ahora, abs(v.vel))
            if ahora - t0 >= 0.5:                                # cada medio segundo, cuánto ha avanzado de verdad
                x0, y0, t0, real = v.x, v.y, ahora, math.hypot(v.x - x0, v.y - y0) / (ahora - t0)
            nuevos[id(v)] = (x0, y0, t0, real)
            vel = min(abs(v.vel), real)
            if vel < 0.5:
                continue
            r = math.radians(v.rumbo)
            hx, hy = math.sin(r), math.cos(r)
            if v.vel < 0:
                hx, hy = -hx, -hy
            delante = rx * hx + ry * hy                          # cuánto le falta para llegar a la altura del paso
            lado = abs(rx * hy - ry * hx)                         # a qué distancia pasa del paso
            if -3 < delante and lado < 5 and delante / vel < 4.5:
                return True
        return False

    def caminar(self, dt):
        j = self.j
        t = self.app.teclas
        if self.forzando:
            self._forzar(dt)
        dx = dy = 0.0
        if self.cfg["movimiento"] == "brujula":
            dy += 1 if pygame.K_UP in t else 0
            dy -= 1 if pygame.K_DOWN in t else 0
            dx += 1 if pygame.K_RIGHT in t else 0
            dx -= 1 if pygame.K_LEFT in t else 0
        else:
            av = (1 if pygame.K_UP in t else 0) - (0.6 if pygame.K_DOWN in t else 0)
            rad = math.radians(j.rumbo)
            dx, dy = math.sin(rad) * av, math.cos(rad) * av
        solo = False
        if getattr(self, "paseo_auto", False) and (not self.app.pila or self.app.pila[-1] is self):      # con un menú abierto, no se camina (foro 1023)
            if dx or dy:
                self.parar_paseo(tr("Dejas de caminar solo."))
            elif not self.gps:
                self.paseo_auto = False             # ha llegado: el GPS ya lo ha dicho
            else:
                ruta = self.gps["ruta"]
                bx, by = ruta[0]
                if len(ruta) > 1:                   # en los cruces intermedios va por la esquina de la acera, no por el centro
                    # La esquina se elige una vez por cruce: si estabas justo en el eje de la calle (al bajar de un coche, o
                    # sobre la vía del tren, que va por el centro), antes la esquina cambiaba de lado a cada paso y te
                    # quedabas temblando en medio, encima de la vía (foro, 1.8.2).
                    lado = getattr(self, "paseo_esquina", None)
                    if not lado or lado[0] != (bx, by):
                        sx = (1 if j.x >= bx else -1) if abs(j.x - bx) > 1.0 else (1 if ruta[1][0] >= bx else -1)
                        sy = (1 if j.y >= by else -1) if abs(j.y - by) > 1.0 else (1 if ruta[1][1] >= by else -1)
                        lado = self.paseo_esquina = ((bx, by), sx, sy)
                    bx += 7.5 * lado[1]
                    by += 7.5 * lado[2]
                ddx, ddy = bx - j.x, by - j.y
                n = math.hypot(ddx, ddy)
                if n > 0.3:
                    dx, dy = ddx / n, ddy / n
                    j.rumbo = M.rumbo_a(dx, dy)
                    solo = True
        if dx == 0 and dy == 0:
            return
        if self.forzando:
            self.forzando["canal"].parar()
            self.forzando = None
            self.decir(tr("Dejas de forzar la cerradura."))
        correr = self.corriendo_ahora()
        vel = (1.3 if j.agachado else 6.0 * (1 + 0.015 * self.nivel("resistencia") + self.sis.habilidades.extra("carrera")) if correr else 2.6) * self.mod_velocidad() * self.mod_necesidades() * self.pol_factor_pie() * self.vc_factor_pie()
        n = math.hypot(dx, dy)
        if self.cfg["movimiento"] == "brujula" and not solo:
            j.rumbo = M.rumbo_a(dx, dy)
            dx, dy = dx / n, dy / n
        tambaleo = self.deriva()
        if tambaleo:
            ang = math.sin(self.t * 1.3) * tambaleo * 1.3
            dx, dy = dx * math.cos(ang) - dy * math.sin(ang), dx * math.sin(ang) + dy * math.cos(ang)
        paso = vel * dt
        nx, ny = j.x + dx * paso, j.y + dy * paso
        movido = 0.0
        ox, oy = j.x, j.y
        if solo and self.paseo_espera_tren(nx, ny):              # caminando solo, se para antes de la vía y deja pasar el tren
            if not getattr(self, "paseo_esperando_tren", False):
                self.paseo_esperando_tren = True
                self.decir(tr("Viene el tren: esperas a que pase antes de cruzar la vía."), True)
            self.t_paseo_atasco = 0.0
            return
        self.paseo_esperando_tren = False
        if solo and self.paseo_espera_trafico(nx, ny):           # y en el bordillo, deja pasar al que viene por la calzada
            if not getattr(self, "paseo_esperando_coche", False):
                self.paseo_esperando_coche = True
                self.decir(tr("Viene un vehículo: esperas en el bordillo a que pase."))
            self.t_paseo_atasco = 0.0
            return
        self.paseo_esperando_coche = False
        if self.borde_paso(nx, ny):                              # el borde del muelle, la vía y el andén (orientacion.py, 1.8.3)
            return

        def libre(x, y):                                         # un vehículo parado tampoco se atraviesa (vehiculos_calle.py)
            return self.mundo.transitable(x, y) and self.vc_bloquea(x, y, ox, oy) is None
        if libre(nx, ny):
            movido = paso
            j.x, j.y = nx, ny
        elif dx and libre(nx, j.y):
            movido = abs(dx) * paso
            j.x = nx
        elif dy and libre(j.x, ny):
            movido = abs(dy) * paso
            j.y = ny
        if solo and movido < paso * 0.5:
            # Caminando solo, si no se puede ir recto hacia el punto (al doblar una esquina se queda un palmo fuera de la acera),
            # se avanza a paso normal por el lado que esté libre, empezando por el que corrige el desvío.
            ejes = sorted((((math.copysign(paso, dx), 0.0), abs(dx)), ((0.0, math.copysign(paso, dy)), abs(dy))), key=lambda e: e[1])
            for (ax, ay), peso in ejes:
                if peso > 0.02 and libre(j.x + ax, j.y + ay):
                    j.x, j.y = j.x + ax, j.y + ay
                    movido = paso
                    break
        if solo:
            self.t_paseo_atasco = self.t_paseo_atasco + dt if movido < paso * 0.5 else 0.0
            if self.t_paseo_atasco > 2.5:
                self.parar_paseo(tr("Hay un obstáculo y no puedo seguir solo. Sigue tú con las flechas."))
        coche = self.vc_bloquea(nx, ny, ox, oy) if movido < paso * 0.5 else None
        if coche is not None:
            self.vc_choque_coche(coche)                          # contra la chapa, no contra una pared
        elif movido < paso * 0.5:
            if self.t - self.t_pared > 0.7:
                self.t_pared = self.t
                self.son("choque_pared", vol=0.7)
                self.app.vibrar(0.4, 0.0, 90)
                if self.t - self.t_pared_voz > 3:
                    self.t_pared_voz = self.t
                    s = self.mundo.superficie(nx, ny)
                    self.decir(tr("Fin de la ciudad. No puedes seguir por aquí.") if s == "fuera" else tr("Pared."))
        if movido <= 0:
            return
        j.stats["metros_pie"] += movido
        self.al_marcar(correr)                                   # corriendo gasta aliento; andando lo recupera (aliento.py)
        if correr:
            self.ganar_xp("resistencia", movido / 25.0)
        self.dist_paso += movido
        if self.dist_paso >= (1.5 if correr else 0.85):
            self.dist_paso = 0.0
            self.pie ^= 1
            s = "via" if self.mundo.tipo != "mar" and self.mundo.sobre_vias(j.x, j.y) else self.mundo.superficie(j.x, j.y)      # sobre las vías se pisa distinto
            nombre = f"paso_{s}{self.pie}"
            if nombre not in self.mez.sonidos:
                nombre = f"paso_acera{self.pie}"
            # la capa de la suela (vida.json, campo «suela» de cada calzado): un golpe breve que acompaña al paso, no otro paso
            from .acustica import suela
            from .vestuario import calzado
            tipo = (calzado(self, j.calzado) or {}).get("suela", "blanda")
            pan = (-.15 if self.pie else .15) if self.cfg["pasos_alternos"] else 0.
            peso = .12 if j.agachado else .32 if correr else .22
            self.son(suela(tipo), vol=peso, pan=pan,
                     tono=(.91 if tipo == "bota" else 1.08 if tipo == "dura" else 1.) * (1.08 if correr else 1.))
            self.son(nombre, vol=0.35 if j.agachado else 0.6, tono=random.uniform(0.93, 1.07), pan=(-0.15 if self.pie else 0.15) if self.cfg["pasos_alternos"] else 0.0)
            if self.pie and self.vc_cojea():                     # con una pierna rota, un pie se arrastra (vehiculos_calle.py)
                self.son("pie_arrastra", vol=0.4, pan=-0.15 if self.cfg["pasos_alternos"] else 0.0)

    def interactuar(self):
        from . import menus_juego as mj
        j = self.j
        x, y = self.pos()
        if self.agente_intro() or self.caza_intro():             # de servicio: detener a quien se ha rendido, o tratar con el conductor que ha parado; o esposar a quien buscas por una recompensa (recompensas.py)
            return
        if self.tm_intro() or self.sis.combate_mas.intro() or self.sis.furgon.intro():      # un testigo (testigos.py), un rehén (combate_mas.py) o la caja de un furgón blindado
            return
        if self.sup_intro():                                     # con la placa de un agente muerto: requisar, pedir paso o sacar información (suplantacion.py)
            return
        mar = self.mundo.tipo == "mar"
        if not j.veh or mar:
            for o in sorted(self.objetos, key=lambda o: o.dist(x, y)):
                if o.dist(x, y) <= (10.0 if mar else 3.0):
                    self.recoger(o)
                    return
        l = self.lugar_al_alcance()
        if l:
            ms = self.misiones_en_lugar(l.id)
            if ms and not self.mision:
                if j.veh and abs(j.veh.vel) > 2:
                    self.decir(tr("Detén el vehículo primero."), True)
                    return
                marcada = next((m for m in ms if m["id"] == getattr(self, "mision_marcada", None)), None)
                from . import mision_al_entrar                   # preguntar si la haces o solo entras, con su opción (1.8.4, foro)
                mision_al_entrar.decidir(self, l, ms, marcada)   # varias aquí y ninguna marcada: eliges tú, no la primera de la lista
                return
            mj.lugar(self, l)
            return
        if not j.veh:
            cerca = [p for p in self.personas if not p.muerto and p.dist(x, y) < 3.5]
            if cerca:
                p = min(cerca, key=lambda p: (p.tipo in ("perro", "aliado"), p.tipo == "aliado", p.dist(x, y)))     # primero la gente de la calle; tu perro y los tuyos siempre están al lado
                if p.tipo == "perro":
                    from . import menus_extra
                    menus_extra.menu_perro(self)
                elif p.tipo == "aliado":
                    self.son("murmullo", xy=(p.x, p.y))
                    self.decir(f"{p.nombre}: " + random.choice((tr("Aquí estoy. Tú mandas."), tr("Todo tranquilo por ahora."), tr("Yo te cubro."), tr("Cuando quieras nos movemos.")))
                               + " " + self.salud_aliado_txt(p), True)
                elif p.hostil:
                    self.decir(tr('{nombre} no quiere hablar.').format(nombre=(p.nombre)), True)
                elif p.estado == "huye":
                    self.decir(tr('{nombre} pasa corriendo, muerto de miedo, y no se para.').format(nombre=(p.nombre)), True)
                else:
                    self.son("murmullo", xy=(p.x, p.y))
                    self.decir(f"{p.nombre}: {random.choice(gente.lista('frases'))}", True)
                return
        self.decir(tr("Aquí no hay nada con lo que interactuar. Pulsa Tabulador para explorar con el radar."), True)

    def recoger(self, o):
        j = self.j
        if o.tipo == "mision" and self.mision_abrir(o):          # una caja que tarda en abrirse: empieza, y se coge sola al acabar
            return
        if o.tipo == "mision" and getattr(o, "rehen", False):    # tu familiar, en el rescate: le desatas (familia_peligro.py)
            self.fp_liberar(o)
            return
        if o.tipo == "golpes_oficios":                           # un punto del golpe, una puerta de servicio, un escombro, un recado... (golpes_oficios.py)
            self.go_recoger(o)
            return
        if o.canal:
            o.canal.parar()
        if o in self.objetos:
            self.objetos.remove(o)
        o.recogido = True
        if o.tipo == "mascota":                                  # la mascota perdida: la coges, o se escapa (mascotas.py)
            o.recogido = False
            self.masc_coger(o)
            return
        if o.tipo == "casquillos":                               # los casquillos que dejaste: una prueba menos (pruebas_crimen.py)
            self.pc_recoger(o)
            return
        if o.tipo in ("municion", "arma"):                       # lo que suelta un enemigo caído
            self.recoger_botin(o)
            return
        if o.tipo == "valor":                                    # un objeto de valor: a la mochila, si cabe (mochila.py)
            self.moc_recoger(o)
            return
        if o.tipo == "placa_policia":                            # la placa de un agente muerto (suplantacion.py, 1.8.4)
            self.sup_coger_placa(o)
            return
        self.son("recoger", cat="interfaz")
        if o.tipo == "dinero" and not self.sis.policia_pruebas.recoger(o):      # de agente, el de un caído es una prueba
            self.dar_dinero(o.valor, tr("Recoges dinero"))
        elif o.tipo == "casete":
            j.casetes.append(o.tag)
            n = len(j.casetes)
            total = self.total_casetes()
            premio = self.precio("casete_premio", 250)
            self.dar_dinero(premio)
            self.decir(tr('Has encontrado un objeto de colección, {nombre}: llevas {n} de {total}. Premio de {premio} euros.').format(nombre=(o.nombre), n=(n), total=(total), premio=(premio)))
            # Cada cinco, un premio. Ni estos ni el lote completo dan fama en la calle: encontrar cosas no es cosa
            # del mundo del delito, y la subían a quien juega limpio sin que lo buscara (issue 28).
            if n % 5 == 0 and n != total:
                self.dar_dinero(self.precio("casete_cinco", 1000))
                self.decir(tr('Ya son {n}. Un coleccionista te adelanta {precio} euros.').format(n=(n), precio=(self.precio('casete_cinco', 1000))))
            if n == total:
                self.dar_dinero(self.precio("casete_todos", 20000))
                self.decir(tr('¡Has encontrado todos los objetos de colección! Un coleccionista te paga {precio} euros por el lote completo.').format(precio=(self.precio('casete_todos', 20000))))
        elif o.tipo == "mision":
            self.decir(tr('Tienes: {nombre}.').format(nombre=(o.nombre)))
            if self.mision and self.mision.get("objeto") is o:
                self.mision["objeto"] = None
                self.mision["recogido"] = True

    def vehiculo_estado_txt(self, v):
        """Mayúsculas W al volante: cómo está el vehículo. Su estado, la velocidad, sus mejoras (el blindaje), el combustible
        y las averías. Antes iba todo en la V."""
        from . import sistemas
        t = tr('{nombre}, a {int} kilómetros por hora, estado {int2} por ciento.').format(nombre=v.nombre, int=int(abs(v.vel) * 3.6), int2=int(100 * v.salud / v.salud_max))
        mejoras = sistemas.resumen(v)
        if mejoras:
            t += " " + mejoras.rstrip(".") + "."
        return t + self.altura_txt(v) + self.combustible_txt(v) + self.averias_txt(v)

    def fecha_txt(self, dia=None):
        """El día dicho como prefiere quien juega (Opciones, Orientación y avisos): con su número, con su nombre o con los dos.
        El primer día de la partida es lunes, como en los horarios de los locales."""
        from .encuentros import dia_semana
        dia = self.dia if dia is None else dia
        semana = (tr("lunes"), tr("martes"), tr("miércoles"), tr("jueves"), tr("viernes"), tr("sábado"), tr("domingo"))[dia_semana(self, dia)]
        modo = self.cfg["dia_semana"]
        if modo == "nombre":
            return semana
        if modo == "numero":
            return tr("día {dia}").format(dia=dia)
        return tr("{semana}, día {dia}").format(semana=semana, dia=dia)

    def salud_max_aliado(self, a):
        return float(getattr(a, "salud_max", 0) or max(95.0, a.salud))

    def salud_aliado_txt(self, a):
        return tr('Salud {n} por ciento.').format(n=int(100 * max(0.0, a.salud) / self.salud_max_aliado(a)))

    def aliado_herido_cerca(self):
        """Uno de los tuyos herido, a tu lado: con tu salud al máximo, la Z le cura a él."""
        x, y = self.pos()
        cerca = [a for a in self.personas if a.tipo == "aliado" and not a.muerto and a.dist(x, y) < 4 and a.salud < self.salud_max_aliado(a)]
        return min(cerca, key=lambda a: a.dist(x, y)) if cerca else None

    def usar_botiquin(self):
        j = self.j
        lleno = j.salud > j.salud_max - 1                              # a menos de un punto se dice «100»: no se gasta para nada
        herido = self.aliado_herido_cerca() if lleno else None
        if j.objetos.get("botiquin", 0) <= 0:
            self.app.son("error")
            self.decir(tr("No te quedan botiquines."), True)
        elif herido is not None:
            j.objetos["botiquin"] -= 1
            from .biblioteca import extra_botiquin               # con primeros auxilios, el botiquín cura más (biblioteca.py)
            herido.salud = min(self.salud_max_aliado(herido), herido.salud + 50 + extra_botiquin(self))
            self.son("curar", cat="interfaz")
            self.decir(tr('Curas a {nombre} con un botiquín. {salud} Te quedan {botiquin}.').format(nombre=herido.nombre, salud=self.salud_aliado_txt(herido), botiquin=j.objetos['botiquin']), True)
        elif lleno:
            self.app.son("error")
            self.decir(tr("Tu salud ya está al máximo: guardas el botiquín."), True)
        else:
            j.objetos["botiquin"] -= 1
            from .biblioteca import extra_botiquin
            j.salud = min(j.salud_max, j.salud + 50 + extra_botiquin(self))
            self.son("curar", cat="interfaz")
            self.decir(tr('Usas un botiquín. Salud {int}. Te quedan {botiquin}.').format(int=(int(j.salud)), botiquin=(j.objetos['botiquin'])) + self.vc_botiquin(), True)

    def teletransportar(self, x, y):
        j = self.j
        if j.veh:
            self.salir_vehiculo(forzado=True)
        j.x, j.y = self.mundo.punto_libre(x, y)
        self.cruce_act = self.mundo.cruce(j.x, j.y)
        self.lugar_act = self.lugar_cercano(7)

    # ------------------------------------------------------------ actualización
    def mayus_soltada(self):
        """Con «correr con una pulsación»: al soltar la Mayúsculas izquierda sin haber pulsado nada más, cambia entre andar y correr."""
        if getattr(self, "_mayus_sola", False) and pygame.K_LSHIFT not in self.app.teclas:
            self._mayus_sola = False
            if self.cfg["correr_alternar"] and not self.j.veh:
                self.correr_fijo = not getattr(self, "correr_fijo", False)
                self.app.son("menu_mover")
                self.decir(tr("Correr.") if self.correr_fijo else tr("Andar."), True)

    def actualizar(self, dt):
        dt = min(dt, 0.05)
        j = self.j
        self.t += dt
        if self.jus_actualizar(dt):                              # en la cárcel, la cárcel es el mundo: su menú, y nada se mueve (justicia.py)
            return
        for reflejo in self.reflejos[:]:
            cuando, sonido, pos, ganancia, maxd, ref, toma = reflejo
            if self.t >= cuando:
                self.reflejos.remove(reflejo)
                c = self.mez.sonar(sonido, xy=pos, vol=ganancia, maxd=maxd, ref=ref, tono=.94, toma=toma, reflejo=True)
                c.velo = .55
        self.mayus_soltada()
        if self.resumen_pendiente and self.t > 2.0 and not self.mision:
            self.resumen_pendiente = False
            self.decir(tr("Hace días que no jugabas. ") + self.resumen_historia() + tr(" Lo tienes también en el móvil, en Diario."))
        if getattr(self, "_upnp_aviso", None):
            aviso, self._upnp_aviso = self._upnp_aviso, None
            self.decir(aviso)
        dt = self._paso_lento(dt)
        if self.cubierto and (j.veh or math.hypot(j.x - self.cubierto[0], j.y - self.cubierto[1]) > 0.8):
            self.dejar_cobertura()
        if self.acompanante:
            from . import sistemas
            sistemas.paso_acompanante(self, dt)
        if self.j.quedadas or (getattr(self, "chofer", None) or {}).get("pareja"):      # con tu pareja de camino, aunque ya no haya quedada
            from . import encuentros
            encuentros.actualizar(self, dt)
        self.actualizar_capo(dt)                                 # de noche, alguien puede intentar atracarte (capo.py)                      # avisos, llegadas y plantones de lo que has quedado
        if self.mundo.tipo != "mar":
            from . import transporte
            transporte.paso(self, dt)                           # tranvías por las vías, y los trenes y aviones que se oyen de lejos
        j.stats["tiempo"] += dt
        self._tiempo(dt)
        if self.caida:
            self.paso_caida(dt)                                 # en el aire, con el paracaídas (acrobacias.py)
        elif j.veh:
            self.conducir(dt)
        elif self.mundo.tipo == "mar":
            if self.nadar(dt):
                return                                          # te has ahogado o has llegado a un muelle: ha cambiado el mapa
        else:
            self.caminar(dt)
        if self.pesca:
            self.actualizar_pesca(dt)
        self.actualizar_vehiculos(dt)
        self.actualizar_chofer(dt)
        self.actualizar_personas(dt)
        self.actualizar_policia(dt)
        self.actualizar_persecucion(dt)                          # controles, pinchos, perros, unidades especiales y la radio (persecucion.py)
        self.actualizar_combate(dt)
        if self.transicion:
            return
        self.actualizar_mision(dt)
        self.actualizar_trabajo(dt)
        self.actualizar_extras(dt)
        self.actualizar_limpieza(dt)                             # quien tira basura cerca del agua (limpieza.py)
        self.actualizar_tactica(dt)                              # el teléfono de los receptadores (tactica.py)
        self.actualizar_vehiculos_calle(dt)                      # lesiones, fuegos, bomberos, manguera, grúa y coches parados (vehiculos_calle.py)
        self.actualizar_aliento(dt)                              # cansarse al correr (aliento.py)
        self.actualizar_pasajeros(dt)                            # las puertas de los que suben y bajan contigo (pasajeros.py)
        self.actualizar_agenda(dt)                               # los avisos de la agenda (agenda.py)
        self.actualizar_ayudas(dt)                               # cómo va el enemigo fijado (ayudas_juego.py)
        self.actualizar_defensa(dt)                              # el gas pimienta: quien lo ha recibido tose hasta que se le pasa (defensa.py)
        self.actualizar_iglesias(dt)                             # las campanas de misa y la banda de la procesión (iglesias.py)
        self.actualizar_familia(dt)                              # el parto que llega y los avisos del colegio (familia.py, 1.8.3)
        self.actualizar_mascotas(dt)                             # la mascota perdida que buscas: dónde está, el olfato de tu perro y la entrega (mascotas.py)
        self.actualizar_social_foro(dt)                          # quien te lleva en coche, el coche de tu pareja, la quedada y el soplo (social_foro.py)
        self.actualizar_foro_banda(dt)                           # la llamada de la reserva de la policía con un encargo especial (reserva_policia.py)
        self.actualizar_familia_peligro(dt)                      # los avisos de la amenaza, el secuestro, el plazo y la entrega del rescate (familia_peligro.py)
        self.actualizar_golpes_oficios(dt)                       # el reconocimiento, los uniformes, los casos, los sitios, los recados y las carreras ilegales (golpes_oficios.py)
        self.actualizar_suplantacion(dt)                         # el disfraz de policía y la placa de un agente muerto (suplantacion.py, 1.8.4)
        self.actualizar_mente(dt)                                # el estrés que baja, el latido cuando aprieta y la crisis (mente.py, 1.8.3)
        self.actualizar_vida_sigue(dt)                           # la ropa que se mancha, la sangre que delata y los fans (vida_sigue.py, 1.8.3)
        self.actualizar_torneos(dt)                              # por la mañana, la radio anuncia los torneos de hoy (torneos.py)
        self.actualizar_crimen_memoria(dt)                       # testigos que corren, rivales, pruebas, rumores, bandas, vigilancia y grupos (crimen_memoria.py)
        self.actualizar_orientacion(dt)                          # los cuatro lados, la exploración, los bordes y las demás balizas (orientacion.py, 1.8.3)
        self.actualizar_volante(dt)                              # el carril, la cuenta atrás, la frenada y el copiloto (volante.py, 1.8.3)
        self.actualizar_amenazas(dt)                             # el clic de la mira apuntando a mano (amenazas.py, 1.8.3)
        self.actualizar_mundo_cuenta(dt)                         # la calma, los buenos días, el tiempo, las fiestas y sus carteristas (mundo_cuenta.py, 1.8.3)
        self.actualizar_politica(dt)                             # las cámaras del puerto, si las ha puesto el ayuntamiento (politica.py, 1.8.3)
        __import__("juego.epocas", fromlist=["x"]).actualizar(self, dt)      # la gente se fija en lo que no es de su época (epocas.py, 1.8.4)
        __import__("juego.mecanico_mas", fromlist=["x"]).actualizar(self, dt)   # llamadas de mecánico a domicilio y chapuzas (mecanico_mas.py, 1.8.4)
        __import__("juego.caos", fromlist=["x"]).actualizar(self, dt)        # humos, dueños que salen, denuncias y quien te la tiene jurada (caos.py, 1.8.4)
        __import__("juego.pareja_se_entera", fromlist=["x"]).actualizar(self, dt)   # notar que te sigue el detective de tu pareja (1.8.4, foro)
        self.actualizar_vida_prot(dt)                            # lo que comenta la gente de tu aspecto y tus otros protagonistas en la calle
        self.actualizar_trucos(dt)                               # lo que se mueve solo con los trucos puestos (trucos_mundo.py)
        self.actualizar_estadio(dt)                              # el público del Municipal cuando juega en casa el Atlético (estadio.py)
        self.actualizar_adultos(dt)
        self.actualizar_calle(dt)
        self.actualizar_reconquista(dt)
        self.actualizar_guerra(dt)
        self.actualizar_domicilio(dt)
        self.actualizar_atracos(dt)
        self.actualizar_golpe(dt)
        self.actualizar_vuelo(dt)
        self.actualizar_tuneo(dt)
        self.actualizar_acrobacias(dt)
        self.actualizar_reto(dt)
        self.actualizar_reacciones(dt)
        self.actualizar_convivencia(dt)
        self.actualizar_mudanza(dt)                              # en los mapas, solo la casa de tu pareja que conoces (mudanza.py, issue 83)
        __import__("juego.constructor", fromlist=["x"]).actualizar(self, dt)      # las oficinas, los solares y lo que has construido, en los mapas (constructor.py, issue 91)
        self.actualizar_agente(dt)
        self.actualizar_honrado(dt)
        self.actualizar_imperio(dt)                              # el viaje del contrabando y los pedidos de exportación (imperio.py)
        self.actualizar_caza(dt)
        self.t_poblar -= dt
        if self.t_poblar <= 0:
            self.t_poblar = 0.6
            self._poblar()
        self._avisos(dt)
        self._gps(dt)
        self._ambiente(dt)
        x, y = self.pos()
        if j.veh:
            self.oy_rumbo += M.norm180(j.veh.rumbo - self.oy_rumbo) * min(1.0, dt * 4)
        self.mez.situar_oyente(x, y, self.frente())
        if self.t >= self.t_acustica or self.mez.mapa_acustico is not self.mundo:
            self.t_acustica = self.t + .14
            self.mez.instante = self.t
            self.mez.mapa_acustico = self.mundo
            self.mez.obstaculos = [v for v in self.vehiculos if v is not j.veh and not v.muerto
                                   and abs(v.x - x) < 120 and abs(v.y - y) < 120
                                   and not v.modelo.get("vuela") and not v.modelo.get("barco")
                                   and not dos_ruedas(v.modelo)]
        # dónde suena todo: el eco del barrio, y la altura si vas volando: los dos motores alejan con ella la calle
        # (efectos y ambiente), y el envolvente además la pone por debajo
        from .audio_al import entorno_de
        self.mez.entorno = entorno_de(self.mundo.barrio(x, y).get("ambiente", ""))
        if self.mez.entorno == "calle" and self.mundo.tipo != "mar":
            # Dos fachadas enfrentadas a ambos lados de la vía.
            for dx, dy in ((14, 0), (0, 14)):
                if all(self.mundo.superficie(x + lado * dx, y + lado * dy) == "pared" for lado in (-1, 1)):
                    self.mez.entorno = "callejon"
                    break
        alt = self.vuelo_alt()
        self.mez.altura = 0.0 if alt <= 0 else (35.0 if not self.vuelo_real() else min(110.0, 20.0 + alt * 0.15))
        if self.caida:                                           # cayendo en paracaídas, la calle también se aleja con la altura
            self.mez.altura = min(110.0, 20.0 + self.caida["alt"] * 0.15)

    def _tiempo(self, dt):
        minuto_antes = int(self.reloj)
        antes = int(self.reloj // 60)
        minutos = dt * self.ritmo_reloj()                        # con el día de 48 minutos, un minuto del juego cada dos segundos (duracion_dia.py)
        self.reloj += minutos
        self.pasar_necesidades(minutos)
        self.pasar_perro(minutos)
        self.eventos.emitir("tiempo", minutos=minutos, dt=dt)    # la lotería, las ventanillas y lo que escuche (eventos.py)
        if self.en_servidor:
            self.reloj = min(self.reloj, 1439.9)                 # en un servidor, el día lo cambia el servidor para todos a la vez
        elif self.reloj >= 1440:
            self.reloj -= 1440
            self.dia_nuevo(self.dia + 1)
        if self.j.relaciones and int(self.reloj) != minuto_antes and not self.en_servidor:
            from . import encuentros                             # una invitación a salir: el móvil suena si no molesta (1.7.7)
            encuentros.avisar_llamada(self)
        hora = int(self.reloj // 60)
        if hora != antes:
            r = 1.0 if self.en_servidor or self.cl_activo() else random.random()     # y también si llueve (con el tiempo variado, lo decide clima.py)
            if self.cl_activo():
                self.cl_hora()
            if self.lluvia and r < 0.4:
                self.lluvia = False
                self.son("pajaro", cat="ambiente")
                self.decir(tr("Deja de llover."), prioridad="secundario")
            elif not self.lluvia and r < 0.08 and not self.sis.fases.seco():
                self.lluvia = True
                self.son("trueno", cat="ambiente")
                self.sis.avisos_voz.corto(tr("Empieza a llover. El asfalto mojado alarga las frenadas."), prioridad="secundario")
            # las horas del día también se oyen
            h = hora % 24
            if h == 7:
                self.son("gallo" if self.mundo.tipo != "mar" else "gaviota", cat="ambiente", vol=0.6)
                self.decir(tr("Amanece."), prioridad="secundario")
            elif h == 21:
                self.son("buho" if self.mundo.tipo != "mar" else "sirena_barco", cat="ambiente", vol=0.5)
                self.decir(tr("Anochece."), prioridad="secundario")
            elif h == 0 and self.mundo.tipo != "mar":
                self.son("campanadas", cat="ambiente", vol=0.5)

    def dia_nuevo(self, dia):
        """Empieza el día `dia`: al pasar la medianoche jugando, durmiendo o porque lo dice el servidor. Lo de siempre, y luego
        el evento «dia_nuevo» para quien lo escuche (eventos.py, issue 102)."""
        self.dia = dia
        self.plazas_usadas.clear()
        self.sis.presente.dia(lambda: self.sis.avisos.agrupar(self._cobrar_negocios))      # en otra época, no (presente_pausa.py); lo dicho, en un parte (avisos_juego.py)
        self.sortear_dia()
        self.eventos.emitir("dia_nuevo", dia=dia)

    def _cobrar_negocios(self):
        ingresos = {}
        for pid in self.j.propiedades:
            l = self.lugares.get(pid)
            if l and l.tipo == "negocio":
                ingresos[l.id] = int(self.ingreso_negocio(l) * self.sis.apagones.factor_negocio(l) * self.sis.negocios.factor(l) * self.sis.desgaste.factor_negocio(l) * self.sis.clientela.factor(l) * self.sis.negocios_mas.factor(l))      # lo vendido y lo de cada negocio nuevo (1.8.6)
        self.repartir_ingresos_negocios(sum(ingresos.values()), ingresos)
        self.cobrar_banco()
        self.ingresos_territorios()
        from . import locales
        locales.dia(self)                                        # los locales que has tomado: lo que dan y lo que trama su dueño de antes (issue 55)
        self.dia_limpieza()                                      # el agua que nadie limpia se ensucia un poco (limpieza.py)
        self.dia_tactica()                                       # un encargo de suministro que pasa la gracia se pierde (tactica.py)
        self.dia_iglesias()                                      # los cepillos y la boda a la que no fuiste (iglesias.py)
        self.dia_trucos()                                        # los negocios a plazos, el personal, las mejoras, tus conocidos y el mercado (trucos_mundo.py)
        self.dia_vida_prot()                                     # el pelo y la barba crecen, y el cuerpo hace cuentas (vida_protagonista.py)
        self.dia_estadio()                                       # las apuestas al fútbol y el final de la temporada (estadio.py)
        self.dia_biblioteca()                                    # los préstamos que vencen y los que van con retraso (biblioteca.py)
        self.dia_trabajos_mundo()                                # la parcela del campo: el agua, las hierbas y la cosecha (trabajos_mundo.py)
        self.dia_museos()                                        # la exposición sin ti y la investigación del golpe (museos.py)
        self.dia_justicia()                                      # la conducta y la redención dentro, y los contactos de la cárcel fuera (justicia.py)
        self.dia_talleres()                                      # tus talleres: los mecánicos, la fama y el calor del desguace clandestino (talleres.py)
        self.dia_banda_propia()                                  # tu banda: tareas, mando, candidatos, sede y la calma tras disolverla (banda_propia.py)
        self.dia_funeraria()                                     # los tuyos que cayeron y nadie despidió (funeraria.py, 1.8.3)
        self.dia_ceder()                                         # desde cuándo es tuyo cada negocio, para la marca al cederlo (ceder.py)
        self.dia_divorcio()                                      # los trámites del divorcio, la firma y la pensión (divorcio.py)
        self.dia_familia()                                       # tus hijos: crecer, cuidarlos, cumpleaños, gastos y servicios sociales (familia.py)
        self.dia_mascotas()                                      # alguien pierde su gato o su perro y lo cuenta en El Muelle (mascotas.py)
        self.dia_social_foro()                                   # el coche de tu pareja, los sueños de la gente y tus contactos de la cárcel (social_foro.py)
        self.dia_foro_banda()                                    # el precio de la protección, los vehículos prestados y la reserva de la policía (foro_banda.py)
        __import__("juego.caos", fromlist=["x"]).dia(self)       # la carta de la aseguradora por tus destrozos (caos.py, 1.8.4)
        __import__("juego.pareja_se_entera", fromlist=["x"]).dia(self)   # lo que tu pareja descubre días después y su detective (1.8.4, foro)
        __import__("juego.cafeina", fromlist=["x"]).dia(self)    # la tolerancia al café baja si no abusas (1.8.4, foro)
        self.dia_familia_peligro()                               # tu vida delictiva pone en peligro a los tuyos: la amenaza que crece y el plazo (familia_peligro.py)
        self.dia_golpes_oficios()                                # los recados de los vecinos, la caja de los sitios recuperados y la carrera de esta noche (golpes_oficios.py)
        self.dia_mente()                                         # los pensamientos, los hábitos, las secuelas y el diario (mente.py, 1.8.3)
        self.dia_vida_sigue()                                    # los cumpleaños, la edad, el duelo y la ropa que se gasta (vida_sigue.py, 1.8.3)
        self.dia_torneos()                                       # quien no fue a su torneo pierde la inscripción, y los campeones de ayer (torneos.py)
        self.dia_mundo_cuenta()                                  # la crónica, el periódico de hoy y la estación (mundo_cuenta.py, 1.8.3)
        self.dia_poder()                                         # los relevos, las venganzas y quien te vio y quiere cobrar (poder.py, 1.8.3)
        self.dia_politica()                                      # la campaña, el recuento, el pleno y lo de hoy en el periódico (politica.py, 1.8.3)
        self.dia_crimen_memoria()                                # se olvidan los rumores, conspiran las bandas, baja la vigilancia... (crimen_memoria.py)
        from . import sistemas
        sistemas.paga(self)
        sistemas.sucesos_territorio(self)
        self.rentas_decisiones()
        self.mover_bolsa()
        self.dia_adultos()
        self.dia_intimidad()
        self.dia_convivencia()
        self.dia_mudanza()                                       # su propuesta de mudarte a su casa, los gastos y sus normas (mudanza.py, issue 83)
        __import__("juego.constructor", fromlist=["x"]).dia(self)      # tus obras: permisos, materiales, obreros, el inspector, averías, pisos y alquileres (issue 91)
        self.dia_alquiler()
        self.dia_seguro()
        self.dia_capo()                                          # tu gente, tus laboratorios, tus casas y el gestor (capo.py)
        self.dia_imperio()                                       # el taller, el almacén y las discotecas (imperio.py)
        self.dia_pactos()
        self.dia_reconquista()
        self.dia_honrado()
        n = sum(1 for p in self.personas if p.tipo == "aliado" and not p.muerto and not getattr(p, "de_banda", False))      # la banda cobra aparte
        if n:
            coste = self.precio("guardaespaldas_sueldo", 200) * n
            if self.j.dinero >= coste:
                self.j.dinero -= coste
                self.decir(tr('Pagas {coste} euros de sueldo a tus guardaespaldas.').format(coste=(coste)), prioridad="secundario")
            else:
                self.personas = [p for p in self.personas if p.tipo != "aliado" or getattr(p, "de_banda", False)]
                self.decir(tr("No puedes pagar a tus guardaespaldas y se marchan."))

    def pasar_horas(self, horas, dormir=False):
        self.pasar_necesidades(horas * 60, durmiendo=dormir)
        self.pasar_perro(horas * 60)
        if self.en_servidor:
            return                                               # en un servidor el reloj es de todos: dormir no lo adelanta
        self.pasar_efectos(horas * 60 * self.segundos_por_minuto())      # las sustancias también se pasan (adultos.py), con lo que dura el día (duracion_dia.py)
        self.reloj += horas * 60
        while self.reloj >= 1440:
            self.reloj -= 1440
            self.dia_nuevo(self.dia + 1)
        self.rec_pasar_horas(horas)
        self.eventos.emitir("pasar_horas", horas=horas, dormir=dormir)     # la calle mientras no estabas (calle_ausencia.py)

    def _avisos(self, dt):
        j = self.j
        x, y = self.pos()
        b = self.mundo.barrio(x, y)
        if b["id"] != self.barrio_act:
            primera = self.barrio_act is None
            self.barrio_act = b["id"]
            nuevo = b["id"] not in j.barrios_vistos and self.mundo.tipo != "recinto"
            if nuevo:
                j.barrios_vistos.append(b["id"])
            if self.cfg["anunciar_barrios"] and not primera and not self.piloto_calla("barrios"):      # con el piloto, según Opciones
                # la primera vez que pisas un barrio, además del nombre, cómo es
                if nuevo and self.cfg["describir_zonas"] and b.get("descripcion"):
                    self.decir(tr('Entras en {nombre} por primera vez. {barrio_desc}').format(nombre=(b['nombre']), barrio_desc=(self.barrio_desc(b))))
                else:
                    self.decir(tr('Entras en {nombre}.').format(nombre=(b['nombre'])))
        if not j.veh or not self.modo_asistido():
            c = self.mundo.cruce(x, y)
            if c != self.cruce_act:
                self.cruce_act = c
                if c and self.cfg["anunciar_cruces"]:
                    self.son("cruce", cat="interfaz", vol=0.6)
                    self.decir(self.mundo.describir(x, y) + ".", canal="cruces")
        s = self.mundo.superficie(x, y)
        if not j.veh and self.mundo.tipo != "mar":
            s = self.mundo.sobre_vias(x, y) or s                # a pie se avisa al pisar las vías, del tranvía o del tren, como con la acera o la calzada
        if s != self.sup_act:
            if self.cfg["anunciar_superficie"] and not j.veh and self.sup_act is not None:
                self.decir(M.SUPERFICIE_TXT[s].capitalize() + ".")
            self.sup_act = s
        self.t_lugares -= dt
        if self.t_lugares <= 0:
            self.t_lugares = 0.3
            self._lugares_cercanos(x, y)
            self.recordar_disparo_veh()
        # semáforo acústico del cruce más cercano
        if self.cfg["semaforos"] and not j.veh and self.mundo.tipo != "mar":
            self.t_semaforo -= dt
            if self.t_semaforo <= 0:
                i = self.mundo._idx(x, self.mundo.NX)
                jj = self.mundo._idx(y, self.mundo.NY)
                cx, cy = i * M.B, jj * M.B
                if math.hypot(cx - x, cy - y) < 32:
                    if self.mundo.verde_vertical(i, jj, self.t):
                        self.son("semaforo_tic", xy=(cx, cy), ref=6, maxd=40, vol=0.5)
                        self.t_semaforo = 0.25
                    else:
                        self.son("semaforo_pio", xy=(cx, cy), ref=6, maxd=40, vol=0.5)
                        self.t_semaforo = 0.9
                else:
                    self.t_semaforo = 0.5

    def lugar_abierto(self, l):
        req = l.get("requiere")
        return not req or req in self.completadas

    def _lugares_cercanos(self, x, y):
        j = self.j
        radio = 26 if self.mundo.tipo == "mar" else 16 if j.veh else 7
        mejor = None
        activos = set()
        marcas = {m["lugar"] for m in self.misiones_disponibles() if (not m.get("tutorial") or m["id"] == "tut01") and not m.get("explicacion")} if not self.mision else set()
        for l in self.mundo.lugares.values():
            d = math.hypot(l.x - x, l.y - y)
            if d <= radio and (mejor is None or d < mejor[0]):
                mejor = (d, l)
            alc = 160 * self.ast_alcance_mar() if self.mundo.tipo == "mar" else 48      # de noche, con las luces del astillero, más lejos
            if d < alc + 7 and self.cfg["localizador"]:
                activos.add(l.id)
                if l.id not in self.canales_lugar:
                    self.canales_lugar[l.id] = self.son(l.sonido, xy=(l.x, l.y), bucle=True, ref=3 if alc < 100 else 12, maxd=alc, vol=0.7, cat="ambiente")
            # lo que se oye por la puerta de un local abierto (acustica.json): su música o su charla, nunca la señal del lugar
            from .acustica import datos as acustica_datos, fuga_local
            alcance_puerta = acustica_datos().get("fuga_locales", {}).get("distancia", 24)
            fuga = fuga_local(l) if d < alcance_puerta else None
            if fuga and self.lugar_abierto(l):
                from .encuentros import local_abierto
                if local_abierto(self, l)[0]:
                    clave = "puerta:" + l.id
                    activos.add(clave)
                    if clave not in self.canales_lugar:
                        self.canales_lugar[clave] = self.son(fuga, xy=(l.x, l.y), bucle=True, cat="ambiente",
                                                            ref=3., maxd=float(alcance_puerta), vol=.32)
                    self.canales_lugar[clave].velo = min(.82, .22 + d / 32.)
            if l.id in marcas and d < 80:
                clave = "m:" + l.id
                activos.add(clave)
                if clave not in self.canales_lugar:
                    self.canales_lugar[clave] = self.son("loc_mision", xy=(l.x, l.y), bucle=True, ref=6, maxd=80, vol=0.9, cat="ambiente")
        for k in [k for k in self.canales_lugar if k not in activos]:
            self.canales_lugar.pop(k).parar()
        nuevo = self.lugar_al_alcance() if mejor else None
        if nuevo is not self.lugar_act:
            self.lugar_act = nuevo
            if nuevo:
                if nuevo.id not in j.visitados and self.mundo.tipo != "recinto":
                    j.visitados.append(nuevo.id)
                if self.cfg["anunciar_lugares"]:
                    extra = ""
                    if nuevo.id in marcas and (m := self.mision_en_lugar(nuevo.id)) is not None:     # foro 960: sin misión, como un sitio más
                        aviso = self.mision_vehiculo_txt(m)      # antes de aceptarla: si te dan vehículo, si hay que traerlo o si puedes elegir
                        extra = __import__("juego.mision_al_entrar", fromlist=["x"]).anuncio_txt(self, m, aviso)     # según la opción: empezarla o elegir (1.8.4, foro)
                    elif j.veh and nuevo.tipo not in ("taller", "desguace", "casa", "carrera", "salida", "muelle"):
                        extra = self.sis.ventanilla_comida.anuncio(nuevo)
                    elif nuevo.tipo == "salida":
                        extra = " " + self.pista_de_llegada(nuevo)
                    elif nuevo.tipo in ("muelle", "embarcadero", "estacion", "pesca"):
                        extra = tr(" Pulsa Intro.")
                    elif nuevo.tipo != "monumento" or self.es_iglesia_activa(nuevo) or self.es_ciudad_activa(nuevo) or self.es_trabajo_mundo(nuevo) or self.es_museo_activo(nuevo) or self.es_juzgado_activo(nuevo) or self.alc_es_despacho(nuevo):
                        extra = tr(" Pulsa Intro para entrar.")
                    if not j.veh and nuevo.id not in marcas:
                        extra = __import__("juego.nochevieja", fromlist=["x"]).anuncio_txt(self, nuevo) or extra     # en Nochevieja, la plaza (1.8.4, foro)
                    self.decir(nuevo.nombre + "." + extra)
        # objetos: bucle localizador y recogida automática del dinero
        for o in list(self.objetos):
            d = o.dist(x, y)
            suena = self.botin_sonido(o)                         # el botín, con su timbre y su filtro (orientacion.py, 1.8.3)
            if d < 50 and o.canal is None and suena:
                o.canal = self.son(suena, xy=(o.x, o.y), bucle=True, ref=3, maxd=50, vol=0.8)
            elif (d > 60 or not suena) and o.canal is not None:
                o.canal.parar()
                o.canal = None
            if (o.tipo in ("dinero", "municion", "arma", "valor") and d < 1.8 and not j.veh and not getattr(o, "no_auto", False)
                    and self.cfg["recoger_al_pasar"]):
                self.recoger(o)

    def _ambiente(self, dt):
        x, y = self.pos()
        b = self.mundo.barrio(x, y)
        nombre = b["ambiente"]
        techo = self.mundo.tipo == "recinto"                     # bajo techo (el pabellón): ni noche, ni lluvia, ni pájaros
        noche = self.es_noche() and not techo
        lluvia = self.lluvia and not techo
        if nombre != self.amb_nombre and self.mez.pedir(nombre):      # los ambientes largos se cargan al entrar en el barrio
            if self.amb_canal:
                self.amb_canal.parar()
            self.amb_nombre = nombre
            self.amb_canal = self.son(nombre, bucle=True, cat="ambiente", vol=0.5)
            self.mez.soltar({nombre, "amb_noche", "lluvia"} if (noche or lluvia) else {nombre})
        if self.amb_canal:
            self.amb_canal.volumen(0.22 if noche else 0.5)
        if noche and self.noche_canal is None and self.mez.pedir("amb_noche"):
            self.noche_canal = self.son("amb_noche", bucle=True, cat="ambiente", vol=0.4)
        elif not noche and self.noche_canal is not None:
            self.noche_canal.parar()
            self.noche_canal = None
        veh = self.j.veh
        cabina = veh and not dos_ruedas(veh.modelo) and not veh.modelo.get("barco") and veh.modelo["id"] != "descapotable" and not getattr(veh, "ventanillas", False)
        # la lluvia de siempre (la del pack), apagada dentro de un coche, y encima una capa floja de dónde cae (acustica.json)
        from .acustica import lluvia as lluvia_sobre
        capa = lluvia_sobre(cabina, self.mundo.superficie(x, y))
        if lluvia and self.lluvia_canal is None and self.mez.pedir("lluvia"):
            self.lluvia_canal = self.son("lluvia", bucle=True, cat="ambiente", vol=0.6)
        elif not lluvia and self.lluvia_canal is not None:
            self.lluvia_canal.parar()
            self.lluvia_canal = None
        if self.lluvia_canal is not None:
            self.lluvia_canal.velo = .55 if cabina else 0.
            self.lluvia_canal.volumen(.42 if cabina else .6)
        if self.lluvia_capa is not None and (not lluvia or self.lluvia_capa.nombre != capa):
            self.lluvia_capa.parar()
            self.lluvia_capa = None
        if lluvia and self.lluvia_capa is None:
            self.lluvia_capa = self.son(capa, bucle=True, cat="ambiente", vol=.3)
        self.t_multitud -= dt
        if self.t_multitud <= 0:
            gente = [p for p in self.personas if p.tipo == "civil" and not p.muerto and p.dist(x, y) < 36]
            azar = self.mez._azar_tomas
            self.t_multitud = azar.uniform(6., 10.) / max(1., min(3., len(gente) / 2.))
            if len(gente) >= 2:
                from .acustica import datos as acustica_datos            # qué suena entre la gente (acustica.json)
                mt = acustica_datos()["multitud"]
                p = azar.choice(gente)
                ruido = mt["murmullo"]
                if p.estado == "huye":
                    ruido = mt["huida"]
                elif azar.random() < mt["prob_risa"]:
                    ruido = mt["risa"]
                self.son(ruido, xy=(p.x, p.y), cat="ambiente", ref=3., maxd=38., vol=.34, tono=p.tono)
        self.t_azar -= dt
        if self.t_azar <= 0 and techo:
            self.t_azar = random.uniform(4, 11)
        elif self.t_azar <= 0:
            self.t_azar = random.uniform(4, 11)
            a = random.uniform(0, 2 * math.pi)
            d = random.uniform(18, 45)
            pos = (x + math.sin(a) * d, y + math.cos(a) * d)
            if self.lluvia and random.random() < 0.35:
                self.son("trueno", xy=pos, ref=30, maxd=200, cat="ambiente")
                return
            ops = {"amb_puerto": ["gaviota", "gaviota", "martillo"], "amb_playa": ["gaviota", "pajaro"],
                   "amb_ciudad": ["claxon_lejano", "sirena_lejana", "claxon_lejano"], "amb_industrial": ["martillo", "claxon_lejano"],
                   "amb_parque": ["pajaro", "pajaro", "ladrido"], "amb_residencial": ["ladrido", "pajaro", "claxon_lejano"]}.get(nombre, ["pajaro"])
            if noche:
                ops = [o for o in ops if o not in ("pajaro", "gaviota", "martillo")] or ["ladrido"]
            s = random.choice(ops)
            self.son(s, xy=pos, ref=10, maxd=80, cat="ambiente", vol=0.7)

    # ---------------------------------------------------------------- poblar
    def _poblar(self):
        j = self.j
        x, y = self.pos()
        m = self.mundo
        noche = self.es_noche()
        for v in list(self.vehiculos):
            if v is j.veh or v.tag or v is self.ultimo_veh or getattr(v, "id_red", None) is not None or getattr(v, "mio", False) or getattr(v, "con_chofer", False) or getattr(v, "traido", False):      # el tuyo te espera donde lo dejaste; los de otros jugadores, también
                continue
            d = v.dist(x, y)
            if (v.ia == "trafico" and d > 240) or (v.ia in ("aparcado", None) and d > 170) or \
               (v.ia == "policia" and (d > 330 or (j.estrellas == 0 and d > (260 if getattr(v, "ronda", False) or getattr(v, "auxilio", None) else 110)))) or (v.ia == "trafico" and v.t_parado > 15 and d > 50) or (v.ia == "trafico" and v.t_parado > 40):   # un atasco eterno se disuelve
                self.quitar_vehiculo(v)
        for p in list(self.personas):
            if p.tag and not p.muerto:
                continue
            d = p.dist(x, y)
            if p.tipo in ("aliado", "perro") and not p.muerto:
                continue
            if self.vc_poblar_persona(p, d):
                self.personas.remove(p)
        if m.tipo == "mar":
            for v in list(self.vehiculos):
                if v.ia == "barco" and v.dist(x, y) > 500:
                    self.quitar_vehiculo(v)
            if sum(1 for v in self.vehiculos if v.ia == "barco") < m.trafico:
                a = random.uniform(0, 2 * math.pi)
                d = random.uniform(180, 380)
                bx, by = x + math.sin(a) * d, y + math.cos(a) * d
                if m.transitable(bx, by):
                    ids = [i for i in m.barrios[0]["vehiculos"] if i in self.modelos] or ["lancha"]
                    v = Vehiculo(self.modelos[random.choice(ids)], bx, by, 0, "barco")
                    v.ocupado = True
                    v.rumbo = random.uniform(0, 360)
                    v.destino = m.punto_libre(random.uniform(0, m.ancho), random.uniform(0, m.alto))
                    v.vel_obj = random.uniform(5, 10)
                    self.vehiculos.append(v)
            return
        # tráfico
        n = sum(1 for v in self.vehiculos if v.ia == "trafico")
        if not self.sv_trafico_comun() and n < max(1, round((max(1, m.trafico // 2) if noche else m.trafico) * self.azar_factor("trafico"))):
            horizontal = random.random() < 0.5
            dist = random.uniform(100, 180) * random.choice([-1, 1])
            if horizontal:
                jj = max(0, min(m.NY - 1, int(round(y / M.B)) + random.choice([-1, 0, 0, 1])))
                vx = max(5.0, min(m.ancho - 5, x + dist))
                d = random.choice([1, 3])
                pos = (vx, m.carril("H", jj, d))
            else:
                ii = max(0, min(m.NX - 1, int(round(x / M.B)) + random.choice([-1, 0, 0, 1])))
                vy = max(5.0, min(m.alto - 5, y + dist))
                d = random.choice([0, 2])
                pos = (m.carril("V", ii, d), vy)
            if math.hypot(pos[0] - x, pos[1] - y) > 90 and m.cruce(pos[0], pos[1], 14) is None and \
               all(o.dist(pos[0], pos[1]) > 25 for o in self.vehiculos):
                ids = [i for i in m.barrio(pos[0], pos[1])["vehiculos"] if i in self.modelos and self.mt_en_calle(i)] or ["utilitario"]
                v = Vehiculo(self.modelos[random.choice(ids)], pos[0], pos[1], d, "trafico")
                v.ocupado = True
                v.vel = v.vel_obj = random.uniform(9, 13)
                self.vehiculos.append(v)
        # coches aparcados
        mios = [(v.x, v.y) for v in self.vehiculos if getattr(v, "mio", False)]
        for pl in m.aparcados:
            if pl["id"] in self.plazas_activas or pl["id"] in self.plazas_usadas:
                continue
            if abs(pl["x"] - x) < 130 and abs(pl["y"] - y) < 130:
                if desguace.plaza_tapada(pl, mios):                    # en esa plaza hay aparcado un vehículo tuyo
                    continue
                mod = desguace.modelo_aparcado(self, m, pl)
                if mod is None:                                          # hoy esta plaza amanece vacía
                    self.plazas_usadas.add(pl["id"])
                    continue
                v = Vehiculo(self.modelos[mod], pl["x"], pl["y"], pl["dir"], "aparcado")
                v.cerrado = True
                v.con_alarma = pl["azar"] < 0.35
                v.plaza = pl["id"]
                self.ventanilla_preparar(v, pl, m.id)                    # lo que se ve dentro, el seguro y los golpes de hoy (tactica.py)
                self.plazas_activas[pl["id"]] = v
                self.vehiculos.append(v)
        # vehículos de servicio aparcados ante su edificio (ambulancia, patrulla, taxi, autobús...)
        for l in m.lugares.values():
            mod = l.get("vehiculo")
            clave = "L:" + l.id
            if not mod or mod not in self.modelos or clave in self.plazas_activas or clave in self.plazas_usadas:
                continue
            if abs(l.x - x) < 130 and abs(l.y - y) < 130:
                vx, vy, vd = m.plaza_junto_a(l)
                v = Vehiculo(self.modelos[mod], vx, vy, vd, "aparcado")
                v.cerrado = True
                v.con_alarma = mod == "patrulla"
                v.plaza = clave
                self.plazas_activas[clave] = v
                self.vehiculos.append(v)
        # peatones
        n = sum(1 for p in self.personas if p.tipo in ("civil", "banda") and not p.tag and not p.muerto)
        tope = max(1, round((max(1, m.peatones // 3) if noche else m.peatones) * self.azar_factor("peatones")))
        if self.lluvia:
            tope = max(1, tope // 2)
        if m.peatones <= 0:                                      # un mapa sin peatones (la plataforma, el pabellón): ni uno
            tope = 0
        if n < tope and not self.sv_peatones_comunes():
            bi, bj = m.bloque(x, y)
            bi = max(0, min(m.NX - 2, bi + random.choice([-1, 0, 0, 1])))
            bj = max(0, min(m.NY - 2, bj + random.choice([-1, 0, 0, 1])))
            p = Persona("civil", 0, 0)
            p.bloque = (bi, bj)
            p.u = random.uniform(0, 4 * (M.B - 15))
            p.sentido = random.choice([-1, 1])
            p.vel = random.uniform(1.1, 1.7)
            self._pos_perimetro(p)
            if 28 < p.dist(x, y) < 95:
                # Por los barrios de una banda con gente en la calle andan los suyos. Los del puerto, solo mientras dura su parte de la historia.
                # Con la guerra de barrios en la calle encendida, los de cualquier barrio con banda.
                mb = self.miembro_de_barrio(m.barrio(p.x, p.y))
                if mb and random.random() < mb[2]:
                    bd, calle = mb[0], mb[1]
                    f = gente.enemigo(gente.grupo(calle, tipo=tr("Calavera"), arma=random.choice(["pistola", "navaja", "punos"]), salud=60))
                    p.tipo = "banda"
                    p.nombre = f["nombre"] if bd["nombre"] in f["nombre"] or calle == bd.get("callejero") else tr('{nombre} de {nombre2}').format(nombre=(f['nombre']), nombre2=(bd['nombre']))
                    gente.vestir(p, f)
                    p.banda = bd["nombre"]
                    p.hostil = True
                self.personas.append(p)
                if p.tipo == "civil":
                    self.pareja_de_paseo(p)                      # a veces la gente pasea de dos en dos

    def _pos_perimetro(self, p):
        lado = M.B - 15
        u = p.u % (4 * lado)
        bi, bj = p.bloque
        x0, y0 = bi * M.B + 7.5, bj * M.B + 7.5
        k = int(u // lado)
        r = u - k * lado
        if k == 0:
            p.x, p.y = x0 + r, y0
        elif k == 1:
            p.x, p.y = x0 + lado, y0 + r
        elif k == 2:
            p.x, p.y = x0 + lado - r, y0 + lado
        else:
            p.x, p.y = x0, y0 + lado - r

    def quitar_vehiculo(self, v):
        self.sv_quitado(v)
        v.callar()
        v.muerto = True
        if v.plaza is not None:
            self.plazas_activas.pop(v.plaza, None)
        if v in self.vehiculos:
            self.vehiculos.remove(v)
        if self.objetivo is v:
            self.objetivo = None

    def silenciar(self):
        """Detiene todos los sonidos del mundo (al salir de la partida)."""
        self.mez.mapa_acustico = None
        self.mez.obstaculos = ()
        self.salir_interior(silencio=True)
        self.mez.oido_hasta = self.mez.combate_hasta = self.mez.aviso_hasta = 0.
        self.reflejos.clear()
        self.desconectar_online()
        from . import transporte
        transporte.callar(self)
        for v in self.vehiculos:
            v.callar()
        for o in self.objetos:
            if o.canal:
                o.canal.parar()
                o.canal = None
        for c in self.canales_lugar.values():
            c.parar()
        self.canales_lugar.clear()
        for c in (self.amb_canal, self.noche_canal, self.lluvia_canal, self.lluvia_capa, self.latido_canal, getattr(self, "rodadura", None)):
            if c:
                c.parar()
        self.amb_canal = self.noche_canal = self.lluvia_canal = self.lluvia_capa = self.latido_canal = None
        self.amb_nombre = None
        self.rodadura = None
        if self.forzando:
            self.forzando["canal"].parar()
            self.forzando = None
        self.app.radio.apagar()
        self.mez.parar_todo()


from .i18n import polaco as _pl  # noqa: E402  una sola copia para todo el juego (issue 121, B8e3)

# ---------------------------------------------------------------- łatka polskiej wersji (latki/radar_przechodnie.py)
def _opis_radar(p):
    """Jak radar nazywa osobę: przechodnia opisuje płcią, wiekiem i zawodem; resztę zostawia jak była."""
    if not _pl() or p.tipo != "civil" or p.hostil or getattr(p, "tag", None) or p.nombre not in ("Peatón", "Przechodzień"):
        return p.nombre
    try:
        from .charla import ficha
        f = ficha(p)
    except Exception:                                     # noqa: BLE001 — radar nie może się wywrócić przez opis
        return p.nombre
    kobieta = f.get("genero") == "m"
    wiek = f.get("edad", 40)
    if wiek < 30:
        osoba = "młoda kobieta" if kobieta else "młody mężczyzna"
    elif wiek >= 60:
        osoba = "starsza pani" if kobieta else "starszy pan"
    else:
        osoba = "kobieta" if kobieta else "mężczyzna"
    zawod = str(f.get("oficio") or "").strip()
    tekst = osoba + (", " + zawod if zawod else "")
    return tekst[:1].upper() + tekst[1:]
