"""Lo dura que es la policía cuando te dispara: su puntería, su daño y lo seguido que dispara, con grados.

Es un subsistema (p.sis.policia_dureza) al que llama el combate (combate.py) cada vez que un agente te dispara. Con la
opción «Lo dura que es la policía» en lo de serie no cambia nada. Más suave, aciertan menos y hacen menos daño; dura o
implacable, aciertan más, hacen más daño, disparan más seguido y pierden menos puntería con la distancia, y además cada
nivel de búsqueda desde el tercero lo endurece un poco más: con cinco estrellas, pasearse por el tiroteo es buscarse la
muerte. Es aparte de la Dificultad, que cambia el daño que te hace todo.

En un servidor en línea no cuenta: allí la policía la lleva el servidor. Los números, en vida.json, sección
policia_dureza.
"""
from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar

GRADOS = ("suave", "normal", "dura", "implacable")

AJ = Ajustes("policia_dureza", {
    # por ciento de lo de serie: la puntería, el daño y el tiempo entre disparos
    "punteria_suave": 70, "punteria_dura": 130, "punteria_implacable": 160,
    "dano_suave": 70, "dano_dura": 135, "dano_implacable": 175,
    "cadencia_suave": 125, "cadencia_dura": 80, "cadencia_implacable": 65,
    # lo que pierden de puntería con la distancia, por ciento al máximo alcance (lo de serie, 60)
    "caida_suave": 70, "caida_normal": 60, "caida_dura": 40, "caida_implacable": 25,
    # desde qué nivel de búsqueda, y cuánto más por cada nivel, con dura e implacable
    "nivel_desde": 3, "nivel_punteria_dura": 10, "nivel_dano_dura": 15, "nivel_punteria_implacable": 15, "nivel_dano_implacable": 25,
    "punteria_tope": 95,
}, cero=("caida_suave", "caida_normal", "caida_dura", "caida_implacable", "nivel_punteria_dura", "nivel_dano_dura",
         "nivel_punteria_implacable", "nivel_dano_implacable"))


def opciones(lista_p, con_policia):
    """La opción de Opciones, con las de la policía que te persigue."""
    return [
        lista_p("policia_dureza", tr("Lo dura que es la policía cuando te dispara"),
                {"suave": tr("más suave"), "normal": tr("normal"), "dura": tr("dura"), "implacable": tr("implacable")},
                tr("Cuánto te acierta la policía y cuánto daño te hace cuando ya te dispara. Con normal, que es lo de serie, como siempre. Con más suave, aciertan un {ps} "
                   "por ciento de lo normal y hacen un {ds} por ciento del daño. Con dura, aciertan un {pd} por ciento, hacen un {dd} por ciento del daño, disparan más "
                   "seguido y de lejos fallan menos; y desde el nivel de búsqueda {n}, cada nivel suma un {npd} por ciento más de puntería y un {ndd} de daño. "
                   "Con implacable, más aún: un {pi} por ciento de puntería y un {di} de daño, y {npi} y {ndi} más por cada nivel: con cinco estrellas, "
                   "quedarte al descubierto en pleno tiroteo es la muerte. Agacharte, ponerte a cubierto o ir en un vehículo siguen ayudando igual. "
                   "Es aparte de la Dificultad, que cambia el daño que te hace todo. Las cifras se cambian en el editor de mods. "
                   "En un servidor en línea no cuenta: allí la policía la lleva el servidor.").format(
                    ps=AJ.entero("punteria_suave"), ds=AJ.entero("dano_suave"), pd=AJ.entero("punteria_dura"), dd=AJ.entero("dano_dura"),
                    n=AJ.entero("nivel_desde"), npd=AJ.entero("nivel_punteria_dura"), ndd=AJ.entero("nivel_dano_dura"),
                    pi=AJ.entero("punteria_implacable"), di=AJ.entero("dano_implacable"), npi=AJ.entero("nivel_punteria_implacable"),
                    ndi=AJ.entero("nivel_dano_implacable")),
                depende=con_policia),
    ]


@registrar
class PoliciaDureza(Subsistema):
    nombre = "policia_dureza"

    def grado(self):
        """El grado que vale ahora: el de Opciones, o normal en un servidor en línea."""
        p = self.p
        g = p.cfg["policia_dureza"]
        if getattr(p, "en_servidor", False) or g not in GRADOS:
            return "normal"
        return g

    def _cuenta(self, e):
        return getattr(e, "tipo", "") == "policia" and self.grado() != "normal"

    def _por_nivel(self, clave):
        """Lo que suma cada nivel de búsqueda desde el nivel de partida, por uno (0,1 es un 10 por ciento)."""
        g = self.grado()
        if g not in ("dura", "implacable"):
            return 0.0
        niveles = max(0, int(self.j.estrellas or 0) - AJ.entero("nivel_desde") + 1)
        return niveles * AJ("nivel_" + clave + "_" + g) / 100.0

    def punteria(self, e):
        """Por cuánto se multiplica la puntería del agente e."""
        if not self._cuenta(e):
            return 1.0
        return AJ("punteria_" + self.grado()) / 100.0 + self._por_nivel("punteria")

    def tope(self, prob, e):
        """La probabilidad de acertar, con su tope (no aciertan siempre)."""
        if not self._cuenta(e):
            return prob
        return min(prob, AJ("punteria_tope") / 100.0)

    def dano(self, e):
        """Por cuánto se multiplica el daño de su disparo."""
        if not self._cuenta(e):
            return 1.0
        return AJ("dano_" + self.grado()) / 100.0 + self._por_nivel("dano")

    def cadencia(self, e):
        """Por cuánto se multiplica el tiempo entre sus disparos (menos de 1, dispara más seguido)."""
        if not self._cuenta(e):
            return 1.0
        return max(0.2, AJ("cadencia_" + self.grado()) / 100.0)

    def caida(self, e):
        """Lo que pierde de puntería a su máximo alcance, de 0 a 1 (lo de siempre, 0,6)."""
        if getattr(e, "tipo", "") != "policia":
            return 0.6
        return max(0.0, min(1.0, AJ("caida_" + self.grado()) / 100.0))
