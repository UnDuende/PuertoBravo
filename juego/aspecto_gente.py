"""Cómo es la gente (issue 213, 1.8.8): una descripción corta del aspecto de cada persona, para quien no la ve.

Quien juega con lector de pantalla no sabía si alguien con un nombre que vale para los dos era hombre o mujer, ni cómo era
la persona con la que salía, su pareja o sus hijos. Ahora cada persona tiene su aspecto: si es hombre o mujer, la estatura,
la complexión, el pelo, los ojos, la cara y, a veces, algo que se le nota (unas pecas, unas gafas, una cicatriz).

- Siempre el mismo. El aspecto sale de una semilla fija de cada persona (su identificador, o su nombre y apellido para la
  gente de la calle), así que quien conociste en la calle es igual cuando te da su número, y el perfil de Brava Cita es
  igual cuando pasa a tu vida social. El pelo encanece con los años.
- Las personas de los datos (adultos.json, los perfiles de Brava Cita y la persona que no se deja conquistar) pueden traer
  el suyo escrito a mano en «fisico». Si no lo traen, se hace como a cualquiera.
- Los hijos: bebé, niño o niña, chico o chica y adulto, cada edad con sus palabras, y a veces sacan los ojos o el pelo de
  su otra madre o su otro padre, y se dice.
- Dónde se oye: en la ficha de cada persona de Vida social (también tu pareja), al hablar con alguien en la calle
  («Fijarte en cómo es»), en Brava Cita («Ver sus fotos») y en la ficha de cada hijo.
- La opción «aspecto_gente» (Opciones, en lo de las relaciones): completo, breve (hombre o mujer, la estatura y el pelo)
  o no.

Los números, las palabras y las frases están en data/datos/vida_cotidiana.json, sección aspecto_gente.
"""
import random
import re

from .ajustes import Ajustes
from .i18n import tr
from . import genero as G

