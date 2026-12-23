"""Armas y heridas (1.8.6, issue 143): lo que deja cada disparo, en ti y en tus armas.

- Dónde te dan: un balazo o un golpe fuerte cae en la cabeza, el pecho, un brazo o una pierna, y se dice. Con un brazo
  herido apuntas peor; con una pierna herida vas más despacio; un golpe en la cabeza aturde y duele más. Un botiquín cura
  la peor herida y para la sangre; el hospital, o unas horas, las cura todas.
- Hemorragia y shock: a veces una herida sangra y la salud baja poco a poco hasta que usas un botiquín o se corta sola.
  Con poca salud y sangrando, entras en shock: oyes el corazón y te avisa.
- El silenciador se gasta: tiene sus disparos y, cuando le quedan pocos, se oye más; al final se rompe.
- Munición especial, en la armería: perforante (más daño a los vehículos), expansiva (más daño a la gente, menos
  alcance) y subsónica (más callada). Se elige para cada arma en el inventario.
- Armas largas a la vista: escopetas, fusiles y ametralladoras no se esconden a pie. Si pasas cerca de la policía con una,
  te dan el alto. A quien es agente, sus compañeros no se lo dan, y la dotación del turno no cuenta.
- Balas que rebotan: un tiro fallado puede dar a quien está cerca del blanco.
- Fuego de supresión: tus tiros, aunque fallen, hacen que quien está cerca agache la cabeza y apunte peor un momento.
- El francotirador y el viento: con el rifle y el fusil, a mucha distancia, el viento desvía la bala; con levante, más.
- Pólvora en la ropa: tras disparar, la ropa huele a pólvora unas horas. Si te detienen así, cuenta en la causa.
  Ducharte la limpia.

Los números y las frases están en los datos (evolucion.json, ajuste_heridas) y en el editor. Cada parte con su opción
(Opciones, Combate y Dificultad). En un servidor, con su capacidad (contenido.py); con las heridas en común, también en
los golpes de otros jugadores: dónde cae cada golpe lo decide el servidor, que ya ha decidido si llega (contenido_arbitro.py).
Subsistema p.sis.heridas; el estado en j.heridas.
"""
import random

from . import contenido
from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar
from .menus import Opcion

AJ = Ajustes("heridas", {
    "zona_pct": 55, "cabeza_pct": 12, "brazo_pct": 28, "pierna_pct": 28, "cabeza_dano": 1.5, "brazo_punteria": 0.12, "pierna_velocidad": 0.75,
    "cura_horas": 6, "sangra_pct": 25, "sangra_suave_pct": 10, "sangra_ps": 0.35, "sangra_segundos": 70, "shock_salud": 20,
    "silenciador_usos": 80, "silenciador_aviso": 10,
    "perforante_veh": 1.6, "expansiva_dano": 1.35, "expansiva_alcance": 0.8, "precio_especial": 60, "balas_especial": 30,
    "alto_metros": 14, "alto_pct": 35, "rebote_pct": 12, "rebote_dano": 12, "supresion_segundos": 2.5, "supresion_punteria": 0.55,
    "viento_metros": 80, "viento_fallo": 0.25, "polvora_horas": 4,
}, {
    "frases_zona": [tr("Te dan en {zona}.")],
    "frases_sangra": [tr("Sangras. Usa un botiquín, con Z, para cortarlo.")],
    "frases_shock": [tr("Te mareas, todo se aleja: estás entrando en shock.")],
    "frases_cortada": [tr("La herida deja de sangrar.")],
    "frases_curadas": [tr("Tus heridas se han curado.")],
    "frases_silenciador_aviso": [tr("El silenciador de {arma} está muy gastado: cada vez suena más. En una armería te ponen uno nuevo.")],
    "frases_silenciador_roto": [tr("El silenciador de {arma} se rompe. Ahora se te oye. En una armería te montan otro.")],
    "frases_alto": [tr("¡Eh, tú! ¡Alto! ¿Qué llevas ahí debajo?")],
    "frases_rebote": [tr("La bala rebota y alcanza a alguien que pasaba.")],
    "frases_viento": [tr("El viento desvía la bala.")],
    "frases_polvora": [tr("Te encuentran restos de pólvora en la ropa.")],
}, cero=("zona_pct", "sangra_pct", "sangra_suave_pct", "alto_pct", "rebote_pct", "cabeza_pct"))
ZONAS = {"cabeza": tr("la cabeza"), "pecho": tr("el pecho"), "brazo": tr("un brazo"), "pierna": tr("una pierna")}
MUNICIONES = [("normal", tr("normal")), ("perforante", tr("perforante")), ("expansiva", tr("expansiva")), ("subsonica", tr("subsónica"))]
ARMAS_LARGAS = ("escopeta", "rifle", "escopeta_combate", "fusil", "ametralladora", "carabina", "minigun", "escopeta_corredera", "rifle_palanca", "fusil_semi", "lanzacohetes", "lanzagranadas")
FRANCOTIRADOR = ("rifle", "fusil", "fusil_semi", "rifle_palanca", "carabina")
_AZAR = random.Random()                                         # sus tiradas no tocan el azar del resto del juego


