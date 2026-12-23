"""Los encargos entre jugadores en un servidor (1.8.9; los arbitra servidor/encargos.py, sobre la lonja de la 1.8.3).

En la lonja se piden objetos; aquí, algo que hacer. Quien encarga elige qué de una lista y cuánto paga, y el servidor guarda la
paga en depósito. Otro jugador lo acepta, lo hace y lo dice; quien paga lo confirma y cobra, o dice que no está hecho. Todo
tiene su plazo, que se oye al aceptarlo, y lo que pasa si quien paga no contesta también. Si nadie lo acepta, si no se hace a
tiempo o si se retira antes de que lo acepten, el depósito vuelve entero. Los «contratos» de la comunidad (1.8.6) son estos
mismos encargos, para un jugador concreto.

Se abre desde la lonja (En línea, La calle, o Servicios en el móvil). Opción encargos_avisos: oír todos los que se dejan, solo lo
de los tuyos, o nada. Con un servidor anterior se dice que no los tiene.

El dinero lo lleva el servidor: cada pago viene con su número, que se guarda en el personaje (j.encargos_red.cobrados). Al cobrar
se manda el personaje guardado, y así el servidor sabe que ya está; si se corta por medio y lo vuelve a mandar, no se cobra otra
vez. Subsistema p.sis.encargos_red. Los números y las frases, en servidor_social.json (encargos_servidor y encargos_tipos).
"""
from .ajustes import Ajustes, quien_es
from .formato import euros
from .i18n import tr, tr_servidor
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("encargos_servidor", {"por_jugador": 3, "aceptados_max": 2, "paga_min": 100, "paga_max": 50000, "caduca_horas": 48, "hacer_horas": 24, "respuesta_horas": 72, "minutos_minimos": 3, "rechazos_max": 2, "segundos_entre": 10, "lista_max": 40}, {
    "frases_puesto": [tr("Dejas el encargo: {que}, por {n}. El servidor guarda la paga en depósito. Si nadie lo acepta en {plazo}, te la devuelve entera.")],
    "frases_nuevo": [tr("{de} deja un encargo entre jugadores: {que}, por {n}.")],
    "frases_para_ti": [tr("{de} te ofrece un encargo: {que}, por {n}. Está en la lonja, en Encargos con depósito.")],
    "frases_aceptas": [tr("Aceptas el encargo de {de}: {que}, por {n}. Tienes {plazo} para hacerlo. Al acabar, dilo en Encargos con depósito. {sin}")],
    "frases_aceptado": [tr("{quien} acepta tu encargo: {que}. Tiene {plazo} para hacerlo. Cuando diga que está hecho, confírmalo tú. {sin}")],
    "frases_dejas": [tr("Dejas el encargo de {de}. Queda libre para otro.")],
    "frases_dejado": [tr("{quien} deja tu encargo: {que}. Vuelve a estar libre, y tu depósito sigue guardado.")],
    "frases_dices_hecho": [tr("Le dices a {de} que está hecho. Tiene {plazo} para confirmarlo. {sin}")],
    "frases_hecho": [tr("{quien} dice que ha hecho tu encargo: {que}, por {n}. Confírmalo o recházalo antes de {plazo}. {sin}")],
    "frases_pagas": [tr("Confirmas el encargo de {quien}. El servidor le paga los {n} del depósito.")],
    "frases_rechazas": [tr("Le dices a {quien} que todavía no está hecho. Tiene {plazo} para acabarlo. Si lo vuelves a rechazar, se cierra y te devuelven el depósito.")],
    "frases_rechazado": [tr("{de} dice que su encargo todavía no está hecho: {que}. Tienes {plazo} para acabarlo y volver a decirlo.")],
    "frases_cerrado": [tr("Se cierra sin cobrar el encargo de {de}: {que}. El depósito ha vuelto a quien lo encargó.")],
    "frases_vencido": [tr("Se te ha pasado el plazo del encargo de {de}: {que}. El depósito vuelve a quien lo encargó.")],
    "frases_caducado": [tr("Nadie ha aceptado tu encargo a tiempo: {que}. Te devuelven los {n}.")],
    "frases_pendiente": [tr("Tienes pendiente el encargo de {de}: {que}, por {n}. Te quedan {plazo}.")],
    "frases_sin_paga": [tr("Si quien paga no contesta en su plazo, se paga.")],
    "frases_sin_devuelve": [tr("Si quien paga no contesta en su plazo, el depósito vuelve a quien lo encargó.")],
    "frases_sin_mitad": [tr("Si quien paga no contesta en su plazo, va la mitad para cada uno.")],
}, cero=("minutos_minimos", "segundos_entre"))
NUMEROS = tuple(AJ._n)                      # los que arbitra el servidor: los mismos que AJ_ENCARGOS en servidor/encargos.py
TIPOS_SERIE = [{"id": "paquete", "nombre": tr("llevar un paquete")}, {"id": "vigilar", "nombre": tr("vigilar un local")}, {"id": "conducir", "nombre": tr("conducir en un golpe")},
               {"id": "entrega", "nombre": tr("cubrir una entrega")}, {"id": "guardaespaldas", "nombre": tr("hacer de guardaespaldas")}]
TIPOS = []
MENSAJES = ("encargo", "encargos", "encargos_avisos", "pago")      # los de «social» que lleva este módulo
SABE = "encargos_jugadores"
MAX_COBRADOS = 60
# Con «solo los tuyos» no se dice el encargo que deja otro para cualquiera. Lo que cambia un encargo tuyo o su dinero se dice siempre
# que no se haya elegido «nada»; y lo que haces tú, siempre: es la respuesta a lo que acabas de pulsar.
LO_HACES_TU = ("puesto", "aceptas", "dejas", "dices_hecho", "pagas", "rechazas")


def configurar(datos):
    v = datos.get("encargos_tipos")
    lista = [dict(x) for x in v if isinstance(x, dict) and x.get("id") and str(x.get("nombre", "")).strip()] if isinstance(v, list) else []
    TIPOS[:] = lista or [dict(x) for x in TIPOS_SERIE]


def para_servidor():
    """Lo que va con el mundo en «social»: los números y los tipos. No entra en la huella."""
    return {"encargos": {k: AJ(k) for k in NUMEROS}, "tipos_encargo": [[str(x["id"]), str(x["nombre"])] for x in TIPOS]}


def opciones(si_no, lista_p, D):
    return [lista_p("encargos_avisos", tr("En un servidor, avisos de los encargos entre jugadores"),
                    {"todos": tr("todos"), "mios": tr("solo los tuyos"), "nunca": tr("ninguno")},
                    tr("En un servidor de la versión 1.8.9 o posterior, los jugadores se encargan cosas unos a otros, con la paga en depósito. "
                       "Con todos, se oye también cada encargo nuevo que deja alguien. Con solo los tuyos, que es como viene, se oye lo que te ofrecen a ti, "
                       "y cuando alguien acepta, hace o deja un encargo tuyo. Con ninguno, no se oye nada de eso, aunque está todo en la lonja, en Encargos con depósito, "
                       "y lo que te pagan se dice siempre. Ojo: si no contestas a un encargo hecho en su plazo, se resuelve sin ti."))]


def plazo_txt(segundos):
    s = max(0, int(segundos))
    if s < 3600:
        m = max(1, s // 60)
        return tr("un minuto") if m == 1 else tr("{n} minutos").format(n=m)
    h = (s + 1800) // 3600
    if h == 1:
        return tr("una hora")
    return tr("{n} horas").format(n=h) if h < 72 else tr("{n} días").format(n=(h + 12) // 24)


@registrar
class EncargosRed(Subsistema):
    nombre = "encargos_red"

    def __init__(self, p):
        super().__init__(p)
        self.lista = None                   # la última lista que ha mandado el servidor, o None si aún no ha llegado
        self.info = {}

    def activo(self):
        return self.p.social_activo() and self.p.sv_sabe(SABE)

    # ------------------------------------------------------------------ lo que manda el servidor
    def recibir(self, que, m):
        if que == "pago":
            self._pago(m)
        elif que == "encargos":
            self.lista = [e for e in m.get("lista") or [] if isinstance(e, dict)]
            self.info = {k: m.get(k) for k in ("si", "tipos", "aj", "sin")}
            pila = self.p.app.pila
            if pila and getattr(pila[-1], "es_encargos", False):
                pila[-1].refrescar(False)
        elif que == "encargo" and isinstance(m.get("e"), dict):
            self._decir_fase(str(m.get("fase", "")), m["e"])
        elif que == "encargos_avisos":
            for x in m.get("lista") or []:
                if isinstance(x, dict) and isinstance(x.get("e"), dict):
                    self._decir_fase(str(x.get("fase", "")), x["e"])

    def fase_txt(self, fase, e):
        """La frase de lo que ha pasado con un encargo. Vacía si es algo que este juego no conoce."""
        if "frases_" + fase not in AJ.l:
            return ""
        sin = str(e.get("sin", ""))
        return " ".join(quien_es(AJ.frase("frases_" + fase, que=tr_servidor(str(e.get("que", ""))), de=e.get("de", ""), quien=e.get("quien", ""), n=euros(e.get("n", 0)),
                                          plazo=plazo_txt(e.get("queda_seg", 0)), sin=AJ.frase("frases_sin_" + sin) if "frases_sin_" + sin in AJ.l else "")).split())

    def _decir_fase(self, fase, e):
        modo = self.p.cfg["encargos_avisos"]
        texto = self.fase_txt(fase, e)
        if not texto or (fase not in LO_HACES_TU and (modo == "nunca" or (modo == "mios" and fase == "nuevo"))):
            return
        self.p.son("social_nota" if fase == "nuevo" else "social_trato", cat="interfaz", vol=0.6)
        self.p.decir(texto)
        if fase == "puesto":
            self.p.sv_guardar()              # el depósito ya no está en tu bolsillo: que el personaje guardado lo sepa

    def _pago(self, m):
        """Dinero de otro jugador o un depósito que vuelve, con su número: se cobra una vez y se le dice al servidor guardando."""
        p, ident, n = self.p, m.get("id"), max(0, int(m.get("n", 0) or 0))
        cobrados = p.j.encargos_red.cobrados
        if not isinstance(ident, str) or not ident:
            return
        if ident not in cobrados:
            p.j.encargos_red.cobrados = (cobrados + [ident])[-MAX_COBRADOS:]
            p.cobro_red(n, m)
        p.sv_guardar()


# ------------------------------------------------------------------ los menús
def _rep(r, bien, mal, texto):
    a, b = int((r or {}).get(bien, 0) or 0), int((r or {}).get(mal, 0) or 0)
    return " " + texto.format(a=a, b=a + b) if a + b else ""


def linea(e):
    """Un encargo en una línea: qué, cuánto, con quién y cómo está."""
    datos = {"que": tr_servidor(str(e.get("que", ""))), "n": euros(e.get("n", 0)), "de": e.get("de", ""), "quien": e.get("quien", ""), "para": e.get("para", ""), "plazo": plazo_txt(e.get("queda_seg", 0))}
    estado = e.get("estado")
    if e.get("mio"):
        if estado == "hecho":
            t = tr("Tuyo, espera tu respuesta: {que}, por {n}. {quien} dice que está hecho. Quedan {plazo}")
        elif estado == "aceptado":
            t = tr("Tuyo, en marcha: {que}, por {n}. Lo hace {quien}. Quedan {plazo}")
        elif e.get("para"):
            t = tr("Tuyo, para {para}: {que}, por {n}. No lo ha aceptado todavía. Quedan {plazo}")
        else:
            t = tr("Tuyo, sin aceptar: {que}, por {n}. Quedan {plazo}")
    elif e.get("lo_hago"):
        t = (tr("Lo haces tú, ya hecho: {que}, por {n}. Falta que {de} lo confirme. Quedan {plazo}") if estado == "hecho"
             else tr("Lo haces tú: {que}, para {de}, por {n}. Quedan {plazo}"))
    elif e.get("para_mi"):
        t = tr("Te lo ofrece {de}: {que}, por {n}. Quedan {plazo}")
    else:
        t = tr("{de}: {que}, por {n}. Quedan {plazo}")
    return t.format(**datos)


def detalle(e):
    """Lo que se dice al abrir uno: dónde se dejó, qué pasa si quien paga no contesta y cómo cumple el otro."""
    t = linea(e) + "."
    if e.get("donde"):
        t += " " + tr("Lo dejó en {donde}.").format(donde=tr_servidor(str(e["donde"])))
    t += " " + AJ.frase("frases_sin_" + (e.get("sin") if e.get("sin") in ("paga", "devuelve", "mitad") else "paga"))
    if not e.get("mio"):
        t += _rep(e.get("rep_de"), "pagados", "negados", tr("Ha pagado {a} de {b} encargos."))
    elif e.get("quien"):
        t += _rep(e.get("rep_quien"), "cumplidos", "fallados", tr("Ha cumplido {a} de {b} encargos."))
    return t


def _mandar(p, e, accion):
    return lambda: p.so_enviar("encargo", accion=accion, id=e.get("id"))


def _seguro(p, titulo, texto_si, ayuda, hacer):
    """Antes de lo que no tiene vuelta atrás."""
    app = p.app

    def si():
        app.cerrar(m)
        hacer()
    m = Menu(app, titulo, [Opcion(tr("No, dejarlo como está"), lambda: app.cerrar(m)), Opcion(texto_si, si, callado=True, ayuda=ayuda)])
    app.abrir(m)


def uno(p, e):
    app = p.app

    def y_cerrar(f):
        def g():
            app.cerrar(m)
            f()
        return g
    ops, estado = [], e.get("estado")
    if e.get("mio"):
        if estado in ("aceptado", "hecho"):
            ops.append(Opcion(tr("Está hecho: pagar los {n}").format(n=euros(e.get("n", 0))), y_cerrar(lambda: _seguro(
                p, tr("¿Pagar el encargo a {quien}?").format(quien=e.get("quien", "")), tr("Sí, está hecho, que cobre"), tr("El depósito pasa a quien lo ha hecho. No se puede deshacer."),
                _mandar(p, e, "paga"))), callado=True, ayuda=tr("El servidor le paga con el depósito. No sale nada más de tu bolsillo.")))
        if estado == "hecho":
            ops.append(Opcion(tr("No está hecho"), y_cerrar(_mandar(p, e, "rechaza")), callado=True,
                              ayuda=tr("Es la última vez: se cierra, te devuelven el depósito y cuenta como un encargo que no has pagado, que los demás ven.") if e.get("ultimo_no") else
                              tr("Vuelve a la calle con plazo nuevo para acabarlo. Si lo rechazas otra vez, se cierra y te devuelven el depósito.")))
        if estado == "abierto":
            ops.append(Opcion(tr("Retirarlo y recuperar el depósito"), y_cerrar(_mandar(p, e, "retira")), callado=True, ayuda=tr("Nadie lo ha aceptado: te lo devuelven entero.")))
    elif e.get("lo_hago"):
        if estado == "aceptado":
            falta = int(e.get("falta_seg", 0) or 0)
            ops.append(Opcion(tr("Decir que está hecho"), y_cerrar(_mandar(p, e, "termina")), callado=True,
                              ayuda=(tr("Todavía no: hace falta esperar {t}.").format(t=plazo_txt(falta)) + " " if falta else "") + tr("Se lo dice a quien paga, que lo confirma o dice que no.")))
            ops.append(Opcion(tr("Dejarlo"), y_cerrar(lambda: _seguro(p, tr("¿Dejar el encargo?"), tr("Sí, dejarlo"), tr("Queda libre para otro, y cuenta como un encargo que no has cumplido, que los demás ven."),
                                                                     _mandar(p, e, "deja"))), callado=True, ayuda=tr("Queda libre para otro jugador.")))
    elif estado == "abierto":
        ops.append(Opcion(tr("Aceptarlo"), y_cerrar(_mandar(p, e, "acepta")), callado=True,
                          ayuda=tr("Tendrás {t} para hacerlo, y los {n} ya están en depósito.").format(t=plazo_txt(_aj(p, "hacer_horas") * 3600), n=euros(e.get("n", 0)))))
    ops.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
    m = Menu(app, detalle(e), ops)
    app.abrir(m)


def _aj(p, clave):
    v = (p.sis.encargos_red.info.get("aj") or {}).get(clave)
    return int(v) if isinstance(v, (int, float)) else AJ.entero(clave)


def nuevo(p):
    """Qué, para quién y cuánto."""
    app = p.app
    tipos = [x for x in p.sis.encargos_red.info.get("tipos") or [] if isinstance(x, (list, tuple)) and len(x) == 2]

    def cuanto(tipo, para):
        from .menus_enlinea import _numero
        a, b = _aj(p, "paga_min"), _aj(p, "paga_max")

        def hecho(n):
            if n < a:
                app.son("error")
                return app.decir(tr("Se paga de {a} a {b}.").format(a=euros(a), b=euros(b)), True)
            p.so_enviar("encargo_crear", tipo=tipo[0], n=n, para=para or "")
            p.so_enviar("encargos")
        _numero(app, tr("Cuánto pagas, de {a} a {b}. Llevas {d}").format(a=euros(a), b=euros(b), d=euros(p.j.dinero)), hecho, b)

    def para_quien(tipo):
        def f():
            app.cerrar(m)
            gente = sorted({r.nombre for r in p.remotos.values() if r.nombre and not r.ia})

            def elegir(n):
                def g():
                    app.cerrar(mq)
                    cuanto(tipo, n)
                return g
            mq = Menu(app, tr("¿Para quién?"), [Opcion(tr("Para cualquiera"), elegir(""), ayuda=tr("Lo puede aceptar cualquier jugador, también quien entre más tarde."))] + [
                Opcion(n, elegir(n), ayuda=tr("Solo se lo ofreces a este jugador, y nadie más lo ve.")) for n in gente] + [Opcion(tr("Cancelar"), lambda: app.cerrar(mq))])
            app.abrir(mq)
        return f
    m = Menu(app, tr("¿Qué encargas?"), [Opcion(tr_servidor(str(t[1])).capitalize(), para_quien(t), ayuda=tr("Quien lo acepte verá también dónde estás ahora. Los detalles, por el chat.")) for t in tipos]
             + [Opcion(tr("Cancelar"), lambda: app.cerrar(m))])
    app.abrir(m)


def menu(p):
    app, s = p.app, p.sis.encargos_red
    if not s.activo():
        app.son("error")
        app.decir(tr("Este servidor no tiene encargos entre jugadores: hace falta que lleve la versión 1.8.9 o una posterior. La lonja y lo demás funcionan igual."), True)
        return
    p.so_enviar("encargos")

    def ops():
        if s.lista is None:
            return [Opcion(tr("Esperando al servidor..."), ayuda=tr("La lista sale aquí en cuanto conteste el servidor.")), Opcion(tr("Volver"), lambda: app.cerrar(m))]
        out = []
        if s.info.get("si"):
            out.append(Opcion(tr("Dejar un encargo"), lambda: nuevo(p),
                              ayuda=tr("Eliges qué hay que hacer, para quién y cuánto pagas. El servidor te cobra la paga al momento y la guarda: si nadie lo acepta, si no se hace a tiempo o si lo retiras antes, te la devuelve entera.")))
        else:
            out.append(Opcion(tr("En este servidor ya no se dejan encargos nuevos"), ayuda=tr("Lo ha quitado quien lo lleva. Los que ya hay se acaban con sus plazos.")))
        for e in s.lista:
            out.append(Opcion(lambda e=e: linea(e), lambda e=e: uno(p, e), ayuda=detalle(e)))
        if not s.lista:
            out.append(Opcion(tr("No hay ningún encargo"), ayuda=tr("Cuando alguien deje uno, aparecerá aquí.")))
        out.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        return out
    m = Menu(app, tr("Encargos con depósito entre jugadores"), ops, intro=tr("F1 explica cada opción"))
    m.es_encargos = True
    app.abrir(m)


def opcion(p):
    """La entrada desde la lonja y desde La calle."""
    return Opcion(tr("Encargos con depósito: que alguien haga algo, o hacerlo tú"), lambda: menu(p), callado=True,
                  ayuda=tr("Llevar un paquete, vigilar un local, conducir en un golpe... Quien encarga deja la paga en el servidor; quien lo acepta lo hace, y quien paga lo confirma para que cobre."))
