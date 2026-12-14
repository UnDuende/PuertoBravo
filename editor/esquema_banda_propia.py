"""Esquema del editor para tu banda como organización (versión 1.8.1, issue 73; data/datos/banda_propia.json,
juego/banda_propia.py): los números y las frases, los rangos de la banda y las sedes."""
from juego.i18n import tr
from juego import banda_propia


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_G_TAMANO = tr("El tamaño de la banda")
_G_MANDO = tr("El mando y los ascensos")
_G_TAREAS = tr("Las tareas")
_G_CANDIDATOS = tr("Los que piden entrar")
_G_DISOLVER = tr("Disolver la banda")

# clave: (etiqueta, grupo, ayuda, mínimo, máximo)
_NUMEROS = {
    "tope": (tr("Lo más que puede mantener un jefe en su banda"), _G_TAMANO, tr("Con una sede. Cada sede más lo sube, según la opción El tope de tu banda."), 1, 500),
    "tope_por_sede": (tr("Lo que sube el tope cada sede de más"), _G_TAMANO, tr("Con la opción en crece con tus sedes."), 0, 500),
    "tope_max": (tr("Hasta dónde puede subir el tope con las sedes"), _G_TAMANO, "", 1, 5000),
    "tope_sin": (tr("El tope con la opción sin tope"), _G_TAMANO, tr("Solo te limitan tus barrios, tus sedes y tu fama."), 1, 5000),
    "cupo_base": (tr("Gente que se puede mantener con el primer barrio, aparte de lo demás"), _G_TAMANO, "", 0, 100),
    "por_barrio": (tr("Gente de más por cada barrio tuyo"), _G_TAMANO, "", 0, 20),
    "fama_por_plaza": (tr("Puntos de fama por cada uno de más"), _G_TAMANO, tr("Con cero, la fama no cuenta."), 0, 1000),
    "fama_plazas_max": (tr("Gente de más por la fama, como mucho"), _G_TAMANO, "", 0, 200),
    "acompanan_max": (tr("Los que te acompañan a la vez cuando los llamas, como mucho"), _G_TAMANO, tr("Para que se pueda jugar: el resto se queda esperando o a sus tareas."), 1, 30),
    "jefe_a_cargo": (tr("De cuántos de los tuyos te ocupas tú"), _G_MANDO, tr("Los demás necesitan un capo o el lugarteniente que se ocupe de ellos."), 1, 200),
    "descontrol_resta": (tr("Lealtad que pierde cada día quien no tiene a nadie que se ocupe de él"), _G_MANDO, "", 0, 100),
    "merito_tarea": (tr("Méritos por cada día de tarea"), _G_MANDO, "", 0, 100),
    "merito_golpe": (tr("Méritos por cada golpe preparado que sale bien"), _G_MANDO, "", 0, 100),
    "merito_defensa": (tr("Méritos por frustrar o rechazar un ataque"), _G_MANDO, "", 0, 100),
    "ascenso_lealtad": (tr("Lealtad que gana quien asciende"), _G_MANDO, "", 0, 100),
    "degradar_lealtad": (tr("Lealtad que pierde quien es degradado"), _G_MANDO, "", 0, 100),
    "pide_ascenso_dias": (tr("Días que espera un ascenso merecido antes de quejarse"), _G_MANDO, "", 1, 365),
    "pide_ascenso_resta": (tr("Lealtad que pierde al quejarse"), _G_MANDO, "", 0, 100),
    "proteccion_min": (tr("Lo que trae al día quien cobra protección, como poco"), _G_TAREAS, tr("Más con su rango y su experiencia."), 0, 100000),
    "proteccion_max": (tr("Y como mucho"), _G_TAREAS, "", 0, 100000),
    "proteccion_detencion": (tr("De cada cien días, cuántos detienen a quien cobra protección"), _G_TAREAS, "", 0, 100),
    "proteccion_baja_dias": (tr("Días que pasa detenido"), _G_TAREAS, "", 1, 60),
    "proteccion_barrio": (tr("Lealtad del barrio que se pierde cada día por cobrarle"), _G_TAREAS, "", 0, 100),
    "vigilar_frustra": (tr("Probabilidad de que quien vigila un barrio frustre un ataque, por ciento"), _G_TAREAS, tr("Por cada uno que vigila, hasta noventa."), 0, 100),
    "vigilar_barrio": (tr("Lealtad que gana cada día un barrio vigilado"), _G_TAREAS, "", 0, 100),
    "defensa_por_defensor": (tr("Defensa que suma cada uno que defiende un barrio, ante un asalto"), _G_TAREAS, tr("La defensa va de cero a cien."), 0, 100),
    "defender_repele": (tr("Probabilidad de que los que defienden un barrio echen un ataque, por ciento"), _G_TAREAS, tr("Por cada uno que defiende, hasta noventa y dos."), 0, 100),
    "defender_ultima_pct": (tr("Fuerza de los que defienden un barrio cuando vence el plazo y no has ido, por ciento"), _G_TAREAS,
                            tr("Cien es la misma probabilidad de echar el ataque que de costumbre; ciento cincuenta, la mitad más. Con cero no aguantan y el barrio se pierde."), 0, 500),
    "defender_herido": (tr("Probabilidad de que uno salga herido al echarlos, por ciento"), _G_TAREAS, "", 0, 100),
    "defender_muere": (tr("Probabilidad de que uno caiga al echarlos, por ciento"), _G_TAREAS, "", 0, 100),
    "herido_dias": (tr("Días de baja de un herido"), _G_TAREAS, "", 1, 60),
    "peso_hasta": (tr("Los de tu banda que cuentan enteros en una pelea o una defensa"), _G_TAREAS, tr("Los demás cuentan menos: no caben todos en la misma calle."), 1, 500),
    "peso_resto_pct": (tr("Lo que cuenta cada uno de los demás, por ciento"), _G_TAREAS, "", 0, 100),
    "policia_por_diez": (tr("Probabilidad al día de una detención por cada diez de los tuyos, por ciento"), _G_TAREAS, tr("Con menos de diez, nunca."), 0, 100),
    "policia_baja_dias": (tr("Días que pasa detenido"), _G_TAREAS, "", 1, 60),
    "candidato_prob": (tr("Probabilidad al día de que alguien pida entrar, por ciento"), _G_CANDIDATOS, "", 0, 100),
    "candidato_fama": (tr("Lo que suma a esa probabilidad cada punto de fama"), _G_CANDIDATOS, "", 0, 10),
    "candidato_max": (tr("Los que pueden estar esperando a la vez"), _G_CANDIDATOS, "", 1, 20),
    "candidato_dias": (tr("Días que esperan una respuesta"), _G_CANDIDATOS, "", 1, 60),
    "candidato_pct": (tr("Lo que cuesta aceptarle, por ciento de lo que cuesta reclutar"), _G_CANDIDATOS, "", 0, 1000),
    "devolucion_pct": (tr("Lo que te devuelven de lo invertido al disolverla, por ciento"), _G_DISOLVER, tr("Lo invertido: reclutas, la sede, los barrios comprados, los refuerzos y lo puesto en los barrios."), 0, 100),
    "refundar_dias": (tr("Días hasta que puedes volver a reclutar"), _G_DISOLVER, "", 0, 365),
    "calma_dias": (tr("Días que tardan en olvidarte las bandas enemigas"), _G_DISOLVER, tr("Con cero, te olvidan al momento."), 0, 365),
    "enfria_dia": (tr("Lo que se enfría cada día la enemistad con cada banda"), _G_DISOLVER, tr("De menos cien a cien."), 1, 200),
    "represalia_prob": (tr("Probabilidad al día de que una banda que va a por ti venga a buscarte, por ciento"), _G_DISOLVER, "", 0, 100),
    "represalia_min": (tr("Los que vienen, como poco"), _G_DISOLVER, "", 1, 10),
    "represalia_max": (tr("Y como mucho"), _G_DISOLVER, "", 1, 10),
    "rep_devolver": (tr("Lo que mejora tu trato con una banda al devolverle un barrio"), _G_DISOLVER, "", 0, 100),
    "fin_rep": (tr("Cómo te llevas, como poco, con las bandas enemigas al final de la calma"), _G_DISOLVER, tr("De menos cien a cien: con cero, ni amigos ni enemigos."), -100, 100),
    "despedidas_dichas": (tr("Despedidas que se dicen una a una al disolverla"), _G_DISOLVER, tr("Las demás se resumen."), 0, 100),
}
_FRASES = {
    "frases_despedida_leal": (tr("Se despide alguien que te quiere"), "{n}, {rango}, {alias} y {banda}"),
    "frases_despedida_normal": (tr("Se despide alguien que va tirando"), "{n}, {rango}, {alias} y {banda}"),
    "frases_despedida_rencor": (tr("Se va alguien quemado"), "{n}, {rango}, {alias} y {banda}"),
    "frases_disuelta": (tr("La banda se disuelve"), "{banda}"),
    "frases_barrio_devuelto": (tr("Un barrio vuelve a su banda"), "{barrio} y {banda}"), "frases_barrio_libre": (tr("Un barrio queda libre"), "{barrio}"),
    "frases_calma_fin": (tr("Las bandas te olvidan"), ""), "frases_represalia_calma": (tr("Una banda viene a buscarte tras disolverla"), "{banda}"),
    "frases_proteccion": (tr("Alguien trae lo de la protección"), "{n}, {barrio} y {euros}"), "frases_proteccion_detenido": (tr("Detienen a quien cobra protección"), "{n} y {barrio}"),
    "frases_vigilar_frustra": (tr("Quien vigila frustra un ataque"), "{n}, {banda} y {barrio}"), "frases_defender_repele": (tr("Los que defienden echan un ataque"), "{n}, {banda} y {barrio}"),
    "frases_defensor_herido": (tr("Uno sale herido"), "{n}"), "frases_defensor_muere": (tr("Uno cae"), "{n}"),
    "frases_ascenso": (tr("Alguien asciende"), "{n} y {rango}"), "frases_degradar": (tr("Alguien es degradado"), "{n} y {rango}"),
    "frases_pide_ascenso": (tr("Alguien se queja de que no asciende"), "{n} y {rango}"), "frases_candidato": (tr("Alguien pide entrar"), "{n} y {banda}"),
    "frases_descontrol": (tr("Hay gente sin nadie que se ocupe de ella"), "{cuantos}"), "frases_detenido_policia": (tr("La policía detiene a uno de los tuyos"), "{n}"),
    "frases_sede": (tr("Estrenáis sede"), "{sede}"),
}


