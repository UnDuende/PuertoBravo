"""Pruebas unitarias de recursos_rurales_extra (ostras, carpa, anguila, trufa, avellanas, piñones y mantillo)."""
import os
from types import SimpleNamespace

os.environ.setdefault("PUERTOBRAVO_IDIOMA", "es")
os.environ.setdefault("PUERTOBRAVO_SIN_PAUSA", "1")

from juego import recursos_rurales_extra
from juego.estado_recursos_rurales_extra import EstadoRecursosRuralesExtra


def _partida_falsa():
    mensajes = []
    ingresos = []
    j = SimpleNamespace(recursos_rurales_extra=EstadoRecursosRuralesExtra(), dinero=0)
    p = SimpleNamespace(
        j=j,
        cfg=SimpleNamespace(recursos_rurales_extra=True),
        decir=lambda msg: mensajes.append(msg),
        avanzar_horas=lambda h: None,
        ingresar=lambda cant, desc, origen: (ingresos.append((cant, origen)), setattr(j, "dinero", j.dinero + cant)),
    )
    return p, mensajes, ingresos


def test_agua_sotobosque_patrulla_y_venta():
    p, _, ingresos = _partida_falsa()
    assert recursos_rurales_extra.recolectar_agua(p, "ostras", 3) is True
    assert recursos_rurales_extra.recolectar_agua(p, "carpa", 4) is True
    assert recursos_rurales_extra.recolectar_agua(p, "anguila", 2) is True
    assert recursos_rurales_extra.recolectar_sotobosque(p, "trufa", 1) is True
    assert recursos_rurales_extra.recolectar_sotobosque(p, "avellanas", 2) is True
    assert recursos_rurales_extra.recolectar_sotobosque(p, "pinones", 1) is True
    assert recursos_rurales_extra.recolectar_sotobosque(p, "mantillo", 3) is True
    assert recursos_rurales_extra.patrulla_trampas(p) > 0
    total = recursos_rurales_extra.vender_todo(p)
    assert total > 0
    assert len(ingresos) == 2


def test_agua_sucia_bloquea_hasta_depurar():
    p, _, _ = _partida_falsa()
    p.j.recursos_rurales_extra.calidad_agua = 20
    assert recursos_rurales_extra.recolectar_agua(p, "ostras", 2) is False
    assert recursos_rurales_extra.depurar_agua(p) is True
    assert recursos_rurales_extra.recolectar_agua(p, "ostras", 2) is True
