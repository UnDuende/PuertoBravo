"""Las sedes de tu banda en el mapa y las bases de las bandas rivales (1.8.5, foro, mensaje 1013). Opciones «sedes_mapa»
y «asaltos_sede» (Opciones, Tu banda, tu armero y tu taller).

Antes la sede (piso franco, trastienda, almacén o nave) era solo un nombre que se compraba desde el móvil: no estaba en
ningún sitio, solo se tenía una y la caja era un número. Ahora:

- Cada sede es un lugar del mapa, en uno de tus barrios, con su puerta, en el GPS y en el radar. Se pueden tener varias,
  y sus plazas se suman (hasta el tope de la banda). El mantenimiento de cada una se paga cada medianoche.
- Dentro: la caja de la banda, con su libro de movimientos; el armero (arsenal_banda.py); pasar lista; reforzar la
  puerta; dar una fiesta a los tuyos (sube la lealtad, cuesta y hace ruido); y los cumpleaños de los tuyos: si lo
  celebras, se acuerdan; si se te olvida, también. Lo que traen los que venden puede ir a la caja en vez de a tu bolsillo.
- Los de tu banda con la tarea de vigilar el barrio de una sede la vigilan.
- Asaltos: una banda rival puede ir a por una sede, porque ahí están la caja y las armas. Se avisa antes; si estás cerca
  a esa hora, la defiendes tú, a tiros; si no, la defienden la puerta y los vigilantes. Si cae, se pierde parte de la
  caja y del armero.
- Un negocio que has comprado o un edificio que has construido (modo constructor) puede ser también una sede: en su menú,
  «Hacer de este sitio una sede de tu banda». Si deja de ser tuyo, deja de ser sede.
- La policía también va: de tarde en tarde registra una sede, más a menudo cuantas más armas hay en el armero y si la caja
  recibe lo de la venta, y se lleva parte de las armas con una multa.
- Cada banda rival tiene su base fija en uno de sus barrios. Se ve en el mapa, y el golpe a su escondite de la
  reconquista va siempre allí.

Con «como antes», la sede es un nombre, como antes de la 1.8.5. Subsistema p.sis.sedes; el estado en j.sedes
(estado_evolucion.py). Los números y las frases, en los datos (evolucion.json, sección sedes_mapa) y en el editor.
"""
import random

from . import contenido
from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar
from . import banda_propia as BP, coaliciones, epocas, gente as G, menus_banda, mudanza
from .gente import BANDAS
from .mundo import Lugar
from .formato import euros
from .menus import Menu, Menu as _M, Opcion

PREFIJO = "sede_banda_"
PREFIJO_BASE = "base_rival_"

AJ = Ajustes("sedes_mapa", {
    "resistencia": 40, "resistencia_max": 200, "refuerzo": 20, "refuerzo_precio": 1500, "vigilante": 15, "fiesta_precio": 60, "fiesta_lealtad": 6,
    "fiesta_dias": 7, "fiesta_policia_pct": 20, "fiesta_multa": 800, "cumple_precio": 150, "cumple_lealtad": 10, "cumple_olvido": 3, "anio_dias": 90,
    "asalto_raros": 3, "asalto_normales": 7, "asalto_frecuentes": 12, "asalto_fuerza": 60, "asalto_caja_pct": 40, "asalto_armas_pct": 40,
    "asalto_resistencia": 30, "asalto_cerca": 200, "asalto_enemigos": 4, "libro": 40, "plazas_local": 8,
    "entrenan": 3, "entreno_meritos": 1, "recluta_mas_pct": 100, "escondite_estrellas": 3,
    "registro_pct": 1, "registro_por_arma": 0.1, "registro_max_armas": 4, "registro_droga": 2, "registro_armas_pct": 50, "registro_multa": 2500,
    "traslado_precio": 2000, "traslado_dias": 7, "traslado_resistencia_pct": 50,
}, {
    "frases_entras": [tr("La sede de {banda}: {tipo}. Te saludan los que están.")],
    "frases_asalto_aviso": [tr("Te llega un chivatazo: {rival} va a asaltar tu sede de {barrio} hoy a las {hora}.")],
    "frases_asalto_defiende": [tr("{rival} llega a tu sede de {barrio}. ¡A defenderla!")],
    "frases_asalto_aguanta": [tr("{rival} intentó asaltar tu sede de {barrio}, pero la puerta y los tuyos aguantaron.")],
    "frases_asalto_cae": [tr("{rival} ha asaltado tu sede de {barrio}: se han llevado {euros} euros de la caja y {armas} armas.")],
    "frases_fiesta": [tr("Fiesta en la sede: música, comida y bebida para los tuyos. Te lo agradecen.")],
    "frases_fiesta_policia": [tr("La fiesta se oye desde la calle y viene la policía: multa de {multa} euros.")],
    "frases_cumple": [tr("Hoy es el cumpleaños de {n}.")],
    "frases_cumple_fiesta": [tr("Celebráis el cumpleaños de {n} en la sede. No lo olvidará.")],
    "frases_cumple_olvido": [tr("Se te pasó el cumpleaños de {n}, y se ha notado.")],
    "frases_local_sede": [tr("{lugar} es desde hoy una sede de tu banda: {n} plazas más. La caja y el armero, dentro.")],
    "frases_registro": [tr("La policía ha registrado tu sede de {barrio}: se llevan {n} armas del armero y te multan con {multa} euros.")],
    "frases_registro_limpio": [tr("La policía ha registrado tu sede de {barrio}, pero no ha encontrado nada irregular.")],
    "frases_uso_entrenamiento": [tr("En la sede de {barrio}, los tuyos entrenan: {n} ganan méritos.")],
    "frases_escondite": [tr("Te metes en la sede de {barrio} y echas el cierre. La policía pasa de largo: ya no te buscan.")],
    "frases_base": [tr("La base de {banda}. Desde fuera se oye que hay gente dentro.")],
    "frases_traslado": [tr("Recogéis la caja, las armas y los colchones y os mudáis a {barrio}. La puerta nueva todavía no aguanta como la vieja."),
                        tr("Una noche de furgonetas y cajas: la sede está ahora en {barrio}. En el barrio de antes ya no os ven.")],
    "frases_elegida": [tr("La sede queda en {barrio}: la tienes en el GPS, en Lugares.")],
}, cero=("traslado_precio", "traslado_dias", "traslado_resistencia_pct", "vigilante", "fiesta_policia_pct", "fiesta_multa", "cumple_olvido", "asalto_raros", "asalto_normales", "asalto_frecuentes", "asalto_caja_pct",
         "asalto_armas_pct", "asalto_resistencia", "registro_pct", "registro_por_arma", "registro_max_armas", "registro_droga", "registro_armas_pct", "registro_multa"))

