"""Rastreo de piezas y perro de caza (1.8.8): seguir huellas antes de salir al coto.

- En el menú del coto aparece «Rastrear una pieza»: se elige una presa legal (no protegida, en temporada y
  de ese mapa) y se sigue el rastro a pie o alquilando el perro del coto. Cuesta horas y puede fracasar.
- Si el rastro tiene éxito, la próxima salida a cazar de ese día empieza con esa presa localizada y más cerca
  (ventaja de un solo uso); si se cambia de día o la presa deja de ser legal, la ventaja caduca.
- Se puede apagar con la opción «Rastreo de caza y perro del coto» y respeta la capacidad «vida» en servidores.
"""
import random

from . import contenido
from . import ocio
from .ajustes import Ajustes
from .estado_rastreo_caza import EstadoRastreo
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AZAR = random.Random()

AJ = Ajustes("rastreo_caza", {
    "rastreo_horas": 1.0,
    "rastreo_prob": 55,
    "rastreo_perro": 25,
    "rastreo_precio_perro": 20,
    "rastreo_punteria": 3,
    "rastreo_cerca": 70,
    "rastreo_sangre": 15,
}, {
    "frases_sin_presas": [tr("Ahora no hay presas legales en este coto para rastrear.")],
    "frases_ya_siguiendo": [tr("Ya tienes localizada una pieza para hoy: {presa}. Ve a cazarla.")],
    "frases_sigue": [tr("Sigues el rastro del {presa} durante {h} horas{perro}: las huellas te llevan cerca de la pieza. La próxima salida a cazar de hoy empezará con ella a tiro.")],
    "frases_pierde": [tr("Sigues el rastro del {presa} durante {h} horas{perro}, pero las huellas se borran y la pieza se pierde.")],
    "frases_sin_dinero": [tr("No te llega para alquilar el perro del coto: cuesta {euros}.")],
    "frases_no_toca": [tr("Esa pieza no está en temporada o no vive en este coto.")],
}, cero=("rastreo_perro", "rastreo_precio_perro", "rastreo_punteria"))


def _cfg(p, k, serie=True):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


