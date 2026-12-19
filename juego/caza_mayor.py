"""La caza mayor del coto: los animales jefe, las batidas, las embestidas, los trofeos y los guisos para la taberna.

Todo dentro del coto y en regla: con la licencia de caza, el permiso de caza mayor y en temporada (ocio.py).

- Los animales jefe (opción «caza_mayor»): el jabalí rey, el lobo alfa y el oso pardo son presas de los datos marcadas
  como «jefe» (ocio.json, «presas_caza»), con su temporada, sus localidades y su peligro. No salen en una jornada normal:
  se cazan en un rececho con el guía del coto, que se paga y se reserva, y el mismo animal no vuelve a estar localizado
  hasta que pasan los días de su «espera». El rececho es una jornada de caza de oído (ocio_juegos.Caza) con ese animal solo.
- Las batidas (la misma opción): una vez al día, en temporada de caza mayor, pagas tu puesto y pasas la mañana esperando
  lo que levantan los batidores y la rehala. Con tu caballo (deportes.py), si está en forma, llegas antes al puesto y ves
  más; con tu perro, si tiene buen olfato (rastreo_caza.py), se une a la rehala. Lo que cobras son piezas de verdad: van
  a lo que llevas, cuentan para los encargos y dan trofeos.
- Las embestidas (opción «caza_embestidas»: normales, suaves o no): la pieza grande herida, o acorralada si te acercas
  demasiado, se te echa encima en vez de huir, cada presa con su probabilidad («embiste»), su daño y su lesión.
- Los trofeos (opción «caza_trofeos»): algunas piezas grandes, y siempre los animales jefe, dejan un trofeo. El
  taxidermista de la caseta lo monta en unos días; luego se vende a un coleccionista o se cuelga en casa.
- Los guisos (opción «caza_guisos»): en la taberna, la carne de caza con precinto se guisa por kilos y la taberna paga
  la olla. Se usa primero la carne que menos vale en crudo, y la taberna compra pocas ollas al día.

Los números y las frases, en ocio.json («caza_mayor») y en el editor. El dinero se justifica en un servidor que lleva la
cuenta (contenido.ingreso, fuente «vida»). Subsistema p.sis.caza_mayor; el estado en j.caza_mayor (estado_caza.py).
"""
import random

from . import contenido
from . import ocio
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AZAR = random.Random()

AJ = Ajustes("caza_mayor", {
    "rececho_cuota": 150, "rececho_segundos": 240,
    "batida_cuota": 90, "batida_horas": 6, "batida_ocasiones": 3, "batida_prob": 30, "batida_punteria": 2,
    "batida_caballo": 10, "batida_caballo_forma": 50, "batida_caballo_horas": 1, "batida_perro": 10, "batida_embestida": 30,
    "embestida_cerca": 25, "embestida_acorralada": 50, "embestida_suaves": 50,
    "trofeo_pct": 40, "taxidermia_precio": 150, "taxidermia_dias": 3, "trofeo_punto": 5,
    "guiso_kg": 5, "guiso_horas": 2, "guiso_precio": 50, "guiso_ollas_dia": 2,
}, {
    "frases_embestida": [tr("¡El animal se revuelve y se te echa encima! Te derriba y te llevas un buen golpe."),
                         tr("¡Carga contra ti entre los matorrales! No te da tiempo a apartarte del todo.")],
    "frases_trofeo": [tr("Tiene buena cabeza: te la guardas como trofeo para el taxidermista.")],
    "frases_batida_inicio": [tr("Suena la caracola: los batidores entran en el monte con la rehala y tú esperas en tu puesto.")],
    "sonidos_batida_inicio": ["caza_caracola"], "sonidos_batida": ["caza_batida"], "sonidos_embestida": ["caza_embestida"],
    "frases_batida_nada": [tr("Oyes ladrar a la rehala y algún disparo lejano, pero a tu puesto no entra ninguna pieza.")],
    "tipos_guiso": ["taberna"],
    "frases_guiso": [tr("En la cocina de la taberna guisas {kg} kilos de carne de caza con vino, laurel y verduras durante {h}. La taberna te paga {euros} por la olla.")],
}, cero=("batida_punteria", "batida_caballo", "batida_caballo_horas", "batida_perro", "batida_embestida", "trofeo_pct", "taxidermia_precio", "taxidermia_dias"))


def presas_jefe(p):
    """Los animales jefe de esta localidad."""
    aqui = p.mundo.id
    return [x for x in ocio.lista(p, "presas_caza") if x.get("jefe") and (not x.get("mapas") or aqui in x["mapas"])]


