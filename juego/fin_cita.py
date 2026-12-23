"""Cómo acaba una cita (foro): al terminar el plan, en vez de que la otra persona desaparezca sin decir nada, eliges si
seguís juntos, si la acompañas o si os despedís, según cómo haya ido, y siempre se dice cómo se va.

- Cómo ha ido: bien si era un plan de los suyos o ibas a su gusto; mal si ibas sin ducharte o te busca la policía; y si no,
  regular. Si ha ido mal prefiere irse, y si ha ido regular solo sigue contigo quien ya te tiene aprecio.
- Seguir juntos: el paseo de siempre (sistemas.empezar_paseo), o el que ya llevabais, un rato más.
- Acompañarla: vais juntos a su sitio, con el GPS puesto; al llegar os acerca un poco. Si vive contigo, a casa.
- Despediros: se dice en qué se va, de día o de noche.

Opción «Al acabar una cita»: elegir (la de serie), avisar (sin menú: se despide y se dice cómo se va) o no (como antes). Los
números y las frases, en data/datos/vida_comun.json (sección fin_cita). En un servidor, como antes.
"""
import random

from . import encuentros
from .ajustes import Ajustes
from .familia import huecos
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

GRADOS = ("elegir", "avisar", "no")

AJ = Ajustes("fin_cita", {"seguir_minutos": 150, "seguir_afinidad": 30, "acompanar_afinidad": 50, "acompanar_suma": 3, "acompanar_minutos": 180}, {
    "frases_bien": [tr("{n} no tiene ninguna prisa por irse."), tr("Ninguno de los dos mira la hora.")],
    "frases_regular": [tr("El plan ya no da más de sí, y {n} espera a ver qué propones.")],
    "frases_mal": [tr("{n} mira la hora por tercera vez.")],
    "frases_no_sigue": [tr("«Hoy no, de verdad», dice {n}. «Mejor me voy.»")],
    "frases_no_acompanas": [tr("«Gracias, prefiero ir a mi aire», te dice {n}.")],
    "frases_seguir": [tr("«Un rato más», dice {n}, y se viene contigo.")],
    "frases_adios_bien": [tr("{n} te da un beso y se va {medio}. Se vuelve dos veces a mirarte.")],
    "frases_adios_regular": [tr("{n} se despide con un abrazo y se va {medio}.")],
    "frases_adios_mal": [tr("{n} se despide deprisa y se va {medio}.")],
    "frases_se_queda": [tr("Os despedís, y {n} se queda en {lugar}.")],
    "frases_a_casa": [tr("Os despedís hasta luego: {n} se vuelve a vuestra casa {medio}.")],
    "frases_llegais": [tr("Dejas a {n} en {lugar}. «Gracias por acompañarme», te dice, y espera en la puerta a que te vayas.")],
    "medios_dia": [tr("andando"), tr("en autobús"), tr("en taxi")],
    "medios_noche": [tr("en taxi"), tr("en el último autobús")],
}, cero=("acompanar_suma", "seguir_afinidad", "acompanar_afinidad"))


def grado(p):
    v = p.cfg["fin_cita"]
    return v if v in GRADOS else "elegir"


def opciones(si_no, lista_p, D):
    return [lista_p("fin_cita", tr("Al acabar una cita"),
                    {"elegir": tr("elegir qué hacéis"), "avisar": tr("solo decir cómo se va"), "no": tr("sin decir nada")},
                    tr("Con elegir qué hacéis, que es lo de serie, al terminar el plan eliges entre seguir juntos, acompañar a la otra persona o despediros. "
                       "Depende de cómo haya ido: si ha ido mal, puede preferir irse. Con solo decir cómo se va, no hay menú: se despide y te dice en qué se va. "
                       "Con sin decir nada, como antes. En un servidor en línea no está."),
                    depende=D("adultos", "pareja_familiar", cuando=lambda c: c["adultos"] or c["pareja_familiar"], cadena=False))]


