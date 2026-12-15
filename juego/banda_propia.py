"""Tu banda como una organización de verdad (1.8.1, issue 73 y lo que pide el foro: más de diez).

Lo de siempre sigue igual (reclutar, llamar a los tuyos, la paga, la lealtad, las tareas de vender y cocinar de capo.py y
los golpes preparados de golpes.py). Esto añade:

- Jerarquía: cada uno tiene su rango (novato, soldado, capo y lugarteniente, en los datos). El rango dice lo que cobra, lo
  que rinde en las tareas y a cuántos tiene a su cargo. Los ascensos se ganan con méritos (días de tarea bien hecha,
  golpes, defensas) y lealtad; quien se los ha ganado y no asciende, se queja y se enfría. Degradar duele.
- Mando: tú solo puedes ocuparte de unos pocos; cada capo y el lugarteniente se ocupan de otros tantos. Los que se quedan
  sin nadie que se ocupe de ellos pierden lealtad cada día: una banda grande necesita mandos.
- Tareas que pasan aunque no estés: vigilar un barrio (frustra ataques y cuida la lealtad del barrio), defender un
  territorio (suma defensa ante un asalto y planta cara a los ataques), cobrar protección a los negocios de un barrio (a la
  caja de la banda, con riesgo de detención y algo de mal ambiente en el barrio) y acompañarte (son los primeros en venir
  cuando llamas). Con heridos, muertos y detenidos.
- Tamaño: el cupo sale de tus barrios, de tu sede y de tu fama, hasta un tope alto (decenas). La sede se compra y se
  amplía por escalones. Los que te acompañan a la vez siguen siendo pocos, para que se pueda jugar.
- La caja de la banda: lo que cobran por protección va a ella; la paga sale primero de la caja y luego de tu bolsillo.
- Candidatos: con fama, gente de la calle pide entrar; se acepta o se rechaza desde Tu banda.
- Disolver la banda: los tuyos se despiden, los barrios vuelven a quien los tenía, la caja es tuya y te devuelven una
  parte de lo invertido. Las bandas que iban a por ti tardan unos días en olvidarte (alguna represalia en ese tiempo) y
  vuelves a ser independiente. Se puede volver a fundar una más adelante.

Solo sin conexión: en un servidor la banda es de jugadores y la lleva el servidor. Los números, las frases, los rangos y
las sedes están en los datos (data/datos/banda_propia.json) y en el editor de mods.
"""
from . import contenido
from .i18n import tr
import random

from . import sistemas
from .ajustes import Ajustes

