"""Lo malo del campo: los cuatreros que vienen a por tu ganado, los jabalíes que destrozan tu parcela y el ganado que robas tú.

- Los cuatreros. Con ganado en tu granja (ganaderia.py), de vez en cuando alguien lo ronda de noche: te avisan de que se
  ha visto gente extraña, y unas noches después vienen. Si esa noche haces guardia en la granja (con tu gente de la banda,
  si la tienes, y con tu perro pastor), hay pelea de verdad: si ganas, huyen y a veces coges a uno, que se entrega en el
  cuartel y la cooperativa te da una recompensa; si pierdes, sales herid[o|a] y se llevan animales. Si no haces guardia,
  tus perros pueden pararlos; si no, se llevan lo que pueden. El robo se denuncia en el cuartel (en una comisaría): a
  veces la policía recupera el ganado unos días después. El seguro agrario paga su parte de lo robado.
- Los jabalíes. En verano y en otoño bajan a por tu parcela y estropean el cultivo (cultivo.danar). Un pastor eléctrico
  alrededor de la parcela casi los quita, y tu perro pastor ayuda. También entran, menos, en la granja: los bancales del
  huerto al aire libre y la fruta madura de los frutales (huerto.danar_monte); el invernadero protege lo suyo. La batida contra ellos es cosa del coto de caza.
- Robar ganado tú: de noche, en una finca de la comarca, con tu gente si la tienes. Se vende a un tratante sin papeles
  por dinero negro (el de capo.py, que hay que blanquear). Los guardas pegan; si te pillan, te denuncian a la policía
  (combate.delito) y te buscan; aunque salga bien, alguien puede haber visto algo.

Lo que se hace en la granja, en su menú (menus_granja.py); la denuncia, en el cuartel; el pastor eléctrico, en el menú de la
parcela. En un servidor, con la capacidad «delitos». Números y frases en evolucion.json (ajuste «campo_conflictos»).
Subsistema p.sis.campo_conflictos; el estado en j.campo_conflictos (estado_campo_crimen.py).
"""
import random

from . import campo_lances as L
from . import contenido, cultivo
from . import ganaderia as G
from . import perros_guardia as PG
from . import trabajos_mundo as TM
from .ajustes import Ajustes, quien_es
from .formato import euros
from .i18n import tr
from .menus import Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("campo_conflictos", {
    # los cuatreros
    "rastro_pct": 2.5, "rastro_ugm": 3, "rastro_dias": 4, "robo_pct": 40, "bajas_max": 3, "cuatreros_fuerza": 3.0, "guardia_horas": 6,
    "guardia_viene_pct": 70, "captura_pct": 35, "recompensa": 250, "denuncia_dias": 3, "recupera_pct": 35, "recupera_dias_min": 1, "recupera_dias_max": 4,
    "herida_min": 10, "herida_max": 25,
    # los jabalíes
    "jabali_pct": 6, "jabali_granja_pct": 3, "jabali_dano": 25, "cerca_precio": 180, "cerca_pct": 15, "perro_jabali_pct": 60,
    # robar ganado tú
    "robo_horas": 4, "guardas_fuerza": 2.6, "robo_cabezas_min": 1, "robo_cabezas_max": 3, "tratante_pct": 45, "robo_busqueda": 2, "robo_visto_pct": 15,
    "robo_cada": 3, "pocos_pct": 40,
}, {
    "frases_rastro": [tr("En la cooperativa te avisan: estas noches se ha visto una furgoneta rondando tu granja con las luces apagadas. Huele a cuatreros.")],
    "frases_robo": [tr("Esta noche han entrado cuatreros en tu granja y se han llevado {animales}. Puedes denunciarlo en el cuartel.")],
    "frases_robo_perros": [tr("Esta noche alguien ha intentado entrar en tu granja, pero {perro} ha armado tal escándalo que han huido sin llevarse nada.")],
    "frases_guardia_tranquila": [tr("Pasas la noche en vela en la granja. No viene nadie: solo se oyen los grillos y algún mugido.")],
    "frases_guardia_gana": [tr("A media noche llegan los cuatreros. Les plantas cara{con} y salen corriendo hacia la furgoneta sin llevarse nada.")],
    "frases_guardia_captura": [tr("Coges a uno de ellos antes de que suba a la furgoneta. Lo llevas al cuartel y la cooperativa te da {euros} de recompensa.")],
    "frases_guardia_pierde": [tr("A media noche llegan los cuatreros, más de los que esperabas. Te dan una paliza y se llevan {animales}.")],
    "frases_denuncia": [tr("Pones la denuncia en el cuartel por el robo de {animales}. Te dicen que harán lo que puedan.")],
    "frases_recuperado": [tr("Buenas noticias del cuartel: han encontrado {animales} en una nave abandonada. Ya están de vuelta en tu granja.")],
    "frases_jabali": [tr("Esta noche han entrado jabalíes en tu parcela: se han comido y pisoteado buena parte de tu cosecha de {cultivo}.")],
    "frases_jabali_perro": [tr("Esta noche {perro} ha estado ladrando a unos jabalíes que querían entrar en tu parcela. Se han ido sin hacer daño.")],
    "frases_jabali_granja": [tr("Esta noche han entrado jabalíes en tu granja: han hozado y se han comido parte de {lista}.")],
    "frases_jabali_granja_perro": [tr("Esta noche {perro} ha estado ladrando a unos jabalíes que querían entrar en el huerto de tu granja. Se han ido sin hacer daño.")],
    "frases_cerca": [tr("Pones un pastor eléctrico alrededor de la parcela por {euros}. Los jabalíes se lo pensarán dos veces.")],
    "frases_robar_bien": [tr("Saltáis la cerca de una finca de la comarca{con} y os lleváis {animales}. Un tratante sin papeles te los paga a {euros}, en negro.")],
    "frases_robar_mal": [tr("Los guardas de la finca os pillan saltando la cerca. Te llevas unos buenos golpes y te denuncian en el cuartel.")],
    "frases_robar_visto": [tr("Alguien de la comarca te vio la otra noche cerca de la finca robada: lo ha contado en el cuartel.")],
}, cero=("rastro_pct", "robo_pct", "captura_pct", "recompensa", "recupera_pct", "jabali_pct", "jabali_granja_pct", "robo_visto_pct", "cerca_pct", "perro_jabali_pct"))

