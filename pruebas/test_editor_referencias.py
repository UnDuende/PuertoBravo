"""Cada campo del editor de mods que elige de una lista («ref» y «refs») tiene algo que elegir: un desplegable o una lista
de casillas vacía no se puede recorrer con las flechas ni configurar (aviso del foro: los sueños de una persona)."""
from editor import esquema, modelo


def test_cada_referencia_del_editor_tiene_opciones():
    cat = modelo.Catalogo()
    vacias = {}
    for nombre, esq in esquema.ESQUEMAS.items():
        for cp in esq.get("campos", []):
            if cp.get("t") in ("ref", "refs") and cp.get("ref") and not cat.opciones(cp["ref"]):
                vacias.setdefault(cp["ref"], []).append(f"{nombre}.{cp['k']}")
    assert vacias == {}, vacias


def test_los_suenos_de_una_persona_se_pueden_elegir():
    cat = modelo.Catalogo()
    ids = [i for i, _ in cat.opciones("sueno")]
    assert "bar_propio" in ids and len(ids) >= 5
    mod = modelo.Mod()
    mod.secciones["suenos"].append({"id": "sueno_del_mod", "nombre": "tener un velero"})
    assert "sueno_del_mod" in dict(cat.opciones("sueno", mod))
