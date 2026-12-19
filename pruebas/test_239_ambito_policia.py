"""El ámbito (mapas, épocas, perfil y sustituir) vale también para las secciones de la policía.

esquema_policia_equipo añade las secciones policia_equipo, policia_academia y policia_dureza, que el juego elige por
localidad, época y perfil (ambito.secciones_con_ambito) como las demás tablas de ajustes. Si su esquema se aplica después
de esquema_ambito, esas tres secciones se quedan sin los campos de «Dónde vale»: el editor los toma por desconocidos, los
guarda en «_extra» y avisa de que el juego no los usa, y campos_mods.sin_uso los da por no usados al cargar el mod.
"""
from editor import esquema_ambito
from editor.esquema import ESQUEMAS, SECCIONES
from juego import ambito, campos_mods

POLICIA = {"policia_equipo": "ajuste_policia_equipo", "policia_academia": "ajuste_policia_academia", "policia_dureza": "ajuste_policia_dureza"}
CAMPOS_DE_AMBITO = ("mapas", "epocas", "perfil", "sustituir")


def test_las_secciones_de_la_policia_estan_entre_las_del_ambito():
    con_ambito = esquema_ambito.secciones_con_ambito()
    esquemas = {clave: esq for clave, _, esq in SECCIONES}
    for clave, esq in POLICIA.items():
        assert clave in con_ambito, clave
        assert esquemas[clave] == esq


def test_toda_seccion_con_ambito_tiene_sus_campos_en_el_esquema():
    esquemas = {clave: esq for clave, _, esq in SECCIONES}
    faltan = []
    for clave, esq in esquemas.items():
        if clave not in esquema_ambito.secciones_con_ambito() or esq not in ESQUEMAS:
            continue
        tiene = {cp["k"] for cp in list(ESQUEMAS[esq]["campos"]) + list(ESQUEMAS[esq].get("ambito") or [])}
        faltan += [(clave, k) for k in CAMPOS_DE_AMBITO if k not in tiene]
    assert not faltan, faltan


def test_el_editor_guarda_el_ambito_de_la_policia_como_campo_de_la_seccion():
    from editor import modelo
    mod = modelo.Mod.desde_crudo({"info": {"nombre": "Prueba", "version": "1.0"},
                                  "policia_equipo": [{"id": "general", "perfil": "local", "mapas": ["aqui"], "rendicion_espera": 12}]})
    d = mod.secciones["policia_equipo"][0]
    assert d.get("perfil") == "local" and d.get("mapas") == ["aqui"]
    assert not {"perfil", "mapas"} & set(d.get("_extra") or {})


def test_campos_mods_no_da_por_no_usado_el_ambito_de_la_policia(monkeypatch):
    monkeypatch.delitem(campos_mods._ESQ, "esq", raising=False)   # que vuelva a leer los esquemas, por si otra prueba los dejó leídos
    monkeypatch.delitem(campos_mods._ESQ, "sec", raising=False)
    mod = {"policia_equipo": [{"id": "general", "perfil": "local", "rendicion_espera": 12, "campo_raro": 1}]}
    avisos = campos_mods.sin_uso("prueba", mod)
    assert len(avisos) == 1 and "campo_raro" in avisos[0] and "perfil" not in avisos[0], avisos


def test_el_juego_elige_la_policia_segun_la_localidad():
    lista = [{"id": "general", "rendicion_espera": 20},
             {"id": "general", "mapas": ["otra"], "rendicion_espera": 5},
             {"id": "general", "mapas": ["aqui"], "rendicion_espera": 12}]
    assert ambito.resolver(lista, "aqui", None, None)[0]["rendicion_espera"] == 12
    assert ambito.resolver(lista, "ninguna", None, None)[0]["rendicion_espera"] == 20