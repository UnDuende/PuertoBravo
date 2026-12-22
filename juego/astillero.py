"""El astillero: mejoras para tu barco (versión 1.8.3, lo que pide el foro tras la 1.8.2). Opcional: con la opción «El
astillero: mejoras para tu barco» en no, las náuticas venden barcos como siempre y los barcos van de serie.

Como el taller para los coches (tuneo.py y sistemas.MEJORAS), pero en las náuticas que ya están en el mapa (Náutica El
Timón en Puerto Bravo, Náutica San Lucero y Efectos Navales Mendoza en Cala Brava), que tienen su astillero. A tu barco,
amarrado en un embarcadero de esa localidad, se le monta:

- Casco reforzado: aguanta más golpes (el efecto «blindaje» de las mejoras del taller).
- Motor: más velocidad punta y más aceleración, y suena más agudo («motor»).
- Hélice: arranca y acelera mucho mejor («turbo»).
- Depósito mayor: con el combustible activado, los barcos propios gastan gasóleo en el mar y caben más litros («deposito»).
- Sonar y ecosonda: pescando desde tu barco, pican antes y salen peces mejores, con su pitido («sonar»).
- Luces de navegación y foco: de noche se oyen las balizas de los muelles y los lugares del mar desde más lejos («luces»).
- Bodega con nevera: el pescado sacado desde tu barco llega fresco y vale más en la lonja («bodega»).

En el astillero también se reparan los golpes del casco: una parte fija y un tanto por ciento del precio del barco según
lo tocado que esté, menos si sabes mecánica, como en el taller de los coches.

Las mejoras van con el barco (en su ficha de j.barcos, «astillero») y salen en la ficha técnica comparada. Con el
combustible activado, en el astillero también se llena el depósito, en los muelles del mar se reposta y, si te quedas
seco, se pide un remolque desde el móvil (Servicios, asistencia). Los números, las frases y las mejoras están en los
datos (foro_183.json: astillero y mejoras_barco) y en el editor de mods. En un servidor en línea no hay astillero.
"""
from . import contenido
from .i18n import tr
import math

from .ajustes import Ajustes

AJ = Ajustes("astillero", {
    "deposito_base": 40, "deposito_por_salud": 0.4, "precio_litro": 1.9, "remolque_precio": 250, "remolque_litros": 20,
    "sonar_peces_pct": 60, "obra_horas": 2, "reparar_base": 60, "reparar_pct": 10, "reparar_horas": 1,
}, {
    "lugares": ["nautica_pb", "sl_nautica", "cb_nautica"],
    "frases_entrar": [tr("El astillero huele a resina y a gasóleo. Se oyen lijadoras, martillos y el agua contra el varadero."),
                      tr("En el varadero hay un velero sobre caballetes y dos operarios lijando el casco. El encargado se limpia las manos para atenderte.")],
    "frases_montada": [tr("Sacan {barco} del agua con la grúa y se ponen con {mejora}. A las {hora} está de vuelta en su amarre, con {mejora} de nivel {nivel}."),
                       tr("{mejora} de nivel {nivel} montado en {barco}. El encargado te da una palmada en el hombro: «Ahora sí que es un barco»."),],
    "frases_lleno": [tr("Llenan el depósito de {barco}: {litros} litros de gasóleo, {euros}.")],
    "frases_seco": [tr("El motor tose y se para: te has quedado sin gasóleo. Desde el móvil, en Servicios, pide un remolque."),],
    "frases_remolque": [tr("Llega la lancha de Salvamento y te remolca hasta {lugar}. Te dejan el barco amarrado con {litros} litros para que no vuelva a pasar."),],
    "frases_sonar": [tr("La ecosonda pita: hay un banco de peces justo debajo."), tr("La ecosonda marca peces a poca profundidad.")],
    "frases_reparado": [tr("Sacan {barco} al varadero, lijan los golpes y le dan resina nueva. A las {hora} está de vuelta en su amarre, como nuevo.")],
}, cero=("deposito_base", "deposito_por_salud", "remolque_litros", "sonar_peces_pct", "obra_horas", "reparar_base", "reparar_pct", "reparar_horas"))

# Las mejoras del astillero (los datos: mejoras_barco). Lo que no digan los datos vale esto.
_MEJORAS_SERIE = [
    {"id": "casco", "nombre": tr("Casco reforzado"), "efecto": "blindaje", "niveles": 3, "por_nivel": 25, "precio": 1500, "sonido": "casco_lijado",
     "desc": tr("Fibra y resina nuevas en el casco: aguanta más golpes contra las rocas, los muelles y otros barcos.")},
    {"id": "motor_barco", "nombre": tr("Motor marino"), "efecto": "motor", "niveles": 3, "por_nivel": 8, "precio": 2200, "sonido": "helice_montar",
     "desc": tr("Más caballos: más velocidad punta y más aceleración. Se oye: el motor suena más agudo.")},
    {"id": "helice", "nombre": tr("Hélice de alto rendimiento"), "efecto": "turbo", "niveles": 2, "por_nivel": 12, "precio": 1200, "sonido": "helice_montar",
     "desc": tr("Una hélice de palas mejor torneadas: arranca y acelera mucho mejor, y corre algo más.")},
    {"id": "deposito_barco", "nombre": tr("Depósito mayor"), "efecto": "deposito", "niveles": 2, "por_nivel": 35, "precio": 900, "sonido": "helice_montar",
     "desc": tr("Caben más litros de gasóleo: más millas sin repostar. Solo se nota jugando con combustible, que en tu barco se gasta en el mar.")},
    {"id": "sonar", "nombre": tr("Sonar y ecosonda"), "efecto": "sonar", "niveles": 2, "por_nivel": 25, "precio": 1800, "sonido": "ecosonda",
     "desc": tr("Pescando desde tu barco, la ecosonda pita cuando hay peces debajo: pican antes y salen peces mejores.")},
    {"id": "luces", "nombre": tr("Luces de navegación y foco"), "efecto": "luces", "niveles": 2, "por_nivel": 50, "precio": 700, "sonido": "foco_barco",
     "desc": tr("De noche, las balizas de los muelles y los lugares del mar se oyen desde más lejos: se navega mejor a oscuras.")},
    {"id": "bodega", "nombre": tr("Bodega con nevera"), "efecto": "bodega", "niveles": 2, "por_nivel": 15, "precio": 1100, "sonido": "bodega_cierre",
     "desc": tr("El pescado que sacas desde tu barco va en hielo: llega fresco a la lonja y vale más.")},
]
MEJORAS = []
EFECTOS = ("blindaje", "motor", "turbo", "deposito", "sonar", "luces", "bodega")


def _num(v, serie, minimo=0.0):
    try:
        return max(minimo, float(v))
    except (TypeError, ValueError):
        return serie


def configurar(datos):
    """Las mejoras de los datos (con los mods). Lo que falte vale lo de serie."""
    MEJORAS.clear()
    for d in datos.get("mejoras_barco") or _MEJORAS_SERIE:
        if not isinstance(d, dict) or not d.get("id") or not d.get("nombre") or d.get("efecto") not in EFECTOS:
            continue
        MEJORAS.append({"id": str(d["id"]), "nombre": str(d["nombre"]), "efecto": d["efecto"], "niveles": max(1, int(_num(d.get("niveles"), 1, 1))),
                        "por_nivel": _num(d.get("por_nivel"), 10), "precio": int(_num(d.get("precio"), 1000)), "sonido": str(d.get("sonido") or "helice_montar"),
                        "desc": str(d.get("desc") or "")})
    if not MEJORAS:
        configurar({"mejoras_barco": _MEJORAS_SERIE})


configurar({})


def mejora(ident):
    return next((m for m in MEJORAS if m["id"] == ident), None)


def activo(p):
    """¿Va el astillero? Con la opción y sin conexión."""
    return bool(p.cfg["astillero"]) and contenido.permite(p, "astillero")


def es_astillero(p, l):
    return l is not None and activo(p) and (l.id in AJ.lista("lugares") or (l.tipo == "nautica" and bool(l.get("astillero"))))


