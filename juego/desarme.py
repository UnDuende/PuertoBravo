"""Desarmar a quien te ataca (1.8.5, foro 976).

A pie y con los puños (sin arma en la mano, o con ella guardada con el 0), la E intenta quitarle el arma a quien te
ataca, si lo tienes a un par de metros. Sale o no según tu fuerza (tu forma física), lo que has peleado en el gimnasio
(los combates de boxeo y de artes marciales que has ganado) y cómo está el otro: si está cegado por el gas pimienta,
borracho o es un pandillero curtido. Si sale, te quedas su arma (con lo que tuviera cargado) y él suele echar a correr.
Si falla, te llevas un golpe, peor si lleva un arma blanca. Con un arma en la mano, la E atraca como siempre.

Quitarle el arma a quien te ataca es defenderte: no es delito. A los agentes no se les desarma.

La opción «desarmar» (Combate y dificultad): fácil, normal, difícil o no. Subsistema p.sis.desarme. Los números y las
frases están en los datos (vida_cotidiana.json, sección desarme) y en el editor de mods.
"""
import random

from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar

AJ = Ajustes("desarme", {
    "alcance": 2.4, "base_pct": 35, "fuerza_pct": 40, "combate_pct": 3, "combates_max": 10, "gas_pct": 35, "ebrio_pct": 10,
    "banda_pct": 10, "blanca_pct": 10, "facil": 1.5, "dificil": 0.6, "minimo_pct": 5, "maximo_pct": 90, "huye_pct": 55,
    "fallo_dano": 8, "fallo_blanca": 1.8, "espera": 1.5,
}, {
    "frases_ok": [tr("Le agarras la muñeca, se la retuerces y le quitas {arma}. Ahora es tuya."),
                  tr("Un golpe seco en el brazo y {arma} cae al suelo. La recoges antes que él.")],
    "frases_huye": [tr("{nombre} se queda sin nada en las manos y echa a correr.")],
    "frases_fallo": [tr("Intentas quitarle el arma, pero se zafa y te devuelve el golpe."),
                     tr("Te lanzas a por el arma y fallas: {nombre} se aparta y te alcanza.")],
    "frases_nadie": [tr("Nadie a tu alcance lleva un arma que quitarle.")],
    "frases_espera": [tr("Todavía estás recuperando el equilibrio.")],
}, cero=("gas_pct", "ebrio_pct", "banda_pct", "blanca_pct", "combate_pct", "fuerza_pct", "huye_pct", "fallo_dano", "minimo_pct"))

GRADOS = ("normal", "facil", "dificil", "no")


def grado(p):
    v = p.cfg["desarmar"]
    return v if v in GRADOS else "normal"


@registrar
class Desarme(Subsistema):
    nombre = "desarme"

    def __init__(self, p):
        super().__init__(p)
        self.t_listo = -99.0

    def objetivo(self):
        """Quien te ataca, a tu alcance y con un arma que quitarle; o None."""
        p, j = self.p, self.j
        if j.veh or grado(p) == "no" or p.arma()["id"] != "punos":
            return None
        cerca = [q for q in p.personas if not q.muerto and q.tipo not in ("policia", "aliado", "perro") and q.arma and q.arma != "punos"
                 and q.arma in p.armas_d and (q.hostil or getattr(q, "agresor", False) or q.estado == "ataca")
                 and q.dist(j.x, j.y) <= AJ("alcance")]
        return min(cerca, key=lambda q: q.dist(j.x, j.y)) if cerca else None

    def probabilidad(self, q):
        p, j = self.p, self.j
        pct = AJ("base_pct")
        try:
            pct += (p.vp_fuerza() - 1.0) * AJ("fuerza_pct")
        except Exception:
            pass
        ganados = j.stats.get("boxeo", 0) + j.stats.get("mma", 0)
        pct += min(AJ("combates_max"), ganados) * AJ("combate_pct")
        if getattr(q, "t_gas", 0) > 0:
            pct += AJ("gas_pct")
        if getattr(q, "ebrio", False):
            pct += AJ("ebrio_pct")
        if q.tipo == "banda":
            pct -= AJ("banda_pct")
        if p.armas_d[q.arma].get("tipo") == "cuerpo":
            pct -= AJ("blanca_pct")
        g = grado(p)
        if g == "facil":
            pct *= AJ("facil")
        elif g == "dificil":
            pct *= AJ("dificil")
        return max(AJ("minimo_pct"), min(AJ("maximo_pct"), pct))

    def intentar(self):
        """La E a pie con los puños. Devuelve True si había a quien desarmar (salga o no)."""
        p = self.p
        q = self.objetivo()
        if q is None:
            return False
        if p.t < self.t_listo:
            p.decir(AJ.frase("frases_espera"), True)
            return True
        self.t_listo = p.t + AJ("espera")
        arma = q.arma
        datos = p.armas_d[arma]
        if random.random() * 100 < self.probabilidad(q):
            q.arma = "punos"
            p.son("desarme", xy=(q.x, q.y), vol=0.8)
            self.j.stats["desarmes"] = self.j.stats.get("desarmes", 0) + 1
            t = AJ.frase("frases_ok", arma=datos["nombre"].lower(), nombre=q.nombre)
            if random.random() * 100 < AJ("huye_pct"):
                q.estado, q.hostil = "huye", False
                t += " " + AJ.frase("frases_huye", nombre=q.nombre)
            prueba = p.sis.policia_pruebas.al_desarmar(arma)      # de agente, a la bolsa de pruebas (policia_pruebas.py)
            p.decir(t + (" " + prueba if prueba else ""), True)
            if not prueba:
                p.dar_arma(arma, int(datos.get("cargador", 0) or 0))   # con lo que llevaba cargado
        else:
            p.son("golpe", xy=(q.x, q.y), vol=0.7)
            dano = AJ("fallo_dano") * (AJ("fallo_blanca") if datos.get("tipo") == "cuerpo" else 1.0)
            p.decir(AJ.frase("frases_fallo", nombre=q.nombre), True)
            p.danar_jugador(dano, q)
        return True


def opciones(lista_p, D):
    """La opción, en Combate y dificultad (menus_opciones.py)."""
    return [lista_p("desarmar", tr("Desarmar a quien te ataca"),
                    {"normal": tr("normal"), "facil": tr("fácil"), "dificil": tr("difícil"), "no": tr("no, como antes")},
                    tr("A pie y con los puños, sin arma en la mano o con ella guardada con el 0, la E intenta quitarle el arma a quien te ataca, si lo tienes a un par de metros. "
                       "Sale más a menudo cuanto más en forma estás y cuantos más combates de boxeo o de artes marciales has ganado en el gimnasio, y si el otro está cegado "
                       "por el gas pimienta o borracho; cuesta más con un pandillero o con un arma blanca. Si sale, te quedas su arma y suele huir; si falla, te llevas un golpe. "
                       "Defenderte así no es delito. A los agentes no se les desarma. Con un arma en la mano, la E atraca como siempre. Normal es lo de serie; "
                       "con no, la E con los puños no hace nada nuevo. Cámbialo con las flechas izquierda y derecha. Con el mando, el mismo botón que atracar."))]
