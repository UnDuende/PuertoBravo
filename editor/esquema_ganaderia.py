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
    "despojos_pct": (tr("Parte del peso que son despojos al sacrificar"), tr("Por ciento de los kilos de carne."), 0, 100),
    "despojos_precio_pct": (tr("Lo que pagan por el kilo de despojos"), tr("Por ciento del precio de la carne."), 0, 100),
    "calidad_buena": (tr("Extra que pagan por la producción de calidad buena"), tr("Por ciento sobre el precio base."), 0, 200),
    "calidad_excelente": (tr("Extra que pagan por la producción excelente"), tr("Por ciento sobre el precio base."), 0, 200),
    "brote_min": (tr("Animales mínimos para que haya brotes"), tr("Con menos, la enfermedad suelta no llega a brote."), 1, 500),
    "brotes_pct": (tr("Probabilidad diaria de un brote"), tr("Por ciento por especie con rebaño bastante."), 0, 100),
    "brote_contagio": (tr("Probabilidad diaria de que el brote contagie a otro animal"), "", 0, 100),
    "brote_muerte": (tr("Probabilidad diaria de muerte por el brote"), tr("Solo si la enfermedad no trae la suya."), 0, 100),
    "vacuna_precio": (tr("Lo que cuesta vacunar a un animal"), tr("En euros."), 0, 100000),
    "vacuna_dias": (tr("Días que protege la vacuna"), "", 0, 365),
    "cuarentena_prod": (tr("Lo que produce el ganado en cuarentena"), tr("De 0 a 1: con 0,9 produce un 10 por ciento menos."), 0, 1),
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
    "frases_parto": (tr("Nacen varias crías"), "{n}, {especie} y {dias}"),
    "frases_sin_sitio": (tr("No hay sitio para las crías y se venden"), "{especie} y {euros}"),
    "frases_brote": (tr("Aviso de brote"), "{enfermedad} y {especie}"),
    "frases_muerte_brote": (tr("Muere un animal por el brote"), "{especie} y {enfermedad}"),
    "frases_vacuna": (tr("Vacunar al ganado"), "{n}, {euros} y {dias}"),
    "frases_cuarentena_on": (tr("Poner la granja en cuarentena"), ""),
    "frases_cuarentena_off": (tr("Levantar la cuarentena"), ""),
    "frases_venta_despojos": (tr("Vender los despojos"), "{kg} y {euros}"),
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
        c("cria_pct", tr("Probabilidad diaria de cría de esta especie"), tr("Por ciento; vacío usa la del ajuste."), minimo=0, maximo=100, defecto=8),
        c("crias_parto", tr("Crías que nacen de una vez"), "entero", tr("Camadas: el cerdo tiene varias, la vaca una."), minimo=1, maximo=100, defecto=1),
        c("cria_min", tr("Adultos mínimos para criar"), "entero", "", minimo=1, maximo=100, defecto=2),
        c("cria_temporada", tr("Estaciones en las que cría"), "textos", tr("Primavera, verano, otoño, invierno. Vacío: todo el año.")),
        c("producto_temporada", tr("Estaciones en las que produce"), "textos", tr("Vacío: todo el año. La lana, por ejemplo, solo en primavera.")),
        c("sonido", tr("Cómo suena"), "ref", ref="sonido"),
    ]},
    "enfermedad_ganado": {"titulo": tr("Enfermedad del ganado"), "resumen": lambda d: tr("{n} ({i})").format(n=d.get("nombre", "?"), i=d.get("id", "?")), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Una palabra en minúscula: fiebre_aftosa, mastitis...")),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Como sale en los avisos: fiebre aftosa, mastitis.")),
        c("especies", tr("Especies a las que afecta"), "textos", tr("Un identificador de especie por línea.")),
        c("prod", tr("Lo que produce el animal enfermo"), tr("De 0 a 1: con 0,35 produce el 35 por ciento."), minimo=0, maximo=1, defecto=0.5),
        c("muerte", tr("Probabilidad diaria de muerte"), tr("Por ciento mientras dura el brote."), minimo=0, maximo=100, defecto=6),
        c("dias", tr("Días que dura el brote"), "entero", "", minimo=1, maximo=365, defecto=4),
        c("contagio", tr("Probabilidad diaria de contagiar a otro animal"), tr("Por ciento."), minimo=0, maximo=100, defecto=25),
    ]},
}
SECCIONES = [("ganaderia", tr("Ganadería: números y frases"), "ajuste_ganaderia"),
             ("especies_ganaderia", tr("Ganadería: especies"), "especie_ganaderia"),
             ("enfermedades_ganado", tr("Ganadería: enfermedades"), "enfermedad_ganado")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "mundo_vida"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES