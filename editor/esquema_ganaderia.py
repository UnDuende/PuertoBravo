"""Esquema del editor para la ganadería de la granja (ganaderia.py y data/datos/evolucion.json):
los números y las frases del ajuste y las especies de ganado que se pueden comprar."""
from juego.i18n import tr
from juego import ganaderia


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_NUM = {
    "precio_pienso": (tr("Precio de un saco de pienso"), tr("En euros."), 0, 10000),
    "raciones_saco": (tr("Raciones que trae un saco de pienso"), "", 1, 1000),
    "capacidad": (tr("Animales que caben en la granja"), tr("Adultos y crías."), 1, 500),
    "hambre_dia": (tr("Hambre que pierde o gana un animal al día"), tr("De 100. Si come, baja; si no come, sube."), 0, 100),
    "salud_hambre": (tr("Salud que pierde un animal que no come"), "", 0, 100),
    "salud_recupera": (tr("Salud que recupera un animal sano que come"), "", 0, 100),
    "salud_min_prod": (tr("Salud mínima para producir"), tr("Por debajo, el animal no da leche, huevos ni lana."), 0, 100),
    "cria_pct": (tr("Probabilidad diaria de una cría por especie"), tr("Por ciento, con al menos dos adultos sanos y sitio."), 0, 100),
    "dias_cria": (tr("Días que tarda una cría en hacerse adulta"), "", 1, 365),
    "cria_salud": (tr("Salud mínima para criar"), "", 0, 100),
    "enfermo_pct": (tr("Probabilidad diaria de que enferme un animal"), tr("Por ciento por especie con adultos."), 0, 100),
    "enfermo_dias": (tr("Días que dura la enfermedad"), "", 1, 60),
    "enfermo_salud": (tr("Salud que pierde al enfermar"), "", 0, 100),
    "enfermo_prod": (tr("Lo que produce mientras está enfermo"), tr("De 0 a 1: con 0,5 produce la mitad."), 0, 1),
    "vet_precio": (tr("Lo que cobra el veterinario"), tr("En euros."), 0, 100000),
    "vet_salud": (tr("Salud que recupera el veterinario"), "", 0, 100),
    "estiercol_saco": (tr("Unidades de estiércol que llenan un saco"), "", 1, 1000),
    "estiercol_precio": (tr("Lo que pagan por un saco de estiércol"), tr("En euros."), 0, 10000),
    "venta_vivo_pct": (tr("Parte del precio que pagan por un animal vivo"), tr("Por ciento de su precio de compra."), 0, 100),
    "precio_var": (tr("Lo que sube o baja cada día el precio de productos y carne"), tr("Por ciento."), 0, 100),
}
_FRASES = {
    "frases_sin_pienso": (tr("Aviso de que se ha acabado el pienso"), ""),
    "frases_compra_animal": (tr("Comprar animales"), "{n}, {especie} y {euros}"),
    "frases_venta_animal": (tr("Vender un animal vivo"), "{especie} y {euros}"),
    "frases_compra_pienso": (tr("Comprar pienso"), "{n} y {euros}"),
    "frases_cria": (tr("Nace una cría"), "{especie} y {dias}"),
    "frases_enfermo": (tr("Aviso de animal enfermo"), "{especie}"),
    "frases_curado": (tr("El veterinario cura al ganado"), "{euros}"),
    "frases_sacrificio": (tr("Sacrificar un animal"), "{especie} y {kg}"),
    "frases_venta_productos": (tr("Vender los productos"), "{lista} y {euros}"),
    "frases_venta_carne": (tr("Vender la carne"), "{kg} y {euros}"),
    "frases_venta_estiercol": (tr("Vender estiércol"), "{n} y {euros}"),
    "frases_muerte": (tr("Muere un animal"), "{especie}"),
    "frases_sin_granja": (tr("Aviso de que falta la granja"), ""),
    "frases_primera_compra": (tr("Aviso de la primera compra de ganado"), ""),
}


def _campos():
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in ganaderia.AJ._n.items():
        e, ayuda, minimo, maximo = _NUM[k]
        entero = float(serie).is_integer() and float(minimo).is_integer() and float(maximo).is_integer()
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo,
                        grupo=tr("Números"), defecto=int(serie) if entero else serie))
    for k in ganaderia.AJ._l:
        e, huecos = _FRASES[k]
        campos.append(c(k, e, "textos", tr("Una por línea; se dice una al azar. ") + ((tr("Huecos: ") + huecos + ". ") if huecos else "")
                        + tr("[o|a] cambia con tu protagonista."), grupo=tr("Frases")))
    return campos


ESQUEMAS = {
    "ajuste_ganaderia": {"titulo": tr("Ganadería: números y frases"), "campos": _campos()},
    "especie_ganaderia": {"titulo": tr("Especie de ganado"), "resumen": lambda d: tr("{n} ({i})").format(n=d.get("nombre", "?"), i=d.get("id", "?")), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Una palabra en minúscula: vaca, oveja, cerdo...")),
        c("nombre", tr("Nombre en plural"), req=True, ayuda=tr("Como se nombra al rebaño: vacas, gallinas.")),
        c("singular", tr("Nombre en singular"), req=True, ayuda=tr("Con artículo: la vaca, la gallina.")),
        c("precio", tr("Precio de compra"), "entero", tr("En euros."), minimo=0, maximo=1000000, req=True),
        c("pienso", tr("Raciones de pienso al día por adulto"), "decimal", tr("Una cría come la mitad."), minimo=0, maximo=1000),
        c("producto", tr("Clave de lo que produce"), ayuda=tr("Vacío si no da producto: el cerdo solo da carne.")),
        c("producto_nombre", tr("Nombre de lo que produce"), ayuda=tr("Como se vende: litros de leche, huevos, kilos de lana.")),
        c("producto_cada", tr("Cada cuántos días produce"), "entero", tr("1 es todos los días; 7, una vez por semana."), minimo=1, maximo=365, defecto=1),
        c("producto_cantidad", tr("Lo que produce cada adulto sano"), "decimal", "", minimo=0, maximo=10000),
        c("producto_precio", tr("Precio de lo que produce"), "decimal", tr("En euros por unidad."), minimo=0, maximo=100000),
        c("carne_kg", tr("Kilos de carne al sacrificar un adulto"), "decimal", "", minimo=0, maximo=100000),
        c("carne_precio", tr("Precio del kilo de carne"), "decimal", tr("En euros."), minimo=0, maximo=100000),
        c("estiercol", tr("Unidades de estiércol al día por adulto"), "decimal", "", minimo=0, maximo=100),
        c("sonido", tr("Cómo suena"), "ref", ref="sonido"),
    ]},
}
SECCIONES = [("ganaderia", tr("Ganadería: números y frases"), "ajuste_ganaderia"),
             ("especies_ganaderia", tr("Ganadería: especies"), "especie_ganaderia")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "mundo_vida"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES