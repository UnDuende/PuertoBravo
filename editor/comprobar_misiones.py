"""Lo que piden las misiones de un mod, mirado entero: las que se exigen en círculo y no se podrán empezar nunca, y los
requisitos que no existen (editor/modelo.py, comprobar).

Se miran los campos que el juego usa de verdad (juego/misiones.py, misiones_disponibles): «requiere», que son todas, y
«requiere_alguna», que es una de cada grupo; por eso una misión que pide «una de estas dos» solo está en un círculo si las dos
lo están. Y se cuentan las misiones del juego, que las del mod sustituyen por su identificador, y las de los mods que este
declara que necesita. Una misión que solo cambia un requisito del juego puede cerrar un círculo que pasa por él."""
from juego import ficha_mod
from juego.i18n import tr
from juego.misiones import grupos_alguna, pares_cruce

from . import comprobar_ambito


def _lista(m):
    v = m.get("requiere") or []
    return [str(x) for x in ([v] if isinstance(v, str) else v)]


def _pide(m):
    """Lo que pide una misión, como grupos de los que hace falta al menos una: cada una de «requiere» es un grupo de una."""
    return [[x] for x in _lista(m)] + [[str(x) for x in g] for g in grupos_alguna(m.get("requiere_alguna"))]


def _necesarios(mod):
    """Las misiones y los datos de los mods de la carpeta que este declara que necesita."""
    pide = {str(r).strip().lower() for r in mod.info.get("requiere") or []}
    return [d for n, d in comprobar_ambito.otros_mods(mod.ruta) if pide & {ficha_mod.ident(d, n), ficha_mod.archivo(n)}] if pide else []


def _circulo(ident, pide, muertas):
    """El círculo al que se llega desde esa misión siguiendo lo que pide y no se puede cumplir: [a, b, ...], donde cada una
    pide la siguiente y la última, la primera."""
    camino = []
    while ident not in camino:
        camino.append(ident)
        ident = next(g[0] for g in pide[ident] if all(x in muertas for x in g))
    c = camino[camino.index(ident):]
    k = c.index(min(c))
    return tuple(c[k:] + c[:k])


def decisiones(misiones, marli=()):
    """Los nombres de las decisiones que se pueden tomar: las de los pasos de las misiones y las de la historia de Marli."""
    out = {str(p["clave"]) for m in misiones for p in m.get("pasos") or [] if isinstance(p, dict) and p.get("tipo") == "decision" and p.get("clave")}
    return out | {str(x["clave"]) for x in marli if isinstance(x, dict) and x.get("clave")}


def comprobar(mod, cat, avisos):
    suyas = [m for m in mod.secciones.get("misiones", []) if m.get("id")]
    if not suyas:
        return
    otros = _necesarios(mod)
    todas = {str(m["id"]): m for m in list(cat.base.get("misiones", [])) + [m for d in otros for m in d.get("misiones") or [] if isinstance(m, dict) and m.get("id")] + suyas}
    pide = {i: _pide(m) for i, m in todas.items()}
    # las que se pueden llegar a hacer: se van abriendo hasta que no se abre ninguna más. Lo que no existe se dice aparte y
    # aquí se da por hecho, para no llamar círculo a lo que no lo es.
    posibles, antes = set(), -1
    while len(posibles) != antes:
        antes = len(posibles)
        posibles |= {i for i in todas if i not in posibles and all(any(x in posibles or x not in todas for x in g) for g in pide[i])}
    muertas = set(todas) - posibles
    propias = {str(m["id"]) for m in suyas}
    dichos = set()
    for ident in sorted(muertas):
        c = _circulo(ident, pide, muertas)
        if c not in dichos and (propias & set(c) or ident in propias):
            dichos.add(c)
            if len(c) > 1:                                       # la que se exige a sí misma ya se dice aparte
                pasos = "; ".join(tr("«{a}» pide «{b}»").format(a=a, b=c[(k + 1) % len(c)]) for k, a in enumerate(c))
                avisos.append(tr("Misiones: se exigen en círculo y no se podrá empezar ninguna: {pasos}. Quita uno de esos requisitos.").format(pasos=pasos))
        if ident in propias and ident not in c:
            avisos.append(tr("Misiones, «{ident}»: no se podrá empezar nunca, porque depende de «{otra}», que está en un círculo de requisitos.").format(ident=ident, otra=c[0]))
    hay = decisiones(todas.values(), [x for origen in [cat.base, mod.secciones] + otros for x in origen.get("marli_escenas") or []])
    for m in suyas:
        donde = tr("Misiones, «{ident}»").format(ident=m["id"])
        for g in grupos_alguna(m.get("requiere_alguna")):
            for x in g:
                if str(x) not in todas:
                    avisos.append(tr("{donde}: en «una de estas» pide la misión «{otra}», que no existe.").format(donde=donde, otra=x))
        for cosa in [m] + [p for p in m.get("pasos") or [] if isinstance(p, dict)]:
            for clave in ([str(cosa["si_clave"])] if cosa.get("si_clave") else []) + [c for c, _ in pares_cruce(cosa.get("si_cruce"))]:
                if clave not in hay:
                    avisos.append(tr("{donde}: depende de la decisión «{clave}», que no se toma en ninguna misión.").format(donde=donde, clave=clave))