def efecto(v, cual):
    """Lo que lleva ganado un barco en un efecto, en tanto por uno, por sus mejoras del astillero (v.mejoras_barco)."""
    mb = getattr(v, "mejoras_barco", None)
    if not mb:
        return 0.0
    total = 0.0
    for k, n in mb.items():
        m = mejora(k)
        if m is not None and m["efecto"] == cual and n:
            total += min(int(n), m["niveles"]) * m["por_nivel"] / 100.0
    return total


def deposito(modelo):
    """Los litros de serie del barco de un modelo, si gasta: más cuanto más grande (su resistencia)."""
    return float(modelo.get("deposito_barco") or AJ("deposito_base") + AJ("deposito_por_salud") * float(modelo.get("salud", 100)))


def euros_txt(n):
    return tr("1 euro") if int(n) == 1 else tr("{n} euros").format(n=int(n))


class _Barco:
    """Lo que necesitan las cuentas: un objeto con las mejoras de un barco amarrado."""

    def __init__(self, b):
        self.mejoras = {}
        self.mejoras_barco = dict((b or {}).get("astillero") or {})


def al_maximo(mejoras):
    """Las mejoras del astillero de un barco con todas en su nivel más alto (el truco de las mejoras al máximo)."""
    return dict(mejoras or {}, **{m["id"]: m["niveles"] for m in MEJORAS})


def guardar(b_actual, v, en):
    """La ficha de tu barco al amarrarlo: con su estado, su gasóleo y sus mejoras (nada se pierde por el camino)."""
    d = dict(b_actual or {})
    d.pop("en", None)
    if v is not None:
        d["salud"] = v.salud
        if getattr(v, "litros", None) is not None and getattr(v, "deposito_barco", 0):
            d["litros"] = round(float(v.litros), 1)
    d["en"] = en
    return d


def al_zarpar(p, v, propio, salud=None):
    """Tu barco sale del amarre: sus mejoras del astillero, su depósito y lo que le quedaba de gasóleo."""
    if not propio or not activo(p):
        return
    v.mejoras_barco = dict(propio.get("astillero") or {})
    if v.mejoras_barco:
        from . import sistemas
        v.salud_max = float(v.modelo["salud"]) * sistemas.factor_blindaje(v)
        v.salud = min(v.salud_max, float(salud)) if salud is not None else v.salud_max
    v.deposito_barco = deposito(v.modelo)
    if propio.get("litros") is not None:
        v.litros = float(propio["litros"])