@registrar
class RastreoCaza(Subsistema):
    nombre = "rastreo_caza"

    def si(self):
        return _cfg(self.p, "rastreo_caza") is not False and contenido.permite(self.p, "rastreo_caza")

    def st(self):
        return self.j.rastreo_caza

    # ------------------------------------------------------------------ presas y ventaja
    def presas_legales(self):
        p = self.p
        out = []
        for x in ocio.lista(p, "presas_caza"):
            if not isinstance(x, dict) or x.get("protegida"):
                continue
            mapas = x.get("mapas") or []
            if mapas and p.mundo.id not in mapas:
                continue
            try:
                if not ocio.en_temporada(p, x):
                    continue
            except (KeyError, TypeError, AttributeError, ValueError):
                continue
            out.append(x)
        return out

    def _nombre(self, ident):
        pr = next((x for x in ocio.lista(self.p, "presas_caza") if x.get("id") == ident), None)
        return str(pr.get("nombre", ident)) if pr else str(ident)

    def _legal_ahora(self, presa):
        if not isinstance(presa, dict) or presa.get("protegida"):
            return False
        mapas = presa.get("mapas") or []
        if mapas and self.p.mundo.id not in mapas:
            return False
        try:
            return bool(ocio.en_temporada(self.p, presa))
        except (KeyError, TypeError, AttributeError, ValueError):
            return False

    def ventaja_activa(self):
        v = self.st().ventaja
        dia = int(getattr(self.p, "dia", 0) or 0)
        if not isinstance(v, dict) or not v.get("presa"):
            return {}
        if int(v.get("dia", -1) or -1) != dia:
            return {}
        pr = next((x for x in ocio.lista(self.p, "presas_caza") if x.get("id") == v.get("presa")), None)
        if pr is None or not self._legal_ahora(pr):
            return {}
        return v

    def _stats(self):
        st = self.st()
        if not isinstance(st.stats, dict):
            st.stats = {}
        return st.stats

    def _nivel_punteria(self):
        try:
            return max(0, int(self.p.nivel("punteria")))
        except (KeyError, TypeError, AttributeError, ValueError):
            return 0

    def prob_exito(self, con_perro=False, ident=None):
        prob = float(AJ("rastreo_prob"))
        if con_perro:
            prob += float(AJ("rastreo_perro"))
        prob += float(AJ("rastreo_punteria")) * self._nivel_punteria()
        if ident and self.sangre_hoy(ident):
            prob += float(AJ("rastreo_sangre"))
        return max(5.0, min(95.0, prob)) / 100.0

    def sangre_hoy(self, ident):
        sangre = self.st().sangre if isinstance(self.st().sangre, dict) else {}
        return int(sangre.get(ident, -1) or -1) == int(getattr(self.p, "dia", 0) or 0)

    def marcar_sangre(self, ident):
        """La pieza ha quedado herida: deja un rastro de sangre que dura el día."""
        if not ident:
            return
        st = self.st()
        st.sangre = dict(st.sangre or {})
        st.sangre[ident] = int(getattr(self.p, "dia", 0) or 0)

    # ------------------------------------------------------------------ rastrear
    def intentar_rastro(self, ident, con_perro=False, rng=None):
        if not self.si():
            return ""
        p = self.p
        presa = next((x for x in ocio.lista(p, "presas_caza") if x.get("id") == ident), None)
        if presa is None or not self._legal_ahora(presa):
            return AJ.frase("frases_no_toca", rng=AZAR)
        v = self.ventaja_activa()
        if v:
            return AJ.frase("frases_ya_siguiendo", rng=AZAR, presa=self._nombre(v.get("presa")))
        if con_perro:
            precio = AJ.entero("rastreo_precio_perro")
            if not p.pagar(precio):
                return AJ.frase("frases_sin_dinero", rng=AZAR, euros=euros(precio))
        horas = float(AJ("rastreo_horas"))
        if hasattr(p, "pasar_horas"):
            p.pasar_horas(horas)
        azar = rng or AZAR
        exito = azar.random() < self.prob_exito(con_perro, ident)
        stats = self._stats()
        stats["intentos"] = int(stats.get("intentos", 0) or 0) + 1
        if con_perro:
            stats["con_perro"] = int(stats.get("con_perro", 0) or 0) + 1
        perro_txt = tr(" con el perro del coto") if con_perro else ""
        sangre = self.sangre_hoy(ident)
        if exito:
            self.st().ventaja = {"presa": ident, "dia": int(getattr(p, "dia", 0) or 0), "perro": bool(con_perro)}
            stats["aciertos"] = int(stats.get("aciertos", 0) or 0) + 1
            p.son("paso_hierba1", vol=0.5)
            texto = AJ.frase("frases_sigue", rng=AZAR, presa=self._nombre(ident), h=horas, perro=perro_txt)
            if sangre:
                texto += tr(" La sangre seca en el rastro confirma que va herida.")
            return texto
        p.son("paso_hierba0", vol=0.4)
        return AJ.frase("frases_pierde", rng=AZAR, presa=self._nombre(ident), h=horas, perro=perro_txt)

    def contexto_caza(self):
        """Lo que se pasa a la pantalla de caza: la ventaja se gasta al salir."""
        if not self.si():
            return {}
        v = self.ventaja_activa()
        if not v:
            self.st().ventaja = {}
            return {}
        ident = v.get("presa")
        self.st().ventaja = {}
        try:
            factor = max(0.3, min(1.0, float(AJ("rastreo_cerca")) / 100.0))
        except (TypeError, ValueError):
            factor = 0.7
        return {"ventaja": ident, "ventaja_factor": factor}

    # ------------------------------------------------------------------ textos y menús
    def estado_txt(self):
        v = self.ventaja_activa()
        if v:
            return tr("Sigues el rastro de {presa}: la próxima caza de hoy empezará con ella cerca.").format(
                presa=self._nombre(v.get("presa")))
        stats = self._stats()
        return tr("Rastreo: {n} intentos, {ok} aciertos.").format(
            n=int(stats.get("intentos", 0) or 0), ok=int(stats.get("aciertos", 0) or 0))

    def opciones_coto(self, refrescar=None):
        if not self.si():
            return []
        v = self.ventaja_activa()
        texto = tr("Rastreo: sigues el rastro de {presa}").format(presa=self._nombre(v.get("presa"))) if v \
            else tr("Rastrear una pieza (huellas y perro de caza)")
        return [Opcion(texto, self.menu_rastreo,
                       ayuda=tr("Sigue las huellas de una presa en temporada antes de salir a cazar. Si aciertas, la próxima caza de hoy empieza con ella cerca."))]

    def menu_rastreo(self):
        app = self.p.app

        def hacer(fn):
            def f():
                t = fn()
                if t:
                    app.decir(t, True)
                m.refrescar(False)
            return f

        def ops():
            out = [Opcion(self.estado_txt(), ayuda=tr("Tu rastreo de hoy y el recuento de intentos y aciertos."))]
            legales = self.presas_legales()
            for pr in legales:
                nombre = str(pr.get("nombre", pr.get("id", "")))
                ident = pr.get("id")
                out.append(Opcion(tr("Seguir el rastro: {presa}").format(presa=nombre),
                                  hacer(lambda i=ident: self.intentar_rastro(i, False)),
                                  ayuda=tr("A pie. Cuesta {h} horas y es más difícil.").format(h=AJ("rastreo_horas"))))
                out.append(Opcion(tr("Seguir el rastro con el perro: {presa} ({euros})").format(
                                      presa=nombre, euros=euros(AJ.entero("rastreo_precio_perro"))),
                                  hacer(lambda i=ident: self.intentar_rastro(i, True)),
                                  ayuda=tr("Alquila el perro del coto: sube bastante la probabilidad de encontrar la pieza.")))
            if not legales:
                out.append(Opcion(AJ.frase("frases_sin_presas"), ayuda=tr("Cambia la estación o prueba en otro coto.")))
            out.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
            return out
        m = Menu(app, tr("Rastrear una pieza"), ops)
        app.abrir(m)
        return m


def opciones(si_no):
    return [si_no("rastreo_caza", tr("Rastreo de caza y perro del coto"),
                  tr("Con sí, que es lo de serie, puedes seguir las huellas de una presa en el coto, a pie o alquilando el perro, para empezar la caza con ella cerca. Con no, la opción desaparece del menú del coto."))]