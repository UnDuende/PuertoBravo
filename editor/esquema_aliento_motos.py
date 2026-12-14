"""Esquema del editor para cansarse al correr, caerse de la moto y las puertas de los pasajeros (1.8.3;
data/datos/aliento_motos.json; juego/aliento.py, juego/motos.py y juego/pasajeros.py): sus números y sus frases. Añade
además a la ficha de los vehículos las marcas «de dos ruedas» y «de campo»."""
from juego.i18n import tr
from juego import aliento, motos, pasajeros, vehiculos_electricos


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_G_ALI = tr("El aliento")
_G_OPC = tr("Según la opción")
_G_RES = tr("La respiración")
_G_CAI = tr("La caída")
_G_CAS = tr("El casco")
_G_PUE = tr("Las puertas")

# clave: (etiqueta, grupo, ayuda, mínimo, máximo)
_NUM_ALIENTO = {
    "gasto_correr": (tr("Aliento que se gasta por segundo corriendo"), _G_ALI, tr("El aliento va de 0 a 100: con 1,6 se acaba en algo más de un minuto."), 0.05, 50),
    "recupera_andando": (tr("Aliento que se recupera por segundo andando"), _G_ALI, "", 0.05, 100),
    "recupera_quieto": (tr("Aliento que se recupera por segundo parado o en un vehículo"), _G_ALI, "", 0.05, 100),
    "aviso_pct": (tr("Por debajo de este aliento se avisa y se oye la respiración"), _G_ALI, tr("De 0 a 100. Con cero, solo al agotarte."), 0, 100),
    "recupera_pct": (tr("Aliento con el que se puede volver a correr"), _G_ALI, tr("De 1 a 100, tras agotarte."), 1, 100),
    "resistencia_aguante": (tr("Aguante de más por cada nivel de resistencia"), _G_ALI, tr("0,08 es un 8 por ciento más por nivel; al nivel 10, casi el doble."), 0, 2),
    "resistencia_recupera": (tr("Recuperación de más por cada nivel de resistencia"), _G_ALI, "", 0, 2),
    "lesion_gasto": (tr("Cuánto más se gasta con una lesión"), _G_ALI, tr("1 es lo mismo; 1,4, un 40 por ciento más."), 0.1, 10),
    "lesion_recupera": (tr("Cuánto se recupera con una lesión"), _G_ALI, tr("1 es lo mismo; 0,7, más despacio."), 0.1, 10),
    "adrenalina": (tr("Gasto huyendo de la policía"), _G_ALI, tr("Por debajo de 1 aguantas más cuando te buscan."), 0.05, 10),
    "poco_gasto": (tr("Gasto con poco aguante"), _G_OPC, tr("Opciones, Aguante al correr: poco."), 0.05, 10),
    "poco_recupera": (tr("Recuperación con poco aguante"), _G_OPC, "", 0.05, 10),
    "mucho_gasto": (tr("Gasto con mucho aguante"), _G_OPC, tr("Opciones, Aguante al correr: mucho."), 0.05, 10),
    "mucho_recupera": (tr("Recuperación con mucho aguante"), _G_OPC, "", 0.05, 10),
    "respira_cada": (tr("Segundos entre una respiración y la siguiente"), _G_RES, "", 0.3, 10),
    "respira_lenta": (tr("Multiplica esos segundos con la frecuencia lenta"), _G_RES, "", 0.1, 10),
    "respira_rapida": (tr("Multiplica esos segundos con la frecuencia rápida"), _G_RES, "", 0.1, 10),
    "respira_baja": (tr("Volumen con la respiración baja"), _G_RES, tr("1 es el normal."), 0.05, 3),
    "respira_alta": (tr("Volumen con la respiración alta"), _G_RES, "", 0.05, 3),
    "tono_mujer": (tr("Tono de la respiración de una protagonista"), _G_RES, tr("1 es el de un protagonista; más alto, más agudo."), 0.5, 2),
}
_FRASES_ALIENTO = {"frases_cansado": tr("Te falta el aliento"), "frases_agotado": tr("Te quedas sin aliento"), "frases_recuperado": tr("Recuperas el aliento")}