class Astillero:
    """Mixin de Partida."""

    def ast_activo(self):
        return activo(self)

    def ast_mio(self, v):
        """¿Es este el barco tuyo con el que has zarpado?"""
        return v is not None and v.modelo.get("barco") and bool(getattr(self.j, "barco_actual", None)) and getattr(v, "propio", False)

    def ast_gasta(self, v):
        """Con el combustible y el astillero: tu barco gasta gasóleo en el mar."""
        return self.ast_activo() and self.ast_mio(v) and float(getattr(v, "deposito_barco", 0) or 0) > 0

    def ast_mi_barco(self):
        v = self.j.veh
        return v if self.ast_mio(v) else None

    # ------------------------------------------------------------------ efectos en el mar
    def ast_alcance_mar(self):
        """Cuánto más lejos se oyen las balizas de noche con las luces: 1 sin ellas, de día o fuera del barco."""
        v = self.ast_mi_barco()
        if v is None or not self.es_noche():
            return 1.0
        return 1.0 + efecto(v, "luces")

    def ast_pesca_espera(self):
        """Lo que tarda en picar, en tanto por uno, pescando desde tu barco con el sonar."""
        v = self.ast_mi_barco()
        if v is None or self.mundo.tipo != "mar":
            return 1.0
        e = efecto(v, "sonar")
        if e > 0:
            self.son("ecosonda", cat="interfaz", vol=0.5)
            self.decir(AJ.frase("frases_sonar"))
        return max(0.3, 1.0 - e)

    def ast_pesos_peces(self, peces, pesos):
        """Con el sonar, los peces de más valor salen más a menudo."""
        v = self.ast_mi_barco()
        e = efecto(v, "sonar") if v is not None else 0.0
        if e <= 0 or not peces:
            return pesos
        tope = max(1, max(int(x.get("valor", 0) or 0) for x in peces))
        extra = AJ("sonar_peces_pct") / 100.0 * e
        return [w * (1.0 + extra * max(0, int(x.get("valor", 0) or 0)) / tope) for x, w in zip(peces, pesos)]

    def ast_valor_pez(self):
        """Lo que vale de más el pescado sacado desde tu barco con la bodega."""
        v = self.ast_mi_barco()
        return 1.0 + (efecto(v, "bodega") if v is not None else 0.0)

    # ------------------------------------------------------------------ gasóleo
    def ast_repostar_mar(self):
        v = self.ast_mi_barco()
        if v is None or not self.gasta(v):
            return False
        n = self.repostar(v, precio=AJ("precio_litro"))
        if n:
            self.decir(AJ.frase("frases_lleno", barco=v.nombre, litros=int(round(n)), euros=euros_txt(max(1, int(round(n * AJ("precio_litro")))))), True)
        else:
            self.decir(tr("El depósito está lleno."), True)
        return bool(n)

    def ast_remolque(self):
        """Te has quedado seco en el mar: Salvamento te remolca hasta el muelle más cercano. True si se ha hecho."""
        v = self.ast_mi_barco()
        if v is None or self.mundo.tipo != "mar":
            return False
        muelles = [l for l in self.mundo.lugares.values() if l.tipo == "muelle" and self.lug(l.get("a_lugar")) is not None]
        if not muelles:
            return False
        x, y = self.pos()
        m = min(muelles, key=lambda l: math.hypot(l.x - x, l.y - y))
        dest = self.lug(m.get("a_lugar"))
        if not self.pagar(AJ.entero("remolque_precio")):
            return True
        v.litros = max(float(getattr(v, "litros", 0) or 0), AJ("remolque_litros"))
        j = self.j
        j.barcos.append(guardar(j.barco_actual, v, dest.id))
        j.barco_actual = None
        self.salir_vehiculo(forzado=True)
        self.quitar_vehiculo(v)
        self.son("sirena_barco", cat="interfaz", vol=0.5)
        j.stats["remolques_barco"] = j.stats.get("remolques_barco", 0) + 1
        self.cambiar_mapa(dest.mapa, dest.x, dest.y, None, AJ.frase("frases_remolque", lugar=dest.nombre, litros=AJ.entero("remolque_litros")))
        return True

    # ------------------------------------------------------------------ en el astillero
    def ast_barcos_aqui(self, l):
        """Tus barcos amarrados en un embarcadero de esta localidad: [(índice en j.barcos, ficha)]."""
        return [(k, b) for k, b in enumerate(self.j.barcos) if self.lug(b.get("en")) is not None and self.lug(b.get("en")).mapa == l.mapa]

    def ast_nivel(self, b, m):
        return int((b.get("astillero") or {}).get(m["id"], 0) or 0)

    def ast_precio(self, b, m):
        return m["precio"] * (self.ast_nivel(b, m) + 1)

    def ast_montar(self, b, m):
        """Monta el siguiente nivel de una mejora en un barco amarrado. (bien, texto)"""
        n = self.ast_nivel(b, m)
        if n >= m["niveles"]:
            return False, tr("{mejora} ya está al máximo en este barco.").format(mejora=m["nombre"])
        if not self.pagar(self.ast_precio(b, m)):
            return False, ""
        b.setdefault("astillero", {})[m["id"]] = n + 1
        if m["efecto"] == "blindaje":                            # el casco nuevo sale del varadero como nuevo
            b["salud"] = self.ast_salud_max(b)
        self.son(m["sonido"], cat="interfaz", vol=0.8)
        self.pasar_horas(AJ("obra_horas"))
        st = self.j.stats
        st["mejoras_barco"] = st.get("mejoras_barco", 0) + 1
        from .iglesias import hora_dicha
        return True, AJ.frase("frases_montada", barco=b.get("nombre") or b.get("modelo"), mejora=m["nombre"], nivel=n + 1, hora=hora_dicha(self.reloj))

    def ast_salud_max(self, b):
        """Lo que aguanta un barco amarrado entero: la resistencia de su modelo con el casco reforzado que lleve."""
        mo = self.modelos.get(b.get("modelo")) or {}
        return float(mo.get("salud", 100)) * (1.0 + efecto(_Barco(b), "blindaje"))

    def ast_estado(self, b):
        """Cómo está el casco de un barco amarrado, de 0 a 1. Sin dato de salud, entero."""
        tope = self.ast_salud_max(b)
        if b.get("salud") is None or tope <= 0:
            return 1.0
        return max(0.0, min(1.0, float(b["salud"]) / tope))

    def ast_coste_reparar(self, b):
        """Lo que cuesta dejar el casco como nuevo: una parte fija y un tanto por ciento del precio del barco según lo tocado
        que esté; si sabes mecánica, menos, como en el taller. 0 si no tiene golpes."""
        golpes = 1.0 - self.ast_estado(b)
        if golpes < 0.005:
            return 0
        from .biblioteca import factor_taller
        mo = self.modelos.get(b.get("modelo")) or {}
        return max(1, int((AJ("reparar_base") + golpes * float(mo.get("precio", 0) or 0) * AJ("reparar_pct") / 100.0) * factor_taller(self)))

    def ast_reparar(self, b):
        """Repara los golpes de un barco amarrado. (bien, texto)"""
        coste = self.ast_coste_reparar(b)
        nombre = b.get("nombre") or b.get("modelo")
        if not coste:
            return False, tr("{barco} está como nuevo: no hay nada que reparar.").format(barco=nombre)
        if not self.pagar(coste):
            return False, ""
        b["salud"] = self.ast_salud_max(b)
        self.son("casco_lijado", cat="interfaz", vol=0.8)
        self.pasar_horas(AJ("reparar_horas"))
        st = self.j.stats
        st["reparaciones_barco"] = st.get("reparaciones_barco", 0) + 1
        from .iglesias import hora_dicha
        return True, AJ.frase("frases_reparado", barco=nombre, hora=hora_dicha(self.reloj))

    def ast_capacidad(self, b):
        mo = self.modelos.get(b.get("modelo")) or {}
        from . import sistemas
        return deposito(mo) * sistemas.factor_deposito(_Barco(b))

    def ast_llenar(self, b):
        """Llena el depósito de un barco amarrado."""
        cap = self.ast_capacidad(b)
        hay = float(b.get("litros", cap) if b.get("litros") is not None else cap)
        n = cap - hay
        if n < 0.5:
            return False, tr("El depósito está lleno.")
        euros = max(1, int(round(n * AJ("precio_litro"))))
        if not self.pagar(euros):
            return False, ""
        b["litros"] = round(cap, 1)
        self.son("repostar", cat="interfaz")
        return True, AJ.frase("frases_lleno", barco=b.get("nombre") or b.get("modelo"), litros=int(round(n)), euros=euros_txt(euros))

    def ast_ficha(self, b):
        """La ficha técnica del barco con sus mejoras, y lo que lleva montado."""
        from . import ficha_vehiculo
        mo = self.modelos.get(b.get("modelo"))
        if mo is None:
            return ""
        partes = [ficha_vehiculo.ficha(mo, {"barco:" + k: n for k, n in (b.get("astillero") or {}).items()})]
        if b.get("palmares"):
            partes.append(self.sis.palmares.ficha_txt(b))       # las regatas que ha ganado (palmares.py)
        o = _Barco(b)
        if self.combustible_activo():
            cap = self.ast_capacidad(b)
            hay = b.get("litros")
            partes.append(tr("Depósito de gasóleo: {c} litros, {h}.").format(c=int(round(cap)), h=tr("lleno") if hay is None else tr("con {n}").format(n=int(round(float(hay))))))
        extra = []
        if efecto(o, "sonar"):
            extra.append(tr("sonar que hace picar un {n} por ciento antes").format(n=int(round(100 * min(0.7, efecto(o, "sonar"))))))
        if efecto(o, "luces"):
            extra.append(tr("luces que de noche hacen oír las balizas un {n} por ciento más lejos").format(n=int(round(100 * efecto(o, "luces")))))
        if efecto(o, "bodega"):
            extra.append(tr("bodega con nevera: el pescado vale un {n} por ciento más").format(n=int(round(100 * efecto(o, "bodega")))))
        if extra:
            partes.append(tr("Lleva además: {lista}.").format(lista=", ".join(extra)))
        return " ".join(partes)