def _campos(aj):
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, grupo, ayuda, minimo, maximo = _NUMEROS[k]
        decimal = not float(serie).is_integer() or k in ("candidato_fama", "por_barrio")
        campos.append(c(k, e, "decimal" if decimal else "entero", ayuda, minimo=minimo, maximo=maximo, grupo=grupo,
                        defecto=int(serie) if float(serie).is_integer() else serie))
    for k in aj._l:
        e, huecos = _FRASES[k]
        campos.append(c(k, e, "textos", (tr("Una por línea; se dice una al azar. ") + (tr("Huecos: ") + huecos + "." if huecos else "")).strip(), grupo=tr("Frases")))
    return campos


ESQUEMAS = {
    "ajuste_banda_propia": {"titulo": tr("Tu banda: números y frases"),
                            "resumen": lambda d: tr('Hasta {t} en la banda').format(t=d.get("tope", 60)), "campos": _campos(banda_propia.AJ)},
    "rango_banda": {"titulo": tr("Rango de la banda"), "resumen": lambda d: tr('{n}: nivel {v}').format(n=d.get("nombre", "?"), v=d.get("nivel", 0)), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Quien sea de una partida anterior es soldado; quien entra, del rango de nivel más bajo.")),
        c("nombre", tr("Nombre"), req=True), c("nombre_f", tr("Nombre en femenino"), ayuda=tr("Sin valor, el mismo.")),
        c("nivel", tr("Nivel"), "entero", tr("De menos a más: se asciende de uno al siguiente."), minimo=0, maximo=100, defecto=0),
        c("sueldo_pct", tr("Lo que cobra, por ciento de la paga"), "entero", minimo=0, maximo=10000, defecto=100),
        c("meritos", tr("Méritos para llegar a este rango"), "entero", minimo=0, maximo=10000, defecto=0),
        c("lealtad", tr("Lealtad para llegar a este rango"), "entero", minimo=0, maximo=100, defecto=0),
        c("a_cargo", tr("De cuántos de los tuyos se ocupa"), "entero", tr("Con cero, de nadie."), minimo=0, maximo=500, defecto=0),
        c("maximo", tr("Cuántos puede haber con este rango"), "entero", tr("Con cero, sin límite."), minimo=0, maximo=500, defecto=0),
        c("por_cada", tr("Uno por cada tantos de la banda"), "entero", tr("Con cero, sin límite."), minimo=0, maximo=500, defecto=0),
        c("rinde_pct", tr("Lo que rinde de más en sus tareas, por ciento"), "entero", minimo=0, maximo=1000, defecto=0),
        c("lealtad_grupo", tr("Lealtad que da cada día a los que tiene a su cargo"), "entero", minimo=0, maximo=10, defecto=0),
        c("desc", tr("Qué es"), "largo")]},
    "sede_banda": {"titulo": tr("Sede de la banda"), "resumen": lambda d: tr('{n}: {p} más').format(n=d.get("nombre", "?"), p=d.get("plazas", 0)), "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre, con su artículo"), req=True),
        c("precio", tr("Precio"), "entero", minimo=0, maximo=100000000, defecto=5000),
        c("plazas", tr("Gente de más que se puede mantener"), "entero", minimo=0, maximo=500, defecto=5),
        c("mantenimiento", tr("Lo que cuesta cada medianoche"), "entero", minimo=0, maximo=1000000, defecto=0),
        c("barrios_min", tr("Barrios que hacen falta"), "entero", minimo=0, maximo=200, defecto=1),
        c("fama_min", tr("Fama que hace falta"), "entero", minimo=0, maximo=1000, defecto=0),
        c("desc", tr("Cómo es"), "largo")]},
}
SECCIONES = [("banda_propia", tr("Tu banda: números y frases"), "ajuste_banda_propia"), ("rangos_banda", tr("Rangos de tu banda"), "rango_banda"),
             ("sedes_banda", tr("Sedes de tu banda"), "sede_banda")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "capo"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
