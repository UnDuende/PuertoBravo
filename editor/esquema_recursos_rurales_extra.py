"""Esquema del editor para acuicultura y sotobosque extra (recursos_rurales_extra.py)."""
from juego.i18n import tr
from juego import recursos_rurales_extra
from .esquema_ganaderia import _campos, _HORAS

_NUM = {
    "horas_cosecha": (tr("Horas por recolección"), _HORAS, 0, 24),
    "horas_patrulla": (tr("Horas por patrulla contra lazos ilegales"), _HORAS, 0, 24),
    "pago_patrulla_trampas": (tr("Pago por retirar trampas ilegales"), tr("Euros"), 0, 1000),
    "precio_ostras": (tr("Precio del kilo de ostras"), tr("Euros"), 0, 500),
    "precio_carpa": (tr("Precio del kilo de carpa"), tr("Euros"), 0, 500),
    "precio_anguila": (tr("Precio del kilo de anguila"), tr("Euros"), 0, 500),
    "precio_trufa": (tr("Precio del kilo de trufa"), tr("Euros"), 0, 1000),
    "precio_avellanas": (tr("Precio del kilo de avellanas"), tr("Euros"), 0, 500),
    "precio_pinones": (tr("Precio del kilo de piñones"), tr("Euros"), 0, 500),
    "precio_mantillo": (tr("Precio del saco de mantillo"), tr("Euros"), 0, 200),
}
ESQUEMAS = {
    "ajuste_recursos_rurales_extra": {
        "titulo": tr("Acuicultura y sotobosque extra"),
        "campos": _campos(recursos_rurales_extra.AJ, _NUM),
    }
}
SECCIONES = [("recursos_rurales_extra", tr("Acuicultura y sotobosque"), "ajuste_recursos_rurales_extra")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "bosque"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
