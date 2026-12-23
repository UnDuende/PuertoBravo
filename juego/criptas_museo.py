"""Las criptas en el museo (criptas.py): el permiso de excavación, el taller donde se restauran las piezas, lo que dan al
entregarlas y las colecciones que se completan.

- El permiso se paga en cualquier museo y caduca a los días de los datos. Mientras vale, bajar a las criptas es legal: ni
  vigilante ni expolio, pero lo que sale no es tuyo: va al taller del museo, a tu nombre, y se cobra una recompensa al
  entregarlo. Si te han pillado expoliando hace poco, no te lo dan.
- Restaurar se hace en el taller, pieza por pieza, y se juega de oído: por cómo suena y cómo está se elige con qué
  limpiarla, y luego se frota hasta que suena clara; ni antes, ni después, que se estropea. Con la opción en encargo lo
  hace la restauradora del museo, más caro.
- Entregar: lo de con permiso da dinero (una parte de su valor, más si está restaurado) y prestigio; lo sacado sin permiso,
  solo prestigio. Lo entregado en buen estado va llenando las colecciones: completar una da prestigio, fama al museo y un
  premio, una sola vez, y su vitrina se puede oír en la visita con audioguía. Con piezas sacadas sin permiso, sin dinero.

Los números y las frases, en museos.json (secciones criptas_museo, materiales_cripta y colecciones_cripta). Son funciones:
`c` es el subsistema p.sis.criptas y lo que se guarda está en j.criptas (estado_criptas.py).
"""
from . import contenido, museos
from .ajustes import Ajustes
from .ciudad_viva import Escena
from .criptas_escena import con_y, mayuscula
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .mochila import CATALOGO

AJ = Ajustes("criptas_museo", {
    "permiso_precio": 120, "permiso_dias": 7, "permiso_veto_dias": 5,
    "recompensa_pct": 30, "recompensa_restaurada_pct": 45, "recompensa_estropeada_pct": 12, "restaurada_prestigio": 1,
    "restaurar_precio": 15, "restaurar_horas": 1, "encargo_por": 3, "pasadas_max": 4, "seg_paso": 3,
}, {
    "frases_permiso": [tr("Te firman el permiso de excavación. Vale {dias} días, contando hoy: baja a las criptas sin miedo al vigilante. Lo que saques irá al taller del museo, a tu nombre.")],
    "frases_permiso_veto": [tr("«Le pillaron sacando cosas de las tumbas hace nada», te dicen en la ventanilla. Vuelve a pedir el permiso dentro de {dias} días.")],
    "frases_permiso_fin": [tr("Tu permiso para excavar en las criptas ha caducado. Se renueva en cualquier museo.")],
    "frases_taller": [tr("Te dejan una mesa con luz, guantes y una pieza delante: {pieza}.")],
    "frases_con_que": [tr("¿Con qué la limpias?")],
    "frases_explica": [tr("Mientras frotas, escucha: si suena grave, queda suciedad; cuando suene claro, está limpia y hay que parar.")],
    "frases_mal_util": [tr("Eso no era para esta pieza: le dejas una marca que ya no se quita. Queda estropeada.")],
    "frases_sucia": [tr("Aún está sucia.")],
    "frases_limpia": [tr("Ya está limpia.")],
    "frases_sigues": [tr("¿Otra pasada o paras?")],
    "frases_a_medias": [tr("Paras demasiado pronto: sigue sucia. Puedes volver a intentarlo.")],
    "frases_estropeada": [tr("Una pasada de más: te llevas parte de la superficie. Queda estropeada.")],
    "frases_restaurada": [tr("La levantas a la luz: {pieza}, como el día que la hicieron. Queda restaurada.")],
    "frases_encargo": [tr("La restauradora del museo se la lleva a su mesa. Un rato después te devuelve {pieza}, impecable.")],
    "frases_entregar": [tr("Entregas al museo lo que sacaste de las criptas: {piezas}. Te dan las gracias en público y lo estudiarán.")],
    "frases_recompensa": [tr("Por lo que has excavado con permiso te pagan {euros}.")],
    "frases_coleccion": [tr("¡Colección completa: {coleccion}! El museo le pone una vitrina con tu nombre.")],
    "frases_coleccion_premio": [tr("El patronato te da un premio de {euros}.")],
    "frases_coleccion_sin_premio": [tr("Sin premio en dinero: parte de las piezas salió de las tumbas sin permiso.")],
    "sonidos_frotar": ["restaurar_frotar", "lima_unas"], "sonidos_estropeada": ["restaurar_rompe", "vitrina"],
}, cero=("permiso_precio", "permiso_veto_dias", "recompensa_pct", "recompensa_restaurada_pct", "recompensa_estropeada_pct", "restaurada_prestigio",
         "restaurar_precio", "restaurar_horas"))
