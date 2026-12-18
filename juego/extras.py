"""Actividades libres: pesca, atracos a peatones, guardaespaldas, sirenas y lotería."""
from .i18n import tr
from . import botin_companeros
import math
import random

from . import mundo as M
from . import banco_intereses
from .entidades import Persona

# Las aguas donde se pesca (issue 41). Un punto de pesca dice la suya en «agua»; un pez, en «aguas», dónde vive, y en
# «mapas», si solo vive en unas localidades. Un pez sin ellas pica en cualquier sitio, como antes de la 1.7.6.
# «mapas_excluidas» quita un pez de localidades concretas, y una localidad con «peces_solo_locales» no deja que se cuelen
# los peces globales: solo pican los que tienen esa localidad en «mapas».
AGUAS = (("mar", tr("Mar")), ("rio", tr("Río")), ("lago", tr("Lago o laguna")))


def agua_de(lugar, mundo):
    """Qué agua es la de un punto de pesca o un embarcadero: la que diga su campo «agua»; sin él, el mar en el mapa del mar,
    el río si suena a río, y si no, el mar, que es lo que había antes."""
    a = lugar.get("agua") if lugar is not None else None
    if a in dict(AGUAS):
        return a
    if mundo.tipo == "mar":
        return "mar"
    return "rio" if lugar is not None and lugar.get("sonido") == "lugar_rio" else "mar"


def peces_de(peces, agua, mapa, solo_locales=False):
    """Los peces que pican en esa agua y en esa localidad. Si ninguno, todos, para que siempre pique algo.
    Con solo_locales, solo valen los peces que tienen la localidad en «mapas»; si no hay ninguno de esas aguas,
    vale cualquiera de la localidad, y si tampoco, ninguno (no se cuelan los peces globales)."""
    def excluido(p):
        return mapa in (p.get("mapas_excluidas") or [])

    def vale(p):
        if excluido(p):
            return False
        aguas, mapas = p.get("aguas") or [], p.get("mapas") or []
        if solo_locales and not mapas:
            return False
        return (not aguas or agua in aguas) and (not mapas or mapa in mapas)

    out = [p for p in peces if vale(p)]
    if out:
        return out
    if solo_locales:
        return [p for p in peces if not excluido(p) and mapa in (p.get("mapas") or [])]
    return [p for p in peces if not excluido(p)] or list(peces)


class Extras:
    # ------------------------------------------------------------------ pesca
    def empezar_pesca(self, desde_muelle=False, agua=None):
        """Lanza el anzuelo. «agua»: mar, río o lago (AGUAS), que decide qué peces pican; sin ella, el mar."""
        j = self.j
        if self.pesca:
            self.pesca = None
            self.son("carrete", vol=0.5)
            self.decir(tr("Recoges el sedal."), True)
            return
        if j.veh and abs(j.veh.vel) > 1.5:
            self.decir(tr("Detén el barco para pescar."), True)
            return
        self.pesca = {"fase": "espera", "t": random.uniform(3, 10) * (1 - 0.05 * self.nivel("pesca")) * (1 - self.sis.habilidades.extra("picada")), "muelle": desde_muelle, "agua": agua or "mar", "mapa": self.mundo.id, "x": self.pos()[0], "y": self.pos()[1]}
        self.pesca["t"] *= self.limpieza_espera(self.pesca["agua"], self.pesca["x"], self.pesca["y"])      # en agua limpia pican antes (limpieza.py)
        self.pesca["t"] *= self.ast_pesca_espera()               # con el sonar de tu barco, antes aún (astillero.py)
        self.pesca["t"] *= self.cl_pesca()                       # con levante o temporal, tardan más en picar (clima.py)
        self.son("pesca_lanzar", vol=0.7)
        self.decir(tr("Lanzas el anzuelo. Cuando oigas que pican, pulsa Espacio enseguida. No te muevas."), True)
        self.sis.pesca_mas.al_lanzar()                           # cómo está la marea (pesca_mas.py)

    def actualizar_pesca(self, dt):
        ps = self.pesca
        x, y = self.pos()
        if math.hypot(x - ps["x"], y - ps["y"]) > 4:
            self.pesca = None
            self.decir(tr("Al moverte pierdes el sedal."))
            return
        ps["t"] -= dt
        if ps["t"] > 0:
            return
        if ps["fase"] == "espera":
            ps["fase"] = "pica"
            ps["t"] = 1.3
            self.son("pez_pica", vol=0.9, cat="interfaz")
            self.app.vibrar(0.3, 1.0, 500)
        else:
            self.pesca = None
            self.son("salpicadura", vol=0.5)
            self.decir(tr("Se te ha escapado. Pulsa P para lanzar otra vez."))

    def tirar_pesca(self):
        ps = self.pesca
        if ps["fase"] != "pica":
            self.pesca = None
            self.son("carrete", vol=0.5)
            self.decir(tr("Has tirado antes de tiempo y espantas a los peces."), True)
            return
        self.pesca = None
        peces = peces_de(self.datos.get("peces") or [{"nombre": tr("Sardina"), "valor": 5, "peso": 10}], ps.get("agua", "mar"),
                         ps.get("mapa"), solo_locales=bool(getattr(self.mundo, "peces_solo_locales", False)))
        if not peces:
            peces = [{"nombre": tr("Sardina"), "valor": 5, "peso": 10}]
        if ps["muelle"]:
            peces = [p for p in peces if p.get("valor", 0) <= 40] or peces
        pez = random.choices(peces, weights=self.sis.pesca_mas.pesos(peces, self.ast_pesos_peces(peces, self.limpieza_pesos(peces, ps))))[0]      # la marea (pesca_mas.py)      # y con el sonar, mejores      # con el agua limpia, menos basura y más peces buenos (limpieza.py)
        self.son("carrete", vol=0.6)
        self.son("salpicadura", vol=0.6)
        if self.limpieza_pescada(pez, ps):                       # una bota vieja o un neumático: a la bolsa de basura
            return
        if pez.get("valor", 0) <= 0:
            self.decir(tr('Sacas {nombre}. No vale nada.').format(nombre=(pez['nombre'])), True)
            return
        self.j.pescado.append({"nombre": pez["nombre"], "valor": int(pez["valor"] * random.uniform(0.8, 1.3) * (1 + 0.05 * self.nivel("pesca") + self.sis.habilidades.extra("valor_pez")) * self.ast_valor_pez())})
        self.sis.pesca_mas.al_pescar(self.j.pescado[-1])         # las vedas (pesca_mas.py, issue 144)
        self.ganar_xp("pesca", 25)
        self.j.stats["peces"] = self.j.stats.get("peces", 0) + 1
        self.decir(tr('¡Has pescado {nombre}! Llevas {len} capturas. Véndelas en una pescadería o en la lonja.').format(nombre=(pez['nombre']), len=(len(self.j.pescado))), True)

    # ------------------------------------------------------ atracar peatones
    def atracar_peaton(self):
        j = self.j
        if j.veh:
            return
        if self.sis.desarme.intentar():                          # con los puños, quitarle el arma a quien te ataca (desarme.py, foro 976)
            return
        if self.sv_atracar_cerca():                              # en un servidor: el que tienes al lado es otro jugador
            return
        cerca = self.truco_atracables(4.5)                       # con el truco, a quien elijas (trucos.py)
        if cerca is None:
            cerca = [p for p in self.personas if p.tipo == "civil" and not p.muerto and p.dist(j.x, j.y) < 4.5]
        if self.modo_adulto() and self.arma()["id"] == "punos" and self.carga() > 0:
            self.ofrecer_mercancia()
            return
        if not cerca:
            self.decir(tr("No hay ningún peatón a tu lado."), True)
            return
        if self.arma()["id"] == "punos":
            self.decir(tr("Para atracar a alguien tienes que empuñar un arma."), True)
            return
        if self.arma().get("tipo") == "defensa":                 # el gas pimienta es para defenderse (defensa.py)
            self.decir(tr("El espray de defensa es para defenderte, no para atracar a nadie."), True)
            return
        p = min(cerca, key=lambda p: p.dist(j.x, j.y))
        if getattr(p, "atracado", False):
            self.decir(tr("A ese ya le has quitado todo."), True)
            return
        p.atracado = True
        self.sv_peaton_atracado(p)
        p.provocado = True                                       # has empezado tú: si se revuelve, lo suyo no es una agresión
        self.asustar(p, 14, grito=1.0, callar=True)
        if random.random() < 0.12:
            p.hostil = True
            p.estado = "ataca"
            p.arma = "navaja"
            p.tipo = "enemigo"
            p.nombre = tr("Peatón armado")
            self.decir(tr("¡Este no se deja! Saca una navaja."), True)
            return
        botin = random.randint(5, 70)
        self.hon_negro(botin)
        self.dar_dinero(botin)
        self.decir(tr('El peatón te da la cartera: {botin} euros, y sale corriendo.').format(botin=(botin)), True)
        self.moc_botin("atraco")                                 # a veces, algo más: un móvil, un reloj... (mochila.py)
        self.cm_suceso("atraco_calle", p.x, p.y)                 # pruebas, rumores, grupos y vigilancia (crimen_memoria.py)
        self.delito(2, "atraco", siempre=random.random() < 0.3)

    # ---------------------------------------------------------- guardaespaldas
    def crear_aliado(self):
        x, y = self.pos()
        px, py = self.mundo.punto_libre(x + random.uniform(-2, 2), y + random.uniform(-2, 2))
        a = Persona("aliado", px, py, tr("Guardaespaldas"))
        a.salud = 140.0
        a.arma = "pistola"
        a.estado = "sigue"
        self.personas.append(a)
        return a

    def actualizar_aliado(self, a, dt):
        j = self.j
        px, py = self.pos()
        if self.sis.heridos.paso(a, dt):        # en el suelo, noqueado: ni anda ni dispara (banda_heridos.py, foro 1047)
            return
        puesto = getattr(a, "puesto", None) or getattr(a, "espera", None)
        if puesto is not None:          # en un golpe preparado, o le has dicho que espere (foro_183c.py): está en su sitio, no contigo
            if a.dist(*puesto) > 1.5:
                self._andar_hacia(a, puesto[0], puesto[1], 5.6, dt)
        elif j.veh:
            a.x, a.y = px, py           # va de copiloto
        else:
            d = a.dist(px, py)
            if d > 60:
                a.x, a.y = self.mundo.punto_libre(px - 2, py - 2)
            else:
                if not botin_companeros.paso_aliado(self, a, dt) and d > 3.5:
                    self._andar_hacia(a, px, py, 5.6 if d > 10 else 3.0, dt)
                    a.t_paso -= dt
                    if a.t_paso <= 0:
                        a.t_paso = 0.4
                        self.son("paso_npc", xy=(a.x, a.y), ref=3, maxd=25, vol=0.6, tono=0.8)
        a.t_disparo -= dt
        if a.t_disparo > 0:
            return
        # Las órdenes que les das en el vehículo (Mayúsculas J) y, con la policía, lo que diga Opciones: antes disparaban a
        # cualquier agente que te buscara y la búsqueda te caía entera sin saber por qué (issue 78).
        from . import foro_183c as F
        if F.no_disparan(self):
            a.t_disparo = 0.5
            return
        radio, acierto = F.radio_y_acierto(self)
        enemigos = [p for p in self.personas if F.vale_como_blanco(self, a, p, radio)]
        if not enemigos:
            a.t_disparo = 0.4
            return
        e = min(enemigos, key=lambda p: p.dist(a.x, a.y))
        dano, sonido, a.t_disparo = self.sis.arsenal.ataque(a, e, dt)      # con su arma del armero, si tiene una (arsenal_banda.py, 1.8.5)
        if sonido is None or not dano:
            if sonido:
                self.son(sonido, xy=(a.x, a.y), ref=4, maxd=40, vol=0.6)
            return
        self.son(sonido, xy=(a.x, a.y), ref=10, maxd=150, vol=0.7)
        factor = F.aliado_a_policia(self, a, e) if e.tipo == "policia" else None
        if random.random() < acierto:
            self._dano_aliado = factor
            try:
                self.danar_persona(e, dano)
            finally:
                self._dano_aliado = None

    # ------------------------------------------------------------------ sirena
    def alternar_sirena(self):
        if self.sirena_propia:
            self.sirena_propia.parar()
            self.sirena_propia = None
            self.decir(tr("Sirena apagada."), True)
        else:
            self.sirena_propia = self.son(self.j.veh.modelo.get("sirena") or "sirena", bucle=True, vol=0.35)
            self.decir(tr("Sirena encendida.") if self.j.veh.modelo.get("sirena") else tr("Luz y sirena en el techo, encendidas."), True)

    def cobrar_banco(self):
        j = self.j
        if j.banco > 0:
            interes = banco_intereses.interes(self, j.banco, j.ciudadania)      # por tramos y con tope (banco_intereses.py, 1.8.5)
            if interes:
                j.banco += interes
                banco_intereses.cobrados(self, interes)          # se dice en el parte de la noche y lo recuerda el banco