# ====================================================================== los menús
def opcion_nautica(p, l, Menu, Opcion):
    """La opción del astillero en el menú de la náutica. None si aquí no hay astillero."""
    if not es_astillero(p, l):
        return None
    return Opcion(tr("El astillero: mejorar tu barco"), lambda: menu_astillero(p, l, Menu, Opcion), callado=True,
                  ayuda=tr("Casco reforzado, motor, hélice, depósito mayor, sonar, luces y bodega con nevera, para tus barcos amarrados en esta localidad. "
                           "Cada mejora tiene su precio y se nota al navegar."))


def menu_astillero(p, l, Menu, Opcion):
    app = p.app
    p.son("astillero_ambiente", cat="interfaz", vol=0.5)

    def ops():
        lista = []
        for k, b in p.ast_barcos_aqui(l):
            nombre = b.get("nombre") or b.get("modelo")
            e = p.lug(b.get("en"))
            n = sum(int(x or 0) for x in (b.get("astillero") or {}).values())
            lista.append(Opcion(tr("{barco}, amarrado en {lugar}: {n} mejoras").format(barco=nombre, lugar=e.nombre if e else "", n=n),
                                lambda b=b: menu_barco(p, b, Menu, Opcion), callado=True, ayuda=p.ast_ficha(b)))
        if not lista:
            lista.append(Opcion(tr("No tienes ningún barco amarrado en esta localidad"),
                                ayuda=tr("Atraca tu barco en un muelle de aquí para traerlo al astillero. Los barcos se compran en la náutica.")))
        lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        return lista
    m = Menu(app, tr("El astillero de {lugar}").format(lugar=l.nombre), ops, intro=AJ.frase("frases_entrar"))
    app.abrir(m)
    return m


