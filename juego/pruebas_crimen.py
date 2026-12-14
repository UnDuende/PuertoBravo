"""Las pruebas del crimen y la policía que investiga (1.8.3). Opción «Pruebas del crimen» (Opciones, La calle: gente,
policía y bandas): no (como antes), solo los golpes grandes, o todo.

Cada delito grave (un atraco, un golpe, unos disparos, un homicidio...; lo dice la ficha de cada suceso en los datos)
deja pruebas: tus huellas si no llevas guantes (se compran en la ferretería), los casquillos si has disparado, la
grabación de la cámara si pasa en un local con cámara (lo dice el lugar o su tipo) y el vehículo que llevabas. Al rato
la policía las encuentra, y si oyes su radio (con el escáner o en un coche patrulla) lo cuenta. Antes de eso puedes
limpiar: recoger los casquillos (Intro sobre ellos, o desde el móvil), quemar el coche (desde el móvil, a su lado: se
oye la gasolina y las llamas, y luego explota) o sobornar al dueño del local para que borre la grabación (desde el
móvil, cerca del local). Lo que encuentra la policía va a tu causa si te detienen (justicia.py): en el juicio cada
prueba pesa como un testigo, y sin pruebas ni testigos el juicio sale mucho mejor. Sin el juicio y la cárcel, lo que
encuentra la policía sube la vigilancia de fondo (vigilancia.py). En un servidor en línea no hay pruebas.

Los números, las frases y los tipos de local con cámara están en data/datos/crimen_memoria.json (sección
pruebas_crimen); qué pruebas deja cada suceso, en la sección sucesos_crimen. Un lugar puede decir si tiene cámara
(campo «camara» del lugar).
"""
from .i18n import tr
import math
import random

from .ajustes import Ajustes
from .crimen_memoria import activo_aqui, may

AJ = Ajustes("pruebas_crimen", {
    "hallar_min": 20, "hallar_max": 90, "caduca_dias": 12, "casquillos_segundos": 90, "casquillos_metros": 40, "camara_metros": 25,
    "coche_segundos": 180, "guantes_desgaste": 20, "soborno_camara": 300, "soborno_ok": 75, "soborno_puntos": 1.5, "soborno_metros": 30,
    "quemar_segundos": 12, "quemar_metros": 6, "peso_absolucion": 11, "sin_nada_absolucion": 20, "sin_nada_pena": 75,
    "vigilancia_hallada": 6, "maximo": 20,
}, {
    "tipos_camara": ["tienda", "banco", "armeria", "farmacia", "joyeria", "casino", "loteria", "empenos", "hotel", "concesionario", "gasolinera"],
    "nombre_huellas": [tr("tus huellas en {donde}")], "nombre_casquillos": [tr("los casquillos de tus balas en {donde}")],
    "nombre_camara": [tr("la grabación de la cámara de {donde}")], "nombre_coche": [tr("el vehículo que llevabas, {vehiculo}")],
    "frases_dejas": [tr("Pruebas que quedan: {lista}. Lo que puedas limpiar, en el móvil: La calle y la policía.")],
    "frases_guantes": [tr("Con los guantes puestos no dejas huellas.")],
    "frases_guantes_rotos": [tr("Los guantes se han roto: tíralos y compra otros en la ferretería.")],
    "radio_huellas": [tr("Radio: la científica tiene una huella parcial en {donde}. La pasan por la base de datos.")],
    "radio_casquillos": [tr("Radio: recogemos casquillos en {donde}. Que balística mire de qué arma son.")],
    "radio_camara": [tr("Radio: el dueño de {donde} nos ha dado la grabación de la cámara. Se le ve la cara.")],
    "radio_coche": [tr("Radio: encontrado el vehículo usado, {vehiculo}. Lo llevamos al depósito para examinarlo.")],
    "causa_huellas": [tr("Una huella tuya en {donde}, del día {dia}.")], "causa_casquillos": [tr("Los casquillos recogidos en {donde}, que encajan con tu arma.")],
    "causa_camara": [tr("La grabación de la cámara de {donde}, donde se te ve la cara.")], "causa_coche": [tr("{vehiculo}, el vehículo que usaste, con tus restos dentro.")],
    "frases_recoges": [tr("Te agachas y recoges los casquillos uno a uno. Ya no quedan en {donde}.")],
    "frases_quemar": [tr("Rocías {vehiculo} con gasolina y le prendes fuego. ¡Aléjate, que va a explotar!")],
    "frases_soborno_ok": [tr("El dueño de {donde} coge el sobre y borra la grabación delante de ti.")],
    "frases_soborno_no": [tr("El dueño de {donde} se niega en redondo y coge el teléfono: va a llamar a la policía.")],
}, cero=("guantes_desgaste", "soborno_puntos", "peso_absolucion", "sin_nada_absolucion", "vigilancia_hallada", "hallar_min"))


def nivel(p):
    n = p.cfg["pruebas_crimen"]
    return "no" if not activo_aqui(p) or n not in ("grandes", "todo") else n


class PruebasCrimen:
    """Mixin de Partida."""

    def pc_lista(self, sin_hallar=False):
        return [x for x in self.cm()["pruebas"] if isinstance(x, dict) and not x.get("limpia") and (not sin_hallar or not x.get("hallada"))]

    def pc_nombre(self, x):
        return AJ.frase("nombre_" + x["tipo"], donde=x.get("donde", ""), vehiculo=x.get("vehiculo", ""))

    # ------------------------------------------------------------------ las pruebas que dejas
    def pc_dejar(self, s, x, y, lugar=None):
        n = nivel(self)
        if n == "no" or not s["pruebas"] or (n == "grandes" and not s["grande"]):
            return []
        nuevas = []
        donde = self.cm_donde(x, y, lugar)
        guantes = ""
        if "huellas" in s["pruebas"]:
            if self.j.objetos.get("guantes", 0) > 0:
                guantes = AJ.frase("frases_guantes")
                if AJ("guantes_desgaste") and random.random() * 100 < AJ("guantes_desgaste"):
                    self.j.objetos["guantes"] -= 1
                    if self.j.objetos["guantes"] <= 0:
                        self.j.objetos.pop("guantes", None)
                    self.decir(AJ.frase("frases_guantes_rotos"))
            elif not self._pc_ya("huellas", donde=donde):
                nuevas.append(self._pc_nueva("huellas", donde, x, y))
        tiro = getattr(self, "_pc_tiro", None)
        if "casquillos" in s["pruebas"] and tiro and self.t - tiro[0] <= AJ("casquillos_segundos") and math.hypot(tiro[1] - x, tiro[2] - y) <= AJ("casquillos_metros"):
            if not self._pc_ya("casquillos", donde=donde):
                pr = self._pc_nueva("casquillos", donde, tiro[1], tiro[2])
                self._pc_objeto(pr)
                nuevas.append(pr)
        if "camara" in s["pruebas"]:
            l = lugar if lugar is not None and self.pc_tiene_camara(lugar) else self._pc_camara_cerca(x, y)
            if l is not None and not self._pc_ya("camara", lugar=l.id):
                pr = self._pc_nueva("camara", l.nombre, l.x, l.y)
                pr["lugar"] = l.id
                nuevas.append(pr)
        if "coche" in s["pruebas"]:
            v = self.j.veh
            ultimo = getattr(self, "_pc_coche", None)
            if v is None and ultimo and self.t - ultimo[1] <= AJ("coche_segundos"):
                v = ultimo[0]
            if v is not None and not v.muerto and v in self.vehiculos and not getattr(v, "pc_id", None):
                pr = self._pc_nueva("coche", donde, v.x, v.y)
                pr["vehiculo"] = v.nombre
                v.pc_id = pr["id"]
                nuevas.append(pr)
        if nuevas:
            lista = self.cm()["pruebas"]
            lista += nuevas
            del lista[:-AJ.entero("maximo")]
            nombres = [self.pc_nombre(pr) for pr in nuevas]
            self.decir((guantes + " " if guantes else "") + AJ.frase("frases_dejas", lista=", ".join(nombres[:-1]) + (tr(" y ") if len(nombres) > 1 else "") + nombres[-1]))
        elif guantes:
            self.decir(guantes)
        return nuevas

    def _pc_ya(self, tipo, donde=None, lugar=None):
        return any(x["tipo"] == tipo and not x.get("hallada") and x.get("dia") == self.dia and (lugar is None or x.get("lugar") == lugar)
                   and (donde is None or x.get("donde") == donde) for x in self.pc_lista())

    def _pc_nueva(self, tipo, donde, x, y):
        hallar = self.cm_ahora() + random.uniform(*sorted((AJ("hallar_min"), AJ("hallar_max"))))
        return {"id": self.cm_id(), "tipo": tipo, "donde": donde, "x": round(x, 1), "y": round(y, 1), "mapa": self.mundo.id, "dia": self.dia,
                "hallar": round(hallar, 1), "hallada": False}

    def pc_tiene_camara(self, l):
        d = getattr(l, "d", {}) or {}
        if d.get("camara") in (True, "si"):                      # lo dice el lugar: «si» o «no»; si no lo dice, su tipo
            return True
        if d.get("camara") in (False, "no"):
            return False
        return l.tipo in AJ.lista("tipos_camara")

    def _pc_camara_cerca(self, x, y):
        cand = [l for l in self.mundo.lugares.values() if self.pc_tiene_camara(l) and math.hypot(l.x - x, l.y - y) <= AJ("camara_metros")]
        return min(cand, key=lambda l: math.hypot(l.x - x, l.y - y)) if cand else None

    def _pc_objeto(self, pr):
        from .entidades import Objeto
        o = Objeto("casquillos", tr("Casquillos de tus balas, en el suelo"), pr["x"], pr["y"])
        o.no_auto = True
        o.pc_id = pr["id"]
        self.objetos.append(o)
        return o

    # ------------------------------------------------------------------ la policía las encuentra
    def pc_revisar(self):
        if nivel(self) == "no":
            return
        ahora = self.cm_ahora()
        for pr in self.pc_lista(sin_hallar=True):
            if ahora < float(pr.get("hallar", 0)):
                continue
            pr["hallada"] = True
            if pr["tipo"] == "casquillos":
                for o in [o for o in self.objetos if getattr(o, "pc_id", None) == pr["id"]]:
                    if o.canal:
                        o.canal.parar()
                    self.objetos.remove(o)
            if self.cfg["radio_policia"] and self.pol_radio_oye():
                self.son("emisora", cat="interfaz", vol=0.7)
                self.decir(AJ.frase("radio_" + pr["tipo"], donde=pr.get("donde", ""), vehiculo=pr.get("vehiculo", "")), canal="policia")
            from . import justicia
            if not justicia.activo(self) and AJ("vigilancia_hallada"):
                self.vg_subir(AJ("vigilancia_hallada"))

    def dia_pruebas(self):
        dias = AJ.entero("caduca_dias")
        d = self.cm()
        d["pruebas"] = [x for x in d["pruebas"] if isinstance(x, dict) and not x.get("limpia") and int(x.get("dia", 0)) >= self.dia - dias]

    # ------------------------------------------------------------------ limpiar
    def pc_recoger(self, o):
        """Intro sobre los casquillos: los recoges y esa prueba desaparece."""
        if o in self.objetos:
            if o.canal:
                o.canal.parar()
            self.objetos.remove(o)
        pr = next((x for x in self.pc_lista() if x["id"] == getattr(o, "pc_id", None)), None)
        self.son("casquillos", xy=(o.x, o.y), ref=2, maxd=20)
        if pr is not None:
            pr["limpia"] = True
            self.decir(AJ.frase("frases_recoges", donde=pr.get("donde", "")), True)

    def pc_casquillos_cerca(self, pr):
        return next((o for o in self.objetos if getattr(o, "pc_id", None) == pr["id"] and o.dist(*self.pos()) <= 3.5), None)

    def pc_coche(self, pr):
        return next((v for v in self.vehiculos if getattr(v, "pc_id", None) == pr["id"] and not v.muerto), None)

    def pc_motivo_quemar(self, pr):
        v = self.pc_coche(pr)
        if pr.get("hallada"):
            return tr("la policía ya se lo ha llevado")
        if v is None or self.mundo.id != pr.get("mapa"):
            return tr("no está por aquí")
        if v is self.j.veh:
            return tr("bájate antes")
        if v.dist(*self.pos()) > AJ("quemar_metros"):
            return tr("acércate a él")
        if v.ardiendo >= 0:
            return tr("ya está ardiendo")
        return ""

    def pc_quemar(self, pr):
        motivo = self.pc_motivo_quemar(pr)
        if motivo:
            self.app.son("error")
            self.decir(may(motivo) + ".", True)
            return False
        v = self.pc_coche(pr)
        self.son("coche_quemar", xy=(v.x, v.y), ref=6, maxd=80)
        v.salud = 0
        v.ardiendo = AJ("quemar_segundos")
        v.fuego = self.son("fuego", bucle=True, xy=(v.x, v.y), ref=8, maxd=90)
        pr["limpia"] = True
        self.j.stats["coches_quemados"] = self.j.stats.get("coches_quemados", 0) + 1
        self.decir(AJ.frase("frases_quemar", vehiculo=v.nombre), True)
        return True

    def pc_motivo_soborno(self, pr):
        if pr.get("hallada"):
            return tr("la policía ya tiene la grabación")
        l = self.lugares.get(pr.get("lugar"))
        if l is None or l.mapa != self.mundo.id or math.hypot(l.x - self.pos()[0], l.y - self.pos()[1]) > AJ("soborno_metros"):
            return tr("tienes que ir allí")
        return ""

    def pc_sobornar(self, pr):
        motivo = self.pc_motivo_soborno(pr)
        if motivo:
            self.app.son("error")
            self.decir(may(motivo) + ".", True)
            return False
        precio = AJ.entero("soborno_camara")
        if not self.pagar(precio):
            return False
        if random.random() * 100 < AJ("soborno_ok"):
            pr["limpia"] = True
            self.son("trato", cat="interfaz", vol=0.6)
            self.decir(AJ.frase("frases_soborno_ok", donde=pr.get("donde", "")), True)
            return True
        self.decir(AJ.frase("frases_soborno_no", donde=pr.get("donde", "")), True)
        pr["hallar"] = self.cm_ahora()                          # la policía la tiene enseguida
        if AJ("soborno_puntos"):
            self.delito(AJ("soborno_puntos"), tr("intento de soborno a un comerciante"), siempre=True)
        return False

    # ------------------------------------------------------------------ en el juicio (justicia.py)
    def pc_para_causa(self):
        """Las pruebas que tiene la policía, como frases para la causa. Al llevarlas al juzgado, salen de la lista."""
        if nivel(self) == "no":
            return []
        out = []
        for pr in [x for x in self.pc_lista() if x.get("hallada")]:
            out.append(AJ.frase("causa_" + pr["tipo"], donde=pr.get("donde", ""), vehiculo=may(pr.get("vehiculo", "")), dia=pr.get("dia", self.dia)))
            pr["limpia"] = True
        return out

    def pc_absolucion(self, c, firmes):
        """Lo que suman o restan las pruebas del crimen a la absolución: cada una pesa como un testigo, y sin pruebas ni
        testigos el juicio sale mejor."""
        if nivel(self) == "no" or "indicios" not in c:
            return 0.0
        n = int(c.get("indicios", 0))
        if n == 0 and firmes == 0:
            return AJ("sin_nada_absolucion")
        return -n * AJ("peso_absolucion")

    def pc_factor_pena(self, c):
        if nivel(self) == "no" or "indicios" not in c:
            return 1.0
        firmes = sum(1 for t in c.get("testigos", []) if t.get("estado") == "firme")
        return AJ("sin_nada_pena") / 100.0 if int(c.get("indicios", 0)) == 0 and firmes == 0 else 1.0
