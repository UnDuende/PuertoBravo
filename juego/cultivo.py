"""Lo común de todo lo que se siembra: la parcela de la cooperativa (trabajos_mundo.py) y los bancales del huerto de la
granja (huerto.py) crecen con las mismas reglas, cada uno con sus números.

Un cultivo en pie es un diccionario con el día de la siembra, el agua, las malas hierbas y la salud (de 0 a 100, o algo
más si la tierra se labró). Cada día la tierra se seca (más en verano) o la lluvia la riega, crecen las hierbas, y la
salud baja si falta agua, si hay hierbas o si la planta está fuera de su estación, y sube un poco si todo va bien. Lo que
cambian el suelo y las plagas (sanidad_cultivos.py) llega como un ajuste más de la salud. Cuando está lista hay unos días
para cosecharla; después se echa a perder.

Aquí no se dice nada ni suena nada: quien llama decide qué contar según lo que haya pasado."""

# Los números de un cultivo, con lo de serie; cada uno pone los suyos de sus Ajustes.
SERIE = {"agua_dia": 25.0, "agua_verano": 40.0, "lluvia": 40.0, "hierba_dia": 12.0, "dano_seca": 15.0, "dano_hierba": 10.0,
         "dano_fuera": 20.0, "mejora": 5.0, "pasada_dias": 4, "dano_pasada": 20.0, "tope": 100.0, "agua_min": 25.0, "hierba_max": 60.0}


def num(d, k, serie=0.0):
    """Un número de un dato (un cultivo de los datos, una hortaliza...), o el de serie si falta o viene mal."""
    try:
        return float(d.get(k, serie))
    except (TypeError, ValueError, AttributeError):
        return float(serie)


def dias(sp):
    return max(1, int(num(sp, "dias", 7)))


def estaciones_crece(sp):
    return list(sp.get("crece") or sp.get("siembra") or [])


def faltan(c, sp, dia):
    """Días que le faltan para estar listo (cero o menos: listo)."""
    return int(c.get("siembra", dia)) + dias(sp) - int(dia)


def lista(c, sp, dia):
    return faltan(c, sp, dia) <= 0


def kilos(sp, salud, factor=1.0, tope=115.0):
    """Los kilos de una cosecha: los de una cosecha perfecta, por la salud con la que llega y por lo que diga el suelo."""
    return max(0, int(num(sp, "kg", 100) * max(0.0, min(float(tope), float(salud))) / 100.0 * max(0.0, float(factor))))


def danar(c, pct):
    """Un daño de fuera a un cultivo en pie (los jabalíes que lo pisotean y se lo comen): le quita esa salud. Devuelve True si
    se ha perdido del todo; quien llama decide qué contar."""
    c["salud"] = max(0.0, float(c.get("salud", 100)) - max(0.0, float(pct)))
    return c["salud"] <= 0


def crecer(c, sp, est, lluvia, dia, n, ajuste=0.0, invernadero=False):
    """Un día de un cultivo en pie. Cambia c y devuelve lo que ha pasado, un conjunto con «seca», «hierba», «fuera»,
    «lista» (la primera vez que está para cosechar), «pasada» (se le pasa la cosecha) y «perdida» (se ha secado del todo).
    Bajo invernadero la lluvia no riega, la tierra se seca menos y la estación no importa."""
    v = dict(SERIE)
    v.update(n or {})
    pasa = set()
    agua = float(c.get("agua", 0))
    if invernadero:
        agua -= v["agua_dia"]
    elif lluvia:
        agua += v["lluvia"]
    else:
        agua -= v["agua_verano"] if est == "verano" else v["agua_dia"]
    c["agua"] = max(0.0, min(100.0, agua))
    c["hierba"] = min(100.0, float(c.get("hierba", 0)) + v["hierba_dia"])
    salud = float(c.get("salud", 100)) + float(ajuste)
    if c["agua"] < v["agua_min"]:
        salud -= v["dano_seca"]
        pasa.add("seca")
    if c["hierba"] > v["hierba_max"]:
        salud -= v["dano_hierba"]
        pasa.add("hierba")
    if not invernadero and est not in estaciones_crece(sp):
        salud -= v["dano_fuera"]
        pasa.add("fuera")
    if not pasa:
        salud += v["mejora"]
    if lista(c, sp, dia):
        if -faltan(c, sp, dia) >= int(v["pasada_dias"]):
            salud -= v["dano_pasada"]
            pasa.add("pasada")
        elif not c.get("lista_dicha"):
            c["lista_dicha"] = True
            pasa.add("lista")
    c["salud"] = max(0.0, min(float(v["tope"]), salud))
    if c["salud"] <= 0:
        pasa.add("perdida")
    return pasa
