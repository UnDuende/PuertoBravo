"""Atacar a alguien de tu vida social tiene consecuencias (foro). Opción en Opciones, Vida, reputación y consecuencias:
«Si atacas a alguien de tu vida social»: con todo lo que pasa (de serie), sin muertes o como antes (no pasa nada).

Quien te lleva en su coche (llevar_conocido.py) o pasa a buscarte para una cita (recogida.py) va dentro de ese coche, o
del tuyo si conduce el tuyo. Si se lo atacas tú, a tiros, con granadas o embistiéndolo con otro vehículo:

- Si el coche revienta con esa persona dentro, muere de verdad: deja tu vida social (ya no sale en la lista, ni te
  llama, ni te recoge), se acaba lo vuestro (si vivíais juntos, también la convivencia; las quedadas, anuladas), la
  policía lo trata como un homicidio (con sus testigos, sus pruebas y los rumores de crimen_memoria.py) y tu ánimo se
  hunde. Con la opción «sin muertes», sale del coche malherida y es como si sobreviviera.
- Si sobrevive, se acaba la relación y te tiene miedo: no quiere saber nada de ti, ni te lleva, ni vuelve a recogerte,
  y a menudo te denuncia (la policía te busca como por una agresión que denuncia un testigo).

Vale igual si es un hombre o una mujer, y para protagonistas de los dos sexos. Hace falta la vida sentimental. En un
servidor en línea no hay vida social, así que tampoco esto. Los números y las frases, en data/datos/social_foro.json,
sección agresion_social; lo que se guarda, en j.agresion_social (estado_agresion_social.py).
"""
import random

from . import encuentros, familia
from .ajustes import Ajustes
from .entidades import Persona
from .i18n import tr
from .subsistemas import Subsistema, registrar

GRADOS = ("todo", "sin_muertes", "no")

AJ = Ajustes("agresion_social", {
    "culpa_segundos": 10, "embestir_metros": 8, "afinidad_herida": 60, "miedo_dias": 0, "denuncia_pct": 60, "denuncia_puntos": 2,
    "muerte_puntos": 4, "animo_muerte": 25, "animo_herida": 6,
}, {
    "frases_huye": [tr("{n} grita, pisa el acelerador y se aleja de ti a toda velocidad."),
                    tr("{n} se agacha en el asiento, mete la marcha y huye calle abajo sin mirar atrás.")],
    "frases_huye_a_pie": [tr("{n} sale del coche como puede, malherid{o}, y huye corriendo sin mirar atrás.")],
    "frases_muere": [tr("El coche de {n} revienta con {el} dentro. No ha tenido ninguna oportunidad."),
                     tr("Las llamas se tragan el coche con {n} dentro. Nadie sale.")],
    "frases_fin": [tr("Lo vuestro se ha acabado: {n} te tiene miedo y no quiere volver a verte.")],
    "frases_denuncia": [tr("{n} ha ido a la policía a denunciarte. Te buscan por la agresión.")],
    "frases_no_denuncia": [tr("{n} no se atreve a denunciarte, pero no quiere saber nada más de ti.")],
    "frases_rechazo": [tr("{n} te tiene miedo desde que le atacaste: no te coge el teléfono ni quiere verte.")],
}, cero=("culpa_segundos", "embestir_metros", "afinidad_herida", "miedo_dias", "denuncia_pct", "denuncia_puntos", "muerte_puntos",
         "animo_muerte", "animo_herida"))


def grado(p):
    v = p.cfg["agresion_conocidos"]
    return v if v in GRADOS else "todo"


def frase(k, pers, **kw):
    return familia.huecos(AJ.frase(k), None, n=pers.get("nombre", ""), o="a" if pers.get("genero") == "m" else "o",
                          el=tr("ella") if pers.get("genero") == "m" else tr("él"), **kw)