AJ = Ajustes("banda_propia", {
    # el tamaño
    "tope": 60, "tope_por_sede": 20, "tope_max": 200, "tope_sin": 500, "cupo_base": 1, "por_barrio": 1, "fama_por_plaza": 10, "fama_plazas_max": 10, "acompanan_max": 8,
    # el mando
    "jefe_a_cargo": 8, "descontrol_resta": 2, "merito_tarea": 1, "merito_golpe": 3, "merito_defensa": 2,
    "ascenso_lealtad": 10, "degradar_lealtad": 25, "pide_ascenso_dias": 7, "pide_ascenso_resta": 3,
    # las tareas
    "proteccion_min": 40, "proteccion_max": 120, "proteccion_detencion": 5, "proteccion_baja_dias": 3, "proteccion_barrio": 1,
    "vigilar_frustra": 30, "vigilar_barrio": 1, "defensa_por_defensor": 6, "defender_repele": 25, "defender_ultima_pct": 150, "defender_herido": 15, "defender_muere": 4,
    "herido_dias": 3, "peso_hasta": 10, "peso_resto_pct": 35, "policia_por_diez": 4, "policia_baja_dias": 4,
    # los candidatos
    "candidato_prob": 6, "candidato_fama": 0.3, "candidato_max": 3, "candidato_dias": 3, "candidato_pct": 50,
    # disolver la banda
    "devolucion_pct": 30, "refundar_dias": 3, "calma_dias": 7, "enfria_dia": 8, "represalia_prob": 25, "represalia_min": 2, "represalia_max": 3,
    "rep_devolver": 10, "fin_rep": -10, "despedidas_dichas": 4,
}, {
    "frases_despedida_leal": [tr("{n}, {rango}, te da un abrazo largo: «Ha sido un honor, {alias}. Si algún día vuelves a montar algo, me llamas»."),
                              tr("{n} se queda un rato sin decir nada y te estrecha la mano: «Contigo he aprendido más que en toda mi vida. Cuídate»."),
                              tr("«Lo que tú digas, {alias}», dice {n}. «Pero que sepas que yo no me olvido de quien me dio de comer»."),],
    "frases_despedida_normal": [tr("{n} recoge sus cosas, te hace un gesto con la cabeza y se pierde calle abajo."),
                                tr("«Bueno, pues se acabó», dice {n}, encogiéndose de hombros. «Ya nos veremos por ahí»."),
                                tr("{n} cuenta lo que le debes, se lo guarda y se despide sin mucho drama.")],
    "frases_despedida_rencor": [tr("{n} escupe al suelo: «Para esto me he jugado el cuello». Dicen que se va con otra banda."),
                                tr("{n} no se despide. Se lleva lo que sabe de ti y se va con quien le pague mejor.")],
    "frases_disuelta": [tr("{banda} ya no existe. Ni nombre, ni barrios, ni nadie que cobre de ti: vuelves a ir por libre."),
                        tr("Se acabó {banda}. Las calles que eran vuestras vuelven a sus dueños de antes, y tú vuelves a ser independiente.")],
    "frases_barrio_devuelto": [tr("{barrio} vuelve a manos de {banda}."), tr("{banda} recupera {barrio} sin pegar un tiro.")],
    "frases_barrio_libre": [tr("{barrio} queda sin dueño."), tr("Nadie manda ya en {barrio}.")],
    "frases_calma_fin": [tr("Ha pasado el tiempo y ya nadie te busca: para las bandas de la ciudad vuelves a ser alguien más."),
                         tr("Las bandas que iban a por ti se han olvidado de tu cara. Vuelves a ser independiente del todo.")],
    "frases_represalia_calma": [tr("{banda} no olvida tan deprisa: alguien les ha dicho dónde estás."), tr("A {banda} le ha llegado que te has quedado sin banda. Vienen a cobrarse lo de antes.")],
    "frases_proteccion": [tr("{n} pasa por los negocios de {barrio} y vuelve con {euros} euros para la caja."), tr("En {barrio} pagan sin rechistar: {n} mete {euros} euros en la caja.")],
    "frases_proteccion_detenido": [tr("Han detenido a {n} cobrando en {barrio}: un comerciante llamó a la policía. Estará unos días fuera."),
                                   tr("{n} no vuelve de {barrio}: se lo han llevado detenido por extorsión.")],
    "frases_vigilar_frustra": [tr("{n} vio venir a los de {banda} por {barrio} y se lo hizo saber a toda la calle: se han dado la vuelta."),
                               tr("Gracias a {n}, que vigilaba {barrio}, {banda} no ha llegado ni a asomarse.")],
    "frases_defender_repele": [tr("{banda} intentó entrar en {barrio}, pero {n} y los que lo defienden los han echado a tiros."),
                               tr("En {barrio} los tuyos aguantan: {banda} se retira con la cabeza gacha.")],
    "frases_defensor_herido": [tr("A {n} le han herido en la pelea: unos días de baja."), tr("A {n} le han dado en la pelea. Se curará, pero tardará unos días.")],
    "frases_defensor_muere": [tr("{n} no ha sobrevivido a la pelea. Tu banda tiene una persona menos."), tr("En la pelea ha caído {n}. Los tuyos lo lloran esta noche.")],
    "frases_ascenso": [tr("{n} asciende a {rango}. Se le nota en la cara: no se lo esperaba tan pronto."), tr("Desde hoy, {n} es {rango}. Los demás lo celebran con una ronda.")],
    "frases_degradar": [tr("{n} baja a {rango}. No dice nada, pero aprieta los dientes."), tr("Le quitas los galones a {n}: vuelve a ser {rango}. No te lo va a perdonar fácil.")],
    "frases_pide_ascenso": [tr("{n} se queja: lleva tiempo haciéndolo bien y sigue de {rango}. Se le está agotando la paciencia."),
                            tr("Te llega que {n} anda diciendo que trabaja más que nadie y nadie se lo reconoce.")],
    "frases_candidato": [tr("Un tal {n} pregunta por ti en el barrio: quiere entrar en {banda}. Lo tienes en Tu banda, en los que piden entrar."),
                         tr("Te dicen que {n} quiere trabajar para {banda}. Si te interesa, está en Tu banda, en los que piden entrar.")],
    "frases_descontrol": [tr("Con tanta gente y tan pocos mandos, {cuantos} de los tuyos andan sin que nadie se ocupe de ellos. Se nota en el ambiente."),
                          tr("Tu banda ha crecido más que tus mandos: {cuantos} van a su aire y se van enfriando. Asciende a alguien a capo.")],
    "frases_detenido_policia": [tr("Con tanta gente tuya en la calle, la policía se fija: han detenido a {n} en un control."),
                                tr("{n} ha caído en una redada de la policía. Unos días fuera, como poco.")],
    "frases_sede": [tr("Ya tenéis {sede}. Caben más de los tuyos, y se nota en la calle."), tr("{sede} es vuestra desde hoy. Ahí cabe más gente.")],
}, cero=("cupo_base", "fama_plazas_max", "descontrol_resta", "pide_ascenso_resta", "proteccion_detencion", "proteccion_barrio", "vigilar_frustra",
         "vigilar_barrio", "defender_repele", "defender_ultima_pct", "defender_herido", "defender_muere", "policia_por_diez", "candidato_prob", "candidato_fama", "candidato_pct",
         "devolucion_pct", "refundar_dias", "calma_dias", "represalia_prob", "rep_devolver", "fin_rep", "merito_tarea", "merito_golpe", "merito_defensa",
         "ascenso_lealtad", "degradar_lealtad", "por_barrio", "defensa_por_defensor", "peso_resto_pct"))

# El rango de cada uno, de menos a más (los datos: rangos_banda). Lo que no digan los datos vale esto.
_RANGOS_SERIE = [
    {"id": "novato", "nombre": tr("novato"), "nombre_f": tr("novata"), "nivel": 0, "sueldo_pct": 80, "meritos": 0, "lealtad": 0, "a_cargo": 0, "maximo": 0,
     "por_cada": 0, "rinde_pct": 0, "lealtad_grupo": 0, "desc": tr("Acaba de entrar: cobra menos y aún tiene que demostrar lo que vale.")},
    {"id": "soldado", "nombre": tr("soldado"), "nombre_f": tr("soldado"), "nivel": 1, "sueldo_pct": 100, "meritos": 5, "lealtad": 45, "a_cargo": 0, "maximo": 0,
     "por_cada": 0, "rinde_pct": 10, "lealtad_grupo": 0, "desc": tr("Uno de los tuyos de verdad: cobra lo normal y rinde algo más en sus tareas.")},
    {"id": "capo", "nombre": tr("capo"), "nombre_f": tr("capo"), "nivel": 2, "sueldo_pct": 160, "meritos": 15, "lealtad": 60, "a_cargo": 8, "maximo": 0,
     "por_cada": 6, "rinde_pct": 20, "lealtad_grupo": 1,
     "desc": tr("Manda sobre un grupo: se ocupa de los que tiene a su cargo para que no se enfríen. Uno por cada seis de la banda, como mucho.")},
    {"id": "lugarteniente", "nombre": tr("lugarteniente"), "nombre_f": tr("lugarteniente"), "nivel": 3, "sueldo_pct": 250, "meritos": 30, "lealtad": 75, "a_cargo": 12,
     "maximo": 1, "por_cada": 0, "rinde_pct": 25, "lealtad_grupo": 1, "desc": tr("Tu mano derecha: solo uno. Se ocupa de más gente que nadie y la banda lo respeta.")},
]
# La sede de la banda, de menos a más (los datos: sedes_banda): cuánta gente cabe de más, lo que cuesta y lo que se paga al día.
_SEDES_SERIE = [
    {"id": "piso_franco", "nombre": tr("un piso franco"), "precio": 2500, "plazas": 4, "mantenimiento": 20, "barrios_min": 1, "fama_min": 0,
     "desc": tr("Un piso discreto donde dormir y guardar cosas. Caben unos pocos más.")},
    {"id": "trastienda", "nombre": tr("la trastienda de un bar"), "precio": 8000, "plazas": 10, "mantenimiento": 50, "barrios_min": 2, "fama_min": 10,
     "desc": tr("Un sitio donde reuniros sin que os vean, con su puerta de atrás.")},
    {"id": "almacen", "nombre": tr("un almacén en el puerto"), "precio": 20000, "plazas": 20, "mantenimiento": 100, "barrios_min": 4, "fama_min": 25,
     "desc": tr("Espacio para mucha gente, vehículos y mercancía. Ya sois una banda de verdad.")},
    {"id": "nave", "nombre": tr("una nave en las afueras"), "precio": 50000, "plazas": 40, "mantenimiento": 200, "barrios_min": 6, "fama_min": 45,
     "desc": tr("La sede de una organización grande: decenas de los tuyos entran y salen a todas horas.")},
]
RANGOS = []
SEDES = []
TAREAS = ("acompanar", "vigilar", "defender", "proteccion")