USOS = ("ninguno", "entrenamiento", "reclutamiento", "escondite")
BARRIO_MODOS = ("elegir", "trasladar", "auto")


def nombre_uso(u):
    return {"ninguno": tr("nada en especial"), "entrenamiento": tr("entrenar a los tuyos"), "reclutamiento": tr("captar gente"),
            "escondite": tr("escondite de la policía")}.get(u, tr("nada en especial"))


AYUDA_USO = tr("Para qué usáis esta sede, además de lo de siempre. Entrenar: cada día, algunos de los tuyos ganan méritos para ascender. Captar gente: "
               "llega más gente a pedir entrar en tu banda. Escondite: si entras en ella con poca búsqueda, la policía te pierde la pista. Intro lo cambia.")

NOMBRES_TIPO = {"piso_franco": tr("un piso franco"), "trastienda": tr("una trastienda"), "almacen": tr("un almacén"), "nave": tr("una nave")}


def mapa_activo(p):
    try:
        return p.cfg["sedes_mapa"] != "antes"
    except (KeyError, TypeError, AttributeError):
        return True


def plazas(j):
    """Las plazas de todas tus sedes (banda_propia.cupo). Sin la lista, la sede de antes."""
    st = getattr(j, "sedes", None)
    lista = getattr(st, "lista", None) if st is not None else None
    if lista:
        return sum(AJ.entero("plazas_local") if x.get("tipo") == "local" else int((next((s for s in BP.SEDES if s["id"] == x.get("tipo")), None) or {}).get("plazas", 0))
                   for x in lista)
    return None


