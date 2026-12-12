"""Esquema del editor para la policía por los dos lados (data/datos/vida.json, sección policia_equipo; juego/policia_equipo.py):
rendirse con la búsqueda alta, el compañero o la compañera de patrulla, la unidad que recoge a los esposados, lo que da el
rango, los detenidos vivos, el informe de las bajas y la cámara corporal con las denuncias."""
from juego.i18n import tr
from juego import policia_equipo


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_G_RENDIR = tr("Rendirse con las manos arriba")
_G_COMP = tr("El compañero o la compañera de patrulla")
_G_UNIDAD = tr("La unidad que recoge a los esposados")
_G_RANGO = tr("Lo que da el rango")
_G_CAMARA = tr("La cámara corporal y las denuncias")

# clave: (etiqueta, grupo, ayuda, mínimo, máximo)
_NUMEROS = {
    "rendicion_espera": (tr("Segundos con las manos arriba hasta que otro agente te esposa"), _G_RENDIR, tr("Si el agente que viene a por ti no llega hasta ti."), 1, 600),
    "rendicion_metros": (tr("Metros a los que tiene que estar ese agente"), _G_RENDIR, tr("Pasado el doble de tiempo, vale cualquier agente a cuatro veces esa distancia."), 1, 200),
    "companero_metros": (tr("Metros de la patrulla a partir de los que va a por ella"), _G_COMP, tr("Si corres detrás de alguien o llevas a alguien esposado."), 1, 1000),
    "companero_trae_min": (tr("Segundos que tarda en traerla, como poco"), _G_COMP, "", 0, 600),
    "companero_trae_max": (tr("Y como mucho"), _G_COMP, "", 1, 600),
    "companero_trae_vel": (tr("Metros por segundo a los que se cuenta lo que tarda"), _G_COMP, "", 0.5, 60),
    "companero_vel": (tr("Velocidad a pie al seguirte, en metros por segundo"), _G_COMP, "", 0.5, 15),
    "recogida_llegada": (tr("Segundos que tarda la unidad en llegar"), _G_UNIDAD, "", 1, 600),
    "recogida_paga": (tr("Lo que se paga del traslado, por ciento"), _G_UNIDAD, tr("Del extra de llevarlo tú a comisaría."), 0, 100),
    "rango_patrulla_fija": (tr("Rango desde el que tienes patrulla fija"), _G_RANGO, tr("0 es agente en prácticas, 1 agente, 2 oficial, 3 subinspector, 4 inspector y 5 comisario."), 0, 20),
    "patrulla_fija_blindaje": (tr("Aguante de la patrulla fija, por ciento del normal"), _G_RANGO, "", 10, 1000),
    "rango_equipo": (tr("Rango desde el que el armero te da mejor equipo"), _G_RANGO, "", 0, 20),
    "equipo_chaleco": (tr("Blindaje del chaleco del equipo"), _G_RANGO, tr("0, sin chaleco."), 0, 100),
    "equipo_municion": (tr("Munición de reserva de las armas del equipo"), _G_RANGO, "", 0, 1000),
    "rango_escuadron": (tr("Rango desde el que te acompaña el escuadrón"), _G_RANGO, tr("En las redadas y al detener a un cabecilla."), 0, 20),
    "escuadron_n": (tr("Agentes del escuadrón"), _G_RANGO, tr("0, sin escuadrón."), 0, 10),
    "escuadron_salud": (tr("Salud de cada agente del escuadrón"), _G_RANGO, "", 1, 1000),
    "vivo_extra": (tr("Euros de más por cada detenido vivo"), _G_RANGO, "", 0, 100000),
    "denuncia_pct": (tr("Probabilidad de una denuncia tras un aviso con detenidos o bajas, por ciento"), _G_CAMARA, tr("Con la opción en de vez en cuando; el doble si te pasaste."), 0, 100),
    "denuncia_pocas": (tr("Con pocas veces, por ciento de lo normal"), _G_CAMARA, "", 0, 1000),
    "denuncia_muchas": (tr("Con a menudo, por ciento de lo normal"), _G_CAMARA, "", 0, 1000),
    "denuncia_min": (tr("Segundos tras el aviso hasta la denuncia, como poco"), _G_CAMARA, "", 0, 3600),
    "denuncia_max": (tr("Y como mucho"), _G_CAMARA, "", 1, 3600),
    "chantaje_pct": (tr("De ellas, las que son un chantaje, por ciento"), _G_CAMARA, tr("Te piden dinero por no denunciarte."), 0, 100),
    "chantaje_euros": (tr("Euros que te piden en un chantaje"), _G_CAMARA, "", 1, 1000000),
    "denuncia_prospera": (tr("Probabilidad de que una denuncia sin grabación te cueste un apercibimiento, por ciento"), _G_CAMARA,
                          tr("Si en el aviso te pasaste, siempre."), 0, 100),
}
_DECIMALES = ("companero_trae_vel", "companero_vel")
_LISTAS = {
    "companeros": (tr("Nombres de los compañeros"), tr("Uno por línea.")),
    "companeras": (tr("Nombres de las compañeras"), tr("Uno por línea.")),
    "trato_companero": (tr("Cómo se dice «tu compañero»"), ""),
    "trato_companera": (tr("Cómo se dice «tu compañera»"), ""),
    "agentes_escuadron": (tr("Los agentes del escuadrón"), tr("Uno por línea, como se dicen en una frase: el agente Robles, la agente Lozano...")),
    "denunciantes": (tr("Quién te denuncia o te chantajea"), tr("Uno por línea, como empieza una frase.")),
    "equipo_armas": (tr("Armas del equipo del rango"), tr("Identificadores de armas.json, uno por línea.")),
    "nombre_chaleco": (tr("Cómo se dice el chaleco del equipo"), ""),
    "nombre_patrulla_fija": (tr("El nombre de la patrulla fija"), ""),
    "motivo_resistia": (tr("Motivo de la baja: se resistía"), ""),
    "motivo_rendido": (tr("Motivo de la baja: se había rendido o no se resistía"), ""),
    "motivo_denuncia": (tr("El motivo del apercibimiento por una denuncia"), ""),
    "motivo_investigacion": (tr("El motivo de una investigación por lo grabado"), ""),
}
_HUECOS = {
    "frases_turno_companero": "{nombre}, {quien}", "frases_trae": "{nombre}", "frases_trae_llega": "{nombre}, {situar}", "frases_companero_caido": "{nombre}",
    "frases_lleno_queda": "{nombre}, {plazas}", "frases_recogida_pedida": "{nombres}, {segundos}", "frases_recogida_llega": "{nombres}",
    "frases_equipo": "{lista}", "frases_escuadron": "{nombres}", "frases_vivos": "{euros}", "frases_informe": "{nombre}, {motivo}",
    "frases_camara_estado": "{estado}", "frases_chantaje": "{nombre}, {euros}", "frases_chantaje_grabado": "{nombre}", "frases_pagas": "{euros}",
    "frases_denuncia": "{nombre}",
}
_ETIQUETAS = {
    "frases_rendirse_pista": tr("Al llegar al nivel de búsqueda en que disparan: cómo rendirse"),
    "frases_rendicion_llega": tr("Cuando otro agente llega hasta ti y te esposa"),
    "frases_turno_companero": tr("Al empezar el turno con compañía"), "frases_trae": tr("Cuando va a por la patrulla"),
    "frases_trae_llega": tr("Cuando te trae la patrulla"), "frases_companero_caido": tr("Si cae herido o herida"),
    "frases_lleno_queda": tr("Quien no cabe en la patrulla"), "frases_recogida_pedida": tr("Al pedir la unidad"),
    "frases_recogida_llega": tr("Cuando llega la unidad"), "frases_recogida_no": tr("Si no hay nadie a quien recoger"),
    "frases_patrulla_fija": tr("La patrulla fija, al empezar el turno"), "frases_equipo": tr("El equipo del rango"),
    "frases_escuadron": tr("Cuando llega el escuadrón"), "frases_escuadron_fin": tr("Cuando se retira"), "frases_vivos": tr("La paga por los detenidos vivos"),
    "frases_informe": tr("El informe de una baja"), "frases_camara_estado": tr("La cámara, al empezar el turno"),
    "frases_camara_on": tr("Al encender la cámara"), "frases_camara_off": tr("Al apagarla"), "frases_camara_investiga": tr("Un exceso grabado en un aviso"),
    "frases_camara_falta": tr("Una falta grabada fuera de un aviso"), "frases_chantaje": tr("El chantaje"), "frases_chantaje_grabado": tr("El chantaje, con el aviso grabado"),
    "frases_pagas": tr("Si pagas el chantaje"), "frases_denuncia": tr("La denuncia"), "frases_denuncia_grabada": tr("La denuncia, desmentida por la grabación"),
    "frases_denuncia_archivada": tr("La denuncia, archivada sin pruebas"),
}


