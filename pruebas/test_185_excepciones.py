"""Issue 123 (B9e): que no crezca el número de «except Exception» que se tragan el error sin dejar rastro.

La regla está en docs/reglas_de_codigo.md: se capturan las excepciones concretas que se esperan; un «except Exception»
solo vale en una frontera (el bucle principal, un hilo, lo que llega de fuera) y tiene que registrar lo que pasa con
juego/registro.py. Esta prueba cuenta, por paquete, los manejadores amplios (except Exception, except BaseException o
except a secas) que no registran nada. Si el número sube, falla. Si baja (porque arreglas alguno), baja también el tope
de TOPES, para que no vuelva a subir."""
import ast
import glob
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Los que había al poner la regla (1.8.5, tras los arreglos de la issue 123). Solo pueden bajar.
TOPES = {"juego": 254, "servidor": 25, "panel_servidor": 13, "editor": 7}

AMPLIAS = {"Exception", "BaseException"}
# Lo que cuenta como dejar rastro: el registro del juego (registro.error, .aviso, .excepcion...), el del servidor
# (_anotar) o el módulo logging con su manejador.
REGISTRAN = {"registro", "excepcion", "_anotar", "anotar", "logging", "logger", "log"}


def _amplio(h):
    if h.type is None:
        return True
    tipos = h.type.elts if isinstance(h.type, ast.Tuple) else [h.type]
    return any(isinstance(t, ast.Name) and t.id in AMPLIAS for t in tipos)


def _registra(h):
    for n in ast.walk(ast.Module(body=h.body, type_ignores=[])):
        if isinstance(n, ast.Name) and n.id in REGISTRAN:
            return True
        if isinstance(n, ast.Attribute) and n.attr in REGISTRAN:
            return True
    return False


def contar(paquete):
    """[(archivo, línea)] de los manejadores amplios sin registro de un paquete."""
    sin = []
    for ruta in sorted(glob.glob(os.path.join(RAIZ, paquete, "**", "*.py"), recursive=True)):
        with open(ruta, encoding="utf-8") as f:
            arbol = ast.parse(f.read(), ruta)
        for n in ast.walk(arbol):
            if isinstance(n, ast.ExceptHandler) and _amplio(n) and not _registra(n):
                sin.append((os.path.relpath(ruta, RAIZ), n.lineno))
    return sin


def test_no_crecen_los_except_exception_sin_registro():
    crecen = []
    for paquete, tope in TOPES.items():
        n = len(contar(paquete))
        if n > tope:
            crecen.append(f"{paquete}: {n} (tope {tope})")
    assert not crecen, ("Hay más «except Exception» que no registran nada: " + "; ".join(crecen)
                        + ". Captura la excepción concreta que esperas o, si es una frontera, regístrala con juego/registro.py "
                        "(docs/reglas_de_codigo.md).")


def test_la_cuenta_ve_lo_que_tiene_que_ver(tmp_path):
    (tmp_path / "pqt").mkdir()
    (tmp_path / "pqt" / "a.py").write_text(
        "try:\n    x()\nexcept Exception:\n    pass\n"                                   # cuenta
        "try:\n    x()\nexcept (ValueError, BaseException):\n    y = 1\n"                 # cuenta
        "try:\n    x()\nexcept:\n    pass\n"                                            # cuenta
        "try:\n    x()\nexcept Exception:\n    registro.excepcion('a', 'b')\n"           # registra
        "try:\n    x()\nexcept ValueError:\n    pass\n", encoding="utf-8")              # concreta
    global RAIZ
    viejo, RAIZ = RAIZ, str(tmp_path)
    try:
        assert [l for _, l in contar("pqt")] == [3, 7, 11]
    finally:
        RAIZ = viejo
