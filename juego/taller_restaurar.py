"""Restaurar coches del desguace en tu taller (menus_taller.py, «Restaurar coches del desguace»).

Compras chatarra en el desguace, la restauras fase a fase (cada fase se trabaja como una reparación) y, al acabar, el
coche se vende a un coleccionista, te lo quedas o va a la exposición de tu concesionario: para venderlo tú al atenderla,
o para que lo venda el encargado (locales.vender_coches_encargados, con la opción «El encargado vende los coches
restaurados»).
"""
import random

from . import locales
from . import talleres as T
from .i18n import tr
from .menus import Menu, Opcion
from .talleres import AJ, euros


def chatarras_hoy(p):
    """Los tres coches que el desguace tiene hoy para restaurar, siempre los mismos en el día."""
    cand = [mo for mo in p.datos.get("vehiculos", []) if int(mo.get("valor", 0) or 0) >= 1500 and not mo.get("barco") and not mo.get("vuela") and not mo.get("trabajo")]
    rng = random.Random(f"{p.j.semilla}-chatarra-{p.dia}")
    return rng.sample(cand, min(3, len(cand))) if cand else []


def precio_nuevo(mo):
    """Lo que vale nuevo: su precio de venta o, si no se vende (el tráiler), lo que da el desguace por uno entero."""
    return int(mo.get("precio", 0) or 0) or int(mo.get("valor", 0) or 0)


def precio_chatarra(mo):
    return max(100, int(precio_nuevo(mo) * AJ("chatarra_pct") / 100.0))


def precio_piezas(mo):
    """Las piezas de cada fase."""
    return int(precio_nuevo(mo) * AJ("restaurar_piezas_pct") / 100.0)


def precio_restaurado(mo):
    return int(precio_nuevo(mo) * AJ("restaurado_pct") / 100.0)


def _al_terminar(p, l, r, mo, refrescar):
    """Lo que se puede hacer con un coche ya restaurado: cada opción con su ayuda."""
    lista = [Opcion(tr("{coche} restaurado: venderlo por {euros}").format(coche=mo["nombre"], euros=euros(precio_restaurado(mo))), (lambda: (vender_restaurado(p, l, r), refrescar())), callado=True,
                    ayuda=tr("Un coleccionista te lo compra al momento, por más de lo que vale nuevo.")),
             Opcion(tr("{coche} restaurado: quedártelo").format(coche=mo["nombre"]), (lambda: (quedar_restaurado(p, l, r), refrescar())), callado=True,
                    ayuda=tr("Queda aparcado en la puerta, y es tuyo."))]
    con = concesionarios(p)
    if not con:
        return lista
    c = con[0]
    lista.append(Opcion(tr("{coche} restaurado: llevarlo a la exposición de {c} para venderlo tú").format(coche=mo["nombre"], c=c.nombre),
                        (lambda: (al_concesionario(p, l, r, False), refrescar())), callado=True,
                        ayuda=tr("Pasa a la exposición de tu concesionario sin cobrar nada todavía. Lo vendes tú cuando atiendas la exposición en persona, regateando "
                                 "con cada cliente; su precio de lista lo pone el margen del concesionario.")))
    if not locales.encargado_vende(p):
        return lista
    if locales.encargado_puede_vender(p, c, locales.exposicion_de(p, c)):
        lista.append(Opcion(tr("{coche} restaurado: que lo venda el encargado de {c}").format(coche=mo["nombre"], c=c.nombre),
                            (lambda: (al_concesionario(p, l, r, True), refrescar())), callado=True,
                            ayuda=tr("Queda en la exposición a cargo del encargado. Cada medianoche intenta venderlo, más veces cuantos más empleados tenga, a un "
                                     "comprador que pueda pagar el precio de lista, y se queda un {pct} por ciento de comisión: en persona, regateando bien, se gana más. "
                                     "El dinero llega como cobras tus negocios. Desde la exposición puedes quitárselo para venderlo tú.").format(
                                         pct=locales.AJC.entero("encargado_comision_pct"))))
    else:
        aviso = locales.AJC.frase("frases_encargado_no_puede", local=c.nombre)
        lista.append(Opcion(tr("{coche} restaurado: el encargado de {c} no puede venderlo").format(coche=mo["nombre"], c=c.nombre),
                            lambda: (p.app.son("error"), p.decir(aviso, True)), callado=True,
                            ayuda=tr("Para dejarle un coche al encargado, tu concesionario necesita un encargado con al menos un empleado.")))
    return lista


def menu_restaurar(p, l):
    app = p.app

    def comprar(mo):
        def f():
            e = p.tal_mio(l)
            if len(e["restauraciones"]) >= 3:
                app.son("error")
                return p.decir(tr("En tu taller no caben más coches a medio restaurar: acaba antes alguno."), True)
            if not p.pagar_sin_fiar(precio_chatarra(mo)):
                return None
            e["restauraciones"].append({"modelo": mo["id"], "fases": [x for x in T.FASES_RESTAURACION if T.averia(x)], "dia": p.dia})
            p.son("grua_cabrestante", cat="interfaz", vol=0.7)
            p.decir(AJ.frase("frases_chatarra", coche=mo["nombre"], euros=euros(precio_chatarra(mo))), True)
            m.refrescar(False)
        return f

    def trabajar(r):
        def f():
            from .menus_taller import _may, trabajo_suelto              # menus_taller importa este módulo en su cabecera
            fase = T.averia(r["fases"][0])
            mo = p.modelos.get(r["modelo"]) or {"nombre": r["modelo"], "valor": 1000}
            if fase["requiere"] and fase["requiere"] not in p.tal_maquinas(l):
                app.son("error")
                mq = T.maquina(fase["requiere"])
                return p.decir(tr("Para {fase} hace falta {m} en tu taller.").format(fase=fase["nombre"].lower(), m=mq["nombre"].lower() if mq else fase["requiere"]), True)
            coste = precio_piezas(mo)
            if not p.pagar_sin_fiar(coste):
                return None

            def fin(t):
                if not t.hechos:
                    return tr("Lo dejas a medias. Las piezas ya las habías pagado.")
                r["fases"].pop(0)
                p.j.stats["fases_restauradas"] = p.j.stats.get("fases_restauradas", 0) + 1
                if not r["fases"]:
                    return AJ.frase("frases_restauracion_lista", coche=mo["nombre"])
                return AJ.frase("frases_restauracion_fase", fase=_may(fase["nombre"]), coche=mo["nombre"], quedan=", ".join(T.averia(x)["nombre"].lower() for x in r["fases"]))
            app.cerrar(m)
            trabajo_suelto(p, l, fase, fin, coche=mo["nombre"].lower())
        return f

    def ops():
        e = p.tal_mio(l)
        lista = []
        for r in list(e["restauraciones"]):
            mo = p.modelos.get(r["modelo"]) or {"nombre": r["modelo"], "valor": 1000}
            if r["fases"]:
                fase = T.averia(r["fases"][0])
                lista.append(Opcion(tr("{coche}: trabajar en {fase}. Quedan {n} fases").format(coche=mo["nombre"], fase=fase["nombre"].lower() if fase else "", n=len(r["fases"])), trabajar(r), callado=True,
                                    ayuda=tr("Cada fase se trabaja como una reparación, paso a paso, y cuesta sus piezas.")))
            else:
                lista += _al_terminar(p, l, r, mo, lambda: m.refrescar(False))
        for mo in chatarras_hoy(p):
            lista.append(Opcion(tr("Comprar en el desguace un {coche} para restaurar: {euros}").format(coche=mo["nombre"], euros=euros(precio_chatarra(mo))), comprar(mo), callado=True,
                                ayuda=tr("Llega hecho polvo. Restaurado, un coleccionista paga {euros}. Hay que hacerle la carrocería, el motor, la pintura (con cabina) y el interior, y las piezas de cada una cuestan {piezas}.").format(
                                    euros=euros(precio_restaurado(mo)), piezas=euros(precio_piezas(mo)))))
        return lista
    m = Menu(app, tr("Restaurar coches"), ops)
    app.abrir(m)
    return m


def _quitar_restauracion(p, l, r):
    e = p.tal_mio(l)
    if r in e["restauraciones"]:
        e["restauraciones"].remove(r)


def vender_restaurado(p, l, r):
    mo = p.modelos.get(r["modelo"]) or {"nombre": r["modelo"], "valor": 1000}
    _quitar_restauracion(p, l, r)
    n = precio_restaurado(mo)
    p.j.stats["coches_restaurados"] = p.j.stats.get("coches_restaurados", 0) + 1
    p.dar_dinero(n, tr("Vendes el {coche} restaurado").format(coche=mo["nombre"]))


def quedar_restaurado(p, l, r):
    _quitar_restauracion(p, l, r)
    p.j.stats["coches_restaurados"] = p.j.stats.get("coches_restaurados", 0) + 1
    if l.mapa == p.mundo.id:
        x, y, d = p.mundo.plaza_junto_a(l)
        p._despejar_plaza(x, y)
        v = p.crear_vehiculo(r["modelo"], x, y, d, "aparcado")
        p.hacer_mio(v, callar=True)
        return p.decir(tr("El {coche} restaurado está aparcado en la puerta. Es tuyo.").format(coche=v.nombre), True)
    return p.decir(tr("El {coche} restaurado te espera en la puerta del taller.").format(coche=(p.modelos.get(r["modelo"]) or {}).get("nombre", r["modelo"])), True)


def concesionarios(p):
    """Tus concesionarios: los tomados que llevas tú y los comprados."""
    out = []
    for lid in list(p.j.locales) + list(p.j.propiedades):
        l = p.lug(lid)
        if l is None or not (locales.clase_de(p, l) or {}).get("concesionario"):
            continue
        if locales.es_tomado(p, l) and (locales.estado(p, l) or {}).get("modo") == "propio":
            out.append(l)
        elif l.id in p.j.propiedades:
            out.append(l)
    return list(dict.fromkeys(out))


def al_concesionario(p, l, r, encargado=False):
    """Lleva un coche restaurado a la exposición de tu concesionario: para venderlo tú o, con encargado, para que lo venda él."""
    con = concesionarios(p)
    motivo = (tr("En un servidor en línea, tu taller y tu concesionario son solo sin conexión.") if p.en_servidor
              else tr("Ese coche todavía no está restaurado del todo.") if r.get("fases")
              else tr("Ese coche ya no está en tu taller.") if not any(x is r for x in p.tal_mio(l)["restauraciones"])
              else tr("No tienes ningún concesionario.") if not con else "")
    if motivo:
        p.app.son("error")
        return p.decir(motivo, True)
    c, mo = con[0], p.modelos.get(r["modelo"]) or {"nombre": r["modelo"]}
    if not locales.recibir_restaurado(p, c, {"modelo": r["modelo"], "coste": int(precio_chatarra(mo) * AJ("concesionario_pct") / 100.0), "robado": False, "dano": 0}, encargado):
        return None
    _quitar_restauracion(p, l, r)
    p.j.stats["coches_restaurados"] = p.j.stats.get("coches_restaurados", 0) + 1
    p.son("arranque", cat="interfaz", vol=0.6)
    if encargado:
        return p.decir(locales.AJC.frase("frases_encargado_dejar", coche=mo["nombre"], local=c.nombre, pct=locales.AJC.entero("encargado_comision_pct")), True)
    return p.decir(tr("El {coche} restaurado ya está en la exposición de {c}. Lo vendes tú cuando la atiendas.").format(coche=mo["nombre"], c=c.nombre), True)


def opciones(si_no, D):
    """La opción, para Opciones, Vida, reputación y consecuencias (junto a las del oficio de mecánico y tu taller)."""
    return [si_no("encargado_vende_restaurados", tr("El encargado vende los coches restaurados"),
                  tr("Con sí, que es lo de serie, al acabar de restaurar un coche en tu taller puedes dejárselo al encargado de tu concesionario, si tiene al menos "
                     "un empleado: cada medianoche intenta venderlo a precio de lista, más veces cuantos más empleados tenga, y se queda una comisión; el dinero "
                     "llega como cobras tus negocios. En la exposición puedes quitárselo para venderlo tú, que regateando bien da más. Con no, los coches "
                     "restaurados que lleves a tu concesionario los vendes siempre tú, atendiendo la exposición."),
                  depende=D("vida_talleres", cuando=lambda c: c["vida_talleres"]))]