MODOS_RESTAURAR = ("oido", "dicho", "encargo", "no")


def _num(d, k, serie):
    try:
        return max(0.0, float(d.get(k, serie)))
    except (TypeError, ValueError):
        return float(serie)


def _ids(d, k):
    return [str(x) for x in d.get(k) or [] if str(x).strip()] if isinstance(d.get(k), list) else []


def modo_restaurar(p):
    v = p.cfg["criptas_restaurar"]
    return v if v in MODOS_RESTAURAR else "oido"


# ====================================================================== los datos
def materiales(datos):
    """De qué está hecha cada pieza y con qué se limpia."""
    return [{"id": str(m["id"]), "util": str(m["util"]), "ayuda": str(m.get("ayuda") or ""), "pista": str(m.get("pista") or ""),
             "tono": _num(m, "tono", 1.0) or 1.0, "piezas": _ids(m, "piezas")}
            for m in datos.get("materiales_cripta") or [] if isinstance(m, dict) and m.get("id") and m.get("util")]


def colecciones(datos):
    """Las colecciones, solo con las piezas que existen."""
    out = []
    for d in datos.get("colecciones_cripta") or []:
        if isinstance(d, dict) and d.get("id") and d.get("nombre"):
            piezas = [x for x in _ids(d, "piezas") if x in CATALOGO]
            if piezas:
                out.append({"id": str(d["id"]), "nombre": str(d["nombre"]), "piezas": piezas, "premio": int(_num(d, "premio", 0)), "prestigio": _num(d, "prestigio", 3),
                            "fama": _num(d, "fama", 3), "sala": str(d.get("sala") or ""), "cartela": str(d.get("cartela") or "")})
    return out


# ====================================================================== el permiso
def permiso_quedan(c):
    """Los días que le quedan al permiso, contando hoy; 0 si no tienes o ha caducado."""
    if not c.p.cfg["criptas_permiso"]:
        return 0
    return max(0, int(c.st().permiso_hasta) - int(c.p.dia) + 1)


def pedir_permiso(c):
    """Paga el permiso en la ventanilla del museo. Devuelve lo que se dice, o cadena vacía si no se ha podido pagar."""
    p, st = c.p, c.st()
    if permiso_quedan(c):
        return ""
    veto = int(st.pillado) + AJ.entero("permiso_veto_dias") - int(p.dia) if int(st.pillado) >= 0 else 0
    if veto > 0:
        p.app.son("error")
        return AJ.frase("frases_permiso_veto", dias=veto)
    precio = AJ.entero("permiso_precio")
    if precio and not p.pagar(precio):
        return ""
    st.permiso_hasta = int(p.dia) + AJ.entero("permiso_dias") - 1
    c.contar("permisos")
    p.son("sello_documentos", cat="interfaz", vol=0.8)
    return AJ.frase("frases_permiso", dias=AJ.entero("permiso_dias"))


