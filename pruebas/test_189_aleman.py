"""Idiomas (1.8.9): el alemán (PR 259), de serie desde la 1.8.9.

Lo mismo que el chino y el polaco: el catálogo entero y sin textos que ya no existen, los mismos huecos que el español,
la clave de delante del «=» intacta, las marcas de género con dos formas, «Dani» sin transcribir, las teclas con sus
nombres de teclado (Umschalt, Strg, Enter, Pos 1), ninguna orden de Windows traducida, el .bat del instalador igual que
en español, los mods en alemán, las guías con las mismas etiquetas que las inglesas y las voces de las escenas. Las
novedades no se traducen: con el juego en alemán se leen en inglés, como en los demás idiomas de la comunidad.
"""
from html.parser import HTMLParser
import json
import os
import re
import string
import subprocess
import sys

from juego import i18n

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas", "i18n"))
MARCA = re.compile(r"\[([^\[\]|]*)\|([^\[\]|]*)\]")
GUIAS = ("manual", "teclas", "cambiar_sonidos", "editor_mods", "servidor")
GENERADOS = re.compile(r"<!-- (TECLAS|ORDENES|OPCIONES):INICIO -->.*?<!-- \1:FIN -->", re.S)       # los rehace la compilación
ENTORNO = dict(os.environ, PUERTOBRAVO_IDIOMA="de", PYTHONIOENCODING="utf-8", SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy",
               PYGAME_HIDE_SUPPORT_PROMPT="1")


def _leer(*ruta):
    return json.load(open(os.path.join(RAIZ, *ruta), encoding="utf-8"))


def _catalogo():
    return _leer("data", "idiomas", "de", "textos.json")["textos"]


def _huecos(t):
    return {f for _, f, _, _ in string.Formatter().parse(t) if f is not None}


def _en_aleman(codigo):
    r = subprocess.run([sys.executable, "-c", codigo], cwd=RAIZ, env=ENTORNO, capture_output=True, text=True, encoding="utf-8", timeout=300)
    assert r.returncode == 0, r.stderr[-3000:]
    return r.stdout.strip().splitlines()


def test_el_aleman_esta_completo_sin_textos_de_mas_y_se_reconoce():
    import fusionar
    cat = _catalogo()
    origen = _leer("traduccion", "origen.json")
    assert _leer("traduccion", "de", "de.json")["textos"] == cat
    assert set(cat) <= set(origen), [k for k in cat if k not in origen][:5]
    try:                                                           # lo nuevo de la versión en preparación se traduce al final
        hecho = json.loads(subprocess.run(["git", "show", "HEAD:traduccion/origen.json"], cwd=RAIZ, capture_output=True,
                                          encoding="utf-8", check=True).stdout)
    except (OSError, subprocess.CalledProcessError, ValueError):
        hecho = origen
    faltan = [k for k in origen if k in hecho and not cat.get(k)]
    assert not faltan, f"{len(faltan)} textos sin traducir: {faltan[:10]}"
    sin_articulo = {"el ", "la ", "a la "}        # el alemán no dice estos artículos sueltos: queda el espacio («rechts», «Knopf A»)
    assert all(cat[k] == " " for k in sin_articulo)
    assert not [k for k, v in cat.items() if fusionar.problema(k, v) and k not in sin_articulo]
    assert _leer("data", "idiomas", "de", "idioma.json")["variante"] == "de-DE"
    assert i18n.disponibles().get("de") == "Deutsch"
    assert i18n.nombre_en("de", "es") == "alemán (Deutsch)" and i18n.nombre_en("de", "de") == "Deutsch"
    assert i18n.nombre_en("de", "en") == i18n.catalogo("en")["alemán"] + " (Deutsch)"


def test_cada_traduccion_alemana_vale_en_el_juego():
    malos = []
    for k, v in _catalogo().items():
        if _huecos(v) - _huecos(k) - {"o", "a", "e", "os", "as", "h", "p"}:      # h y p: {h:er|sie} y {p:er|sie}, de los hijos y la pareja
            malos.append(("hueco", k))
        if re.findall(r"%[sd]", k.replace("%%", "")) != re.findall(r"%[sd]", v.replace("%%", "")):
            malos.append(("%", k))
        m = re.match(r"^([a-z_0-9]+)=", k)
        if m and not v.startswith(m.group(1) + "="):
            malos.append(("clave", k))
        if any("|" in b and not MARCA.fullmatch(b) for b in re.findall(r"\[[^\[\]]*\]", v)):
            malos.append(("género", k))
        if re.search(r"\bDani\b", k) and not re.search(r"\bDani\b", v):
            malos.append(("Dani", k))
        if re.search(r"<[^<>{}]{1,15}>", v) and "<" not in k:                # restos de las herramientas de quien traduce («<leer>»)
            malos.append(("marca", k))
        if re.search(r"\bIntro\b", k) and re.search(r"\bEingabe\b", v):       # la tecla es Enter, como en el resto del juego
            malos.append(("Enter", k))
    assert not malos, malos[:10]


def test_las_teclas_van_con_sus_nombres_de_teclado():
    cat = _catalogo()
    for es, sale in (("Mayúsculas O", "Umschalt O"), ("Mayúsculas H", "Umschalt H"), ("F1", "F1"), ("F7 y F8", "F8"), ("A y D", "D"),
                     ("Control G", "Strg G"), ("Escape", "Escape"), ("Intro", "Enter"), ("Inicio", "Pos 1"), ("Fin", "Ende"), ("Tab", "Tab")):
        assert re.search(r"(?<![A-Za-z])" + re.escape(sale) + r"(?![a-z])", cat[es]), (es, cat[es])
    textos = "".join(v for k, v in cat.items() if re.search(r"\b(Escape|Intro|Espacio|Retroceso)\b", k))
    for mal in ("Einführung", "Weltraum", "Rückstoß"):          # presentación, espacio exterior, retroceso de un arma
        assert mal not in textos
    assert cat["{v}. {mod}, mantenido, más {nombre_boton}: {v2}."].startswith("{v}. ")        # la guía de teclas parte por «. »


def test_la_ayuda_de_teclas_clasifica_igual_que_en_ingles():
    """Las teclas de la ayuda se clasifican por la tecla que nombran: «Pfeil auf», «Ende» y «Strg» tienen que caer en la
    misma subcategoría que en inglés, o la guía de teclas alemana sale con otro orden."""
    codigo = ("from juego import ayuda_teclas as T\n"
              "for titulo, _q, dentro in T.por_categorias({'teclas': {}}, ('general', 'pie', 'coche')):\n"
              "    print(len(dentro))\n")
    r = subprocess.run([sys.executable, "-c", codigo], cwd=RAIZ, env=dict(ENTORNO, PUERTOBRAVO_IDIOMA="en"), capture_output=True,
                       text=True, encoding="utf-8", timeout=300)
    assert r.returncode == 0, r.stderr[-3000:]
    assert _en_aleman(codigo) == r.stdout.strip().splitlines()


def test_ninguna_orden_de_windows_ni_nombre_de_archivo_se_traduce():
    from marcar import es_orden_windows
    cat = _catalogo()
    assert not [k for k in cat if es_orden_windows(k)]
    archivo = re.compile(r"[\w\-]+\.(?:exe|bat|json|txt|log|zip|conf|pbm)\b")
    assert not [k for k, v in cat.items() if any(a not in v for a in archivo.findall(k))]
    temas = [k for k in cat if "trabajo_duro" in k]                    # los nombres internos de los temas, sin traducir
    assert temas and all("tiempo" in cat[k] and "trabajo_duro" in cat[k] for k in temas)


def test_el_instalador_no_traduce_nada_de_windows(tmp_path):
    from juego import actualizador as A
    textos = {}
    antiguo = os.environ.get("PUERTOBRAVO_IDIOMA")
    try:
        for cod in ("es", "de"):
            os.environ["PUERTOBRAVO_IDIOMA"] = cod
            i18n.cargar(cod)
            assert i18n.actual() == cod
            prog, nueva = tmp_path / cod / "prog", tmp_path / cod / "actualizacion" / "nueva"
            prog.mkdir(parents=True)
            nueva.mkdir(parents=True)
            (nueva / "PuertoBravo.exe").write_bytes(b"exe")
            bat = A.escribir_instalador(str(nueva), str(prog), pid=1, version="1.8.9")
            textos[cod] = open(bat, encoding="utf-8").read().replace(str(tmp_path / cod), "<RAIZ>")
    finally:
        if antiguo is None:
            os.environ.pop("PUERTOBRAVO_IDIOMA", None)
        else:
            os.environ["PUERTOBRAVO_IDIOMA"] = antiguo
        i18n.cargar("es")
    assert textos["de"] == textos["es"]


def test_el_juego_arranca_en_aleman_abre_sus_guias_y_las_novedades_en_ingles():
    assert _en_aleman(
        "from juego import i18n, mundo\n"
        "d = mundo.cargar_datos()\n"
        "print(i18n.actual()); print(i18n.tr('Opciones')); print(i18n.tr('Dani'))\n"
        "print(all(i18n.doc(g).endswith('_de.html') for g in " + repr(GUIAS) + "))\n"
        "print(i18n.doc('novedades').endswith('novedades_en.html'))\n"
        "print('de' in i18n.disponibles())\n"
    ) == ["de", "Optionen", "Dani", "True", "True", "True"]
    assert not os.path.exists(os.path.join(RAIZ, "data", "docs", "novedades_de.html"))


class _Documento(HTMLParser):
    def __init__(self):
        super().__init__()
        self.etiquetas, self.enlaces, self.ids = [], [], set()

    def handle_starttag(self, tag, attrs):
        self.etiquetas.append(("", tag))
        a = dict(attrs)
        if "href" in a:
            self.enlaces.append(a["href"])
        if "id" in a:
            self.ids.add(a["id"])

    def handle_endtag(self, tag):
        self.etiquetas.append(("/", tag))


