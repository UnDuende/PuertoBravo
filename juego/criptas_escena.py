"""La bajada a las criptas, como una escena de oído (criptas.py): sala por sala, con sus trampas, sus nichos y su atajo.

Se empieza en la primera sala de la cripta, o en la de un atajo que ya conozcas. En cada una puede haber una trampa, que
se oye antes de saltar (por qué lado cruje la viga, qué losa suena firme) y se evita de oído; luego el nicho, donde puede
ceder el techo o salir una pieza; y después se elige: seguir más adentro, salir por el atajo si la sala lo tiene, o subir.
Subir se puede siempre: con la última opción de cada menú, o con Escape. Cuanto más adentro, más hay y más se arriesga: si
cede el techo, se pierde lo hallado hoy.

`c` es el subsistema (p.sis.criptas): de ahí salen los números (c.aj), las salas, las trampas, el riesgo y la compañía.
"""
from .ciudad_viva import Escena
from .i18n import tr
from .mochila import CATALOGO


def lado_txt(lado):
    return {-1: tr("la izquierda"), 0: tr("el centro"), 1: tr("la derecha")}[lado]


def con_y(nombres):
    """Una lista dicha: «a», «a y b», «a, b y c»."""
    nombres = list(nombres)
    if len(nombres) <= 1:
        return "".join(nombres)
    return tr("{a} y {b}").format(a=", ".join(nombres[:-1]), b=nombres[-1])


def mayuscula(t):
    return t[:1].upper() + t[1:]


class Bajada(Escena):
    """La escena entera. Al acabar, o al salir antes, llama una sola vez a c.al_subir(self)."""

    def __init__(self, c, sitio, abierto, azar, por_atajo=None):
        super().__init__(c.p, mayuscula(sitio["nombre"]), al_acabar=self._subir, al_salir=self._subir)
        self.c, self.aj, self.sitio, self.abierto, self.azar = c, c.aj, sitio, abierto, azar
        self.seg = self.aj("seg_paso")
        self.legal = c.permiso()
        self.compania, self.nombre_compania = c.quien_baja()
        self.salas = c.salas(sitio)
        self.sala = next((s for s in self.salas if s["id"] == por_atajo), self.salas[0])
        self.despacio = False
        self.derrumbe = False
        self.halladas = []                       # lo que sacas hoy, tal cual está en la mochila o irá al taller del museo
        self.vistas = 0                          # las salas en las que has entrado
        self.salida_atajo = False
        self.subido = False
        self.paso(0.5, tr("la bajada"), self._bajada)
        self.paso(self.seg, tr("a oscuras"), self._oscuridad)
        self.paso(self.seg, tr("el techo"), self._como)

    # ------------------------------------------------------------------ utilidades
    def luego(self, parte, fn, seg=None):
        """El momento siguiente, decidido sobre la marcha: espera a que se acabe de leer lo que se ha dicho."""
        seg = self.seg if seg is None else seg
        self.paso(seg, parte, fn)
        self.t = max(seg, self._lectura)

    def cuenta(self, clave, **kw):
        """Dice una de las frases de las criptas."""
        self.decir(self.aj.frase(clave, rng=self.azar, **kw))

    def nombres(self):
        return [self.c.nombre_pieza(x) for x in self.halladas]

    # ------------------------------------------------------------------ el principio
    def _bajada(self):
        for b in self.aj.lista("bucles"):
            self.bucle(b, vol=0.3)
        self.son("pasos_nave", vol=0.6)
        self.cuenta("frases_bajada")
        if self.legal:
            self.cuenta("frases_bajada_permiso")
        if self.compania == "perro":
            self.son("perro_olfatea", vol=0.6)
            self.cuenta("frases_con_perro", nombre=self.nombre_compania)
        elif self.compania == "banda":
            self.cuenta("frases_con_banda", nombre=self.nombre_compania)

    def _oscuridad(self):
        self.c.suena(self, self.aj.lista("sonidos"), azar=self.azar, vol=0.6)
        self.cuenta("frases_oscuridad")

    def _como(self):
        def despacio():
            self.despacio = True
            self.cuenta("frases_despacio")
            self.luego(self._parte(), self._entrar)

        def deprisa():
            self.cuenta("frases_deprisa")
            self.luego(self._parte(), self._entrar)
        self.elegir(self.aj.frase("frases_como", rng=self.azar), [
            (tr("Despacio, tanteando el techo"), tr("Tardas más, pero el techo cede la mitad de veces."), despacio),
            (tr("Deprisa"), tr("Acabas antes, con todo el riesgo de derrumbe, y ante una trampa no te paras a escuchar dos veces. También con Escape."), deprisa)])

    # ------------------------------------------------------------------ cada sala
    def _parte(self):
        return self.sala["nombre"] or tr("el nicho")

    def _entrar(self):
        s = self.sala
        self.vistas += 1
        if s["texto"]:
            self.c.suena(self, s["sonidos"] or ["pasos_nave"], azar=self.azar, vol=0.6)
            self.decir(tr("{sala}. {texto}").format(sala=mayuscula(s["nombre"]), texto=s["texto"]))
        if s["atajo"] and s["id"] not in self.c.st().atajos:
            self.c.st().atajos.append(s["id"])
            self.cuenta("frases_atajo", atajo=s["atajo"])
        t = self.c.trampa_en(s, self.azar)
        if t is None:
            return self._nicho() if not s["texto"] else self.luego(tr("el nicho"), self._nicho)
        self.trampa = t
        if t["tipo"] == "losas":
            self.buena = self.azar.choice((-1, 0, 1))        # la única que suena firme
        else:
            self.buena = -self.azar.choice((-1, 1))          # el lado contrario al del ruido
        self.decir(t["aviso"])
        self.luego(tr("la trampa"), self._trampa_suena, seg=1.0)

    # ------------------------------------------------------------------ la trampa: primero se oye, luego se pasa
    def _trampa_suena(self):
        t = self.trampa
        if t["tipo"] == "losas":
            for k, lado in enumerate((-1, 0, 1)):
                self.paso(0.0 if k == 0 else 0.9, tr("la trampa"), lambda lado=lado: self._golpe_losa(lado))
            self.paso(1.0, tr("la trampa"), self._trampa_elige)
        else:
            self.c.suena(self, t["sonidos"], vol=0.9, pan=-0.8 * self.buena)
            self.paso(1.2, tr("la trampa"), self._trampa_elige)

    def _golpe_losa(self, lado):
        firme = lado == self.buena
        self.c.suena(self, self.trampa["sonidos"], vol=0.8, pan=0.8 * lado, tono=1.35 if firme else 0.7)

    def _trampa_elige(self):
        t = self.trampa
        titulo = t["pregunta"]
        if self.c.dice_el_lado(self.compania):
            clave = "frases_perro_avisa" if self.compania == "perro" else "frases_lado_losas" if t["tipo"] == "losas" else "frases_lado"
            lado = self.buena if t["tipo"] == "losas" or self.compania == "perro" else -self.buena
            titulo = self.aj.frase(clave, rng=self.azar, lado=lado_txt(lado), nombre=self.nombre_compania) + " " + titulo
        lados = (-1, 0, 1) if t["tipo"] == "losas" else (-1, 1)
        textos = {-1: tr("Por la izquierda"), 0: tr("Por el centro"), 1: tr("Por la derecha")}
        ops = [(textos[x], t["ayuda"], lambda x=x: self._pasar(x)) for x in lados]
        if self.despacio:
            ops.append((tr("Escuchar otra vez"), tr("Vuelve a sonar igual, las veces que quieras."), lambda: self.luego(tr("la trampa"), self._trampa_suena, seg=0.2)))
        ops.append((tr("Darte la vuelta y subir"), tr("No la cruzas: subes con lo que lleves. También con Escape."), self._salir_andando))
        self.elegir(titulo, ops)

    def _pasar(self, lado):
        t = self.trampa
        if lado == self.buena:
            self.son("pasos_nave", vol=0.5, pan=0.5 * lado)
            self.decir(t["bien"])
            self.c.contar("trampas_evitadas")
            return self.luego(tr("el nicho"), self._nicho)
        self.c.suena(self, t["sonidos_salta"], vol=0.8, pan=0.6 * lado)
        dano = self._herir(t["dano_min"], t["dano_max"], self.c.riesgo())
        self.decir(t["mal"].replace("{dano}", str(dano)))
        self.c.contar("trampas")
        if self._sin_fuerzas():
            return None
        return self.luego(tr("el nicho"), self._nicho)

    def _herir(self, minimo, maximo, factor=1.0):
        """Daño de verdad, pero nunca te deja abajo: como poco queda uno de salud. Devuelve lo que se dice."""
        a, b = sorted((minimo, maximo))
        dano = max(1, int(round(self.azar.uniform(a, b) * factor)))
        j = self.p.j
        j.salud = max(1.0, float(j.salud) - dano)
        self.son("dolor_mujer" if j.genero == "m" else "dolor", vol=0.6)
        return dano

    def _sin_fuerzas(self):
        """Con muy poca salud no sigues bajando: subes con lo que llevas."""
        if self.p.j.salud > self.aj("salud_minima"):
            return False
        self.cuenta("frases_sin_fuerzas")
        self.luego(tr("la salida"), self._salida)
        return True

    # ------------------------------------------------------------------ el nicho
    def _nicho(self):
        s, azar = self.sala, self.azar
        if azar.random() * 100 < s["derrumbe_pct"] * self.c.riesgo() * (self.aj("despacio_derrumbe") if self.despacio else 1.0):
            return self._cede_el_techo()
        self.son("pico_roca", vol=0.5)
        extra = self.aj("perro_hallazgo") if self.compania == "perro" else 0.0
        if s["piezas"] and azar.random() * 100 < s["hallazgo_pct"] + extra:
            self._hallazgo(azar.choice(s["piezas"]))
        else:
            self.cuenta("frases_vacio")
        if len(self.halladas) >= self.aj.entero("piezas_max") and self._caminos():
            self.cuenta("frases_bastante")
            return self.luego(tr("la salida"), self._salida)
        if self._caminos() or self.sala["atajo"]:
            return self.luego(tr("decides"), self._decidir)
        return self.luego(tr("la salida"), self._salida)

    def _cede_el_techo(self):
        self.derrumbe = True
        self.son("derrumbe", vol=0.8)
        if self.compania == "banda":
            dano = self._herir(self.aj("dano_min"), self.aj("dano_max"), self.aj("banda_dano"))
            self.cuenta("frases_derrumbe_banda", dano=dano, nombre=self.nombre_compania)
        else:
            dano = self._herir(self.aj("dano_min"), self.aj("dano_max"))
            self.c.perder(self.halladas)
            self.halladas = []
            self.cuenta("frases_derrumbe", dano=dano)
        self.luego(tr("la salida"), self._salida)

    def _hallazgo(self, ident):
        nombre = CATALOGO[ident]["nombre"]
        x = self.c.guardar(ident, self.legal)
        if x is None:
            return self.cuenta("frases_mochila_llena", pieza=nombre)
        self.halladas.append(x)
        self.c.contar("piezas")
        self.son("recoger", vol=0.6)
        return self.cuenta("frases_hallazgo_permiso" if self.legal else "frases_hallazgo", pieza=nombre)

    # ------------------------------------------------------------------ seguir o subir
    def _caminos(self):
        return [s for s in self.salas if s["id"] in self.sala["lleva"]]

    def _decidir(self):
        def seguir(s):
            def f():
                self.sala = s
                self.son("pasos_nave", vol=0.6)
                self.cuenta("frases_sigues")
                self.luego(self._parte(), self._entrar)
            return f

        def por_atajo():
            self.salida_atajo = True
            self.cuenta("frases_sales_atajo", atajo=self.sala["atajo"])
            self.luego(tr("la salida"), self._salida)
        ops = [(tr("Seguir adentro: {sala}").format(sala=s["nombre"]), tr("Otra sala, más honda: puede haber más, y es más fácil que ceda el techo. Si cede, pierdes lo que has sacado hoy."), seguir(s))
               for s in self._caminos()]
        if self.sala["atajo"]:
            ops.append((tr("Salir por el atajo: {atajo}").format(atajo=self.sala["atajo"]),
                        tr("Sales lejos de la verja: sin permiso, el vigilante te pilla la mitad de veces."), por_atajo))
        ops.append((tr("Subir por donde has venido"), tr("Se acaba la bajada de hoy. También con Escape."), self._salir_andando))
        llevas = tr("Llevas {piezas}.").format(piezas=con_y(self.nombres())) if self.halladas else tr("Hoy no llevas nada.")
        self.elegir(llevas + " " + self.aj.frase("frases_decidir", rng=self.azar), ops)

    def _salir_andando(self):
        self.luego(tr("la salida"), self._salida, seg=0.5)

    def _salida(self):
        self.son("puerta_iglesia", vol=0.5)
        self.cuenta("frases_salida")

    def _subir(self):
        if not self.subido:
            self.subido = True
            self.c.al_subir(self)
