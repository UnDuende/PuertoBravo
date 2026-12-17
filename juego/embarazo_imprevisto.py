"""Un embarazo sin buscarlo (propuesta en GitHub).

Con «Tener hijos», el contenido para adultos y «Buscar un hijo en la noche con tu pareja» en «se decide en cada noche»,
antes de pasar la noche con tu pareja se elige si buscáis un hijo o usáis protección (menus_familia.antes_de_la_noche).
Con la opción «Embarazo sin buscarlo» se puede elegir también ir sin protección sin buscarlo: entonces hay una
probabilidad de embarazo (la de los datos), y con protección, casi ninguna. La noticia llega a medianoche y desde ahí todo
sigue como un embarazo buscado: las visitas, el parto y la crianza (familia.py).

Solo con una pareja con la que puede haber embarazo (un hombre y una mujer); con una pareja del mismo sexo no se pregunta,
y tener hijos sigue siendo por adopción o, entre dos mujeres, con el tratamiento. Si tu pareja no quiere hijos, prefiere
no arriesgarse. Nunca se cuenta nada de la noche: solo la decisión y, si llega, la noticia. Los porcentajes y las frases,
en data/datos/familia.json (sección familia). Solo sin conexión: en un servidor en línea no hay hijos.
"""
import random

from .familia import AJ, activo as familia_activa
from .subsistemas import Subsistema, registrar

GRADOS = ("normal", "poco", "mucho", "no")


def grado(p):
    v = p.cfg["embarazo_imprevisto"]
    return v if v in GRADOS else "normal"


def activo(p):
    """¿Se puede ir sin protección con riesgo? La opción, y que la noche ya pregunte si buscáis un hijo."""
    return grado(p) != "no" and familia_activa(p) and p.fam_por_noches()


def probabilidad(p, eleccion):
    """Por ciento de embarazo tras una noche «sin» protección o con «proteccion», según el grado de la opción."""
    base = AJ("imprevisto_sin_prob") if eleccion == "sin" else AJ("imprevisto_con_prob")
    g = grado(p)
    f = AJ("imprevisto_poco") if g == "poco" else AJ("imprevisto_mucho") if g == "mucho" else 1.0
    return max(0.0, min(100.0, float(base) * float(f)))


@registrar
class EmbarazoImprevisto(Subsistema):
    nombre = "embarazo_imprevisto"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    def apuntar(self, eleccion):
        """Tras una noche con tu pareja en la que no buscabais un hijo: «sin» protección o con «proteccion». A medianoche se sabe."""
        p = self.p
        if eleccion not in ("sin", "proteccion") or not activo(p) or not self.j.pareja:
            return
        p.fam()["imprevisto"] = {"pareja": self.j.pareja, "prob": probabilidad(p, eleccion)}

    def _al_dia(self, dia):
        p, j = self.p, self.j
        f = j.familia if isinstance(getattr(j, "familia", None), dict) else {}
        im = f.pop("imprevisto", None)
        if not isinstance(im, dict) or not activo(p) or im.get("pareja") != j.pareja:
            return
        pers = p.persona_social(im.get("pareja"))
        if pers is None or p.fam_motivo_no(pers):
            return
        quien = p.fam_quien_natural(pers)
        try:
            prob = float(im.get("prob", 0))
        except (TypeError, ValueError):
            prob = 0.0
        if quien is None or random.random() * 100 >= prob:
            return
        p.son("notificacion", cat="interfaz")
        p.decir(p.fam_concebir(quien, imprevisto=True))