_NUM_CAIDA = {
    "vel_minima": (tr("Velocidad desde la que te caes al chocar"), _G_CAI, tr("En metros por segundo."), 0.5, 100),
    "dano_base": (tr("Daño de la caída"), _G_CAI, tr("Lo que quita siempre, sin casco."), 0, 200),
    "dano_ms": (tr("Daño de más por cada metro por segundo"), _G_CAI, tr("Por encima de la velocidad mínima."), 0, 50),
    "metros_despedido": (tr("Metros que sales despedido"), _G_CAI, tr("A unos 20 metros por segundo; más rápido, algo más lejos."), 0, 40),
    "lesion_vel": (tr("Velocidad desde la que te puedes lesionar"), _G_CAI, tr("Solo con los atropellos realistas puestos."), 0.5, 100),
    "lesion_pct": (tr("Probabilidad de lesionarte, por ciento"), _G_CAI, "", 0, 100),
    "leve_dano": (tr("Daño con las caídas leves"), _G_OPC, tr("Opciones, Caerse de la moto: leve. 1 es el normal."), 0, 10),
    "leve_vel": (tr("Velocidad para caerte con las caídas leves"), _G_OPC, tr("Multiplica la velocidad mínima."), 0.1, 10),
    "realista_dano": (tr("Daño con las caídas realistas"), _G_OPC, "", 0, 10),
    "realista_vel": (tr("Velocidad para caerte con las caídas realistas"), _G_OPC, "", 0.1, 10),
    "realista_lesion": (tr("Lesiones con las caídas realistas"), _G_OPC, tr("Multiplica la probabilidad de lesionarte."), 0.1, 10),
    "casco_pct": (tr("Daño que quita el casco, por ciento"), _G_CAS, "", 0, 100),
    "casco_lesion_pct": (tr("Lesiones que evita el casco, por ciento"), _G_CAS, "", 0, 100),
}
_FRASES_CAIDA = {
    "frases_caida": (tr("Te caes"), "{vehiculo} o {Vehiculo}"), "frases_casco": (tr("Con casco"), ""), "frases_sin_casco": (tr("Sin casco"), ""),
    "frases_tumbada": (tr("El vehículo queda en el suelo"), "{vehiculo} o {Vehiculo}"), "frases_levantar": (tr("Lo levantas"), "{vehiculo}"),
    "frases_ponerse_casco": (tr("Te pones el casco"), ""), "frases_aviso_casco": (tr("Vas sin casco"), ""),
}
_LISTAS_CAIDA = {
    "clases": (tr("Clases de masa que te tiran al suelo"), tr("Las de Clases de masa de los vehículos: moto y bici.")),
    "excluidos": (tr("Vehículos que no te tiran"), tr("Identificadores de vehículos, uno por línea: el buggy tiene jaula.")),
    "modelos_nuevos": (tr("Motos que solo salen por la calle con su opción"), tr("Identificadores, uno por línea: Opciones, Las motos nuevas también por la calle.")),
    "objeto_casco": (tr("Objeto que hace de casco"), tr("El identificador del objeto: casco_moto.")),
}
_NUM_PUERTAS = {
    "retraso_primero": (tr("Segundos hasta la primera puerta"), _G_PUE, tr("Después de la tuya."), 0, 10),
    "retraso_entre": (tr("Segundos entre una puerta y la siguiente"), _G_PUE, "", 0.05, 10),
    "maximo": (tr("Puertas como mucho en un coche"), _G_PUE, "", 1, 20),
    "maximo_dos_ruedas": (tr("Pasajeros como mucho en una moto"), _G_PUE, "", 1, 5),
    "pasajeros_autobus": (tr("Viajeros que bajan o suben en cada parada del autobús"), _G_PUE, "", 1, 20),
}
_ENTEROS = ("maximo", "maximo_dos_ruedas", "pasajeros_autobus")
_G_ELE = tr("Los eléctricos")
_NUM_ELECTRICOS = {
    "precio_kwh": (tr("Precio del kilovatio hora en los puntos de carga"), _G_ELE, tr("En euros. Una gasolinera puede poner el suyo, con precio_kwh en el mapa."), 0, 100),
    "puerta_cierra": (tr("Segundos entre el último viajero y el cierre de la puerta"), _G_PUE, tr("En las paradas del autobús."), 0, 10),
    "puerta_subir": (tr("Segundos que la puerta del autobús está abierta cuando subes o bajas tú"), _G_PUE, "", 0.1, 10),
}
_FRASES_ELECTRICOS = {
    "frases_sin_bateria": (tr("Te quedas sin batería"), ""), "frases_casi": (tr("Casi no queda batería"), ""), "frases_reserva": (tr("En reserva"), ""),
    "frases_no_arranca": (tr("No arranca sin batería"), ""), "frases_bidon": (tr("Un bidón no le sirve"), "{vehiculo}"),
    "frases_asistencia": (tr("La asistencia la carga"), "{kwh}"), "frases_carga_casa": (tr("Varios cargados en casa"), "{n}"),
    "frases_carga_casa_uno": (tr("Uno cargado en casa"), "{vehiculo}"),
}
_LISTAS_ELECTRICOS = {
    "modelos_nuevos": (tr("Eléctricos que solo salen por la calle con su opción"), tr("Identificadores, uno por línea: Opciones, Los vehículos eléctricos también por la calle.")),
    "sonido_puerta_abrir": (tr("Sonido de la puerta del autobús al abrirse"), tr("El nombre de un sonido del juego o de un mod.")),
    "sonido_puerta_cerrar": (tr("Sonido de la puerta del autobús al cerrarse"), tr("El nombre de un sonido del juego o de un mod.")),
    "sonido_carga": (tr("Sonido de la carga de la batería"), tr("El nombre de un sonido del juego o de un mod.")),
}