AJ = Ajustes("aspecto_gente", {
    "rasgo_pct": 60,                 # de cada cien, cuántos tienen algo que se les nota
    "barba_pct": 35,                 # de cada cien hombres adultos, cuántos llevan barba o bigote
    "canas_desde": 45,               # a partir de esta edad empiezan las canas
    "canas_pct": 40,                 # de cada cien, cuántos las tienen desde esa edad
    "canoso_desde": 60,              # y desde esta, el pelo blanco o gris
    "canoso_pct": 70,
    "calvo_desde": 40,               # a partir de esta edad, a algunos hombres se les cae el pelo
    "calvo_pct": 25,
    "hereda_pct": 50,                # de cada cien hijos, cuántos sacan los ojos (y otros tantos el pelo) de su otra madre o su otro padre
}, {
    "frases_completo": [tr("[Un hombre|Una mujer] {altura} y {complexion}, con {pelo} y {ojos}. Tiene {cara}{rasgo}.")],
    "frases_breve": [tr("[Un hombre|Una mujer] {altura}, con {pelo}.")],
    "frases_bebe": [tr("[Un bebé|Una bebé] con {pelo} y {ojos}. Tiene {cara}.")],
    "frases_nino": [tr("[Un niño|Una niña] {altura_nino}, con {pelo} y {ojos}. Tiene {cara}{rasgo}.")],
    "frases_chico": [tr("[Un chico|Una chica] {altura} y {complexion}, con {pelo} y {ojos}. Tiene {cara}{rasgo}.")],
    "frases_hereda_ojos": [tr("Tiene los ojos de {n}.")],
    "frases_hereda_pelo": [tr("Tiene el pelo de {n}.")],
    "alturas": [tr("bajit[o|a]"), tr("de estatura mediana"), tr("de estatura mediana"), tr("alt[o|a]"), tr("muy alt[o|a]")],
    "alturas_nino": [tr("bajit[o|a] para su edad"), tr("de estatura normal para su edad"), tr("alt[o|a] para su edad")],
    "complexiones": [tr("delgad[o|a]"), tr("de complexión normal"), tr("de constitución fuerte"), tr("robust[o|a]"), tr("atlétic[o|a]"), tr("menud[o|a]"), tr("de hombros anchos"), tr("con algo de tripa")],
    "colores": [tr("negro azabache"), tr("castaño oscuro"), tr("castaño oscuro"), tr("castaño claro"), tr("rubio"), tr("pelirrojo"), tr("muy rubio")],
    "colores_canas": [tr("canoso"), tr("completamente blanco"), tr("gris plateado")],
    "con_canas": [tr("{color} con canas")],
    "peinados_h": [tr("el pelo {color} y muy corto"), tr("el pelo {color} y corto"), tr("el pelo {color} y corto"), tr("el pelo {color}, algo largo y despeinado"),
                   tr("el pelo {color} y rizado"), tr("el pelo {color}, largo y recogido en una coleta"), tr("la cabeza rapada")],
    "peinados_m": [tr("el pelo {color} y corto"), tr("el pelo {color} por los hombros"), tr("el pelo {color}, largo y liso"), tr("el pelo {color}, largo y rizado"),
                   tr("el pelo {color}, ondulado y recogido en un moño"), tr("el pelo {color} recogido en una coleta"), tr("el pelo {color}, muy corto")],
    "peinados_calvo": [tr("poco pelo, {color}"), tr("la cabeza afeitada")],
    "peinados_bebe": [tr("una pelusilla de pelo {color}"), tr("poco pelo, {color}"), tr("bastante pelo {color} para ser tan pequeñ[o|a]")],
    "ojos": [tr("los ojos marrones"), tr("los ojos marrones"), tr("los ojos negros"), tr("los ojos verdes"), tr("los ojos azules"), tr("los ojos grises"), tr("los ojos color miel")],
    "caras": [tr("la cara redonda"), tr("la cara alargada"), tr("la cara ovalada"), tr("la cara angulosa de pómulos marcados"), tr("la cara ancha de mandíbula fuerte"),
              tr("la cara fina")],
    "caras_bebe": [tr("los mofletes redondos"), tr("la cara muy redonda"), tr("la nariz chiquitita")],
    "rasgos": [tr("pecas en la nariz"), tr("hoyuelos al sonreír"), tr("una sonrisa muy amplia"), tr("unas gafas de pasta"), tr("una cicatriz pequeña en la ceja"),
               tr("un lunar junto a la boca"), tr("las cejas muy pobladas"), tr("la nariz algo torcida"), tr("una mirada muy viva"), tr("las orejas un poco de soplillo"),
               tr("la piel muy morena, de estar al sol"), tr("la piel muy clara")],
    "rasgos_h": [tr("barba de tres días"), tr("una barba poblada y bien cuidada"), tr("bigote")],
    "rasgos_nino": [tr("pecas en la nariz"), tr("hoyuelos al sonreír"), tr("un diente menos"), tr("unas gafas redondas"), tr("las rodillas siempre con alguna costra")],
}, cero=("rasgo_pct", "barba_pct", "canas_pct", "canoso_pct", "calvo_pct", "hereda_pct"))

MODOS = ("completo", "breve", "no")


def modo(p):
    cfg = getattr(p, "cfg", None)
    v = cfg["aspecto_gente"] if cfg is not None else "completo"
    return v if v in MODOS else "completo"


def activo(p):
    return modo(p) != "no"


def semilla(pers):
    """La semilla fija de una persona: la misma en la calle, en tu móvil y en Brava Cita."""
    if not isinstance(pers, dict):
        return "nadie"
    if pers.get("perfil"):                                       # de Brava Cita a tu vida social: el mismo perfil
        return "perfil:" + str(pers["perfil"])
    ident = str(pers.get("id") or "")
    if ident and not ident.startswith("contacto_"):
        return "id:" + ident
    nombre = str(pers.get("nombre") or "")
    if pers.get("apellido") and str(pers["apellido"]) not in nombre:     # la ficha de la calle lleva el apellido aparte
        nombre += " " + str(pers["apellido"])
    return "gente:" + nombre + ":" + str(pers.get("genero") or "")


