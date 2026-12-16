"""Vender una casa tuya (1.8.4, foro: «si me compro otra casa, ¿puedo vender la casa en la que estaba viviendo?»).

Hasta ahora, sin conexión una casa no se podía vender (solo alquilar); en un servidor, sí (menus_enlinea.opciones_propiedad).
Ahora, desde el menú de la puerta de una casa tuya, «Vender la casa» la vende en la inmobiliaria por una parte de lo que
vale (precio_pct, con la opción «Vender tus casas»), más una parte de lo que costaron los muebles, que se quedan.

Se puede vender cualquier casa tuya, también la que usas o en la que vives con tu pareja, siempre que te quede otra donde
vivir: otra casa tuya que no esté alquilada, o la casa de tu pareja si vives allí. Vender es mudarte: lo del armario, la
despensa y los vehículos del garaje se llevan a la casa que elijas (si no caben los vehículos en su garaje, se avisa y no
se vende hasta que saques alguno), y si tu pareja vive contigo en la que vendes, os mudáis los dos a esa. Si la compraste
con hipoteca, lo que quedaba se descuenta de la venta. El laboratorio clandestino, si lo había, se desmonta. La casa vuelve
a estar en venta para cualquiera. Lo construido con el modo constructor se vende desde su menú (constructor.py), y una casa
alquilada hay que recuperarla antes. Solo sin conexión: en un servidor, lo de siempre. Los números y las frases están en
data/datos/vida_cotidiana.json (sección venta_casa).
"""
from .i18n import tr
from .ajustes import Ajustes, quien_es

AJ = Ajustes("venta_casa", {
    "precio_pct": 75, "barata_pct": 55, "cara_pct": 90, "muebles_pct": 40,
}, {
    "frases_vendida": [tr("Firmas en la inmobiliaria y entregas las llaves: {casa} ya no es tuya. Te ingresan {euros} euros.")],
    "frases_hipoteca": [tr("Con la venta se cancela la hipoteca que quedaba: {deuda} euros que se descuentan.")],
    "frases_mudanza": [tr("Tus cosas se van a {otra}: el armario, la despensa y lo que había en el garaje.")],
    "frases_mudanza_pareja": [tr("{n} y tú os mudáis a {otra}.")],
}, cero=("muebles_pct",))

GRADOS = ("normal", "barata", "cara", "no")


def modo(p):
    try:
        v = p.cfg["venta_casas"]
    except (KeyError, TypeError):
        v = "normal"
    return v if v in GRADOS else "normal"


def _pct(p):
    return {"barata": AJ("barata_pct"), "cara": AJ("cara_pct")}.get(modo(p), AJ("precio_pct"))


def se_vende(p, l):
    """¿Sale la opción de vender en el menú de esta casa?"""
    if getattr(p, "en_servidor", False) or modo(p) == "no" or l is None or l.tipo != "casa" or l.id not in p.j.propiedades:
        return False
    if int(l.get("precio", 0) or 0) <= 0:
        return False
    from . import constructor
    return constructor.pid_de(l.id) is None                     # lo construido se vende desde el constructor


def hipoteca(p, l):
    """La hipoteca de esa casa que queda por pagar: (crédito, euros), o (None, 0)."""
    for c in getattr(p.j, "creditos", None) or []:
        if isinstance(c, dict) and c.get("tipo") == "hipoteca" and c.get("lugar") == l.id:
            return c, int(int(c.get("cuota", 0)) * int(c.get("quedan", 0)) * 0.95 + int(c.get("atraso", 0) or 0))      # como al liquidarla en el banco (honrado.py)
    return None, 0


def precio(p, l):
    """Lo que te dan por la casa, con los muebles (antes de descontar la hipoteca)."""
    from . import sistemas
    valores = {mu[0]: int(mu[3] or 0) for mu in sistemas.MUEBLES}
    muebles = sum(valores.get(m, 0) for m in sistemas.muebles_de(p.j, l))
    return int(int(l.get("precio", 0) or 0) * _pct(p) / 100.0) + int(muebles * AJ("muebles_pct") / 100.0)


def otras_casas(p, l):
    """Las casas tuyas adonde puedes mudarte al venderla: no alquiladas, primero las de esta localidad."""
    from . import epocas
    casas = [c for c in (p.lug(i) for i in p.j.propiedades) if c is not None and c.id != l.id and c.tipo == "casa" and not p.alquilada(c.id)]
    presente = [c for c in casas if epocas.del_presente(p, c)] if p.j.convive and p.j.convive_casa == l.id else casas
    return sorted(presente, key=lambda c: (c.mapa != l.mapa, c.nombre))


def _vives_con_pareja_fuera(p):
    from .mudanza import es_suya
    return bool(p.j.convive) and es_suya(p.j.convive_casa)


def motivo(p, l, otra=None, con_garaje=True):
    """Por qué no se puede vender ahora (con la casa adonde te mudas, si ya la has elegido). Cadena vacía si se puede.
    Sin `con_garaje`, no mira si los vehículos caben en la otra casa (eso depende de cuál elijas)."""
    if p.alquilada(l.id):
        return tr("Está alquilada: recupérala antes.")
    if p.mision:
        return tr("Durante una misión no se firman ventas.")
    casas = otras_casas(p, l)
    if not casas and not _vives_con_pareja_fuera(p) and not p.truco_ultima_casa():
        return tr("Es la única casa que te queda para vivir. Compra otra antes, o vive en casa de tu pareja, y luego podrás venderla.")
    if p.j.convive and p.j.convive_casa == l.id and not casas:
        return tr("Vives aquí con tu pareja y no tienes otra casa adonde mudaros. Compra otra antes.")
    garaje = p.j.garajes.get(l.id) or []
    if garaje and con_garaje:
        destino = otra if otra is not None else (casas[0] if casas else None)
        libres = (int(destino.get("garaje", 0) or 0) - len(p.j.garajes.get(destino.id) or [])) if destino is not None else 0
        if len(garaje) > libres:
            return tr("En el garaje hay {n} vehículos y en la otra casa no caben: saca antes alguno a la calle.").format(n=len(garaje))
    return ""


def vender(p, l, otra=None):
    """Vende la casa y te mudas a `otra` (una casa tuya, o None si vives en casa de tu pareja). Devuelve la frase."""
    j = p.j
    m = motivo(p, l, otra)
    if m:
        return None
    if otra is None:
        casas = otras_casas(p, l)
        otra = casas[0] if casas else None
    partes = []
    euros = precio(p, l)
    cred, deuda = hipoteca(p, l)
    if cred is not None:
        j.creditos.remove(cred)
        euros -= deuda
        partes.append(AJ.frase("frases_hipoteca", deuda=deuda))
    # la mudanza: el armario, la despensa y el garaje, a la otra casa
    if otra is not None:
        if j.almacen.get(l.id):
            a, b = p.almacen(l.id), p.almacen(otra.id)
            b["objetos"] += a["objetos"]
            for k in ("sust", "armas"):
                for x, n in a[k].items():
                    b[k][x] = b[k].get(x, 0) + n
            b["dinero"] = int(b.get("dinero", 0)) + int(a.get("dinero", 0))
        if j.despensa.get(l.id):
            j.despensa.setdefault(otra.id, []).extend(j.despensa[l.id])
        if j.garajes.get(l.id):
            j.garajes.setdefault(otra.id, []).extend(j.garajes[l.id])
        if j.almacen.get(l.id) or j.despensa.get(l.id) or j.garajes.get(l.id):
            partes.append(AJ.frase("frases_mudanza", otra=p.nombre_lugar(otra)))
    for d in (j.almacen, j.despensa, j.garajes, j.muebles):
        d.pop(l.id, None)
    if l.id in (getattr(j, "laboratorios", None) or []):
        j.laboratorios.remove(l.id)
    # si tu pareja vive contigo aquí, os mudáis juntos
    if j.convive and j.convive_casa == l.id and otra is not None:
        pers = p.conviviente()
        p.mudar_convivencia(otra)
        if pers is not None:
            partes.append(AJ.frase("frases_mudanza_pareja", n=pers["nombre"], otra=p.nombre_lugar(otra)))
    partes += p.sis.mascotas.al_dejar_casa(l, otra)            # tu gato, tu perro y los que la guardan se van a la otra (mascotas_hogar.py)
    j.propiedades.remove(l.id)
    if euros > 0:
        p.dar_dinero(euros)
    elif euros < 0:
        j.dinero = max(0, j.dinero + euros)                      # la hipoteca pendiente valía más que la venta
    p.son("dinero", cat="interfaz")
    j.stats["casas_vendidas"] = j.stats.get("casas_vendidas", 0) + 1
    return quien_es(" ".join([AJ.frase("frases_vendida", casa=p.nombre_lugar(l), euros=max(0, euros))] + partes))


def opciones_casa(p, l, Menu, Opcion, cerrar):
    """«Vender la casa» en el menú de la puerta de una casa tuya (menus_juego.py)."""
    if not se_vende(p, l):
        return []
    app = p.app

    def confirmar(otra):
        def f():
            m = motivo(p, l, otra)
            if m:
                app.son("error")
                app.decir(m, True)
                return
            cred, deuda = hipoteca(p, l)
            euros = precio(p, l) - deuda
            destino = tr(", y te mudas a {otra}").format(otra=p.nombre_lugar(otra)) if otra is not None else ""

            def si():
                app.cerrar(mm)
                t = vender(p, l, otra)
                if t is None:
                    app.son("error")
                    app.decir(motivo(p, l, otra), True)
                    return
                cerrar()
                for x in [x for x in app.pila if getattr(x, "_venta_casa", False)]:
                    app.cerrar(x)
                app.decir(t, True)
            mm = Menu(app, tr("¿Vendes {casa} por {euros} euros{destino}? No se puede deshacer").format(casa=p.nombre_lugar(l), euros=max(0, euros), destino=destino),
                      [Opcion(tr("No, me la quedo"), lambda: app.cerrar(mm)),
                       Opcion(tr("Sí, venderla"), si, ayuda=tr("Firmas la venta y cobras al momento. La casa deja de ser tuya y vuelve a estar en venta. Tus cosas se van contigo a la otra casa."))])
            app.abrir(mm)
        return f

    def vender_op():
        m = motivo(p, l, con_garaje=False)
        if m:
            app.son("error")
            app.decir(m, True)
            return
        casas = otras_casas(p, l)
        if len(casas) <= 1:
            return confirmar(casas[0] if casas else None)()
        sub = Menu(app, tr("¿Adónde te llevas tus cosas?"),
                   [Opcion(tr("A {casa}").format(casa=p.nombre_lugar(c)), confirmar(c),
                           ayuda=tr("Lo del armario, la despensa y los vehículos del garaje van allí, y si tu pareja vive contigo en esta, os mudáis los dos.")) for c in casas]
                   + [Opcion(tr("Volver"), lambda: app.cerrar(sub))])
        sub._venta_casa = True
        app.abrir(sub)
    cred, deuda = hipoteca(p, l)
    texto = tr("Vender la casa: unos {euros} euros").format(euros=precio(p, l)) + (tr(", menos {d} de la hipoteca").format(d=deuda) if deuda else "")
    return [Opcion(texto, vender_op,
                   ayuda=tr("La vendes en la inmobiliaria por una parte de lo que vale, más algo por los muebles, que se quedan. Puedes vender cualquier casa tuya, también la que "
                            "usas o en la que vives con tu pareja, si te queda otra donde vivir: otra casa tuya sin alquilar, o la de tu pareja si vives allí. "
                            "Tus cosas del armario, la despensa y los vehículos del garaje se van a la otra casa, que eliges si tienes varias, y si tu pareja vive contigo aquí, "
                            "os mudáis juntos. Si la compraste con hipoteca, lo que queda se descuenta. Antes te pide que lo confirmes."))]


def opciones(lista_p):
    """La opción, en la sección de la vida en la ciudad (menus_juego.py)."""
    return [lista_p("venta_casas", tr("Vender tus casas"),
                    {"normal": tr("a buen precio"), "barata": tr("con prisa, más barato"), "cara": tr("a precio de mercado"), "no": tr("no se venden")},
                    tr("Desde el menú de la puerta de una casa tuya, Vender la casa la vende en la inmobiliaria, también la que usas, si te queda otra donde vivir; te mudas a la "
                       "otra con tus cosas. Con a buen precio, que es lo de serie, te dan tres cuartas partes de lo que vale; con prisa, más barato, algo más de la mitad; "
                       "a precio de mercado, casi lo que vale; los muebles se pagan aparte. Con no se venden, como antes: solo se alquilan. "
                       "Cámbialo con las flechas izquierda y derecha. En un servidor en línea, las casas se venden como siempre, al mercado o a otros jugadores."))]