@registrar
class CazaMayor(Subsistema):
    nombre = "caza_mayor"

    def si(self):
        return bool(self.p.cfg["caza_mayor"]) and contenido.permite(self.p, "caza_mayor")

    def st(self):
        return self.j.caza_mayor

    def _permitido(self):
        return contenido.permite(self.p, "caza_mayor")

    # ------------------------------------------------------------------ lo que falta para cazar en regla
    def falta(self, presa):
        """Por qué no se puede cazar esa presa en regla ahora, en una frase, o cadena vacía."""
        p = self.p
        if presa.get("protegida"):
            return tr("Es una especie protegida.")
        if not ocio.en_temporada(p, presa):
            return tr("Ahora está en veda.")
        lic = ocio.licencia_para(p, presa)
        if lic is not None:
            return tr("Te falta {v}.").format(v=lic["nombre"])
        return ""

    # ------------------------------------------------------------------ los animales jefe
    def espera(self, presa):
        """Días que faltan para que el guía vuelva a tener localizado a ese animal (0: ya)."""
        ultimo = int(self.st().jefes.get(presa["id"], -9999))
        return max(0, ultimo + max(1, int(presa.get("espera", 14) or 14)) - self.p.dia)

    def recechar(self, l, presa):
        """El rececho de un animal jefe con el guía del coto: se paga, se reserva y se sale a por él."""
        p = self.p
        motivo = self.falta(presa)
        if not motivo and self.espera(presa):
            motivo = tr("El guía no lo tiene localizado: vuelve dentro de {d} días.").format(d=self.espera(presa))
        if motivo:
            p.app.son("error")
            p.decir(motivo, True)
            return False
        if not p.pagar(AJ.entero("rececho_cuota")):
            return False
        st = self.st()
        st.jefes = dict(st.jefes, **{presa["id"]: p.dia})
        p.decir(ocio.segun_genero(presa, tr("El guía te lleva a la querencia del {nombre}. Es un animal viejo y desconfiado: acércate agachado y no falles."),
                                  tr("El guía te lleva a la querencia de la {nombre}. Es un animal viejo y desconfiado: acércate agachado y no falles.")).format(nombre=presa["nombre"]), True)
        return ocio.salir_a_cazar(p, l, {"jefe": presa["id"], "segundos": AJ("rececho_segundos")})

    def jefe_abatido(self, presa):
        st = self.st()
        st.abatidos = dict(st.abatidos, **{presa["id"]: int(st.abatidos.get(presa["id"], 0)) + 1})
        self.p.j.stats["caza_jefes"] = self.p.j.stats.get("caza_jefes", 0) + 1
        self.p.son("aplausos", cat="interfaz", vol=0.5)

    # ------------------------------------------------------------------ las batidas
    def presas_batida(self):
        aqui = self.p.mundo.id
        return [x for x in ocio.lista(self.p, "presas_caza") if x.get("batida") and not x.get("jefe") and (not x.get("mapas") or aqui in x["mapas"])
                and ocio.en_temporada(self.p, x)]

    def caballo(self):
        """Tu caballo, si lo tienes y está en forma para el monte: su ficha (deportes.py), o None."""
        c = self.j.deportes.caballo
        return c if c and self.p.sis.deportes.activo() and int(c.get("forma", 0)) >= AJ("batida_caballo_forma") else None

    def motivo_batida(self):
        if int(self.st().batida) == self.p.dia:
            return tr("Hoy ya has salido de batida. La próxima, mañana.")
        presas = self.presas_batida()
        if not presas:
            return tr("No es temporada de caza mayor en este coto: hoy no hay batida.")
        falta = self.falta(presas[0])
        return falta

    def batida(self, azar=None):
        azar = azar or AZAR
        p = self.p
        motivo = self.motivo_batida()
        if motivo:
            p.app.son("error")
            return motivo
        if not p.pagar(AJ.entero("batida_cuota")):
            return ""
        st = self.st()
        st.batida = p.dia
        caballo = self.caballo()
        perro = p.sis.rastreo_caza.perro_propio()
        horas = max(1.0, AJ("batida_horas") - (AJ("batida_caballo_horas") if caballo else 0))
        prob = AJ("batida_prob") + AJ("batida_punteria") * p.nivel("punteria") + (AJ("batida_caballo") if caballo else 0) + (AJ("batida_perro") if perro else 0)
        p.son(AJ.sonido("sonidos_batida_inicio", azar), vol=0.7)          # la caracola abre la montería
        p.son(AJ.sonido("sonidos_batida", azar), vol=0.5)                  # y la rehala entra en el monte
        partes = [AJ.frase("frases_batida_inicio", rng=azar)]
        if caballo:
            caballo["forma"] = max(0, int(caballo["forma"]) - 10)
            caballo["ultimo"] = p.dia
            partes.append(tr("Llegas al puesto a lomos de {n}, que conoce el monte.").format(n=caballo["n"]))
        if perro:
            partes.append(tr("{perro} se une a la rehala.").format(perro=perro[0]))
        presas = self.presas_batida()
        cobradas, avisos = [], []
        for _ in range(max(1, AJ.entero("batida_ocasiones"))):
            if azar.random() * 100 >= min(95.0, prob):
                continue
            pr = azar.choices(presas, weights=[max(1.0, float(x.get("prob", 10) or 10)) for x in presas])[0]
            pieza = ocio.nueva_pieza(p, pr, azar.uniform(0.25, 0.6) + p.nivel("punteria") * 0.04, azar)
            ocio.estado(p)["capturas"].append(pieza)
            p.j.stats["caza"] = p.j.stats.get("caza", 0) + 1
            cobradas.append(pr)
            p.son("disparo_escopeta", vol=0.6)
            for t in (p.sis.encargos_caza.al_abatir(pr), self.al_abatir(pieza, pr, azar)):
                if t:
                    avisos.append(t)
            if azar.random() * 100 < AJ("batida_embestida"):
                t = self.embestir(pr, True, azar)
                if t:
                    avisos.append(t)
        p.pasar_horas(horas)
        if not cobradas:
            partes.append(AJ.frase("frases_batida_nada", rng=azar))
        else:
            p.son("recoger", vol=0.6)
            cuenta = {}
            for pr in cobradas:
                cuenta[pr["id"]] = cuenta.get(pr["id"], 0) + 1
            partes.append(tr("Al acabar la batida has cobrado {v}.").format(v=", ".join(ocio.cuantas(ocio.presa_de(p, k), n) for k, n in cuenta.items())))
        return " ".join(partes + avisos)

    # ------------------------------------------------------------------ las embestidas
    def modo_embestidas(self):
        v = self.p.cfg["caza_embestidas"]
        return v if v in ("normales", "suaves", "no") else "normales"

    def embestir(self, presa, herida=False, rng=random):
        """¿Se te echa encima? herida: le has dado sin abatirla; si no, la has acorralado al acercarte. Devuelve la frase,
        o cadena vacía si huye como siempre."""
        modo = self.modo_embestidas()
        pct = float(presa.get("embiste", 0) or 0)
        if modo == "no" or pct <= 0:
            return ""
        if not herida:
            pct *= AJ("embestida_acorralada") / 100.0
        if modo == "suaves":
            pct *= AJ("embestida_suaves") / 100.0
        if rng.random() * 100 >= pct:
            return ""
        p = self.p
        dano = float(presa.get("dano", 10) or 10) * (AJ("embestida_suaves") / 100.0 if modo == "suaves" else 1.0)
        p.j.salud = max(10.0, p.j.salud - dano)                  # te deja maltrecho, pero no te mata en mitad del monte
        self.st().embestidas += 1
        p.son(AJ.sonido("sonidos_embestida", rng), vol=0.9)
        p.app.vibrar(0.9, 0.5, 300)
        t = AJ.frase("frases_embestida", rng=rng)
        if modo == "normales" and presa.get("lesion"):
            p.vc_lesionar(presa["lesion"])                       # dice ella lo que tienes y cómo se cura
        return t

    # ------------------------------------------------------------------ los trofeos
    def trofeos_si(self):
        return bool(self.p.cfg["caza_trofeos"]) and self._permitido()

    def al_abatir(self, pieza, presa, rng=random):
        """Al cobrar una pieza: si tiene buena cabeza, el trofeo. Devuelve la frase, o cadena vacía."""
        base = float(presa.get("trofeo", 0) or 0)
        if not self.trofeos_si() or base <= 0 or (not presa.get("jefe") and rng.random() * 100 >= AJ("trofeo_pct")):
            return ""
        f = 0.8 + 0.1 * (ocio.calidad_pieza(pieza) - 1) if ocio.calidad_activa(self.p) else 1.0
        st = self.st()
        st.trofeos = st.trofeos + [{"presa": presa["id"], "nombre": presa["nombre"], "puntos": int(round(base * f)), "montado": False, "listo": -1,
                                    "furtivo": bool(pieza.get("furtiva"))}]
        return AJ.frase("frases_trofeo", rng=rng)

    def valor(self, t):
        return int(t.get("puntos", 0)) * AJ.entero("trofeo_punto")

    def _sin_montar(self):
        return [t for t in self.st().trofeos if not t.get("montado") and not t.get("furtivo")]

    def _listos(self):
        return [t for t in self.st().trofeos if t.get("montado") and int(t.get("listo", 0)) <= self.p.dia]

    def _en_taller(self):
        return [t for t in self.st().trofeos if t.get("montado") and int(t.get("listo", 0)) > self.p.dia]

    def montar(self):
        p = self.p
        trofeos = self._sin_montar()
        if not trofeos:
            return tr("No llevas trofeos que montar.")
        if not p.pagar(AJ.entero("taxidermia_precio") * len(trofeos)):
            return ""
        listo = p.dia + AJ.entero("taxidermia_dias")
        for t in trofeos:
            t["montado"], t["listo"] = True, listo
        p.son("cocina_cortar", vol=0.5)
        return (tr("Dejas el trofeo al taxidermista. Estará montado el día {d}.") if len(trofeos) == 1 else
                tr("Dejas {n} trofeos al taxidermista. Estarán montados el día {d}.")).format(n=len(trofeos), d=listo)

    def vender_trofeos(self):
        p = self.p
        trofeos = self._listos()
        if not trofeos:
            return tr("El taxidermista no tiene ningún trofeo tuyo terminado.")
        total = sum(self.valor(t) for t in trofeos)
        st = self.st()
        st.trofeos = [t for t in st.trofeos if t not in trofeos]
        contenido.ingreso(p, "vida", total)
        p.dar_dinero(total)
        p.son("dinero", cat="interfaz")
        return (tr("Un coleccionista te compra el trofeo montado por {euros}.") if len(trofeos) == 1 else
                tr("Un coleccionista te compra {n} trofeos montados por {euros}.")).format(n=len(trofeos), euros=euros(total))

    def colgar(self):
        trofeos = self._listos()
        if not trofeos:
            return tr("El taxidermista no tiene ningún trofeo tuyo terminado.")
        st = self.st()
        st.trofeos = [t for t in st.trofeos if t not in trofeos]
        st.colgados = st.colgados + [{"presa": t["presa"], "nombre": t["nombre"], "puntos": t["puntos"]} for t in trofeos]
        self.p.son("recoger", vol=0.6)
        return (tr("Te llevas el trofeo para colgarlo en casa. Ya tienes {total}.") if len(trofeos) == 1 else
                tr("Te llevas {n} trofeos para colgarlos en casa. Ya tienes {total}.")).format(n=len(trofeos), total=len(st.colgados))

    def trofeos_txt(self):
        st = self.st()
        partes = []
        if self._sin_montar():
            partes.append(tr("Sin montar: {n}.").format(n=len(self._sin_montar())))
        if self._en_taller():
            partes.append(tr("En el taxidermista: {n}, listos el día {d}.").format(n=len(self._en_taller()), d=max(int(t["listo"]) for t in self._en_taller())))
        if self._listos():
            partes.append(tr("Montados y listos para recoger: {n}, que valen {euros}.").format(n=len(self._listos()), euros=euros(sum(self.valor(t) for t in self._listos()))))
        if st.colgados:
            partes.append(tr("Colgados en casa: {n}.").format(n=len(st.colgados)))
        return tr("Tus trofeos de caza.") + " " + (" ".join(partes) if partes else tr("No tienes ninguno."))

    def opciones_trofeos(self, arriba=None):
        """En la caseta del coto: el taxidermista y el coleccionista."""
        if not self.trofeos_si() or not (self.st().trofeos or self.st().colgados):
            return []
        app = self.p.app

        def hacer(f):
            def g():
                t = f()
                if t:
                    app.decir(t, True)
                if arriba is not None:
                    arriba.refrescar(False)
            return g
        o = [Opcion(lambda: self.trofeos_txt(), ayuda=tr("Los trofeos que llevas, los que tiene el taxidermista y los que tienes colgados en casa."))]
        if self._sin_montar():
            o.append(Opcion(lambda: tr("Llevar los trofeos al taxidermista: {euros}, {d} días").format(
                euros=euros(AJ.entero("taxidermia_precio") * len(self._sin_montar())), d=AJ.entero("taxidermia_dias")), hacer(self.montar),
                ayuda=tr("Monta la cabeza o la cuerna: {euros} cada uno. Luego se vende a un coleccionista o te lo cuelgas en casa.").format(euros=euros(AJ.entero("taxidermia_precio")))))
        if self._listos():
            o.append(Opcion(lambda: tr("Vender los trofeos montados a un coleccionista: {euros}").format(euros=euros(sum(self.valor(t) for t in self._listos()))),
                            hacer(self.vender_trofeos), ayuda=tr("Cada trofeo vale según su puntuación: la del animal y lo limpio del tiro.")))
            o.append(Opcion(tr("Llevarte los trofeos montados para colgarlos en casa"), hacer(self.colgar),
                            ayuda=tr("No te dan dinero, pero son tuyos: se dicen en tus trofeos de caza.")))
        return o

    # ------------------------------------------------------------------ los guisos
    def guisos_si(self):
        return bool(self.p.cfg["caza_guisos"]) and self._permitido()

    def kg_legales(self):
        return sum(ocio.kg_pieza(self.p, x) for x in ocio.legales(self.p))

    def ollas_hoy(self):
        g = self.st().guisos
        return int(g.get("n", 0)) if int(g.get("dia", -1)) == self.p.dia else 0

    def _carne_para_guiso(self):
        """Qué carne se va a usar (la que menos vale el kilo en crudo, primero) y lo que valdría en crudo: ([(pieza, kg)], euros)."""
        p = self.p
        falta = AJ("guiso_kg")
        uso, crudo = [], 0.0
        piezas = sorted((x for x in ocio.legales(p) if ocio.kg_pieza(p, x) > 0),
                        key=lambda x: ocio.valor_pieza(p, dict(x, piel=0)) / ocio.kg_pieza(p, x))
        for x in piezas:
            if falta <= 0:
                break
            kg = min(falta, ocio.kg_pieza(p, x))
            uso.append((x, kg))
            crudo += ocio.valor_pieza(p, dict(x, piel=0)) * kg / ocio.kg_pieza(p, x)
            falta -= kg
        return (uso, int(round(crudo))) if falta <= 0.001 else ([], 0)

    def guisar(self):
        p = self.p
        if self.ollas_hoy() >= AJ.entero("guiso_ollas_dia"):
            p.app.son("error")
            return tr("La taberna ya tiene bastante guiso de caza por hoy. Vuelve mañana.")
        uso, _ = self._carne_para_guiso()
        if not uso:
            p.app.son("error")
            return tr("Para una olla de guiso hacen falta {kg} kilos de carne de caza con precinto.").format(kg=AJ.entero("guiso_kg"))
        o = ocio.estado(p)
        for x, kg in uso:
            total = ocio.kg_pieza(p, x)
            queda = max(0.0, total - kg)
            x["carne"] = int(round(int(x.get("carne", 0) or 0) * queda / total)) if total else 0
            x["kg"] = round(queda, 1)
        o["capturas"] = [x for x in o["capturas"] if ocio.kg_pieza(p, x) > 0 or int(x.get("piel", 0) or 0) > 0]
        precio = AJ.entero("guiso_precio")
        st = self.st()
        st.guisos = {"dia": p.dia, "n": self.ollas_hoy() + 1}
        p.pasar_horas(AJ("guiso_horas"))
        contenido.ingreso(p, "vida", precio)
        p.dar_dinero(precio)
        p.son("cocina_hervir", vol=0.7)
        return AJ.frase("frases_guiso", kg=AJ.entero("guiso_kg"), h=ocio.horas_txt(AJ("guiso_horas")), euros=euros(precio))

    def opciones_local(self, l):
        """En la taberna: guisar la carne de caza y vendérsela."""
        if not self.guisos_si() or l.tipo not in AJ.lista("tipos_guiso") or self.kg_legales() < AJ("guiso_kg"):
            return []
        app = self.p.app

        def f():
            app.decir(self.guisar(), True)
        return [Opcion(lambda: tr("Guisar {kg} kilos de carne de caza para la taberna: te pagan {euros} por la olla, y en crudo esa carne vale {crudo}").format(
            kg=AJ.entero("guiso_kg"), euros=euros(AJ.entero("guiso_precio")), crudo=euros(self._carne_para_guiso()[1])), f,
            ayuda=tr("Se usa primero la carne que menos vale en crudo, como la del jabalí o el ciervo. Tardas {h} en la cocina y la taberna compra {n} ollas al día como mucho.").format(
                h=ocio.horas_txt(AJ("guiso_horas")), n=AJ.entero("guiso_ollas_dia")))]

    # ------------------------------------------------------------------ en la caseta y en el móvil
    def opciones_coto(self, l, arriba=None):
        """En la caseta del coto: el rececho de los animales jefe y la batida."""
        if not self.si():
            return []
        app = self.p.app
        o = []
        jefes = presas_jefe(self.p)
        if jefes:
            def menu_jefes():
                def ops():
                    out = []
                    for pr in jefes:
                        motivo = self.falta(pr) or (tr("El guía no lo tiene localizado: vuelve dentro de {d} días.").format(d=self.espera(pr)) if self.espera(pr) else "")
                        out.append(Opcion(tr("{nombre}: {estado}").format(nombre=pr["nombre"], estado=motivo or tr("localizado, {euros} con el guía").format(euros=euros(AJ.entero("rececho_cuota")))),
                                          lambda pr=pr: (app.cerrar(m), self.recechar(l, pr)),
                                          ayuda=pr.get("desc", "") + " " + tr("Hace falta la licencia de caza, el permiso de caza mayor y que sea su temporada. Después de cada rececho, el guía tarda unos días en volver a localizarlo.")))
                    out.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
                    return out
                m = Menu(app, tr("Rececho de los animales jefe"), ops)
                app.abrir(m)
            o.append(Opcion(tr("Rececho de un animal jefe, con el guía del coto"), menu_jefes,
                            ayuda=tr("Los animales más grandes y viejos del monte, como el jabalí rey. Solo se cazan en un rececho con el guía, que se paga aparte. Son desconfiados y peligrosos.")))

        def batida():
            t = self.batida()
            if t:
                app.decir(t, True)
            if arriba is not None:
                arriba.refrescar(False)
        o.append(Opcion(lambda: tr("Salir de batida: puesto por {euros}, {h}").format(euros=euros(AJ.entero("batida_cuota")), h=ocio.horas_txt(AJ("batida_horas"))), batida,
                        ayuda=tr("Una vez al día, en temporada de caza mayor y con el permiso. Esperas en tu puesto lo que levantan los batidores y los perros; lo que cobres va a lo que llevas. "
                                 "Con tu caballo en forma llegas antes y ves más; tu perro, si tiene buen olfato, se une a la rehala.")))
        return o

    def opciones_campo(self, Opcion_):
        """En el móvil, en El campo: tus trofeos de caza, si tienes alguno."""
        if not self.trofeos_si() or not (self.st().trofeos or self.st().colgados):
            return []
        return [Opcion_(lambda: self.trofeos_txt(), None, ayuda=tr("Los trofeos se llevan al taxidermista y se recogen en la caseta del coto."))]


