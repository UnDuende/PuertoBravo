"""Esquema del editor para los encargos de caza y las rondas contra furtivos (encargos_caza.py y evolucion.json)."""
from juego.i18n import tr
from juego import encargos_caza


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_NUM = {
    "patrulla_horas": (tr("Horas que dura patrullar contra furtivos"), tr("En horas del juego."), 0.25, 12),
    "patrulla_pct": (tr("Probabilidad de sorprender a un furtivo"), tr("Por ciento."), 0, 100),
    "patrulla_recompensa": (tr("Recompensa por sorprender a un furtivo"), tr("En euros."), 0, 100000),
    "patrulla_fama": (tr("Reputación ciudadana que sube una ronda con éxito"), tr("Puntos de reputación ciudadana."), 0, 20),
}
_FRASES = {
    "frases_aceptado": (tr("Aceptar un encargo"), "{nombre}, {n}, {presa}, {dias}, {euros}"),
    "frases_ya_activo": (tr("Aviso de que ya hay un encargo activo"), ""),
    "frases_sin_encargo": (tr("Aviso de que no hay encargo"), ""),
    "frases_encargo_progreso": (tr("Avance del encargo"), "{nombre}, {n}, {total}"),
    "frases_encargo_listo": (tr("Encargo completo"), "{nombre}"),
    "frases_falta": (tr("Aviso de que falta para completar el encargo"), "{nombre}, {n}, {total}"),
    "frases_vencido": (tr("Aviso de plazo vencido"), "{nombre}"),
    "frases_cobrado": (tr("Cobrar el encargo"), "{nombre}, {euros}"),
    "frases_ronda_hoy": (tr("Aviso de que ya se ha patrullado hoy"), ""),
    "frases_ronda_exito": (tr("Patrulla con éxito"), "{euros}"),
    "frases_ronda_nada": (tr("Patrulla sin furtivos"), ""),
}


def _campos():
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in encargos_caza.AJ._n.items():
        e, ayuda, minimo, maximo = _NUM[k]
        entero = float(serie).is_integer() and float(minimo).is_integer() and float(maximo).is_integer()
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo,
                        grupo=tr("Números"), defecto=int(serie) if entero else serie))
    for k in encargos_caza.AJ._l:
        e, huecos = _FRASES[k]
        campos.append(c(k, e, "textos", tr("Una por línea; se dice una al azar. ") + ((tr("Huecos: ") + huecos + ". ") if huecos else "")
                        + tr("[o|a] cambia con tu protagonista."), grupo=tr("Frases")))
    return campos


ESQUEMAS = {
    "ajuste_caza_encargos": {"titulo": tr("Encargos de caza: números y frases"), "campos": _campos()},
    "encargo_caza": {"titulo": tr("Encargo del coto"), "resumen": lambda d: tr("{n} ({i})").format(n=d.get("nombre", "?"), i=d.get("id", "?")), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Una palabra en minúscula: control_jabalies, conejos_huerta...")),
        c("nombre", tr("Nombre del encargo"), req=True),
        c("desc", tr("Descripción"), "largo", tr("Se ve en el menú del coto al elegir el encargo.")),
        c("presa", tr("Especie que pide"), "ref", tr("Una de las presas de caza."), ref="presa_caza", req=True),
        c("cantidad", tr("Cuántas piezas pide"), "entero", tr("Piezas válidas que hay que abatir."), minimo=1, maximo=50, req=True, defecto=2),
        c("dias", tr("Días de plazo"), "entero", tr("Desde que se acepta hasta que vence."), minimo=1, maximo=60, req=True, defecto=3),
        c("recompensa", tr("Recompensa"), "entero", tr("En euros, al entregar el encargo completo."), minimo=0, maximo=1000000, req=True, defecto=150),
    ]},
}
SECCIONES = [("caza_encargos", tr("Encargos de caza: números y frases"), "ajuste_caza_encargos"),
             ("encargos_caza", tr("Encargos de caza: encargos del coto"), "encargo_caza")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "mundo_vida"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES