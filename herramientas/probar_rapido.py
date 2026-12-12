"""Lanza la batería de pruebas repartida entre varios procesos de pytest a la vez, y al final dice el resultado de todas juntas.

    .venv\\Scripts\\python.exe herramientas\\probar_rapido.py                          toda la batería
    .venv\\Scripts\\python.exe herramientas\\probar_rapido.py pruebas\\test_mando.py     solo esos archivos (o carpetas, o pruebas sueltas con ::)
    .venv\\Scripts\\python.exe herramientas\\probar_rapido.py -k taller               solo las pruebas cuyo nombre case con la expresión
    .venv\\Scripts\\python.exe herramientas\\probar_rapido.py -n 8                    con 8 procesos (de serie, los núcleos menos dos)
    .venv\\Scripts\\python.exe herramientas\\probar_rapido.py -- -x --tb=long         lo que va tras «--» se pasa tal cual a cada pytest

Cómo reparte: cada archivo de prueba va a un proceso; los que tardan mucho se parten en trozos seguidos para que ninguno se quede
solo al final. Empiezan primero los más largos. Lo que tarda cada prueba se apunta en pruebas/duraciones.json tras cada pasada,
para repartir mejor la siguiente; un archivo nuevo, sin dato, va con una estimación.

Cada proceso lleva PUERTOBRAVO_PRUEBAS_ID con su número: las pruebas lo usan para tener sus propias carpetas (partidas, opciones...)
y no pisarse unas a otras (pruebas/conftest.py). Sin esa variable, pytest en serie funciona igual que siempre.

Sale con código 0 si todo ha pasado y con 1 si algo ha fallado o no se ha podido ejecutar. Un pytest que termina con un
código distinto de cero sin ninguna prueba fallida (se cae el intérprete al cerrar, un error al recoger...) cuenta como
fallo, con su salida. Al final se nombran las pruebas omitidas, con su motivo, para que ninguna se salte sin que se vea.
"""
import argparse
import json
import math
import os
import queue
import statistics
import subprocess
import sys
import tempfile
import threading
import time
import xml.etree.ElementTree as ET

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRUEBAS = os.path.join(RAIZ, "pruebas")
DURACIONES = os.path.join(PRUEBAS, "duraciones.json")
VAR_ID = "PUERTOBRAVO_PRUEBAS_ID"
VAR_TROZO = "PUERTOBRAVO_PRUEBAS_TROZO"        # «k/m»: este proceso ejecuta el trozo k de m de su archivo
ARRANQUE = 4.0                                 # lo que tarda un pytest en arrancar e importar el juego, si aún no se ha medido
SIN_DATO = 20.0                                # lo que se supone que tarda un archivo nuevo, si no hay nada medido


# ------------------------------------------------------------------ duraciones
def leer_duraciones():
    try:
        with open(DURACIONES, encoding="utf-8") as f:
            d = json.load(f)
        if isinstance(d, dict):
            return {"arranque": float(d.get("arranque", ARRANQUE)), "archivos": dict(d.get("archivos", {})), "pruebas": dict(d.get("pruebas", {}))}
    except (OSError, ValueError, TypeError):
        pass
    return {"arranque": ARRANQUE, "archivos": {}, "pruebas": {}}


def guardar_duraciones(d):
    d = {"arranque": round(d["arranque"], 2),
         "archivos": {k: round(v, 2) for k, v in sorted(d["archivos"].items())},
         "pruebas": {k: round(v, 3) for k, v in sorted(d["pruebas"].items())}}
    tmp = DURACIONES + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write("\n")
    os.replace(tmp, DURACIONES)


def _archivo_de(nodeid):
    return nodeid.split("::", 1)[0]


# ------------------------------------------------------------------ trozos (plugin de pytest: -p herramientas.probar_rapido)
def pytest_collection_modifyitems(session, config, items):
    """En un proceso lanzado con PUERTOBRAVO_PRUEBAS_TROZO=k/m, se queda solo con su trozo: las pruebas del archivo, en su orden,
    se cortan en m tramos seguidos de duración parecida. Todos los procesos recogen lo mismo y cortan igual, así que entre todos
    ejecutan cada prueba una vez y solo una."""
    trozo = os.environ.get(VAR_TROZO)
    if not trozo or not items:
        return
    k, m = (int(x) for x in trozo.split("/"))
    tiempos = leer_duraciones()["pruebas"]
    conocidos = [tiempos[i.nodeid] for i in items if i.nodeid in tiempos]
    media = statistics.mean(conocidos) if conocidos else 1.0
    pesos = [tiempos.get(i.nodeid, media) + 0.001 for i in items]
    total = sum(pesos)
    quedan, fuera, acum = [], [], 0.0
    for item, peso in zip(items, pesos):
        centro = (acum + peso / 2) / total
        acum += peso
        (quedan if min(m - 1, int(centro * m)) == k - 1 else fuera).append(item)
    if fuera:
        config.hook.pytest_deselected(items=fuera)
        items[:] = quedan


pytest_collection_modifyitems.trylast = True     # después de -k y de las marcas


# ------------------------------------------------------------------ qué se ejecuta
def recoger_objetivos(rutas):
    """Devuelve [(archivo relativo a la raíz, [nodeids sueltos] o None si va entero)]."""
    archivos = {}
    if not rutas:
        rutas = [PRUEBAS]
    for r in rutas:
        ruta, _, resto = r.partition("::")
        ruta = os.path.relpath(os.path.abspath(ruta), RAIZ).replace("\\", "/")
        if os.path.isdir(os.path.join(RAIZ, ruta)):
            for base, dirs, nombres in os.walk(os.path.join(RAIZ, ruta)):
                dirs[:] = [d for d in dirs if d != "__pycache__"]
                for n in sorted(nombres):
                    if n.startswith("test_") and n.endswith(".py"):
                        archivos.setdefault(os.path.relpath(os.path.join(base, n), RAIZ).replace("\\", "/"), None)
        elif os.path.isfile(os.path.join(RAIZ, ruta)):
            if resto:
                actual = archivos.setdefault(ruta, [])
                if actual is not None:
                    actual.append(ruta + "::" + resto)
            else:
                archivos[ruta] = None
        else:
            print(f"No existe: {r}")
            sys.exit(2)
    return sorted(archivos.items())


def estimar(archivo, dur):
    propias = [v for k, v in dur["pruebas"].items() if _archivo_de(k) == archivo]
    if propias:
        return sum(propias) + dur["arranque"]
    if archivo in dur["archivos"]:
        return dur["archivos"][archivo]
    medidos = list(dur["archivos"].values())
    return statistics.median(medidos) if medidos else SIN_DATO


def preparar_trabajos(objetivos, dur, procesos, filtrado):
    """Cada trabajo: (estimación, archivo, nodeids o None, trozo «k/m» o None). Los más largos se parten."""
    est = {a: estimar(a, dur) for a, _ in objetivos}
    total = sum(est.values())
    objetivo = max(total / max(1, procesos), 30.0)       # lo que debería tardar cada proceso si el reparto fuese perfecto
    cuantas = {}
    for nodeid in dur["pruebas"]:
        cuantas[_archivo_de(nodeid)] = cuantas.get(_archivo_de(nodeid), 0) + 1
    trabajos = []
    for archivo, sueltos in objetivos:
        e = est[archivo]
        partes = 1
        # solo se parte lo que ya se ha medido prueba a prueba, y nunca en más trozos que pruebas tiene
        if sueltos is None and not filtrado and e > objetivo * 0.75 and cuantas.get(archivo, 0) > 1:
            partes = min(procesos, cuantas[archivo], math.ceil(e / (objetivo * 0.6)))
        if partes <= 1:
            trabajos.append((e, archivo, sueltos, None))
        else:
            for k in range(1, partes + 1):
                trabajos.append((e / partes + dur["arranque"], archivo, None, f"{k}/{partes}"))
    trabajos.sort(key=lambda t: -t[0])
    return trabajos