def al_dia(c, dia):
    """El día en que ya no vale, se avisa una vez."""
    st = c.st()
    if int(st.permiso_hasta) >= 0 and int(dia) > int(st.permiso_hasta):
        st.permiso_hasta = -1
        if c.si() and c.p.cfg["criptas_permiso"]:
            c.p.sis.movil.notificar(AJ.frase("frases_permiso_fin"))


# ====================================================================== restaurar
def estado_txt(x):
    return {"bien": tr("restaurada"), "mal": tr("estropeada")}.get(x.get("resto"), tr("sin restaurar"))


class Taller(Escena):
    """Limpiar una pieza, de oído: elegir con qué, y frotar hasta que suena clara."""

    def __init__(self, c, x, azar):
        super().__init__(c.p, tr("El taller de restauración"), al_acabar=self._fin, al_salir=self._fin)
        self.c, self.x, self.azar = c, x, azar
        self.nombre = c.nombre_pieza(x)
        self.materiales = materiales(c.p.datos)
        self.material = next((m for m in self.materiales if x["id"] in m["piezas"]), None)
        self.tono = self.material["tono"] if self.material else 1.0
        self.faltan = azar.randint(2, max(2, AJ.entero("pasadas_max")))      # la primera nunca la deja limpia
        self.pagado = False
        self.paso(0.5, tr("la mesa"), self._mesa)
        self.paso(AJ("seg_paso"), tr("con qué se limpia"), self._con_que if self.material else self._empezar)

    def luego(self, parte, fn, seg):
        self.paso(seg, parte, fn)
        self.t = max(seg, self._lectura)

    def _mesa(self):
        self.son("vitrina", vol=0.5)
        self.decir(AJ.frase("frases_taller", rng=self.azar, pieza=self.nombre))

    def _con_que(self):
        ops = [(mayuscula(m["util"]), m["ayuda"], lambda m=m: self._util(m)) for m in self.materiales]
        ops.append((tr("Dejarla como está"), tr("No la tocas ni pagas nada. También con Escape."), lambda: self.luego(tr("el final"), lambda: None, 0.2)))
        self.elegir(((self.material["pista"] + " ") if self.material["pista"] else "") + AJ.frase("frases_con_que", rng=self.azar), ops)

    def _util(self, m):
        if not self._pagar():
            return self.luego(tr("el final"), lambda: None, 0.2)
        if m["id"] != self.material["id"]:
            return self._estropear("frases_mal_util")
        return self._explica()

    def _empezar(self):
        if self._pagar():
            self._explica()

    def _pagar(self):
        precio = AJ.entero("restaurar_precio")
        self.pagado = not precio or bool(self.p.pagar(precio))
        return self.pagado

    def _explica(self):
        self.decir(AJ.frase("frases_explica", rng=self.azar))
        self.luego(tr("la limpieza"), self._pasada, 1.0)

    def _suena(self):
        limpia = self.faltan <= 0
        self.c.suena(self, AJ.lista("sonidos_frotar"), vol=0.8, tono=self.tono * (1.5 if limpia else 0.75))
        if modo_restaurar(self.p) == "dicho":
            self.decir(AJ.frase("frases_limpia" if limpia else "frases_sucia", rng=self.azar))
        self.paso(1.2, tr("la limpieza"), self._elige)

    def _pasada(self):
        if self.faltan <= 0:                     # ya estaba limpia
            return self._estropear("frases_estropeada")
        self.faltan -= 1
        return self._suena()

    def _elige(self):
        self.elegir(AJ.frase("frases_sigues", rng=self.azar), [
            (tr("Otra pasada"), tr("Si aún suena grave."), lambda: self.luego(tr("la limpieza"), self._pasada, 0.2)),
            (tr("Escuchar otra vez"), tr("Vuelve a sonar igual que en la última pasada."), lambda: self.luego(tr("la limpieza"), self._suena, 0.2)),
            (tr("Parar"), tr("Si ya suena claro. También con Escape."), self._parar)])

    def _parar(self):
        if self.faltan > 0:
            self.decir(AJ.frase("frases_a_medias", rng=self.azar))
        else:
            restaurada(self.c, self.x)
            self.son("prestigio", vol=0.6)
            self.decir(AJ.frase("frases_restaurada", rng=self.azar, pieza=self.nombre))
        self.luego(tr("el final"), lambda: None, 0.5)

    def _estropear(self, clave):
        self.x["resto"] = "mal"
        self.c.contar("estropeadas")
        self.c.suena(self, AJ.lista("sonidos_estropeada"), vol=0.7, tono=0.6)
        self.decir(AJ.frase(clave, rng=self.azar))
        self.luego(tr("el final"), lambda: None, 0.5)

    def _fin(self):
        if self.pagado:
            self.pagado = False
            self.p.pasar_horas(AJ("restaurar_horas"))


