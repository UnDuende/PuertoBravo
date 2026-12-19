"""Los riesgos de trabajar en el campo, con la salud y las heridas que ya tiene el juego.

Cada faena del campo que lo pide llama a al_trabajar(tipo) y aquí se tira lo que le puede pasar a tu protagonista:

- un golpe de calor, trabajando al sol en verano (sacar el ganado a pastar, segar el prado);
- la fiebre de una garrapata del monte, al pastar de la primavera al otoño;
- un corte con el cuchillo o con la segadora, o una coz o una cornada al sujetar a un animal: una herida de verdad
  (combate.danar_jugador, con su zona y su sangre de heridas.py), y si no estás vacunado, a veces el tétanos;
- la brucelosis, que se pega del ganado al sacrificar animales de una especie con un brote o sin vacunar;
- la intoxicación por fitosanitarios al tratar una plaga con química (sanidad_cultivos.py);
- las picaduras al catar las colmenas (apicultura.py): poca cosa, salvo si eres alérgico.

Las enfermedades son las de la salud de cada día (salud.py: el médico de cabecera las cura, la farmacia vende lo suyo) y
siguen su opción; las heridas, las del combate. El equipo de protección del campo (guantes, botas, sombrero, mascarilla y
careta) se compra en tu granja y quita casi todo el riesgo mientras dura; la vacuna del tétanos, en el hospital.

Los números y las frases, en evolucion.json (sección «riesgos_campo»), con su formulario en el editor. Opción «Los riesgos
de trabajar en el campo» (El campo, la caza y la pesca): normales, pocos o no. Subsistema p.sis.riesgos_campo; el estado en
j.riesgos_campo (estado_ganaderia.py).
"""
import random

from . import contenido
from . import ganaderia as G
from . import salud as S
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("riesgos_campo", {
    # probabilidades, por ciento cada vez (el calor, por cada tres horas al sol en verano)
    "calor_pct": 8, "garrapata_pct": 4, "corte_pct": 3, "coz_pct": 4, "zoonosis_brote_pct": 10, "zoonosis_pct": 0.5,
    "fitosanitario_pct": 15, "picadura_pct": 40, "alergia_pct": 30, "tetanos_pct": 10,
    # lo que hace daño cada cosa, en puntos de salud
    "corte_dano": 10, "coz_dano": 14, "picadura_dano": 2,
    # el equipo de protección y la vacuna (años de la vida real), y cuánto riesgo queda con «pocos»
    "epi_precio": 80, "epi_usos": 40, "epi_quita": 80, "vacuna_precio": 25, "vacuna_anios": 10, "pocos_pct": 35,
}, {
    "frases_corte": [tr("Se te va el cuchillo y te haces un buen corte en la mano.")],
    "frases_corte_siega": [tr("La cuchilla de la segadora te alcanza la pierna: un corte feo.")],
    "frases_coz": [tr("Mientras lo sujetas, el animal se revuelve y te suelta una coz que te deja sin aire.")],
    "frases_picaduras": [tr("Unas cuantas abejas se te cuelan por la ropa y te pican.")],
    "frases_tetanos_aviso": [tr("Sin la vacuna del tétanos, una herida así con tierra y estiércol es peligrosa: póntela en el hospital.")],
    "frases_epi": [tr("Compras el equipo de protección del campo: guantes, botas, sombrero, mascarilla y careta de apicultor. Te cuesta {euros} y te dura {usos} faenas.")],
    "frases_epi_gastado": [tr("Tu equipo de protección del campo está gastado: cómpralo otra vez en tu granja.")],
    "frases_vacuna": [tr("Te ponen la vacuna del tétanos por {euros}. Te protege durante {dias} días.")],
    "sonidos_herida": ["dolor"], "sonidos_epi": ["cesta"], "sonidos_vacuna": ["curar"],
}, cero=("calor_pct", "garrapata_pct", "corte_pct", "coz_pct", "zoonosis_brote_pct", "zoonosis_pct", "fitosanitario_pct", "picadura_pct",
         "alergia_pct", "tetanos_pct", "picadura_dano", "epi_quita", "vacuna_precio"))

AZAR = random.Random()                 # sus tiradas no tocan el azar del resto del juego
AL_SOL = ("pastar", "siega")           # las faenas a pleno sol, donde aprieta el calor en verano