def _campos_ajuste():
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in policia_equipo.AJ._n.items():
        e, grupo, ayuda, minimo, maximo = _NUMEROS[k]
        entero = float(serie).is_integer() and k not in _DECIMALES
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=grupo,
                        defecto=int(serie) if entero else serie))
    for k in policia_equipo.AJ._l:
        if k in _LISTAS:
            e, ayuda = _LISTAS[k]
            campos.append(c(k, e, "textos", ayuda, grupo=tr("Listas")))
            continue
        huecos = _HUECOS.get(k, "")
        campos.append(c(k, _ETIQUETAS.get(k) or k.replace("frases_", "").replace("_", " ").capitalize(), "textos",
                        (tr("Una por línea; se dice una al azar. ") + (tr("Huecos: ") + huecos + "." if huecos else "")).strip()
                        + tr(" Las marcas como [o|a] eligen la forma del protagonista."), grupo=tr("Frases")))
    return campos


ESQUEMAS = {
    "ajuste_policia_equipo": {"titulo": tr("La policía: compañero, rango, cámara corporal y rendirse"),
                              "resumen": lambda d: tr("Escuadrón de {n} desde el rango {r}").format(n=d.get("escuadron_n", 3), r=d.get("rango_escuadron", 4)),
                              "campos": _campos_ajuste()},
}
SECCIONES = [("policia_equipo", tr("La policía: compañero, rango, cámara corporal y rendirse"), "ajuste_policia_equipo")]
assert set(_NUMEROS) == set(policia_equipo.AJ._n)


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    if any(s[0] == "policia_equipo" for s in secciones):
        return
    pos = next((k for k, x in enumerate(secciones) if x[0] == "policia_oficio"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