# ------------------------------------------------------------------ ejecución
PREPARAR = """
import os, shutil, sys
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
os.environ.setdefault("PUERTOBRAVO_IDIOMA", "es")
sys.path.insert(0, sys.argv[1])
from juego import menus_juego, menus_partidas, rutas
menus_partidas.CARPETA = "partidas_pruebas_preparar"             # la carpeta de partidas vive en menus_partidas (issue 102)
from juego.app import App
a = App(pruebas=True)
a.radio.cancelar(); a.ambiente.cancelar(); a.mez.cerrar()
shutil.rmtree(rutas.data(menus_partidas.CARPETA), ignore_errors=True)
"""


def preparar():
    """Lo mismo que hace la primera prueba de una pasada en serie: abrir el juego una vez, que deja al día en data los
    sonidos de serie y sus niveles si el código los ha cambiado. Así no los rehace cada proceso en su copia (medio minuto)."""
    entorno = {k: v for k, v in os.environ.items() if k not in (VAR_ID, VAR_TROZO, "PUERTOBRAVO_PRUEBAS_DATA")}
    p = subprocess.run([sys.executable, "-c", PREPARAR, RAIZ], cwd=RAIZ, env=entorno, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       encoding="utf-8", errors="replace")
    if p.returncode:
        print("Aviso: no se ha podido abrir el juego para preparar los sonidos; cada proceso los preparará por su cuenta.")
        print("\n".join(p.stdout.strip().splitlines()[-15:]))


def limpiar_datos(prefijo):
    """Quita las data de prueba que hayan quedado de los procesos de esta pasada (pruebas/datos_por_proceso.py)."""
    sys.path.insert(0, PRUEBAS)
    try:
        import datos_por_proceso
    finally:
        sys.path.remove(PRUEBAS)
    try:
        nombres = os.listdir(datos_por_proceso.RAIZ_TEMPORAL)
    except OSError:
        return
    for n in nombres:
        if n.startswith(prefijo):
            datos_por_proceso.borrar(os.path.join(datos_por_proceso.RAIZ_TEMPORAL, n))


EN_MARCHA = set()                # los pytest que están corriendo: si se interrumpe el lanzador, se paran


def parar_todos():
    for p in list(EN_MARCHA):
        try:
            if os.name == "nt":          # /T: también lo que haya lanzado ese pytest (servidores, la ronda en inglés...)
                subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
            else:
                p.kill()
        except OSError:
            pass


class Resultado:
    def __init__(self, archivo, trozo):
        self.archivo, self.trozo = archivo, trozo
        self.pasadas, self.fallidas, self.omitidas = 0, [], []      # omitidas: [(nodeid, motivo)]
        self.tiempos = {}            # nodeid -> segundos
        self.segundos = 0.0
        self.salida = ""
        self.codigo = 0
        self.colgada = False         # pasó del límite de tiempo y se paró (LIMITE_MIN)


LIMITE_MIN = 60      # minutos que puede tardar un archivo (o un trozo) antes de darlo por colgado; --limite lo cambia


def _parar_arbol(p):
    """Para un pytest colgado y lo que haya lanzado él (servidores de prueba, hilos de sonido en otro proceso)."""
    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            p.kill()
    except OSError:
        pass


def _nodeid(caso):
    clase, nombre = caso.get("classname", ""), caso.get("name", "")
    partes = clase.split(".")
    # classname «pruebas.test_x» o «pruebas.test_x.Clase»: el archivo es lo que existe en disco
    for corte in range(len(partes), 0, -1):
        ruta = "/".join(partes[:corte]) + ".py"
        if os.path.isfile(os.path.join(RAIZ, ruta)):
            return "::".join([ruta] + partes[corte:] + [nombre])
    return clase + "::" + nombre