def _campos(aj, numeros, frases=None, listas=None):
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, grupo, ayuda, minimo, maximo = numeros[k]
        campos.append(c(k, e, "entero" if k in _ENTEROS else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=grupo,
                        defecto=int(serie) if float(serie).is_integer() else serie))
    for k in aj._l:
        if listas and k in listas:
            e, ayuda = listas[k]
            campos.append(c(k, e, "textos", ayuda, grupo=tr("Listas")))
            continue
        e, huecos = frases[k] if isinstance(frases[k], tuple) else (frases[k], "")
        campos.append(c(k, e, "textos", (tr("Una por línea; se dice una al azar. ") + (tr("Huecos: ") + huecos + "." if huecos else "")).strip(), grupo=tr("Frases")))
    return campos


ESQUEMAS = {
    "ajuste_aliento": {"titulo": tr("Cansarse al correr: números y frases"),
                       "resumen": lambda d: tr('Gasto {a} por segundo, aviso al {b}').format(a=d.get("gasto_correr", 1.6), b=d.get("aviso_pct", 25)),
                       "campos": _campos(aliento.AJ, _NUM_ALIENTO, _FRASES_ALIENTO)},
    "ajuste_caidas_moto": {"titulo": tr("Caerse de la moto y el casco: números y frases"),
                           "resumen": lambda d: tr('Desde {a} metros por segundo, casco {b} por ciento').format(a=d.get("vel_minima", 9), b=d.get("casco_pct", 45)),
                           "campos": _campos(motos.AJ, _NUM_CAIDA, _FRASES_CAIDA, _LISTAS_CAIDA)},
    "ajuste_puertas_pasajeros": {"titulo": tr("Las puertas de los pasajeros: números"),
                                 "resumen": lambda d: tr('Una puerta cada {a} segundos').format(a=d.get("retraso_entre", 0.55)),
                                 "campos": _campos(pasajeros.AJ, _NUM_PUERTAS)},
    "ajuste_vehiculos_electricos": {"titulo": tr("Los eléctricos y la puerta del autobús: números, frases y sonidos"),
                                    "resumen": lambda d: tr('El kilovatio hora a {a}').format(a=d.get("precio_kwh", 0.45)),
                                    "campos": _campos(vehiculos_electricos.AJ, _NUM_ELECTRICOS, _FRASES_ELECTRICOS, _LISTAS_ELECTRICOS)},
}
SECCIONES = [("aliento", tr("Cansarse al correr: números y frases"), "ajuste_aliento"),
             ("caidas_moto", tr("Caerse de la moto y el casco: números y frases"), "ajuste_caidas_moto"),
             ("puertas_pasajeros", tr("Las puertas de los pasajeros: números"), "ajuste_puertas_pasajeros"),
             ("vehiculos_electricos", tr("Los eléctricos y la puerta del autobús: números, frases y sonidos"), "ajuste_vehiculos_electricos")]

_CAMPOS_VEHICULO = [
    c("dos_ruedas", tr("Es de dos ruedas, como una moto"), "si_no", tr("Sin puerta ni cinturón; si te caes al chocar, sales despedido. Las motos con motor de moto, custom, eléctrico o de bici ya lo son.")),
    c("campo", tr("Va igual por tierra, hierba y arena"), "si_no", tr("Como la trail o un todoterreno: fuera del asfalto no se frena.")),
    c("electrico", tr("Es eléctrico: lleva batería en vez de depósito"), "si_no", tr("Con el combustible activado, se carga en los puntos de carga de las gasolineras, "
      "pagando el kilovatio hora, o en el garaje de casa, y no admite bidones de gasolina. Su depósito son los kilovatios hora de la batería.")),
]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    veh = esquemas.get("vehiculo")
    if veh is not None:
        pos = next((k for k, x in enumerate(veh["campos"]) if x["k"] == "desc"), len(veh["campos"]))
        for campo in _CAMPOS_VEHICULO:
            if not any(x["k"] == campo["k"] for x in veh["campos"]):
                veh["campos"].insert(pos, dict(campo))
                pos += 1
    pos = next((k for k, x in enumerate(secciones) if x[0] == "lesiones"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