def test_las_guias_tienen_las_mismas_etiquetas_que_las_inglesas():
    """Lo escrito a mano, etiqueta por etiqueta; los apartados que se generan (teclas, órdenes y opciones del servidor)
    los rehace la compilación en cada idioma, y se comprueba que estén al día con guia_al_dia."""
    docs = os.path.join(RAIZ, "data", "docs")
    for guia in GUIAS:
        original, traducido = _Documento(), _Documento()
        original.feed(GENERADOS.sub("", open(os.path.join(docs, f"{guia}_en.html"), encoding="utf-8").read()))
        texto = open(os.path.join(docs, f"{guia}_de.html"), encoding="utf-8").read()
        traducido.feed(GENERADOS.sub("", texto))
        assert 'lang="de"' in texto
        assert original.etiquetas == traducido.etiquetas, guia
        assert not re.search(r"<script|javascript:", texto, re.I), guia
        for href in traducido.enlaces:
            if ":" in href or href.startswith("//"):
                assert href.startswith(("https://github.com/hxebolax/", "https://comunidad.nvda.es/")), (guia, href)
                continue
            archivo, _, fragmento = href.partition("#")
            destino = os.path.join(docs, archivo) if archivo else os.path.join(docs, f"{guia}_de.html")
            assert os.path.isfile(destino), (guia, href)
            if fragmento:
                d = _Documento()
                d.feed(open(destino, encoding="utf-8").read())
                assert fragmento in d.ids, (guia, href)
    for guia, marca in (("manual", "TECLAS"), ("servidor", "ORDENES"), ("servidor", "OPCIONES")):
        assert f"<!-- {marca}:INICIO -->" in open(os.path.join(docs, f"{guia}_de.html"), encoding="utf-8").read(), (guia, marca)
    from herramientas import preparar_carpeta_servidor as carpeta
    assert carpeta.guia_al_dia(os.path.join(docs, "servidor_de.html"))


def test_los_mods_estan_en_aleman():
    for mod in ("marisma_negra", "el_diablo", "new_calder", "rocaviva"):
        spec = _leer("componentes_extra", f"mod_{mod}", "componente.json")
        assert spec["nombres"].get("de") and spec["descripciones"].get("de")
        assert {"origen": f"../../traduccion/de/mods/{mod}.json", "destino": f"data/idiomas/de/mods/{mod}.json"} in spec["archivos"]
        de = _leer("traduccion", "de", "mods", f"{mod}.json")["textos"]
        en = _leer("traduccion", "en", "mods", f"{mod}.json")["textos"]
        assert list(de) == [k for k in en if k in de] and not [k for k in en if k not in de]
        for es, v in de.items():
            assert v.strip() and not (_huecos(v) - _huecos(es) - {"h", "p"}), es
            assert not re.search(r"\bDani\b", es) or re.search(r"\bDani\b", v), es
    for pack in ("sonidos_genny", "sonidos_modelado_fisico", "sonidos_alquimia"):
        spec = _leer("componentes_extra", pack, "componente.json")
        assert spec["nombres"].get("de") and spec["descripciones"].get("de")
    assert not os.path.exists(os.path.join(RAIZ, "data", "idiomas", "de", "mods"))         # llegan con el componente de cada mod


def test_las_voces_alemanas_estan_y_viajan_con_su_componente():
    voces = os.path.join(RAIZ, "data", "voces")
    principal = os.listdir(os.path.join(voces, "historia_principal_de"))
    assert len(principal) > 900 and "m01_1_1.ogg" in principal and "m01_1_1@alex.ogg" in principal
    for d in os.listdir(voces):
        if d.endswith("_de"):
            for f in os.listdir(os.path.join(voces, d)):
                assert f.endswith(".ogg"), (d, f)
                with open(os.path.join(voces, d, f), "rb") as a:
                    assert a.read(4) == b"OggS", (d, f)
    for mod in ("el_diablo", "new_calder", "rocaviva"):
        spec = _leer("componentes_extra", f"mod_{mod}", "componente.json")
        assert any(a.get("destino") == f"data/voces/{mod}_de" for a in spec["archivos"]), mod
    sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
    import publicar_componentes as PC
    ids = {c[0]: c[3] for c in PC.definir(RAIZ)}
    assert "idioma-de" in ids and "voces-de" in ids
    assert any(a.startswith("data/voces/historia_principal_de/") for a in ids["voces-de"])
    assert "data/docs/manual_de.html" in ids["idioma-de"]


def test_las_palabras_del_editor_y_el_leeme():
    en = {k for k in _leer("data", "idiomas", "en", "palabras.json") if not k.startswith("_")}
    de = {k: v for k, v in _leer("data", "idiomas", "de", "palabras.json").items() if not k.startswith("_")}
    assert set(de) == en and all(isinstance(v, str) and v.strip() for v in de.values())
    from juego import VERSION
    leeme = open(os.path.join(RAIZ, "README_de.txt"), encoding="utf-8").read().splitlines()
    assert VERSION in leeme[1] and "Deutsch" in leeme[1]
