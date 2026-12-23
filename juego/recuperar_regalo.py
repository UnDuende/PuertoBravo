"""Recuperar un negocio que regalaste para un sueño (suenos.py): sigue siendo de esa persona, pero se lo puedes comprar o
negociar. En el menú del propio local, donde trabaja su dueña o su dueño desde que se lo diste.

- Comprárselo: siempre vende, y el precio depende de cómo os lleváis. A tu pareja o a una buena amistad le sale barato; a
  quien acabaste mal, caro.
- Regatear: le ofreces menos. Puede decir que no, y entonces le sienta mal y hay que esperar unos días.
- Pedirle que te lo devuelva sin pagar: casi nunca, y la relación se resiente siempre.

Un negocio que habías comprado vuelve a tus propiedades; uno que habías tomado vuelve a ser tuyo de la misma manera, sin
rencor de por medio. Opción «Recuperar lo que regalaste» (Opciones, Vida, reputación y consecuencias). Lo que hay que
esperar va en la propia cesión (ced()["cedidos"]), que desaparece al recuperarlo. Los números y las frases, en
data/datos/social_foro.json, sección recuperar_regalo. En un servidor no hay vida social: tampoco esto.
"""
import random

from . import genero, locales, venta_lugares
from .ajustes import Ajustes
from .familia import huecos
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion

AJ = Ajustes("recuperar_regalo", {
    "precio_pareja": 70, "precio_amistad": 90, "precio_normal": 110, "precio_mal": 140, "afinidad_amistad": 50, "afinidad_mal": 15, "tomado_pct": 50,
    "regateo_pct": 75, "regateo_base": 25, "regateo_afinidad": 45, "gratis_afinidad": 25, "facil": 0.75, "dificil": 1.35,
    "no_regateo": 3, "no_gratis": 8, "si_gratis": 15, "espera_dias": 3,
}, {
    "frases_vendido": [tr("Firmáis los papeles en la barra. {n} te devuelve las llaves de {local}: son {euros}, y vuelve a ser tuyo.")],
    "frases_regateo_si": [tr("{n} se lo piensa, mira alrededor y te tiende la mano: «Venga, {euros}, y no se hable más.» {local} vuelve a ser tuyo.")],
    "frases_regateo_no": [tr("«¿{euros}? ¿Por esto? Ni hablar», te dice {n}. Le ha sentado mal.")],
    "frases_gratis_si": [tr("{n} deja las llaves de {local} encima de la barra sin mirarte: «Toma. Pero esto no se me olvida.»")],
    "frases_gratis_no": [tr("«Me lo regalaste. Lo que se da no se quita», te dice {n}, y te señala la puerta.")],
    "frases_espera": [tr("{n} no quiere volver a hablar del tema tan pronto. Prueba dentro de {dias}.")],
}, cero=("regateo_base", "regateo_afinidad", "gratis_afinidad", "no_regateo", "no_gratis", "si_gratis", "espera_dias", "afinidad_mal"))

GRADOS = ("normal", "facil", "dificil", "no")


def activo(p):
    return p.cfg["regalo_recuperar"] != "no" and not p.en_servidor


def _cesion(p, l):
    x = p.ced()["cedidos"].get(l.id)
    return x if isinstance(x, dict) and x.get("tipo") == "sueno" else None


def _persona(p, x):
    return p.persona_social(x.get("pid")) or {"id": x.get("pid"), "nombre": x.get("a") or "", "genero": "m"}


def _afinidad(p, x):
    return max(0, int((p.j.relaciones.get(x.get("pid")) or {}).get("afinidad", 0) or 0))


def _factor(p):
    return {"facil": AJ("facil"), "dificil": AJ("dificil")}.get(p.cfg["regalo_recuperar"], 1.0)


def era_comprado(l, x):
    """¿Era un negocio comprado? Lo dice la cesión; las de antes de apuntarlo, el propio lugar."""
    return x["era"] == "comprado" if x.get("era") in ("comprado", "tomado") else venta_lugares.se_vende(l)


def precio(p, l):
    """Lo que te pide ahora por él."""
    x = _cesion(p, l)
    if era_comprado(l, x):
        base = p.sis.mercado_precios.precio_compra("negocio", l, l.id, venta_lugares.precio_valido(l))[0]
    else:
        base = locales.valor(p, l) * AJ("tomado_pct") / 100.0
    a = _afinidad(p, x)
    pct = AJ("precio_pareja" if x.get("pid") and p.j.pareja == x["pid"] else "precio_amistad" if a >= AJ("afinidad_amistad") else
             "precio_mal" if a < AJ("afinidad_mal") else "precio_normal")
    return max(1, int(round(base * pct / 100.0 * _factor(p) / 10.0)) * 10)


def precio_regateo(p, l):
    return max(1, int(round(precio(p, l) * AJ("regateo_pct") / 1000.0)) * 10)


def prob(p, l, que):
    """Probabilidad, en tanto por ciento, de que acepte el regateo o devolverlo gratis."""
    a = min(100, _afinidad(p, _cesion(p, l))) / 100.0
    n = AJ("regateo_base") + AJ("regateo_afinidad") * a if que == "regateo" else AJ("gratis_afinidad") * a
    return max(0.0, min(95.0, n / _factor(p)))


def espera(p, l):
    """Los días que quedan hasta poder volver a negociar."""
    return max(0, int(_cesion(p, l).get("espera", 0) or 0) - p.dia)


def _dias_txt(n):
    return tr("un día") if n == 1 else tr("{n} días").format(n=n)


def _frase(p, k, x, **kw):
    return genero.resolver(huecos(AJ.frase(k), _persona(p, x), **kw))


def _enfadar(p, x, puntos):
    if puntos and x.get("pid") in p.j.relaciones:
        p.sumar_afinidad(x["pid"], -int(puntos))


def _recuperar(p, l, x, pagado):
    """El negocio vuelve a ser tuyo, y deja de contar como suyo en su ficha y en su sueño."""
    era = era_comprado(l, x)
    p.ced()["cedidos"].pop(l.id, None)
    if x.get("pid"):
        e = p.sn(x["pid"])
        for c in e["cumplidos"]:
            if c.get("local") == l.id:
                c["recuperado"] = True
        if e.get("invitar") == l.id:
            e.pop("invitar")
    if era:
        p.sis.mercado_precios.pagado(l, pagado)
        p.j.propiedades.append(l.id)
        p.son("llaves_local", cat="interfaz")
    else:
        locales.recuperar_tomado(p, l, x.get("a") or "")
    p.j.stats["negocios_recuperados"] = p.j.stats.get("negocios_recuperados", 0) + 1


def comprar(p, l, n, clave="frases_vendido"):
    """Le pagas n euros. Devuelve (hecho, frase); la frase, vacía si ya se ha dicho que no te llega."""
    x = _cesion(p, l)
    if x is None:
        return False, tr("Ese negocio ya no es suyo.")
    if not p.pagar_sin_fiar(n):
        return False, ""
    _recuperar(p, l, x, n)
    return True, _frase(p, clave, x, local=l.nombre, euros=euros(n))


def negociar(p, l, que, azar=random):
    """que: «regateo» (pagar menos) o «gratis». Devuelve (hecho, frase)."""
    x = _cesion(p, l)
    if x is None:
        return False, tr("Ese negocio ya no es suyo.")
    if espera(p, l):
        return False, _frase(p, "frases_espera", x, dias=_dias_txt(espera(p, l)))
    n = precio_regateo(p, l) if que == "regateo" else 0
    if p.j.dinero < n:
        return False, tr("No llevas {euros} encima para ofrecérselos.").format(euros=euros(n))
    if azar.random() * 100 >= prob(p, l, que):
        x["espera"] = p.dia + AJ.entero("espera_dias")
        t = _frase(p, "frases_" + que + "_no", x, local=l.nombre, euros=euros(n))
        _enfadar(p, x, AJ("no_" + que))
        return False, t
    if que == "regateo":
        return comprar(p, l, n, "frases_regateo_si")
    _recuperar(p, l, x, 0)
    _enfadar(p, x, AJ("si_gratis"))
    return True, _frase(p, "frases_gratis_si", x, local=l.nombre)


def menu(p, l):
    app = p.app

    def hacer(fn):
        def f():
            ok, t = fn()
            if ok:                                               # el menú del local ya no vale: su dueño ha cambiado
                while app.pila and app.pila[-1] is not p and p in app.pila:
                    app.cerrar(app.pila[-1])
            elif t:
                app.son("error")
            if t:
                app.decir(t, True)
            if not ok:
                m.refrescar(False)
        return f

    def ops():
        x = _cesion(p, l)
        if x is None:
            return [Opcion(tr("Volver"), lambda: app.cerrar(m))]
        lista = [Opcion(tr("Comprárselo: te pide {euros}").format(euros=euros(precio(p, l))), hacer(lambda: comprar(p, l, precio(p, l))), callado=True,
                        ayuda=tr("El precio depende de cómo os llevéis: menos si sois pareja o tenéis buena amistad, más si acabasteis mal. Vuelve a ser tuyo al momento."))]
        if espera(p, l):
            lista.append(Opcion(_frase(p, "frases_espera", x, dias=_dias_txt(espera(p, l))), ayuda=tr("La última vez te dijo que no. Comprárselo por lo que pide sí que puedes.")))
        else:
            lista += [Opcion(tr("Regatear: ofrecerle {euros}").format(euros=euros(precio_regateo(p, l))), hacer(lambda: negociar(p, l, "regateo")), callado=True,
                             ayuda=tr("Acepta unas {n} de cada 100 veces, según lo que os queréis. Si dice que no, le sienta mal y tarda unos días en volver a hablarlo.").format(
                                 n=int(prob(p, l, "regateo")))),
                      Opcion(tr("Pedirle que te lo devuelva sin pagar"), hacer(lambda: negociar(p, l, "gratis")), callado=True,
                             ayuda=tr("Acepta unas {n} de cada 100 veces, y aunque acepte, la relación se resiente mucho.").format(n=int(prob(p, l, "gratis"))))]
        lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        return lista
    m = Menu(app, tr("Recuperar {local}").format(local=l.nombre), ops)
    app.abrir(m)
    return m


def opciones_local(p, l):
    """En el menú de un local que regalaste: hablar con quien lo tiene para recuperarlo."""
    x = _cesion(p, l) if activo(p) else None
    if x is None:
        return []
    return [Opcion(tr("Hablar con {n} para recuperarlo").format(n=_persona(p, x)["nombre"]), lambda: menu(p, l),
                   ayuda=tr("Comprárselo, regatear o pedirle que te lo devuelva. Es suyo: lo que decida depende de cómo os llevéis."))]


def confirmar_regalo(p, titulo, aviso, si):
    """Antes de regalar un negocio o un vehículo: es suyo de verdad, y no se deshace."""
    app = p.app

    def regalar():
        app.cerrar(m)
        si()
    m = Menu(app, titulo, [Opcion(tr("No, me lo quedo"), lambda: app.cerrar(m), ayuda=aviso), Opcion(tr("Sí, regalárselo"), regalar, callado=True, ayuda=aviso)],
             intro=aviso.rstrip("."))
    app.abrir(m)


def aviso_negocio(p):
    t = tr("Será suyo de verdad, también si dejáis de veros, y lo que dé será para quien lo recibe. No se puede deshacer.")
    return t + (" " + tr("Para recuperarlo tendrás que comprárselo o negociar, en el propio local.") if activo(p) else "")


def opciones(si_no, lista_p, D):
    return [lista_p("regalo_recuperar", tr("Recuperar lo que regalaste"),
                    {"normal": tr("normal"), "facil": tr("fácil"), "dificil": tr("difícil"), "no": tr("no, lo regalado, regalado está")},
                    tr("Un negocio que regalas a alguien para su sueño es suyo de verdad, aunque luego lo dejéis. Con normal, que es lo de serie, en el menú de ese local "
                       "puedes hablar con quien lo tiene: comprárselo por lo que pide, que depende de cómo os llevéis, regatear, o pedirle que te lo devuelva sin pagar, "
                       "que casi nunca cuela y estropea la relación. Si te dice que no, hay que esperar unos días. Con fácil, pide menos y acepta más veces; con difícil, "
                       "al revés; con no, no se puede recuperar. En un servidor en línea no existe."),
                    depende=D("suenos_gente", cuando=lambda c: c["suenos_gente"]))]
