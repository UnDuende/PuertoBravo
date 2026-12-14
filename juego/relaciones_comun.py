"""Lo que comparten las adicciones (adicciones_pareja.py), el lado malo (pareja_complice.py), los conocidos
(conocidos_mas.py) y los padrinos (padrinos.py): los rasgos de una persona de tu vida social que vienen de sus datos, las
frases con sus huecos y la ruptura cuando es esa persona quien te deja."""
import random

from .ajustes import quien_es
from .familia import huecos


def frase(lista, pers=None, rng=random, **kw):
    """Una frase al azar de una lista de los datos, con los huecos de la persona ({n}, {o}, {el}) y los del
    protagonista ([o|a])."""
    lista = [str(x) for x in (lista or []) if str(x).strip()]
    if not lista:
        return ""
    return quien_es(huecos(rng.choice(lista), pers, **kw))


def datos(p, clave):
    """Una sección de relaciones.json (o de un mod), como lista de fichas."""
    return [x for x in (p.datos.get(clave) or []) if isinstance(x, dict) and x.get("id")]


def ficha(p, clave, ident):
    return next((x for x in datos(p, clave) if x["id"] == ident), None)


def rasgo(p, pers, clave):
    """Un rasgo que se pone en la ficha de la persona (adultos.json) o en su perfil de Brava Cita: «adiccion» o «complice».
    Quien te dio su número en la calle no tiene ficha: devuelve None."""
    if not isinstance(pers, dict):
        return None
    if pers.get(clave):
        return str(pers[clave])
    if pers.get("perfil"):
        from . import vida_protagonista
        pf = next((x for x in vida_protagonista.PERFILES if x.get("id") == pers["perfil"]), None)
        if pf is not None and pf.get(clave):
            return str(pf[clave])
    return None


def te_deja(p, pid, texto):
    """Esa persona deja la relación contigo: lo que pasa al romper, pero dicho por ella. Si estabais casados y la
    separación realista está activada, os separáis (divorcio.py)."""
    j = p.j
    r = p.relacion(pid)
    if texto:
        p.decir(texto)
    if j.pareja == pid and p.sep_separar(pid, "desgaste"):
        return
    p.marcar_ruptura(r)
    r.pop("compromiso", None)
    if j.pareja == pid:
        j.pareja = ""
    if j.convive == pid:
        p.fin_convivencia("sola", callar=True)
    p.son("ruptura", cat="interfaz")
    p.cambiar_animo(-10)
