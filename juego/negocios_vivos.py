"""Negocios vivos (1.8.6, issues 144 y 141): lo que pasa en tus negocios más allá de vender.

- Reseñas: cada negocio tuyo tiene una nota de una a cinco estrellas que se mueve cada día con lo que vende frente a lo que
  le piden, las quejas y los elogios, la limpieza y lo que digan inspectores y críticos. Con buena nota viene más gente.
- Limpieza e inspecciones de sanidad: el local se ensucia cada día (menos con plantilla). Un inspector se presenta de vez en
  cuando: si está sucio, multa y la nota baja. Se limpia a fondo desde el menú del local.
- Críticos: alguien de El Muelle cena o compra de incógnito y escribe; con buena nota, sube el prestigio.
- Tu plantilla: a veces falta dinero en la caja, o alguien se despide.
- Guerra de precios: cuando un rival abre cerca, con precios baratos le plantas cara y no te quita clientes.
- Espionaje: pagar a alguien para que mire qué hace la competencia te da unos días de ventaja.
- Quiebra y traspaso: si un negocio va mal muchos días seguidos, te avisan; desde su menú se puede traspasar por parte de
  lo que costó.
- Premios: al empezar cada estación, el negocio con mejor nota de la ciudad, si es tuyo y llega a la nota, se lleva el
  premio al mejor local: prestigio y un dinero.

Los números y las frases están en los datos (evolucion.json, ajuste_negocios_vivos) y en el editor. Opción «Negocios
vivos» (Opciones, Vida, reputación y consecuencias). Solo sin conexión. Subsistema p.sis.negocios_vivos; el estado en
j.negocios_vivos (estado_evolucion.py).
"""
import random

from . import contenido
from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar
from .menus import Menu, Opcion
from .formato import euros
from . import clientela, cruces, gestion_locales

AJ = Ajustes("negocios_vivos", {
    "nota_inicial": 3.0, "nota_ventas": 0.6, "nota_queja": 0.08, "nota_elogio": 0.08, "nota_sucio": 0.15, "nota_factor": 0.06,
    "limpieza_dia": 9, "limpieza_dia_plantilla": 3, "limpiar_precio": 120, "limpiar_horas": 2, "sucio": 40,
    "inspeccion_pct": 4, "inspeccion_multa": 400, "inspeccion_nota": 0.5, "critico_pct": 2, "critico_nota": 0.5, "critico_prestigio": 1,
    "robo_pct": 2, "robo_min": 50, "robo_max": 400, "despide_pct": 1,
    "espiar_precio": 300, "espiar_dias": 7, "espiar_factor": 0.1,
    "quiebra_factor": 0.5, "quiebra_dias": 7, "traspaso_pct": 60,
    "premio_nota": 4.5, "premio_dinero": 2500, "premio_prestigio": 3,
}, {
    "frases_inspeccion_mal": [tr("Un inspector de sanidad ha pasado por {local}: lo encuentra sucio. Multa de {euros} y la nota baja.")],
    "frases_inspeccion_bien": [tr("Un inspector de sanidad ha pasado por {local}: todo en orden.")],
    "frases_critico_bien": [tr("El Muelle publica una crítica de {local}: «un sitio al que volver». Sube tu prestigio.")],
    "frases_critico_mal": [tr("El Muelle publica una crítica de {local}: «mejor pasar de largo». La nota baja.")],
    "frases_robo": [tr("En {local} falta dinero en la caja: {euros}. Alguien de la plantilla tiene la mano larga.")],
    "frases_despide": [tr("Alguien de la plantilla de {local} se despide: ha encontrado algo mejor.")],
    "frases_limpio": [tr("Fregáis el suelo, las neveras y los baños. {local} reluce.")],
    "frases_espia": [tr("Alguien se pasa unos días mirando a la competencia y te trae sus precios y sus trucos.")],
    "frases_quiebra": [tr("{local} lleva muchos días perdiendo. Si no levanta, piensa en traspasarlo.")],
    "frases_traspaso": [tr("Traspasas {local} por {euros}. Ya no es tuyo.")],
    "frases_premio": [tr("¡{local} gana el premio al mejor local de la ciudad! {euros} y mucho prestigio.")],
    "resenas_buenas": [tr("«Atención de diez.»"), tr("«Volveremos.»"), tr("«Todo fresco y bien de precio.»")],
    "resenas_malas": [tr("«No tenían la mitad de las cosas.»"), tr("«Sucio y caro.»"), tr("«Nos atendieron tarde y mal.»")],
}, cero=("inspeccion_pct", "critico_pct", "robo_pct", "despide_pct", "premio_dinero"))
_AZAR = random.Random()                                         # sus tiradas no tocan el azar del resto del juego


