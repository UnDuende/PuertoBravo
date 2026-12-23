"""Las acciones de los sitios escritas en los datos: una opción más en el menú de un tipo de sitio, sin programar.

Un mod (o los datos de serie) dice en qué tipo de sitio sale, o en qué sitios, lo que cuesta, las horas que lleva, lo que se
dice y se oye, y lo que pasa, con las mismas condiciones y los mismos efectos que las reglas del mundo (reglas.py).

Nunca se repite sin límite: o es de una sola vez por partida, o hay que esperar unos días (uno como poco). Y el dinero que
puede dar tiene dos topes, por vez y por día entre todas las acciones (ajuste_reglas_mundo), que valen también para lo que
hagan al momento las reglas que esa acción ponga en marcha.

Al hacerla se lanza el evento público accion_lugar, que una regla puede escuchar. Las acciones están en reglas_mundo.json
(sección acciones_lugar) y en los mods. Opción «Acciones de los datos y los mods en los sitios» (Opciones, Vida, reputación y
consecuencias). Subsistema p.sis.acciones_lugar; lo suyo, en j.acciones_lugar. El menú lo juntan oficios_jugados.extras.
"""
from . import contenido, genero
from .formato import euros
from .i18n import tr
from .menus import Opcion
from .subsistemas import Subsistema, registrar
from .sucesos_fases import AJ

_DATOS = {"acciones": []}