AZAR = random.Random()                 # sus tiradas no tocan el azar del resto del juego
GRADOS = ("normal", "pocos", "no")


@registrar
class CampoConflictos(Subsistema):
    nombre = "campo_conflictos"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    def grado(self):
        g = self.p.cfg["campo_conflictos"]
        return g if g in GRADOS else "normal"

    def si(self):
        return self.grado() != "no" and contenido.permite(self.p, "campo_conflictos")

    def st(self):
        return self.j.campo_conflictos

    def _factor(self):
        """Con «pocos», los cuatreros y los jabalíes vienen menos."""
        return AJ("pocos_pct") / 100.0 if self.grado() == "pocos" else 1.0

    def _stat(self, k, n=1):
        self.st().stats = dict(self.st().stats or {}, **{k: int((self.st().stats or {}).get(k, 0) or 0) + n})

    def _aviso(self, t, sonido=None):
        if sonido:
            self.p.son(sonido, vol=0.7)
        self.p.sis.movil.notificar(t)
        self.p.decir(t)

    def _con(self):
        """« con tu gente», si la tienes, para pegarlo a una frase que ya lo prevé."""
        return tr(" con tu gente") if L.gente(self.p) else ""

    # ------------------------------------------------------------------ los cuatreros
    def rastro_activo(self):
        r = int(self.st().rastro or 0)
        return r > 0 and int(self.p.dia) - r <= AJ.entero("rastro_dias")

    def _llevarse(self, azar):
        """Los cuatreros se llevan lo que más vale y les cabe en la furgoneta. Devuelve la frase de lo que se llevan."""
        g = self.p.sis.ganaderia
        hay = [sp for sp in G.ESPECIES if g.adultos(sp["id"])]
        if not hay:
            return ""
        sp = max(hay, key=lambda s: G.num(s, "precio"))
        n = min(g.adultos(sp["id"]), 1 + int(azar.random() * max(1, AJ.entero("bajas_max"))))
        g.bajas(sp["id"], n, "robo")
        self.st().robo = {"dia": int(self.p.dia), "especie": sp["id"], "n": n, "denunciado": False, "recupera": 0}
        self.st().rastro = 0
        self._stat("robos_sufridos")
        return G.cuantos(sp, n)

    def guardia(self, azar=AZAR):
        """Una noche en vela en la granja. Si los cuatreros rondan, lo normal es que vengan, y hay pelea."""
        if not self.p.sis.ganaderia.total_animales():
            return tr("No tienes ganado que guardar.")
        if int(self.st().guardia) == int(self.p.dia):
            return tr("Ya has hecho guardia esta noche.")
        self.st().guardia = int(self.p.dia)
        L.horas(self.p, AJ("guardia_horas"))
        if azar.random() * 100 >= (AJ("guardia_viene_pct") if self.rastro_activo() else 3):
            return AJ.frase("frases_guardia_tranquila", rng=azar)
        perros = self.p.sis.ganaderia.fuerza_perros()
        if L.gana(self.p, AJ("cuatreros_fuerza"), azar, extra=perros):
            self.st().rastro = 0
            self._stat("cuatreros_ahuyentados")
            self.p.son("disparo_escopeta" if L.arma_cargada(self.p) else "golpe", vol=0.7)
            t = quien_es(AJ.frase("frases_guardia_gana", rng=azar, con=self._con()))
            if azar.random() * 100 < AJ("captura_pct"):
                n = self.p.sis.ganaderia._ingresar(AJ.entero("recompensa"))
                self.p.cambiar_ciudadania(1)
                self.p.sis.campo_vida.prestigio(3)
                t += " " + AJ.frase("frases_guardia_captura", rng=azar, euros=euros(n))
            return t
        L.herir(self.p, azar.uniform(AJ("herida_min"), AJ("herida_max")))
        return AJ.frase("frases_guardia_pierde", rng=azar, animales=self._llevarse(azar) or tr("nada"))

    def denunciar(self, azar=AZAR):
        r = self.st().robo or {}
        sp = G.especie(r.get("especie"))
        if not r or r.get("denunciado") or sp is None:
            return tr("No tienes ningún robo que denunciar.")
        r = dict(r, denunciado=True)
        if azar.random() * 100 < AJ("recupera_pct"):
            r["recupera"] = int(self.p.dia) + azar.randint(AJ.entero("recupera_dias_min"), max(AJ.entero("recupera_dias_min"), AJ.entero("recupera_dias_max")))
        self.st().robo = r
        self.p.son("sello_documentos", cat="interfaz")
        return AJ.frase("frases_denuncia", rng=azar, animales=G.cuantos(sp, int(r.get("n", 1))))

    def puede_denunciar(self):
        r = self.st().robo or {}
        return bool(r) and not r.get("denunciado") and int(self.p.dia) - int(r.get("dia", 0)) <= AJ.entero("denuncia_dias")

    # ------------------------------------------------------------------ los jabalíes
    def danar_cultivo(self, pct):
        """Los jabalíes en la parcela: el daño pasa por las reglas comunes de lo que se siembra (cultivo.danar), y la parcela
        sigue su día como siempre (si se queda sin salud, se pierde)."""
        cultivo.danar(self.p.parcela(), pct)

    def _jabali_aqui(self, azar, pct, frase_perro):
        """¿Vienen esta noche? Si vienen y tu perro pastor los espanta, se dice y no hay daño. Devuelve si hacen daño."""
        if azar.random() * 100 >= pct:
            return False
        g = self.p.sis.ganaderia
        if g.perros_pastores() and azar.random() * 100 < AJ("perro_jabali_pct"):
            self._aviso(AJ.frase(frase_perro, rng=azar, perro=g.perro_pastor_txt()), "ladrido")
            return False
        return True

    def _jabalies(self, azar):
        """En verano y en otoño: a la parcela (el pastor eléctrico casi los quita) y al huerto y los frutales de la granja."""
        p = self.p
        if TM.estacion(p) not in ("verano", "otoño"):
            return
        if p.parcela_tiene() and p.parcela_cultivo() is not None:
            pct = AJ("jabali_pct") * self._factor() * (AJ("cerca_pct") / 100.0 if self.st().cerca else 1.0)
            if self._jabali_aqui(azar, pct, "frases_jabali_perro"):
                nombre = p.parcela_cultivo()["nombre"]
                self.danar_cultivo(AJ("jabali_dano"))
                self._stat("jabalies")
                self._aviso(AJ.frase("frases_jabali", rng=azar, cultivo=nombre), "jabali_grunido")
        if p.sis.huerto.al_aire() and self._jabali_aqui(azar, AJ("jabali_granja_pct") * self._factor(), "frases_jabali_granja_perro"):
            danado = p.sis.huerto.danar_monte(AJ("jabali_dano"))
            if danado:
                self._stat("jabalies")
                self._aviso(AJ.frase("frases_jabali_granja", rng=azar, lista=", ".join(danado)), "jabali_grunido")

    def poner_cerca(self):
        if self.st().cerca:
            return tr("Tu parcela ya tiene pastor eléctrico.")
        if not self.p.pagar(AJ.entero("cerca_precio")):
            return ""
        self.st().cerca = True
        self.p.son("pastor_electrico", vol=0.6)
        return AJ.frase("frases_cerca", euros=euros(AJ.entero("cerca_precio")))

    # ------------------------------------------------------------------ robar ganado tú
    def es_de_noche(self):
        h = (float(self.p.reloj) / 60.0) % 24
        return h >= 22 or h < 5

    def robar(self, azar=AZAR):
        p = self.p
        if not self.es_de_noche():
            return tr("Eso solo se hace de noche, entre las diez y las cinco.")
        if int(p.dia) - int((self.st().ultima or {}).get("robar", -999)) < AJ.entero("robo_cada"):
            return tr("Después del último robo la comarca está vigilada. Espera unos días.")
        self.st().ultima = dict(self.st().ultima or {}, robar=int(p.dia))
        L.horas(p, AJ("robo_horas"))
        if not L.gana(p, AJ("guardas_fuerza"), azar):
            L.herir(p, azar.uniform(AJ("herida_min"), AJ("herida_max")))
            p.delito(AJ.entero("robo_busqueda"), tr("robo de ganado"), denuncia=True)
            self._stat("robos_fallidos")
            return AJ.frase("frases_robar_mal", rng=azar)
        sp = azar.choice([s for s in G.ESPECIES if G.num(s, "ugm", 1.0) >= 0.1] or G.ESPECIES)
        n = azar.randint(AJ.entero("robo_cabezas_min"), max(AJ.entero("robo_cabezas_min"), AJ.entero("robo_cabezas_max")))
        pago = int(round(G.num(sp, "precio") * n * AJ("tratante_pct") / 100.0))
        p.j.dinero += pago
        p.hon_negro(pago)
        contenido.ingreso(p, "bajos_fondos", pago)
        p.son("tm_cencerro", vol=0.5)
        self._stat("robos")
        if azar.random() * 100 < AJ("robo_visto_pct"):
            self.st().ultima = dict(self.st().ultima, visto=int(p.dia) + 1)
        return AJ.frase("frases_robar_bien", rng=azar, con=self._con(), animales=G.cuantos(sp, n), euros=euros(pago))

    # ------------------------------------------------------------------ cada día
    def _al_dia(self, dia=None, azar=AZAR):
        if not self.si():
            return
        st, p, g = self.st(), self.p, self.p.sis.ganaderia
        if int((st.ultima or {}).get("visto", 0) or 0) == int(p.dia):
            p.delito(AJ.entero("robo_busqueda"), tr("robo de ganado"), denuncia=True)
            self._aviso(AJ.frase("frases_robar_visto", rng=azar))
        r = st.robo or {}
        if r.get("recupera") and int(r["recupera"]) <= int(p.dia):
            sp = G.especie(r.get("especie"))
            if sp is not None and g.activa():
                g._entrada(sp["id"])["adultos"] += int(r.get("n", 1))
                self._aviso(AJ.frase("frases_recuperado", rng=azar, animales=G.cuantos(sp, int(r.get("n", 1)))))
            st.robo = dict(r, recupera=0)
        self._jabalies(azar)
        if not g.activa() or g.ugm() < AJ("rastro_ugm"):
            return
        if self.rastro_activo():
            if int(st.guardia) >= int(p.dia) - 1 or azar.random() * 100 >= AJ("robo_pct"):
                return
            if self.p.sis.ganaderia.perros_pastores() and (PG.repele(p, "granja", "granja") or azar.random() * 100 < 20 * g.fuerza_perros()):
                st.rastro = 0
                self._aviso(AJ.frase("frases_robo_perros", rng=azar, perro=g.perro_pastor_txt()), "ladrido")
                return
            animales = self._llevarse(azar)
            if animales:
                self._aviso(AJ.frase("frases_robo", rng=azar, animales=animales), "alarma_robo")
        elif azar.random() * 100 < AJ("rastro_pct") * self._factor():
            st.rastro = int(p.dia)
            self._aviso(AJ.frase("frases_rastro", rng=azar))

    # ------------------------------------------------------------------ los menús
    def opciones_granja(self, Opcion_, refrescar=lambda: None):
        """En el menú de tu granja: hacer guardia y, de noche, robar ganado en otra finca."""
        if not self.si():
            return []

        def hacer(fn):
            def f():
                t = fn()
                if t:
                    self.p.app.decir(t, True)
                refrescar()
            return f
        out = []
        if self.p.sis.ganaderia.total_animales():
            out.append(Opcion(lambda: tr("Hacer guardia esta noche en la granja. Se ha visto rondar a los cuatreros") if self.rastro_activo()
                              else tr("Hacer guardia esta noche en la granja"), hacer(self.guardia),
                              ayuda=tr("Unas horas en vela. Si vienen los cuatreros, les plantas cara con lo que tengas: tu arma, tu gente de la banda y tu perro "
                                       "pastor. Si ganas, huyen, y a veces coges a uno y hay recompensa; si pierdes, te hieren y se llevan ganado.")))
        if self.es_de_noche():
            out.append(Opcion(tr("Robar ganado en una finca de la comarca"), hacer(self.robar),
                              ayuda=tr("De noche, con tu gente si la tienes. Lo pagan en negro, por debajo de lo que vale. Los guardas pegan, si te pillan te "
                                       "denuncian, y aunque salga bien alguien puede haberte visto.")))
        return out

    def opciones_lugar(self, l):
        """En el cuartel o la comisaría: denunciar el robo de tu ganado."""
        if not self.si() or l is None or getattr(l, "tipo", "") != "comisaria" or not self.puede_denunciar():
            return []
        return [Opcion(tr("Denunciar el robo de tu ganado"), lambda: self.p.app.decir(self.denunciar() or "", True),
                       ayuda=tr("En los días después del robo. A veces la policía encuentra los animales y te los devuelve."))]

    def opciones_parcela(self, refrescar):
        """En el menú de tu parcela: el pastor eléctrico contra los jabalíes."""
        if not self.si() or self.st().cerca:
            return []

        def f():
            t = self.poner_cerca()
            if t:
                self.p.app.decir(t, True)
            refrescar()
        return [Opcion(tr("Poner un pastor eléctrico contra los jabalíes: {euros}").format(euros=euros(AJ.entero("cerca_precio"))), f,
                       ayuda=tr("En verano y en otoño los jabalíes bajan a por tu cultivo. Con el pastor eléctrico casi nunca entran. Se pone una vez."))]

    def opciones_campo(self, Opcion_):
        """En el móvil, El campo: el aviso de los cuatreros y el robo que puedes denunciar."""
        if not self.si():
            return []
        out = []
        if self.rastro_activo():
            out.append(Opcion_(tr("Aviso: rondan cuatreros por tu granja"), lambda: self.p.app.decir(AJ.frase("frases_rastro"), True),
                               ayuda=tr("Estas noches pueden venir. La guardia se hace en tu granja, desde la cooperativa de Villaseca.")))
        if self.puede_denunciar():
            out.append(Opcion_(tr("Te han robado ganado"), lambda: self.p.app.decir(tr("El robo se denuncia en el cuartel o en una comisaría, en los días después del robo."), True),
                               ayuda=tr("Ve al cuartel o a una comisaría para denunciarlo.")))
        return out


def opciones(lista_p):
    return [lista_p("campo_conflictos", tr("Lo malo del campo: cuatreros, jabalíes y robo de ganado"),
                    {"normal": tr("normal"), "pocos": tr("pocos"), "no": tr("no")},
                    tr("Con normal, que es lo de serie, cuando tienes ganado los cuatreros rondan tu granja de vez en cuando: te avisan, y si esa noche haces guardia "
                       "hay pelea; si no, tu perro pastor puede pararlos, y si no, se llevan animales, que puedes denunciar en el cuartel. En verano y en otoño los "
                       "jabalíes estropean tu parcela si no tiene pastor eléctrico, y alguna vez el huerto y la fruta madura de la granja. Y de noche, en el menú de la granja, puedes robar ganado tú, con su riesgo y su "
                       "dinero negro. Con pocos, los cuatreros y los jabalíes vienen menos. Con no, nada de esto. En un servidor en línea, con los delitos encendidos."),
                    depende="ganaderia")]