def _cfg(p, k, serie=True):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


def estrellas_txt(n):
    n = max(1, min(5, int(round(n))))
    return tr("una estrella") if n == 1 else tr("{n} estrellas").format(n=n)


@registrar
class NegociosVivos(Subsistema):
    nombre = "negocios_vivos"

    def conectar(self, eventos):
        eventos.escuchar("evento", self._al_evento)

    def activo(self):
        p = self.p
        return _cfg(p, "negocios_vivos") is not False and contenido.permite(p, "negocios_vivos")

    def st(self):
        return self.j.negocios_vivos

    def nota(self, l):
        return float(self.st().nota.get(l.id, AJ("nota_inicial")))

    def limpieza(self, l):
        return float(self.st().limpieza.get(l.id, 100.0))

    def _mio(self, l):
        try:
            return any(l is x for x, _ in self.p.sis.clientela.negocios())
        except AttributeError:
            return False

    # ------------------------------------------------------------------ lo que da
    def factor(self, l, rival=None):
        """clientela.factor: la nota, el espionaje y la guerra de precios."""
        p, st = self.p, self.st()
        if not self.activo():
            return p.sis.ciudad_mas.factor(l) * p.sis.mundo_vida.factor_negocios() * p.sis.adultos_ciudad.factor(l)
        f = (1.0 + (self.nota(l) - 3.0) * AJ("nota_factor")) * p.sis.ciudad_mas.factor(l) * p.sis.mundo_vida.factor_negocios() * p.sis.adultos_ciudad.factor(l) * cruces.factor_negocio(p)      # cruceros, ferias y el barrio de moda
        if int(st.espiado.get(l.id, -1)) >= p.dia:
            f *= 1 + AJ("espiar_factor")
        if rival and int(rival) >= p.dia:
            try:
                precios = p.sis.clientela._empresa(l)[0]
            except (AttributeError, TypeError, IndexError):
                precios = "normales"
            if precios == "bajos":                               # le plantas cara: el rival no se lleva a nadie
                f /= max(0.1, 1 - clientela.AJ("rival_resta") / 100.0)
        return f * contenido.agregado(p, "negocios")             # en un servidor que la lleva en común: la demanda de todos

    def pesos_sonido(self, l, pesos):
        """clientela._sonar: con buena nota, más clientes contentos; sucio o con mala nota, quejas."""
        if not self.activo() or len(pesos) < 6:
            return pesos
        w = list(pesos)
        nota = self.nota(l)
        w[4] = max(0, int(w[4] * (nota / 3.0)))
        w[5] = int(max(0.0, 3.5 - nota) * 10 + (10 if self.limpieza(l) < AJ("sucio") else 0))
        return w

    # ------------------------------------------------------------------ cada día (clientela._al_dia, antes de borrar el de hoy)
    def al_cerrar_dia(self, hoy, azar=_AZAR):
        p, st = self.p, self.st()
        if not self.activo():
            return
        try:
            mios = self.p.sis.clientela.negocios()
        except AttributeError:
            return
        for l, e in mios:
            d = hoy.get(l.id) or {}
            nota = self.nota(l)
            if d.get("v", 0) + d.get("p", 0) > 0:
                nota += (d["v"] / float(d["v"] + d["p"]) - 0.75) * AJ("nota_ventas")
            peso = float(d.get("peso", 1.0))                     # con la escala realista, cada queja pesa por cliente lo de antes (afluencia.py)
            nota += (AJ("nota_elogio") * int(d.get("e", 0)) - AJ("nota_queja") * (int(d.get("q", 0)) + int(d.get("qr", 0)))) * peso
            plantilla = bool(e.get("encargado")) or int(e.get("emp", 0) or 0) > 0
            limpia = max(0.0, self.limpieza(l) - AJ("limpieza_dia_plantilla" if plantilla else "limpieza_dia"))
            st.limpieza[l.id] = limpia
            self.limpiar_por_encargado(l, e, p.dia - 1)
            limpia = self.limpieza(l)
            if limpia < AJ("sucio"):
                nota -= AJ("nota_sucio")
            if azar.random() * 100 < AJ("inspeccion_pct"):
                if limpia < AJ("sucio"):
                    p.j.banco -= AJ.entero("inspeccion_multa")
                    nota -= AJ("inspeccion_nota")
                    self._aviso(AJ.frase("frases_inspeccion_mal", rng=azar, local=l.nombre, euros=euros(AJ.entero("inspeccion_multa"))))
                else:
                    self._aviso(AJ.frase("frases_inspeccion_bien", rng=azar, local=l.nombre))
            if azar.random() * 100 < AJ("critico_pct"):
                if nota >= 3.5:
                    if hasattr(p, "cambiar_ciudadania"):
                        p.cambiar_ciudadania(AJ("critico_prestigio"))
                    nota += AJ("critico_nota") / 2
                    self._aviso(AJ.frase("frases_critico_bien", rng=azar, local=l.nombre))
                else:
                    nota -= AJ("critico_nota")
                    self._aviso(AJ.frase("frases_critico_mal", rng=azar, local=l.nombre))
            if plantilla and azar.random() * 100 < AJ("robo_pct"):
                n = azar.randint(AJ.entero("robo_min"), max(AJ.entero("robo_min"), AJ.entero("robo_max")))
                p.j.banco -= n
                self._aviso(AJ.frase("frases_robo", rng=azar, local=l.nombre, euros=euros(n)))
            if int(e.get("emp", 0) or 0) > 0 and azar.random() * 100 < AJ("despide_pct"):
                e["emp"] = int(e["emp"]) - 1
                self._aviso(AJ.frase("frases_despide", rng=azar, local=l.nombre))
            st.nota[l.id] = round(max(1.0, min(5.0, nota)), 2)
            st.resena[l.id] = azar.choice(AJ.lista("resenas_buenas" if nota >= 3 else "resenas_malas"))
            malo = d.get("v", 0) + d.get("p", 0) > 0 and d["v"] / float(d["v"] + d["p"]) < AJ("quiebra_factor")
            st.malos[l.id] = int(st.malos.get(l.id, 0)) + 1 if malo else 0
            if st.malos[l.id] == AJ.entero("quiebra_dias"):
                self._aviso(AJ.frase("frases_quiebra", rng=azar, local=l.nombre))

    def _aviso(self, t):
        p = self.p
        try:
            p.sis.movil.notificar(t)
        except AttributeError:
            pass
        p.decir(t)

    def _al_evento(self, cual="", datos=None, **kw):
        """Al empezar una estación: el premio al mejor local."""
        if cual != "cambia_estacion" or not self.activo():
            return
        p, st = self.p, self.st()
        try:
            mios = [l for l, _ in p.sis.clientela.negocios()]
        except AttributeError:
            return
        if not mios:
            return
        l = max(mios, key=self.nota)
        if self.nota(l) >= AJ("premio_nota"):
            p.j.banco += AJ.entero("premio_dinero")
            if hasattr(p, "cambiar_ciudadania"):
                p.cambiar_ciudadania(AJ("premio_prestigio"))
            p.son("aplausos", vol=0.6)
            st.premios = int(st.premios) + 1
            self._aviso(AJ.frase("frases_premio", local=l.nombre, euros=euros(AJ.entero("premio_dinero"))))

    # ------------------------------------------------------------------ lo que se hace en el local
    def limpiar_por_encargado(self, l, e, dia):
        p = self.p
        st = p.j.clientela
        umbral = st.limpieza_umbral.get(l.id, 0)
        ultima = st.limpieza_ultima.get(l.id)
        if p.en_servidor or not 0 < umbral <= 100 or getattr(p, "_limpieza_manual", None) == l.id or self.limpieza(l) >= umbral or (ultima is not None and dia <= ultima):
            st.limpieza_avisos.pop(l.id, None)
            return
        coste = AJ.entero("limpiar_precio")
        error = gestion_locales.pagar_limpieza(p, l, e, dia, coste)
        if error:
            st.limpieza_avisos[l.id] = error
            return
        self.st().limpieza[l.id] = 100.0
        st.limpieza_ultima[l.id] = dia
        st.limpieza_avisos.pop(l.id, None)
        self._aviso(tr("El encargado limpió {local} por {euros} euros de las cajas del negocio.").format(local=l.nombre, euros=coste))

    def limpiar(self, l, a_distancia=False):
        """Limpiar a fondo: en persona te lleva unas horas; mandado por teléfono (llamar_encargado.py), lo hace tu plantilla."""
        p = self.p
        if not p.pagar(AJ.entero("limpiar_precio")):
            return ""
        p._limpieza_manual = l.id
        try:
            if hasattr(p, "pasar_horas") and not a_distancia:
                p.pasar_horas(AJ("limpiar_horas"))
        finally:
            p._limpieza_manual = None
        self.st().limpieza[l.id] = 100.0
        p.j.clientela.limpieza_ultima[l.id] = p.dia
        p.j.clientela.limpieza_avisos.pop(l.id, None)
        p.son("agua_limpia", vol=0.6)
        return AJ.frase("frases_limpio", local=l.nombre)

    def espiar(self, l):
        p = self.p
        if not p.pagar(AJ.entero("espiar_precio")):
            return ""
        self.st().espiado[l.id] = p.dia + AJ.entero("espiar_dias")
        return AJ.frase("frases_espia")

    def traspasar(self, l):
        p, j = self.p, self.j
        if l.id not in j.propiedades:
            return tr("Este local no lo puedes traspasar desde aquí.")
        n = int(float(l.get("precio", 0) or 0) * AJ("traspaso_pct") / 100)
        j.propiedades.remove(l.id)
        j.banco += n
        for k in ("nota", "limpieza", "malos", "espiado", "resena"):
            getattr(self.st(), k).pop(l.id, None)
        p.son("dinero", cat="interfaz")
        return AJ.frase("frases_traspaso", local=l.nombre, euros=euros(n))

    def opciones_lugar(self, l):
        p = self.p
        if l is None or not self.activo() or not self._mio(l):
            return []

        def decir(fn):
            return lambda: p.app.decir(fn() or "", True)
        out = [Opcion(lambda: tr("Reseñas: {e}. Limpieza: {n} de 100").format(e=estrellas_txt(self.nota(l)), n=int(self.limpieza(l))),
                      ayuda=tr("La nota sube con lo que vendes, los elogios, la limpieza y las buenas críticas. Con buena nota viene más gente.")),
               Opcion(tr("Limpiar a fondo el local: {euros}").format(euros=euros(AJ.entero("limpiar_precio"))), decir(lambda: self.limpiar(l)),
                      ayuda=tr("Lleva un par de horas. Un local limpio pasa las inspecciones y gusta más.")),
               Opcion(tr("Espiar a la competencia: {euros}").format(euros=euros(AJ.entero("espiar_precio"))), decir(lambda: self.espiar(l)),
                      ayuda=tr("Unos días de ventaja: viene algo más de gente.")),
               ]
        if l.id in self.j.propiedades and float(l.get("precio", 0) or 0) > 0:
            def traspasar():
                def si():
                    p.app.cerrar(mc)
                    p.app.decir(self.traspasar(l), True)
                mc = Menu(p.app, tr("¿Traspasar {local}? Te dan {euros}").format(local=l.nombre, euros=euros(int(float(l.get("precio", 0)) * AJ("traspaso_pct") / 100))),
                          [Opcion(tr("Sí, traspasarlo"), si, ayuda=tr("Deja de ser tuyo. No se deshace.")), Opcion(tr("No"), lambda: p.app.cerrar(mc), ayuda=tr("Sigue siendo tuyo."))])
                p.app.abrir(mc)
            out.append(Opcion(tr("Traspasar el negocio"), traspasar, ayuda=tr("Lo vendes por parte de lo que costó. Antes se te pregunta.")))
        return out

    def opciones_movil(self, Opcion_):
        p = self.p
        if not self.activo():
            return []
        try:
            mios = p.sis.clientela.negocios()
        except AttributeError:
            return []
        if not mios:
            return []

        def menu():
            ops = [Opcion(tr("{local}: {e}. {r}").format(local=l.nombre, e=estrellas_txt(self.nota(l)), r=self.st().resena.get(l.id, "")),
                          ayuda=tr("La nota de este negocio y la última reseña.")) for l, _ in mios]
            ops.append(Opcion(tr("Volver"), lambda: p.app.cerrar(m)))
            m = Menu(p.app, tr("Reseñas de tus negocios"), ops)
            p.app.abrir(m)
        return [Opcion_(tr("Reseñas de tus negocios"), menu, ayuda=tr("Las estrellas de cada negocio tuyo y lo último que han escrito de él."))]


def opciones(si_no):
    return [si_no("negocios_vivos", tr("Negocios vivos"),
                  tr("Con sí, que es lo de serie, tus negocios tienen reseñas de una a cinco estrellas, se ensucian y pasan inspecciones de sanidad, salen críticas en "
                     "El Muelle, la plantilla a veces roba o se despide, con precios baratos plantas cara a un rival, puedes espiar a la competencia, traspasar un "
                     "negocio que va mal y ganar el premio al mejor local. Con no, nada de esto."))]
