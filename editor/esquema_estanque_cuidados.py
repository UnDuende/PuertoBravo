"""Esquema del editor para los cuidados del estanque (estanque_cuidados.py)."""
from juego.i18n import tr
from juego import estanque_cuidados
from .esquema_ganaderia import _campos, _HORAS, _PCT

_NUM = {
    "contaminacion_dia": (tr("Contaminación que sube cada día"), tr("Puntos"), 0, 50),
    "contaminacion_max": (tr("Contaminación a partir de la cual daña la salud"), tr("Puntos"), 0, 100),
    "dano_salud": (tr("Salud que pierde el lote cada día con el agua sucia"), tr("Puntos"), 0, 100),
    "limpiar_precio": (tr("Precio de limpiar el estanque"), tr("Euros"), 0, 10000),
    "limpiar_baja": (tr("Contaminación que baja al limpiar"), tr("Puntos"), 0, 100),
    "limpiar_horas": (tr("Horas que lleva limpiar"), _HORAS, 0, 24),
    "veda_inicio": (tr("Día del año en que empieza la veda"), tr("Día"), 0, 365),
    "veda_fin": (tr("Día del año en que termina la veda"), tr("Día"), 0, 365),
    "huevas_kg": (tr("Huevas por kilo cosechado"), tr("Kilos"), 0, 5),
    "fertilizante_kg": (tr("Abono por kilo cosechado"), tr("Kilos"), 0, 5),
    "precio_hueva": (tr("Precio de la hueva"), tr("Euros"), 0, 500),
    "precio_fertilizante": (tr("Precio del abono de pescado"), tr("Euros"), 0, 500),
}
ESQUEMAS = {"ajuste_estanque_cuidados": {"titulo": tr("Estanque: contaminación, veda y subproductos"), "campos": _campos(estanque_cuidados.AJ, _NUM)}}
SECCIONES = [("estanque_cuidados", tr("Cuidados del estanque"), "ajuste_estanque_cuidados")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "acuicultura"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
