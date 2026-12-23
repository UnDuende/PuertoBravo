"""Lo que pasa fuera mientras cumples condena (foro): tu pareja, tu banda, tus barrios y tus hijos.

Desde dentro no puedes defender un barrio ni quedar con nadie, y antes todo seguía bajando como si estuvieras en la calle:
sin barrios, la banda se disolvía esa misma medianoche, y a los pocos días sin señales tu pareja te dejaba sin decir por
qué. Con la opción «Lo tuyo mientras estás en la cárcel»:

- suave (la de serie): lo que baja cada día baja una parte, y nunca de un mínimo; los tuyos aguantan muchos de los barrios
  atacados; si te quedas sin barrios, o no llega para la paga, la banda te espera, y al salir tienes unos días para tomar uno;
- congelada: nada baja mientras estás dentro;
- dura: como en la calle, sin ayudas.

Con las tres, al salir se cuenta lo que ha pasado: tu pareja, quién sigue, quién se ha ido y los barrios perdidos. Y dentro
o fuera, tu pareja avisa antes de dejarte y dice por qué. Los números y las frases, en data/datos/vida_comun.json (sección
prision_fuera). Solo sin conexión: en un servidor no hay condenas que se cumplan así.
"""
import random

from .ajustes import Ajustes
from .familia import huecos
from .i18n import tr
from .justicia import dias_txt, lista_txt
from .menus import Dialogo
from .relaciones_comun import frase
from .subsistemas import Subsistema, registrar

GRADOS = ("suave", "congelada", "dura")

AJ = Ajustes("prision_fuera", {
    "baja_pct": 40, "suelo_pareja": 35, "suelo_lealtad": 30, "suelo_hijos": 35, "barrio_aguanta_pct": 65, "gracia_dias": 5,
    "aviso_ruptura": 40, "aviso_olvida": 48,
}, {
    "frases_barrio_aguanta": [tr("{banda} fue a por {barrio} sabiendo que estás dentro. Los tuyos lo han aguantado sin ti.")],
    "frases_banda_espera": [tr("No te queda ningún barrio, pero tu banda no se deshace: te esperan hasta que salgas.")],
    "frases_fiado": [tr("No llega para pagar a tu gente. Saben que estás dentro: esta vez te lo fían y no se marcha nadie.")],
    "frases_aviso": [tr("{n} te lo dice claro: «Así no podemos seguir. O cambia algo, o lo dejamos.» Llámale, queda o ten un detalle antes de que sea tarde.")],
    "frases_motivo_sin_noticias": [tr("Llevaba {dias} sin saber de ti.")],
    "frases_motivo_desgaste": [tr("Lo vuestro llevaba tiempo yendo a peor.")],
    "frases_pareja_sigue": [tr("{n} te ha esperado.")],
    "frases_pareja_enfriada": [tr("{n} te ha esperado, pero la distancia ha pesado: queda pronto con {el}.")],
    "frases_pareja_rota": [tr("{n} y tú ya no estáis juntos.")],
    "frases_todo_igual": [tr("Fuera, todo sigue como lo dejaste.")],
}, cero=("baja_pct", "suelo_pareja", "suelo_lealtad", "suelo_hijos", "barrio_aguanta_pct", "gracia_dias", "aviso_ruptura", "aviso_olvida"))


def grado(p):
    v = p.cfg["carcel_fuera"]
    return v if v in GRADOS else "suave"


def opciones(si_no, lista_p, D):
    return [lista_p("carcel_fuera", tr("Lo tuyo mientras estás en la cárcel"),
                    {"suave": tr("baja poco y te esperan"), "congelada": tr("se queda como estaba"), "dura": tr("sigue como en la calle")},
                    tr("Qué pasa con tu pareja, tu banda, tus barrios y tus hijos mientras cumples condena. Con baja poco y te esperan, que es lo de "
                       "serie, el cariño y la lealtad bajan menos cada día y no pasan de un mínimo, los tuyos aguantan muchos de los barrios que "
                       "atacan, y si te quedas sin ninguno tu banda te espera: al salir tienes unos días para tomar uno. Con se queda como estaba, "
                       "nada baja mientras estás dentro. Con sigue como en la calle, sin ayudas: puedes salir sin banda y sin pareja. Con las tres, "
                       "al salir te cuentan lo que ha pasado. Cuenta con el juicio y la cárcel activados. En un servidor en línea no está."),
                    depende=D("justicia_carcel"))]