def _num(d, k, serie, minimo=0):
    try:
        return max(minimo, float(d.get(k, serie)))
    except (TypeError, ValueError):
        return serie


def configurar(datos):
    """Los rangos y las sedes de los datos (con los mods), ordenados de menos a más. Lo que falte vale lo de serie."""
    RANGOS.clear()
    for d in datos.get("rangos_banda") or _RANGOS_SERIE:
        if not isinstance(d, dict) or not d.get("id") or not d.get("nombre"):
            continue
        r = {"id": str(d["id"]), "nombre": str(d["nombre"]), "nombre_f": str(d.get("nombre_f") or d["nombre"]), "desc": str(d.get("desc") or "")}
        for k in ("nivel", "sueldo_pct", "meritos", "lealtad", "a_cargo", "maximo", "por_cada", "rinde_pct", "lealtad_grupo"):
            serie = next((x.get(k, 0) for x in _RANGOS_SERIE if x["id"] == r["id"]), 0)
            r[k] = int(_num(d, k, serie))
        RANGOS.append(r)
    if not RANGOS:
        RANGOS.extend(dict(x) for x in _RANGOS_SERIE)
    RANGOS.sort(key=lambda r: r["nivel"])
    SEDES.clear()
    for d in datos.get("sedes_banda") or _SEDES_SERIE:
        if not isinstance(d, dict) or not d.get("id") or not d.get("nombre"):
            continue
        s = {"id": str(d["id"]), "nombre": str(d["nombre"]), "desc": str(d.get("desc") or "")}
        for k in ("precio", "plazas", "mantenimiento", "barrios_min", "fama_min"):
            s[k] = int(_num(d, k, 0))
        SEDES.append(s)
    SEDES.sort(key=lambda s: (s["plazas"], s["precio"]))


configurar({})


def rango(ident):
    return next((r for r in RANGOS if r["id"] == ident), None) or (RANGOS[0] if RANGOS else _RANGOS_SERIE[0])


def rango_de(f):
    """El rango de alguien de tu banda: el suyo, o soldado si es de una partida anterior (o el más bajo si no lo hay)."""
    r = next((x for x in RANGOS if x["id"] == f.get("rango")), None)
    if r is None:
        r = next((x for x in RANGOS if x["id"] == "soldado"), None) or (RANGOS[0] if RANGOS else _RANGOS_SERIE[0])
    return r


def rango_txt(f, r=None):
    r = r or rango_de(f)
    return r["nombre_f"] if f.get("g") == "m" else r["nombre"]


def estado(j):
    """El estado de la banda propia, guardado con la partida (Jugador.banda_propia). Una partida antigua lo empieza vacío."""
    bp = j.banda_propia if isinstance(getattr(j, "banda_propia", None), dict) else {}
    j.banda_propia = bp
    bp.setdefault("sede", "")                # el id de la sede que tienes, o vacío
    bp.setdefault("caja", 0)                 # lo que hay en la caja de la banda
    bp.setdefault("invertido", 0)            # lo que has metido en la banda: reclutas, sede y barrios comprados
    bp.setdefault("candidatos", [])          # gente que pide entrar: [{"n", "g", "nervios", "lealtad", "hasta"}]
    bp.setdefault("calma", None)             # tras disolverla: {"hasta": día} mientras las bandas aún se acuerdan de ti
    bp.setdefault("refundar", 0)             # el día desde el que se puede volver a fundar una
    bp.setdefault("historial", [])           # las bandas que has tenido: [{"nombre", "desde", "hasta", "maximo"}]
    bp.setdefault("desde", 0)                # el día en que fundaste la banda de ahora
    bp.setdefault("maximo", 0)               # lo más grande que ha llegado a ser
    if not isinstance(bp["candidatos"], list):
        bp["candidatos"] = []
    for k in ("caja", "invertido"):
        try:
            bp[k] = max(0, int(bp[k]))
        except (TypeError, ValueError):
            bp[k] = 0
    return bp


def sede(j):
    ident = estado(j).get("sede")
    return next((s for s in SEDES if s["id"] == ident), None)


def siguiente_sede(j):
    actual = sede(j)
    plazas = actual["plazas"] if actual else -1
    return next((s for s in SEDES if s["plazas"] > plazas), None)


MODO_TOPE = {"modo": "sedes"}      # la opción «El tope de tu banda» (banda_tope): la pone al día sedes_banda.Sedes


def tope(j=None):
    """Lo más que puede mantener un jefe. Con «crece con tus sedes» (lo de serie, 1.8.6, foro 1066), cada sede de más sube
    el tope (tope_por_sede), hasta tope_max; con «fijo», el tope de siempre; con «sin tope», tope_sin."""
    base = max(1, AJ.entero("tope"))
    modo = MODO_TOPE["modo"]
    if modo == "sin":
        return max(base, AJ.entero("tope_sin"))
    if modo == "fijo" or j is None:
        return base
    lista = getattr(getattr(j, "sedes", None), "lista", None) or []
    return max(base, min(AJ.entero("tope_max"), base + AJ.entero("tope_por_sede") * max(0, len(lista) - 1)))


def plazas_fama(j):
    paso = AJ("fama_por_plaza")
    if paso <= 0:
        return 0
    return max(0, min(AJ.entero("fama_plazas_max"), int(float(getattr(j, "reputacion", 0) or 0) / paso)))


