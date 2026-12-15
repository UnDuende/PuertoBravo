"""Las órdenes al compañero o la compañera de patrulla, por la emisora (Mayúsculas J), siendo agente de servicio.

Es un subsistema (p.sis.patrulla_ordenes) al que llama policia_equipo.py, que es quien tiene a la persona que patrulla
contigo: cada fotograma le pregunta si hay una orden que la mueva, y la emisora le pide las órdenes que se pueden dar.

- Ven conmigo: lo de siempre. Va contigo en el coche y a pie te sigue.
- Sígueme con la patrulla: se sube al coche patrulla y va detrás de ti por las calles mientras vas a pie, con el motor
  que se oye; si te subes tú, se acaba la orden y va contigo.
- Ve a por uno de los sospechosos del aviso: corre detrás de él, dice por la emisora cómo le va y, al alcanzarle,
  forcejea hasta reducirle (a veces se le suelta) y le esposa; una unidad se lo lleva y cuenta como detenido del aviso.
  Después, si vas a pie y la patrulla está lejos, va a por ella y te la trae a donde estás. Mientras le persigue, quien
  huye no se da por perdido si sigue cerca de tu compañero.
- Tráeme la patrulla: va a por el coche y te lo trae.
- Espérame aquí: se queda donde está.
- ¿Cómo vas?: te dice lo que está haciendo.

La opción «De agente, dar órdenes a quien patrulla contigo» lo enciende o lo apaga. Los números y las frases van con las
del compañero, en vida.json, sección policia_equipo. Solo jugando en solitario, como el oficio.
"""
import math
import random

from . import mundo as M
from .i18n import tr
from .opciones_dep import Depende
from .policia_equipo import AJ
from .subsistemas import Subsistema, registrar

ORDENES = ("conmigo", "patrulla", "espera", "detener")


def opciones(lista_p, si_no):
    """La opción de Opciones, en La calle, con las demás del oficio de policía."""
    return [
        si_no("policia_ordenes", tr("De agente, dar órdenes a quien patrulla contigo"),
              tr("Con sí, que es lo de serie, si patrullas con compañero o compañera, en la emisora (Mayúsculas J, a pie o al volante) le das órdenes: que vaya contigo a pie, "
                 "que te siga con la patrulla mientras vas a pie, que vaya a por uno de los sospechosos del aviso mientras tú vas a por otro, que te traiga la patrulla "
                 "a donde estás o que te espere donde está; y «¿Cómo vas?» te dice lo que hace. Cuando persigue a alguien, te va diciendo por la emisora a cuántos metros "
                 "le lleva; al alcanzarle forcejea con él, a veces se le suelta, y al final le esposa y una unidad se lo lleva, que cuenta como detenido del aviso. "
                 "Después, si la patrulla te queda lejos, va a por ella y te la trae. Con no, va contigo y hace lo de siempre, sin órdenes. Necesita «De agente, patrullar "
                 "con compañero». Las cifras y las frases se cambian en el editor de mods. Solo jugando en solitario."),
              depende=Depende("oficio_policia", "policia_companero", cuando=lambda c: c["oficio_policia"] and c["policia_companero"] != "no")),
    ]


@registrar
class PatrullaOrdenes(Subsistema):
    nombre = "patrulla_ordenes"

    def __init__(self, p):
        super().__init__(p)
        self.reiniciar()

    def reiniciar(self):
        """Sin órdenes: va contigo, como siempre. Si conducía la patrulla, la para."""
        if getattr(self, "orden", None) == "patrulla":
            self._parar_coche()
        self.orden = "conmigo"
        self.obj = None                                      # el sospechoso al que persigue
        self.forcejeo = None                                 # segundos que le quedan forcejeando con él
        self.aturdido = 0.0                                  # segundos que tarda en levantarse si se le ha soltado
        self.t_informe = 0.0

    # ------------------------------------------------------------------ ayudantes
    def _activa(self):
        p = self.p
        return bool(p.cfg["policia_ordenes"]) and p.de_servicio() and p.sis.policia_equipo.companero() is not None

    def _comp(self):
        return self.p.sis.policia_equipo.companero()

    def _aviso(self):
        return (self.p.trabajo or {}).get("aviso") if self.p.de_servicio() else None

    def _patrulla(self):
        return self.p.sis.policia_servicio.patrulla()

    def _decir(self, clave, **kw):
        q = self._comp()
        p = self.p
        p.son("emisora", cat="interfaz", vol=0.55)
        p.decir(AJ.frase(clave, nombre=q.nombre if q is not None else tr("Agente"), **kw), canal="policia")

    def _poner_a_pie(self, q):
        """Si iba en el coche, se baja a tu lado."""
        p = self.p
        if q not in p.personas:
            x, y = p.pos()
            q.x, q.y = p.mundo.punto_libre(x + 1.5, y + 1.0)
            p.personas.append(q)

    @staticmethod
    def _metros(d):
        return max(1, int(round(d)))

    def persigue(self):
        """¿Va detrás de un sospechoso por orden tuya?"""
        return self.orden == "detener" and self.obj is not None

    def distancia_a(self, s):
        """A cuántos metros está quien patrulla contigo de ese sospechoso, si le persigue por orden tuya; si no, infinito."""
        q = self._comp()
        if self.obj is not s or q is None or self.orden != "detener":
            return math.inf
        return q.dist(s.x, s.y)

    # ------------------------------------------------------------------ dar las órdenes
    def ordenar(self, orden, s=None):
        """Da una orden. Devuelve True si la ha recibido."""
        p = self.p
        q = self._comp()
        if not self._activa() or orden not in ORDENES or q is None:
            p.app.son("error")
            return False
        if orden == "patrulla" and (self._patrulla() is None or p.j.veh is self._patrulla()):
            p.app.son("error")
            p.decir(tr("Para que te siga con la patrulla, bájate tú del coche."), True)
            return False
        if orden == "detener" and s is None:
            return False
        if self.orden == "patrulla" and orden != "patrulla":
            self._parar_coche()
        if orden != "conmigo":
            p.sis.policia_equipo.dejar_de_traer()                # iba a por la patrulla: ahora manda tu orden
        self.orden, self.obj, self.forcejeo, self.t_informe, self.aturdido = orden, s, None, 0.0, 0.0
        if orden == "patrulla":
            if q in p.personas:
                p.personas.remove(q)
            p.son("puerta_coche", xy=(self._patrulla().x, self._patrulla().y))
            p.son("arranque", xy=(self._patrulla().x, self._patrulla().y), ref=6, maxd=80)
            self._decir("frases_orden_patrulla")
        elif orden == "detener":
            self._poner_a_pie(q)
            self._decir("frases_orden_detener", sospechoso=s.nombre)
        elif orden == "espera":
            self._poner_a_pie(q)
            self._decir("frases_orden_espera")
        else:
            self._decir("frases_orden_conmigo")
        return True

    def traer(self):
        p = self.p
        if not p.sis.policia_equipo.traer_patrulla():
            p.app.son("error")
            p.decir(tr("Ahora no hay patrulla que traerte: o va contigo, o ya viene."), True)
            return False
        self.reiniciar()
        return True

    def informe(self):
        """«¿Cómo vas?»: lo que está haciendo ahora."""
        p = self.p
        q = self._comp()
        if q is None:
            return
        x, y = p.pos()
        if p.sis.policia_equipo.trayendo():
            self._decir("frases_estado_trae")
        elif self.orden == "detener" and self.obj is not None:
            self._decir("frases_estado_persigue", sospechoso=self.obj.nombre, metros=self._metros(q.dist(self.obj.x, self.obj.y)))
        elif self.orden == "patrulla" and self._patrulla() is not None:
            v = self._patrulla()
            self._decir("frases_estado_patrulla", metros=self._metros(v.dist(x, y)))
        elif self.orden == "espera":
            self._decir("frases_estado_espera", metros=self._metros(q.dist(x, y)))
        elif p.j.veh is not None and q not in p.personas:
            self._decir("frases_estado_coche")
        else:
            self._decir("frases_estado_conmigo")

    def _estado_txt(self):
        p = self.p
        q = self._comp()
        trato = p.sis.policia_equipo.trato()
        if p.sis.policia_equipo.trayendo():
            que = tr("va a por la patrulla para traértela")
        elif self.orden == "detener" and self.obj is not None:
            que = tr("persigue a {s}").format(s=self.obj.nombre)
        elif self.orden == "patrulla":
            que = tr("te sigue con la patrulla")
        elif self.orden == "espera":
            que = tr("te espera donde le dejaste")
        else:
            que = tr("va contigo")
        return tr("{trato_mayus}, {nombre}, {que}. Intro: ¿cómo vas?").format(trato_mayus=trato[:1].upper() + trato[1:], nombre=q.nombre, que=que)

    def opciones_emisora(self, Opcion, cerrar_y):
        """Las órdenes que se pueden dar ahora, en el menú de la emisora."""
        p = self.p
        if not self._activa() or (p.trabajo or {}).get("companero_caido"):
            return []
        j = p.j
        v = self._patrulla()
        ops = [Opcion(lambda: self._estado_txt(), cerrar_y(self.informe),
                      ayuda=tr("Te dice por la emisora lo que está haciendo: si va contigo, a cuántos metros va de quien persigue o dónde está con la patrulla."))]
        if self.orden != "conmigo":
            ops.append(Opcion(tr("Orden: ven conmigo"), cerrar_y(lambda: self.ordenar("conmigo")),
                              ayuda=tr("Lo de siempre: va contigo en el coche y a pie te sigue.")))
        a = self._aviso()
        x, y = p.pos()
        activos = [s for s in p.sis.policia_servicio.activos(a) if s is not self.obj] if a else []
        for s in sorted(activos, key=lambda s: s.dist(x, y))[:4]:
            ops.append(Opcion(lambda s=s: tr("Orden: ve a por {nombre}. {situar}").format(nombre=s.nombre, situar=p.situar(s.x, s.y, tr("Está"))),
                              cerrar_y(lambda s=s: self.ordenar("detener", s)),
                              ayuda=tr("Corre detrás de él mientras tú vas a por otro, te dice cómo le va y, al alcanzarle, le reduce y le esposa. Si la patrulla te queda "
                                       "lejos, luego va a por ella y te la trae.")))
        if v is not None and j.veh is not v and self.orden != "patrulla":
            ops.append(Opcion(tr("Orden: sígueme con la patrulla"), cerrar_y(lambda: self.ordenar("patrulla")),
                              ayuda=tr("Se sube al coche patrulla y va detrás de ti por las calles mientras vas a pie, para tenerlo cerca al detener a alguien. "
                                       "Si te subes tú, se acaba la orden.")))
        if v is not None and j.veh is None and not p.sis.policia_equipo.trayendo() and v.dist(x, y) > 12:
            ops.append(Opcion(tr("Orden: tráeme la patrulla"), cerrar_y(self.traer),
                              ayuda=tr("Va a por el coche patrulla y para a tu lado con él, para subir a los detenidos o seguir.")))
        if self.orden != "espera":
            ops.append(Opcion(tr("Orden: espérame aquí"), cerrar_y(lambda: self.ordenar("espera")),
                              ayuda=tr("Se queda donde está hasta que le des otra orden.")))
        return ops

    # ------------------------------------------------------------------ cada fotograma
    def actualizar(self, q, dt):
        """Lo que hace por la orden que le has dado. Devuelve True si la orden la mueve este fotograma; False para lo de siempre."""
        if self.orden == "conmigo":
            return False
        if not self._activa():
            self.reiniciar()
            return False
        if self.orden == "espera":
            self._poner_quieto(q)
            return True
        if self.orden == "patrulla":
            return self._conducir(q, dt)
        return self._perseguir(q, dt)

    def _poner_quieto(self, q):
        if q not in self.p.personas:
            self._poner_a_pie(q)

    # ------------------------------------------------------------------ perseguir a un sospechoso
    def _perseguir(self, q, dt):
        p = self.p
        a = self._aviso()
        s = self.obj
        if a is None or s is None or s not in a.get("sospechosos", []) or s.muerto:
            self._fin_objetivo(s, perdido=s is not None and getattr(s, "perdido", False))
            return False
        self._poner_a_pie(q)
        d = q.dist(s.x, s.y)
        if self.forcejeo is not None:
            self.forcejeo -= dt
            q.x, q.y = s.x + 0.6, s.y
            if self.forcejeo <= 0:
                self.forcejeo = None
                if getattr(s, "rendido", False) or random.random() * 100 < AJ("orden_reduce_pct"):
                    self._esposar(a, q, s)
                    return True
                s.estado, s.t_estado, s.plan = "huye", 60.0, "huye"
                self.aturdido = 2.0
                self._decir("frases_se_suelta", sospechoso=s.nombre)
            return True
        if self.aturdido > 0:                                # se levanta del suelo antes de seguir corriendo
            self.aturdido -= dt
            return True
        if d > AJ("orden_alcance"):
            p._andar_hacia(q, s.x, s.y, AJ("orden_persigue_vel"), dt)
            q.t_paso -= dt
            if q.t_paso <= 0:
                q.t_paso = 0.3
                p.son("paso_npc", xy=(q.x, q.y), ref=3, maxd=30, vol=0.7, tono=0.9)
            self.t_informe += dt
            if self.t_informe >= AJ("orden_informe_cada"):
                self.t_informe = 0.0
                self._decir("frases_persigue_informe", sospechoso=s.nombre, metros=self._metros(d))
            return True
        if getattr(s, "rendido", False):
            self._esposar(a, q, s)
            return True
        self.forcejeo = AJ("orden_forcejeo")
        s.estado = "quieto"
        p.son("golpe", xy=(s.x, s.y), ref=5, maxd=60, vol=0.7)
        p.decir(AJ.frase("frases_forcejeo", nombre=q.nombre, sospechoso=s.nombre))
        return True

    def _esposar(self, a, q, s):
        """Le esposa: una unidad se lo lleva y cuenta como detenido vivo del aviso. Luego vuelve contigo con la patrulla."""
        p = self.p
        if s in a["sospechosos"]:
            a["sospechosos"].remove(s)
        if s in p.personas:
            p.personas.remove(s)
        if p.objetivo is s:
            p.objetivo = None
        a["detenidos"] += 1
        a["vivos"] = int(a.get("vivos", 0)) + 1
        a["por_companero"] = int(a.get("por_companero", 0)) + 1
        p.j.stats["detenidos_companero"] = int(p.j.stats.get("detenidos_companero", 0)) + 1
        p.son("esposas", xy=(s.x, s.y), ref=5, maxd=60)
        self._decir("frases_companero_detiene", sospechoso=s.nombre)
        self.reiniciar()
        v = self._patrulla()
        x, y = p.pos()
        if v is not None and p.j.veh is None and v.dist(x, y) > AJ("companero_metros"):
            p.sis.policia_equipo.traer_patrulla()

    def _fin_objetivo(self, s, perdido):
        """Ya no hay a quién perseguir: lo has detenido tú, ha caído o se ha perdido. Vuelve contigo."""
        if s is not None:
            self._decir("frases_companero_pierde" if perdido else "frases_objetivo_fuera", sospechoso=s.nombre)
        self.reiniciar()

    # ------------------------------------------------------------------ seguirte con la patrulla
    def _parar_coche(self):
        p = self.p
        v = self._patrulla()
        if v is None:
            return
        v.vel = 0.0
        if p.j.veh is not v and v.canal is not None:
            v.canal.parar()
            v.canal = None

    def _conducir(self, q, dt):
        p = self.p
        j = p.j
        v = self._patrulla()
        if v is None or j.veh is v:                          # sin coche, o te has subido tú: va contigo
            self.orden = "conmigo"
            return False
        if q in p.personas:
            p.personas.remove(q)
        x, y = p.pos()
        d = v.dist(x, y)
        if d > 250:                                          # te has alejado mucho: da la vuelta por otras calles y aparece cerca
            px, py, dr = p.mundo.plaza_en(x, y)
            v.x, v.y, v.dir, v.rumbo, v.vel = px, py, dr, dr * 90.0, 0.0
            d = v.dist(x, y)
        obj = 0.0
        if d > AJ("orden_patrulla_metros"):
            obj = min(v.modelo["vel_max"] * 0.6, AJ("orden_patrulla_vel"))
            if d < 40:
                obj = min(obj, max(4.0, d * 0.3))
            dx, dy = M.DIRS[v.dir]
            ade = (x - v.x) * dx + (y - v.y) * dy
            lat = abs((x - v.x) * dy - (y - v.y) * dx)
            if ade < -15 and lat < 20 and p.t > v.t_giro:   # te ha pasado de largo: da la vuelta
                v.t_giro = p.t + 3
                v.dir = (v.dir + 2) % 4
            if p._obstaculo(v):
                obj = 0.0
        v.vel += max(-v.modelo["freno"] * dt, min(v.modelo["acel"] * dt, obj - v.vel))
        if v.vel > 0.05:
            p._mover_via(v, dt, 0.0, p._decidir_policia)
        p._motor(v, False)
        v.canal.mover(v.x, v.y)
        v.canal.tono(v.modelo["tono"] * (0.6 + 1.3 * abs(v.vel) / v.modelo["vel_max"]))
        if v.sirena is not None:
            v.sirena.mover(v.x, v.y)
        q.x, q.y = v.x, v.y
        return True