def _n(v, serie=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return serie


@registrar
class PrisionFuera(Subsistema):
    nombre = "prision_fuera"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)
        eventos.escuchar("tiempo", self._tiempo)
        self.azar = random.Random()

    @property
    def st(self):
        return self.j.prision_fuera

    def protege(self):
        """¿Estás dentro y la opción ayuda?"""
        p = self.p
        return not p.en_servidor and grado(p) != "dura" and bool(p.jus_preso())

    def congelada(self):
        """¿Estás dentro y nada baja? Tampoco cae nadie de los tuyos defendiendo un barrio (reconquista.py)."""
        return self.protege() and grado(self.p) == "congelada"

    # ------------------------------------------------------------------ entrar, cada medianoche y salir
    def _foto(self):
        p, j = self.p, self.j
        f = {"dia": p.dia, "pareja": j.pareja, "afinidad": 0, "chispa": None, "gente": int(j.banda), "territorios": list(j.territorios),
             "banda": {str(x["id"]): x["n"] for x in p.banda_fichas()}, "lealtad": {str(x["id"]): int(x["lealtad"]) for x in p.banda_fichas()},
             "hijos": {str(h.get("id")): [_n(h.get("cuidado"), 50), _n(h.get("carino"), 50)] for h in p.fam_hijos()}}
        if j.pareja:
            f["afinidad"] = _n(p.relacion(j.pareja).get("afinidad"))
            clima = j.pareja_viva.climas.get(j.pareja)
            f["chispa"] = _n(clima.get("chispa"), 50) if isinstance(clima, dict) else None
        return f

    def entras(self):
        """Empieza la condena. De la prisión provisional a la condena no se empieza de nuevo."""
        if self.p.en_servidor or self.st.foto:
            return
        self.st.foto = self._foto()
        self.st.ayer = self._foto()
        self.st.aguantados, self.st.dichos, self.st.resumen, self.st.gracia = [], [], [], -1

    def sales(self, fuga=False):
        """Se acaba la condena: lo que ha pasado se cuenta en cuanto vuelves a la calle, y tu gente te da unos días."""
        if self.p.en_servidor or not self.st.foto:
            return
        self.st.resumen = self._resumen()
        if grado(self.p) != "dura":
            self.st.gracia = self.p.dia + AJ.entero("gracia_dias")
            if self.j.pareja and not fuga:                       # ya sabe que has salido: los días sin verte empiezan de nuevo
                self.p.relacion(self.j.pareja)["ultimo"] = self.p.dia
        self.st.foto, self.st.ayer, self.st.dichos = {}, {}, []

    def _suave(self, antes, ahora, suelo):
        """Lo que queda de una bajada con la opción: una parte, y sin pasar del mínimo (si ya estaba por debajo, no baja más)."""
        if ahora >= antes:
            return ahora
        if grado(self.p) == "congelada":
            return antes
        return max(min(antes, suelo), antes - (antes - ahora) * AJ("baja_pct") / 100.0)

    def _al_dia(self, dia=None):
        p, j = self.p, self.j
        if p.en_servidor:
            return
        if p.jus_preso():
            if not self.st.foto:                                 # una partida guardada en la cárcel con una versión anterior
                return self.entras()
            if grado(p) != "dura":
                self._suavizar()
            self.st.ayer = self._foto()
        self._avisar()

    def _suavizar(self):
        p, j, ayer = self.p, self.j, self.st.ayer
        if j.pareja and j.pareja == ayer.get("pareja"):
            r = p.relacion(j.pareja)
            r["afinidad"] = int(round(self._suave(_n(ayer.get("afinidad")), _n(r.get("afinidad")), AJ("suelo_pareja"))))
            clima = j.pareja_viva.climas.get(j.pareja)
            if isinstance(clima, dict) and ayer.get("chispa") is not None:
                clima["chispa"] = round(self._suave(ayer["chispa"], _n(clima.get("chispa"), 50), AJ("suelo_pareja")), 1)
        for f in p.banda_fichas():
            antes = ayer.get("lealtad", {}).get(str(f["id"]))
            if antes is not None:
                f["lealtad"] = int(round(self._suave(antes, int(f["lealtad"]), AJ("suelo_lealtad"))))
        for h in p.fam_hijos():
            antes = ayer.get("hijos", {}).get(str(h.get("id")))
            if antes:
                h["cuidado"] = self._suave(antes[0], _n(h.get("cuidado"), 50), AJ("suelo_hijos"))
                h["carino"] = self._suave(antes[1], _n(h.get("carino"), 50), AJ("suelo_hijos"))

    # ------------------------------------------------------------------ lo que preguntan los demás
    def _una_vez(self, clave):
        if clave in self.st.dichos:
            return
        self.st.dichos.append(clave)
        self.p.decir(AJ.frase(clave))

    def aguanta_pareja(self, pid):
        """Con la opción, nadie te deja por no verte mientras estás dentro (adultos.py)."""
        return self.protege()

    def aguanta_banda(self):
        """Sin barrios, ¿tu banda sigue? Mientras estás dentro y los días de después (sistemas.paga)."""
        if self.protege():
            self._una_vez("frases_banda_espera")
            return True
        return not self.p.en_servidor and self.p.dia <= int(self.st.gracia)

    def sin_recorte(self):
        """¿Se quedan los que ya no caben porque has perdido barrios? Dentro y los días de después."""
        return self.protege() or (not self.p.en_servidor and self.p.dia <= int(self.st.gracia))

    def fiado(self):
        """No llega para la paga: dentro, te lo fían."""
        if not self.protege():
            return False
        self._una_vez("frases_fiado")
        return True

    def aguanta_barrio(self, barrio, banda):
        """Vence un ataque a un barrio que no podías defender: ¿lo aguantan los tuyos? (sistemas.py y reconquista.py)"""
        if not self.protege() or (grado(self.p) == "suave" and (not self.j.banda or self.azar.random() * 100 >= AJ("barrio_aguanta_pct"))):
            return False
        from .sistemas import _nombre_barrio
        nombre = _nombre_barrio(self.p, barrio)[0]
        self.st.aguantados.append(nombre)
        self.p.son("barrio_defendido", cat="interfaz")
        self.p.decir(AJ.frase("frases_barrio_aguanta", banda=banda, barrio=nombre))
        return True

    # ------------------------------------------------------------------ que se sepa: antes de romper y al romper
    def _avisar(self):
        j = self.j
        if not j.pareja or not self.p.vida_sentimental():
            self.st.avisada = ""
            return
        pers = self.p.persona_social(j.pareja)
        af = _n(self.p.relacion(j.pareja).get("afinidad"), 50)
        if af >= AJ("aviso_olvida"):
            self.st.avisada = ""
        elif af < AJ("aviso_ruptura") and self.st.avisada != j.pareja and pers and not self.protege():
            self.st.avisada = j.pareja
            self.p.son("afinidad_baja", cat="interfaz")
            self.p.decir(frase(AJ.lista("frases_aviso"), pers))

    def motivo_ruptura(self, r):
        """Por qué te deja quien se cansa: lo que llevaba sin saber de ti, o que lo vuestro iba mal."""
        dias = int(self.p.dia - _n(r.get("ultimo"), self.p.dia))
        return huecos(AJ.frase("frases_motivo_sin_noticias", dias=dias_txt(dias)) if dias >= 3 else AJ.frase("frases_motivo_desgaste"))

    # ------------------------------------------------------------------ el resumen
    def _resumen(self):
        p, j, foto = self.p, self.j, self.st.foto
        partes = []
        pid = foto.get("pareja")
        pers = p.persona_social(pid) if pid else None
        if pers:
            baja = _n(foto.get("afinidad")) - _n(p.relacion(pid).get("afinidad"))
            clave = "frases_pareja_rota" if j.pareja != pid else "frases_pareja_enfriada" if baja >= 10 else "frases_pareja_sigue"
            partes.append(frase(AJ.lista(clave), pers))
        antes = foto.get("banda") or {}
        if antes:
            ahora = {str(f["id"]) for f in p.banda_fichas()}
            fuera = [n for i, n in antes.items() if i not in ahora]
            siguen = len(antes) - len(fuera)
            nombre = j.banda_nombre or tr("tu banda")
            if not j.banda:
                partes.append(tr("Tu banda se ha deshecho: erais {n}.").format(n=len(antes)))
            elif not fuera:
                partes.append(tr("En {banda} no falta nadie: siguen los {n}.").format(banda=nombre, n=siguen) if siguen != 1
                              else tr("En {banda} no falta nadie.").format(banda=nombre))
            else:
                partes.append(tr("De {banda} siguen {n}. Ya no están: {fuera}.").format(banda=nombre, n=siguen, fuera=lista_txt(fuera[:6]))
                              if len(fuera) <= 6 else tr("De {banda} siguen {n} y se han ido {k}.").format(banda=nombre, n=siguen, k=len(fuera)))
        partes += self._resumen_barrios(foto)
        if not partes:                                           # ni pareja, ni banda, ni barrios: una frase, sin escena que parar
            return [AJ.frase("frases_todo_igual")]
        dias = max(0, p.dia - int(_n(foto.get("dia"), p.dia)))
        return [tr("Has estado dentro {dias}. Esto es lo que ha pasado fuera.").format(dias=dias_txt(dias)) if dias else tr("Has estado dentro menos de un día.")] + partes

    def _resumen_barrios(self, foto):
        from .sistemas import _nombre_barrio
        j, partes = self.j, []
        perdidos = [_nombre_barrio(self.p, b)[0] for b in foto.get("territorios") or [] if b not in j.territorios]
        if perdidos:
            partes.append(tr("Has perdido {barrios}.").format(barrios=lista_txt(perdidos)))
        elif foto.get("territorios"):
            partes.append(tr("Conservas todos tus barrios."))
        aguantados = [x for x in dict.fromkeys(self.st.aguantados) if x not in perdidos]
        if aguantados:
            partes.append(tr("Los tuyos defendieron sin ti {barrios}.").format(barrios=lista_txt(aguantados)))
        if j.banda and not j.territorios and grado(self.p) != "dura":
            partes.append(tr("Sin barrios, tu gente te espera {dias}: toma uno antes, en el móvil, en Territorios.").format(dias=dias_txt(AJ.entero("gracia_dias"))))
        return partes

    def _tiempo(self, minutos=0, dt=0.0):
        lineas = self.st.resumen
        if not lineas or self.p.app.pila[-1] is not self.p or self.p.jus_preso():
            return
        self.st.resumen = []
        if self.j.estrellas or len(lineas) == 1:                 # te has fugado y te persiguen, o no hay nada que contar: se dice, sin parar el juego
            self.p.decir(" ".join(lineas))
        else:
            self.p.app.abrir(Dialogo(self.p.app, [(tr("Lo de fuera"), t) for t in lineas]))