def _num(v, serie=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return serie


def configurar(d):
    _DATOS["acciones"] = [a for a in d.get("acciones_lugar") or [] if isinstance(a, dict) and a.get("id") and a.get("texto") and (a.get("tipo") or a.get("lugares"))]


def acciones():
    return _DATOS["acciones"]


def dias_txt(n):
    return tr("un día") if n == 1 else tr("{n} días").format(n=n)


def da_dinero(a):
    """Lo que da esta acción en mano o en el banco, según sus efectos, antes de los topes."""
    return sum(max(0, int(_num(e.get("valor")))) for e in a.get("hacer") or [] if isinstance(e, dict) and e.get("que") in ("dinero", "banco"))


@registrar
class AccionesLugar(Subsistema):
    nombre = "acciones_lugar"

    def st(self):
        return self.j.acciones_lugar

    def activo(self):
        return bool(self.p.cfg["acciones_lugar"]) and contenido.permite(self.p, "acciones_lugar")

    # ------------------------------------------------------------------ cuándo se puede
    @staticmethod
    def una_vez(a):
        return a.get("frecuencia") == "una_vez"

    @staticmethod
    def espera(a):
        """Los días entre una vez y otra: uno como poco, digan lo que digan los datos."""
        return max(1, int(_num(a.get("espera_dias"), 1)))

    @staticmethod
    def precio(a):
        return max(0, int(_num(a.get("precio"))))

    @staticmethod
    def horas(a):
        return max(0.0, min(24.0, _num(a.get("horas"))))

    def de_aqui(self, a, l):
        lugares = a.get("lugares") or []
        return l.id in lugares if lugares else a.get("tipo") == l.tipo

    def cumple(self, a):
        return all(self.p.sis.reglas.cumple(c, {}) for c in a.get("si") or [])

    def faltan(self, a):
        """Los días que quedan para poder hacerla otra vez."""
        ultima = self.st().ultima.get(str(a["id"]))
        return 0 if ultima is None else max(0, int(ultima) + self.espera(a) - int(self.p.dia))

    def queda_hoy(self):
        """El dinero que aún pueden darte hoy entre todas las acciones."""
        hoy = self.st().hoy
        dado = int(_num(hoy.get("euros"))) if hoy.get("dia") == self.p.dia else 0
        return max(0, AJ.entero("acciones_tope_dia") - dado)

    # ------------------------------------------------------------------ en el menú del sitio
    def opciones_lugar(self, l):
        if l is None or not self.activo():
            return []
        out = []
        for a in acciones():
            if not self.de_aqui(a, l) or (self.una_vez(a) and self.st().veces.get(str(a["id"]))):
                continue
            if not a.get("motivo") and not self.cumple(a):       # sin un motivo que decir, ni sale
                continue
            out.append(Opcion(lambda a=a: self.texto(a), lambda a=a: self.hacer(a, l), callado=True, ayuda=self.ayuda(a)))
        return out

    def texto(self, a):
        t = str(a["texto"])
        if not self.cumple(a):
            return tr("{accion}. {motivo}").format(accion=t, motivo=a.get("motivo") or tr("Ahora no se puede"))
        if self.faltan(a):
            return tr("{accion}. Otra vez dentro de {dias}").format(accion=t, dias=dias_txt(self.faltan(a)))
        return tr("{accion}: {precio}").format(accion=t, precio=euros(self.precio(a))) if self.precio(a) else t

    def ayuda(self, a):
        partes = [str(a["ayuda"])] if a.get("ayuda") else []
        if self.precio(a):
            partes.append(tr("Cuesta {precio}.").format(precio=euros(self.precio(a))))
        if self.horas(a):
            h = self.horas(a)
            partes.append(tr("Lleva una hora.") if h == 1 else tr("Lleva {h} horas.").format(h=f"{h:g}".replace(".", ",")))
        if self.una_vez(a):
            partes.append(tr("Solo se puede una vez."))
        else:
            partes.append(tr("Se puede una vez al día.") if self.espera(a) == 1 else tr("Se puede una vez cada {dias}.").format(dias=dias_txt(self.espera(a))))
        return " ".join(partes)

    # ------------------------------------------------------------------ hacerla
    def _no(self, texto):
        self.p.app.son("error")
        self.p.app.decir(texto, True)
        return False

    def hacer(self, a, l):
        """Hace la acción en ese sitio: cobra, pasa el tiempo, suena, se dice y pasa lo que diga. Devuelve si se ha hecho."""
        p, st, aid = self.p, self.st(), str(a["id"])
        if not self.cumple(a) or (self.una_vez(a) and st.veces.get(aid)):
            return self._no(str(a.get("motivo") or tr("Ahora no se puede")) + ".")
        if self.faltan(a):
            return self._no(AJ.frase("frases_hecha", dias=dias_txt(self.faltan(a))))
        tope = min(AJ.entero("accion_tope"), self.queda_hoy())
        if tope < min(da_dinero(a), AJ.entero("accion_tope")):   # si no va a cobrar lo suyo, se dice antes de pagar nada
            return self._no(AJ.frase("frases_tope"))
        if self.precio(a) and not p.pagar_sin_fiar(self.precio(a)):
            return False
        st.ultima[aid] = int(p.dia)
        st.veces[aid] = int(st.veces.get(aid, 0)) + 1
        if self.horas(a):
            p.pasar_horas(self.horas(a))
        p.son(str(a.get("sonido") or "menu_ok"), cat="interfaz")
        p.decir(genero.resolver(str(a.get("mensaje") or tr("Hecho."))), True)
        dado = p.sis.reglas.hacer_con_tope(a.get("hacer"), tope, dict(accion=aid, lugar=l.id, tipo=l.tipo))
        st.hoy = {"dia": p.dia, "euros": AJ.entero("acciones_tope_dia") - self.queda_hoy() + dado}
        return True


def opciones(si_no, lista_p, D):
    return [si_no("acciones_lugar", tr("Acciones de los datos y los mods en los sitios"),
                  tr("Con sí, que es lo de serie, en el menú de algunos sitios salen acciones escritas en los datos o en los mods que tengas: vacunarte contra la gripe cuando hay un "
                     "brote, repartir garrafas de agua en una sequía, o lo que traiga un mod. Cada una dice con F1 lo que cuesta, lo que lleva y cada cuánto se puede hacer. Con "
                     "no, no sale ninguna."))]