def cupo(j):
    """Cuánta gente puede mantener la banda: lo de base, uno (o lo que digan los datos) por cada barrio, lo que quepa en la
    sede y lo que da la fama, hasta el tope. Sin territorios no hay banda."""
    if not j.territorios:
        return 0
    s = sede(j)
    from . import sedes_banda      # sedes_banda importa este módulo en su cabecera
    en_mapa = sedes_banda.plazas(j)      # varias sedes en el mapa: se suman (sedes_banda.py, 1.8.5)
    n = AJ.entero("cupo_base") + int(round(AJ("por_barrio") * len(j.territorios))) + (en_mapa if en_mapa is not None else s["plazas"] if s else 0) + plazas_fama(j) + __import__("juego.constructor", fromlist=["x"]).plazas_banda(j)      # tus escondites construidos (issue 91)
    return max(1, min(tope(j), n))


def peso(n):
    """Lo que pesa una banda de n en una pelea o en la defensa de un barrio: los primeros cuentan enteros, y los demás menos
    (no se puede meter a cincuenta en la misma calle)."""
    hasta = AJ.entero("peso_hasta")
    if n <= hasta:
        return float(n)
    return hasta + (n - hasta) * AJ("peso_resto_pct") / 100.0


def _barrio_nombre(p, bid):
    from .sistemas import _nombre_barrio
    return _nombre_barrio(p, bid)[0]