def leer_junit(ruta, res):
    # una prueba puede salir más de una vez (pasa, pero falla al recoger lo de después): cuenta una vez, y como fallida
    casos = {}
    for caso in ET.parse(ruta).iter("testcase"):
        nid = _nodeid(caso)
        res.tiempos[nid] = res.tiempos.get(nid, 0.0) + float(caso.get("time", 0) or 0)
        casos.setdefault(nid, []).extend(caso)
    for nid, hijos in casos.items():
        malos = [h for h in hijos if h.tag in ("failure", "error")]
        if malos:
            texto = "\n".join((h.get("message", "") + "\n" + (h.text or "")).strip() for h in malos)
            que = "falló" if any(h.tag == "failure" for h in malos) else "dio un error al preparar o recoger"
            res.fallidas.append((nid, que, texto))
        elif any(h.tag == "skipped" for h in hijos):
            h = next(h for h in hijos if h.tag == "skipped")
            motivo = (h.get("message", "") or h.text or "").strip()
            res.omitidas.append((nid, motivo.splitlines()[0] if motivo else ""))
        else:
            res.pasadas += 1


def clasificar(res, completo):
    """Con el código de salida del pytest y lo que dejó apuntado (completo: escribió su XML), añade a res.fallidas lo que
    no ha ido bien aunque no sea el fallo de una prueba concreta. Solo 0, o 1 con fallos apuntados, o 5 sin ninguna
    prueba que ejecutar, son una salida normal."""
    nombre = res.archivo + (f" (trozo {res.trozo})" if res.trozo else "")
    cola = "\n".join(res.salida.strip().splitlines()[-60:])
    if res.colgada:
        # se ha colgado: se para y se dice, para que la batería acabe siempre y se sepa qué archivo no terminó
        res.fallidas.append((nombre, f"se colgó: pasó de {LIMITE_MIN} minutos sin acabar y se ha parado", cola))
    elif res.codigo == 1 and res.fallidas:
        pass                         # pytest dice que algo ha fallado, y está apuntado prueba a prueba
    elif res.codigo == 5 and completo and not (res.pasadas or res.fallidas or res.omitidas):
        pass                         # ninguna prueba que ejecutar (un -k que no casa con nada de este archivo)
    elif res.codigo != 0 and completo:
        # todas sus pruebas acabaron y están apuntadas, pero el proceso no terminó bien (el intérprete se cayó al cerrar,
        # algún hilo de sonido a medias, un error fuera de las pruebas): es un fallo, aunque no sea de una prueba concreta
        res.fallidas.append((nombre, f"terminó sus pruebas, pero el proceso se cerró con el código {res.codigo}", cola))
    elif res.codigo != 0 or not completo:
        # se ha caído el proceso a medias, o pytest no ha podido ni empezar, o no ha dejado resultados: fallido entero
        res.fallidas.append((nombre, f"no terminó bien (código {res.codigo})", cola))


CIERRE_INESTABLE = (3221225477, -1073741819)      # 0xC0000005 al salir, sin signo y con signo


def cierre_inestable(res):
    """¿Pasaron todas sus pruebas y solo falló el cierre del proceso, con un acceso indebido a memoria?"""
    return (res.codigo in CIERRE_INESTABLE and not res.colgada and res.pasadas > 0
            and len(res.fallidas) == 1 and "se cerró con el código" in res.fallidas[0][1])