def restaurada(c, x):
    x["resto"] = "bien"
    c.contar("restauradas")


def restaurar(c, x, azar):
    """En la mesa del taller, o por encargo según la opción. Devuelve la escena, el texto del encargo, o None."""
    p = c.p
    modo = modo_restaurar(p)
    if modo == "no" or x.get("resto"):
        return None
    if modo != "encargo":
        e = Taller(c, x, azar)
        p.app.abrir(e)
        return e
    if not p.pagar(precio_encargo()):
        return None
    restaurada(c, x)
    p.pasar_horas(AJ("restaurar_horas"))
    return AJ.frase("frases_encargo", rng=azar, pieza=c.nombre_pieza(x))


def precio_encargo():
    return int(round(AJ("restaurar_precio") * AJ("encargo_por")))


# ====================================================================== entregar y las colecciones
def recompensa(x):
    """Lo que paga el museo por una pieza: solo por las sacadas con permiso, una parte de lo que valen."""
    if not x.get("permiso"):
        return 0
    clave = {"bien": "recompensa_restaurada_pct", "mal": "recompensa_estropeada_pct"}.get(x.get("resto"), "recompensa_pct")
    return int(round(CATALOGO.get(x.get("id"), {}).get("valor", 0) * AJ(clave) / 100.0))


def _quitar(c, piezas):
    ids = {id(x) for x in piezas}
    c.j.mochila = [x for x in c.j.mochila if id(x) not in ids]
    c.st().taller = [x for x in c.st().taller if id(x) not in ids]


def entregar(c, l, piezas):
    """Entrega esas piezas en el museo de ese lugar. Devuelve lo que se dice, o cadena vacía si no hay nada que entregar."""
    p, m = c.p, museos.museo(l)
    piezas = [x for x in piezas if any(x is y for y in c.por_entregar())]
    if not piezas or m is None:
        return ""
    _quitar(c, piezas)
    c.contar("donadas", len(piezas))
    p.son("vitrina", cat="interfaz", vol=0.7)
    dichos = [AJ.frase("frases_entregar", piezas=con_y([c.nombre_pieza(x) for x in piezas]))]
    n = sum(recompensa(x) for x in piezas)
    if n:
        contenido.ingreso(p, "oficios", n)
        p.dar_dinero(n)
        dichos.append(AJ.frase("frases_recompensa", euros=euros(n)))
    p.cambiar_ciudadania(c.aj("donar_prestigio") * len(piezas) + AJ("restaurada_prestigio") * sum(x.get("resto") == "bien" for x in piezas))
    p.mus_cambiar_fama(m["id"], c.aj("donar_fama") * len(piezas))
    dichos += _a_la_vitrina(c, m, piezas)
    return " ".join(dichos)