class BandaPropia:
    """Mixin de Partida."""

    def banda_propia_iniciar(self):
        self._bp_t = 0.0

    def bp(self):
        return estado(self.j)

    def bp_activa(self):
        return contenido.permite(self, "banda_propia")

    # ------------------------------------------------------------------ rangos y mando
    def bp_rangos_cuenta(self):
        c = {}
        for f in self.banda_fichas():
            r = rango_de(f)["id"]
            c[r] = c.get(r, 0) + 1
        return c

    def bp_hueco_rango(self, r):
        """Cuántos más caben en ese rango (None si no tiene límite)."""
        topes = []
        if r["maximo"]:
            topes.append(r["maximo"])
        if r["por_cada"]:
            topes.append(max(1, self.j.banda // r["por_cada"]))
        if not topes:
            return None
        return max(0, min(topes) - self.bp_rangos_cuenta().get(r["id"], 0))

    def bp_cubiertos(self):
        """A cuántos de los tuyos puede ocuparse alguien: tú y tus mandos."""
        return AJ.entero("jefe_a_cargo") + sum(rango_de(f)["a_cargo"] for f in self.banda_fichas() if f.get("baja", 0) < self.dia)

    def bp_ascenso(self, f):
        """El rango al que podría ascender: (rango, motivo por el que no, o vacío)."""
        actual = rango_de(f)
        sig = next((r for r in RANGOS if r["nivel"] > actual["nivel"]), None)
        if sig is None:
            return None, tr("Ya tiene el rango más alto.")
        if int(f.get("meritos", 0)) < sig["meritos"]:
            return sig, tr('Le faltan méritos: tiene {a} y hacen falta {b}.').format(a=int(f.get("meritos", 0)), b=sig["meritos"])
        if int(f.get("lealtad", 0)) < sig["lealtad"]:
            return sig, tr('Le falta lealtad: tiene {a} y hace falta {b}.').format(a=int(f.get("lealtad", 0)), b=sig["lealtad"])
        if self.bp_hueco_rango(sig) == 0:
            return sig, tr('Ya no caben más con ese rango en una banda de vuestro tamaño.')
        return sig, ""

    def bp_ascender(self, f):
        sig, motivo = self.bp_ascenso(f)
        if sig is None or motivo:
            self.app.son("error")
            return False, motivo
        f["rango"] = sig["id"]
        f["lealtad"] = min(100, int(f.get("lealtad", 50)) + AJ.entero("ascenso_lealtad"))
        f["pide"] = 0
        self.j.stats["ascensos_banda"] = self.j.stats.get("ascensos_banda", 0) + 1
        self.son("banda_ascenso", cat="interfaz")
        extra = self.sis.ascensos.al_ascender(f, sig)            # la promesa que se cumple o se rompe (ascensos.py, 1.8.5)
        return True, AJ.frase("frases_ascenso", n=f["n"], rango=rango_txt(f, sig)) + (" " + extra if extra else "")

    def bp_degradar(self, f):
        actual = rango_de(f)
        baja = next((r for r in reversed(RANGOS) if r["nivel"] < actual["nivel"]), None)
        if baja is None:
            self.app.son("error")
            return False, tr("Ya tiene el rango más bajo.")
        f["rango"] = baja["id"]
        f["lealtad"] = max(0, int(f.get("lealtad", 50)) - AJ.entero("degradar_lealtad"))
        self.son("rechazo", cat="interfaz")
        return True, AJ.frase("frases_degradar", n=f["n"], rango=rango_txt(f, baja))

    def bp_merito(self, f, n):
        if f is not None and n:
            f["meritos"] = int(f.get("meritos", 0)) + int(n)

    # ------------------------------------------------------------------ la paga
    def bp_sueldo(self, f):
        return int(self.precio("sueldo_banda", 60) * self.banda_paga_factor() * rango_de(f)["sueldo_pct"] / 100.0 * self.sis.ascensos.factor_sueldo(f))      # su grado (ascensos.py)

    def bp_nomina(self):
        return sum(self.bp_sueldo(f) for f in self.banda_fichas())

    def bp_pagar_nomina(self, total):
        """Paga primero de la caja y lo que falte de tu bolsillo. Devuelve (pagado, de la caja) o None si no llega."""
        bp, j = self.bp(), self.j
        de_caja = min(bp["caja"], total)
        if j.dinero < total - de_caja:
            return None
        bp["caja"] -= de_caja
        j.dinero -= total - de_caja
        return total, de_caja

    def bp_invertir(self, euros):
        """Lo que metes en la banda cuenta para lo que te devuelven si la disuelves."""
        if euros > 0:
            self.bp()["invertido"] += int(euros)

    # ------------------------------------------------------------------ las tareas
    def bp_tarea(self, f):
        t = str(f.get("tarea", "") or "")
        que, _, bid = t.partition(":")
        return que, bid

    def bp_tarea_txt(self, t):
        que, _, bid = str(t).partition(":")
        if que == "acompanar":
            return tr("Va contigo: es de los primeros en venir cuando llamas")
        if que == "vigilar":
            return tr('Vigila {barrio}').format(barrio=_barrio_nombre(self, bid))
        if que == "defender":
            return tr('Defiende {barrio}').format(barrio=_barrio_nombre(self, bid))
        if que == "proteccion":
            return tr('Cobra protección en {barrio}').format(barrio=_barrio_nombre(self, bid))
        if que == "negocio":
            return self.sis.banda_negocios.tarea_txt(bid)           # lleva un negocio tuyo en su turno (banda_negocios.py, issue 140)
        if que == "prestamo":
            return self.pres_tarea_txt(bid)                      # de viaje con un vehículo tuyo (prestamo_vehiculos.py, 1.8.3)
        if que == "encargo":
            return self.sis.banda_encargos.tarea_txt(bid)        # fuera, de encargo (banda_encargos.py)
        return self.sis.banda_tareas.tarea_txt(que, bid)            # las tareas nuevas (banda_tareas.py, issue 139)

    def bp_en_barrio(self, que, bid):
        """Los tuyos con esa tarea en ese barrio que pueden trabajar hoy."""
        return [f for f in self.banda_fichas() if self.bp_tarea(f) == (que, bid) and f.get("baja", 0) < self.dia]

    def bp_defensores(self, bid):
        return len(self.bp_en_barrio("defender", bid))

    def bp_rinde(self, f):
        return 1.0 + rango_de(f)["rinde_pct"] / 100.0 + min(5, int(f.get("exp", 0))) * 0.03

    def bp_repele(self, bid, banda, azar=random, bonus=1.0):
        """Un ataque de otra banda a un barrio tuyo (sistemas.sucesos_territorio): quien lo vigila puede frustrarlo, y quien
        lo defiende puede echarlos. Devuelve la frase si no llega a nada, o vacío. Con bonus, la defensa aguanta más: es la
        última resistencia cuando el plazo vence y el jugador no ha ido (sistemas.sucesos_territorio)."""
        if not self.bp_activa():
            return ""
        barrio = _barrio_nombre(self, bid)
        vig = self.bp_en_barrio("vigilar", bid)
        if vig and azar.random() * 100 < min(90, AJ("vigilar_frustra") * len(vig)):
            f = azar.choice(vig)
            self.bp_merito(f, AJ.entero("merito_defensa"))
            return AJ.frase("frases_vigilar_frustra", n=f["n"], banda=banda, barrio=barrio)
        defs = self.bp_en_barrio("defender", bid)
        if defs and azar.random() * 100 < min(92, AJ("defender_repele") * peso(len(defs)) * bonus):
            f = azar.choice(defs)
            texto = AJ.frase("frases_defender_repele", n=f["n"], banda=banda, barrio=barrio)
            for x in defs:
                self.bp_merito(x, AJ.entero("merito_defensa"))
            herido = azar.choice(defs)
            tirada = azar.random() * 100
            if tirada < AJ("defender_muere"):
                self.fun_caido(herido, avisar=False)              # para poder despedirle en el cementerio (funeraria.py, 1.8.3)
                self.banda_echar(herido["id"])
                self.j.stats["bajas_banda"] = self.j.stats.get("bajas_banda", 0) + 1
                texto += " " + AJ.frase("frases_defensor_muere", n=herido["n"])
            elif tirada < AJ("defender_muere") + AJ("defender_herido"):
                herido["baja"] = self.dia + AJ.entero("herido_dias")
                texto += " " + AJ.frase("frases_defensor_herido", n=herido["n"])
            return texto
        return ""

    def _bp_tareas_del_dia(self, avisos):
        j = self.j
        caja = 0
        for f in list(self.banda_fichas()):
            if f.get("baja", 0) >= self.dia:
                continue
            que, bid = self.bp_tarea(f)
            if que in ("vigilar", "defender", "proteccion") and bid not in j.territorios:
                f["tarea"] = ""                                  # ese barrio ya no es tuyo: se queda sin tarea
                avisos.append(tr('{n} se queda sin tarea: {barrio} ya no es vuestro.').format(n=f["n"], barrio=_barrio_nombre(self, bid)))
                continue
            if que == "proteccion" and self.prot_factor(bid) <= 0:
                f["tarea"] = "vigilar:" + bid                    # allí ya no se cobra: lo vigila (proteccion_vecinos.py)
                que = "vigilar"
                avisos.append(tr('{n} deja de cobrar en {barrio}, que ya no paga protección: ahora lo vigila.').format(n=f["n"], barrio=_barrio_nombre(self, bid)))
            if que == "proteccion":
                if random.random() * 100 < AJ("proteccion_detencion"):
                    f["baja"] = self.dia + AJ.entero("proteccion_baja_dias")
                    f["detenido"] = True
                    f["tarea"] = ""
                    avisos.append(AJ.frase("frases_proteccion_detenido", n=f["n"], barrio=_barrio_nombre(self, bid)))
                    self.det_detener(f, "proteccion")            # con la opción, se queda dentro hasta que hagas algo (detenidos.py, 1.8.3)
                    continue
                euros = int(random.randint(*sorted((AJ.entero("proteccion_min"), AJ.entero("proteccion_max")))) * self.bp_rinde(f)
                            * self.prot_factor(bid))                 # con el precio que hayas puesto en ese barrio (proteccion_barrios.py, 1.8.3)
                if int(f.get("lealtad", 50)) < self._capo_aj("sisa_lealtad"):
                    euros = int(euros * (1 - self._capo_aj("sisa_pct") / 100.0))     # uno poco leal se queda con algo
                caja += euros
                avisos.append(AJ.frase("frases_proteccion", n=f["n"], barrio=_barrio_nombre(self, bid), euros=euros))
                if hasattr(self, "rec_barrio") and AJ("proteccion_barrio"):
                    st = self.rec_barrio(bid)
                    st["lealtad"] = max(0.0, st["lealtad"] - AJ("proteccion_barrio"))     # al barrio no le gusta pagar
                self.bp_merito(f, AJ.entero("merito_tarea"))
            elif que == "vigilar":
                if hasattr(self, "rec_barrio") and AJ("vigilar_barrio"):
                    st = self.rec_barrio(bid)
                    st["lealtad"] = min(100.0, st["lealtad"] + AJ("vigilar_barrio"))
                    st["pisado"] = self.dia                       # el barrio no se siente abandonado
                self.bp_merito(f, AJ.entero("merito_tarea"))
            elif que in ("defender", "acompanar", "vender", "cocinar"):
                self.bp_merito(f, AJ.entero("merito_tarea"))
        if caja:
            self.bp()["caja"] += caja
            self.hon_negro(caja)
            j.stats["proteccion_cobrada"] = j.stats.get("proteccion_cobrada", 0) + caja
            self.son("banda_caja", cat="interfaz", vol=0.6)

    def _capo_aj(self, k):
        from .capo import AJ as CAPO
        return CAPO(k)

    def bp_descontrol_resta(self):
        """Lo que pierde al día un miembro sin mando. La paga alta retiene uno de esos puntos: si no, el +2 diario
        de la paga alta quedaba anulado por el -2 del descontrol y cobrar más no servía de nada."""
        resta = AJ.entero("descontrol_resta")
        if getattr(self.j, "banda_paga", "normal") == "alta":
            resta = max(0, resta - 1)
        return resta

    def _bp_mando(self, avisos):
        """Quien no tiene a nadie que se ocupe de él se enfría; quien está bajo un mando, se calienta algo. Y quien ya
        merece ascender y no asciende, se queja."""
        fichas = self.banda_fichas()
        if not fichas:
            return
        activos = [f for f in fichas if f.get("baja", 0) < self.dia]
        mandos = [f for f in activos if rango_de(f)["a_cargo"]]
        cubiertos = self.bp_cubiertos()
        tropa = sorted([f for f in fichas if not rango_de(f)["a_cargo"]], key=lambda f: (-rango_de(f)["nivel"], -int(f.get("lealtad", 0))))
        sueltos = tropa[max(0, cubiertos - len(mandos)):] if len(tropa) + len(mandos) > cubiertos else []
        grupo = sum(rango_de(f)["lealtad_grupo"] for f in mandos)
        resta = self.bp_descontrol_resta()
        if sueltos and resta:
            for f in sueltos:
                f["lealtad"] = max(0, int(f["lealtad"]) - resta)
            avisos.append(AJ.frase("frases_descontrol", cuantos=len(sueltos)))
        if grupo:
            for f in tropa:
                if f not in sueltos:
                    f["lealtad"] = min(100, int(f["lealtad"]) + min(2, grupo))
        for f in fichas:
            sig, motivo = self.bp_ascenso(f)
            if sig is not None and not motivo:
                f["pide"] = int(f.get("pide", 0)) + 1
                if f["pide"] >= AJ.entero("pide_ascenso_dias"):
                    f["pide"] = 0
                    f["lealtad"] = max(0, int(f["lealtad"]) - AJ.entero("pide_ascenso_resta"))
                    avisos.append(AJ.frase("frases_pide_ascenso", n=f["n"], rango=rango_txt(f)))
            else:
                f["pide"] = 0

    def _bp_policia(self, avisos):
        """Con mucha gente en la calle, la policía se fija: de vez en cuando cae uno."""
        j = self.j
        n = j.banda
        if n < 10 or not AJ("policia_por_diez"):
            return
        if random.random() * 100 < AJ("policia_por_diez") * (n // 10):
            libres = [f for f in self.banda_fichas() if f.get("baja", 0) < self.dia and self.bp_tarea(f)[0] not in ("acompanar", "negocio")]      # llevar un negocio les sirve de tapadera (issue 140)
            if libres:
                f = random.choice(libres)
                f["baja"] = self.dia + AJ.entero("policia_baja_dias")
                f["detenido"] = True
                avisos.append(AJ.frase("frases_detenido_policia", n=f["n"]))
                self.det_detener(f, "redada")                    # con la opción, se queda dentro hasta que hagas algo (detenidos.py, 1.8.3)

    def _bp_candidatos(self, avisos):
        bp, j = self.bp(), self.j
        bp["candidatos"] = [c for c in bp["candidatos"] if isinstance(c, dict) and c.get("n") and int(c.get("hasta", 0)) >= self.dia]
        if not j.territorios or j.banda >= self.bp_cupo() or len(bp["candidatos"]) >= AJ.entero("candidato_max"):
            return
        prob = (AJ("candidato_prob") + AJ("candidato_fama") * float(j.reputacion or 0)) * self.sis.sedes.factor_candidatos() * self.sis.banda_tareas.factor_candidatos()      # las sedes que captan y quien recluta (1.8.6)
        if random.random() * 100 >= min(80, prob):
            return
        from . import gente as G
        g = random.choice("hm")
        usados = {f.get("n") for f in self.banda_fichas()} | {c["n"] for c in bp["candidatos"]}
        libres = [x for x in G.nombres(g) if x not in usados] or list(G.nombres(g))
        c = {"n": random.choice(libres), "g": g, "nervios": random.randint(30, 85), "lealtad": random.randint(45, 75),
             "hasta": self.dia + AJ.entero("candidato_dias")}
        bp["candidatos"].append(c)
        self.son("banda_candidato", cat="interfaz", vol=0.6)
        avisos.append(AJ.frase("frases_candidato", n=c["n"], banda=j.banda_nombre or tr("tu banda")))

    def bp_cupo(self):
        return cupo(self.j)

    def bp_precio_candidato(self):
        return int(self.precio("recluta", sistemas.PRECIO_RECLUTA) * AJ("candidato_pct") / 100.0)

    def bp_aceptar_candidato(self, c):
        bp, j = self.bp(), self.j
        if c not in bp["candidatos"]:
            return False, tr("Esa persona ya no está esperando.")
        if not j.territorios:
            return False, tr("Para tener banda necesitas un territorio. Conquista un barrio primero.")
        if j.banda >= self.bp_cupo():
            from .sistemas import sin_sitio_en_banda
            return False, sin_sitio_en_banda(j)
        precio = self.bp_precio_candidato()
        if not self.pagar(precio):
            return False, ""
        bp["candidatos"].remove(c)
        self.bp_invertir(precio)
        j.banda += 1
        if not j.banda_nombre:
            from . import gente
            j.banda_nombre = random.choice(gente.lista("bandas_propias"))
        nuevo = self.banda_alta(c["n"], c.get("g"), nervios=c.get("nervios"), lealtad=c.get("lealtad"))
        if nuevo is not None:
            nuevo["rango"] = RANGOS[0]["id"] if RANGOS else "novato"
        self.bp_al_crecer()
        self.son("pareja", cat="interfaz", vol=0.5)
        return True, tr('{n} entra en {banda} como {rango}. Ya sois {k} además de ti.').format(n=c["n"], banda=j.banda_nombre, rango=rango_txt(nuevo) if nuevo else "", k=j.banda)

    def bp_rechazar_candidato(self, c):
        bp = self.bp()
        if c in bp["candidatos"]:
            bp["candidatos"].remove(c)
        return tr('Le dices a {n} que no. Se va sin hacer ruido.').format(n=c["n"])

    def bp_al_crecer(self):
        bp, j = self.bp(), self.j
        if not bp.get("desde"):
            bp["desde"] = self.dia
        bp["maximo"] = max(int(bp.get("maximo", 0)), j.banda)

    # ------------------------------------------------------------------ la sede y la caja
    def bp_sede_motivo(self, s):
        j = self.j
        if s is None:
            return tr("Ya tenéis la sede más grande que hay.")
        if not j.territorios:
            return tr("Para tener sede necesitas una banda, y para tener banda, un territorio.")
        if len(j.territorios) < s["barrios_min"]:
            return tr('Para {sede} hacen falta {n} barrios, y tenéis {k}.').format(sede=s["nombre"], n=s["barrios_min"], k=len(j.territorios))
        if float(j.reputacion or 0) < s["fama_min"]:
            return tr('Para {sede} hace falta más fama en la calle.').format(sede=s["nombre"])
        return ""

    def bp_precio_sede(self, s):
        """Lo que cuesta pasar a esa sede: su precio, menos lo que te dan por la que dejas (la mitad de lo que costó)."""
        actual = sede(self.j)
        nueva = self.sis.sedes.precio(s)                         # en el mapa, cada sede es una más: lo suyo (sedes_banda.py)
        return nueva if nueva is not None else max(0, int(s["precio"]) - (int(actual["precio"]) // 2 if actual else 0))

    def bp_comprar_sede(self, s):
        motivo = self.bp_sede_motivo(s)
        if motivo:
            self.app.son("error")
            return False, motivo
        precio = self.bp_precio_sede(s)
        if not self.pagar(precio):
            return False, ""
        donde = self.sis.sedes.al_comprar(s)                     # en el mapa, una más en uno de tus barrios (sedes_banda.py, 1.8.5)
        self.bp_invertir(precio)
        self.son("banda_sede", cat="interfaz")
        return True, AJ.frase("frases_sede", sede=s["nombre"]) + " " + tr('Ahora podéis ser {cupo}.').format(cupo=self.bp_cupo()) + (" " + donde if donde else "")

    def bp_mantenimiento(self):
        todas = self.sis.sedes.mantenimiento()                   # todas las sedes del mapa (sedes_banda.py)
        if todas is not None:
            return todas
        s = sede(self.j)
        return int(s["mantenimiento"]) if s else 0

    def bp_sacar_caja(self, n=None):
        bp = self.bp()
        n = bp["caja"] if n is None else max(0, min(int(n), bp["caja"]))
        if not n:
            self.app.son("error")
            return tr("La caja de la banda está vacía.")
        bp["caja"] -= n
        self.j.dinero += n
        self.son("banda_caja", cat="interfaz")
        return tr('Sacas {n} euros de la caja. Quedan {k}.').format(n=n, k=bp["caja"])

    def bp_meter_caja(self, n):
        n = max(0, min(int(n), self.j.dinero))
        if not n:
            self.app.son("error")
            return tr("No llevas dinero encima para meter en la caja.")
        self.j.dinero -= n
        self.bp()["caja"] += n
        self.son("banda_caja", cat="interfaz")
        return tr('Metes {n} euros en la caja. Ahora hay {k}: de ahí sale primero la paga de los tuyos.').format(n=n, k=self.bp()["caja"])

    # ------------------------------------------------------------------ cada medianoche
    def dia_banda_propia(self):
        if not self.bp_activa():
            return
        j = self.j
        avisos = []
        self._bp_calma(avisos)
        self.dia_detenidos()                                     # los tuyos detenidos: el traslado y los que salen (detenidos.py, 1.8.3)
        if j.banda:
            self.bp_al_crecer()
            self._bp_tareas_del_dia(avisos)
            self._bp_mando(avisos)
            self._bp_policia(avisos)
        if j.territorios:
            self._bp_candidatos(avisos)
            m = self.bp_mantenimiento()
            if m:
                bp = self.bp()
                de_caja = min(bp["caja"], m)
                bp["caja"] -= de_caja
                j.dinero = max(0, j.dinero - (m - de_caja))
        for t in avisos:
            if t:
                self.decir(t)

    # ------------------------------------------------------------------ disolver la banda
    def bp_disolver_motivo(self):
        j = self.j
        if not self.bp_activa():
            return tr("En un servidor la banda la lleva el servidor: se disuelve en el menú de la banda en línea.")
        if not j.banda and not j.territorios and not sede(j):
            return tr("No tienes banda que disolver.")
        if self.mision or getattr(self, "guerra", None) or getattr(self, "golpe", None):
            return tr("Termina antes lo que tienes entre manos.")
        ch = getattr(self, "chofer", None)
        if ch and not ch.get("pareja"):
            return tr("Uno de los tuyos te está haciendo de chófer: espera a bajarte.")
        return ""

    def bp_devolucion(self):
        return int(self.bp()["invertido"] * AJ("devolucion_pct") / 100.0)

    def bp_disolver(self, voluntaria=True):
        """Se acaba la banda: despedidas, barrios devueltos, la caja para ti, una parte de lo invertido y unos días hasta que
        las bandas te olviden. Devuelve el texto que se dice."""
        j, bp = self.j, self.bp()
        nombre = j.banda_nombre or tr("tu banda")
        from .sistemas import alias_de
        alias = alias_de(j)
        partes = []
        # los tuyos se despiden
        fichas = sorted(self.banda_fichas(), key=lambda f: (-rango_de(f)["nivel"], -int(f.get("lealtad", 0))))
        dichas = 0
        rencor = 0
        for f in fichas:
            l = int(f.get("lealtad", 50))
            clave = "frases_despedida_leal" if l >= 60 else "frases_despedida_normal" if l >= 35 else "frases_despedida_rencor"
            rencor += clave == "frases_despedida_rencor"
            if dichas < AJ.entero("despedidas_dichas"):
                partes.append(AJ.frase(clave, n=f["n"], rango=rango_txt(f), alias=alias, banda=nombre))
                dichas += 1
        if len(fichas) > dichas:
            partes.append(tr('Y así, uno a uno, los otros {k} se despiden y se van.').format(k=len(fichas) - dichas))
        for e in [e for e in self.personas if e.tipo == "aliado" and getattr(e, "de_banda", False)]:
            self.personas.remove(e)
        # los barrios vuelven a quien los tenía
        devueltos = []
        for bid in list(j.territorios):
            m, b = self.rec_buscar(bid) if hasattr(self, "rec_buscar") else (None, None)
            banda = ""
            if b is not None:
                st = (j.reconquista.get("barrios") or {}).get(bid) if isinstance(j.reconquista, dict) else None
                banda = (st or {}).get("de") or b.get("banda") or ""
            j.territorios.remove(bid)
            if banda:
                j.barrios_banda[bid] = banda
                self.cambiar_rep_banda(banda, AJ("rep_devolver"), hablar=False)
                devueltos.append(AJ.frase("frases_barrio_devuelto", barrio=_barrio_nombre(self, bid), banda=banda))
            else:
                j.barrios_banda.pop(bid, None)
                devueltos.append(AJ.frase("frases_barrio_libre", barrio=_barrio_nombre(self, bid)))
        if devueltos:
            partes.append(" ".join(devueltos[:6]) + (tr(' Y {k} barrios más.').format(k=len(devueltos) - 6) if len(devueltos) > 6 else ""))
        # lo pendiente con los barrios se acaba
        j.amenaza = j.oferta_pacto = j.redada = None
        j.tributos = {}
        if isinstance(j.reconquista, dict) and j.reconquista.get("v"):
            j.reconquista["asalto"] = None
            j.reconquista["barrios"] = {}
            j.reconquista["fase"] = ""
            j.reconquista["informantes"] = 0
        # el dinero
        caja = bp["caja"]
        devolucion = self.bp_devolucion()
        if caja:
            j.dinero += caja
            partes.append(tr('Te quedas con lo que había en la caja: {n} euros.').format(n=caja))
        if devolucion:
            j.dinero += devolucion
            self.hon_negro(devolucion)
            partes.append(tr('Del local, las cosas y lo que metiste en la banda recuperas {n} euros.').format(n=devolucion))
        # la banda deja de existir
        bp["historial"].append({"nombre": nombre, "desde": int(bp.get("desde") or 0), "hasta": self.dia, "maximo": int(bp.get("maximo") or j.banda)})
        del bp["historial"][:-10]
        j.banda = 0
        j.banda_gente = []
        j.banda_nombre = ""
        j.banda_paga = "normal"
        bp.update(sede="", caja=0, invertido=0, candidatos=[], desde=0, maximo=0)
        bp["refundar"] = self.dia + AJ.entero("refundar_dias") if voluntaria else 0      # si te has quedado sin barrios, puedes rehacerla en cuanto tengas otro
        enemigas = [b for b, x in j.rep_bandas.items() if x < 0]
        if enemigas and AJ.entero("calma_dias"):
            bp["calma"] = {"hasta": self.dia + AJ.entero("calma_dias")}
            partes.append(tr('Las bandas con las que te llevabas mal ({lista}) tardarán unos {d} días en olvidarte: cuidado mientras tanto.').format(
                lista=", ".join(enemigas[:4]), d=AJ.entero("calma_dias")))
        else:
            bp["calma"] = None
        if rencor:
            self.cambiar_reputacion(-min(5, rencor))
        j.stats["bandas_disueltas"] = j.stats.get("bandas_disueltas", 0) + 1
        self.son("banda_disuelta", cat="interfaz")
        partes.append(AJ.frase("frases_disuelta", banda=nombre))
        return " ".join(partes)

    def bp_puede_fundar(self):
        """Motivo por el que aún no puedes volver a reclutar tras disolver una banda, o vacío."""
        bp = self.bp()
        if int(bp.get("refundar") or 0) > self.dia and not self.j.banda:
            return tr("Aún se habla en la calle de la banda que disolviste. Espera unos días antes de volver a reclutar.")
        return ""

    def _bp_calma(self, avisos):
        """Tras disolverla: las bandas que iban a por ti se van enfriando, y alguna aún te busca. Al final, independiente."""
        bp, j = self.bp(), self.j
        c = bp.get("calma")
        if not isinstance(c, dict):
            return
        for b, x in list(j.rep_bandas.items()):
            if x < 0:
                j.rep_bandas[b] = min(0.0, x + AJ("enfria_dia"))
        if self.dia >= int(c.get("hasta", 0)):
            bp["calma"] = None
            for b, x in list(j.rep_bandas.items()):
                if x < AJ("fin_rep"):
                    j.rep_bandas[b] = float(AJ("fin_rep"))
            self.son("banda_calma", cat="interfaz")
            avisos.append(AJ.frase("frases_calma_fin"))
            return
        peores = [b for b, x in j.rep_bandas.items() if x <= -30]
        if peores and random.random() * 100 < AJ("represalia_prob"):
            banda = random.choice(peores)
            n = random.randint(*sorted((AJ.entero("represalia_min"), AJ.entero("represalia_max"))))
            j.represalias.append({"cuando": self.dia * 1440.0 + random.uniform(10 * 60, 20 * 60), "lugar": banda, "n": n})
            avisos.append(AJ.frase("frases_represalia_calma", banda=banda))

    def bp_calma_txt(self):
        c = self.bp().get("calma")
        if not isinstance(c, dict):
            return ""
        d = max(0, int(c.get("hasta", 0)) - self.dia)
        return tr('Tras disolver tu banda, las bandas aún se acuerdan de ti: unos {d} días más.').format(d=d)