@registrar
class Sedes(Subsistema):
    nombre = "sedes"

    def __init__(self, p):
        super().__init__(p)
        self._t = 0.0
        self._firma = None

    def conectar(self, eventos):
        eventos.escuchar("tiempo", self._al_tiempo)
        eventos.escuchar("dia_nuevo", self._al_dia)

    def activo(self):
        p = self.p
        return mapa_activo(p) and contenido.permite(p, "sedes_banda") and hasattr(p, "bp_activa") and p.bp_activa()

    # ------------------------------------------------------------------ tus sedes
    def lista(self):
        return self.j.sedes.lista

    def def_tipo(self, tipo):
        if tipo == "local":                                      # un negocio tuyo o un edificio que has construido (foro, mensaje 1021)
            return {"id": "local", "nombre": tr("local propio"), "plazas": AJ.entero("plazas_local"), "mantenimiento": 0}
        return next((s for s in BP.SEDES if s["id"] == tipo), None) or {}

    def nombre_barrio(self, x):
        m = self._mapa(x.get("mapa"))
        return next((b["nombre"] for b in getattr(m, "barrios", []) if b["id"] == x.get("barrio")), x.get("barrio", "")) if m else x.get("barrio", "")

    def _mapa(self, mid):
        mapas = getattr(self.p, "mapas", None) or {}
        return mapas.get(mid) if mid else None

    def al_comprar(self, s):
        """banda_propia.bp_comprar_sede: con el mapa, una sede más en uno de tus barrios; si no, la de siempre."""
        p, bp = self.p, self.p.bp()
        if not mapa_activo(p):
            bp["sede"] = s["id"]
            return ""
        self._migrar()
        terr = list(p.j.territorios) or [""]
        cuenta = {b: sum(1 for x in self.lista() if x.get("barrio") == b) for b in terr}
        barrio = min(terr, key=lambda b: cuenta.get(b, 0))
        uid = max([int(x.get("uid", 0)) for x in self.lista()] + [0]) + 1
        mapa = epocas.mapa_de_barrio(p, barrio, getattr(p, "mundo", None)) if barrio else None      # la localidad de ese barrio, no la de donde estás
        self.lista().append({"uid": uid, "tipo": s["id"], "mapa": getattr(mapa or p.mundo, "id", ""), "barrio": barrio, "xy": None,
                             "resistencia": AJ.entero("resistencia")})
        bp["sede"] = max(self.lista(), key=lambda x: int(self.def_tipo(x["tipo"]).get("plazas", 0)))["tipo"]
        self.colocar(forzar=True)
        return tr("Está en {barrio}: la tienes en el GPS, en Lugares.").format(barrio=self.nombre_barrio(self.lista()[-1]))

    def _migrar(self):
        """Una partida de antes, con su sede sin sitio: la sede pasa a estar en el mapa, en tu primer barrio."""
        bp = self.p.bp()
        if not self.lista() and bp.get("sede") and self.p.j.territorios:
            self.lista().append({"uid": 1, "tipo": bp["sede"], "mapa": getattr(self.p.mundo, "id", ""), "barrio": self.p.j.territorios[0], "xy": None,
                                 "resistencia": AJ.entero("resistencia")})

    def mantenimiento(self):
        """Lo que cuestan todas tus sedes cada medianoche (banda_propia.bp_mantenimiento), o None si va como antes."""
        if not mapa_activo(self.p) or not self.lista():
            return None
        return sum(int(self.def_tipo(x["tipo"]).get("mantenimiento", 0)) for x in self.lista())

    def precio(self, s):
        """Con el mapa, una sede nueva cuesta lo suyo: no se cambia la de antes."""
        return int(s["precio"]) if mapa_activo(self.p) else None

    # ------------------------------------------------------------------ en el mapa
    def _quiere(self):
        """{id del lugar: (mapa, dict del lugar, barrio)}: tus sedes y las bases rivales."""
        p = self.p
        out = {}
        if not self.activo():
            return out
        self._migrar()
        nombre_banda = p.j.banda_nombre or tr("tu banda")
        for x in self.lista():
            if x.get("lugar"):
                continue                                         # un local tuyo: la sede está en su propio sitio
            d = self.def_tipo(x["tipo"])
            out[PREFIJO + str(x["uid"])] = (x["mapa"], {"id": PREFIJO + str(x["uid"]), "nombre": tr("{tipo} de {banda}").format(tipo=str(d.get("nombre", x["tipo"])).capitalize(), banda=nombre_banda),
                                                         "tipo": "sede_banda", "desc": tr("Una sede de tu banda."), "sonido": "lugar_casa", "sede": x["uid"]}, x["barrio"])
        m = p.mundo
        if getattr(m, "tipo", "") == "ciudad":
            libres = [x for x in getattr(m, "barrios", []) if x["id"] not in p.j.territorios]
            for b in BANDAS:
                if not G.activa_en(b, m.id):
                    continue                                     # una banda de la ciudad de un mod no tiene base aquí
                barrios = [x for x in libres if (p.banda_de_barrio(x) if hasattr(p, "banda_de_barrio") else x.get("banda")) == b["nombre"]]
                if barrios:                                      # solo donde manda: en uno de sus barrios, siempre el mismo
                    bx = random.Random(f"base:{getattr(p.j, 'semilla', 0)}:{b['nombre']}").choice(barrios)
                    lid = PREFIJO_BASE + str(b["id"]).lower().replace(" ", "_")
                    out[lid] = (m.id, {"id": lid, "nombre": tr("La base de {banda}").format(banda=b["nombre"]), "tipo": "base_rival", "desc": tr("Una banda rival se reúne aquí."),
                                       "sonido": "lugar_generico", "banda": b["nombre"]}, bx["id"])
        return out

    def colocar(self, forzar=False):
        p = self.p
        mapas = getattr(p, "mapas", None)
        if not mapas:
            return
        quiere = self._quiere()
        firma = tuple(sorted(quiere))
        hay = {k for m in mapas.values() for k in m.lugares if str(k).startswith((PREFIJO, PREFIJO_BASE))}
        if not forzar and firma == self._firma and hay == set(quiere):
            return
        self._firma = firma
        for m in mapas.values():
            for dic in (m.lugares, getattr(m, "lugares_todos", {})):
                for k in [k for k in dic if str(k).startswith((PREFIJO, PREFIJO_BASE)) and k not in quiere]:
                    dic.pop(k, None)
        for k in [k for k in p.lugares if str(k).startswith((PREFIJO, PREFIJO_BASE)) and k not in quiere]:
            p.lugares.pop(k, None)
        xy_guardado = self.j.sedes.xy
        for lid, (mid, dl, barrio) in quiere.items():
            m = mapas.get(mid)
            if m is None:
                continue
            if lid in m.lugares:
                p.lugares[lid] = m.lugares[lid]
                continue
            todos = getattr(m, "lugares_todos", m.lugares)
            ancla = next((l for l in todos.values() if not str(l.id).startswith((PREFIJO, PREFIJO_BASE, "cons_")) and l.tipo not in ("salida", "embarcadero")
                          and _barrio(m, l) == barrio), None) or next((l for l in todos.values() if l.tipo not in ("salida", "embarcadero")), None)
            if ancla is None:
                continue
            d = dict(dl)
            d["xy"] = list(xy_guardado.get(lid) or [ancla.x, ancla.y])
            lugar = Lugar(d, m)
            if xy_guardado.get(lid) and barrio and _barrio(m, lugar) != barrio:      # trasladada, o una base que estaba donde su banda no manda
                xy_guardado.pop(lid, None)
                d["xy"] = [ancla.x, ancla.y]
                lugar = Lugar(d, m)
            if not xy_guardado.get(lid):
                mudanza._situar(lugar, ancla, m)
                xy_guardado[lid] = [round(lugar.x, 2), round(lugar.y, 2)]
                for k in ("bloque", "lado", "pos"):
                    lugar.d.pop(k, None)
            lugar.d["xy"] = [lugar.x, lugar.y]
            m.lugares[lid] = lugar
            if hasattr(m, "lugares_todos"):
                m.lugares_todos[lid] = lugar
            p.lugares[lid] = lugar

    def base_de(self, banda):
        """El lugar de la base de una banda rival en esta localidad, o None (reconquista.empezar_golpe)."""
        if not self.activo():
            return None
        return next((l for l in self.p.mundo.lugares.values() if l.tipo == "base_rival" and l.d.get("banda") == banda), None)

    def sede_de_lugar(self, l):
        uid = l.d.get("sede") if l is not None else None
        return next((x for x in self.lista() if x.get("uid") == uid or (x.get("lugar") and x.get("lugar") == getattr(l, "id", None))), None)

    # ------------------------------------------------------------------ en qué barrio está cada sede: elegirlo y trasladarla
    def modo_barrio(self):
        """La opción «sedes_barrio»: elegir (al comprar eliges el barrio, y se puede trasladar), trasladar o auto."""
        try:
            v = self.p.cfg["sedes_barrio"]
        except (KeyError, TypeError, AttributeError):
            v = "elegir"
        return v if v in BARRIO_MODOS else "elegir"

    def barrios_tuyos(self):
        """[(localidad, barrio)] de tus barrios, primero los de la localidad donde estás."""
        p = self.p
        out = []
        for bid in p.j.territorios:
            m = epocas.mapa_de_barrio(p, bid, getattr(p, "mundo", None))
            b = next((y for y in getattr(m, "barrios", []) or [] if y.get("id") == bid), None) if m is not None else None
            if b is not None and getattr(m, "tipo", "") != "mar":
                out.append((m, b))
        aqui = getattr(getattr(p, "mundo", None), "id", None)
        return sorted(out, key=lambda mb: mb[0].id != aqui)

    def motivo_traslado(self, x):
        """Por qué no se puede trasladar esa sede ahora, o vacío si se puede."""
        p = self.p
        if self.modo_barrio() == "auto":
            return tr("Con la opción de las sedes en el barrio que elige el juego, no se trasladan.")
        if x.get("lugar"):
            return tr("Es un local tuyo: la sede está en él.")
        if not [mb for mb in self.barrios_tuyos() if mb[1]["id"] != x.get("barrio")]:
            return tr("No tienes otro barrio adonde llevarla.")
        hasta = int(x.get("trasladada", -999)) + AJ.entero("traslado_dias")
        if p.dia < hasta:
            return tr("La trasladasteis hace poco: los tuyos no quieren otra mudanza hasta el {dia}.").format(dia=p.fecha_txt(hasta))
        return ""

    def mover(self, x, m, b):
        """La sede pasa a ese barrio: se quita del mapa y se vuelve a poner allí, junto a algún sitio del barrio."""
        p = self.p
        x["mapa"], x["barrio"] = m.id, b["id"]
        lid = PREFIJO + str(x["uid"])
        self.j.sedes.xy.pop(lid, None)
        for mm in (getattr(p, "mapas", None) or {}).values():
            for dic in (mm.lugares, getattr(mm, "lugares_todos", {})):
                dic.pop(lid, None)
        p.lugares.pop(lid, None)
        self.colocar(forzar=True)

    def menu_barrio(self, x, precio=0, titulo=None, intro=None):
        """Elegir el barrio de una sede: al comprarla, gratis; después, un traslado que cuesta y deja la puerta sin parte de sus refuerzos."""
        p = self.p
        app = p.app

        def ir(m, b):
            def f():
                if precio and not p.pagar(precio):
                    return
                if precio:
                    x["resistencia"] = int(int(x.get("resistencia", 0)) * AJ("traslado_resistencia_pct") / 100)
                    x["trasladada"] = p.dia
                self.mover(x, m, b)
                app.cerrar(mm)
                p.son("sede_puerta", cat="interfaz")
                nombre = self.nombre_barrio(x) + (tr(", en {ciudad}").format(ciudad=m.nombre) if m.id != getattr(p.mundo, "id", None) else "")
                self.apuntar(tr("la sede pasa a {barrio}").format(barrio=nombre))
                p.decir(AJ.frase("frases_traslado" if precio else "frases_elegida", barrio=nombre), True)
            return f
        ops = []
        for m, b in self.barrios_tuyos():
            if b["id"] == x.get("barrio") and m.id == x.get("mapa"):
                continue
            hay = sum(1 for y in self.lista() if y.get("barrio") == b["id"] and y is not x)
            lealtad = p.rec_barrio(b["id"])["lealtad"] if hasattr(p, "rec_barrio") else None
            partes = [b["nombre"] + (tr(", en {ciudad}").format(ciudad=m.nombre) if m.id != getattr(p.mundo, "id", None) else "")]
            partes.append(tr("ya hay {n} sedes vuestras").format(n=hay) if hay > 1 else tr("ya hay otra sede vuestra") if hay == 1 else tr("sin sede vuestra"))
            if lealtad is not None:
                partes.append(tr("lealtad del barrio {n} de 100").format(n=int(lealtad)))
            ops.append(Opcion(". ".join(partes), ir(m, b), callado=True,
                              ayuda=tr("La sede pasa a este barrio, junto a alguno de sus sitios, con su caja, su armero y su puerta. Los tuyos que vigilen "
                                       "este barrio la vigilan. Un barrio con más lealtad avisa antes de lo que se prepara.")))
        ops.append(Opcion(tr("Dejarla donde está") if not precio else tr("Volver"), lambda: app.cerrar(mm), ayuda=tr("No cambias nada. También sirve Escape.")))
        mm = Menu(app, titulo or tr("Trasladar la sede: {euros}").format(euros=euros(precio)), ops, intro=intro)
        app.abrir(mm)
        return mm

    def tras_comprar(self, antes=""):
        """menus_banda: recién comprada una sede, con la opción de elegir, se pregunta en cuál de tus barrios la ponéis."""
        lista = self.lista()
        if not self.activo() or self.modo_barrio() != "elegir" or not lista or lista[-1].get("lugar") or len(self.barrios_tuyos()) < 2:
            return None
        x = lista[-1]
        return self.menu_barrio(x, 0, tr("¿En cuál de tus barrios ponéis la sede nueva?"),
                                intro=((antes + " ") if antes else "") + tr("Elige en cuál de tus barrios la ponéis, o déjala donde está, en {barrio}.").format(barrio=self.nombre_barrio(x)))

    # ------------------------------------------------------------------ un local tuyo como sede (foro, mensaje 1021)
    def puede_ser_sede(self, l):
        p = self.p
        return (self.activo() and getattr(l, "id", None) in p.j.propiedades and (getattr(l, "tipo", "") in ("negocio", "casa") or l.d.get("constructor"))
                and not self.sede_de_lugar(l) and p.j.territorios)

    def hacer_sede(self, l):
        """Un negocio que has comprado o un edificio que has construido pasa a ser una sede de tu banda."""
        p = self.p
        try:
            b = p.mundo.barrio(l.x, l.y)["id"] if l.mapa == p.mundo.id else ""
        except (AttributeError, KeyError, IndexError, TypeError, ValueError):
            b = ""
        uid = max([int(x.get("uid", 0)) for x in self.lista()] + [0]) + 1
        self.lista().append({"uid": uid, "tipo": "local", "lugar": l.id, "mapa": l.mapa, "barrio": b, "resistencia": AJ.entero("resistencia")})
        p.son("sede_puerta", cat="interfaz")
        return AJ.frase("frases_local_sede", lugar=l.nombre, n=AJ.entero("plazas_local"))

    def opciones_lugar(self, l):
        """En un negocio o un edificio tuyo: hacerlo sede, o entrar en la sede que ya es (golpes_oficios.con_lugar)."""
        p = self.p
        if not self.activo() or getattr(l, "id", None) not in p.j.propiedades:
            return []
        x = self.sede_de_lugar(l)
        if x is not None:
            return [Opcion(tr("La sede de tu banda, aquí dentro"), lambda: self.menu_lugar(p, l), ayuda=tr("La caja, el armero, pasar lista, la puerta, las fiestas y los cumpleaños."))]
        if self.puede_ser_sede(l):
            return [Opcion(tr("Hacer de este sitio una sede de tu banda: {n} plazas").format(n=AJ.entero("plazas_local")),
                           lambda: p.app.decir(self.hacer_sede(l), True),
                           ayuda=tr("Tu banda se reúne aquí: cuenta como una sede más, con su caja, su armero y su puerta. Las bandas rivales y la policía pueden ir a por ella."))]
        return []

    # ------------------------------------------------------------------ el tiempo
    def _al_tiempo(self, minutos, dt=0.0):
        try:
            BP.MODO_TOPE["modo"] = self.p.cfg["banda_tope"]          # la opción del tope de la banda (1.8.6, foro 1066)
        except (KeyError, TypeError):
            BP.MODO_TOPE["modo"] = "sedes"
        self._t -= dt
        if self._t <= 0:
            self._t = 2.0
            if self.activo() or self._firma:
                if not self.activo():
                    self._firma = None
                self.colocar()
        st = self.j.sedes
        if st.asalto and self.activo():
            a = st.asalto
            if self.p.dia * 1440 + self.p.reloj >= int(a.get("minuto", 0)):
                st.asalto = {}
                self._resolver_asalto(a)

    def _al_dia(self, dia):
        p, st = self.p, self.j.sedes
        if not self.activo() or not self.lista():
            return
        for x in [x for x in self.lista() if x.get("lugar") and x["lugar"] not in p.j.propiedades]:
            self.lista().remove(x)                               # el local ya no es tuyo: deja de ser sede
        self._cumples(dia)
        self._entrenar(dia)
        self._registro_policia(dia)
        try:
            modo = p.cfg["asaltos_sede"]
        except (KeyError, TypeError):
            modo = "raros"
        prob = {"raros": AJ("asalto_raros"), "normales": AJ("asalto_normales"), "frecuentes": AJ("asalto_frecuentes")}.get(modo, 0)
        if st.asalto or not prob or random.random() * 100 >= prob:
            return
        x = random.choice(self.lista())
        m = self._mapa(x.get("mapa"))
        rivales = [n for n in G.nombres_bandas(getattr(m, "epoca", None) or None, x.get("mapa"))      # las que operan allí y no tienen un acuerdo contigo
                   if n != p.j.banda_nombre and not p.sis.asociacion.protegido_de(n)]
        if not rivales:
            return
        hora = random.randint(20, 23)
        bandas = p.sis.coaliciones.contra_sede(random.choice(rivales), rivales)      # con muchos barrios, a veces varias a la vez (coaliciones.py)
        st.asalto = {"uid": x["uid"], "rival": coaliciones.nombres_y(bandas), "n": len(bandas), "minuto": dia * 1440 + hora * 60}
        p.son("notificacion", cat="interfaz", vol=0.6)
        p.decir(AJ.frase("frases_asalto_aviso", rival=st.asalto["rival"], barrio=self.nombre_barrio(x), hora=hora))
        aviso = p.sis.coaliciones.aviso(bandas)
        if aviso:
            p.decir(aviso)
        vigilado = p.sis.banda_tareas.aviso_asalto(bandas[0])   # uno de los tuyos los sigue: lo sabíais y reforzáis la puerta (issue 139)
        if vigilado:
            x["resistencia"] = min(AJ.entero("resistencia_max"), int(x.get("resistencia", 0)) + AJ.entero("refuerzo"))
            p.decir(vigilado)

    # ------------------------------------------------------------------ para qué sirve cada sede (1.8.6, foro 1066)
    def usos(self, uso):
        return sum(1 for x in self.lista() if x.get("uso") == uso) if self.activo() else 0

    def _entrenar(self, dia):
        p = self.p
        for x in [x for x in self.lista() if x.get("uso") == "entrenamiento"]:
            fichas = [f for f in p.banda_fichas() if not f.get("detenido") and f.get("baja", 0) < dia]
            elegidos = random.sample(fichas, min(len(fichas), AJ.entero("entrenan")))
            for f in elegidos:
                f["meritos"] = int(f.get("meritos", 0)) + AJ.entero("entreno_meritos")
            if elegidos:
                p.decir(AJ.frase("frases_uso_entrenamiento", barrio=self.nombre_barrio(x), n=len(elegidos)))

    def factor_candidatos(self):
        """Cuánta más gente pide entrar en la banda, por las sedes que captan (banda_propia._bp_candidatos)."""
        return 1.0 + self.usos("reclutamiento") * AJ("recluta_mas_pct") / 100.0

    # ------------------------------------------------------------------ la policía
    def _registro_policia(self, dia):
        """De tarde en tarde, la policía registra una sede: más a menudo cuantas más armas hay y si la caja recibe lo de la venta."""
        p, st = self.p, self.j.sedes
        try:
            modo = p.cfg["asaltos_sede"]
        except (KeyError, TypeError):
            modo = "raros"
        if modo == "no" or not AJ("registro_pct") or not self.lista():
            return
        prob = AJ("registro_pct") * {"raros": 1.0, "normales": 1.5, "frecuentes": 2.0}.get(modo, 1.0)
        prob += min(AJ("registro_max_armas"), p.sis.arsenal.total() * AJ("registro_por_arma")) + (AJ("registro_droga") if st.droga_caja else 0)
        prob *= p.sis.asociacion.factor_registro()               # el fondo de la asociación de bandas para la policía
        if random.random() * 100 >= prob:
            return
        x = random.choice(self.lista())
        ars = p.j.arsenal.armas
        quita = 0
        for ident in list(ars):
            k = int(int(ars[ident]) * AJ("registro_armas_pct") / 100)
            ars[ident] = int(ars[ident]) - k
            quita += k
            if ars[ident] <= 0:
                ars.pop(ident)
        multa = AJ.entero("registro_multa") if quita else 0
        if multa:
            p.j.dinero = max(0, p.j.dinero - multa)
        p.son("redada", cat="interfaz")
        if not quita:                                             # no encuentran nada: se dice así, sin «0 armas y 0 euros» (foro 1073)
            self.apuntar(tr("registro de la policía: no encuentran nada"))
            return p.decir(AJ.frase("frases_registro_limpio", barrio=self.nombre_barrio(x)))
        self.apuntar(tr("registro de la policía: se llevan {n} armas").format(n=quita))
        p.decir(AJ.frase("frases_registro", barrio=self.nombre_barrio(x), n=quita, multa=multa))

    # ------------------------------------------------------------------ los asaltos
    def _vigilantes(self, x):
        p = self.p
        return sum(1 for f in p.banda_fichas() if p.bp_tarea(f) == ("vigilar", str(x.get("barrio"))) and f.get("baja", 0) < p.dia)

    def _resolver_asalto(self, a):
        p = self.p
        x = next((s for s in self.lista() if s.get("uid") == a.get("uid")), None)
        if x is None:
            return
        lid = PREFIJO + str(x["uid"])
        l = p.lugares.get(lid)
        cerca = False
        if l is not None and l.mapa == p.mundo.id:
            from math import hypot
            px, py = p.pos()
            cerca = hypot(l.x - px, l.y - py) <= AJ("asalto_cerca")
        bandas = int(a.get("n", 1) or 1)
        if cerca and not p.mision and not getattr(p, "trabajo", None):
            n = AJ.entero("asalto_enemigos") + random.randint(0, 2) + p.sis.coaliciones.enemigos_sede(bandas)
            m = {"id": "defender_sede", "coalicion": bandas, "titulo": tr("Defender tu sede de {b}").format(b=self.nombre_barrio(x)), "lugar": lid,
                 "pasos": [{"tipo": "eliminar", "lugar": lid, "ya": True, "texto": AJ.frase("frases_asalto_defiende", rival=a["rival"], barrio=self.nombre_barrio(x)),
                            "enemigos": [G.grupo("pandillero", n, tipo=tr("De {b}").format(b=a["rival"]), arma="pistola", salud=75)]}], "recompensa": {"dinero": 0}}
            m["al_completar"] = lambda: p.decir(AJ.frase("frases_asalto_aguanta", rival=a["rival"], barrio=self.nombre_barrio(x)))
            p._empezar_repetible(m)
            return
        defensa = int(x.get("resistencia", 0)) + self._vigilantes(x) * AJ("vigilante") + p.sis.mascotas.defensa("sede", x["uid"], "sede_por_proteccion")
        ladra = p.sis.mascotas.aviso("sede", x["uid"])           # los perros que la guardan avisan y suman (perros_guardia.py)
        if ladra:
            p.decir(ladra)
        if defensa + random.randint(0, 40) >= AJ("asalto_fuerza") * p.sis.coaliciones.fuerza_sede(bandas):
            x["resistencia"] = max(0, int(x.get("resistencia", 0)) - AJ.entero("asalto_resistencia") // 2)
            p.decir(AJ.frase("frases_asalto_aguanta", rival=a["rival"], barrio=self.nombre_barrio(x)))
            return
        bp = p.bp()
        euros = int(bp.get("caja", 0) * AJ("asalto_caja_pct") / 100)
        bp["caja"] = int(bp.get("caja", 0)) - euros
        armas = 0
        ars = p.j.arsenal.armas
        for ident in list(ars):
            quita = int(int(ars[ident]) * AJ("asalto_armas_pct") / 100)
            ars[ident] = int(ars[ident]) - quita
            armas += quita
            if ars[ident] <= 0:
                ars.pop(ident)
        x["resistencia"] = max(0, int(x.get("resistencia", 0)) - AJ.entero("asalto_resistencia"))
        self.apuntar(tr("asalto de {r}: se llevan {e} euros").format(r=a["rival"], e=euros))
        p.son("redada", cat="interfaz")
        p.decir(AJ.frase("frases_asalto_cae", rival=a["rival"], barrio=self.nombre_barrio(x), euros=euros, armas=armas))

    # ------------------------------------------------------------------ la caja y el libro
    def apuntar(self, texto):
        libro = self.j.sedes.libro
        libro.append(tr("Día {d}: {t}").format(d=self.p.dia, t=texto))
        del libro[:-AJ.entero("libro")]

    def cobro_venta(self, euros):
        """Lo que traen los que venden (capo.py): a la caja si lo has elegido. True si va a la caja."""
        if not (self.activo() and self.j.sedes.droga_caja and euros > 0):
            return False
        self.p.bp()["caja"] = int(self.p.bp().get("caja", 0)) + int(euros)
        self.apuntar(tr("entran {e} euros de la venta").format(e=euros))
        return True

    # ------------------------------------------------------------------ cumpleaños
    def cumple_de(self, f):
        return random.Random(f"cumple:{getattr(self.p.j, 'semilla', 0)}:{f['id']}").randrange(max(1, AJ.entero("anio_dias")))

    def cumplen_hoy(self, dia=None):
        dia = self.p.dia if dia is None else dia
        return [f for f in self.p.banda_fichas() if self.cumple_de(f) == dia % max(1, AJ.entero("anio_dias"))]

    def _cumples(self, dia):
        st = self.j.sedes
        ayer = [f for f in self.cumplen_hoy(dia - 1) if st.celebrado.get(str(f["id"])) != dia - 1]
        for f in ayer:
            if AJ("cumple_olvido"):
                f["lealtad"] = max(0, int(f.get("lealtad", 50)) - AJ.entero("cumple_olvido"))
                self.p.decir(AJ.frase("frases_cumple_olvido", n=f["n"]))
        for f in self.cumplen_hoy(dia):
            self.p.decir(AJ.frase("frases_cumple", n=f["n"]))

    # ------------------------------------------------------------------ el menú de la sede
    def menu_lugar(self, p, l):
        app = p.app
        if l.tipo == "base_rival":
            banda = l.d.get("banda", "")
            ops = [Opcion(AJ.frase("frases_base", banda=banda), ayuda=tr("La base de esta banda rival. Asaltarla es un golpe de reconquista."))]
            if hasattr(p, "golpe_motivo"):
                motivo = p.golpe_motivo(banda)
                ops.append(Opcion(tr("Dar un golpe a la base de {b}").format(b=banda) + (". " + motivo if motivo else ""),
                                  (lambda: (app.cerrar(mm), p.empezar_golpe(banda))) if not motivo else (lambda: app.decir(motivo, True)),
                                  ayuda=tr("El golpe preventivo de la reconquista: debilita a la banda. Va a por ellos aquí, a su base.")))
            ops.append(Opcion(tr("Volver"), lambda: app.cerrar(mm), ayuda=tr("Vuelve atrás. También sirve Escape.")))
            mm = Menu(app, l.nombre, ops)
            app.abrir(mm)
            return
        x = self.sede_de_lugar(l)
        if x is None:
            app.decir(l.nombre, True)
            return
        st = self.j.sedes
        p.son("sede_puerta", cat="interfaz", vol=0.6)
        if x.get("uso") == "escondite" and 0 < int(p.j.estrellas or 0) <= AJ.entero("escondite_estrellas"):
            p.limpiar_busqueda(hablar=False)                      # la sede escondite: la policía te pierde
            app.decir(AJ.frase("frases_escondite", barrio=self.nombre_barrio(x)))

        def hablar(t):
            app.decir(t, True)
            mm.refrescar(False)

        def reforzar():
            if int(x.get("resistencia", 0)) >= AJ("resistencia_max"):
                return hablar(tr("La puerta ya no admite más refuerzos."))
            if not p.pagar(AJ.entero("refuerzo_precio")):
                return
            x["resistencia"] = min(AJ.entero("resistencia_max"), int(x.get("resistencia", 0)) + AJ.entero("refuerzo"))
            p.son("taller_golpe", cat="interfaz")
            hablar(tr("Reforzáis la puerta y las ventanas. Aguante: {r} de {m}.").format(r=x["resistencia"], m=AJ.entero("resistencia_max")))

        def fiesta():
            if st.fiesta >= 0 and p.dia - st.fiesta < AJ("fiesta_dias"):
                return hablar(tr("La última fiesta fue hace poco. Dentro de unos días."))
            fichas = p.banda_fichas()
            if not p.pagar(AJ.entero("fiesta_precio") * max(1, len(fichas))):
                return
            st.fiesta = p.dia
            for f in fichas:
                f["lealtad"] = min(100, int(f.get("lealtad", 50)) + AJ.entero("fiesta_lealtad"))
            p.son("cumple_fiesta", cat="interfaz")
            t = AJ.frase("frases_fiesta")
            if random.random() * 100 < AJ("fiesta_policia_pct"):
                if hasattr(p, "imp_multa"):
                    p.imp_multa(AJ.entero("fiesta_multa"))
                t += " " + AJ.frase("frases_fiesta_policia", multa=AJ.entero("fiesta_multa"))
            p.pasar_horas(3)
            hablar(t)

        def cumple(f):
            def g():
                if not p.pagar(AJ.entero("cumple_precio")):
                    return
                st.celebrado[str(f["id"])] = p.dia
                f["lealtad"] = min(100, int(f.get("lealtad", 50)) + AJ.entero("cumple_lealtad"))
                p.son("cumple_fiesta", cat="interfaz")
                hablar(AJ.frase("frases_cumple_fiesta", n=f["n"]))
            return g

        def cambiar_uso():
            u = x.get("uso", "ninguno")
            x["uso"] = USOS[(USOS.index(u) + 1) % len(USOS)] if u in USOS else USOS[0]
            hablar(tr("Desde hoy, esta sede es para {u}.").format(u=nombre_uso(x["uso"])))

        def lista_txt():
            fichas = p.banda_fichas()
            baja = sum(1 for f in fichas if f.get("baja", 0) >= p.dia)
            det = sum(1 for f in fichas if f.get("detenido"))
            vig = self._vigilantes(x)
            return tr("Sois {n}. De baja, {b}; detenidos, {d}; vigilando esta sede, {v}. Caja de la banda: {c} euros.").format(
                n=len(fichas), b=baja, d=det, v=vig, c=p.bp().get("caja", 0))

        def ops():
            d = self.def_tipo(x["tipo"])
            lista = [Opcion(tr("{tipo}, en {barrio}: {pl} plazas. Aguante de la puerta: {r} de {m}. Vigilantes: {v}.").format(
                tipo=str(d.get("nombre", x["tipo"])).capitalize(), barrio=self.nombre_barrio(x), pl=d.get("plazas", 0), r=x.get("resistencia", 0),
                m=AJ.entero("resistencia_max"), v=self._vigilantes(x)),
                ayuda=tr("Los que tienen la tarea de vigilar este barrio vigilan la sede. La puerta aguanta los asaltos cuando no estás."))]
            lista.append(Opcion(tr("Pasar lista"), lambda: hablar(lista_txt()), ayuda=tr("Reúnes a los tuyos en la sede y oyes quién está y cómo están.")))
            lista.append(Opcion(lambda: tr("Para qué la usáis: {u}").format(u=nombre_uso(x.get("uso", "ninguno"))), cambiar_uso, callado=True, ayuda=AYUDA_USO))
            lista.append(Opcion(lambda: tr("La caja de la banda: {c} euros").format(c=p.bp().get("caja", 0)), lambda: menus_banda.menu_caja(p, _M, Opcion, None), ayuda=tr("El dinero que tiene la caja de tu banda.")))
            if st.libro:
                lista.append(Opcion(tr("El libro de la caja"), lambda: hablar(". ".join(reversed(st.libro[-10:])) + "."), ayuda=tr("Lo último que ha entrado y salido, primero lo más reciente.")))
            lista.append(Opcion(lambda: tr("Lo que traen los que venden: {d}. Intro lo cambia").format(d=tr("a la caja") if st.droga_caja else tr("a tu bolsillo")),
                                lambda: (setattr(st, "droga_caja", not st.droga_caja), hablar(tr("A la caja de la banda.") if st.droga_caja else tr("A tu bolsillo, como siempre."))), ayuda=tr("Lo que traen a la sede los que venden para la banda. Intro para elegir a qué se dedican.")))
            lista += p.sis.arsenal.opciones_banda(Opcion)
            lista.append(Opcion(tr("Reforzar la puerta: {e} euros").format(e=AJ.entero("refuerzo_precio")), reforzar, ayuda=tr("Pagas para reforzar la puerta de la sede: los asaltos lo tienen más difícil.")))
            if self.modo_barrio() != "auto" and not x.get("lugar"):
                motivo = self.motivo_traslado(x)
                lista.append(Opcion(tr("Trasladar la sede a otro de tus barrios: {euros}").format(euros=euros(AJ.entero("traslado_precio"))) + (". " + motivo if motivo else ""),
                                    (lambda: self.menu_barrio(x, AJ.entero("traslado_precio"))) if not motivo else (lambda: hablar(motivo)),
                                    ayuda=tr("Eliges a cuál de tus barrios os mudáis, con la caja y el armero. La puerta nueva conserva solo parte de sus refuerzos "
                                             "y no se puede volver a trasladar hasta pasados unos días.")))
            lista += p.sis.banda_viva.opciones_sede(hablar)            # cenar, el fútbol o una noche de discoteca juntos (issue 139)
            lista.append(Opcion(tr("Dar una fiesta a los tuyos: {e} euros por cabeza").format(e=AJ.entero("fiesta_precio")), fiesta,
                                ayuda=tr("Todos ganan lealtad. Pasan unas horas y, a veces, la música trae a la policía. Una cada semana.")))
            for f in self.cumplen_hoy():
                if st.celebrado.get(str(f["id"])) != p.dia:
                    lista.append(Opcion(tr("Celebrar el cumpleaños de {n}: {e} euros").format(n=f["n"], e=AJ.entero("cumple_precio")), cumple(f), ayuda=tr("Celebras el cumpleaños de este miembro en la sede: sube su lealtad.")))
            lista.append(Opcion(tr("Volver"), lambda: app.cerrar(mm), ayuda=tr("Vuelve atrás. También sirve Escape.")))
            return lista
        mm = Menu(app, l.nombre, ops, intro=AJ.frase("frases_entras", banda=p.j.banda_nombre or tr("tu banda"), tipo=NOMBRES_TIPO.get(x["tipo"], x["tipo"])))
        app.abrir(mm)


def _barrio(m, l):
    try:
        return m.barrio(l.x, l.y)["id"]
    except (AttributeError, KeyError, IndexError, TypeError, ValueError):
        return None


def opciones(lista_p, D=None):
    return [
        lista_p("sedes_mapa", tr("Las sedes de tu banda"),
                {"mapa": tr("en el mapa, varias"), "antes": tr("como antes, solo un nombre")},
                tr("Con en el mapa, que es lo de serie, cada sede que compras está en uno de tus barrios, con su puerta, en el GPS y en el radar, y se pueden tener "
                   "varias: sus plazas se suman. Dentro están la caja con su libro, el armero, pasar lista, reforzar la puerta, las fiestas y los cumpleaños de los "
                   "tuyos. Un negocio tuyo o un edificio que hayas construido también puede ser sede, desde su menú. Cada banda rival tiene su base en uno de sus "
                   "barrios. Con como antes, la sede es un nombre y solo se tiene una.")),
        lista_p("sedes_barrio", tr("En qué barrio está cada sede"),
                {"elegir": tr("lo eliges tú, y se puede trasladar"), "trasladar": tr("lo elige el juego, y se puede trasladar"), "auto": tr("lo elige el juego, y ahí se queda")},
                tr("Con lo eliges tú, que es lo de serie, al comprar una sede se pregunta en cuál de tus barrios la ponéis, y desde dentro de la sede se puede "
                   "trasladar a otro de tus barrios, también de otra localidad: cuesta dinero, la puerta nueva conserva solo parte de sus refuerzos y no se "
                   "puede volver a trasladar hasta pasados unos días (cuánto, en los datos). Con lo elige el juego, la sede va al barrio que tenga menos, "
                   "pero se puede trasladar igual. Con ahí se queda, como antes: ni se elige ni se traslada."),
                depende=D("sedes_mapa", cuando=lambda c: c["sedes_mapa"] == "mapa") if D else None),
        lista_p("asaltos_sede", tr("Asaltos a tus sedes"),
                {"raros": tr("raros"), "normales": tr("normales"), "frecuentes": tr("frecuentes"), "no": tr("no")},
                tr("Una banda rival puede ir a por una de tus sedes, por la caja y las armas, y la policía puede registrarla y llevarse armas con una multa. Del asalto se avisa antes; si estás cerca a esa hora, la defiendes tú; si no, la "
                   "defienden la puerta y los vigilantes, y si cae se pierde parte de la caja y del armero. Con raros, que es lo de serie, pasa de tarde en tarde; "
                   "con no, nunca.")),
        lista_p("banda_tope", tr("El tope de tu banda"),
                {"sedes": tr("crece con tus sedes"), "fijo": tr("fijo, como antes"), "sin": tr("sin tope")},
                tr("Lo más que puede mantener un jefe. Con crece con tus sedes, que es lo de serie, el tope de siempre sube con cada sede de más que tengas; "
                   "con fijo, como antes, no pasa de ese tope aunque compres sedes; con sin tope, solo te limitan tus barrios, tus sedes y tu fama.")),
    ]