def opciones(si_no, lista_p):
    return [si_no("caza_mayor", tr("Animales jefe y batidas en el coto"),
                  tr("Con sí, que es lo de serie, en la caseta del coto puedes salir de batida una vez al día y recechar con el guía a los animales jefe: el jabalí rey, "
                     "el lobo alfa y el oso pardo, en sus cotos y temporadas. Todo con la licencia de caza y el permiso de caza mayor. Con no, el coto no los ofrece.")),
            lista_p("caza_embestidas", tr("Piezas que se te echan encima"),
                    {"normales": tr("normales"), "suaves": tr("suaves"), "no": tr("no")},
                    tr("Si una pieza grande, como un jabalí, queda herida o la acorralas, puede embestirte en vez de huir. Normales, que es lo de serie: con su golpe "
                       "y, a veces, una herida o una costilla rota que se cura en el hospital. Suaves: menos a menudo, con menos daño y sin lesiones. No: siempre huyen.")),
            si_no("caza_trofeos", tr("Trofeos de caza"),
                  tr("Con sí, que es lo de serie, algunas piezas grandes y todos los animales jefe dejan un trofeo. En la caseta del coto el taxidermista lo monta en unos días, "
                     "y luego lo vendes a un coleccionista o te lo cuelgas en casa. Con no, no hay trofeos.")),
            si_no("caza_guisos", tr("Guisos de caza para la taberna"),
                  tr("Con sí, que es lo de serie, en la taberna puedes guisar la carne de caza con precinto, cinco kilos por olla, y la taberna te la paga. "
                     "Se dice lo que valdría esa carne en crudo, para que elijas. Con no, la carne solo se vende."))]
