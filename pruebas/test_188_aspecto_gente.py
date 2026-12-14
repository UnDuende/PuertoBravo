"""Issue 213 (1.8.8): cómo es la gente, para quien no la ve. Hombre o mujer, estatura, pelo, ojos y cara; siempre lo
mismo para la misma persona; los de los datos, escritos a mano; los hijos, a su edad y a veces con algo de su otra madre
o su otro padre; la opción completo, breve o no."""
import json
import os
import types

from juego import aspecto_gente as A
from juego.config import OPCIONES, POR_DEFECTO

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _p(modo="completo"):
    return types.SimpleNamespace(cfg={"aspecto_gente": modo})


def test_dice_si_es_hombre_o_mujer_y_siempre_lo_mismo():
    ella = {"nombre": "Alex Ruiz", "genero": "m", "edad": 30}
    el = {"nombre": "Alex Ruiz", "genero": "h", "edad": 30}
    a, b = A.describir(ella), A.describir(el)
    assert a.startswith("Una mujer") and b.startswith("Un hombre")
    assert "[" not in a and "{" not in a and "[" not in b and "{" not in b
    assert A.describir(ella) == a                                # siempre igual
    assert "pelo" in a and "ojos" in a


def test_la_calle_y_el_movil_son_la_misma_persona():
    calle = {"nombre": "Marta", "apellido": "Soler", "genero": "m", "edad": 40}       # la ficha de la calle (charla.ficha)
    movil = {"id": "contacto_abc", "nombre": "Marta Soler", "genero": "m", "edad": 40}  # al darte su número (intimidad.py)
    assert A.describir(calle) == A.describir(movil)
    perfil = {"id": "marina", "genero": "m", "edad": 27}                                # Brava Cita y luego tu vida social
    assert A.describir(dict(perfil, perfil="marina")) == A.describir({"id": "contacto_x", "perfil": "marina", "genero": "m", "edad": 27})


def test_los_de_los_datos_traen_el_suyo_y_el_breve_es_la_primera_frase():
    with open(os.path.join(RAIZ, "data", "datos", "adultos.json"), encoding="utf-8") as f:
        personas = json.load(f)["personas"]
    with open(os.path.join(RAIZ, "data", "datos", "vida_cotidiana.json"), encoding="utf-8") as f:
        vc = json.load(f)
    todas = personas + vc["perfiles_esquiva"]
    assert all(x.get("fisico") for x in todas)
    for x in todas:
        assert A.describir(x) == x["fisico"]
        breve = A.describir(x, breve=True)
        assert breve.startswith(("Un hombre", "Una mujer")) and len(breve) < len(x["fisico"])
    assert vc["aspecto_gente"][0]["rasgo_pct"] == A.AJ("rasgo_pct")


def test_los_hijos_a_su_edad_y_con_algo_de_su_otro_padre():
    h = {"id": 7, "genero": "m"}
    assert A.describir_hijo(h, 0).startswith("Una bebé")
    assert A.describir_hijo(h, 6).startswith("Una niña")
    assert A.describir_hijo(h, 15).startswith("Una chica")
    assert A.describir_hijo(h, 25).startswith("Una mujer")
    otro = {"id": "lucia", "nombre": "Lucía", "genero": "m", "edad": 29}
    textos = [A.describir_hijo({"id": i, "genero": "h"}, 8, otro) for i in range(40)]
    assert any("de Lucía" in t for t in textos) and any("de Lucía" not in t for t in textos)


def test_las_canas_llegan_con_los_anios():
    joven = [A.rasgos({"id": "x%d" % i, "genero": "h"}, 25)["color"] for i in range(60)]
    mayor = [A.rasgos({"id": "x%d" % i, "genero": "h"}, 75)["color"] for i in range(60)]
    blancos = set(A.AJ.lista("colores_canas"))
    assert not any(c in blancos for c in joven) and sum(c in blancos for c in mayor) > 20


def test_la_opcion_completo_breve_o_no():
    assert POR_DEFECTO["aspecto_gente"] == "completo" and OPCIONES["aspecto_gente"] == ["completo", "breve", "no"]
    pers = {"id": "noa_x", "nombre": "Noa", "genero": "m", "edad": 27}
    assert A.texto(_p("no"), pers) == "" and not A.activo(_p("no"))
    assert len(A.texto(_p("breve"), pers)) < len(A.texto(_p(), pers))


def test_el_editor_la_conoce():
    from editor import esquema as E
    assert any(s[0] == "aspecto_gente" for s in E.SECCIONES)
    for clave in ("persona", "perfil_esquiva", "perfil_citas"):
        assert any(x["k"] == "fisico" for x in E.ESQUEMAS[clave]["campos"])
    claves = {x["k"] for x in E.ESQUEMAS["ajuste_aspecto_gente"]["campos"]}
    assert set(A.AJ._n) <= claves and set(A.AJ._l) <= claves
