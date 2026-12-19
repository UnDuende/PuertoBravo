"""Los campos de un mod que el juego no lee (issue 176): se dicen en el informe de los mods al cargarlos, para que quien lo
hace sepa que eso no hará nada en vez de creer que funciona.

Lo que el juego lee de cada sección está escrito una sola vez, en los esquemas del editor de mods (editor/esquema*.py), que
van con el juego. Si no están (un juego sin el editor), no se mira nada: el mod se carga igual. Si están pero no se pueden
leer (un esquema roto), se registra el fallo y se hace lo mismo: avisar de los campos sin uso no es motivo para no cargar.
"""
from . import registro
from .i18n import tr

MAX_DICHOS = 8                   # cuántos campos se nombran en el aviso de un mod; del resto se dice cuántos más hay
_ESQ = {}


def _esquemas():
    if "esq" not in _ESQ:
        try:
            from editor.esquema import ESQUEMAS, SECCIONES      # el editor importa el juego: se lee al hacer falta
        except ImportError:
            ESQUEMAS, SECCIONES = None, ()
        except Exception:                                      # un esquema roto no puede tirar la carga de un mod: se registra y se sigue
            registro.excepcion("mods", "No se pudieron leer los esquemas del editor para avisar de los campos sin uso")
            ESQUEMAS, SECCIONES = None, ()
        _ESQ["esq"] = ESQUEMAS
        _ESQ["sec"] = {clave: esq for clave, _, esq in SECCIONES}
    return _ESQ["esq"], _ESQ["sec"]


def _sobran(esquemas, nombre_esq, d, donde, out):
    campos = {cp["k"]: cp for cp in list(esquemas[nombre_esq]["campos"]) + list(esquemas[nombre_esq].get("ambito") or [])}
    for k, v in d.items():
        cp = campos.get(k)
        if cp is None:
            out.append(f"{donde}.{k}")
        elif cp["t"] == "lista" and cp.get("sub") in esquemas and not (cp.get("como_dicc") or cp.get("como_pares") or cp.get("como_bloques")):
            for x in v if isinstance(v, list) else []:
                if isinstance(x, dict):
                    _sobran(esquemas, cp["sub"], x, f"{donde}.{k}", out)
        elif cp["t"] == "objeto" and cp.get("sub") in esquemas and isinstance(v, dict):
            _sobran(esquemas, cp["sub"], v, f"{donde}.{k}", out)
    return out


def sin_uso(nombre, mod):
    """Los avisos de un mod (ya leído) por los campos que el juego no lee: una frase, o ninguna."""
    esquemas, secciones = _esquemas()
    if not esquemas or not isinstance(mod, dict):
        return []
    sobran = []
    for clave, lista in mod.items():
        esq = secciones.get(clave)
        if clave not in secciones and clave != "info":
            sobran.append(tr("la sección {seccion}").format(seccion=clave))
        if clave == "capitulos" or esq not in esquemas or not isinstance(lista, list):
            continue
        for x in lista:
            if isinstance(x, dict):
                ident = x.get("id") or x.get("tipo") or x.get("nombre") or "?"
                sobran += _sobran(esquemas, esq, x, f"{clave} «{ident}»", [])
    if not sobran:
        return []
    dichos = ", ".join(sobran[:MAX_DICHOS]) + (tr(" y {n} más").format(n=len(sobran) - MAX_DICHOS) if len(sobran) > MAX_DICHOS else "")
    return [tr("{nombre}: el juego no usa estos campos, así que no harán nada: {campos}. Ábrelo con el editor de mods para ver cada uno.").format(
        nombre=nombre, campos=dichos)]
