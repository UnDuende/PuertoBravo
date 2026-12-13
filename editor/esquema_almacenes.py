"""Esquema del editor para la gestión de stock de tus negocios (data/datos/almacenes.json; juego/almacenes_locales.py,
juego/gestion_locales.py, juego/lotes_almacenes.py y juego/produccion_legal.py): los números de los almacenes, las
políticas de reposición y los repartos, y las plantas que producen para tus tiendas."""
from juego.i18n import tr
from juego import almacenes_locales


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_EUROS = tr("En euros.")
_MIN = tr("En minutos del juego.")

# clave: (etiqueta, ayuda, mínimo, máximo)
_NUM = {
    "porte": (tr("Flete de un reparto desde el almacén"), tr("En euros, por viaje: lo paga el local que recibe, o se reparte entre los de una ruta."), 0, 100000),
    "rebaja_propia": (tr("Rebaja del flete con un vehículo tuyo"), tr("Por ciento, de 0 a 100."), 0, 100),
    "reparto_minutos": (tr("Lo que tarda un reparto mandado a mano o por la política"), _MIN, 1, 1440),
    "contratado_minutos": (tr("Lo que tarda un reparto contratado en un lote"), _MIN, 1, 1440),
    "capacidad_tope": (tr("Lo más que cabe en un almacén"), tr("En unidades de género."), 1, 100000),
    "capacidad_serie": (tr("Capacidad que se propone al abrir un almacén"), tr("En unidades de género."), 1, 100000),
    "minimo_serie": (tr("Política nueva: pedir al quedar estas unidades"), tr("Se recorta a lo que cabe en una sección."), 0, 1000),
    "tope_diario_serie": (tr("Política nueva: lo más que gasta el encargado en un día"), _EUROS, 0, 10000000),
    "reserva_serie": (tr("Política nueva: reserva que el local se queda en su caja"), _EUROS, 0, 10000000),
    "venta_pct": (tr("Lo que te pagan al vender género del almacén"), tr("Por ciento de lo que cuesta comprarlo, de 1 a 100."), 1, 100),
    "cercano_margen": (tr("Unidades por encima del mínimo que un lote aprovecha para completar"), "", 0, 1000),
    "ruta_salida": (tr("Minutos hasta la primera parada de una ruta"), _MIN, 1, 1440),
    "ruta_parada": (tr("Minutos de más por cada parada de una ruta"), _MIN, 0, 1440),
    "ruta_metros": (tr("Metros que se recorren en un minuto de ruta"), tr("También lo más lejos que se desvía un vehículo para completar."), 1, 100000),
}


def _campos():
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in almacenes_locales.AJ._n.items():
        e, ayuda, minimo, maximo = _NUM[k]
        campos.append(c(k, e, "entero", ayuda, minimo=minimo, maximo=maximo, defecto=int(serie)))
    return campos


ESQUEMAS = {
    "ajuste_almacenes": {"titulo": tr("Gestión de stock y almacenes: números"), "campos": _campos()},
    "planta_produccion": {"titulo": tr("Planta que produce"), "resumen": lambda d: f"{d.get('id', '?')}: {d.get('seccion', '?')}", "campos": [
        c("id", tr("Negocio que produce"), req=True, ayuda=tr("El identificador del negocio (un lugar de tipo negocio, de los datos o de un mod). Si no está en el mundo, no produce.")),
        c("seccion", tr("Sección que produce"), req=True, ayuda=tr("El identificador de la sección de los mostradores que fabrica: bebidas, por ejemplo. "
                                                                  "Va a las tiendas tuyas de su localidad que la venden.")),
        c("nombre", tr("Cómo se dice lo que produce"), ayuda=tr("Solo se usa si ninguna tienda tuya lo vende: «las bebidas», por ejemplo.")),
        c("ritmo", tr("Unidades por noche"), "entero", tr("Lo más que produce cada medianoche."), minimo=1, maximo=100000, defecto=12),
        c("coste_pct", tr("Lo que cuesta la materia prima"), "entero", tr("Por ciento de lo que costaría comprar ese género hecho, de 1 a 100."),
          minimo=1, maximo=100, defecto=60)]},
}
SECCIONES = [("ajuste_almacenes", tr("Gestión de stock y almacenes: números"), "ajuste_almacenes"),
             ("produccion_legal", tr("Gestión de stock: plantas que producen"), "planta_produccion")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "estilos"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
