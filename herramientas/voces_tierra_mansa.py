"""Genera con Phonon las voces de las escenas de Tierra Mansa (encargos tm01 a tm03), en español y en inglés.

    .venv\\Scripts\\python.exe herramientas\\voces_tierra_mansa.py es       las españolas, en data\\voces\\tierra_mansa_es
    .venv\\Scripts\\python.exe herramientas\\voces_tierra_mansa.py en       las inglesas, en data\\voces\\tierra_mansa_en
    ... voces_tierra_mansa.py en mas                                       repite solo las que no salieron, con más semillas
    ... voces_tierra_mansa.py reparto                                      apunta el reparto en los de adjuntos\\voces_phonon

Como las de New Calder (componentes_extra\\mod_new_calder\\voces.py): lo mismo que las voces del juego (adjuntos\\voces_phonon,
el modelo de D:\\Antigravity\\PhononAndroid\\modelo, en el procesador). El narrador suena como en el resto del juego. Las voces
del catálogo ya las llevan todas los personajes del juego, así que cada personaje de Tierra Mansa lleva una mezcla de dos que
no lleva nadie más (ni el narrador ni Encarna entran; en inglés no queda ninguna pareja de hombre libre sin una voz de
protagonista, así que el cartero lleva poco de la de uno). El texto inglés sale del catálogo (data\\idiomas\\en\\textos.json) o,
mientras no esté instalado, de traduccion\\en\\hechos\\lote_v187k_voces.json. El polaco no se puede: Phonon no tiene voces en polaco.
Cada frase se genera hasta veinte veces y se queda la que mejor entiende el reconocedor; por debajo de 0,8 no se guarda.
"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
COD = sys.argv[1] if len(sys.argv) > 1 else "es"
MAS = "mas" in sys.argv[2:]
FONO = os.path.join(RAIZ, "adjuntos", "voces_phonon")
if not os.path.isdir(FONO):                                    # en una copia de trabajo, adjuntos está en la carpeta principal
    FONO = os.path.join(r"D:\Antigravity\JuegoGTA", "adjuntos", "voces_phonon")
sys.path.insert(0, FONO)
sys.argv = [sys.argv[0], COD if COD != "reparto" else "es"]   # producir_idioma lee el idioma de aquí al importarse

import producir as P                                          # noqa: E402

HISTORIA = "tierra_mansa"
MOD = os.path.join(RAIZ, "data", "mods", f"{HISTORIA}.json")
SALIDA = os.path.join(RAIZ, "data", "voces", f"{HISTORIA}_{COD}")
INFORME = os.path.join(FONO, f"{HISTORIA}_voces_{COD}.json")
LOTE = os.path.join(RAIZ, "traduccion", "en", "hechos", "lote_v187k_voces.json")
# Cada personaje: (sexo, voz principal, la que se mezcla, cuánto pesa la segunda, por qué). El narrador, la del juego.
REPARTO = {
    "es": {
        "La señora Remedios": ("mujer", "Candela", "Rebeca", 0.5, "ganadera mayor: calmada, con autoridad tranquila; no la de Doña Remedios ni la de Marli"),
        "Fermín, el cartero": ("hombre", "Leonel", "Yael", 0.45, "cartero de pueblo: afable, con una sonrisa"),
        "Jara, la guarda del monte": ("mujer", "Rebeca", "Ximena", 0.4, "guarda del monte: asentada y cercana"),
    },
    "en": {
        "La señora Remedios": ("mujer", "Maeve", "Imogen", 0.5, "ganadera mayor: calmada; no la de Doña Remedios ni la de Marli"),
        "Fermín, el cartero": ("hombre", "Spencer", "Teddy", 0.35, "cartero de pueblo: paciente"),
        "Jara, la guarda del monte": ("mujer", "Imogen", "Lottie", 0.4, "guarda del monte: cercana"),
    },
}
SEMILLAS = tuple(range(1, 21))
if MAS:                                                        # las que no salieron: solo esas, con más semillas
    SEMILLAS = tuple(range(21, 101))
    if COD != "es":
        # Una frase inglesa con nombres españoles (Pozo Seco, La Espesura) hace que el reconocedor la tome por española
        # y la descarte aunque se oiga en inglés. En este repaso cuenta solo que lo oído se parezca al texto.
        _entender = P.entender
        P.entender = lambda pcm, sr: (_entender(pcm, sr)[0], COD)


def lineas_del_mod():
    mod = json.load(open(MOD, encoding="utf-8"))
    for m in mod.get("misiones", []):
        for k, paso in enumerate(m.get("pasos", [])):
            if paso.get("tipo") != "dialogo":
                continue
            for n, linea in enumerate(paso.get("lineas", [])):
                quien, texto = (linea.get("quien"), linea.get("texto")) if isinstance(linea, dict) else (linea[0], linea[1])
                yield m["id"], k, n, quien, texto


def catalogo_en():
    cat = {}
    if os.path.exists(LOTE):
        cat.update(json.load(open(LOTE, encoding="utf-8")))
    ruta = os.path.join(RAIZ, "data", "idiomas", COD, "textos.json")
    if os.path.exists(ruta):
        d = json.load(open(ruta, encoding="utf-8"))
        cat.update(d.get("textos", d))                         # lo instalado manda sobre el lote
    return cat


def guion():
    if COD == "es":
        for mid, k, n, quien, texto in lineas_del_mod():
            for sufijo, pj, g in P.formas(quien, texto):
                yield {"archivo": f"{mid}_{k + 1}_{n + 1}{sufijo}", "quien": quien, "texto": P.texto_para(texto, pj, g), "pj": pj, "g": g}
        return
    import producir_idioma as PI
    cat = catalogo_en()
    for mid, k, n, quien, texto in lineas_del_mod():
        t = cat.get(texto)
        if not t:
            raise SystemExit(f"Falta la traducción de: {texto}")
        for sufijo, pj, g in P.formas(quien, t):
            yield {"archivo": f"{mid}_{k + 1}_{n + 1}{sufijo}", "quien": quien, "texto": PI.texto_para(t, pj, g), "pj": pj, "g": g}


def reparto(cod):
    base = json.load(open(os.path.join(FONO, "reparto_final.json" if cod == "es" else f"reparto_{cod}.json"), encoding="utf-8"))
    por_nombre = {}
    for l in open(P.CATALOGO, encoding="utf-8"):
        v = json.loads(l)
        if v.get("language") == cod:
            por_nombre[v["name"]] = v
    r = {"protagonista": base["protagonista"], "personajes": {"Narrador": base["personajes"]["Narrador"]}}
    for quien, (sexo, a, b, parte, por_que) in REPARTO[cod].items():
        va, vb = por_nombre[a], por_nombre[b]
        assert {va["gender"], vb["gender"]} == {"female" if sexo == "mujer" else "male"}, quien
        r["personajes"][quien] = {"tipo": "mezcla", "id": va["voice_id"], "voz": f"{a} con {b}", "con_id": vb["voice_id"], "parte": parte,
                                  "sexo": sexo, "por_que": por_que}
    return r


def apuntar_reparto():
    """Apunta los de Tierra Mansa en reparto_final.json y reparto_en.json, para que nadie más coja sus parejas."""
    for cod, nombre in (("es", "reparto_final.json"), ("en", "reparto_en.json")):
        ruta = os.path.join(FONO, nombre)
        d = json.load(open(ruta, encoding="utf-8"))
        nuevos = reparto(cod)["personajes"]
        for q, e in nuevos.items():
            if q != "Narrador":
                d["personajes"][q] = dict(e, historia=HISTORIA)
        tmp = ruta + "." + str(os.getpid())
        json.dump(d, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        os.replace(tmp, ruta)
        print(nombre, "->", {q: e["voz"] for q, e in nuevos.items()})


def main():
    import ptts
    import soundfile as sf
    import producir_idioma as PI
    rep = reparto(COD)
    informe = json.load(open(INFORME, encoding="utf-8")) if os.path.exists(INFORME) else {}
    if os.environ.get("PB_HILOS"):
        ptts.set_num_threads(int(os.environ["PB_HILOS"]))
    tts = ptts.TTS(P.MODELO, lang=COD)
    puestas = set()
    lineas = list(guion())
    os.makedirs(SALIDA, exist_ok=True)
    for i, l in enumerate(lineas, 1):
        salida = os.path.join(SALIDA, l["archivo"] + ".ogg")
        ya = informe.get(l["archivo"])
        if ya and ya.get("texto") == l["texto"] and ya.get("guardada") and os.path.exists(salida):
            continue
        if l["quien"] == P.PROTA:
            clave, esp = f"prota_{l['pj']}_{l['g']}", rep["protagonista"][f"{l['pj']}_{l['g']}"]
        else:
            clave, esp = f"tm_{COD}_{l['quien']}", rep["personajes"][l["quien"]]
        if clave not in puestas:
            if esp["tipo"] == "pura":
                tts.add_voice(clave, os.path.join(P.MODELO, "voces", esp["id"] + ".safetensors"))
            else:
                P.poner_voz(tts, clave, esp, None)
            puestas.add(clave)
        if COD == "es":
            r = P.probar(tts, clave, l["texto"], semillas=SEMILLAS, basta=0.95)
        else:
            r = PI.probar(tts, clave, l["texto"], semillas=SEMILLAS, basta=0.95)
        guardada = r["nota"] >= 0.8
        if guardada:
            sf.write(salida, r["pcm"], tts.sample_rate, format="OGG", subtype="VORBIS")
        informe[l["archivo"]] = {"texto": l["texto"], "quien": l["quien"], "voz": esp["voz"], "nota": r["nota"], "oido": r["oido"],
                                 "semilla": r["semilla"], "guardada": guardada}
        json.dump(informe, open(INFORME, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
        print(f"{i}/{len(lineas)} {l['archivo']} {r['nota']} | {r['oido']}", flush=True)
    archivos = {l["archivo"] for l in lineas}
    malas = [k for k, v in informe.items() if k in archivos and not v.get("guardada")]
    print("FIN", COD, len(lineas), "frases;", len(lineas) - len(malas), "guardadas; sin guardar:", malas, flush=True)


if __name__ == "__main__":
    apuntar_reparto() if COD == "reparto" else main()
