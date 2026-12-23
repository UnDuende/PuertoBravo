"""Conducir la carretera entre dos localidades (issue 156): la pantalla del viaje y los menús de las paradas.

Se abre al tomar una salida en un vehículo (menus_lugares.salida), con la opción «Conducir las carreteras entre
localidades». La carretera tiene sus tramos (carretera.ruta): autovías de dos o tres carriles por sentido, nacionales de
uno, puertos de montaña, cerros y caminos de terracería. Los kilómetros pasan más deprisa que en la ciudad (compresión),
pero acelerar, frenar y cambiar de carril se sienten a su ritmo.

Teclas: flecha arriba acelera y abajo frena (Espacio también); izquierda y derecha cambian de carril; el Tabulador pone y
quita el piloto automático (lleva la velocidad, adelanta y respeta el límite); la N acelera el viaje con el piloto; la P
pide al piloto que pare en la próxima parada; la B pone y quita el freno motor, que solo frena sin acelerar (con el piloto
puesto, el piloto lo lleva en las bajadas para no pasarse de velocidad, y si lo cambias tú respeta lo que digas durante ese
tramo o un rato); la F te aparta al arcén y te bajas a explorar a pie (carretera_a_pie.py; con el piloto, se lo pide);
Mayúsculas P sube y baja las ventanillas, como en la ciudad (ventanillas.py): bajadas, se oyen más el aire, el camino, el
tráfico y el campo; la H es la bocina; la T, la V y la R, la hora, la salud y la radio
(carretera_consultas.py); Intro dice cómo va el viaje; F1 lo explica; Escape abre el menú del viaje (dar la vuelta, lo que
llevas). Lo que hay alrededor, puentes, túneles, pasos a nivel, cruces, lluvia y noche, en carretera_entorno.py.

Como un viaje (carretera_trayecto.py): el mismo camino con el piloto siempre puesto y sin pedales, como en el autobús o el
taxi; Intro llega ya, con el tiempo y el combustible de lo que falta.
"""
import math
import random

import pygame

from . import carretera as C, carretera_a_pie as PIE, carretera_consultas as CON, carretera_entorno as ENT, carretera_trayecto as T, combustible, menus_contrabando, mundo as M, tiempo_real, ventanillas as VE
from . import vehiculos_electricos as EL
from .carretera import AJ
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion


def empezar(p, salida, dest, mapa, trayecto=False):
    """Abre el viaje por la carretera de `salida` hasta `dest` (el lugar de llegada en la localidad `mapa`). Con
    `trayecto`, como un viaje: el vehículo va solo e Intro llega ya (carretera_trayecto.py)."""
    v = p.j.veh
    km = max(1.0, float(salida.get("km", 20) or 20)) * C.factor_largo(p)
    viaje = Viaje(p, v, salida, dest, mapa, km, trayecto=trayecto)
    p.app.abrir(viaje)
    return viaje


class Viaje:
    """La carretera, kilómetro a kilómetro. Se lleva sola con el piloto automático; tú puedes conducirla entera."""
    pausa_mundo = True
    botones_mando = CON.BOTONES
    pedales_mando = CON.PEDALES         # los gatillos y la cruceta, mantenidos (mando.py)
    admite_sueno = True                 # al dormir en un área de descanso, el sueño se cuenta encima (suenos_noche.py)

    def __init__(self, p, v, salida, dest, mapa, km, azar=None, trayecto=False):
        self.p, self.app, self.v = p, p.app, v
        self.salida, self.dest, self.mapa = salida, dest, mapa
        self.origen = p.mundo
        self.azar = azar or random.Random()
        self.ruta = C.ruta(p.datos, salida.mapa, mapa.id, km, p.dia)
        self.total = self.ruta["km"]
        self.km = 0.0
        self.vel = min(30.0, abs(v.vel) * 3.6)
        self.carril = 0
        self.trayecto = trayecto         # como un viaje: el piloto siempre puesto, sin pedales, e Intro llega ya
        self.auto = trayecto
        self.km_aviso = 0.0              # dónde se dijeron por última vez los kilómetros, como un viaje
        self.cerca_dicho = False
        self.obligadas = set()           # las paradas en que el piloto ya ha decidido parar solo, como un viaje
        self.rapido = False
        self.freno_motor = False
        self.fm_mano = None              # el freno motor que has puesto o quitado tú con el piloto: {"tramo", "t"}
        self.arcen = False               # el piloto se aparta al arcén y para para que te bajes
        self.auto_antes = False
        self.paseo = None
        self.calor = 0.0
        self.calor_dicho = 0
        self.trafico = []                # [{"km", "carril", "vel", "que", "camion", "dicho"}]
        self.frente = None               # el que viene de frente en una carretera de un carril: {"km", "que", "dicho"}
        self.suceso = None               # {"tipo", "km", "texto", "carril", "vel", "hasta", "dicho"}
        self.km_suceso = self._siguiente_suceso(0.0)
        self.km_bache = self.azar.expovariate(1.0 / max(0.05, AJ("bache_cada_km"))) if AJ("bache_cada_km") > 0 else None
        self.bache_dicho = False
        self.tramo_i = -1
        self.avisos = set()
        self.parada_sig = 0
        self.parar_en = None
        self.en_parada = None
        self.t_mundo = 0.0               # segundos del mundo que han pasado
        self.t_sonar = 0.0
        self.hecho = False
        self.empezado = False
        self.motor = self.rodar = self.ruido = None
        self.aire = self.ambiente = None
        self.amb_de = None
        self.entorno = ENT.Entorno(self)
        self.km_reten = p.sis.contrabando.km_reten(self.total, self.azar)      # con algo escondido, un retén (contrabando_pesado.py)

    # ------------------------------------------------------------------ lo que se dice
    def decir(self, texto, interrumpir=False):
        self.app.decir(texto, interrumpir)

    def tramo(self):
        for t in self.ruta["tramos"]:
            if t["ini"] <= self.km < t["fin"]:
                return t
        return self.ruta["tramos"][-1]

    def carril_txt(self, carril=None):
        n = self.tramo()["carriles"]
        c = self.carril if carril is None else carril
        if n <= 1:
            return tr("el carril contrario") if c >= 1 else tr("tu carril")
        if c == 0:
            return tr("el carril derecho")
        return tr("el carril izquierdo") if c >= n - 1 else tr("el carril central")

    def vel_max(self, t=None):
        mo = self.v.modelo
        vmax = float(mo["vel_max"]) * 3.6
        if (t or self.tramo())["firme"] == "tierra" and not (mo.get("todoterreno") or mo.get("campo") or mo.get("id") == "todoterreno"):
            vmax *= AJ("firme_factor")
        return max(10.0, vmax)

    def carga(self):
        return self.p.sis.carretera.carga_t(self.v)

    def estado_txt(self):
        if self.trayecto:
            return T.estado_txt(self)
        t = self.tramo()
        partes = [tr("Kilómetro {km} de {total}: faltan {falta} para {destino}.").format(
            km=int(self.km), total=int(round(self.total)), falta=C.km_frase(self.total - self.km), destino=self.mapa.nombre)]
        partes.append(tr("{tramo}, {carriles}, límite {limite}.").format(tramo=C.mayus(t["nombre"]), carriles=C.carriles_txt(t["carriles"]), limite=t["limite"]))
        partes.append(tr("Vas a {vel} por hora por {carril}.").format(vel=int(self.vel), carril=self.carril_txt()))
        if t["pendiente"] > 0:
            partes.append(tr("Subida del {n} por ciento.").format(n=int(abs(t["pendiente"]))))
        elif t["pendiente"] < 0:
            partes.append(tr("Bajada del {n} por ciento.").format(n=int(abs(t["pendiente"]))))
        if t["firme"] == "tierra":
            partes.append(tr("Camino de tierra."))
        q = self.proxima_parada()
        if q is not None:
            partes.append(tr("Próxima parada: {parada}, a {km}.").format(parada=q["nombre"], km=C.km_frase(q["km"] - self.km))
                          + (" " + tr("El piloto parará en ella.") if self.parar_en == self.ruta["paradas"].index(q) else ""))
        partes.append(self.entorno.estado_txt())
        partes.append(tr("Piloto automático puesto.") if self.auto else tr("Conduces tú."))
        if self.freno_motor:
            partes.append(tr("Freno motor puesto."))
        if self.ventanillas_ok():
            partes.append(tr("Ventanillas bajadas: entra el aire de fuera.") if VE.bajadas(self.v) else tr("Ventanillas subidas."))
        if self.calor >= AJ("calor_aviso"):
            partes.append(tr("Los frenos están calientes."))
        partes.append(self.p.combustible_txt(self.v).strip())
        if self.p.sis.carretera.encargo():
            partes.append(self.p.sis.carretera.encargo_txt())
        return " ".join(x for x in partes if x)

    def ayuda_txt(self):
        if self.trayecto:
            return T.ayuda_txt(self)
        return tr("Conduces la carretera hasta {destino}. Flecha arriba acelera y flecha abajo frena; Espacio también frena. Izquierda y derecha cambian de carril: "
                  "el de la derecha es el lento. En las carreteras de un carril, a la izquierda está el contrario: solo para adelantar, y mirando que no venga nadie. "
                  "Un pitido que se acelera avisa de que tienes a alguien delante en tu carril. El Tabulador pone y quita el piloto automático, que lleva la velocidad, "
                  "respeta el límite y adelanta cuando puede; con él, la N acelera el viaje. La P le pide que pare en la próxima parada; tú paras poniéndote en el carril "
                  "derecho y bajando de {vel} por hora al llegar. La B pone y quita el freno motor, que frena sin calentar los frenos cuando no aceleras: úsalo en las "
                  "bajadas largas con carga. Con el piloto puesto, él lo lleva en las bajadas; si lo pones o lo quitas tú, respeta lo que digas hasta que acabe "
                  "el tramo. La F te aparta al arcén para bajarte a explorar a pie: por el carril derecho y por debajo de {arcen} por hora, o con el piloto, "
                  "que se aparta solo; Escape te vuelve a subir. Mayúsculas P sube y baja las ventanillas: bajadas, se oyen el aire, el camino y el campo. "
                  "Si suena la campana de un paso a nivel, para antes de la barrera hasta que pase el tren; en un cruce, para en la línea y sal cuando haya "
                  "hueco: un pitido grave que se acelera dice lo que queda. La T dice la hora y el día; la V, cómo estás; la R pasa a la emisora siguiente y "
                  "Mayúsculas R apaga la radio. "
                  "La H es la bocina. Intro dice cómo va el viaje, y Escape abre el menú: seguir, dar la vuelta o lo que llevas.").format(
            destino=self.mapa.nombre, vel=int(AJ("vel_parada")), arcen=int(AJ("arcen_vel")))

    def proxima_parada(self):
        lista = self.ruta["paradas"]
        return lista[self.parada_sig] if self.parada_sig < len(lista) else None

    # ------------------------------------------------------------------ la pantalla
    def al_entrar(self):
        if self.empezado:
            return
        self.empezado = True
        app, v = self.app, self.v
        for c in (v.canal, getattr(self.p, "rodadura", None)):
            if c is not None:
                c.volumen(0.0)
        self.motor = app.son(v.modelo.get("motor", "motor_coche"), bucle=True, vol=0.4, tono=v.modelo.get("tono", 1.0))
        self.rodar = app.son("rodadura", bucle=True, vol=0.0)
        if self.trayecto:
            app.son("crucero_fijar", vol=0.5)
            self.decir(T.frase_empieza(self), True)
            self._tramo_nuevo()
            return
        self.decir(AJ.frase("frases_empieza", carretera=self.ruta["nombre"], destino=self.mapa.nombre, km=C.km_frase(self.total), tramo="")
                   + " " + tr("El Tabulador pone el piloto automático, Intro dice cómo vas y F1 lo explica todo."), True)
        self._tramo_nuevo()

    def cerrado(self):
        if not self.hecho:                                       # si algo cierra la pantalla por fuera, se llega igual
            self._llegar(forzado=True)

    def _callar(self):
        for c in (self.motor, self.rodar, self.ruido):
            if c is not None:
                c.parar()
        self.motor = self.rodar = self.ruido = None
        self.callar_fuera()
        if self.v.canal is not None:
            self.v.canal.volumen(0.42)

    def tecla(self, ev):
        k = ev.key
        if self.hecho or CON.tecla(self, ev) or (self.trayecto and T.tecla(self, ev)):
            return
        if k == pygame.K_F1:
            self.decir(self.ayuda_txt(), True)
        elif k in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_w):
            self.decir(self.estado_txt(), True)
        elif k == pygame.K_TAB:
            self.alternar_auto()
        elif k == pygame.K_n:
            self.rapido = not self.rapido
            self.decir((tr("Viaje acelerado.") if self.auto else tr("Viaje acelerado, pero solo con el piloto automático puesto.")) if self.rapido
                       else tr("Viaje a su ritmo."), True)
        elif k in (pygame.K_LEFT, pygame.K_RIGHT):
            self.cambiar_carril(1 if k == pygame.K_LEFT else -1)
        elif k == pygame.K_p and ev.mod & pygame.KMOD_SHIFT:
            self.ventanilla()
        elif k == pygame.K_p:
            self.pedir_parada()
        elif k == pygame.K_b:
            self.cambiar_freno_motor()
        elif k == pygame.K_f:
            self.pedir_arcen()
        elif k == pygame.K_h:
            self.app.son(self.v.modelo.get("claxon") or "claxon", vol=0.7)
        elif k == pygame.K_ESCAPE:
            menu_del_viaje(self)

    def cambiar_freno_motor(self):
        self.freno_motor = not self.freno_motor
        self.app.son("marcha", vol=0.4)
        texto = tr("Freno motor puesto: frena sin calentar los frenos cuando no aceleras.") if self.freno_motor else tr("Freno motor quitado.")
        if self.auto:
            self.fm_mano = {"tramo": self.tramo_i, "t": AJ("piloto_respeta_s")}
            texto += " " + AJ.frase("frases_fm_respeta")
        self.decir(texto, True)

    def alternar_auto(self, forzar=None):
        self.auto = (not self.auto) if forzar is None else forzar
        self.fm_mano = None
        if not self.auto:
            self.arcen = False
        self.app.son("crucero_fijar" if self.auto else "crucero_soltar", vol=0.6)
        self.decir(tr("Piloto automático puesto: lleva la velocidad, respeta el límite y adelanta cuando puede.") if self.auto
                   else tr("Piloto automático quitado: conduces tú."), True)

    # ------------------------------------------------------------------ bajarse en el arcén
    def pedir_arcen(self):
        """La F: con el piloto, que se aparte al arcén y pare; conduciendo tú, te bajas si vas por la derecha y despacio."""
        if not PIE.puede(self.p):
            self.app.son("error", vol=0.5)
            self.decir(PIE.AJP.frase("frases_sin"), True)
            return False
        sitio = self.entorno.sin_arcen()
        if sitio is not None and not self.arcen:
            self.app.son("error", vol=0.5)
            self.decir(ENT.AJE.frase("frases_sin_arcen", nombre=sitio["nombre"]), True)
            return False
        if self.auto:
            self.arcen = not self.arcen
            self.decir(PIE.AJP.frase("frases_arcen_pide" if self.arcen else "frases_arcen_anula"), True)
            return False
        if self.carril != 0 or self.vel > AJ("arcen_vel"):
            self.app.son("menu_borde", vol=0.5)
            self.decir(PIE.AJP.frase("frases_arcen_lejos", vel=int(AJ("arcen_vel"))), True)
            return False
        self.bajarse()
        return True

    def bajarse(self):
        """Paras en el arcén y te bajas a explorar a pie (carretera_a_pie.py); al volver, sigues en el mismo kilómetro."""
        self.auto_antes = self.auto
        self.vel = 0.0
        self.carril = 0
        self.auto = self.arcen = self.rapido = self.freno_motor = False
        self.fm_mano = None
        self.app.son("freno_aire" if C.es_trailer(self.v) else "frenazo", vol=0.4)
        self.paseo = PIE.Paseo(self, azar=self.azar)
        self.app.abrir(self.paseo)
        return self.paseo

    def al_volver(self, texto):
        self.paseo = None
        self.vel = 0.0
        self.carril = 0
        self.auto = self.auto_antes
        if self.auto:
            texto = (texto + " " + tr("El piloto automático sigue puesto.")).strip()
        if texto:
            self.decir(texto, True)

    # ------------------------------------------------------------------ las ventanillas
    def ventanillas_ok(self):
        """¿Se bajan las ventanillas en la carretera? Con las dos opciones y en un vehículo que las tiene."""
        return C._cfg(self.p, "carretera_ventanillas", True) is True and VE.modo(self.p) != "no" and VE.con_ventanillas(self.v)

    def abiertas(self):
        return self.ventanillas_ok() and VE.bajadas(self.v)

    def ventanilla(self):
        """Mayúsculas P, como en la ciudad: el mismo estado del vehículo, el mismo sonido y la misma frase (ventanillas.py)."""
        if C._cfg(self.p, "carretera_ventanillas", True) is not True or VE.modo(self.p) == "no":
            self.app.son("error", vol=0.5)
            self.decir(tr("Con las ventanillas en la carretera quitadas en Opciones, van siempre subidas."), True)
            return False
        if not VE.con_ventanillas(self.v):
            self.app.son("error", vol=0.5)
            self.decir(VE.AJ.frase("frases_sin"), True)
            return False
        self.v.ventanillas = not VE.bajadas(self.v)
        self.app.son("ventanilla_baja" if self.v.ventanillas else "ventanilla_sube", vol=0.7)
        self.decir(VE.AJ.frase("frases_baja" if self.v.ventanillas else "frases_sube"), True)
        return True

    def pedir_parada(self):
        q = self.proxima_parada()
        if q is None:
            self.decir(tr("No quedan paradas hasta el destino."), True)
            return
        i = self.ruta["paradas"].index(q)
        self.parar_en = None if self.parar_en == i else i
        if self.parar_en is None:
            self.decir(tr("No pararás en {parada}.").format(parada=q["nombre"]), True)
        elif self.auto:
            self.decir(tr("El piloto parará en {parada}.").format(parada=q["nombre"]), True)
        else:
            self.decir(tr("Apuntado: {parada}. Con el piloto automático para él; si conduces tú, entra por el carril derecho despacio.").format(parada=q["nombre"]), True)

    def libre(self, carril, margen=None):
        m = AJ("carril_libre") if margen is None else margen
        return not any(o["carril"] == carril and abs(o["km"] - self.km) < m for o in self.trafico)

    def cambiar_carril(self, sentido, callar=False):
        """Sentido 1, hacia la izquierda; -1, hacia la derecha."""
        t = self.tramo()
        nuevo = self.carril + sentido
        tope = t["carriles"] - 1 if t["carriles"] > 1 else 1      # en las de un carril, a la izquierda está el contrario
        if nuevo < 0 or nuevo > tope:
            self.app.son("menu_borde", vol=0.5)
            if not callar:
                self.decir(tr("No hay más carriles hacia ese lado."), True)
            return False
        if not self.libre(nuevo) or (self.suceso and self.suceso["tipo"] == "obras" and self.suceso.get("carril") == nuevo
                                     and self.suceso["km"] - 0.05 <= self.km <= self.suceso["hasta"]):
            self.app.son(self.azar.choice(("claxon", "claxon_camion")), vol=0.6, pan=0.6 if sentido < 0 else -0.6)
            if not callar:
                self.decir(AJ.frase("frases_trafico_bloquea"), True)
            return False
        self.carril = nuevo
        self.app.son("intermitente", vol=0.35, pan=-0.4 if sentido > 0 else 0.4)
        if not callar:
            self.decir(C.mayus(self.carril_txt()) + ".", True)
        return True

    # ------------------------------------------------------------------ cada momento
    def actualizar(self, dt):
        if self.hecho or self.en_parada is not None:
            return
        p, v = self.p, self.v
        t = self.tramo()
        teclas = self.app.teclas
        sube = pygame.K_UP in teclas and not self.trayecto
        frena = (pygame.K_DOWN in teclas or pygame.K_SPACE in teclas) and not self.trayecto
        if self.trayecto:
            self.auto = True
        if self.auto and (sube or frena):
            self.alternar_auto(False)
        if self.auto:
            sube, frena = self._piloto(t)
        if self.fm_mano is not None:
            self.fm_mano["t"] -= dt
        factor = AJ("acelerado") if self.rapido and self.auto and not self._algo_pasa() else 1.0
        if self.trayecto:
            factor *= T.ritmo(self)
        sdt = dt * tiempo_real.compresion(self.app.cfg, AJ("compresion")) * factor      # con los viajes reales, a escala real
        self.t_mundo += sdt
        # ---- la velocidad: el motor, los frenos, la cuesta y lo que pesa
        fp = p.sis.carretera.factor_peso(v)
        carga = self.carga()
        vmax = self.vel_max()
        acel = AJ("acel_base") * float(v.modelo["acel"]) * 3.6 * fp
        freno = AJ("freno_base") * float(v.modelo["freno"]) * 3.6 * fp * self.entorno.factor_mojado()
        if self.calor >= 100:
            freno *= AJ("calor_fatiga")
        a = 0.0
        if sube:
            a += acel * max(0.0, 1.0 - (self.vel / vmax) ** 2)
        if frena and self.vel > 0:
            a -= freno
            if t["pendiente"] < 0 and carga > 0 and p.sis.carretera.modo_peso() == "realista":
                self.calor = min(120.0, self.calor + AJ("calor_sube") * carga / max(1.0, AJ("ton_ref")) * dt)
            if self.vel > 60 and p.sis.carretera.encargo().get("tipo") == "fragil":
                p.sis.carretera.danar_carga(C.AJT("fragil_frenazo") * dt)
        elif not sube:
            a -= AJ("roce")
        if not frena:
            self.calor = max(0.0, self.calor - AJ("calor_baja") * dt)
        if self.freno_motor and not sube:                        # el freno motor solo retiene sin acelerador
            a -= AJ("freno_motor")
        a -= AJ("pendiente_fuerza") * t["pendiente"] * (1.0 + carga / max(1.0, AJ("ton_ref")))
        if sube and self.vel < AJ("reductora_vel"):              # la marcha corta: con el acelerador, ninguna cuesta te para
            a = max(a, AJ("reductora_acel"))
        self.vel = max(0.0, min(vmax * (1.0 if sube else 1.3), self.vel + a * dt))
        self._avisos_frenos()
        # ---- avanzar
        dkm = self.vel / 3600.0 * sdt
        self.km += dkm
        self._gastar(dkm, carga)
        self._mover_trafico(sdt, t)
        self._sucesos(t)
        self._baches(t, dkm)
        if self.hecho:
            return
        if self.tramo_i != self.ruta["tramos"].index(self.tramo()):
            self._tramo_nuevo()
        if self.trayecto:
            T.al_avanzar(self)
        self._paradas()
        if self.en_parada is None and not self.hecho and self.km_reten is not None and self.km >= self.km_reten:
            self.km_reten = None
            menus_contrabando.reten(self.p, self, self.azar)
        if self.en_parada is not None or self.hecho:
            return
        if self.arcen and self.auto and self.carril == 0 and self.vel <= AJ("arcen_vel"):
            self.bajarse()
            return
        self._sonidos(dt, t)
        self.entorno.actualizar(dt, t)
        if self.km >= self.total:
            self._llegar()

    def _algo_pasa(self):
        """Algo cerca que pide ir a su ritmo: un suceso, una parada o tráfico muy cerca."""
        if self.suceso and self.suceso["km"] - self.km < 0.6 or self.entorno.pide_ritmo():
            return True
        q = self.proxima_parada()
        if q is not None and q["km"] - self.km < AJ("aviso_cerca") * 1.2:
            return True
        return any(0 < o["km"] - self.km < AJ("trafico_aviso") for o in self.trafico if o["carril"] == self.carril)

    def _piloto(self, t):
        """El piloto automático: la velocidad del límite, adelanta cuando hay sitio y vuelve a la derecha."""
        objetivo = min(t["limite"], self.vel_max())
        delante = self._delante()
        if delante is not None:
            gap = delante["km"] - self.km
            if gap < 0.15 / self.entorno.factor_mojado() and delante["vel"] < objetivo - 5:      # en mojado, con más distancia
                if t["carriles"] > 1 and self.carril < t["carriles"] - 1 and self.libre(self.carril + 1) and not self.arcen:
                    self.cambiar_carril(1, callar=True)
                else:
                    objetivo = min(objetivo, delante["vel"] - (5 if gap < 0.05 else 0))
        if t["carriles"] <= 1 and self.carril >= 1:              # nunca se queda en el contrario
            self.cambiar_carril(-1, callar=True)
        elif self.carril > 0 and self.libre(self.carril - 1, AJ("carril_libre") * 3) and self.parar_en is None:
            d = self._delante(self.carril - 1)
            if d is None or d["km"] - self.km > 0.2:
                self.cambiar_carril(-1, callar=True)
        s = self.suceso
        if s is not None and 0 <= s["km"] - self.km < 0.5:
            if s["tipo"] == "animal":
                objetivo = min(objetivo, s["vel"] - 5)
            elif s["tipo"] == "obras" and s.get("carril") == self.carril:
                self.cambiar_carril(1 if self.carril == 0 else -1, callar=True)
        if self.parar_en is not None:
            q = self.ruta["paradas"][self.parar_en]
            gap = q["km"] - self.km
            if gap < AJ("aviso_cerca") * 1.5:
                if self.carril > 0:
                    self.cambiar_carril(-1, callar=True)
                objetivo = min(objetivo, AJ("vel_parada") - 8)
        if self.arcen:
            if self.carril > 0:
                self.cambiar_carril(-1, callar=True)
            objetivo = 0.0
        objetivo = self.entorno.objetivo(objetivo)               # un paso a nivel cerrado o un cruce
        return self._piloto_freno_motor(t, objetivo)

    def _piloto_freno_motor(self, t, objetivo):
        """En las bajadas, el piloto pone el freno motor si se pasa de su velocidad y lo quita al caer claramente por debajo
        (con histéresis). Mientras lo lleva, no acelera; nunca lo deja puesto tan despacio que se pare, salvo para el arcén.
        Si lo has cambiado tú, respeta lo que digas. Devuelve (acelera, frena)."""
        bajada = t["pendiente"] < 0
        lleva = not self._fm_respetado()
        if lleva:
            if bajada and self.vel > objetivo + AJ("fm_sobre"):
                self.freno_motor = True
            elif self.freno_motor and (not bajada or self.vel < max(objetivo - AJ("fm_bajo"), 0.0 if self.arcen else AJ("reductora_vel"))):
                self.freno_motor = False
        retiene = lleva and self.freno_motor and bajada
        return self.vel < objetivo - 2 and not retiene, self.vel > objetivo + (AJ("fm_sobre") + 6 if retiene else 4)

    def _fm_respetado(self):
        """¿Manda aún lo que dijiste con la B? Hasta que acaba el tramo, o pasa el rato de los ajustes (con cero, todo el tramo)."""
        m = self.fm_mano
        if m is None:
            return False
        if m["tramo"] == self.tramo_i and (AJ("piloto_respeta_s") <= 0 or m["t"] > 0):
            return True
        self.fm_mano = None
        if self.auto:
            self.decir(AJ.frase("frases_fm_piloto"))
        return False

    def _delante(self, carril=None):
        c = self.carril if carril is None else carril
        cerca = [o for o in self.trafico if o["carril"] == c and o["km"] > self.km]
        return min(cerca, key=lambda o: o["km"]) if cerca else None

    def _avisos_frenos(self):
        if self.calor >= 100 and self.calor_dicho < 2:
            self.calor_dicho = 2
            self.app.son("alarma_cabina", vol=0.5)
            self.decir(AJ.frase("frases_fatiga"), True)
        elif self.calor >= AJ("calor_aviso") and self.calor_dicho < 1:
            self.calor_dicho = 1
            self.app.son("averia_pastillas", vol=0.4)
            self.decir(AJ.frase("frases_calor"))
        elif self.calor < AJ("calor_aviso") * 0.5 and self.calor_dicho:
            self.calor_dicho = 0
            self.decir(AJ.frase("frases_frenos_bien"))

    def _gastar(self, dkm, carga):
        p, v = self.p, self.v
        if not p.gasta(v) or dkm <= 0:
            return
        cap = combustible.capacidad(v)
        litros = p.litros(v) - cap / max(1.0, AJ("autonomia_km")) * dkm * (1.0 + 0.5 * carga / max(1.0, AJ("ton_ref")))
        if litros <= 0:                                          # sin combustible, la asistencia trae lo justo
            p.j.dinero -= min(p.j.dinero, int(combustible.PRECIO_ASISTENCIA))
            litros = float(combustible.LITROS_ASISTENCIA)
            self.vel = 0.0
            self.app.son("motor_seco", vol=0.6)
            self.decir(AJ.frase("frases_seco"), True)
        v.litros = max(0.0, min(cap, litros))

    # ------------------------------------------------------------------ el tráfico
    def _mover_trafico(self, sdt, t):
        densidad = t["trafico"] * C.factor_trafico(self.p)
        for o in self.trafico:
            o["km"] += o["vel"] / 3600.0 * sdt
        self.trafico = [o for o in self.trafico if -0.3 < o["km"] - self.km < 1.5 and o["carril"] < max(1, t["carriles"])]
        if densidad > 0 and self.entorno.delante() is None and len(self.trafico) < densidad * 1.2 and self.azar.random() < 0.02 * densidad:
            camion = self.azar.random() * 100 < t["camiones"]
            carril = self.azar.randrange(max(1, t["carriles"]))
            if camion and t["carriles"] > 1:
                carril = 0                                       # los camiones van por la derecha
            km = self.km + self.azar.uniform(0.5, 1.2)
            if self.libre(carril, 0.05) and not any(o["carril"] == carril and abs(o["km"] - km) < 0.08 for o in self.trafico):
                tope = min(t["limite"], 85 if camion else t["limite"])
                vel = self.azar.uniform(tope * 0.6, tope * 0.95)
                self.trafico.append({"km": km, "carril": carril, "vel": vel, "camion": camion, "dicho": False,
                                     "que": self.azar.choice(AJ.lista("nombres_trafico_camion" if camion else "nombres_trafico_coche"))})
        delante = self._delante()
        if delante is not None:
            gap = delante["km"] - self.km
            if gap < AJ("trafico_aviso") and self.vel > delante["vel"] + 3 and not delante["dicho"]:
                delante["dicho"] = True
                self.decir(C.mayus(AJ.frase("frases_trafico_delante", que=delante["que"])))
            if gap < AJ("trafico_choque") and self.vel > delante["vel"] + 5:
                dano = (self.vel - delante["vel"]) * AJ("dano_choque")
                self.app.son("choque" if dano > 10 else "choque_leve", vol=0.8)
                self.decir(AJ.frase("frases_choque_trafico", que=delante["que"]), True)
                self._dano(dano)
                self.vel = max(0.0, delante["vel"] * 0.8)
                delante["km"] = self.km + AJ("trafico_choque") * 2
        self._contrario(sdt, t)

    def _contrario(self, sdt, t):
        """En las carreteras de un carril, si vas por el contrario, viene gente de frente."""
        factor = ENT.factor_frente(self.p)
        if t["carriles"] > 1 or t["contrario"] <= 0 or factor <= 0:
            self.frente = None
            return
        f = self.frente
        libre = f is None and self.entorno.delante() is None     # con las barreras bajadas o un cruce delante, nadie viene
        if libre and self.azar.random() < 0.004 * t["contrario"] * factor * max(0.2, C.factor_trafico(self.p)) * (sdt * 10):
            camion = self.azar.random() * 100 < t["camiones"]
            que, motor, tono = self.entorno.quien_viene(camion)
            self.frente = f = {"km": self.km + self.azar.uniform(0.4, 0.9), "dicho": False, "vel": self.azar.uniform(60, max(60, t["limite"])),
                               "que": que, "motor": motor, "tono": tono}
        if f is None:
            return
        f["km"] -= f["vel"] / 3600.0 * sdt
        gap = f["km"] - self.km
        if self.carril >= 1 and gap < 0.3 and not f["dicho"]:
            f["dicho"] = True
            self.app.son("claxon_camion", vol=0.8)
            self.decir(AJ.frase("frases_frente_aviso", que=f["que"]), True)
        if gap <= 0:
            if self.carril >= 1:
                self.app.son("choque", vol=1.0)
                self.decir(AJ.frase("frases_frontal", que=f["que"]), True)
                self._dano(AJ("dano_frontal") + self.vel * 0.3)
                self.vel = 0.0
                self.carril = 0
            self.frente = None

    def _dano(self, dano):
        p, v = self.p, self.v
        p.danar_vehiculo(v, dano)
        self.app.vibrar(min(1.0, dano / 40.0), 0.6, 350)
        p.sis.carretera.golpe(dano)
        p.sis.carretera._salud = float(v.salud)

    # ------------------------------------------------------------------ lo que pasa en la carretera
    def _siguiente_suceso(self, desde):
        cada = AJ("suceso_cada_km")
        return desde + self.azar.expovariate(1.0 / cada) + 1.0 if cada > 0 else None

    def _sucesos(self, t):
        s = self.suceso
        aviso = max(AJ("suceso_aviso"), self.entorno.aviso_km(ENT.AJE("suceso_reaccion_s"), 15.0, 1.2))      # más lejos cuanto más cuesta frenar
        if (s is None and self.km_suceso is not None and self.km >= self.km_suceso - aviso and self.km_suceso < self.total - 0.5
                and not self.entorno.pide_ritmo()):
            cand = [x for x in C.sucesos(self.p.datos) if x.get("firme") in ("", None, t["firme"]) and (x["tipo"] != "obras" or t["carriles"] > 1)]
            self.km_suceso = self._siguiente_suceso(self.km + 1.0)
            if cand:
                x = self.azar.choices(cand, weights=[max(0.01, C._num(c.get("peso"), 1)) for c in cand])[0]
                km = self.km + aviso
                s = {"tipo": x["tipo"], "km": km, "hasta": km + 0.5, "dicho": False, "vel": C._num(x.get("velocidad"), 20),
                     "carril": (t["carriles"] - 1) if x.get("carril") == "izquierdo" else 0}
                self.suceso = s
                self.app.son("alarma_cabina" if x["tipo"] == "animal" else "rampa_aviso", vol=0.5)
                self.decir(str(x.get("texto") or "").replace("{metros}", M.metros(round(aviso * 100) * 10)).replace("{vel}", str(int(s["vel"]))), True)
        if s is None:
            return
        if self.km >= s["km"] and not s["dicho"]:
            s["dicho"] = True
            if s["tipo"] == "animal" and self.vel > s["vel"]:
                self.app.son("choque_leve", vol=0.8)
                self._dano((self.vel - s["vel"]) * AJ("dano_choque"))
                self.vel *= 0.5
            elif s["tipo"] == "obras" and self.carril == s["carril"]:
                self.app.son("choque_leve", vol=0.8)
                self._dano(self.vel * AJ("dano_choque") * 0.5)
                self.vel *= 0.5
                self.carril = max(0, min(self.tramo()["carriles"] - 1, self.carril + (1 if self.carril == 0 else -1)))
        if self.km >= s["hasta"]:
            self.suceso = None

    def _baches(self, t, dkm):
        if self.km_bache is None:
            return
        if t["firme"] != "tierra":
            self.km_bache = self.km + self.azar.expovariate(1.0 / max(0.05, AJ("bache_cada_km")))
            return
        if self.km < self.km_bache:
            return
        self.km_bache = self.km + self.azar.expovariate(1.0 / max(0.05, AJ("bache_cada_km")))
        if self.vel < 25:
            return
        self.app.son("suspension", vol=0.7)
        self.app.vibrar(0.5, 0.3, 200)
        self.p.danar_vehiculo(self.v, AJ("bache_dano"))
        self.p.sis.carretera._salud = float(self.v.salud)
        if self.p.sis.carretera.encargo().get("tipo") == "fragil":
            self.p.sis.carretera.danar_carga(C.AJT("fragil_bache"))
        if not self.bache_dicho:
            self.bache_dicho = True
            self.decir(AJ.frase("frases_bache"))

    def _tramo_nuevo(self):
        t = self.tramo()
        antes = self.ruta["tramos"][self.tramo_i] if self.tramo_i >= 0 else None
        self.tramo_i = self.ruta["tramos"].index(t)
        partes = [AJ.frase("frases_tramo", tramo=t["nombre"], carriles=C.carriles_txt(t["carriles"]), limite=t["limite"])]
        largo = round(t["fin"] - t["ini"], 1)
        if t["pendiente"] > 0:
            partes.append(AJ.frase("frases_subida", pendiente=int(abs(t["pendiente"])), km=C.km_frase(largo)))
        elif t["pendiente"] < 0:
            partes.append(AJ.frase("frases_bajada", pendiente=int(abs(t["pendiente"])), km=C.km_frase(largo)))
        if t["firme"] == "tierra" and (antes is None or antes["firme"] != "tierra"):
            partes.append(AJ.frase("frases_tierra"))
        elif t["firme"] != "tierra" and antes is not None and antes["firme"] == "tierra":
            partes.append(AJ.frase("frases_asfalto"))
        tope = t["carriles"] - 1 if t["carriles"] > 1 else 0
        if self.carril > tope:
            self.carril = tope
            partes.append(tr("Se acaba tu carril: te incorporas a {carril}.").format(carril=self.carril_txt()))
        if self.rodar is not None:
            self.rodar.parar()
        self.rodar = self.app.son("grava_ruedas" if t["firme"] == "tierra" else "rodadura", bucle=True, vol=0.0)
        self.app.son("suspension", vol=0.3)
        self.decir(" ".join(partes))

    def _paradas(self):
        lista = self.ruta["paradas"]
        while self.parada_sig < len(lista):
            i = self.parada_sig
            q = lista[i]
            gap = q["km"] - self.km
            if gap < AJ("aviso_lejos") and (i, "lejos") not in self.avisos and gap > AJ("aviso_cerca"):
                self.avisos.add((i, "lejos"))
                extra = ""
                if q["tipo"] == "bascula":
                    extra = " " + AJ.frase("frases_bascula_abierta" if q["abierta"] else "frases_bascula_cerrada")
                self.app.son("notificacion", vol=0.4)
                self.decir(AJ.frase("frases_parada_lejos", parada=C.mayus(q["nombre"]), km=C.km_frase(gap)) + extra)
            if gap < AJ("aviso_cerca") and (i, "cerca") not in self.avisos and gap > 0:
                self.avisos.add((i, "cerca"))
                self.decir(T.parada_cerca(self, i, q) if self.trayecto else AJ.frase("frases_parada_cerca", parada=C.mayus(q["nombre"]), vel=int(AJ("vel_parada"))))
            if abs(gap) <= AJ("ventana_parada") and self.carril == 0 and self.vel <= AJ("vel_parada") and (self.parar_en == i or not self.auto):
                self.parada_sig = i + 1
                return self._entrar(i)
            if gap < -AJ("ventana_parada"):
                self.parada_sig = i + 1
                if self.parar_en == i:
                    self.parar_en = None
                if q["tipo"] == "bascula" and q["abierta"]:
                    self.p.sis.carretera.bascula_saltada()
                elif (i, "lejos") in self.avisos or (i, "cerca") in self.avisos:
                    self.decir(AJ.frase("frases_parada_pasada", parada=q["nombre"]))
                continue
            break

    def _entrar(self, i, antes=None):
        q = self.ruta["paradas"][i]
        self.en_parada = i
        self.parar_en = None
        self.vel = 0.0
        self.app.son("freno_aire" if C.es_trailer(self.v) else "frenazo", vol=0.5)
        return menu_parada(self, q, antes)

    def salir_parada(self):
        self.en_parada = None

    def _sonidos(self, dt, t):
        v = self.v
        rel = self.vel / max(1.0, self.vel_max())
        if self.motor is not None:
            self.motor.tono(v.modelo.get("tono", 1.0) * (0.6 + 1.1 * rel + (0.1 if pygame.K_UP in self.app.teclas or self.auto else 0.0)))
            self.motor.volumen(0.3 + 0.15 * rel)
        abiertas = self.abiertas()
        if self.rodar is not None:
            self.rodar.volumen(min(0.8, (0.05 + 0.45 * rel) * (AJ("vent_rodar") if abiertas else 1.0)))
            self.rodar.tono(0.7 + 0.6 * rel)
        self._sonidos_fuera(t, rel, abiertas)
        delante = self._delante()
        cerca = [o for o in self.trafico if 0 < o["km"] - self.km < AJ("trafico_vista")]
        if cerca:
            o = min(cerca, key=lambda x: x["km"] - self.km)
            gap = o["km"] - self.km
            if self.ruido is None or getattr(self, "_ruido_de", None) is not o:
                if self.ruido is not None:
                    self.ruido.parar()
                self._ruido_de = o
                self.ruido = self.app.son("motor_camion" if o["camion"] else "motor_coche", bucle=True, vol=0.0)
            self.ruido.volumen(max(0.0, 0.35 * (1.0 - gap / AJ("trafico_vista")) * (AJ("vent_trafico") if abiertas else 1.0)))
            self.ruido.pan = max(-0.8, min(0.8, (self.carril - o["carril"]) * 0.5))
        elif self.ruido is not None:
            self.ruido.parar()
            self.ruido = None
        self.t_sonar -= dt
        if delante is not None and self.t_sonar <= 0 and self.vel > delante["vel"]:
            gap = delante["km"] - self.km
            if gap < AJ("trafico_aviso"):
                self.t_sonar = 0.12 + 0.8 * gap / AJ("trafico_aviso")
                self.app.son("sonar", vol=0.5, tono=1.6 - gap / AJ("trafico_aviso") * 0.6)

    def _sonidos_fuera(self, t, rel, abiertas):
        """Lo de fuera: el aire y el ambiente del tramo. Con las ventanillas bajadas se oyen; subidas, el ambiente casi nada."""
        if self.aire is None:
            self.aire = self.app.son("viento_caida", bucle=True, vol=0.0)
        amb = t.get("ambiente") or "amb_campo"
        if self.amb_de != amb:
            if self.ambiente is not None:
                self.ambiente.parar()
            self.amb_de = amb
            self.ambiente = self.app.son(amb, bucle=True, vol=0.0)
        if self.aire is not None:
            self.aire.volumen(AJ("vent_aire") * rel if abiertas else 0.0)
        if self.ambiente is not None:
            self.ambiente.volumen(AJ("vent_ambiente") if abiertas else AJ("ambiente_cerrado"))

    def callar_fuera(self):
        self.entorno.callar()
        for c in (self.aire, self.ambiente):
            if c is not None:
                c.parar()
        self.aire = self.ambiente = self.amb_de = None

    # ------------------------------------------------------------------ llegar
    def _llegar(self, forzado=False):
        if self.hecho:
            return
        self.hecho = True
        self._callar()
        if not forzado:
            self.app.cerrar(self)
        p, mapa, dest = self.p, self.mapa, self.dest
        x, y, d = mapa.plaza_junto_a(dest)
        x, y = (x, mapa.carril("H", mapa._idx(y, mapa.NY), d)) if d in (1, 3) else (mapa.carril("V", mapa._idx(x, mapa.NX), d), y)
        p.pasar_horas(self.t_mundo / 3600.0)
        p.son("lugar_salida", cat="interfaz")
        p.j.carretera.km = float(p.j.carretera.km) + self.km
        self.v.vel = min(self.v.vel, 5.0)
        p.cambiar_mapa(mapa.id, x, y, d * 90.0, AJ.frase("frases_llegas", km=C.km_frase(self.km), destino=mapa.nombre, hora=p.hora_txt())
                       + " " + tr('Vas hacia el {v} por {describir}.').format(v=M.NOMBRE_DIR[d], describir=mapa.describir(x, y)))
        p.sis.carretera.control_al_llegar()

    def parar_aqui(self):
        """Se acaba el viaje donde estás, sin llegar (al abandonar el vehículo en un retén): el tiempo pasado cuenta."""
        if self.hecho:
            return
        self.hecho = True
        self._callar()
        self.app.cerrar(self)
        self.p.pasar_horas(self.t_mundo / 3600.0)
        self.p.j.carretera.km = float(self.p.j.carretera.km) + self.km

    def dar_la_vuelta(self):
        """Vuelves a la localidad de la que saliste, al principio de la carretera."""
        if self.hecho:
            return
        self.hecho = True
        self._callar()
        self.app.cerrar(self)
        p = self.p
        p.pasar_horas(self.t_mundo * 2 / 3600.0)
        p.j.carretera.km = float(p.j.carretera.km) + self.km * 2
        self.v.vel = 0.0
        self.v.rumbo = (self.v.rumbo + 180.0) % 360.0
        self.v.dir = M.dir_de_rumbo(self.v.rumbo)
        p.decir(AJ.frase("frases_vuelta", origen=self.origen.nombre), True)


# ====================================================================== menús
def menu_del_viaje(viaje):
    app, p = viaje.app, viaje.p

    def cerrar():
        app.cerrar(m)

    def vuelta():
        app.cerrar(m)
        viaje.dar_la_vuelta()

    def volante(soltar):
        def f():
            app.cerrar(m)
            (T.soltar_volante if soltar else T.tomar_volante)(viaje)
        return f

    def ya():
        app.cerrar(m)
        T.llegar_ya(viaje)

    if viaje.trayecto:
        ops = [Opcion(tr("Seguir el viaje"), cerrar, ayuda=tr("Vuelves a la carretera. También con Escape.")),
               Opcion(lambda: viaje.estado_txt(), ayuda=tr("Cómo va el viaje: los kilómetros, el tiempo que queda y la próxima parada.")),
               Opcion(tr("Llegar ya a {destino}").format(destino=viaje.mapa.nombre), ya,
                      ayuda=tr("Como Intro en el viaje: llegas ya, con el tiempo y el combustible de lo que falta. Con la policía buscándote no se puede, "
                               "y una báscula abierta con el tráiler cargado o un retén te paran antes.")),
               Opcion(tr("Tomar el volante y conducir tú"), volante(False),
                      ayuda=tr("Sigues conduciendo tú desde aquí, con el piloto automático puesto: las flechas conducen y el Tabulador lo quita.")),
               Opcion(tr("Las teclas del viaje"), lambda: app.decir(viaje.ayuda_txt(), True), ayuda=tr("Lo mismo que F1 en el viaje."))]
    else:
        ops = [Opcion(tr("Seguir conduciendo"), cerrar, ayuda=tr("Vuelves a la carretera. También con Escape.")),
               Opcion(lambda: viaje.estado_txt(), ayuda=tr("Cómo va el viaje. Intro lo vuelve a leer.")),
               Opcion(tr("Cómo se conduce la carretera"), lambda: app.decir(viaje.ayuda_txt(), True), ayuda=tr("Las teclas del viaje.")),
               Opcion(tr("Soltar el volante y seguir como un viaje"), volante(True),
                      ayuda=tr("El vehículo te lleva solo, como en el autobús o el taxi, e Intro llega ya con el tiempo y el combustible de lo que falta."))]
    ops.append(Opcion(tr("Dar la vuelta y volver a {origen}").format(origen=viaje.origen.nombre), vuelta,
                      ayuda=tr("Cambias de sentido y vuelves al principio de la carretera. El tiempo que llevas se pierde dos veces.")))
    ops[-1:-1] = CON.opciones_menu(viaje)
    if p.sis.carretera.encargo():
        ops.insert(2, Opcion(lambda: p.sis.carretera.encargo_txt(), ayuda=tr("Lo que llevas en el tráiler.")))
    if p.sis.contrabando.alijo():
        ops.insert(3, Opcion(lambda: p.sis.contrabando.alijo_txt(), ayuda=tr("Lo que llevas escondido entre la carga.")))
    m = Menu(app, tr("Viaje por {carretera}").format(carretera=viaje.ruta["nombre"]), ops)
    app.abrir(m)


def menu_parada(viaje, q, antes=None):
    """Lo que se hace en cada parada de la carretera, según su tipo."""
    app, p, v = viaje.app, viaje.p, viaje.v
    car = p.sis.carretera
    pesado = {"si": False}

    def hecho(texto):
        if texto:
            app.decir(texto, True)
        m.refrescar(False)

    def al_salir():
        if viaje.en_parada is None:
            return
        if q["tipo"] == "bascula" and q["abierta"] and not pesado["si"] and C.es_trailer(v) and car.encargo():
            car.bascula_saltada()
        viaje.salir_parada()

    def seguir():
        app.cerrar(m)
        app.decir(tr("Vuelves a la carretera."))

    def descansar():
        p.pasar_horas(AJ("descanso_horas"))
        p.cambiar_animo(AJ("animo_descanso"))
        return AJ.frase("frases_descanso")

    def dormir():
        p.pasar_horas(AJ("dormir_horas"), dormir=True)
        return AJ.frase("frases_dormir")

    def cafe():
        if not p.pagar(AJ.entero("cafe_precio")):
            return ""
        p.son("beber", cat="interfaz", vol=0.6)
        p.pasar_horas(0.25)
        return AJ.frase("frases_cafe")

    def comer():
        if not p.pagar(AJ.entero("comida_precio")):
            return ""
        p.son("comer", cat="interfaz", vol=0.6)
        p.pasar_horas(0.75)
        return AJ.frase("frases_comida")

    def repostar():
        if not p.gasta(v):
            return tr("Tu vehículo no gasta combustible: con el combustible quitado en Opciones, no hace falta.")
        if EL.electrico(v.modelo):                               # un eléctrico, en el punto de carga del área (vehiculos_electricos.py)
            n = p.repostar(v, None, precio=EL.precio_kwh())
            if not n:
                return tr("La batería ya está llena.") if p.litros(v) > 0 else ""
            return tr('Cargas {kwh} kilovatios hora en el punto de carga del área: {euros}.').format(kwh=int(round(n)), euros=euros(int(round(n * EL.precio_kwh()))))
        n = p.repostar(v, None, precio=AJ("precio_gasoleo"))
        if not n:
            return tr("El depósito ya está lleno.") if p.litros(v) > 0 else ""
        return AJ.frase("frases_repostar", litros=int(round(n)), euros=euros(int(round(n * AJ("precio_gasoleo")))))

    def mirar():
        p.cambiar_animo(AJ("animo_mirador"))
        return (q["desc"] + " " if q["desc"] else "") + AJ.frase("frases_mirador")

    def pesar():
        pesado["si"] = True
        return car.pesar()

    ops = [Opcion(q["desc"] or q["nombre"], ayuda=tr("Cómo es este sitio."))]
    if q["tipo"] == "descanso":
        ops += [Opcion(tr("Descansar un rato"), lambda: hecho(descansar()), ayuda=tr("Una hora: estiras las piernas y se te pasa el cansancio del volante.")),
                Opcion(tr("Dormir en la cabina"), lambda: hecho(dormir()), ayuda=tr("Unas horas de sueño en la litera o en el asiento.")),
                Opcion(tr("Un café: {e}").format(e=euros(AJ.entero("cafe_precio"))), lambda: hecho(cafe()), ayuda=tr("En la máquina del área."))]
    elif q["tipo"] == "gasolinera":
        ops += [Opcion(tr("Llenar el depósito de gasóleo profesional, a {p} el litro").format(p=AJ("precio_gasoleo")), lambda: hecho(repostar()),
                       ayuda=tr("Más barato que en las gasolineras de la ciudad. Si vas en un eléctrico, le cargas la batería en el punto de carga del área.")),
                Opcion(tr("Un café: {e}").format(e=euros(AJ.entero("cafe_precio"))), lambda: hecho(cafe()), ayuda=tr("En la barra.")),
                Opcion(tr("Comer: {e}").format(e=euros(AJ.entero("comida_precio"))), lambda: hecho(comer()), ayuda=tr("El menú de los camioneros."))]
    elif q["tipo"] == "bascula":
        ops.append(Opcion(tr("Pasar por la báscula"), lambda: hecho(pesar()),
                          ayuda=tr("Se pesa el tráiler cargado. Si la báscula está abierta y llevas carga, tienes que pasar; con sobrepeso, multa.")))
    elif q["tipo"] == "mirador":
        ops.append(Opcion(tr("Contemplar el paisaje"), lambda: hecho(mirar()), ayuda=tr("Te asomas un rato. Te anima.")))
    elif q["tipo"] == "venta":
        ops += [Opcion(tr("Comer: {e}").format(e=euros(AJ.entero("comida_precio"))), lambda: hecho(comer()), ayuda=tr("Comida casera.")),
                Opcion(tr("Un café: {e}").format(e=euros(AJ.entero("cafe_precio"))), lambda: hecho(cafe()), ayuda=tr("En la barra."))]
    ops.append(Opcion(tr("Seguir el viaje"), seguir, ayuda=tr("Vuelves a la carretera por el carril derecho.")))
    m = Menu(app, lambda: tr("{parada}. Tienes {dinero} euros").format(parada=C.mayus(q["nombre"]), dinero=p.j.dinero), ops, al_cerrar=al_salir,
             intro=AJ.frase("frases_parada_entras", parada=q["nombre"]))
    m.antes = antes
    app.abrir(m)
    return m
