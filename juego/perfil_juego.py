"""Cómo quieres jugar: solo acción, vida completa o a tu gusto.

Un perfil pone de una vez un montón de opciones: «solo acción» apaga la vida social, la familia, el campo y las necesidades;
«vida completa» lo enciende todo, también las necesidades y los hijos, que de serie vienen apagados. «A mi gusto» no toca
nada y, si había un perfil puesto, devuelve cada opción a como estaba, salvo las que hayas cambiado a mano después.
Ningún perfil borra nada de la partida: tu pareja, tus hijos o tu granja siguen donde estaban y vuelven al quitarlo.

Se elige al empezar una partida, en el asistente y en Opciones. Es la opción «perfil_juego»: ponerla, desde donde sea,
aplica el perfil (config.AL_CAMBIAR), y lo que había queda en «perfil_previo». Con «solo acción», el móvil esconde además
las aplicaciones de lo que está apagado (opción «perfil_esconde»). Los perfiles están en los datos (perfiles_juego)."""
from . import config
from .i18n import tr
from .menus import Opcion

_APAGAR = {
    # la gente
    "pareja_familiar": False, "red_social_movil": False, "muelle_gente": False, "persona_esquiva": "no", "citas_vuelven": "nunca", "llevar_conocidos": "no",
    "planes_amigos": False, "conocidos_mas": False, "conocidos_calle": "no", "padrinos": False, "gustos_cumples": False, "suenos_gente": False, "prestar_coche": False,
    "prestar_coche_pide": "nunca", "celos_pareja": "nunca", "pareja_altibajos": "no", "pareja_infiel": "no", "pareja_complice": "no", "pareja_banda": "no",
    "pareja_oficio": "no", "fin_cita": "no", "pareja_invita": "no", "adicciones_pareja": "no", "mudanza_pareja": "no", "relaciones": False, "tu_casa": False, "salidas": False, "aficiones": False,
    "directo": False, "fans_prensa": False, "inquilinos_trato": "apagado", "marli_llamadas": False,
    # la familia
    "familia_prota": False, "tener_hijos": False, "embarazo_imprevisto": "no", "familia_cuidados": "nada", "familia_peligro": "nunca", "ninera": "no",
    "instituto": "no", "permiso_salir": "no", "ropa_hijos": False, "salidas_hijos": "no", "hijos_adultos": "no", "vida_en_casa": "no", "embarazo_mimos": "no",
    # el campo
    "granja": False, "acuicultura": "no", "conservera": "no", "litoral": "no", "bosque": "no", "silvicultura": "no", "agronomia": False, "sanidad_cultivos": "no",
    "ayuda_cultivos": False, "huerto": False, "frutales": False, "agroindustria": False, "registro_productos": False, "certificacion_campo": False,
    "merma_campo": "no", "agua_riego": False, "desastres_campo": "no", "despensa_campo": "no", "ganaderia": False, "retirada_veterinaria": False,
    "maquinaria_campo": "no", "ganado_aprovechar": False, "apicultura": "no", "riesgos_campo": "no", "campo_vida": False, "casa_rural": "no",
    "servicios_rurales": False, "emergencias_campo": "no", "campo_conflictos": "no", "campo_crimen": "no", "encargos_caza": False, "sucesos_campo": "nunca",
    # las necesidades y el cuerpo
    "vida_realista": False, "ir_al_bano": "no", "cafeina": "apagado", "enfermedades": "no", "cronicas": False, "estres": "no", "sueno_calidad": False,
    "ropa_olor": "no", "peinarse": "no", "envejecer": "no", "cuerpo_cambia": False, "cocina_pasos": "no", "limpiar_casa": "no", "puerta_sucio": "no",
}
_SERIE = [
    {"id": "gusto", "nombre": tr("a mi gusto"), "desc": tr("No cambia nada. Si tenías puesto otro perfil, cada opción vuelve a como estaba.")},
    {"id": "accion", "nombre": tr("solo acción"), "valores": _APAGAR,
     "desc": tr("Misiones, coches, bandas y policía. Se apagan la vida social, la familia, el campo y las necesidades, y sus aplicaciones se esconden del móvil. No se borra nada de tu partida.")},
    {"id": "completa", "nombre": tr("vida completa"), "valores": {"vida_realista": True, "tener_hijos": True, "cocina_pasos": "sencillo", "limpiar_casa": "suave", "puerta_sucio": "suave"}, "enciende": "accion",
     "desc": tr("Todo encendido: la vida social, la familia, los hijos, el campo, el hambre y el sueño, y también cocinar por pasos y limpiar la casa.")},
]
PERFILES = {}


def _leer(lineas):
    """{opción: valor} de las líneas «opción: valor» de los datos. En las de sí o no, sí o no."""
    out = {}
    for linea in lineas:
        clave, _, v = str(linea).partition(":")
        clave, v = clave.strip(), v.strip()
        out[clave] = v in ("sí", "si") if isinstance(config.POR_DEFECTO.get(clave), bool) else v
    return out


def configurar(d):
    """Los perfiles de los datos; los que falten, los de serie."""
    PERFILES.clear()
    PERFILES.update({x["id"]: x for x in _SERIE})
    for x in (d or {}).get("perfiles_juego") or []:
        if x.get("id") in PERFILES:
            PERFILES[x["id"]] = dict(PERFILES[x["id"]], **dict(x, valores=_leer(x.get("valores") or [])))


configurar({})


def _valida(clave, v):
    serie = config.POR_DEFECTO.get(clave)
    return serie is not None and type(v) is type(serie) and v in config.OPCIONES.get(clave, (v,))


def valores(cfg, ident):
    """{opción: valor} que pone un perfil. Con «enciende», las que ese otro perfil apaga y estén apagadas vuelven a la de serie."""
    pf = PERFILES[ident]
    out = {k: config.POR_DEFECTO[k] for k, apagada in (PERFILES.get(pf.get("enciende")) or {}).get("valores", {}).items() if k in config.POR_DEFECTO and cfg[k] == apagada}
    out.update(pf.get("valores") or {})
    return {k: v for k, v in out.items() if _valida(k, v)}


def aplicar(cfg, ident):
    """Pone un perfil. Antes, quita el que hubiera: solo se tocan las opciones que siguen como las dejó. Devuelve cuántas cambian."""
    if ident not in PERFILES:
        return 0
    if ident == cfg["perfil_juego"]:
        return 0
    antes = {k: cfg.v[k] for k in config.POR_DEFECTO}
    for k, (previo, puesto) in dict(cfg["perfil_previo"]).items():
        if _valida(k, previo) and cfg[k] == puesto:
            cfg.v[k] = previo
    nuevos = {k: v for k, v in valores(cfg, ident).items() if cfg[k] != v}
    cfg.v["perfil_previo"] = {k: [cfg[k], v] for k, v in nuevos.items()}
    cfg.v.update(nuevos)
    cfg.v["perfil_juego"] = ident
    return sum(1 for k, v in antes.items() if k not in ("perfil_juego", "perfil_previo") and cfg.v[k] != v)


config.AL_CAMBIAR["perfil_juego"] = aplicar


def nombre(ident):
    return PERFILES[ident]["nombre"]


# ====================================================================== el móvil
def sin_lo_apagado(p, lista):
    """Las opciones del móvil, ya con su tema, sin las de lo que apaga «solo acción». Lo que se haya vuelto a encender a mano, sale."""
    if p.cfg["perfil_juego"] != "accion" or not p.cfg["perfil_esconde"] or p.en_servidor:
        return lista
    fuera = [] if p.vida_sentimental() else [o for o in lista if o.tema_movil == "gente"]
    if not p.cfg["granja"]:
        campo = tr("El campo: granja, cultivos, ganado, caza y pesca")
        fuera += [o for o in lista if str(o.texto).startswith(campo)]
    return [o for o in lista if o not in fuera]


# ====================================================================== dónde se elige
def opcion_al_empezar(app):
    """En «Elige tu personaje»: cómo quieres jugar, con las flechas."""
    orden = config.OPCIONES["perfil_juego"]

    def cambiar(d):
        app.cfg["perfil_juego"] = orden[(orden.index(app.cfg["perfil_juego"]) + d) % len(orden)]
        app.cfg.guardar()
    return Opcion(lambda: tr("Cómo quieres jugar: {perfil}").format(perfil=nombre(app.cfg["perfil_juego"])), ajuste=cambiar, ayuda=ayuda())


def ayuda():
    return " ".join([tr("Izquierda y derecha para cambiar.")] + ["%s: %s" % (x["nombre"][:1].upper() + x["nombre"][1:], x["desc"]) for x in PERFILES.values()]
                    + [tr("Se cambia cuando quieras en Opciones, Vida, reputación y consecuencias, y cada opción se puede retocar a mano.")])


def opciones(si_no, lista_p, D):
    return [lista_p("perfil_juego", tr("Cómo quieres jugar"), {i: x["nombre"] for i, x in PERFILES.items()}, ayuda()),
            si_no("perfil_esconde", tr("Con «solo acción», esconder del móvil lo apagado"),
                  tr("Con sí, que es lo de serie, el móvil no enseña las aplicaciones de la gente ni la del campo mientras estén apagadas. Con no, siguen en su sitio."),
                  depende=D("perfil_juego", cuando=lambda c: c["perfil_juego"] == "accion"))]
