"""Las casas por encargo, llave en mano (issue 203): en una inmobiliaria o una oficina de urbanismo se elige una parcela
(una que esté libre, o una tuya sin nada construido) y una de las casas por encargo de los datos; se paga todo de una vez
(la parcela si no es tuya, el permiso de obra, la obra y lo que cobra la constructora por llevar los papeles) y a los días
te dan las llaves. Es el modo constructor sin dibujar el plano, sin ir a por el permiso y sin comprar material: para quien
quiere una casa de campo donde descansar y no una obra.

La casa que sale es como las demás del modo constructor (constructor.py): tuya, con su dormitorio para dormir y guardar la
partida, su cocina y su despensa, su garaje, su calidad y su permiso, en el mapa y en el GPS. Mientras se construye, la
constructora te avisa de cómo va.

Opción «Casas por encargo, llave en mano» (Opciones, Modo constructor), sí o no; sin el modo constructor no sale. Las casas
por encargo están en constructor.json (casas_encargo): el plano hecho que levantan, quién construye, lo que cobran por la
gestión y en qué zonas se ofrecen. Se añaden y se cambian con el editor de mods, en cualquier localidad.
Subsistema p.sis.casa_encargo; lo suyo se guarda en el proyecto de la parcela (j.constructor).
"""
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar
from . import constructor as C

AJ = Ajustes("ajuste_casas_encargo", {"aviso_cada": 2}, {
    "frases_encargo": [tr("Firmas el encargo de {casa} en {parcela}. La constructora se ocupa de todo, papeles incluidos: en unos {dias} días tendrás las llaves.")],
    "frases_avance": [tr("Te llama la constructora: tu casa de {parcela} va por el {pct} por ciento. Ahora están con {fase}.")],
})

ENCARGOS = []          # las casas por encargo de los datos


def configurar(d):
    ENCARGOS[:] = [x for x in d.get("casas_encargo", []) if isinstance(x, dict) and x.get("id") and x.get("plano")]


def _cfg(p, k, serie):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


def activo(p):
    return _cfg(p, "casas_encargo", True) is not False and C.activo(p)


def encargo(kid):
    return next((x for x in ENCARGOS if x.get("id") == kid), None)


def _plano(k):
    return next((x for x in C.PLANOS if x.get("id") == k.get("plano")), None)