@registrar
class FinCita(Subsistema):
    nombre = "fin_cita"

    def medio(self):
        """En qué se va: de noche, nadie se va andando."""
        return random.choice(AJ.lista("medios_noche" if self.p.es_noche() else "medios_dia"))

    def al_acabar(self, pers, lugar, bien):
        """Se ha contado la cita: qué hacéis ahora. `bien`: el plan era de los suyos o ibas a su gusto."""
        p = self.p
        if p.en_servidor or grado(p) == "no":
            return
        como = "mal" if p.sucio() or p.j.estrellas else "bien" if bien else "regular"
        a = p.acompanante
        if a and a["pid"] != pers["id"]:                         # ibas con otra persona: esta se va
            return self._adios(pers, lugar, como)
        if grado(p) == "avisar":
            return None if a else self._adios(pers, lugar, como)
        base = encuentros.base(p, pers)
        vive = p.j.convive == pers["id"]
        if vive:
            base = p.lug(p.j.convive_casa) or base
        cerca = base is not None and base.mapa == p.mundo.id and (lugar is None or base.id != lugar.id)

        def elige(f):
            def hacer():
                p.app.cerrar(m)
                f()
            return hacer
        ops = [Opcion(tr("Seguir juntos un rato"), elige(lambda: self._seguir(pers, lugar, como)),
                      ayuda=tr("Se viene contigo adonde quieras, como en un paseo. Si no ha ido bien, puede decir que no."))]
        if cerca:
            ops.append(Opcion(tr("Volver a casa juntos: {lugar}").format(lugar=base.nombre) if vive
                              else tr("Acompañar a {n}: {lugar}").format(n=pers["nombre"], lugar=base.nombre), elige(lambda: self._acompanar(pers, base, lugar, como, vive)),
                              ayuda=tr("Vais juntos y el GPS te lleva. Al llegar, el detalle os acerca un poco.")))
        ops.append(Opcion(tr("Despediros aquí"), elige(lambda: self._adios(pers, lugar, como)), ayuda=tr("La cita acaba y se dice cómo se va.")))
        m = Menu(p.app, huecos(AJ.frase("frases_" + como), pers) + " " + tr("¿Qué hacéis?"), ops, escapable=False)      # sin Escape: el que salta la escena no decide por ti
        p.app.abrir(m)
        return None

    def _quiere(self, pers, como, minimo):
        af = int(self.p.relacion(pers["id"]).get("afinidad", 0))
        return como == "bien" or (como == "regular" and (af >= AJ(minimo) or self.p.j.pareja == pers["id"]))

    def _juntos(self, pers, minutos):
        """Se viene contigo, o sigue el paseo que ya llevabais, un rato más. True si va contigo."""
        from . import sistemas                                   # sistemas importa encuentros y suenos en su cabecera
        p = self.p
        if not p.acompanante:
            sistemas.empezar_paseo(p, pers, noche=True)
        a = p.acompanante
        if a:
            a["hasta"] = max(a["hasta"], p.dia * 1440 + p.reloj + minutos)
        return a

    def _seguir(self, pers, lugar, como):
        p = self.p
        p._a_la_partida()
        if not self._quiere(pers, como, "seguir_afinidad"):
            p.decir(huecos(AJ.frase("frases_no_sigue"), pers))
            return self._adios(pers, lugar, como)
        p.decir(huecos(AJ.frase("frases_seguir"), pers))
        self._juntos(pers, AJ.entero("seguir_minutos"))
        return None

    def _acompanar(self, pers, base, lugar, como, vive):
        p = self.p
        p._a_la_partida()
        if not vive and not self._quiere(pers, como, "acompanar_afinidad"):
            p.decir(huecos(AJ.frase("frases_no_acompanas"), pers))
            return self._adios(pers, lugar, como)
        a = self._juntos(pers, AJ.entero("acompanar_minutos"))
        if a:
            a["acompanas"] = base.id
            p.gps_a_lugar(base)
        return None

    def llegais(self, lugar):
        """Entras con tu acompañante (sistemas.visita_con_acompanante): ¿era adonde la acompañabas? True si ya se ha despedido."""
        from . import sistemas
        p, a = self.p, self.p.acompanante
        if not a or a.get("acompanas") != lugar.id:
            return False
        a["acompanas"] = None
        p.sumar_afinidad(a["pid"], AJ.entero("acompanar_suma"))
        if p.j.convive == a["pid"] and p.j.convive_casa == lugar.id:
            a["metros"] = max(a["metros"], 61.0)                 # entráis juntos en casa: lo cuenta el paseo de siempre
            return False
        p.son("afinidad_sube", cat="interfaz")
        sistemas.terminar_paseo(p, huecos(AJ.frase("frases_llegais"), p.persona_social(a["pid"]) or a, lugar=lugar.nombre))
        return True

    def _adios(self, pers, lugar, como):
        from . import sistemas
        p = self.p
        base = encuentros.base(p, pers)
        if p.j.convive == pers["id"]:
            t = huecos(AJ.frase("frases_a_casa"), pers, medio=self.medio())
        elif base is not None and lugar is not None and base.id == lugar.id:
            t = huecos(AJ.frase("frases_se_queda"), pers, lugar=lugar.nombre)
        else:
            t = huecos(AJ.frase("frases_adios_" + como), pers, medio=self.medio())
        p.son("puerta_salir", cat="interfaz", vol=0.6)
        if p.acompanante and p.acompanante["pid"] == pers["id"]:
            sistemas.terminar_paseo(p, t, callar=True)
        else:
            p.decir(t)

    def se_va_txt(self):
        """Lo que se añade cuando acaba un paseo en plena calle: en qué se va."""
        return " " + tr("Se va {medio}.").format(medio=self.medio()) if not self.p.en_servidor and grado(self.p) != "no" else ""
