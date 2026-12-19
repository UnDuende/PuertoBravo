"""Esquema del editor para la silvicultura (silvicultura.py, con sus datos en data/datos/evolucion.json):
los números del ajuste, los aprovechamientos del bosque y las recetas de sus elaborados."""
from juego.i18n import tr
from juego import silvicultura
from .esquema_ganaderia import _campos, c, _HORAS, _PCT

_NUM_SILVICULTURA = {
    "precio_var": (tr("Lo que sube o baja cada día el precio de lo del bosque"), _PCT, 0, 100),
    "vender_horas": (tr("Horas que lleva vender lo del bosque en la cooperativa"), _HORAS, 0, 24),
    "cortafuegos_horas": (tr("Horas que lleva abrir un cortafuegos"), _HORAS, 0, 24),
    "cortafuegos_precio": (tr("Euros que cuesta abrir el cortafuegos"), tr("Euros"), 0, 100000),
    "cortafuegos_dias": (tr("Días que protege el cortafuegos"), tr("Días"), 0, 3650),
    "cortafuegos_factor": (tr("Lo que multiplica al riesgo de incendio con cortafuegos"), _PCT, 0, 100),
    "plaga_pct": (tr("Probabilidad diaria de plaga en primavera y verano (con 0 no hay plagas)"), _PCT, 0, 100),
    "plaga_pierde": (tr("Porcentaje de árboles que se pierden en cada plaga"), _PCT, 0, 100),
    "tratamiento_horas": (tr("Horas que lleva tratar la parcela contra plagas"), _HORAS, 0, 24),
    "tratamiento_precio": (tr("Euros que cuesta el tratamiento contra plagas"), tr("Euros"), 0, 100000),
    "tratamiento_dias": (tr("Días que protege el tratamiento"), tr("Días"), 0, 3650),
    "mejora_horas": (tr("Horas que lleva podar y abonar la parcela"), _HORAS, 0, 24),
    "mejora_precio": (tr("Euros que cuestan la poda y el abono"), tr("Euros"), 0, 100000),
    "mejora_dias": (tr("Días que dura la mejora de los aprovechamientos"), tr("Días"), 0, 3650),
    "mejora_pct": (tr("Porcentaje extra que dan los aprovechamientos con poda y abono"), _PCT, 0, 500),
    "certificado_horas": (tr("Horas que lleva tramitar la certificación"), _HORAS, 0, 24),
    "certificado_precio": (tr("Euros que cuesta la certificación"), tr("Euros"), 0, 100000),
    "certificado_dias": (tr("Días que dura la certificación"), tr("Días"), 0, 3650),
    "certificado_pct": (tr("Porcentaje extra que se paga con la certificación"), _PCT, 0, 500),
}

_PRODUCTO = [
    c("id", tr("Identificador"), req=True, ayuda=tr("Una palabra en minúscula: lena, corcho, setas...")),
    c("nombre", tr("Nombre"), req=True, ayuda=tr("Como sale en el menú: leña, corcho, castañas.")),
    c("temporada", tr("Estaciones en las que se recoge"), "textos", tr("Una por línea. Vacío: todo el año.")),
    c("kg", tr("Kilos que se recogen cada día"), "entero", "", minimo=0, maximo=100000, defecto=20, req=True),
    c("precio_kg", tr("Precio de referencia por kilo"), "decimal", tr("En euros."), minimo=0, maximo=10000, defecto=1),
    c("horas", tr("Horas que lleva recoger el lote"), "decimal", "", minimo=0, maximo=24, defecto=2),
    c("coste", tr("Lo que cuesta recoger el lote"), "entero", tr("En euros."), minimo=0, maximo=100000, defecto=0),
]

_RECETA = [
    c("id", tr("Identificador"), req=True),
    c("nombre", tr("Nombre"), req=True, ayuda=tr("Como se dice en el menú: Carbón vegetal.")),
    c("entrada", tr("Identificador de lo que gasta"), req=True,
      ayuda=tr("Un producto de los aprovechamientos o tablones_roble, los tablones de roble de tu aserradero.")),
    c("kg", tr("Kilos que gasta cada lote"), "decimal", "", minimo=0.1, maximo=100000, defecto=10, req=True),
    c("sale", tr("Unidades que salen de cada lote"), "entero", "", minimo=1, maximo=100000, defecto=5, req=True),
    c("una", tr("Una unidad, con su artículo"), req=True),
    c("unidades", tr("Las unidades, en plural y sin número"), req=True),
    c("horas", tr("Horas que lleva cada lote"), "entero", "", minimo=1, maximo=24, defecto=3),
    c("coste", tr("Lo demás que cuesta cada lote"), "entero", tr("Materiales, envases, combustible..."), minimo=0, maximo=100000, defecto=0),
    c("precio", tr("Precio de cada unidad en la cooperativa"), "decimal", tr("En euros, con la variación del día."), minimo=0, maximo=100000, defecto=5),
]

ESQUEMAS = {
    "ajuste_silvicultura": {"titulo": tr("Silvicultura: números y frases"), "campos": _campos(silvicultura.AJ, _NUM_SILVICULTURA)},
    "producto_silvicultura": {"titulo": tr("Aprovechamiento del bosque"), "resumen": lambda d: tr("{n} ({i})").format(n=d.get("nombre", "?"), i=d.get("id", "?")), "campos": _PRODUCTO},
    "receta_silvicultura": {"titulo": tr("Receta de la silvicultura"), "resumen": lambda d: tr("{n} ({i})").format(n=d.get("nombre", "?"), i=d.get("id", "?")), "campos": _RECETA},
}
SECCIONES = [("silvicultura", tr("Silvicultura: números y frases"), "ajuste_silvicultura"),
             ("productos_silvicultura", tr("Silvicultura: aprovechamientos del bosque"), "producto_silvicultura"),
             ("recetas_silvicultura", tr("Silvicultura: recetas"), "receta_silvicultura")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "mundo_vida"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES