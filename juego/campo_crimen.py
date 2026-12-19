"""Los delitos del campo: la protección a los agricultores, los encargos de sabotaje, el fraude al seguro agrario y a la ayuda
por cabeza, los anabolizantes en el ganado, pasar dinero negro por las cuentas de la granja y sobornar al inspector.

Todo se engancha a lo que ya hay, sin contadores sueltos:
- Lo que se cobra fuera de la ley es dinero negro de verdad (capo.py, honrado.hon_negro): pesa con Hacienda y hay que
  blanquearlo. Se puede blanquear aquí, pasándolo por las cuentas de la granja, pero solo lo que tu ganado puede explicar
  cada semana, con la gestoría que cobra lo suyo y con riesgo de inspección.
- El fraude al seguro agrario es el fraude al seguro del juego (fraude_seguro.py): solo con su opción encendida, con su
  grado (suave o realista) y nunca en un servidor en línea. Hace falta tener el ganado asegurado (ganaderia.py).
- Cuando te pillan, el delito va al sistema de delitos del juego (combate.delito, con la denuncia) y a tus antecedentes.
  Una inspección que te pilla deja una multa pendiente: la pagas, intentas sobornar al inspector o lo dejas estar, y al
  día siguiente te denuncia y la multa sale del banco.
- El soborno es caro (mucho más que la multa), solo se intenta de tarde en tarde y puede salir mal: si el inspector no lo
  acepta, es otro delito más. Se paga en efectivo y se come antes el dinero negro que lleves.
- Tu gente de la banda te acompaña en la protección y en los sabotajes.
- Los golpes del campo por tu cuenta, que no piden granja, en la cooperativa: robar gasóleo o cobre del riego, despiezar
  un tractor robado, vender semilla falsa, reetiquetar partidas, aceite cortado, el matadero clandestino, la tala sin
  permiso, deshacerse de residuos en el río, las peleas de animales, la usura con las tierras... Cada uno con sus horas,
  su espera, su riesgo según el grado y, si te pillan, la multa, la denuncia y el antecedente; entre golpe y golpe, unos
  días de calma.

En el menú de tu granja (menus_granja.py), y los golpes por tu cuenta en la cooperativa. Opción «Delitos del campo» con grados. En un servidor, con la capacidad «delitos»
(el fraude al seguro, nunca). Los números, las frases, los encargos de sabotaje y los golpes, en evolucion.json (ajuste
«campo_crimen», «sabotajes_campo» y «delitos_campo»), con el editor. Subsistema p.sis.campo_crimen; el estado en j.campo_crimen (estado_campo_crimen.py).
"""
import random

from . import campo_lances as L
from . import contenido
from . import fraude_seguro
from . import ganaderia as G
from . import trabajos_mundo as TM
from .ajustes import Ajustes, quien_es
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("campo_crimen", {
    # la protección
    "proteccion_cada": 7, "proteccion_horas": 3, "proteccion_min": 60, "proteccion_max": 140, "agricultores_min": 2, "agricultores_max": 4,
    "proteccion_fuerza": 2.0, "proteccion_denuncia_pct": 10, "proteccion_busqueda": 2, "herida_min": 8, "herida_max": 20,
    # los sabotajes y los golpes por tu cuenta
    "sabotaje_cada": 3, "sabotaje_denuncia_pct": 15, "golpe_cada": 2, "golpe_ciudadania": 2,
    # el fraude al seguro agrario y a la ayuda
    "fraude_cada": 14, "fraude_cabezas": 2, "fraude_pillado_pct": 30, "fraude_busqueda": 1, "inflar_pct": 50, "ayuda_inspeccion_pct": 25,
    "ayuda_multa_veces": 3, "ayuda_busqueda": 1,
    # los anabolizantes
    "engorde_precio": 15, "engorde_dias": 7, "engorde_pct": 20, "engorde_pillado_pct": 25, "engorde_multa": 400, "engorde_busqueda": 1,
    # el lavado
    "lavado_ugm": 60, "lavado_comision": 6, "lavado_riesgo_pct": 10, "lavado_multa_pct": 50, "lavado_busqueda": 2,
    # la inspección y el soborno
    "soborno_veces": 2.5, "soborno_min": 1500, "soborno_cada": 28, "soborno_acepta_pct": 55, "soborno_busqueda": 2,
    "suave_pct": 50, "realista_pct": 160,
}, {
    "frases_proteccion": [tr("Pasas por los huertos de la vega{con}. {n} agricultores te pagan la protección de la semana: {euros}, en negro.")],
    "frases_proteccion_mal": [tr("Los agricultores te esperan con horcas y no se dejan. Te llevas un buen golpe y alguno ya ha ido al cuartel.")],
    "frases_proteccion_denuncia": [tr("Uno de los agricultores a los que cobras ha ido al cuartel a contarlo.")],
    "frases_sabotaje_denuncia": [tr("Alguien te vio salir de la finca: lo ha contado en el cuartel.")],
    "frases_sabotaje_mal": [tr("Te pillan en plena faena. Sales corriendo con un golpe en la espalda y una denuncia detrás.")],
    "frases_fraude_bien": [tr("El perito del seguro agrario se cree lo de {animales} muertos de repente y te ingresan {euros}.")],
    "frases_fraude_mal": [tr("El perito cuenta las cabezas, mira los crotales y no le salen las cuentas. No cobras, te dan de baja el seguro y lo denuncia.")],
    "frases_ayuda_inflada": [tr("Declaras {ugm} unidades de ganado en vez de las {real} que tienes. La cooperativa tramita la ayuda: {euros}.")],
    "frases_inspeccion_ayuda": [tr("Llega una inspección de las ayudas al ganado: cuentan tus animales y no cuadran con lo que declaraste. Multa de {euros}.")],
    "frases_engorde": [tr("Mezclas anabolizantes en el pienso de tus {animales}: durante {dias} días darán más carne al sacrificarlos. Está prohibido.")],
    "frases_decomiso": [tr("El veterinario del matadero encuentra restos de anabolizantes en {animal}: decomisa la carne y te pone una multa de {euros}.")],
    "frases_lavado": [tr("Pasas {euros} de dinero negro por las cuentas de la granja como si fueran ventas de ganado. La gestoría se queda {comision}.")],
    "frases_lavado_mal": [tr("Hacienda cruza las cuentas de la granja con lo que da tu ganado y no salen. Inspección: multa de {euros}.")],
    "frases_multa_pagada": [tr("Pagas la multa de {euros}. Asunto cerrado.")],
    "frases_soborno_bien": [tr("El inspector cuenta los billetes sin mirarte y rompe el acta. Te ha costado {euros}.")],
    "frases_soborno_mal": [tr("El inspector se queda mirando el sobre: «Esto también va en el acta». Ahora es soborno, además de lo otro.")],
    "frases_inspeccion_vence": [tr("No has pagado la multa de la inspección: el inspector te denuncia y te la cobran del banco, {euros}.")],
    "frases_golpe_calma": [tr("Después del último golpe la guardia rural anda por los caminos. Deja pasar unos días.")],
    "frases_golpe_multa": [tr("Te denuncian por {delito} y te ponen una multa de {euros}, que sale del banco.")],
}, cero=("proteccion_denuncia_pct", "sabotaje_denuncia_pct", "fraude_pillado_pct", "ayuda_inspeccion_pct", "engorde_pillado_pct", "lavado_riesgo_pct",
         "lavado_comision", "soborno_acepta_pct", "proteccion_busqueda", "fraude_busqueda", "ayuda_busqueda", "engorde_busqueda", "lavado_busqueda",
         "soborno_busqueda"))

AZAR = random.Random()                 # sus tiradas no tocan el azar del resto del juego
GRADOS = ("normal", "suave", "realista", "no")
SABOTAJES = []                         # los encargos de sabotaje de los datos (sabotajes_campo): se llenan en configurar()
GOLPES = []                            # los golpes del campo por tu cuenta (delitos_campo)


def configurar(datos):
    """Los encargos de sabotaje y los golpes de los datos (evolucion.json) y de los mods que los traigan."""
    SABOTAJES[:] = [dict(e) for e in datos.get("sabotajes_campo", []) if isinstance(e, dict) and e.get("id") and e.get("nombre")]
    GOLPES[:] = [dict(e) for e in datos.get("delitos_campo", []) if isinstance(e, dict) and e.get("id") and e.get("nombre") and e.get("hecho")]


@registrar
class CampoCrimen(Subsistema):
    nombre = "campo_crimen"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    def grado(self):
        g = self.p.cfg["campo_crimen"]
        return g if g in GRADOS else "normal"

    def si(self):
        return self.grado() != "no" and contenido.permite(self.p, "campo_crimen")

    def st(self):
        return self.j.campo_crimen

    def _riesgo(self, pct):
        """El riesgo de que te pillen, según el grado: suave, la mitad; realista, más."""
        return float(pct) * {"suave": AJ("suave_pct"), "realista": AJ("realista_pct")}.get(self.grado(), 100.0) / 100.0

    def _listo(self, clave, dias):
        return int(self.p.dia) - int((self.st().ultima or {}).get(clave, -9999)) >= int(dias)

    def _marcar(self, clave):
        self.st().ultima = dict(self.st().ultima or {}, **{clave: int(self.p.dia)})

    def _stat(self, k, n=1):
        self.st().stats = dict(self.st().stats or {}, **{k: int((self.st().stats or {}).get(k, 0) or 0) + int(n)})

    def _negro(self, n):
        """Dinero negro de verdad: en mano, apuntado para Hacienda (honrado.hon_negro) y justificado en un servidor."""
        n = int(round(n))
        if n > 0:
            self.p.j.dinero += n
            self.p.hon_negro(n)
            contenido.ingreso(self.p, "bajos_fondos", n)
            self.p.son("dinero", cat="interfaz")
        return n

    def _con(self):
        return tr(" con tu gente") if L.gente(self.p) else ""

    def _denuncia(self, puntos, delito):
        """Te denuncian: el sistema de delitos del juego te busca (combate.delito) y queda en tus antecedentes."""
        if puntos > 0:
            self.p.delito(int(puntos), delito, denuncia=True)
        self.p.hon_antecedente(1, delito)

    # ------------------------------------------------------------------ la inspección pendiente
    def inspeccion(self):
        return self.st().inspeccion or {}

    def _inspeccion(self, multa, puntos, delito):
        """Te pilla una inspección: queda una multa pendiente hasta mañana."""
        self.st().inspeccion = {"dia": int(self.p.dia), "multa": int(multa), "puntos": int(puntos), "delito": delito}
        self.p.son("inspeccion", vol=0.7)
        self._stat("inspecciones")

    def pagar_multa(self):
        i = self.inspeccion()
        if not i:
            return tr("No tienes ninguna multa pendiente.")
        if not self.p.pagar(int(i["multa"])):
            return ""
        self.st().inspeccion = {}
        self.p.son("multa", vol=0.6)
        return AJ.frase("frases_multa_pagada", euros=euros(int(i["multa"])))

    def precio_soborno(self):
        return max(AJ.entero("soborno_min"), int(round(int(self.inspeccion().get("multa", 0)) * AJ("soborno_veces"))))

    def puede_sobornar(self):
        return bool(self.inspeccion()) and int(self.p.dia) - int(self.st().soborno) >= AJ.entero("soborno_cada")

    def sobornar(self, azar=AZAR):
        """Caro, de tarde en tarde y con riesgo: si no lo acepta, además es soborno. Se paga en mano, primero con el dinero negro."""
        i = self.inspeccion()
        if not i:
            return tr("No hay ningún inspector al que sobornar.")
        if not self.puede_sobornar():
            return tr("Hace poco que intentaste comprar a un inspector: ahora te tienen fichad[o|a]. Paga la multa o déjalo estar.")
        precio = self.precio_soborno()
        if not self.p.pagar(precio):
            return ""
        h = self.p.hon()
        h["negro"] = max(0.0, float(h.get("negro", 0.0)) - precio)      # lo que pagas en negro deja de pesar con Hacienda
        self.st().soborno = int(self.p.dia)
        acepta = AJ("soborno_acepta_pct") * {"suave": 1.3, "realista": 0.7}.get(self.grado(), 1.0)
        if azar.random() * 100 < acepta:
            self.st().inspeccion = {}
            self._stat("sobornos")
            return AJ.frase("frases_soborno_bien", rng=azar, euros=euros(precio))
        self.st().inspeccion = dict(i, puntos=int(i.get("puntos", 0)) + AJ.entero("soborno_busqueda"), soborno=True)
        self._stat("sobornos_fallidos")
        return AJ.frase("frases_soborno_mal", rng=azar)

    # ------------------------------------------------------------------ la protección y los sabotajes
    def proteccion(self, azar=AZAR):
        if not self._listo("proteccion", AJ("proteccion_cada")):
            return tr("Ya has pasado esta semana por los huertos.")
        self._marcar("proteccion")
        L.horas(self.p, AJ("proteccion_horas"))
        if not L.gana(self.p, AJ("proteccion_fuerza"), azar):
            L.herir(self.p, azar.uniform(AJ("herida_min"), AJ("herida_max")))
            self._denuncia(AJ.entero("proteccion_busqueda"), tr("extorsión a agricultores"))
            return AJ.frase("frases_proteccion_mal", rng=azar)
        n = azar.randint(AJ.entero("agricultores_min"), max(AJ.entero("agricultores_min"), AJ.entero("agricultores_max"))) + min(2, len(L.gente(self.p)))
        cobro = self._negro(sum(azar.uniform(AJ("proteccion_min"), AJ("proteccion_max")) for _ in range(n)))
        self._stat("protecciones")
        t = AJ.frase("frases_proteccion", rng=azar, con=self._con(), n=n, euros=euros(cobro))
        if azar.random() * 100 < self._riesgo(AJ("proteccion_denuncia_pct")):
            self._denuncia(AJ.entero("proteccion_busqueda"), tr("extorsión a agricultores"))
            t += " " + AJ.frase("frases_proteccion_denuncia", rng=azar)
        return t

    def sabotaje(self, s, azar=AZAR):
        """Un encargo de sabotaje de los datos: lo que paga, lo fuertes que son los que vigilan y lo que te cae si te pillan."""
        if not self._listo("sabotaje", AJ("sabotaje_cada")):
            return tr("Después del último encargo la comarca está revuelta. Espera unos días.")
        self._marcar("sabotaje")
        L.horas(self.p, G.num(s, "horas", 3))
        delito = str(s.get("delito") or tr("sabotaje"))
        if not L.gana(self.p, G.num(s, "riesgo", 2.0), azar):
            L.herir(self.p, azar.uniform(AJ("herida_min"), AJ("herida_max")))
            self._denuncia(int(G.num(s, "busqueda", 2)), delito)
            return AJ.frase("frases_sabotaje_mal", rng=azar)
        pago = self._negro(G.num(s, "pago", 200) * azar.uniform(0.9, 1.1))
        self.p.son(str(s.get("sonido") or "sabotaje"), vol=0.6)
        self._stat("sabotajes")
        t = quien_es(str(s.get("hecho") or "").replace("{con}", self._con()).replace("{euros}", euros(pago)))
        if azar.random() * 100 < self._riesgo(AJ("sabotaje_denuncia_pct")):
            self._denuncia(int(G.num(s, "busqueda", 2)), delito)
            t += " " + AJ.frase("frases_sabotaje_denuncia", rng=azar)
        return t

    # ------------------------------------------------------------------ los golpes por tu cuenta, en la cooperativa
    def golpe_motivo(self, g):
        """Por qué no se puede dar ahora ese golpe; cadena vacía si se puede."""
        if not self._listo("golpe", AJ("golpe_cada")):
            return AJ.frase("frases_golpe_calma")
        falta = int(G.num(g, "cada", 7)) - (int(self.p.dia) - int((self.st().ultima or {}).get("g_" + g["id"], -9999)))
        if falta > 0:
            return tr("Ese golpe ya lo diste hace poco: espera {dias} días.").format(dias=falta)
        return ""

    def golpe(self, g, azar=AZAR):
        """Un golpe del campo de los datos: si sale bien, dinero negro; si te pillan, la multa del banco, la denuncia y el antecedente."""
        motivo = self.golpe_motivo(g)
        if motivo:
            self.p.app.son("error")
            return motivo
        self._marcar("golpe")
        self._marcar("g_" + g["id"])
        L.horas(self.p, G.num(g, "horas", 3))
        delito = str(g.get("delito") or g["nombre"])
        if azar.random() * 100 < self._riesgo(G.num(g, "riesgo", 20)):
            multa = int(G.num(g, "multa", 500))
            self.p.j.banco -= multa
            self._denuncia(int(G.num(g, "busqueda", 2)), delito)
            self.p.cambiar_ciudadania(-AJ("golpe_ciudadania"))
            self.p.son("multa", vol=0.6)
            self._stat("golpes_pillado")
            return quien_es(str(g.get("pillado") or "")) + " " + AJ.frase("frases_golpe_multa", rng=azar, delito=delito, euros=euros(multa))
        botin = self._negro(azar.uniform(G.num(g, "botin_min", 100), max(G.num(g, "botin_min", 100), G.num(g, "botin_max", 200))))
        self.p.son(str(g.get("sonido") or "sabotaje"), vol=0.6)
        self._stat("golpes")
        return quien_es(str(g["hecho"]).replace("{euros}", euros(botin)))

    def opciones_lugar(self, l):
        """En la cooperativa del campo (oficios_jugados.extras): los golpes por tu cuenta, que no piden granja."""
        if not self.si() or l is None or TM.campo_de(l) is None or not GOLPES:
            return []
        p = self.p

        def abrir():
            def hacer(g):
                def f():
                    t = self.golpe(g)
                    if t:
                        p.app.decir(t, True)
                    m.refrescar(False)
                return f

            def ops():
                res = []
                for g in GOLPES:
                    texto = tr("{golpe}: unos {euros} en negro").format(golpe=g["nombre"], euros=euros(int((G.num(g, "botin_min", 100) + G.num(g, "botin_max", 200)) / 2)))
                    mot = self.golpe_motivo(g)
                    res.append(Opcion(texto if not mot else tr("{texto}. Ahora no: {motivo}").format(texto=texto, motivo=mot.rstrip(".")), hacer(g), callado=True,
                                      ayuda=tr("{ayuda} Si te pillan, multa de {euros}, denuncia y antecedentes.").format(ayuda=str(g.get("ayuda") or ""),
                                                                                                                  euros=euros(int(G.num(g, "multa", 500))))))
                return res + [Opcion(tr("Volver"), lambda: p.app.cerrar(m), ayuda=tr("Vuelve a la cooperativa. También sirve Escape."))]
            m = Menu(p.app, tr("Los golpes del campo"), ops)
            p.app.abrir(m)
        return [Opcion(tr("Los golpes del campo"), abrir,
                       ayuda=tr("Delitos por tu cuenta que no piden granja: el gasóleo y el cobre de otros, un tractor robado, semilla falsa, aceite cortado, la "
                                "tala sin permiso, las peleas de animales, la usura... Es dinero negro, cada golpe tiene su riesgo y entre uno y otro hay que "
                                "dejar pasar unos días."))]

    # ------------------------------------------------------------------ los fraudes
    def fraude_motivo(self):
        """Por qué no se puede ahora el fraude al seguro agrario; cadena vacía si se puede."""
        p = self.p
        if p.en_servidor:
            return tr("En un servidor en línea no hay fraude al seguro.")
        if not fraude_seguro.activo(p):
            return tr("El fraude al seguro está apagado en Opciones, Golpes, oficios y encargos.")
        if not p.sis.ganaderia.asegurado():
            return tr("Para engañar al seguro agrario, primero tienes que tener el ganado asegurado.")
        if not self._listo("fraude", AJ("fraude_cada")):
            return tr("Hace poco que diste un parte al seguro: otro tan pronto levantaría sospechas.")
        return ""

    def _grado_fraude(self):
        g = self.p.cfg["fraude_seguro"]
        return fraude_seguro.AJ(g + "_pillado") if g in ("suave", "realista") else 1.0

    def fraude_seguro(self, azar=AZAR):
        motivo = self.fraude_motivo()
        if motivo:
            return motivo
        g = self.p.sis.ganaderia
        hay = [sp for sp in G.ESPECIES if g.adultos(sp["id"])]
        if not hay:
            return tr("No tienes ganado por el que dar un parte.")
        self._marcar("fraude")
        sp = max(hay, key=lambda s: G.num(s, "precio"))
        n = max(1, AJ.entero("fraude_cabezas"))
        if azar.random() * 100 < AJ("fraude_pillado_pct") * self._grado_fraude():
            g.st().seguro = False
            self._denuncia(AJ.entero("fraude_busqueda"), tr("estafa a una aseguradora"))
            self._stat("fraudes_pillado")
            return AJ.frase("frases_fraude_mal", rng=azar)
        cobro = g._ingresar(G.num(sp, "precio") * n * G.AJ("seguro_cubre") / 100.0)
        self._stat("fraudes")
        return AJ.frase("frases_fraude_bien", rng=azar, animales=G.cuantos(sp, n), euros=euros(cobro))

    def ayuda_inflada(self, azar=AZAR):
        """La ayuda de la temporada declarando más ganado del que tienes. Puede caer una inspección."""
        g = self.p.sis.ganaderia
        if g.ayuda_pedida():
            return tr("La ayuda de esta temporada ya la has pedido.")
        real = g.ugm()
        if real <= 0:
            return tr("No tienes ganado por el que pedir la ayuda.")
        declarada = round(real * (1 + AJ("inflar_pct") / 100.0), 1)
        g.pedir_ayuda(declarada)
        cobro = g.ayuda_ugm(declarada)
        t = AJ.frase("frases_ayuda_inflada", rng=azar, ugm=G.cifra(declarada), real=G.cifra(real), euros=euros(cobro))
        if azar.random() * 100 < self._riesgo(AJ("ayuda_inspeccion_pct")):
            multa = int(round((cobro - g.ayuda_ugm(real)) * AJ("ayuda_multa_veces")))
            self._inspeccion(multa, AJ.entero("ayuda_busqueda"), tr("fraude en las ayudas al ganado"))
            t += " " + AJ.frase("frases_inspeccion_ayuda", rng=azar, euros=euros(multa))
        self._stat("ayudas_infladas")
        return t

    # ------------------------------------------------------------------ los anabolizantes
    def engordar(self, ident):
        g = self.p.sis.ganaderia
        sp = G.especie(ident)
        if sp is None or not g.adultos(ident):
            return tr("No tienes animales de esos.")
        coste = AJ.entero("engorde_precio") * g.adultos(ident)
        if not self.p.pagar(coste):
            return ""
        self.st().engorde = dict(self.st().engorde or {}, **{ident: int(self.p.dia) + AJ.entero("engorde_dias")})
        self._stat("engordes")
        return AJ.frase("frases_engorde", animales=sp["nombre"], dias=AJ.entero("engorde_dias"))

    def engorde(self, ident, azar=None):
        """Lo que multiplica los kilos de carne al sacrificar (ganaderia.sacrificar): más con anabolizantes. Si el veterinario
        del matadero los encuentra, 0: la carne se decomisa y queda una multa pendiente (frase en decomiso())."""
        if not self.si() or int((self.st().engorde or {}).get(ident, -1)) < int(self.p.dia):
            return 1.0
        if (azar or AZAR).random() * 100 < self._riesgo(AJ("engorde_pillado_pct")):
            self._inspeccion(AJ.entero("engorde_multa"), AJ.entero("engorde_busqueda"), tr("carne con sustancias prohibidas"))
            return 0.0
        return 1.0 + AJ("engorde_pct") / 100.0

    def decomiso(self, animal):
        return AJ.frase("frases_decomiso", animal=animal, euros=euros(AJ.entero("engorde_multa")))

    # ------------------------------------------------------------------ el lavado
    def tope_lavado(self):
        """Lo que tu ganado puede explicar esta semana: unos euros por cada unidad de ganado."""
        return int(round(self.p.sis.ganaderia.ugm() * AJ("lavado_ugm")))

    def lavado_motivo(self):
        p = self.p
        if p.en_servidor or not p.blanqueo_activo():
            return tr("El dinero negro solo pesa con Hacienda con las consecuencias y los impuestos encendidos, y sin conexión.")
        if p.negro() <= 0:
            return tr("No tienes dinero negro que pasar por la granja.")
        if not self._listo("lavado", 7):
            return tr("Esta semana ya has pasado dinero por las cuentas de la granja.")
        if self.tope_lavado() <= 0:
            return tr("Sin ganado, la granja no puede justificar ninguna venta.")
        return ""

    def lavar(self, azar=AZAR):
        motivo = self.lavado_motivo()
        if motivo:
            return motivo
        p = self.p
        cant = int(min(p.negro(), self.tope_lavado(), p.j.dinero))
        if cant <= 0:
            return tr("Para pasarlo por la granja tienes que llevar el dinero negro encima, en efectivo.")
        self._marcar("lavado")
        h = p.hon()
        if azar.random() * 100 < self._riesgo(AJ("lavado_riesgo_pct")):
            multa = int(round(cant * AJ("lavado_multa_pct") / 100.0))
            self._inspeccion(multa, AJ.entero("lavado_busqueda"), tr("blanqueo de dinero"))
            return AJ.frase("frases_lavado_mal", rng=azar, euros=euros(multa))
        comision = int(round(cant * AJ("lavado_comision") / 100.0))
        p.j.dinero -= cant
        p.j.banco += cant - comision
        h["negro"] = max(0.0, float(h.get("negro", 0.0)) - cant)
        p.j.stats["blanqueado"] = p.j.stats.get("blanqueado", 0) + cant
        p.son("sello_documentos", cat="interfaz")
        self._stat("lavado", cant)
        return AJ.frase("frases_lavado", rng=azar, euros=euros(cant), comision=euros(comision))

    # ------------------------------------------------------------------ cada día
    def _al_dia(self, dia=None, azar=AZAR):
        i = self.inspeccion()
        if not i or int(i.get("dia", 0)) >= int(self.p.dia):
            return
        multa = int(i.get("multa", 0))
        self.st().inspeccion = {}
        self.p.j.banco -= multa
        self._denuncia(int(i.get("puntos", 0)), str(i.get("delito") or tr("fraude")))
        self.p.sis.movil.notificar(AJ.frase("frases_inspeccion_vence", euros=euros(multa)))
        self.p.decir(AJ.frase("frases_inspeccion_vence", euros=euros(multa)))

    # ------------------------------------------------------------------ el menú de la granja
    def opciones_granja(self, Opcion_, refrescar=lambda: None):
        p = self.p
        out = []

        def hacer(fn):
            def f():
                t = fn()
                if t:
                    p.app.decir(quien_es(t), True)
                refrescar()
            return f
        i = self.inspeccion()
        if i:
            out.append(Opcion(lambda: tr("Inspección pendiente por {delito}: pagar la multa de {euros}").format(delito=self.inspeccion().get("delito", ""),
                                                                                                             euros=euros(int(self.inspeccion().get("multa", 0)))),
                              hacer(self.pagar_multa), ayuda=tr("Si no la pagas hoy, mañana te denuncian y te la cobran del banco.")))
            if self.puede_sobornar() and self.si():
                out.append(Opcion(lambda: tr("Ofrecer {euros} al inspector para que rompa el acta").format(euros=euros(self.precio_soborno())), hacer(self.sobornar),
                                  ayuda=tr("Mucho más caro que la multa, y solo se puede intentar de tarde en tarde. Se paga en mano, primero con tu dinero negro. "
                                           "Si no lo acepta, además de lo otro es soborno.")))
        if not self.si():
            return out

        def submenu(titulo, crear):
            def abrir():
                def volver():
                    p.app.cerrar(sm)
                    refrescar()

                def con_volver(fn):
                    def f():
                        t = fn()
                        if t:
                            p.app.decir(quien_es(t), True)
                        volver()
                    return f
                sm = Menu(p.app, titulo, crear(con_volver) + [Opcion(tr("Volver"), volver, ayuda=tr("Vuelve a tu granja. También sirve Escape."))])
                p.app.abrir(sm)
            return abrir

        def sabotajes(con_volver):
            return [Opcion(tr("{nombre}: unos {euros}").format(nombre=s["nombre"], euros=euros(int(G.num(s, "pago", 200)))), con_volver(lambda s=s: self.sabotaje(s)),
                           ayuda=str(s.get("ayuda") or "")) for s in SABOTAJES]

        def engordes(con_volver):
            g = p.sis.ganaderia
            return [Opcion(tr("A tus {animales}: {euros}").format(animales=sp["nombre"], euros=euros(AJ.entero("engorde_precio") * g.adultos(sp["id"]))),
                           con_volver(lambda s=sp["id"]: self.engordar(s)), ayuda=tr("Darán un {p} por ciento más de carne al sacrificarlos estos días.").format(p=AJ.entero("engorde_pct")))
                    for sp in G.ESPECIES if g.adultos(sp["id"]) and G.num(sp, "carne_kg") > 0]

        def delitos(con_volver):
            g = p.sis.ganaderia
            ops = [Opcion(tr("Cobrar la protección a los agricultores de la vega"), con_volver(self.proteccion),
                          ayuda=tr("Una vez por semana, con tu gente si la tienes. Es dinero negro. Algunos no se dejan, y alguno acaba yendo al cuartel."))]
            if SABOTAJES:
                ops.append(Opcion(tr("Aceptar un encargo de sabotaje"), submenu(tr("¿Qué encargo aceptas?"), sabotajes),
                                  ayuda=tr("Un cacique de la comarca paga en negro por hacerle daño a otro. Cuanto más paga, más vigilado está.")))
            if g.total_animales() and not self.fraude_motivo():
                ops.append(Opcion(tr("Dar un parte falso al seguro agrario"), con_volver(self.fraude_seguro),
                                  ayuda=tr("Dices que se te han muerto animales que siguen vivos. El perito puede contar las cabezas: el riesgo depende de la opción "
                                           "Fraude al seguro. Nunca en un servidor en línea.")))
            if g.total_animales() and not g.ayuda_pedida():
                ops.append(Opcion(tr("Pedir la ayuda de la temporada declarando más ganado del que tienes"), con_volver(self.ayuda_inflada),
                                  ayuda=tr("Declaras la mitad más de lo que tienes. Puede caer una inspección que cuente tus animales.")))
            if any(g.adultos(sp["id"]) for sp in G.ESPECIES):
                ops.append(Opcion(tr("Engordar el ganado con anabolizantes"), submenu(tr("¿A qué ganado?"), engordes),
                                  ayuda=tr("Está prohibido: dan más carne, pero el veterinario del matadero puede encontrarlos al sacrificar.")))
            if not self.lavado_motivo():
                ops.append(Opcion(lambda: tr("Pasar dinero negro por las cuentas de la granja: hasta {euros} esta semana").format(euros=euros(min(int(p.negro()), self.tope_lavado()))),
                                  con_volver(self.lavar), ayuda=tr("Como si fueran ventas de tu ganado, así que solo lo que tu ganado puede explicar. La gestoría cobra "
                                                                   "su parte y Hacienda a veces cruza las cuentas.")))
            return ops
        out.append(Opcion(tr("Los tratos sucios del campo"), submenu(tr("Los tratos sucios del campo"), delitos),
                          ayuda=tr("La protección a los agricultores, los sabotajes, los fraudes al seguro y a las ayudas, los anabolizantes y blanquear dinero "
                                   "negro con la granja. Todo tiene su riesgo.")))
        return out


def opciones(lista_p):
    return [lista_p("campo_crimen", tr("Delitos del campo"), {"normal": tr("normal"), "suave": tr("suave"), "realista": tr("realista"), "no": tr("no")},
                    tr("En el menú de tu granja, Los tratos sucios del campo: cobrar la protección a los agricultores, encargos de sabotaje, partes falsos al "
                       "seguro agrario, inflar la ayuda de la temporada, anabolizantes en el ganado y pasar dinero negro por las cuentas de la granja. Lo que se "
                       "cobra es dinero negro, que hay que blanquear. En la cooperativa, los golpes del campo por tu cuenta (robar gasóleo o cobre, un "
                       "tractor robado, semilla falsa, aceite cortado, la tala sin permiso, las peleas de animales, la usura...). Si te pillan, te denuncian y "
                       "te buscan, y una inspección te deja una multa que puedes pagar o "
                       "intentar arreglar con un soborno caro y arriesgado. Con normal, que es lo de serie, el riesgo de siempre; con suave, la mitad; con "
                       "realista, más. Con no, nada de esto. En un servidor en línea, con los delitos encendidos, y nunca el fraude al seguro."),
                    depende="ganaderia")]
