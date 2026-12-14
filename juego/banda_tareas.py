"""Más tareas para los de tu banda (1.8.6, issue 139).

Se eligen en el menú de tareas de cada uno, como las de siempre, y se resuelven cada medianoche:

- Robar coches por encargo: al volante cuenta su conducción; el coche se vende y va a la caja. Pueden detenerle.
- Seguir a alguien: a uno de los poderosos de la ciudad (sus secretos acaban en Lo que sé de la gente, poder.py) o a una
  banda rival (sabes por dónde se mueve y te avisa antes de un asalto). Si le pillan, se lleva una paliza.
- Cobrar deudas: dinero a la caja, pero el barrio lo nota y puede acabar detenido.
- Reclutar: con él por ahí, pide entrar más gente en la banda.
- Pegar carteles y hacer pintadas: en campaña, por el candidato que elijas, que sube en la encuesta (politica.py); fuera de
  campaña, el nombre de tu banda por tus barrios, que sube tu fama en la calle. La policía multa a veces.
- Sacar de la cárcel a uno de los tuyos: mueve abogados y contactos, y cada día puede sacarle (detenidos.py).
- Vengarse de una banda: va a por ellos. Si sale bien, fama y algo de botín; si sale mal, vuelve herido o no vuelve.
- Entrenar: en el gimnasio (aguante y nervios), en la galería de tiro (puntería) o en la autoescuela (conducción), pagando
  cada día; sube poco a poco hasta un tope.
- Trabajillos para la caja: poco dinero y poco riesgo.
- Escoltarte: como acompañarte, pero además, cuando te buscan, viene solo a tu lado.

Opción «Más tareas para tu banda» (Opciones, Tu banda, tu armero y tu taller de armas): sí o no. Solo sin conexión.
Subsistema p.sis.banda_tareas; lo que guarda, en j.banda_viva (estado_evolucion.py). Los números y frases, en el editor.
"""
import random

from . import contenido
from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar
from .menus import Menu, Opcion
from .formato import euros
from . import gente, sistemas

AJ = Ajustes("banda_tareas", {
    "robar_prob": 45, "robar_min": 600, "robar_max": 2200, "robar_detencion": 8,
    "seguir_prob": 35, "seguir_pillado": 10, "seguir_baja": 2, "seguir_aviso_dias": 5,
    "cobrar_min": 150, "cobrar_max": 600, "cobrar_barrio": 1.0, "cobrar_detencion": 5,
    "reclutar_pct": 40, "carteles_puntos": 1.5, "carteles_fama": 0.3, "carteles_multa_prob": 8, "carteles_multa": 150,
    "sacar_prob": 25, "venganza_prob": 40, "venganza_muere": 12, "venganza_herido": 30, "venganza_fama": 3, "venganza_botin": 800,
    "venganza_lealtad": 5, "entrenar_precio": 30, "entrenar_sube": 1, "entrenar_tope": 95, "trabajillos_min": 40, "trabajillos_max": 140,
    "herido_dias": 3, "merito": 1,
}, {
    "frases_robar": [tr("{n} ha robado un coche por encargo: {euros} a la caja."), tr("{n} entrega un coche robado en el desguace de confianza: {euros} para la caja.")],
    "frases_robar_nada": [tr("{n} no ha encontrado hoy ningún coche que valiera la pena.")],
    "frases_seguir_rival": [tr("{n} ha seguido a los de {banda}: ya sabes por dónde se mueven. Si preparan algo, te avisará.")],
    "frases_seguir_pillado": [tr("Los de {objetivo} han pillado a {n} siguiéndoles: le han dado una paliza. Estará de baja unos días.")],
    "frases_seguir_nada": [tr("{n} sigue a {objetivo}, pero hoy no ha sacado nada.")],
    "frases_seguir_fin": [tr("{n} ya no tiene nada más que sacarle a {objetivo}: se queda sin tarea.")],
    "frases_cobrar": [tr("{n} ha cobrado unas deudas en el barrio: {euros} a la caja.")],
    "frases_carteles": [tr("{n} ha llenado la ciudad de carteles de {candidato}.")],
    "frases_pintadas": [tr("{n} ha llenado tus barrios de pintadas con el nombre de {banda}.")],
    "frases_carteles_multa": [tr("La policía ha pillado a {n} pegando carteles: {euros} de multa.")],
    "frases_sacar": [tr("{n} ha movido sus contactos y ha sacado a {otro} de la cárcel.")],
    "frases_venganza": [tr("{n} se ha vengado de {banda}: vuelve con {euros} y la calle habla de vosotros.")],
    "frases_venganza_herido": [tr("{n} ha ido a por {banda} y ha salido mal: vuelve herido.")],
    "frases_venganza_muere": [tr("{n} fue a por {banda} y no ha vuelto.")],
    "frases_entrenar": [tr("{n} ha entrenado en {sitio}: su {que} sube a {valor}.")],
    "frases_entrenar_sin_dinero": [tr("No te llega para pagar el entrenamiento de {n}.")],
    "frases_entrenar_sin_dinero_varios": [tr("No te llega para pagar el entrenamiento de {cuantos} de los tuyos: hoy no han entrenado.")],
    "frases_trabajillos": [tr("{n} ha hecho unos trabajillos: {euros} a la caja.")],
    "frases_detenido": [tr("Han detenido a {n} mientras {que}.")],
    "frases_escolta": [tr("Te buscan: {n}, tu escolta, llega corriendo a tu lado."), tr("{n} aparece a tu lado: «Aquí estoy. No te preocupes»."),],
    "frases_aviso_rival": [tr("{n} te avisa: los de {banda} preparan algo contra una de tus sedes.")],
}, cero=("robar_detencion", "seguir_pillado", "cobrar_barrio", "cobrar_detencion", "carteles_fama", "carteles_multa_prob", "carteles_multa",
         "venganza_muere", "venganza_herido", "venganza_fama", "venganza_botin", "venganza_lealtad", "entrenar_precio", "merito"))

ENTRENOS = {"gimnasio": ("nervios", tr("el gimnasio"), tr("aguante")), "tiro": ("punteria", tr("la galería de tiro"), tr("puntería")),
            "autoescuela": ("conduccion", tr("la autoescuela"), tr("conducción"))}
TAREAS = ("robar", "seguir", "cobrar", "reclutar", "carteles", "sacar", "venganza", "entrenar", "trabajillos", "escoltar")


_AZAR = random.Random()                                         # sus tiradas no tocan el azar del resto del juego


def _cfg(p, k, serie):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


@registrar
class BandaTareas(Subsistema):
    nombre = "banda_tareas"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)
        eventos.escuchar("tiempo", self._al_tiempo)
        self._t_escolta = 0.0
        self._buscado = False

    def _al_tiempo(self, minutos, dt=0.0):
        """Cuando te empieza a buscar la policía, tu escolta viene sola a tu lado."""
        if not dt or not self.activo():
            return
        self._t_escolta -= dt
        if self._t_escolta > 0:
            return
        self._t_escolta = 3.0
        p = self.p
        buscado = bool(p.j.estrellas)
        if buscado and not self._buscado and self.escoltas():
            aqui = {getattr(e, "bid", None) for e in p.personas if getattr(e, "de_banda", False) and not getattr(e, "muerto", False)}
            faltan = [f for f in self.escoltas() if f["id"] not in aqui]
            if faltan and not (p.j.veh and p.mundo.tipo == "mar"):
                n, _ = sistemas.llamar(p)
                if n:
                    p.decir(AJ.frase("frases_escolta", n=faltan[0]["n"]))
        self._buscado = buscado

    def activo(self):
        p = self.p
        return _cfg(p, "banda_tareas_mas", True) is not False and contenido.permite(p, "banda_tareas") and hasattr(p, "bp_activa") and p.bp_activa() and bool(p.j.banda)

    @staticmethod
    def leer(f):
        que, _, arg = str(f.get("tarea", "") or "").partition(":")
        return que, arg

    def con_tarea(self, que):
        return [f for f in self.p.banda_fichas() if self.leer(f)[0] == que and int(f.get("baja", 0) or 0) < self.p.dia and not f.get("detenido")]

    # ------------------------------------------------------------------ lo que dicen las tareas
    def tarea_txt(self, que, arg):
        p = self.p
        if que == "robar":
            return tr("Roba coches por encargo")
        if que == "seguir":
            return tr("Sigue a {o}").format(o=self._objetivo_txt(arg))
        if que == "cobrar":
            return tr("Cobra deudas")
        if que == "reclutar":
            return tr("Busca gente para la banda")
        if que == "carteles":
            q = p.po_persona(arg) if arg and hasattr(p, "po_persona") else None
            return tr("Pega carteles de {n}").format(n=q["nombre"]) if q else tr("Hace pintadas con el nombre de la banda")
        if que == "sacar":
            otro = next((f for f in p.banda_fichas() if str(f.get("id")) == arg), None)
            return tr("Mueve contactos para sacar a {n}").format(n=otro["n"]) if otro else tr("Mueve contactos en la cárcel")
        if que == "venganza":
            return tr("Va a por {b}").format(b=arg)
        if que == "entrenar":
            e = ENTRENOS.get(arg)
            return tr("Entrena en {sitio}").format(sitio=e[1]) if e else tr("Entrena")
        if que == "trabajillos":
            return tr("Hace trabajillos para la caja")
        if que == "escoltar":
            return tr("Te escolta")
        return ""

    def _objetivo_txt(self, arg):
        tipo, _, x = str(arg).partition("|")
        if tipo == "rival":
            return x
        p = self.p
        q = p.po_persona(x) if hasattr(p, "po_persona") else None
        return p.po_txt(q) if q else x

    # ------------------------------------------------------------------ el menú de tareas
    def opciones_tarea(self, f, poner):
        if not self.activo():
            return []
        p = self.p
        ops = [Opcion(tr("Robar coches por encargo"), poner("robar", tr("{n} robará coches por encargo. Lo que saque irá a la caja.").format(n=f["n"])),
                      ayuda=tr("Cada día puede traer un coche, que se vende para la caja. Cuenta su conducción. Pueden detenerle.")),
               Opcion(tr("Seguir a alguien"), lambda: self._menu_seguir(f, poner),
                      ayuda=tr("A uno de los poderosos de la ciudad, para sacarle secretos, o a una banda rival, para saber qué trama.")),
               Opcion(tr("Cobrar deudas"), poner("cobrar", tr("{n} cobrará deudas en el barrio.").format(n=f["n"])),
                      ayuda=tr("Dinero para la caja cada día. Al barrio no le gusta y puede acabar detenido.")),
               Opcion(tr("Buscar gente para la banda"), poner("reclutar", tr("{n} buscará gente que quiera entrar.").format(n=f["n"])),
                      ayuda=tr("Con alguien reclutando, pide entrar más gente.")),
               Opcion(tr("Pegar carteles o hacer pintadas"), lambda: self._menu_carteles(f, poner),
                      ayuda=tr("En campaña, carteles de un candidato, que sube en la encuesta; si no, pintadas con el nombre de tu banda, que sube tu fama. La policía multa a veces."))]
        presos = [x for x in (p.det_lista() if hasattr(p, "det_lista") else []) if x is not f]
        if presos:
            ops.append(Opcion(tr("Sacar de la cárcel a uno de los tuyos"), lambda: self._menu_sacar(f, poner, presos),
                              ayuda=tr("Mueve abogados y contactos: cada día puede sacarle.")))
        ops += [Opcion(tr("Vengarse de una banda"), lambda: self._menu_venganza(f, poner),
                       ayuda=tr("Va a por ellos. Si sale bien, fama y algo de botín; si sale mal, vuelve herido o no vuelve.")),
                Opcion(tr("Entrenar"), lambda: self._menu_entrenar(f, poner),
                       ayuda=tr("En el gimnasio, la galería de tiro o la autoescuela, pagando {e} cada día.").format(e=euros(AJ.entero("entrenar_precio")))),
                Opcion(tr("Trabajillos para la caja"), poner("trabajillos", tr("{n} hará trabajillos para la caja.").format(n=f["n"])),
                       ayuda=tr("Poco dinero y casi ningún riesgo. Buena tarea para los nuevos.")),
                Opcion(tr("Escoltarte"), poner("escoltar", tr("{n} te escoltará.").format(n=f["n"])),
                       ayuda=tr("Como acompañarte, y además, cuando te busca la policía o te atacan, viene solo a tu lado."))]
        return ops

    def _submenu(self, titulo, ops):
        p = self.p
        ops = list(ops) + [Opcion(tr("Volver"), lambda: p.app.cerrar(m))]
        m = Menu(p.app, titulo, ops)
        p.app.abrir(m)

    def _y_cerrar(self, accion):
        def g():
            self.p.app.cerrar(self.p.app.pila[-1])
            accion()
        return g

    def _menu_seguir(self, f, poner):
        p = self.p
        ops = []
        if hasattr(p, "po_personas") and _cfg(p, "secretos_favores", True):
            for q in p.po_personas():
                if p.po_por_saber(q["id"]):
                    ops.append(Opcion(p.po_txt(q), self._y_cerrar(poner("seguir:persona|" + q["id"], tr("{n} seguirá a {o}.").format(n=f["n"], o=q["nombre"]))),
                                      ayuda=tr("Lo que descubra de sus secretos irá a Lo que sé de la gente.")))
        for b in gente.nombres_bandas():
            ops.append(Opcion(tr("La banda {b}").format(b=b), self._y_cerrar(poner("seguir:rival|" + b, tr("{n} seguirá a los de {b}.").format(n=f["n"], b=b))),
                              ayuda=tr("Sabrás por dónde se mueven, y si preparan un asalto a una de tus sedes te avisará y reforzaréis la puerta.")))
        self._submenu(tr("Seguir a alguien"), ops)

    def _menu_carteles(self, f, poner):
        p = self.p
        ops = [Opcion(tr("Pintadas con el nombre de tu banda"), self._y_cerrar(poner("carteles", tr("{n} hará pintadas por tus barrios.").format(n=f["n"]))),
                      ayuda=tr("Sube tu fama en la calle. La policía multa a veces."))]
        ca = p.poc().get("campana") if hasattr(p, "poc") and hasattr(p, "po_en_campana") and p.po_en_campana() else None
        for cid in (ca or {}).get("cands", []):
            q = p.po_persona(cid)
            if q:
                ops.append(Opcion(tr("Carteles de {n}").format(n=q["nombre"]), self._y_cerrar(poner("carteles:" + cid, tr("{n} pegará carteles de {c}.").format(n=f["n"], c=q["nombre"]))),
                                  ayuda=tr("Sube cada día en la encuesta de la campaña.")))
        self._submenu(tr("Carteles y pintadas"), ops)

    def _menu_sacar(self, f, poner, presos):
        ops = [Opcion(x["n"], self._y_cerrar(poner("sacar:" + str(x["id"]), tr("{n} moverá sus contactos para sacar a {o}.").format(n=f["n"], o=x["n"]))),
                      ayuda=tr("Cada día puede sacarle, como con un abogado.")) for x in presos]
        self._submenu(tr("Sacar de la cárcel"), ops)

    def _menu_venganza(self, f, poner):
        ops = [Opcion(b, self._y_cerrar(poner("venganza:" + b, tr("{n} irá a por los de {b}.").format(n=f["n"], b=b))),
                      ayuda=tr("Cuentan su puntería y sus nervios.")) for b in gente.nombres_bandas()]
        self._submenu(tr("Vengarse de una banda"), ops)

    def _menu_entrenar(self, f, poner):
        ops = [Opcion(tr("{sitio}, para la {que}: ahora {v}").format(sitio=e[1], que=e[2], v=f.get(e[0], 50)),
                      self._y_cerrar(poner("entrenar:" + k, tr("{n} entrenará en {sitio}.").format(n=f["n"], sitio=e[1]))),
                      ayuda=tr("Sube un poco cada día que paga, hasta un tope.")) for k, e in ENTRENOS.items()]
        self._submenu(tr("Entrenar"), ops)

    # ------------------------------------------------------------------ cada medianoche
    def factor_candidatos(self):
        return 1.0 + AJ("reclutar_pct") / 100.0 * len(self.con_tarea("reclutar")) if self.activo() else 1.0

    def escoltas(self):
        return self.con_tarea("escoltar") if self.activo() else []

    def _al_dia(self, dia, azar=_AZAR):
        if not self.activo():
            return
        p = self.p
        avisos = []
        self._sin_pagar = []                          # los que no han podido entrenar por falta de dinero: un solo aviso (PR 210)
        for f in list(p.banda_fichas()):
            que, arg = self.leer(f)
            if que not in TAREAS or que == "escoltar" or int(f.get("baja", 0) or 0) >= p.dia or f.get("detenido"):
                continue
            t = self.resolver(f, que, arg, azar)
            if t:
                avisos.append(t)
            if que in TAREAS and f.get("tarea"):
                try:
                    p.bp_merito(f, AJ.entero("merito"))
                except (AttributeError, TypeError, KeyError):
                    pass
        sin_pagar, self._sin_pagar = self._sin_pagar, None
        if len(sin_pagar) == 1:
            avisos.append(AJ.frase("frases_entrenar_sin_dinero", n=sin_pagar[0]))
        elif sin_pagar:
            avisos.append(AJ.frase("frases_entrenar_sin_dinero_varios", cuantos=len(sin_pagar)))
        if avisos:
            try:
                p.sis.avisos.agrupar(lambda: [p.decir(t) for t in avisos])
            except (AttributeError, TypeError):
                for t in avisos:
                    p.decir(t)

    def _caja(self, n):
        p = self.p
        p.bp()["caja"] += int(n)
        if hasattr(p, "hon_negro"):
            p.hon_negro(int(n))

    def _detener(self, f, que_hacia):
        p = self.p
        t = AJ.frase("frases_detenido", n=f["n"], que=que_hacia)
        if not (hasattr(p, "det_detener") and p.det_detener(f, que_hacia)):
            f["baja"] = p.dia + AJ.entero("herido_dias")
            f["tarea"] = ""
        return t

    def resolver(self, f, que, arg, azar=_AZAR):
        """Lo que hace hoy uno con una de estas tareas. Devuelve la frase, o vacío."""
        p = self.p
        if que == "robar":
            if azar.random() * 100 < AJ("robar_detencion"):
                return self._detener(f, tr("robaba un coche"))
            if azar.random() * 100 < AJ("robar_prob") * (0.5 + f.get("conduccion", 50) / 100.0):
                n = azar.randint(*sorted((AJ.entero("robar_min"), AJ.entero("robar_max"))))
                self._caja(n)
                p.j.stats["coches_banda"] = p.j.stats.get("coches_banda", 0) + 1
                return AJ.frase("frases_robar", n=f["n"], euros=euros(n))
            return AJ.frase("frases_robar_nada", n=f["n"])
        if que == "seguir":
            return self._seguir(f, arg, azar)
        if que == "cobrar":
            if azar.random() * 100 < AJ("cobrar_detencion"):
                return self._detener(f, tr("cobraba deudas"))
            n = azar.randint(*sorted((AJ.entero("cobrar_min"), AJ.entero("cobrar_max"))))
            self._caja(n)
            for bid in p.j.territorios[:1]:
                if hasattr(p, "rec_barrio"):
                    st = p.rec_barrio(bid)
                    st["lealtad"] = max(0.0, st["lealtad"] - AJ("cobrar_barrio"))
            return AJ.frase("frases_cobrar", n=f["n"], euros=euros(n))
        if que == "carteles":
            return self._carteles(f, arg, azar)
        if que == "sacar":
            otro = next((x for x in p.banda_fichas() if str(x.get("id")) == arg and isinstance(x.get("det"), dict)), None)
            if otro is None:
                f["tarea"] = ""
                return ""
            if azar.random() * 100 < AJ("sacar_prob") * (0.5 + f.get("lealtad", 50) / 100.0):
                p._det_libre(otro, "abogado")
                f["tarea"] = ""
                return AJ.frase("frases_sacar", n=f["n"], otro=otro["n"])
            return ""
        if que == "venganza":
            return self._venganza(f, arg, azar)
        if que == "entrenar":
            e = ENTRENOS.get(arg)
            if e is None:
                return ""
            if not _cobrar(p, AJ.entero("entrenar_precio")):
                if getattr(self, "_sin_pagar", None) is not None:      # a medianoche se juntan en un aviso
                    self._sin_pagar.append(f["n"])
                    return ""
                return AJ.frase("frases_entrenar_sin_dinero", n=f["n"])
            f[e[0]] = min(AJ.entero("entrenar_tope"), int(f.get(e[0], 50)) + AJ.entero("entrenar_sube"))
            return AJ.frase("frases_entrenar", n=f["n"], sitio=e[1], que=e[2], valor=f[e[0]])
        if que == "trabajillos":
            n = azar.randint(*sorted((AJ.entero("trabajillos_min"), AJ.entero("trabajillos_max"))))
            self._caja(n)
            return AJ.frase("frases_trabajillos", n=f["n"], euros=euros(n))
        return ""

    def _seguir(self, f, arg, azar):
        p = self.p
        tipo, _, x = arg.partition("|")
        objetivo = self._objetivo_txt(arg)
        if azar.random() * 100 < AJ("seguir_pillado") * (1.5 - f.get("nervios", 50) / 100.0):
            f["baja"] = p.dia + AJ.entero("seguir_baja")
            return AJ.frase("frases_seguir_pillado", n=f["n"], objetivo=objetivo)
        if azar.random() * 100 >= AJ("seguir_prob") * (0.5 + f.get("nervios", 50) / 100.0):
            return AJ.frase("frases_seguir_nada", n=f["n"], objetivo=objetivo)
        if tipo == "rival":
            self.j.banda_viva.vigilados[x] = p.dia + AJ.entero("seguir_aviso_dias")
            return AJ.frase("frases_seguir_rival", n=f["n"], banda=x)
        if not (hasattr(p, "po_por_saber") and p.po_por_saber(x)):
            f["tarea"] = ""
            return AJ.frase("frases_seguir_fin", n=f["n"], objetivo=objetivo)
        return p.po_saber(x, azar.choice(p.po_por_saber(x))["id"], via="banda", hablar=False)

    def aviso_asalto(self, banda):
        """Para sedes_banda: si uno de los tuyos sigue a esa banda, te avisa del asalto. Devuelve la frase o vacío."""
        hasta = self.j.banda_viva.vigilados.get(banda)
        if not self.activo() or hasta is None or int(hasta) < self.p.dia:
            return ""
        quien = next(iter(self.con_tarea("seguir")), None)
        return AJ.frase("frases_aviso_rival", n=quien["n"] if quien else tr("Uno de los tuyos"), banda=banda)

    def _carteles(self, f, arg, azar):
        p = self.p
        if azar.random() * 100 < AJ("carteles_multa_prob"):
            multa = AJ.entero("carteles_multa")
            _cobrar(p, multa)
            return AJ.frase("frases_carteles_multa", n=f["n"], euros=euros(multa))
        ca = p.poc().get("campana") if arg and hasattr(p, "poc") and hasattr(p, "po_en_campana") and p.po_en_campana() else None
        if ca and arg in ca.get("cands", []):
            ca["apoyo"][arg] = ca["apoyo"].get(arg, 0) + AJ("carteles_puntos")
            q = p.po_persona(arg)
            return AJ.frase("frases_carteles", n=f["n"], candidato=q["nombre"] if q else arg)
        if arg:
            f["tarea"] = "carteles"                              # acabó la campaña: sigue con las pintadas
        p.cambiar_reputacion(AJ("carteles_fama"))
        return AJ.frase("frases_pintadas", n=f["n"], banda=p.j.banda_nombre or tr("tu banda"))

    def _venganza(self, f, banda, azar):
        p = self.p
        fuerza = (f.get("punteria", 50) + f.get("nervios", 50)) / 2.0
        if azar.random() * 100 < AJ("venganza_prob") * (0.5 + fuerza / 100.0):
            botin = azar.randint(AJ.entero("venganza_botin") // 2, AJ.entero("venganza_botin")) if AJ.entero("venganza_botin") else 0
            if botin:
                self._caja(botin)
            p.cambiar_reputacion(AJ("venganza_fama"))
            for o in p.banda_fichas():
                o["lealtad"] = min(100, int(o.get("lealtad", 50)) + AJ.entero("venganza_lealtad"))
            f["tarea"] = ""
            return AJ.frase("frases_venganza", n=f["n"], banda=banda, euros=euros(botin))
        tirada = azar.random() * 100
        f["tarea"] = ""
        if tirada < AJ("venganza_muere"):
            if hasattr(p, "fun_caido"):
                p.fun_caido(f, avisar=False)
            p.banda_echar(f["id"], callar=True)
            return AJ.frase("frases_venganza_muere", n=f["n"], banda=banda)
        if tirada < AJ("venganza_muere") + AJ("venganza_herido"):
            f["baja"] = p.dia + AJ.entero("herido_dias")
            return AJ.frase("frases_venganza_herido", n=f["n"], banda=banda)
        return ""


def _cobrar(p, n):
    """Cobra sin decir nada, de lo que llevas y si no del banco. Devuelve si había."""
    j = p.j
    if j.dinero + j.banco < n:
        return False
    quita = min(j.dinero, n)
    j.dinero -= quita
    j.banco -= n - quita
    return True
