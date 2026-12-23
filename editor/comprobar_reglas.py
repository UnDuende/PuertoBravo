"""Lo que se mira de las reglas del mundo de un mod, de sus sucesos que duran varios días y de sus acciones en los sitios
(editor/modelo.py, comprobar): que lo que nombran exista y que no se quede sin hacer nada."""
from juego import acciones_lugar, salud, vigia
from juego.i18n import tr

_EFECTOS = ("hacer", "cada_dia")
_CONDICIONES = ("si", "acaba_si")


def _todas(mod, cat, clave):
    return list(cat.base.get(clave) or []) + list(mod.secciones.get(clave) or [])


def _efectos(cosa):
    return [e for k in _EFECTOS for e in cosa.get(k) or []] + [e for f in cosa.get("fases") or [] for e in _efectos(f)]


def _cruces(donde, cosa, sucesos, lugares, errores):
    """Los efectos y las condiciones que apuntan a un sitio o a un suceso que no existe."""
    for e in _efectos(cosa):
        if e.get("que") == "gps" and e.get("valor") and e["valor"] not in lugares:
            errores.append(tr('{donde}: el sitio «{l}» del GPS no existe.').format(donde=donde, l=e["valor"]))
        if e.get("que") in ("suceso", "acaba_suceso") and str(e.get("valor")) not in sucesos:
            errores.append(tr("{donde}: el suceso «{s}» de un efecto no existe.").format(donde=donde, s=e.get("valor", "")))
        if e.get("que") == "rep_banda" and not e.get("dato"):
            errores.append(tr("{donde}: un efecto de llevarse mejor o peor con una banda no dice con cuál.").format(donde=donde))
    for x in [x for k in _CONDICIONES for x in cosa.get(k) or []]:
        if x.get("que") == "fase" and str(x.get("dato")) not in sucesos:
            errores.append(tr("{donde}: el suceso «{s}» de una condición no existe.").format(donde=donde, s=x.get("dato", "")))


def comprobar(mod, cat, errores, avisos):
    todas = _todas(mod, cat, "reglas")
    acciones, sucesos = _todas(mod, cat, "acciones_lugar"), _todas(mod, cat, "sucesos_fases")
    propios = {str(e.get("texto")) for x in todas + acciones + sucesos for e in _efectos(x) if e.get("que") == "evento" and e.get("texto")}
    lugares = {l.get("id") for m in cat.base.get("mapas", []) for l in m.get("lugares", [])} | {l.get("id") for l in mod.secciones.get("lugares", [])}
    ids = {str(s.get("id")) for s in sucesos}
    for r in mod.secciones.get("reglas", []):
        donde = tr('Reglas del mundo, «{i}»').format(i=r.get("id", tr("sin nombre")))
        if r.get("cuando") not in vigia.EVENTOS and r.get("cuando") not in propios:
            errores.append(tr('{donde}: el evento «{e}» no existe y ninguna regla lo lanza: no se cumplirá nunca.').format(donde=donde, e=r.get("cuando")))
        if not r.get("hacer"):
            avisos.append(tr('{donde}: no hace nada.').format(donde=donde))
        for e in r.get("hacer") or []:
            if e.get("que") == "evento" and e.get("texto") == r.get("cuando"):
                avisos.append(tr('{donde}: se lanza a sí misma; se para a los tres saltos.').format(donde=donde))
        _cruces(donde, r, ids, lugares, errores)
    los_empiezan = {str(e.get("valor")) for x in todas + acciones + sucesos for e in _efectos(x) if e.get("que") == "suceso"}
    enfermedades = {str(e.get("id")) for e in salud.ENFERMEDADES_SERIE + _todas(mod, cat, "enfermedades")}
    for s in mod.secciones.get("sucesos_fases", []):
        donde = tr("Sucesos que duran varios días, «{i}»").format(i=s.get("id", tr("sin nombre")))
        _cruces(donde, s, ids, lugares, errores)
        if not s.get("probabilidad") and str(s.get("id")) not in los_empiezan:
            avisos.append(tr("{donde}: no empezará nunca: ponle una probabilidad, o que lo empiece una regla o una acción.").format(donde=donde))
        for n, f in enumerate(s.get("fases") or [], 1):
            for m in f.get("mientras") or []:
                if m.get("que") == "contagio" and str(m.get("dato")) not in enfermedades:
                    errores.append(tr("{donde}, fase {n}: la enfermedad «{e}» no existe.").format(donde=donde, n=n, e=m.get("dato", "")))
    ajuste = next(iter((mod.secciones.get("ajuste_reglas_mundo") or []) + (cat.base.get("ajuste_reglas_mundo") or [])), {})
    tope = int(ajuste.get("accion_tope", acciones_lugar.AJ("accion_tope")))
    for a in mod.secciones.get("acciones_lugar", []):
        donde = tr("Acciones en los sitios, «{i}»").format(i=a.get("id", tr("sin nombre")))
        _cruces(donde, a, ids, lugares, errores)
        if not a.get("tipo") and not a.get("lugares"):
            errores.append(tr("{donde}: di en qué tipo de sitio sale, o en qué sitios.").format(donde=donde))
        if not a.get("hacer"):
            avisos.append(tr("{donde}: solo dice su mensaje; no cambia nada.").format(donde=donde))
        if acciones_lugar.da_dinero(a) > tope:
            avisos.append(tr("{donde}: da {n} euros, pero una acción da {tope} como mucho.").format(donde=donde, n=acciones_lugar.da_dinero(a), tope=tope))
