"""Las coaliciones de bandas: cuantos más barrios dominas, más bandas rivales se alían entre ellas para quitártelos o para
asaltar tus sedes, y en esos asaltos a gran escala puedes llamar a más de los tuyos que de costumbre (propuesta del foro).

- Con pocos barrios, todo como siempre: la reconquista prepara asaltos de una banda, y a veces de dos aliadas.
- Desde unos cuantos barrios (minimo_barrios), cada asalto que se prepara puede ser una coalición: tantas bandas como
  digan los datos por cada tramo de barrios (de serie, tres por cada diez), y más probable cuantos más tengas. Solo entran
  las bandas que operan en la localidad del barrio (gente.activa_en), que no estén en tregua ni pagándote tributo.
- Una coalición de varias bandas es un asalto a gran escala: trae una oleada más, se avisa como tal y, mientras dura, al
  llamar a los tuyos acuden más de los que caben de costumbre, también los que estaban con otras tareas.
- Las sedes de tu banda también: el asalto a una sede puede venir de varias bandas a la vez, con más fuerza y más gente.
- Con un pacto de no agresión de la asociación de bandas (asociacion_bandas.py) en vigor, no se forman coaliciones.

Opciones «coaliciones_bandas» (raras, normales, frecuentes o no) y «llamada_excepcional» (Opciones, Tu banda, tu armero y
tu taller). Los números y las frases, en evolucion.json (sección coaliciones_bandas) y en el editor. Subsistema
p.sis.coaliciones, sin estado propio: lo que prepara va en el asalto de la reconquista (j.reconquista) o en el de la sede
(j.sedes). Se engancha con una línea donde se decide: reconquista._rec_planear, sedes_banda._al_dia y sistemas.llamar.
Solo sin conexión.
"""
import random

from .ajustes import Ajustes
from .i18n import tr
from .subsistemas import Subsistema, registrar

AJ = Ajustes("coaliciones_bandas", {
    "minimo_barrios": 6, "barrios_tramo": 10, "bandas_tramo": 3, "prob_base": 25, "prob_por_barrio": 3, "prob_max": 85,
    "raras_pct": 50, "frecuentes_pct": 160, "gran_bandas": 3, "oleadas_gran": 1, "llamada_extra": 4,
    "sede_minimo_barrios": 8, "sede_prob": 35, "sede_fuerza_pct": 45, "sede_enemigos": 2,
}, {
    "frases_coalicion": [tr("No es una banda: {bandas} se han aliado contra ti. Mandas en {barrios} barrios y eso les ha puesto de acuerdo. "
                            "Es un asalto a gran escala: esta vez, al llamar a los tuyos, acuden más de los que suelen caber."),
                         tr("Una coalición: {bandas} van juntas a por lo tuyo. Con {barrios} barrios eres demasiado grande para ellas solas. "
                            "Llama a tu gente: en un asalto así acuden más que de costumbre.")],
    "frases_llamada": [tr("Es un asalto a gran escala: vienen también los que estaban con otras tareas.")],
}, cero=("prob_base", "prob_por_barrio", "oleadas_gran", "llamada_extra", "sede_prob", "sede_fuerza_pct", "sede_enemigos"))
GRADOS = ("normales", "raras", "frecuentes", "no")


def nombres_y(nombres):
    """Los nombres de las bandas en una frase: «A», «A y B», «A, B y C»."""
    nombres = list(nombres)
    if len(nombres) <= 1:
        return "".join(nombres)
    return tr("{a} y {b}").format(a=", ".join(nombres[:-1]), b=nombres[-1])


@registrar
class Coaliciones(Subsistema):
    nombre = "coaliciones"

    def grado(self):
        try:
            v = self.p.cfg["coaliciones_bandas"]
        except (KeyError, TypeError, AttributeError):
            return "normales"
        return v if v in GRADOS else "normales"

    def activo(self):
        return self.grado() != "no" and not getattr(self.p, "en_servidor", False)

    def _no_agresion(self):
        asoc = getattr(getattr(self.p, "sis", None), "asociacion", None)
        return bool(asoc is not None and asoc.no_agresion())

    def tamano(self, barrios=None):
        """Cuántas bandas, como mucho, van juntas contra ti con esos barrios (tus territorios, sin decirlo)."""
        n = len(self.j.territorios) if barrios is None else int(barrios)
        if n < AJ("minimo_barrios"):
            return 1
        return max(2, int(round(n * AJ("bandas_tramo") / max(1.0, AJ("barrios_tramo")))))

    def probabilidad(self, barrios=None):
        """De cada cien asaltos que se preparan, cuántos son una coalición."""
        n = len(self.j.territorios) if barrios is None else int(barrios)
        if not self.activo() or n < AJ("minimo_barrios") or self._no_agresion():
            return 0.0
        g = self.grado()
        f = AJ("raras_pct") / 100.0 if g == "raras" else AJ("frecuentes_pct") / 100.0 if g == "frecuentes" else 1.0
        return min(AJ("prob_max"), (AJ("prob_base") + AJ("prob_por_barrio") * (n - AJ("minimo_barrios"))) * f)

    def formar(self, banda, otras, fuerza_de, azar=random):
        """reconquista._rec_planear: las bandas que se alían con `banda` en una coalición, o None si esta vez no la hay
        (entonces va como siempre, sola o con una aliada). `otras`: las que podrían; `fuerza_de(nombre)`: su fuerza."""
        cabe = self.tamano() - 1
        if cabe < 1 or not otras or azar.random() * 100 >= self.probabilidad():
            return None
        orden = sorted(otras, key=lambda n: fuerza_de(n) + azar.uniform(0, 15), reverse=True)
        return orden[:cabe]

    def es_gran(self, bandas):
        return self.activo() and len(bandas or []) >= max(2, AJ.entero("gran_bandas"))

    def oleadas_de_mas(self, bandas):
        return AJ.entero("oleadas_gran") if self.es_gran(bandas) else 0

    def aviso(self, bandas):
        """La frase de la coalición, o vacío si no lo es (reconquista: el aviso y el empiece del asalto)."""
        if not self.es_gran(bandas):
            return ""
        self.p.son("amenaza_barrio", cat="interfaz", vol=0.8)
        return AJ.frase("frases_coalicion", bandas=nombres_y(bandas), barrios=len(self.j.territorios))

    # ------------------------------------------------------------------ las sedes
    def contra_sede(self, rival, rivales, azar=random):
        """sedes_banda._al_dia: las bandas que van a por una sede (la primera, `rival`). Con muchos barrios, a veces varias."""
        n = len(self.j.territorios)
        if not self.activo() or self._no_agresion() or n < AJ("sede_minimo_barrios") or azar.random() * 100 >= AJ("sede_prob"):
            return [rival]
        otras = [b for b in rivales if b != rival and not self._en_tregua(b)]
        azar.shuffle(otras)
        return [rival] + otras[:max(0, self.tamano() - 1)]

    def _en_tregua(self, banda):
        p = self.p
        return bool(hasattr(p, "en_tregua") and p.en_tregua(banda)) or banda in (self.j.tributos or {})

    def fuerza_sede(self, n):
        """Por cuánto se multiplica la fuerza de un asalto a una sede de `n` bandas."""
        return 1.0 + max(0, int(n) - 1) * AJ("sede_fuerza_pct") / 100.0

    def enemigos_sede(self, n):
        return max(0, int(n) - 1) * AJ.entero("sede_enemigos")

    # ------------------------------------------------------------------ llamar a los tuyos
    def gran_asalto_ahora(self):
        """¿Hay ahora un asalto a gran escala contra lo tuyo (un barrio o una sede)?"""
        if not self.activo():
            return False
        p = self.p
        a = (getattr(self.j, "reconquista", None) or {}).get("asalto") if isinstance(getattr(self.j, "reconquista", None), dict) else None
        if a and a.get("estado") == "en_curso" and self.es_gran(a.get("bandas")):
            return True
        g = getattr(p, "guerra", None)
        if g and g.get("rec") and self.es_gran(g.get("bandas")):
            return True
        mision = getattr(p, "mision", None)
        return bool(mision and mision.get("id") == "defender_sede" and int(mision.get("coalicion", 1) or 1) >= max(2, AJ.entero("gran_bandas")))

    def llamada_extra(self):
        """sistemas.llamar: cuántos de los tuyos de más acuden ahora (0 si no hay un asalto a gran escala o con la opción apagada)."""
        try:
            si = bool(self.p.cfg["llamada_excepcional"])
        except (KeyError, TypeError, AttributeError):
            si = True
        return AJ.entero("llamada_extra") if si and self.gran_asalto_ahora() else 0


def opciones(lista_p, si_no, D):
    """Las opciones, en Tu banda, tu armero y tu taller (menus_opciones.py)."""
    return [
        lista_p("coaliciones_bandas", tr("Coaliciones de bandas contra ti"),
                {"normales": tr("normales"), "raras": tr("raras"), "frecuentes": tr("frecuentes"), "no": tr("no")},
                tr("Cuantos más barrios dominas, más bandas rivales se alían entre ellas para quitártelos o para asaltar tus sedes: de serie, unas tres "
                   "bandas por cada diez barrios, a partir de seis barrios, y más a menudo cuantos más tengas. Solo se alían las que operan en la "
                   "localidad del barrio y no tienen tregua contigo. Un asalto de una coalición es a gran escala: trae una oleada más y se avisa. "
                   "Con normales, que es lo de serie, lo que dicen los datos; con raras, la mitad; con frecuentes, bastante más; con no, cada banda va "
                   "sola o, como mucho, con una aliada, como siempre. Un pacto de no agresión de la asociación de bandas las para.")),
        si_no("llamada_excepcional", tr("Llamar a más de los tuyos en un asalto a gran escala"),
              tr("Con sí, que es lo de serie, mientras una coalición de bandas asalta un barrio o una sede tuya, al llamar a tu banda acuden más de los "
                 "que caben de costumbre (cuántos más, en los datos), también los que estaban vigilando, cobrando o con otra tarea. Con no, acuden los de "
                 "siempre."),
              depende=D("coaliciones_bandas", cuando=lambda c: c["coaliciones_bandas"] != "no")),
    ]
