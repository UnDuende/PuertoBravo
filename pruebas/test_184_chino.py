"""Idiomas (1.8.4): el chino simplificado (PR 95), que llega como componente para la 1.8.3 y viene de serie desde la 1.8.4.

Lo mismo que el ruso y el polaco: el catálogo entero y sin textos que ya no existen, los mismos huecos que el español,
la clave de delante del «=» intacta, las marcas de género con dos formas, «Dani» en latino y con algo que no sea letra a
cada lado (el juego lo busca con \\bDani\\b, y para Python un carácter chino también es letra), las letras de las teclas
en latino, ninguna orden de Windows traducida, el .bat del instalador igual que en español, los mods en chino y las
guías con las mismas etiquetas que las inglesas.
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
ENTORNO = dict(os.environ, PUERTOBRAVO_IDIOMA="zh", PYTHONIOENCODING="utf-8", SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy",
               PYGAME_HIDE_SUPPORT_PROMPT="1")


def _leer(*ruta):
    return json.load(open(os.path.join(RAIZ, *ruta), encoding="utf-8"))


def _catalogo():
    return _leer("data", "idiomas", "zh", "textos.json")["textos"]


def _huecos(t):
    return {f for _, f, _, _ in string.Formatter().parse(t) if f is not None}


def _en_chino(codigo):
    r = subprocess.run([sys.executable, "-c", codigo], cwd=RAIZ, env=ENTORNO, capture_output=True, text=True, encoding="utf-8", timeout=300)
    assert r.returncode == 0, r.stderr[-3000:]
    return r.stdout.strip().splitlines()


def test_el_chino_esta_completo_sin_textos_de_mas_y_se_reconoce():
    import fusionar
    cat = _catalogo()
    origen = _leer("traduccion", "origen.json")
    trabajo = _leer("traduccion", "zh", "zh.json")
    assert trabajo["textos"] == cat
    assert set(cat) <= set(origen), [k for k in cat if k not in origen][:5]
    try:                                                           # lo nuevo de la versión en preparación se traduce al final
        hecho = json.loads(subprocess.run(["git", "show", "HEAD:traduccion/origen.json"], cwd=RAIZ, capture_output=True,
                                          encoding="utf-8", check=True).stdout)
    except (OSError, subprocess.CalledProcessError, ValueError):
        hecho = origen
    faltan = [k for k in origen if k in hecho and not cat.get(k)]
    assert not faltan, f"{len(faltan)} textos sin traducir: {faltan[:10]}"
    assert not [k for k, v in cat.items() if fusionar.problema(k, v)]
    assert _leer("data", "idiomas", "zh", "idioma.json")["variante"] == "zh-CN"
    assert i18n.disponibles().get("zh") == "简体中文"
    assert i18n.nombre_en("zh", "es") == "chino simplificado (简体中文)" and i18n.nombre_en("zh", "zh") == "简体中文"
    if cat.get("chino simplificado") and i18n.catalogo("en").get("chino simplificado"):
        assert i18n.nombre_en("zh", "en") == i18n.catalogo("en")["chino simplificado"] + " (简体中文)"


def test_cada_traduccion_china_vale_en_el_juego():
    malos = []
    for k, v in _catalogo().items():
        if _huecos(v) - _huecos(k) - {"o", "a", "e", "os", "as", "h", "p"}:      # h y p: {h:他|她} y {p:他|她}, de los hijos y la pareja
            malos.append(("hueco", k))
        if re.findall(r"%[sd]", k.replace("%%", "")) != re.findall(r"%[sd]", v.replace("%%", "")):
            malos.append(("%", k))
        m = re.match(r"^([a-z_0-9]+)=", k)
        if m and not v.startswith(m.group(1) + "="):
            malos.append(("clave", k))
        if any("|" in b and not MARCA.fullmatch(b) for b in re.findall(r"\[[^\[\]]*\]", v)):
            malos.append(("género", k))
        if re.search(r"\bDani\b", k) and (not re.search(r"\bDani\b", v) or len(re.findall(r"\bDani\b", v)) != v.count("Dani")):
            malos.append(("Dani", k))
        if "达尼" in v and "达尼亚" not in v:
            malos.append(("Dani transcrito", k))
        if "Dani Roca" in k and "Dani Roca" not in v:
            malos.append(("Dani Roca", k))
    assert not malos, malos[:10]


def test_las_teclas_van_en_latino():
    cat = _catalogo()
    for es, letra in (("Mayúsculas O", "O"), ("Mayúsculas H", "H"), ("Mayúsculas W", "W"), ("F1", "F1"), ("F7 y F8", "F8"), ("A y D", "D"),
                      ("Control G", "G"), ("Escape", "Esc"), ("Inicio", "Home"), ("Fin", "End"), ("Tab", "Tab")):
        assert re.search(r"(?<![A-Za-z])" + letra + r"(?![a-z])", cat[es]), (es, cat[es])
    textos = "".join(v for k, v in cat.items() if re.search(r"\b(Escape|Intro|Espacio|Retroceso)\b", k))
    for mal in ("逃跑键", "介绍键", "太空", "宇宙", "后坐"):          # huida, presentación, espacio exterior, retroceso de un arma
        assert mal not in textos
    assert cat["{v}. {mod}, mantenido, más {nombre_boton}: {v2}."].startswith("{v}. ")        # la guía de teclas parte por «. »


def test_ninguna_orden_de_windows_ni_nombre_de_archivo_se_traduce():
    from marcar import es_orden_windows
    cat = _catalogo()
    assert not [k for k in cat if es_orden_windows(k)]
    archivo = re.compile(r"[\w\-]+\.(?:exe|bat|json|txt|log|zip|conf|pbm)\b")
    assert not [k for k, v in cat.items() if any(a not in v for a in archivo.findall(k))]
    temas = [k for k in cat if "trabajo_duro" in k]                    # los nombres internos de los temas, en latino
    assert temas and all("tiempo" in cat[k] and "trabajo_duro" in cat[k] for k in temas)


def test_el_instalador_no_traduce_nada_de_windows(tmp_path):
    from juego import actualizador as A
    textos = {}
    antiguo = os.environ.get("PUERTOBRAVO_IDIOMA")
    try:
        for cod in ("es", "zh"):
            os.environ["PUERTOBRAVO_IDIOMA"] = cod
            i18n.cargar(cod)
            assert i18n.actual() == cod
            prog, nueva = tmp_path / cod / "prog", tmp_path / cod / "actualizacion" / "nueva"
            prog.mkdir(parents=True)
            nueva.mkdir(parents=True)
            (nueva / "PuertoBravo.exe").write_bytes(b"exe")
            bat = A.escribir_instalador(str(nueva), str(prog), pid=1, version="1.8.4")
            textos[cod] = open(bat, encoding="utf-8").read().replace(str(tmp_path / cod), "<RAIZ>")
    finally:
        if antiguo is None:
            os.environ.pop("PUERTOBRAVO_IDIOMA", None)
        else:
            os.environ["PUERTOBRAVO_IDIOMA"] = antiguo
        i18n.cargar("es")
    assert textos["zh"] == textos["es"]


def test_el_juego_arranca_en_chino_y_abre_sus_guias():
    assert _en_chino(
        "from juego import i18n, mundo\n"
        "d = mundo.cargar_datos()\n"
        "print(i18n.actual()); print(i18n.tr('Opciones')); print(i18n.tr('Dani'))\n"
        "print(all(i18n.doc(g).endswith('_zh.html') for g in " + repr(GUIAS) + "))\n"
        "print(i18n.doc('novedades').endswith('novedades_zh.html'))\n"
        "from juego import menus_juego\n"
        "print('zh' in i18n.disponibles())\n"
    ) == ["zh", "选项", "Dani", "True", "True", "True"]


def test_las_novedades_en_chino_estan_y_al_dia():
    """Desde la 1.8.5 (PR 104) las novedades se escriben también en chino, y el juego en chino las lee en chino. Llevan
    la misma última versión que las españolas, con el mismo número de puntos."""
    zh = open(os.path.join(RAIZ, "data", "docs", "novedades_zh.html"), encoding="utf-8").read()
    es = open(os.path.join(RAIZ, "data", "docs", "novedades_es.html"), encoding="utf-8").read()

    def ultima(t):
        return re.search(r"<h2>[^<]*?(\d+\.\d+\.\d+)</h2>", t).group(1)

    def puntos(t):
        return t.split("<h2>")[1].count("<li>")
    assert ultima(zh) == ultima(es)
    assert puntos(zh) == puntos(es), "lo nuevo de la última versión, igual en chino que en español"
    assert "达尼" not in zh.replace("达尼亚", "")


def test_las_novedades_en_vietnamita_y_en_ingles_van_al_dia():
    """Desde la 1.8.9 (issue 157) las novedades se escriben también en vietnamita: la última versión, con los mismos puntos."""
    def primero(cod):
        t = open(os.path.join(RAIZ, "data", "docs", f"novedades_{cod}.html"), encoding="utf-8").read().split("<h2>")[1]
        return re.search(r"(\d+\.\d+\.\d+)</h2>", t).group(1), t.count("<li>")
    for cod in ("en", "vi"):
        assert primero(cod) == primero("es"), cod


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
        texto = open(os.path.join(docs, f"{guia}_zh.html"), encoding="utf-8").read()
        traducido.feed(GENERADOS.sub("", texto))
        assert 'lang="zh-CN"' in texto
        assert original.etiquetas == traducido.etiquetas, guia
        assert "达尼" not in texto.replace("达尼亚", "")
        for href in traducido.enlaces:
            if ":" in href or href.startswith("//"):
                continue
            archivo, _, fragmento = href.partition("#")
            destino = os.path.join(docs, archivo) if archivo else os.path.join(docs, f"{guia}_zh.html")
            assert os.path.isfile(destino), (guia, href)
            if fragmento:
                d = _Documento()
                d.feed(open(destino, encoding="utf-8").read())
                assert fragmento in d.ids, (guia, href)
    for guia, marca in (("manual", "TECLAS"), ("servidor", "ORDENES"), ("servidor", "OPCIONES")):
        assert f"<!-- {marca}:INICIO -->" in open(os.path.join(docs, f"{guia}_zh.html"), encoding="utf-8").read(), (guia, marca)
    from herramientas import preparar_carpeta_servidor as carpeta
    assert carpeta.guia_al_dia(os.path.join(docs, "servidor_zh.html"))


def test_los_mods_estan_en_chino():
    for mod in ("marisma_negra", "el_diablo", "new_calder", "rocaviva"):
        spec = _leer("componentes_extra", f"mod_{mod}", "componente.json")
        assert spec["nombres"].get("zh") and spec["descripciones"].get("zh")
        assert {"origen": f"../../traduccion/zh/mods/{mod}.json", "destino": f"data/idiomas/zh/mods/{mod}.json"} in spec["archivos"]
        zh = _leer("traduccion", "zh", "mods", f"{mod}.json")["textos"]
        en = _leer("traduccion", "en", "mods", f"{mod}.json")["textos"]
        try:                                                       # lo nuevo de la versión en preparación se traduce al final
            hecho = json.loads(subprocess.run(["git", "show", f"HEAD:traduccion/en/mods/{mod}.json"], cwd=RAIZ, capture_output=True,
                                              encoding="utf-8", check=True).stdout)["textos"]
        except (OSError, subprocess.CalledProcessError, ValueError, KeyError):
            hecho = en
        assert list(zh) == [k for k in en if k in zh] and not [k for k in en if k in hecho and k not in zh]
        for es, v in zh.items():
            assert v.strip() and not (_huecos(v) - _huecos(es) - {"h", "p"}), es
            assert not re.search(r"\bDani\b", es) or len(re.findall(r"\bDani\b", v)) == v.count("Dani") >= 1, es
    for pack in ("sonidos_genny", "sonidos_modelado_fisico", "sonidos_alquimia"):
        spec = _leer("componentes_extra", pack, "componente.json")
        assert spec["nombres"].get("zh") and spec["descripciones"].get("zh")
    assert not os.path.exists(os.path.join(RAIZ, "data", "idiomas", "zh", "mods"))         # llegan con el componente de cada mod


def test_las_palabras_del_editor_estan_todas():
    en = {k for k in _leer("data", "idiomas", "en", "palabras.json") if not k.startswith("_")}
    zh = {k: v for k, v in _leer("data", "idiomas", "zh", "palabras.json").items() if not k.startswith("_")}
    assert set(zh) == en and all(isinstance(v, str) and v.strip() for v in zh.values())