@registrar
class AgresionSocial(Subsistema):
    nombre = "agresion_social"

    def activo(self):
        p = self.p
        return grado(p) != "no" and not getattr(p, "en_servidor", False) and p.vida_sentimental()

    # ------------------------------------------------------------------ lo que se pregunta desde fuera
    def le_teme(self, pid):
        """¿Le atacaste y aún te tiene miedo?"""
        dia = self.j.agresion_social.miedo.get(pid)
        if dia is None:
            return False
        dias = AJ.entero("miedo_dias")
        return not dias or self.p.dia < int(dia) + dias

    def rechazo_txt(self, pid, pers):
        """La frase de por qué no quiere saber nada de ti, o cadena vacía."""
        return frase("frases_rechazo", pers) if pers is not None and self.le_teme(pid) else ""

    def ayuda_ficha(self):
        dias = AJ.entero("miedo_dias")
        return (tr("Le atacaste. Mientras te tenga miedo, no se puede hacer nada con esta persona: ni hablar, ni quedar, ni pedirle que te lleve.")
                + (" " + tr("Se le pasa a los {d} días.").format(d=dias) if dias else " " + tr("No se le va a pasar.")))

    # ------------------------------------------------------------------ el ataque
    def _culpa(self, v):
        """¿El golpe a ese coche es cosa tuya? Desde fuera de él: tu arma hace poco, o tu vehículo pegado al suyo."""
        p, j = self.p, self.j
        if j.veh is v:
            return False
        if p.t - getattr(p, "_t_ultimo_ataque", -999.0) < AJ("culpa_segundos"):
            return True
        return j.veh is not None and j.veh.dist(v.x, v.y) < AJ("embestir_metros")

    def al_danar_vehiculo(self, v):
        """combate.danar_vehiculo: si es el coche de alguien de tu vida social que va dentro, y se lo has hecho tú."""
        c = getattr(self.p, "chofer", None)
        if not c or c.get("veh") is not v or c.get("estado") == "espera" or not self.activo():
            return
        pid = c.get("conocido") or c.get("pareja")
        if not pid or not self._culpa(v):
            return
        pers = self.p.persona_social(pid)
        if pers is None:
            return
        if v.salud <= 0 or v.ardiendo >= 0:
            if grado(self.p) == "todo":
                self.muere(pid, pers, v)
            else:
                self.sobrevive(pid, pers, v, a_pie=True)
        elif not c.get("agredido"):
            c["agredido"] = True
            self.sobrevive(pid, pers, v)

    def _soltar_chofer(self, v, huye):
        """Deja de llevarte: con su coche, se va; si es el tuyo o está ardiendo, lo deja ahí."""
        p = self.p
        c = p.chofer
        if huye and not c.get("propio") and v.salud > 0 and v.ardiendo < 0:
            p.despedir_chofer(callar=True)                       # se lleva su coche
            return
        p.chofer = None
        v.con_chofer = False
        if getattr(v, "sirena", None) is not None:
            v.sirena.parar()
            v.sirena = None
        v.ocupado = False                                        # ya no va nadie dentro: el incendio no cuenta a otro ocupante (caos.py)
        if v.ia == "chofer":
            v.ia, v.vel = None, 0.0

    def _fin_relacion(self, pid, muerte=False):
        """Se acaba lo vuestro: si era tu pareja, como una ruptura (con la custodia de vuestros hijos, si sobrevive; si muere,
        se quedan contigo); si vivíais juntos, también la convivencia."""
        p, j = self.p, self.j
        r = p.relacion(pid)
        if j.convive == pid:
            p.fin_convivencia("sola", callar=True)
        if j.pareja == pid:
            j.pareja = ""
            if muerte:
                r["estado"], r["ruptura_dia"] = "ex", p.dia
            else:
                p.marcar_ruptura(r)
        r.pop("compromiso", None)
        q = encuentros.quedadas(p)
        q[:] = [x for x in q if x.get("con") != pid]
        if p.acompanante and p.acompanante.get("pid") == pid:
            p.acompanante = None
        return r

    def sobrevive(self, pid, pers, v, a_pie=False):
        p = self.p
        self._soltar_chofer(v, huye=not a_pie)
        r = self._fin_relacion(pid)
        r["afinidad"] = max(0, int(r.get("afinidad", 0)) - AJ.entero("afinidad_herida"))
        self.j.agresion_social.miedo[pid] = p.dia
        p.son("ruptura", cat="interfaz")
        p.cambiar_animo(-AJ.entero("animo_herida"))
        textos = [frase("frases_huye_a_pie" if a_pie else "frases_huye", pers), frase("frases_fin", pers)]
        if random.random() * 100 < AJ("denuncia_pct"):
            textos.append(frase("frases_denuncia", pers))
            p.delito(AJ("denuncia_puntos"), tr("agresión"), denuncia=True)
        else:
            textos.append(frase("frases_no_denuncia", pers))
        p.decir(" ".join(textos), True)

    def muere(self, pid, pers, v):
        p = self.p
        self._soltar_chofer(v, huye=False)
        self._fin_relacion(pid, muerte=True)
        st = self.j.agresion_social
        st.muertos[pid] = {"nombre": pers.get("nombre", ""), "dia": p.dia}
        st.miedo.pop(pid, None)
        self.j.stats["conocidos_muertos"] = self.j.stats.get("conocidos_muertos", 0) + 1
        victima = Persona("civil", v.x, v.y, pers.get("nombre", ""))
        victima.tono = 1.3 if pers.get("genero") == "m" else 0.9
        p.cm_suceso("homicidio", v.x, v.y, victima=victima)      # testigos, pruebas, rumores (crimen_memoria.py)
        p.aviso_ambulancia(v.x, v.y)
        p.delito(AJ("muerte_puntos"), tr("homicidio"))
        p.cambiar_animo(-AJ.entero("animo_muerte"))
        p.decir(frase("frases_muere", pers), True)

    def en_la_calle(self, pid, pers, muere=False):
        """Le has atacado a pie, al cruzártelo por la calle (gente_conocida.py). El delito, los testigos y la ambulancia los pone
        el combate, como con cualquiera; aquí, lo que queda de lo vuestro."""
        p = self.p
        r = self._fin_relacion(pid, muerte=muere)
        if muere:
            st = self.j.agresion_social
            st.muertos[pid] = {"nombre": pers.get("nombre", ""), "dia": p.dia}
            st.miedo.pop(pid, None)
            self.j.stats["conocidos_muertos"] = self.j.stats.get("conocidos_muertos", 0) + 1
        else:
            r["afinidad"] = max(0, int(r.get("afinidad", 0)) - AJ.entero("afinidad_herida"))
            self.j.agresion_social.miedo[pid] = p.dia
            p.son("ruptura", cat="interfaz")
        p.cambiar_animo(-AJ.entero("animo_muerte" if muere else "animo_herida"))


def opciones(lista_p, depende):
    """La opción, en Vida, reputación y consecuencias, con las demás de que te lleve alguien que conoces (menus_opciones.py)."""
    return [lista_p("agresion_conocidos", tr("Si atacas a alguien de tu vida social"),
                    {"todo": tr("tiene todas sus consecuencias"), "sin_muertes": tr("sin muertes"), "no": tr("no pasa nada, como antes")},
                    tr("Quien te lleva en su coche o pasa a buscarte va dentro de él. Si se lo atacas tú, a tiros, con granadas o embistiéndolo: con todas sus "
                       "consecuencias, que es lo de serie, si el coche revienta con esa persona dentro, muere de verdad: deja tu vida social, se acaba lo vuestro (y la "
                       "convivencia, si vivíais juntos) y la policía lo trata como un homicidio, con sus testigos. Si sobrevive, se acaba la relación, te tiene miedo, "
                       "ya no te lleva ni vuelve a recogerte, y a menudo te denuncia. Con sin muertes, siempre sale con vida, aunque sea con heridas, y lo demás es igual. "
                       "Con no pasa nada, sigue como si nada, como antes. Vale igual si es un hombre o una mujer. En un servidor en línea no hay vida social."),
                    depende=depende)]