def _num(v, defecto):
    try:
        return int(v)
    except (TypeError, ValueError):
        return defecto


def rasgos(pers, edad=None):
    """Lo que se elige de una persona: {altura, complexion, color, pelo, ojos, cara, rasgo}. Siempre lo mismo para la misma persona."""
    rng = random.Random("aspecto:" + semilla(pers))
    g = pers.get("genero") if pers.get("genero") in ("h", "m") else "h"
    edad = _num(pers.get("edad"), 30) if edad is None else edad
    L = AJ.lista
    r = {"altura": rng.choice(L("alturas")), "complexion": rng.choice(L("complexiones")), "color": rng.choice(L("colores")),
         "ojos": rng.choice(L("ojos")), "cara": rng.choice(L("caras")), "peinado": rng.random(), "rasgo": "", "g": g}
    canas, canoso, calvo, rasgo, barba = rng.random() * 100, rng.random() * 100, rng.random() * 100, rng.random() * 100, rng.random() * 100
    blanco = rng.choice(L("colores_canas"))
    extra, extra_h = rng.choice(L("rasgos")), rng.choice(L("rasgos_h"))
    if edad >= AJ("canoso_desde") and canoso < AJ("canoso_pct"):
        r["color"] = blanco
    elif edad >= AJ("canas_desde") and canas < AJ("canas_pct"):
        r["color"] = rng.choice(L("con_canas")).replace("{color}", r["color"])
    if g == "h" and edad >= 18 and barba < AJ("barba_pct"):
        r["rasgo"] = extra_h
    elif rasgo < AJ("rasgo_pct"):
        r["rasgo"] = extra
    r["calvo"] = g == "h" and edad >= AJ("calvo_desde") and calvo < AJ("calvo_pct")
    return r


def _pelo(r, lista=None):
    L = AJ.lista
    if lista is None:
        lista = L("peinados_calvo") if r.get("calvo") else L("peinados_m" if r["g"] == "m" else "peinados_h")
    return lista[int(r["peinado"] * len(lista)) % len(lista)].replace("{color}", r["color"])


def _primera(t):
    """La primera frase de un texto: hasta el primer punto y espacio, o el primer punto chino."""
    m = re.search(r"\.\s|。", t)
    return t[:m.start()] + t[m.start()] if m else t


def describir(pers, breve=False, edad=None):
    """Cómo es una persona adulta, en una o dos frases. Con «fisico» en sus datos, lo que diga."""
    if not isinstance(pers, dict):
        return ""
    g = pers.get("genero") if pers.get("genero") in ("h", "m") else "h"
    escrito = str(pers.get("fisico") or "").strip()
    if escrito:
        return G.resolver(_primera(escrito) if breve else escrito, g)
    r = rasgos(pers, edad)
    t = AJ.frase("frases_breve" if breve else "frases_completo", rng=random.Random(semilla(pers)), altura=r["altura"], complexion=r["complexion"],
                 pelo=_pelo(r), ojos=r["ojos"], cara=r["cara"], rasgo=(tr(" y ") + r["rasgo"]) if r["rasgo"] else "")
    return G.resolver(t, g)