def menu_barco(p, b, Menu, Opcion):
    app = p.app

    def montar(mj):
        def f():
            ok, texto = p.ast_montar(b, mj)
            if texto:
                if not ok:
                    app.son("error")
                app.decir(texto, True)
            mb.refrescar(False)
        return f

    def llenar():
        ok, texto = p.ast_llenar(b)
        if texto:
            if not ok:
                app.son("error")
            app.decir(texto, True)

    def reparar():
        ok, texto = p.ast_reparar(b)
        if texto:
            if not ok:
                app.son("error")
            app.decir(texto, True)
        mb.refrescar(False)

    def reparar_txt():
        coste = p.ast_coste_reparar(b)
        if not coste:
            return tr("Reparar los golpes del casco: está como nuevo")
        return tr("Reparar los golpes del casco: está al {n} por ciento, {e}").format(n=int(p.ast_estado(b) * 100), e=euros_txt(coste))

    def ops():
        lista = [Opcion(tr("Ficha técnica"), lambda: app.decir(p.ast_ficha(b), True), ayuda=tr("Lo que corre, acelera, frena y aguanta con lo que lleva, y lo demás que tiene montado.")),
                 Opcion(reparar_txt, reparar, callado=True,
                        ayuda=tr("Lo sacan al varadero y le arreglan los golpes contra las rocas, los muelles y otros barcos. Cuanto más tocado está, más cuesta."))]
        for mj in MEJORAS:
            n = p.ast_nivel(b, mj)
            if n >= mj["niveles"]:
                texto = tr("{mejora}: nivel {n}, el máximo").format(mejora=mj["nombre"], n=n)
            else:
                texto = tr("{mejora}: nivel {n} de {t}. El siguiente, {e}").format(mejora=mj["nombre"], n=n, t=mj["niveles"], e=euros_txt(p.ast_precio(b, mj)))
            lista.append(Opcion(texto, montar(mj), callado=True, ayuda=mj["desc"]))
        if p.combustible_activo():
            lista.append(Opcion(tr("Llenar el depósito de gasóleo"), llenar, callado=True,
                                ayuda=tr("Con el combustible activado, tu barco gasta gasóleo en el mar. Aquí se llena; en el mar, en los muelles.")))
        lista.append(Opcion(tr("Volver"), lambda: app.cerrar(mb)))
        return lista
    mb = Menu(app, b.get("nombre") or b.get("modelo"), ops)
    app.abrir(mb)
    return mb