def _a_la_vitrina(c, m, piezas):
    """Apunta en las colecciones lo entregado en buen estado (restaurado, salvo que no juegues a restaurar), y da lo de las
    que se completan. Una pieza ya entregada con permiso se queda como legal."""
    p, st = c.p, c.st()
    for x in piezas:
        if x.get("resto") == "bien" or (modo_restaurar(p) == "no" and x.get("resto") != "mal"):
            st.vitrina[x["id"]] = bool(x.get("permiso")) or bool(st.vitrina.get(x["id"]))
    dichos = []
    for d in colecciones(p.datos):
        if d["id"] in st.colecciones or not all(x in st.vitrina for x in d["piezas"]):
            continue
        st.colecciones.append(d["id"])
        p.son("logro", cat="interfaz", vol=0.8)
        dichos.append(AJ.frase("frases_coleccion", coleccion=d["nombre"]))
        p.cambiar_ciudadania(d["prestigio"])
        p.mus_cambiar_fama(m["id"], d["fama"])
        if d["premio"] and all(st.vitrina[x] for x in d["piezas"]):
            contenido.ingreso(p, "oficios", d["premio"])
            p.dar_dinero(d["premio"])
            dichos.append(AJ.frase("frases_coleccion_premio", euros=euros(d["premio"])))
        elif d["premio"]:
            dichos.append(AJ.frase("frases_coleccion_sin_premio"))
    return dichos


def vitrinas(c, sid):
    """Las colecciones completas que se exponen en una sala, como una pieza más de la audioguía (museos.mus_piezas)."""
    quien = f"{c.j.nombre} {c.j.apellido}".strip()
    return [{"id": "h:cripta_" + d["id"], "sala": sid, "nombre": mayuscula(d["nombre"]),
             "texto": (d["cartela"] + " " + tr("Donación de {quien}.").format(quien=quien)).strip(),
             "pregunta": "", "respuesta": "", "pista": "", "sonido": "", "decision": "", "delicada": False}
            for d in colecciones(c.p.datos) if d["sala"] == sid and d["id"] in c.st().colecciones]


# ====================================================================== menús
def opcion_museo(c, l):
    def texto():
        n = len(c.por_entregar())
        return tr("El taller de las criptas: una pieza por entregar") if n == 1 else tr("El taller de las criptas: {n} piezas por entregar").format(n=n) if n else tr("El taller de las criptas")
    return Opcion(texto, lambda: menu(c, l),
                  ayuda=tr("El permiso para excavar en las criptas del cementerio, restaurar lo que has sacado, entregarlo y las colecciones del museo."))


def menu(c, l):
    """El taller de las criptas, en un museo."""
    p, app = c.p, c.p.app

    def dice(t):
        m.refrescar(False)
        if t:
            app.decir(t, True)

    def ops():
        lista = []
        if p.cfg["criptas_permiso"]:
            n = permiso_quedan(c)
            if n:
                lista.append(Opcion(tr("Tu permiso de excavación: hoy es el último día") if n == 1 else tr("Tu permiso de excavación: quedan {n} días, contando hoy").format(n=n), None,
                                    ayuda=tr("Mientras vale, bajar a las criptas es legal: no te para el vigilante, y lo que saques va al taller del museo.")))
            else:
                lista.append(Opcion(tr("Pedir un permiso de excavación: {euros}, para {dias} días").format(euros=euros(AJ.entero("permiso_precio")), dias=AJ.entero("permiso_dias")),
                                    lambda: dice(pedir_permiso(c)), callado=True,
                                    ayuda=tr("Con él, bajar a las criptas es legal: ni vigilante ni delito. A cambio, lo que saques es del museo, que te da una recompensa al entregarlo. "
                                             "Caduca, y no se lo dan a quien han pillado hace poco sacando cosas de las tumbas.")))
        for x in c.por_entregar():
            lista.append(Opcion(tr("{pieza}, {origen}, {estado}").format(pieza=mayuscula(c.nombre_pieza(x)), origen=tr("con permiso") if x.get("permiso") else tr("sin permiso"),
                                                                        estado=estado_txt(x)),
                                lambda x=x: menu_pieza(c, l, x), ayuda=tr("Restaurarla o entregarla.")))
        if len(c.por_entregar()) > 1:
            lista.append(Opcion(tr("Entregar todo lo hallado en las criptas"), lambda: dice(entregar(c, l, c.por_entregar())),
                                ayuda=tr("Tal como está cada pieza. Lo sacado con permiso se paga, más si está restaurado; lo demás solo sube tu prestigio.")))
        total = colecciones(p.datos)
        if total:
            lista.append(Opcion(tr("Las colecciones del museo: {n} completas de {total}").format(n=sum(d["id"] in c.st().colecciones for d in total), total=len(total)),
                                lambda: menu_colecciones(c), ayuda=tr("Qué piezas forman cada una y cuáles faltan.")))
        return lista + [Opcion(tr("Volver"), lambda: app.cerrar(m))]
    m = Menu(app, tr("El taller de las criptas"), ops)
    app.abrir(m)
    return m