def _num(v, serie=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return serie


def libre_para_encargo(p, par):
    """¿Se puede encargar una casa en esta parcela? Si está libre, o es tuya (comprada) y no tiene nada construido ni en obras."""
    pr = C.proyecto(p, par["id"])
    if pr is None:
        return C.disponible(p, par)
    return pr.get("modo") != "alquiler" and not pr.get("obra") and not pr.get("hecho")


def casas_para(p, par):
    """Las casas por encargo que caben en la parcela y cumplen sus normas: [(encargo, plano puesto en la parcela)]."""
    out = []
    for k in ENCARGOS:
        zonas = k.get("zonas") or []
        if zonas and par.get("zona") not in zonas:
            continue
        pl = _plano(k)
        if pl is None or C.constructora(k.get("constructora")) is None:
            continue
        plano = C.plano_de_datos(pl, par)
        if plano is None:
            continue
        ed = C.edificio(pl.get("edificio"))
        if ed is None or C.errores_fisicos(plano) or C.errores_normas(plano, ed, par):
            continue
        out.append((k, plano))
    return out


def presupuesto(p, par, k, plano):
    """Lo que cuesta, por partes: {"parcela", "permiso", "obra", "gestion", "total", "dias"}."""
    pl = _plano(k) or {}
    con = C.constructora(k.get("constructora")) or {}
    prueba = {"edificio": pl.get("edificio"), "plano": plano, "hecho": None}
    pr = C.proyecto(p, par["id"])
    parcela = 0 if pr is not None else C.precio_parcela(p, par)
    obra = C.presupuesto(p, prueba, con)
    permiso = C.tasa_licencia(p, prueba)
    gestion = int(round((obra + permiso) * _num(k.get("gestion_pct"), 10) / 100.0))
    dias = C.dias_empresa(p, prueba, con) + C.dias_licencia(p)
    return {"parcela": parcela, "permiso": permiso, "obra": obra, "gestion": gestion, "total": parcela + permiso + obra + gestion, "dias": dias}


def presupuesto_txt(p, par, k, plano):
    c = presupuesto(p, par, k, plano)
    partes = [tr("la parcela, {e}").format(e=euros(c["parcela"]))] if c["parcela"] else []
    partes += [tr("el permiso de obra, {e}").format(e=euros(c["permiso"])), tr("la obra, {e}").format(e=euros(c["obra"])),
               tr("la gestión, {e}").format(e=euros(c["gestion"]))]
    return tr("{casa}: {total} en total ({partes}). Llaves en unos {dias} días.").format(
        casa=C._cap(k.get("nombre", k["id"])), total=euros(c["total"]), partes=", ".join(partes), dias=c["dias"])


def encargar(p, pid, kid):
    """Encarga la casa en la parcela: la compra si no es tuya, pone el plano, el permiso y la obra con la constructora del
    encargo. True si ha ido bien; si no, dice por qué y no cobra nada."""
    par, k = C.parcela(pid), encargo(kid)
    if par is None or k is None or not activo(p):
        return False
    if not libre_para_encargo(p, par):
        p.app.son("error")
        p.decir(tr("En {parcela} ya hay algo construido o en obras, o es de alquiler: ahí no se encarga una casa.").format(parcela=par.get("nombre", pid)), True)
        return False
    plano = next((pl for x, pl in casas_para(p, par) if x is k), None)
    if plano is None:
        p.app.son("error")
        p.decir(tr("{casa} no cabe en {parcela} o no cumple sus normas.").format(casa=C._cap(k.get("nombre", kid)), parcela=par.get("nombre", pid)), True)
        return False
    c = presupuesto(p, par, k, plano)
    if p.j.dinero < c["total"]:
        p.app.son("error")
        p.decir(tr("El encargo cuesta {total} y llevas {dinero} encima: te faltan {falta}. Saca dinero del banco antes.").format(
            total=euros(c["total"]), dinero=euros(p.j.dinero), falta=euros(c["total"] - p.j.dinero)), True)
        return False
    if C.proyecto(p, pid) is None and not C.comprar_parcela(p, pid):
        return False
    pr = C.proyecto(p, pid)
    pl = _plano(k)
    pr["edificio"] = pl.get("edificio")
    pr["plano"] = plano
    if not p.pagar(c["permiso"] + c["gestion"]):
        return False
    pr["licencia"] = "si"
    pr["licencia_firma"] = "normal"
    pr["licencia_dia"] = int(p.dia)
    pr["licencia_plano"] = C.clave_plano(pr)
    if not C.empezar_obra(p, pid, k.get("constructora")):
        return False
    pr["obra"]["dias"] = int(pr["obra"].get("dias", 1)) + C.dias_licencia(p)       # la constructora lleva antes los papeles
    pr["encargo"] = kid
    p.decir(AJ.frase("frases_encargo", casa=k.get("nombre", kid), parcela=par.get("nombre", pid), dias=pr["obra"]["dias"]))
    return True


@registrar
class CasaEncargo(Subsistema):
    nombre = "casa_encargo"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    def _al_dia(self, dia):
        p = self.p
        if not activo(p):
            return
        cada = max(1, AJ.entero("aviso_cada"))
        for pid, pr in C.proyectos(p).items():
            o = pr.get("obra")
            if not pr.get("encargo") or not o or (int(dia) - int(o.get("inicio", dia))) % cada or int(dia) == int(o.get("inicio", dia)):
                continue
            par = C.parcela(pid) or {}
            fase = C.FASES[C.fase_actual(pr)].get("nombre", "") if C.FASES else ""
            p.decir(AJ.frase("frases_avance", parcela=par.get("nombre", pid), pct=C.avance_pct(pr), fase=fase))

    def opciones_oficina(self, p, l, abierta):
        """Lo que sale en el menú de una inmobiliaria o de urbanismo: encargar una casa en una de sus parcelas."""
        if not activo(p):
            return []
        pars = [par for par in C.parcelas_de_oficina(p, l) if libre_para_encargo(p, par) and casas_para(p, par)]
        if not pars:
            return []
        return [Opcion(tr("Encargar una casa llave en mano"), lambda: self.menu(l, pars, abierta), ayuda=tr(
            "Eliges una parcela y una casa hecha, y lo pagas todo de una vez: la parcela, el permiso, la obra y la gestión. La constructora se ocupa "
            "de todo y a los días te dan las llaves de una casa tuya, para dormir, guardar la partida y vivir. Sin dibujar planos ni comprar material."))]

    def menu(self, l, pars, abierta):
        p = self.p
        app = p.app

        def elegir_parcela(par):
            def g():
                def ops():
                    out = []
                    for k, plano in casas_para(p, par):
                        out.append(Opcion(presupuesto_txt(p, par, k, plano), lambda k=k: firmar(sub, par, k), callado=True,
                                          ayuda=(str(k.get("desc", "")) + " " + tr("Intro para firmar el encargo y pagarlo ahora.")).strip()))
                    return out or [Opcion(tr("Aquí no cabe ninguna casa por encargo."), ayuda=tr("Prueba con otra parcela más grande o de otra zona."))]
                sub = Menu(app, tr("Casas para {parcela}").format(parcela=par.get("nombre", "")), ops)
                app.abrir(sub)
            return g

        def firmar(sub, par, k):
            if not abierta():
                app.son("error")
                p.decir(tr("La oficina está cerrada: vuelve en horario de oficina para firmar."), True)
                return
            if encargar(p, par["id"], k["id"]):
                app.cerrar(sub)
                app.cerrar(m)

        def ops():
            out = []
            for par in pars:
                if libre_para_encargo(p, par):
                    tuya = C.proyecto(p, par["id"]) is not None
                    out.append(Opcion(tr("{parcela}, {zona}{tuya}").format(parcela=C._cap(par.get("nombre", "")), zona=par.get("sitio", ""),
                                                                        tuya=tr(": ya es tuya") if tuya else tr(": {e}").format(e=euros(C.precio_parcela(p, par)))),
                                      elegir_parcela(par), ayuda=str(par.get("desc", ""))))
            return out or [Opcion(tr("No queda ninguna parcela libre para encargar."), ayuda=tr("Prueba en la oficina de otra localidad, o vuelve más adelante."))]
        m = Menu(app, tr("Casas por encargo"), ops)
        app.abrir(m)


def opciones(si_no, D):
    """La opción, en la sección del modo constructor (menus_opciones.py)."""
    return [si_no("casas_encargo", tr("Casas por encargo, llave en mano"),
                  tr("Con sí, que es lo de serie, en las inmobiliarias y oficinas de urbanismo puedes encargar una casa hecha en una de sus parcelas, como "
                     "una casa de campo en Tierra Mansa: eliges la parcela y la casa, lo pagas todo de una vez (la parcela, el permiso, la obra y la gestión) "
                     "y la constructora te da las llaves a los días, avisándote de cómo va. Es tuya como cualquier casa: duermes, guardas la partida y tienes "
                     "despensa. Con no, solo se construye a tu manera, con el plano, el permiso y la obra por separado."),
                  depende=D("constructor", cuando=lambda c: c["constructor"] != "no"))]