def describir_hijo(h, anios, otro=None, breve=False):
    """Cómo es tu hijo o tu hija a su edad. `otro`: su otra madre o su otro padre (la ficha), de quien a veces saca algo."""
    if not isinstance(h, dict):
        return ""
    g = h.get("genero") if h.get("genero") in ("h", "m") else "h"
    pers = {"id": "hijo_" + str(h.get("id")), "genero": g, "edad": anios}
    if anios >= 18:
        r = rasgos(pers, anios)
    else:
        r = rasgos(dict(pers, edad=10), 10)                     # de niño, ni canas ni barba
    rng = random.Random("hereda:" + semilla(pers))
    dice = []
    if isinstance(otro, dict) and otro.get("nombre"):
        suyo = rasgos(otro, 30)                                  # sus ojos y su color de pelo de joven
        if rng.random() * 100 < AJ("hereda_pct"):
            r["ojos"] = suyo["ojos"]
            dice.append(AJ.frase("frases_hereda_ojos", rng=rng, n=otro["nombre"]))
        if rng.random() * 100 < AJ("hereda_pct") and anios < AJ("canas_desde"):
            r["color"] = suyo["color"]
            dice.append(AJ.frase("frases_hereda_pelo", rng=rng, n=otro["nombre"]))
    L = AJ.lista
    rasgo = (tr(" y ") + r["rasgo"]) if r["rasgo"] else ""
    if anios >= 18:
        t = AJ.frase("frases_breve" if breve else "frases_completo", rng=rng, altura=r["altura"], complexion=r["complexion"], pelo=_pelo(r),
                     ojos=r["ojos"], cara=r["cara"], rasgo=rasgo)
        return G.resolver(t + ("" if breve or not dice else " " + " ".join(dice)), g)
    if anios < 2:
        t = AJ.frase("frases_bebe", rng=rng, pelo=_pelo(r, L("peinados_bebe")), ojos=r["ojos"], cara=rng.choice(L("caras_bebe")))
    else:
        rn = random.Random("nino:" + semilla(pers))
        rasgo_n = (tr(" y ") + rn.choice(L("rasgos_nino"))) if rn.random() * 100 < AJ("rasgo_pct") else ""
        if anios < 13:
            t = AJ.frase("frases_nino", rng=rng, altura_nino=rn.choice(L("alturas_nino")), pelo=_pelo(r), ojos=r["ojos"], cara=r["cara"], rasgo=rasgo_n)
        else:
            t = AJ.frase("frases_chico", rng=rng, altura=r["altura"], complexion=r["complexion"], pelo=_pelo(r), ojos=r["ojos"], cara=r["cara"], rasgo=rasgo_n)
    if breve:
        t = _primera(t)
    return G.resolver(t + ("" if breve or not dice else " " + " ".join(dice)), g)


def texto(p, pers, edad=None):
    """La descripción según la opción: completa, breve o nada."""
    m = modo(p)
    return "" if m == "no" else describir(pers, m == "breve", edad)


def texto_hijo(p, h):
    m = modo(p)
    if m == "no":
        return ""
    otro = None
    pid = h.get("pareja")
    if pid:
        otro = (p.persona_social(pid) if hasattr(p, "persona_social") else None) or _contacto(p, pid)
    anios = p.fam_anios(h) if hasattr(p, "fam_anios") else _num(h.get("edad"), 0)
    return describir_hijo(h, int(anios or 0), otro, m == "breve")


def _contacto(p, pid):
    r = getattr(p.j, "relaciones", {}).get(pid) if getattr(p, "j", None) is not None else None
    c = r.get("contacto") if isinstance(r, dict) else None
    return c if isinstance(c, dict) else None


AYUDA = tr("Cómo es: si es hombre o mujer, su estatura, su complexión, su pelo, sus ojos, su cara y algo que se le nota. "
           "Siempre es igual para la misma persona. En Opciones se elige completo, breve o nada.")


def opciones(lista_p):
    """La opción en Opciones, junto a la red social y la aplicación de citas (menus_opciones.py)."""
    return [lista_p("aspecto_gente", tr("Cómo es la gente: su aspecto"),
                    {"completo": tr("completo"), "breve": tr("breve"), "no": tr("no")},
                    tr("Para quien no ve: en la ficha de cada persona de tu vida social (también tu pareja), al hablar con alguien en la calle, "
                       "en los perfiles de Brava Cita y en la ficha de tus hijos hay una opción que dice cómo es. Con completo, que es lo de serie, "
                       "si es hombre o mujer, la estatura, la complexión, el pelo, los ojos, la cara y algo que se le nota, como unas pecas o unas gafas; "
                       "tus hijos, a su edad, y a veces con los ojos o el pelo de su otra madre o su otro padre. Con breve, solo si es hombre o mujer, "
                       "la estatura y el pelo. Con no, no sale. Cada persona tiene siempre el mismo aspecto, y el pelo encanece con los años."))]