def _cfg(p, k, serie=True):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


@registrar
class Heridas(Subsistema):
    nombre = "heridas"

    def conectar(self, eventos):
        eventos.escuchar("tiempo", self._al_tiempo)
        self._t = 0.0
        self._botiquines = None
        self._suprimidos = {}

    def si(self, k):
        p = self.p
        return _cfg(p, k) not in (False, "no") and contenido.permite(p, "heridas")

    def st(self):
        return self.j.heridas

    # ------------------------------------------------------------------ dónde te dan
    def al_herido(self, dano, origen, azar=_AZAR):
        """combate.danar_jugador: el golpe ya está restado. Devuelve el daño de más (la cabeza)."""
        p, st = self.p, self.st()
        if not origen or dano < 4:
            return 0.0
        sv = getattr(p, "sv", None) or {}
        if getattr(p, "en_servidor", False) and sv.get("t_agresor") == p.t:
            if not contenido.comun(p, "heridas"):
                return 0.0                                       # el golpe de otro jugador: sus heridas, solo con las heridas en común
            golpe = sv.get("golpe") or {}
            if "zona" in golpe:                                  # dónde cae lo ha decidido el servidor (servidor/arbitro.py)
                return self._herida(dano, golpe.get("zona") if golpe.get("zona") in ZONAS else None, float(golpe.get("rs", 100) or 100), azar)
        zona = None
        if self.si("heridas_zonas") and azar.random() * 100 < AJ("zona_pct"):
            r = azar.random() * 100
            zona = "cabeza" if r < AJ("cabeza_pct") else "brazo" if r < AJ("cabeza_pct") + AJ("brazo_pct") else \
                "pierna" if r < AJ("cabeza_pct") + AJ("brazo_pct") + AJ("pierna_pct") else "pecho"
        return self._herida(dano, zona, None, azar)

    def _herida(self, dano, zona, tirada, azar):
        """La herida de un golpe: zona (o None, si no cae en ninguna), y la tirada de la hemorragia, de 0 a 100 (o None: se
        tira aquí). Cada parte, con su opción."""
        p, st = self.p, self.st()
        extra = 0.0
        if self.si("heridas_zonas") and zona:
            if zona == "cabeza":
                extra = dano * (AJ("cabeza_dano") - 1)
            if zona in ("brazo", "pierna"):
                st.zonas[zona] = self._ahora()
            p.decir(AJ.frase("frases_zona", rng=azar, zona=ZONAS[zona]), canal="combate", prioridad="urgente")
        modo = _cfg(p, "hemorragia", "normal")
        if modo != "no" and contenido.permite(p, "heridas") and st.sangra <= 0:
            pct = AJ("sangra_suave_pct") if modo == "suave" else AJ("sangra_pct")
            if (azar.random() * 100 if tirada is None else tirada) < pct:
                st.sangra = AJ("sangra_segundos")
                p.decir(AJ.frase("frases_sangra", rng=azar), canal="combate", prioridad="urgente")
        return extra

    def dada(self, m):
        """Le has dado a otro jugador y el servidor dice dónde (contenido_arbitro.py)."""
        zona = m.get("zona")
        if zona in ZONAS and self.si("heridas_zonas"):
            self.p.decir(tr("Le das a {nombre} en {zona}.").format(nombre=str(m.get("nombre", ""))[:40] or tr("alguien"), zona=ZONAS[zona]), False)

    def _ahora(self):
        p = self.p
        return p.dia * 1440 + p.reloj

    def mod_punteria(self):
        return -AJ("brazo_punteria") if "brazo" in self.st().zonas and self.si("heridas_zonas") else 0.0

    def factor_velocidad(self):
        return AJ("pierna_velocidad") if "pierna" in self.st().zonas and self.si("heridas_zonas") else 1.0

    def curar(self, todo=False):
        st = self.st()
        if st.sangra > 0:
            st.sangra = 0.0
            if not todo:
                self.p.decir(AJ.frase("frases_cortada"))
        if todo:
            st.zonas.clear()
            st.shock = False
        elif st.zonas:
            st.zonas.pop("brazo" if "brazo" in st.zonas else next(iter(st.zonas)))

    def estado_txt(self):
        st = self.st()
        partes = [tr("Herida en {z}").format(z=ZONAS[z]) for z in st.zonas]
        if st.sangra > 0:
            partes.append(tr("sangras"))
        if st.polvora > self._ahora():
            partes.append(tr("tu ropa huele a pólvora"))
        return ", ".join(partes)

    # ------------------------------------------------------------------ cada momento
    def _al_tiempo(self, minutos, dt=0.0):
        p, st, j = self.p, self.st(), self.j
        if not dt or not contenido.permite(p, "heridas"):
            return
        b = int(j.objetos.get("botiquin", 0) or 0)
        if self._botiquines is not None and b < self._botiquines and (st.sangra > 0 or st.zonas):
            self.curar()                                         # acabas de usar un botiquín (Z)
        self._botiquines = b
        if st.zonas and (j.salud >= j.salud_max - 0.5 or self._ahora() - min(st.zonas.values()) > AJ("cura_horas") * 60):
            st.zonas.clear()
            p.decir(AJ.frase("frases_curadas"))
        if st.sangra > 0:
            st.sangra -= dt
            j.salud = max(1.0, float(j.salud) - AJ("sangra_ps") * dt)
            if st.sangra <= 0:
                p.decir(AJ.frase("frases_cortada"))
            elif j.salud < AJ("shock_salud") and not st.shock:
                st.shock = True
                p.son("latido", vol=0.6)
                p.decir(AJ.frase("frases_shock"), True)
        if st.shock and (st.sangra <= 0 or j.salud >= AJ("shock_salud")):
            st.shock = False
        if st.polvora and float(getattr(j, "suciedad", 50) or 0) < 0.5:
            st.polvora = 0                                       # recién duchad[o|a]
        self._t -= dt
        if self._t <= 0:
            self._t = 3.0
            self._alto()

    # ------------------------------------------------------------------ tus disparos
    def al_disparar(self, m, a):
        """combate.atacar, con un arma de fuego: el silenciador se gasta, la munición especial y la pólvora."""
        p, st = self.p, self.st()
        if not contenido.permite(p, "heridas"):
            return
        if self.si("polvora_ropa"):
            st.polvora = self._ahora() + AJ("polvora_horas") * 60
        if m.get("silenciador") and self.si("silenciador_gasta"):
            usos = int(m.get("silenciador_usos", AJ.entero("silenciador_usos"))) - 1
            m["silenciador_usos"] = usos
            if usos <= 0:
                m["silenciador"] = False
                m.pop("silenciador_usos", None)
                p.decir(AJ.frase("frases_silenciador_roto", arma=a.get("nombre", "")), True)
            elif usos == AJ.entero("silenciador_aviso"):
                p.decir(AJ.frase("frases_silenciador_aviso", arma=a.get("nombre", "")))
        tipo = m.get("municion", "normal")
        if tipo != "normal":
            k = "mun_" + tipo
            if int(p.j.objetos.get(k, 0) or 0) > 0:
                p.j.objetos[k] -= 1
            else:
                m["municion"] = "normal"

    def municion(self, a):
        if not self.si("municion_especial") or a.get("tipo") != "fuego":
            return "normal"
        m = self.j.armas.get(a["id"]) or {}
        return m.get("municion", "normal")

    def factor_persona(self, a):
        return AJ("expansiva_dano") if self.municion(a) == "expansiva" else 1.0

    def factor_vehiculo(self, a):
        return AJ("perforante_veh") if self.municion(a) == "perforante" else 1.0

    def factor_alcance(self, a):
        return AJ("expansiva_alcance") if self.municion(a) == "expansiva" else 1.0

    def silenciosa(self, a):
        return self.municion(a) == "subsonica"

    def punteria_tiro(self, a, d):
        """El viento, con un arma de francotirador a mucha distancia: lo que se resta a la probabilidad de dar."""
        p = self.p
        if not self.si("viento_francotirador") or a.get("id") not in FRANCOTIRADOR or d < AJ("viento_metros"):
            return 0.0
        v = p.cl_viento() if hasattr(p, "cl_viento") else 1.0
        return -AJ("viento_fallo") * max(0.0, float(v) - 0.4)

    def al_fallar(self, o, a, azar=_AZAR):
        """Un tiro tuyo que no da: rebota a veces en quien está cerca y quien está cerca agacha la cabeza."""
        p = self.p
        if not contenido.permite(p, "heridas") or a.get("tipo") != "fuego" or o is None:
            return
        if self.si("supresion"):
            self._suprimidos[id(o)] = p.t + AJ("supresion_segundos")
        if self.si("rebotes") and azar.random() * 100 < AJ("rebote_pct"):
            cerca = [e for e in p.personas if e is not o and not e.muerto and e.tipo not in ("aliado", "perro", "jugador") and e.dist(o.x, o.y) < 4]
            if cerca:
                p.decir(AJ.frase("frases_rebote", rng=azar), canal="combate")
                p.danar_persona(azar.choice(cerca), AJ("rebote_dano"))

    def supresion(self, e):
        """El tirador al que acabas de tirar apunta peor un momento."""
        hasta = self._suprimidos.get(id(e))
        if hasta is None:
            return 1.0
        if hasta < self.p.t:
            self._suprimidos.pop(id(e), None)
            return 1.0
        return AJ("supresion_punteria")

    # ------------------------------------------------------------------ armas largas a la vista
    def arma_larga(self):
        """¿Llevas encima un arma larga tuya? La dotación del turno de policía es del cuerpo y no cuenta."""
        j = self.j
        pol = j.policia if isinstance(j.policia, dict) else {}
        dotacion = set(pol.get("dotacion") or ())
        return any(k in ARMAS_LARGAS and k not in dotacion for k in (j.armas or {}))

    def companero(self):
        """De agente, de servicio o no, tus compañeros te conocen y no te dan el alto por lo que llevas."""
        p = self.p
        return bool(p.de_servicio() or p.es_agente())

    def _alto(self, azar=_AZAR):
        p, j = self.p, self.j
        if not self.si("armas_a_la_vista") or j.veh is not None or j.estrellas > 0 or self.companero() or not self.arma_larga():
            return
        x, y = p.pos()
        poli = [e for e in p.personas if getattr(e, "tipo", "") == "policia" and not e.muerto and e.dist(x, y) < AJ("alto_metros")]
        st = self.st()
        if poli and st.alto < p.t and azar.random() * 100 < AJ("alto_pct"):
            st.alto = p.t + 120
            p.son("silbato", xy=(poli[0].x, poli[0].y))
            p.decir(AJ.frase("frases_alto", rng=azar), True)
            p.delito(2, tr("llevar un arma larga a la vista"), denuncia=True)

    def polvora_en_detencion(self):
        """Al detenerte: si la ropa huele a pólvora, cuenta."""
        p, st = self.p, self.st()
        if self.si("polvora_ropa") and st.polvora > self._ahora():
            st.polvora = 0
            p.decir(AJ.frase("frases_polvora"))
            return True
        return False

    def limpiar_ropa(self):
        self.st().polvora = 0

    # ------------------------------------------------------------------ la armería y el inventario
    def opciones_armeria(self, Opcion_, factor, refrescar):
        p = self.p
        if not self.si("municion_especial"):
            return []
        out = []
        for k, nombre in MUNICIONES[1:]:
            precio = int(AJ("precio_especial") * factor)
            n = AJ.entero("balas_especial")

            def comprar(k=k, precio=precio, n=n):
                if p.pagar(precio):
                    p.j.objetos["mun_" + k] = int(p.j.objetos.get("mun_" + k, 0) or 0) + n
                    p.son("recarga", cat="interfaz")
                    refrescar()
            out.append(Opcion_(tr("Munición {tipo}, {n} balas: {precio} euros. Tienes {t}").format(tipo=nombre, n=n, precio=precio, t=int(p.j.objetos.get("mun_" + k, 0) or 0)), comprar,
                               ayuda={"perforante": tr("Atraviesa la chapa: más daño a los vehículos."), "expansiva": tr("Más daño a la gente, pero alcanza menos."),
                                      "subsonica": tr("Más callada: los disparos se oyen menos lejos.")}[k] + " " + tr("Se elige para cada arma en el inventario.")))
        return out

    def opciones_inventario(self, Opcion_, refrescar):
        p, j = self.p, self.j
        if not self.si("municion_especial"):
            return []
        out = []
        for ident, m in (j.armas or {}).items():
            a = next((x for x in p.datos["armas"] if x["id"] == ident), None)
            if a is None or a.get("tipo") != "fuego":
                continue

            def cambiar(m=m):
                tipos = [k for k, _ in MUNICIONES if k == "normal" or int(j.objetos.get("mun_" + k, 0) or 0) > 0]
                actual = m.get("municion", "normal")
                m["municion"] = tipos[(tipos.index(actual) + 1) % len(tipos)] if actual in tipos else "normal"
                refrescar()
            out.append(Opcion_(lambda m=m, a=a: tr("Munición de {arma}: {tipo}").format(arma=a["nombre"], tipo=dict(MUNICIONES).get(m.get("municion", "normal"))), cambiar,
                               ayuda=tr("Intro cambia a la siguiente que tengas: normal, perforante, expansiva o subsónica.")))
        return out


def opciones(si_no, lista_p):
    return [si_no("heridas_zonas", tr("Dónde te dan"),
                  tr("Con sí, que es lo de serie, un balazo o un golpe fuerte cae en la cabeza, el pecho, un brazo o una pierna, y se dice. Con un brazo herido apuntas "
                     "peor; con una pierna, vas más despacio; en la cabeza duele más. Un botiquín cura la peor; el hospital o unas horas, todas. Con no, solo cuenta la salud.")),
            lista_p("hemorragia", tr("Hemorragias y shock"), {"normal": tr("normales"), "suave": tr("suaves"), "no": tr("no")},
                    tr("Con normales, que es lo de serie, algunas heridas sangran y la salud baja poco a poco hasta que usas un botiquín o se corta sola; con poca salud, "
                       "entras en shock y oyes el corazón. Con suaves, sangran menos veces. Con no, nunca.")),
            si_no("silenciador_gasta", tr("El silenciador se gasta"),
                  tr("Con sí, que es lo de serie, el silenciador aguanta unos cuantos disparos: te avisa cuando está gastado y al final se rompe. Con no, dura para siempre.")),
            si_no("municion_especial", tr("Munición especial"),
                  tr("Con sí, que es lo de serie, en la armería se vende munición perforante, expansiva y subsónica, y en el inventario eliges cuál usa cada arma. Con no, no se vende.")),
            si_no("armas_a_la_vista", tr("Las armas largas no se esconden"),
                  tr("Con sí, que es lo de serie, si llevas una escopeta, un fusil o una ametralladora y pasas a pie cerca de la policía, te pueden dar el alto. Si eres agente, tus compañeros no te lo dan. Con no, nadie las ve.")),
            si_no("rebotes", tr("Balas que rebotan"),
                  tr("Con sí, que es lo de serie, un tiro tuyo que falla puede rebotar y dar a quien está cerca del blanco. Con no, se pierde.")),
            si_no("supresion", tr("Fuego de supresión"),
                  tr("Con sí, que es lo de serie, aunque falles, a quien le tiras agacha la cabeza y apunta peor un par de segundos. Con no, no.")),
            si_no("viento_francotirador", tr("El viento y el francotirador"),
                  tr("Con sí, que es lo de serie, con un rifle o un fusil a mucha distancia el viento desvía la bala, y con levante más. Con no, no cuenta.")),
            si_no("aturdidoras", tr("La pistola aturdidora"),
                  tr("Con sí, que es lo de serie, en la armería se vende una pistola aturdidora: deja a quien le da en el suelo unos segundos, sin quitarle vida. "
                     "Se usa como el espray, y no cambia nada de tu voz ni de lo que oyes. Con no, no se vende.")),
            si_no("polvora_ropa", tr("Pólvora en la ropa"),
                  tr("Con sí, que es lo de serie, tras disparar la ropa huele a pólvora unas horas, y si te detienen así cuenta en la causa. Ducharte la limpia. Con no, no."))]