def ejecutar(trabajo, ident, carpeta, extra, k_expr, tb):
    _, archivo, sueltos, trozo = trabajo
    res = Resultado(archivo, trozo)
    xml = os.path.join(carpeta, f"{ident}_{len(os.listdir(carpeta))}_{os.path.basename(archivo)}.xml")
    orden = [sys.executable, "-m", "pytest", *(sueltos or [archivo]), "-q", "-p", "no:cacheprovider", "-p", "herramientas.probar_rapido",
             f"--junitxml={xml}", "-o", "junit_family=xunit1", f"--tb={tb}"]
    if k_expr:
        orden += ["-k", k_expr]
    orden += extra
    entorno = dict(os.environ, **{VAR_ID: f"{os.getpid()}_{ident}", "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"})
    entorno.pop("PUERTOBRAVO_PRUEBAS_DATA", None)            # cada pytest monta la suya, aunque este lanzador venga de otro
    if trozo:
        entorno[VAR_TROZO] = trozo
    else:
        entorno.pop(VAR_TROZO, None)
    t = time.time()
    p = subprocess.Popen(orden, cwd=RAIZ, env=entorno, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", errors="replace")
    EN_MARCHA.add(p)
    try:
        try:
            salida, _ = p.communicate(timeout=LIMITE_MIN * 60)
        except subprocess.TimeoutExpired:
            res.colgada = True
            _parar_arbol(p)
            try:
                salida, _ = p.communicate(timeout=60)
            except subprocess.TimeoutExpired:
                p.kill()
                salida = ""
    finally:
        EN_MARCHA.discard(p)
    res.segundos = time.time() - t
    res.salida, res.codigo = salida, p.returncode
    completo = False
    if os.path.exists(xml):
        try:
            leer_junit(xml, res)
            completo = True          # pytest escribe el XML al acabar la sesión: todas las pruebas han terminado
        except (ET.ParseError, OSError):
            pass
    clasificar(res, completo)
    return res


def _duracion(s):
    s = int(round(s))
    h, m, seg = s // 3600, s % 3600 // 60, s % 60
    partes = []
    if h:
        partes.append(f"{h} hora" + ("s" if h != 1 else ""))
    if m:
        partes.append(f"{m} minuto" + ("s" if m != 1 else ""))
    if seg or not partes:
        partes.append(f"{seg} segundo" + ("s" if seg != 1 else ""))
    return " y ".join([", ".join(partes[:-1]), partes[-1]]) if len(partes) > 1 else partes[0]


def main(argv=None):
    global LIMITE_MIN
    ap = argparse.ArgumentParser(description="Lanza las pruebas repartidas entre varios procesos.",
                                 epilog="Lo que vaya después de «--» se pasa tal cual a cada pytest.")
    ap.add_argument("rutas", nargs="*", help="archivos, carpetas o pruebas sueltas (archivo::prueba); sin nada, toda la carpeta pruebas")
    ap.add_argument("-k", dest="k", default=None, help="expresión de pytest para elegir pruebas por su nombre")
    ap.add_argument("-n", dest="n", type=int, default=max(1, (os.cpu_count() or 4) - 2), help="cuántos procesos a la vez (de serie, núcleos menos dos)")
    ap.add_argument("--limite", type=float, default=LIMITE_MIN, help=f"minutos que puede tardar un archivo antes de darlo por colgado y pararlo; de serie, {LIMITE_MIN}")
    ap.add_argument("--tb", default="short", help="cómo de larga es la traza de cada fallo (short, long, line...); de serie, short")
    argv = list(sys.argv[1:] if argv is None else argv)
    extra = []
    if "--" in argv:
        corte = argv.index("--")
        argv, extra = argv[:corte], argv[corte + 1:]
    args = ap.parse_args(argv)
    LIMITE_MIN = args.limite

    dur = leer_duraciones()
    objetivos = recoger_objetivos(args.rutas)
    filtrado = bool(args.k) or bool(extra)
    trabajos = preparar_trabajos(objetivos, dur, args.n, filtrado)
    procesos = max(1, min(args.n, len(trabajos)))
    print(f"Pruebas de {len(objetivos)} archivos en {len(trabajos)} tandas, con {procesos} procesos a la vez.", flush=True)
    inicio = time.time()
    preparar()

    cola = queue.Queue()
    for t in trabajos:
        cola.put(t)
    resultados, cerrojo, hechos = [], threading.Lock(), [0]
    carpeta = tempfile.mkdtemp(prefix="pb_pruebas_")

    def trabajador(ident):
        while True:
            try:
                t = cola.get_nowait()
            except queue.Empty:
                return
            r = ejecutar(t, ident, carpeta, extra, args.k, args.tb)
            if cierre_inestable(r):
                # todas sus pruebas pasaron y el proceso se cayó justo al cerrarse (un acceso indebido a memoria al salir,
                # de las librerías de sonido o de ventanas, que pasa a ratos en Windows con mucha carga): se repite una vez
                # y, si vuelve a caerse, cuenta como fallo, como siempre
                r = ejecutar(t, ident, carpeta, extra, args.k, args.tb)
            with cerrojo:
                resultados.append(r)
                hechos[0] += 1
                nombre = os.path.basename(r.archivo) + (f", trozo {r.trozo}" if r.trozo else "")
                estado = f"{len(r.fallidas)} fallidas" if r.fallidas else "todo bien"
                print(f"{hechos[0]} de {len(trabajos)}. {nombre}: {r.pasadas} pasadas, {estado}, {_duracion(r.segundos)}.", flush=True)

    hilos = [threading.Thread(target=trabajador, args=(i + 1,), daemon=True) for i in range(procesos)]
    for h in hilos:
        h.start()
    try:
        for h in hilos:
            while h.is_alive():
                h.join(0.5)
    except KeyboardInterrupt:
        print("Interrumpido: se paran los procesos que quedaban.")
        parar_todos()
        limpiar_datos(f"{os.getpid()}_")
        return 130
    total = time.time() - inicio
    limpiar_datos(f"{os.getpid()}_")

    # duraciones para la próxima vez: las de cada prueba siempre; la del archivo, solo si se ha ejecutado entero
    for r in resultados:
        dur["pruebas"].update(r.tiempos)
    if not filtrado:
        por_archivo, arranques = {}, []
        for r in resultados:
            por_archivo.setdefault(r.archivo, []).append(r)
        enteros = {a for a, sueltos in objetivos if not sueltos}
        for archivo, rs in por_archivo.items():
            if archivo in enteros and all(x.codigo in (0, 1) for x in rs):
                dur["archivos"][archivo] = sum(x.segundos for x in rs) - (len(rs) - 1) * dur["arranque"]
                vistas = {n for x in rs for n in x.tiempos}
                for n in [n for n in dur["pruebas"] if _archivo_de(n) == archivo and n not in vistas]:
                    del dur["pruebas"][n]          # una prueba que ya no existe (o ha cambiado de nombre)
                for x in rs:
                    if x.tiempos:
                        arranques.append(max(0.0, x.segundos - sum(x.tiempos.values())))
        if arranques:
            dur["arranque"] = statistics.median(arranques)
        if not args.rutas:                         # toda la carpeta: fuera los archivos que ya no están
            for a in [a for a in dur["archivos"] if a not in enteros]:
                del dur["archivos"][a]
            for n in [n for n in dur["pruebas"] if _archivo_de(n) not in enteros]:
                del dur["pruebas"][n]
    try:
        guardar_duraciones(dur)
    except OSError as e:
        print(f"No se han podido guardar las duraciones: {e}")

    pasadas = sum(r.pasadas for r in resultados)
    omitidas = [o for r in sorted(resultados, key=lambda r: (r.archivo, r.trozo or "")) for o in r.omitidas]
    fallidas = [f for r in sorted(resultados, key=lambda r: (r.archivo, r.trozo or "")) for f in r.fallidas]
    en_serie = sum(r.segundos for r in resultados)
    print()
    if fallidas:
        print("Pruebas que fallaron:")
        for i, (nid, que, texto) in enumerate(fallidas, 1):
            print()
            print(f"Fallo {i} de {len(fallidas)}: {nid} {que}.")
            print(texto.rstrip())
        print()
    if omitidas:
        print("Pruebas omitidas, con su motivo:")
        for nid, motivo in omitidas:
            print(f"{nid}: {motivo or 'sin motivo'}")
        print()
    print(f"Resultado: {pasadas} pasadas, {len(fallidas)} fallidas, {len(omitidas)} omitidas.")
    if fallidas:
        print("Fallaron: " + "; ".join(n for n, _, _ in fallidas) + ".")
    print(f"Tiempo total: {_duracion(total)}. Entre todos los procesos han trabajado {_duracion(en_serie)}.")
    for nombre in os.listdir(carpeta):
        try:
            os.remove(os.path.join(carpeta, nombre))
        except OSError:
            pass
    try:
        os.rmdir(carpeta)
    except OSError:
        pass
    return 1 if fallidas else 0


if __name__ == "__main__":
    sys.exit(main())