@registrar
class RiesgosCampo(Subsistema):
    nombre = "riesgos_campo"

    def modo(self):
        m = self.p.cfg["riesgos_campo"]
        return m if m in ("normal", "pocos", "no") else "normal"

    def si(self):
        return self.modo() != "no" and contenido.permite(self.p, "riesgos_campo")

    def st(self):
        return self.j.riesgos_campo

    def _stat(self, k, n=1):
        st = self.st()
        st.stats = dict(st.stats or {})
        st.stats[k] = int(st.stats.get(k, 0) or 0) + n

    def vacunado(self):
        return int(self.st().tetanos or -1) >= int(self.p.dia)

    def protegido(self):
        return int(self.st().epi or 0) > 0

    def _pasa(self, pct, azar):
        """¿Pasa algo con esta probabilidad? Con el equipo de protección y con «pocos», mucho menos."""
        pct = float(pct)
        if self.modo() == "pocos":
            pct *= AJ("pocos_pct") / 100.0
        if self.protegido():
            pct *= max(0.0, 1.0 - AJ("epi_quita") / 100.0)
        return azar.random() * 100 < pct

    # ------------------------------------------------------------------ lo que puede pasar
    def _enfermar(self, ident):
        """Una enfermedad de la salud de cada día (salud.py). Devuelve cómo empieza, o nada si no ha podido ser (con las
        enfermedades apagadas, en un servidor o si ya tienes otra)."""
        e = S.enfermedad(ident)
        if e is None or not self.p.sis.salud.enfermar(ident, hablar=False):
            return ""
        self._stat(ident)
        self.p.son(e.get("sonido") or "tos", cat="interfaz", vol=0.6)
        return S.AJ.frase("frases_empieza", sintoma=e.get("sintoma", ""))

    def _herida(self, clave, dano, azar):
        """Una herida de la faena: te quita salud como cualquier golpe (con su zona y su sangre) y, sin vacuna, a veces tétanos."""
        self._stat("heridas")
        t = AJ.frase(clave, rng=azar)
        self.p.son(AJ.sonido("sonidos_herida", azar) or "dolor", vol=0.6)
        self.p.danar_jugador(AJ(dano), "campo")
        if not self.vacunado():
            if azar.random() * 100 < AJ("tetanos_pct"):
                otra = self._enfermar("tetanos")
                if otra:
                    return t + " " + otra
            return t + " " + AJ.frase("frases_tetanos_aviso", rng=azar)
        return t

    def al_trabajar(self, tipo, horas=0.0, especie=None, azar=AZAR):
        """Lo que le pasa a tu protagonista en una faena del campo. Devuelve la frase que lo cuenta (para decirla después de
        lo de la faena), o nada. tipo: pastar, siega, sacrificar, cuchillo, manejo, colmenas o fitosanitario."""
        if not self.si():
            return ""
        protegido = self.protegido()
        t = self._tirar(tipo, float(horas or 0), especie, azar)
        if protegido:
            st = self.st()
            st.epi = max(0, int(st.epi or 0) - 1)
            if not st.epi:
                t = (t + " " + AJ.frase("frases_epi_gastado", rng=azar)).strip()
        return t

    def _tirar(self, tipo, horas, especie, azar):
        estacion = G.estacion_clave(self.p)
        if tipo in AL_SOL and estacion == "verano" and self._pasa(AJ("calor_pct") * max(1.0, horas) / 3.0, azar):
            t = self._enfermar("golpe_calor")
            if t:
                return t
        if tipo == "pastar" and estacion != "invierno" and self._pasa(AJ("garrapata_pct"), azar):
            return self._enfermar("fiebre_garrapata")
        if tipo == "siega" and self._pasa(AJ("corte_pct"), azar):
            return self._herida("frases_corte_siega", "corte_dano", azar)
        if tipo in ("sacrificar", "cuchillo") and self._pasa(AJ("corte_pct"), azar):
            return self._herida("frases_corte", "corte_dano", azar)
        if tipo == "manejo" and self._pasa(AJ("coz_pct"), azar):
            return self._herida("frases_coz", "coz_dano", azar)
        if tipo == "sacrificar" and especie:
            g = self.p.sis.ganaderia.st()
            pct = AJ("zoonosis_brote_pct") if especie in (g.brotes or {}) else (0.0 if int((g.vacuna or {}).get(especie, 0) or 0) > 0 else AJ("zoonosis_pct"))
            if pct > 0 and self._pasa(pct, azar):
                return self._enfermar("brucelosis")
        if tipo == "fitosanitario" and self._pasa(AJ("fitosanitario_pct"), azar):
            return self._enfermar("intoxicacion_fitosanitario")
        if tipo == "colmenas" and self._pasa(AJ("picadura_pct"), azar):
            self._stat("picaduras")
            self.p.danar_jugador(AJ("picadura_dano"), None)
            t = AJ.frase("frases_picaduras", rng=azar)
            if self.p.sis.salud.alergico() and azar.random() * 100 < AJ("alergia_pct"):
                t = (t + " " + self._enfermar("alergia")).strip()
            return t
        return ""

    # ------------------------------------------------------------------ el equipo y la vacuna
    def comprar_epi(self):
        if not self.p.pagar(AJ.entero("epi_precio")):
            return ""
        self.st().epi = AJ.entero("epi_usos")
        self.p.son(AJ.sonido("sonidos_epi"), cat="interfaz", vol=0.6)
        return AJ.frase("frases_epi", euros=euros(AJ.entero("epi_precio")), usos=AJ.entero("epi_usos"))

    def dias_vacuna(self):
        return G.dias_juego(AJ("vacuna_anios") * 365)

    def vacunarse(self):
        if self.vacunado():
            return tr("Ya estás vacunado del tétanos: te quedan {dias} días.").format(dias=int(self.st().tetanos) - int(self.p.dia) + 1)
        if not self.p.pagar(AJ.entero("vacuna_precio")):
            return ""
        self.st().tetanos = int(self.p.dia) + self.dias_vacuna() - 1
        self.p.son(AJ.sonido("sonidos_vacuna"), cat="interfaz", vol=0.6)
        return AJ.frase("frases_vacuna", euros=euros(AJ.entero("vacuna_precio")), dias=self.dias_vacuna())

    def opciones_granja(self, Opcion_, refrescar=lambda: None):
        """En tu granja: el equipo de protección del campo."""
        if not self.si():
            return []

        def comprar():
            t = self.comprar_epi()
            if t:
                self.p.app.decir(t, True)
            refrescar()
        if self.protegido():
            return [Opcion_(lambda: tr("Equipo de protección del campo: le quedan {n} faenas").format(n=int(self.st().epi or 0)),
                            ayuda=tr("Guantes, botas, sombrero, mascarilla y careta: mientras dura, quita casi todo el riesgo de cortes, coces, calor, garrapatas, "
                                     "picaduras y fitosanitarios. Cada faena con riesgo lo gasta un poco."))]
        return [Opcion_(tr("Comprar el equipo de protección del campo: {euros}").format(euros=euros(AJ.entero("epi_precio"))), comprar,
                        ayuda=tr("Guantes, botas, sombrero, mascarilla y careta de apicultor. Dura {n} faenas con riesgo y quita casi todo el riesgo de "
                                 "cortes, coces, calor, garrapatas, picaduras y fitosanitarios.").format(n=AJ.entero("epi_usos")))]

    def opciones_hospital(self):
        """En el hospital: la vacuna del tétanos (menus_lugar.py)."""
        if not self.si():
            return []

        def vacunar():
            t = self.vacunarse()
            if t:
                self.p.app.decir(t, True)
        return [Opcion(lambda: tr("Vacuna del tétanos: puesta, {dias} días más").format(dias=int(self.st().tetanos) - int(self.p.dia) + 1) if self.vacunado()
                       else tr("Vacunarte contra el tétanos: {euros}").format(euros=euros(AJ.entero("vacuna_precio"))), vacunar,
                       ayuda=tr("Un corte o una coz en el campo, con tierra y estiércol, puede acabar en tétanos si no estás vacunado. La vacuna protege {dias} días.").format(
                           dias=self.dias_vacuna()))]


def opciones(lista_p):
    return [lista_p("riesgos_campo", tr("Los riesgos de trabajar en el campo"), {"normal": tr("normales"), "pocos": tr("pocos"), "no": tr("no")},
                    tr("Con normales, que es lo de serie, trabajar en el campo tiene sus riesgos, como en la vida real: un golpe de calor al sol en verano, la fiebre de una "
                       "garrapata al pastar, un corte con el cuchillo o la segadora, una coz al sujetar a un animal, la brucelosis al sacrificar ganado con un brote o sin "
                       "vacunar, una intoxicación al tratar una plaga con química y picaduras al catar las colmenas. Las enfermedades las cura el médico; las heridas, como "
                       "cualquier otra. El equipo de protección del campo, en tu granja, quita casi todo el riesgo, y la vacuna del tétanos se pone en el hospital. Con "
                       "pocos, pasa mucho menos. Con no, nada de esto. Las enfermedades siguen además la opción Enfermedades comunes."))]