def menu_pieza(c, l, x):
    app = c.p.app

    def hecha():
        return not any(x is y for y in c.por_entregar())

    def limpiar():
        r = restaurar(c, x, c.azar)
        if isinstance(r, str):
            m.refrescar(False)
            app.decir(r, True)

    def dar():
        t = entregar(c, l, [x])
        app.cerrar(m)
        app.pila[-1].refrescar(False)
        app.decir(t, True)

    def ops():
        if hecha():
            return [Opcion(tr("Volver"), lambda: app.cerrar(m))]
        lista = []
        modo = modo_restaurar(c.p)
        if modo != "no" and not x.get("resto"):
            if modo == "encargo":
                lista.append(Opcion(tr("Encargar que la restauren: {euros}").format(euros=euros(precio_encargo())), limpiar,
                                    ayuda=tr("La restauradora del museo la deja bien, sin riesgo. En Opciones puedes elegir hacerlo tú, más barato.")))
            else:
                lista.append(Opcion(tr("Restaurarla: {euros} de material").format(euros=euros(AJ.entero("restaurar_precio"))), limpiar, callado=True,
                                    ayuda=tr("Se hace de oído: eliges con qué limpiarla por cómo suena, y frotas hasta que suene clara. Si te equivocas, se estropea.")))
        n = recompensa(x)
        lista.append(Opcion(tr("Entregarla al museo: {euros}").format(euros=euros(n)) if n else tr("Entregarla al museo, sin dinero"), dar,
                            ayuda=tr("Sube tu prestigio y la fama del museo, más si está restaurada. Solo se paga lo sacado con permiso.")))
        return lista + [Opcion(tr("Volver"), lambda: app.cerrar(m))]
    m = Menu(app, lambda: tr("{pieza}, {estado}").format(pieza=mayuscula(c.nombre_pieza(x)), estado=estado_txt(x)), ops)
    app.abrir(m)
    return m


def coleccion_txt(c, d):
    st = c.st()
    if d["id"] in st.colecciones:
        return tr("{nombre}: completa").format(nombre=mayuscula(d["nombre"]))
    faltan = [CATALOGO[x]["nombre"] for x in d["piezas"] if x not in st.vitrina]
    return tr("{nombre}: faltan {piezas}").format(nombre=mayuscula(d["nombre"]), piezas=con_y(faltan)) if len(faltan) > 1 else \
        tr("{nombre}: falta {piezas}").format(nombre=mayuscula(d["nombre"]), piezas=con_y(faltan))


def menu_colecciones(c):
    app = c.p.app
    ayuda = tr("Cuentan las piezas entregadas en buen estado: restauradas, si juegas a restaurar. Al completarla ganas prestigio y, si todas se sacaron con permiso, un premio en dinero.")
    ops = [Opcion(coleccion_txt(c, d), None, ayuda=(d["cartela"] + " " + ayuda).strip()) for d in colecciones(c.p.datos)]
    m = Menu(app, tr("Las colecciones de las criptas"), ops + [Opcion(tr("Volver"), lambda: app.cerrar(m))])
    app.abrir(m)
    return m
