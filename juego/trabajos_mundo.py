"""Trabajos de los que el mundo ya habla (issue 68, versión 1.8.1): la mina La Esperanza de Monteferro, el campo de
Villaseca con la cooperativa del tío Anselmo y el ferry a las islas.

- La mina (minas, en los datos): turnos de mañana, tarde y noche. Se baja en la jaula, se recorren las galerías de oído
  hasta el tajo, se perforan los barrenos, se espera la pega en el refugio, se sanea el techo con el pico y se carga el
  mineral en las vagonetas. Cruje el entibado, salta el detector de grisú, pesa el cansancio y hay accidentes. Es el
  trabajo mejor pagado del juego, con su plus de peligrosidad y el de nocturnidad. La mina enlaza con la historia: es de la
  compañía de Belmonte; durante la huelga (desde «La ciudad de hierro») se une uno al piquete o se cruza de esquirol; y
  cuando pasa a la cooperativa de los mineros («Huelga general»), mejoran el sueldo, la nómina y la seguridad.
- El campo (campos, faenas_campo y cultivos): jornales para la cooperativa de Anselmo según la estación y el tiempo: arar
  y cosechar con el tractor siguiendo el surco de oído, varear la aceituna, vendimiar y cargar sacos. Y una parcela
  alquilada: se siembra lo que toque en la estación, se riega, se escarda, se cosecha y se vende en la cooperativa. La
  lluvia riega; el verano seca; un cultivo fuera de su estación sufre. Las reglas de lo que crece están en cultivo.py (las
  comparte el huerto de la granja); el suelo y las plagas, en sanidad_cultivos.py; el silo y la calidad, en agronomia.py.
- El ferry (lineas_ferry): la terminal de Puerto Bravo y el muelle de Isla Tortuga tienen su horario, el último a
  medianoche. De pasajero se compra el billete y la travesía se vive con la megafonía, el mar y la cafetería. De
  marinero se larga y se toma amarras a la voz del contramaestre, se atiende al pasaje y se lanza la estacha. Con la
  licencia de patrón de pasaje se lleva el ferry desde el puente.

Todo encaja en la vida honrada (honrado.py): cada sitio tiene su contrato fijo (empleos_fijos de vida.json: minería,
campo y naviera) con su jefe, sus turnos, sus evaluaciones, sus ascensos y su prestigio, y cada turno cuenta. Los
números, las frases, las minas, las faenas, los cultivos y las líneas del ferry están en trabajos_mundo.json, editables
con el editor de mods. Las pantallas que se juegan están en faenas.py. La opción «Trabajos de la mina, el campo y el
ferry» lo apaga todo: entonces la mina, la cooperativa y la terminal son lo que eran. En un servidor en línea no se
trabaja en ellos (la pantalla para el mundo, como la cabina del tren); el billete del ferry sí se compra, como el del
autobús. La parcela sí se lleva en un servidor con la capacidad «vida» (sistema parcela_campo de contenido.py): es
privada, y el dinero de la cosecha se justifica con contenido.ingreso; labrarla con el tractor, no, que es una faena.
"""
from .i18n import tr
import random

from . import contenido, cultivo
from .ajustes import Ajustes

AJ = Ajustes("trabajos_mundo", {
    # la mina: la paga
    "mina_paga_turno": 420, "mina_paga_vagoneta": 60, "mina_peligrosidad": 30, "mina_nocturnidad": 25, "mina_coop_paga": 20,
    "mina_esquirol_paga": 40, "mina_resta_error": 4, "mina_baja_pct": 50,
    # la mina: el turno
    "mina_horas": 8, "mina_espera_max": 3, "mina_tarde_max": 1, "mina_jaula_s": 8, "mina_cruces_min": 2, "mina_cruces_max": 4,
    "mina_pasos_tramo": 3, "mina_barrenos": 4, "mina_golpes_barreno": 3, "mina_refugio_s": 8, "mina_golpes_sanear": 4,
    "mina_vagonetas": 3, "mina_paladas": 4, "mina_empujes": 3,
    # la mina: el peligro y el cansancio
    "mina_crujido_cada": 40, "mina_grisu_cada": 70, "mina_reaccion_s": 6, "mina_grisu_s": 10, "mina_riesgo_coop": 60, "mina_reaccion_coop": 2,
    "mina_dano_derrumbe": 35, "mina_dano_grisu": 60, "mina_dano_voladura": 45, "mina_dano_mareo": 10, "mina_grave_salud": 30,
    "mina_cansancio_golpe": 1.5, "mina_cansancio_paso": 0.6, "mina_descanso": 25, "mina_agotado": 80,
    # la mina: la huelga
    "esquirol_prestigio": 6, "piquete_prestigio": 2, "piquete_animo": 6, "piquete_horas": 3,
    # el campo: los jornales
    "campo_horas": 6, "campo_jornal": 60, "campo_sin_confianza": 70,
    "campo_surcos": 4, "campo_largo": 90, "campo_vel": 4, "campo_deriva": 0.35, "campo_deriva_lluvia": 0.6, "campo_volante": 0.25,
    "campo_margen": 0.5, "campo_fuera": 1.4, "campo_cabecera": 12, "campo_paga_surco": 30,
    "campo_arboles": 4, "campo_ramas_min": 2, "campo_ramas_max": 4, "campo_kg_rama": 7, "campo_cubo_kg": 14, "campo_euros_kg": 0.5,
    "campo_sacos": 8, "campo_pasos_remolque": 3, "campo_euros_saco": 9, "campo_cansancio_saco": 7, "campo_espalda": 85, "campo_dano_espalda": 5,
    # la parcela
    "parcela_precio": 100, "parcela_dias": 14, "parcela_agua_dia": 25, "parcela_agua_verano": 40, "parcela_hierba_dia": 12,
    "parcela_dano_seca": 15, "parcela_dano_hierba": 10, "parcela_dano_fuera": 20, "parcela_mejora": 5, "parcela_labrada": 15,
    "parcela_pasada_dias": 4, "parcela_regar_horas": 1, "parcela_escardar_horas": 2, "parcela_cosechar_horas": 3, "parcela_labrar_surcos": 2,
    "parcela_precio_var": 15,
    # el ferry
    "ferry_espera_max": 4, "ferry_cafe": 2, "ferry_bocadillo": 5, "ferry_mareo_pct": 40, "ferry_seg": 6,
    "marinero_orden_s": 4, "marinero_ordenes": 6, "marinero_sucesos": 3, "marinero_resta": 10, "marinero_estachas": 3,
    "patron_metros": 2400, "patron_canal": 450, "patron_ancho": 40, "patron_lim_canal": 8, "patron_lim_mar": 18, "patron_vel_max": 20,
    "patron_puntos": 4, "patron_timon": 5, "patron_deriva": 0.5, "patron_deriva_lluvia": 1.4, "patron_atraque_vel": 2.5,
    "patron_megafonia": 700, "patron_velero_cada": 60, "patron_velero_s": 12, "patron_queja": 8, "patron_multa_golpe": 150,
    "patron_multa_canal": 60, "patron_multa_exceso": 40, "patron_puntual_extra": 25, "patron_escala": 6,
}, {
    # la mina
    "frases_mina_jaula": [tr("Te pones el casco, enciendes la lámpara y entras en la jaula con los compañeros del turno. La reja se cierra y bajáis al pozo: {metros} metros, a la planta {planta}.")],
    "frases_mina_abajo": [tr("La jaula se para con un golpe seco. Estás en la planta {planta}: huele a piedra mojada y a aceite. El tajo está al fondo, y desde allí te llega el ruido de los martillos: síguelo.")],
    "frases_mina_cruce": [tr("Un cruce de galerías: se puede seguir a la izquierda, a la derecha o de frente. Escucha de dónde vienen los martillos del tajo.")],
    "frases_mina_ciega": [tr("Esa galería está cerrada con tablas y un letrero de peligro: no se pasa. Vuelves al cruce."), tr("Esa galería se acaba en un hundimiento viejo. Das la vuelta y vuelves al cruce.")],
    "frases_mina_bien": [tr("Por aquí. Los martillos se oyen más cerca.")],
    "frases_mina_tajo": [tr("Llegas al tajo, el frente de arranque. {capataz} te da la perforadora: «Hoy toca dar {barrenos} barrenos. Luego, la pega, y a cargar».")],
    "frases_mina_barreno": [tr("Barreno hecho: llevas {n} de {total}.")],
    "frases_mina_pega": [tr("El artillero carga los barrenos de explosivo y grita: «¡Pega! ¡Todos al refugio!». Tienes {segundos} segundos: flecha abajo para retirarte.")],
    "frases_mina_pega_bien": [tr("Desde el refugio oyes la pega: un trueno sordo que hace temblar la galería. Cuando se asienta el polvo, volvéis al tajo.")],
    "frases_mina_pega_mal": [tr("¡No te has retirado a tiempo! La pega te alcanza con una lluvia de piedras.")],
    "frases_mina_sanear": [tr("Antes de cargar hay que sanear: con el pico, bajas las piedras sueltas del techo. Espacio para picar.")],
    "frases_mina_saneado": [tr("El techo suena firme. Ya se puede cargar el mineral.")],
    "frases_mina_cargar": [tr("Coge la pala: Intro para cargar el mineral en la vagoneta.")],
    "frases_mina_llena": [tr("Vagoneta llena. Empújala por los raíles hasta el pozo: flecha arriba.")],
    "frases_mina_vagoneta": [tr("Vagoneta enganchada en el pozo: llevas {n} de {total}.")],
    "frases_mina_cumplido": [tr("¡Turno cumplido! Suena la sirena del relevo. Volvéis a la jaula y subís a la luz.")],
    "frases_mina_crujido": [tr("¡Cruje el entibado a tu {lado}! Apártate ya: flecha abajo.")],
    "frases_mina_crujido_bien": [tr("Te apartas a tiempo: el costero cede y caen piedras justo donde estabas.")],
    "frases_mina_derrumbe": [tr("¡El entibado cede encima de ti! Caen piedras y una viga te da de lleno.")],
    "frases_mina_grisu": [tr("¡El detector pita: grisú! Ni una chispa: suelta la herramienta y retírate a la galería ventilada con flecha abajo.")],
    "frases_mina_grisu_bien": [tr("Esperas en la galería ventilada hasta que el detector se calla. El grisú se ha ido: vuelves al tajo.")],
    "frases_mina_grisu_explota": [tr("¡Saltan chispas con el grisú en el aire! Una llamarada recorre el tajo.")],
    "frases_mina_mareo": [tr("No te has retirado y el gas te marea: la cabeza te da vueltas hasta que la ventilación lo limpia.")],
    "frases_mina_agotado": [tr("Estás agotad[o|a]: los brazos no te responden y así llegan los accidentes. Descansa un momento con la R.")],
    "frases_mina_descanso": [tr("Te sientas en una piedra, bebes agua de la cantimplora y recuperas el aliento.")],
    "frases_mina_herido": [tr("Te has llevado un buen golpe, pero puedes seguir.")],
    "frases_mina_grave": [tr("Accidente grave. Los compañeros te sacan en camilla hasta la jaula y de allí al Hospital Minero. La mutua te paga la baja: {euros} euros.")],
    "frases_mina_paga": [tr("Cobras el turno: {euros} euros. {detalle}")],
    "frases_mina_coop": [tr("Desde que la mina es de la cooperativa, hay entibado nuevo, más ventilación y mejor sueldo. Carmela lo dijo: la mina es de quien la trabaja.")],
    "frases_mina_huelga": [tr("En la bocamina hay un piquete: los mineros están en huelga contra la compañía de Belmonte. Nadie baja.")],
    "frases_piquete": [tr("Te pones con los del piquete en la bocamina. Hogueras en bidones, café de puchero y canciones. Los mineros no olvidan quién estuvo con ellos.")],
    "frases_esquirol": [tr("Cruzas el piquete escoltado por los guardias de la compañía. Te llaman esquirol a la cara y alguien te escupe. La compañía paga bien a quien rompe la huelga.")],
    # el campo
    "frases_anselmo": [tr("{jefe} te mira de arriba abajo: «¿Vienes a trabajar o a hacer fotos? Trabajo hay, según lo que pida el campo»."), tr("{jefe}, con la boina calada: «El campo no espera a nadie. ¿Qué quieres hacer hoy?».")],
    "frases_anselmo_desconfia": [tr("{jefe} no se fía de los de la capital: «De momento, sacos. Cuando me demuestres algo, hablaremos de lo demás».")],
    "frases_tractor": [tr("Subes al tractor. Hay {surcos} surcos de {largo} metros. El tractor avanza solo: tú llevas el volante. El ruido de la tierra abierta te dice dónde está el surco: síguelo con las flechas izquierda y derecha. Al llegar a la cabecera, Intro para dar la vuelta.")],
    "frases_surco_bien": [tr("Surco {n} de {total} hecho, y bien derecho.")],
    "frases_surco_regular": [tr("Surco {n} de {total} hecho, algo torcido.")],
    "frases_cabecera": [tr("¡Cabecera! Intro para dar la vuelta.")],
    "frases_ribazo": [tr("Te has pasado de la cabecera y el tractor se mete en el ribazo. Sales marcha atrás y das la vuelta como puedes.")],
    "frases_fuera_surco": [tr("Te has salido del surco y has pisado lo arado. Vuelves a meter el tractor en la línea.")],
    "frases_recoleccion": [tr("{faena}: hay {arboles} {plantas}. Cada rama con fruto suena en su sitio: muévete con las flechas izquierda y derecha hasta tenerla delante, y Espacio para {accion}.")],
    "frases_arbol_fin": [tr("Has terminado {planta}. Llevas {kg} kilos.")],
    "frases_recoger_manta": [tr("La aceituna está en las mantas: recógelas con Intro y echa el fruto al remolque.")],
    "frases_cubo_lleno": [tr("El cubo va lleno: vacíalo en el remolque con Intro.")],
    "frases_sacos": [tr("En el almacén hay {sacos} sacos para cargar en el remolque. Espacio para echarte uno al hombro, flecha arriba para llevarlo y, en el remolque, Intro para dejarlo.")],
    "frases_espalda": [tr("¡Ay! Con tanto cansancio, el saco te da un tirón en la espalda. Descansa con la R.")],
    "frases_campo_paga": [tr("{jefe} te paga el jornal: {euros} euros. {detalle}")],
    "frases_campo_lluvia": [tr("Con esta lluvia el campo está hecho barro: hoy esa faena no se puede.")],
    # la parcela
    "frases_parcela_alquiler": [tr("{jefe} te da la llave del candado: la parcela de la vega es tuya {dias} días. «Cuídala, que la tierra se acuerda»."),],
    "frases_parcela_siembra": [tr("Siembras {cultivo} en tu parcela. Estará para cosechar en unos {dias} días, si la riegas y la escardas.")],
    "frases_parcela_regar": [tr("Abres la acequia y riegas la parcela. La tierra bebe con ganas.")],
    "frases_parcela_escardar": [tr("Pasas {horas} horas con la azada quitando malas hierbas. Te duelen los riñones, pero el cultivo respira.")],
    "frases_parcela_lista": [tr("Tu {cultivo} de la parcela de Villaseca está para cosechar. No lo dejes pasar.")],
    "frases_parcela_seca": [tr("Tu parcela de Villaseca está seca: el {cultivo} se resiente. Hay que regar.")],
    "frases_parcela_pasada": [tr("Se te ha pasado la cosecha de la parcela: el {cultivo} se ha echado a perder en parte.")],
    "frases_parcela_cosecha": [tr("Cosechas tu {cultivo}: {kg} kilos, guardados en el almacén de la cooperativa.")],
    "frases_parcela_venta": [tr("{jefe} pesa tu cosecha y te paga {euros} euros por {kg} kilos de {cultivo}. «No está mal para un[o|a] de la capital»."),],
    "frases_parcela_vence": [tr("Mañana se acaba el alquiler de tu parcela de Villaseca. Si no lo renuevas en la cooperativa, la pierdes con lo que tenga.")],
    "frases_parcela_perdida": [tr("Se ha acabado el alquiler de tu parcela de Villaseca y no lo has renovado: la cooperativa se la da a otro.")],
    # el ferry
    "frases_ferry_embarque": [tr("Enseñas el billete y subes por la rampa al {barco}. La bocina suena dos veces: zarpáis hacia {destino}.")],
    "frases_ferry_bienvenida": [tr("Ding, dong. «Buenos días, señoras y señores. La Naviera del Poniente les da la bienvenida a bordo del {barco}, con destino {destino}. La travesía durará unos {minutos} minutos. Los chalecos salvavidas están bajo los asientos»."),],
    "frases_ferry_cafeteria_abre": [tr("Ding, dong. «Les informamos de que la cafetería de la cubierta dos ya está abierta»."),],
    "frases_ferry_mar": [tr("El ferry se balancea despacio. Por las ventanas entra la luz del mar y el olor a sal."), tr("El motor vibra bajo los pies y las olas golpean el casco con un ritmo lento.")],
    "frases_ferry_delfines": [tr("Alguien grita en cubierta: «¡Delfines!». Un grupo salta junto a la proa durante un buen rato. Los niños aplauden.")],
    "frases_ferry_picado": [tr("Con el mal tiempo la mar se pica: el ferry cabecea y más de uno busca una bolsa.")],
    "frases_ferry_mareo": [tr("Te mareas: el estómago se te sube a la garganta. Respirar aire fresco ayuda.")],
    "frases_ferry_llegada": [tr("Ding, dong. «Señoras y señores, en breves momentos llegaremos a {destino}. Les rogamos que no olviden sus pertenencias. Gracias por viajar con nosotros»."),],
    "frases_ferry_atraca": [tr("El ferry atraca con un golpe suave contra las defensas del muelle. La rampa baja y bajas a tierra en {destino}. Son las {hora}.")],
    "frases_marinero": [tr("Te pones el mono de la naviera y el chaleco. El contramaestre, {contramaestre}, te espera en la cubierta de popa: «Atento a mis voces y no te duermas»."),],
    "frases_marinero_orden_bien": [tr("Hecho, y a tiempo."), tr("Bien: a la primera.")],
    "frases_marinero_orden_mal": [tr("{contramaestre} resopla: «Eso no. ¡Espabila!»."), tr("Tarde: lo hace otro compañero y {contramaestre} toma nota.")],
    "frases_marinero_estacha": [tr("Llegáis a {destino}. Hay que lanzar la estacha al bolardo del muelle: el bolardo suena y se mueve de un lado a otro con el balanceo. Lánzala con Espacio cuando lo oigas justo delante.")],
    "frases_marinero_estacha_bien": [tr("¡La estacha entra en el bolardo a la primera! El ferry queda amarrado.")],
    "frases_marinero_estacha_mal": [tr("La estacha cae al agua. La recoges y vuelves a intentarlo.")],
    "frases_marinero_paga": [tr("Fin de la travesía. La naviera te paga {euros} euros. {detalle}")],
    "frases_patron": [tr("Subes al puente del {barco}. Vas de patrón hasta {destino}: {distancia}. Flecha arriba y abajo llevan el telégrafo de máquinas, izquierda y derecha el timón. La baliza del puerto de destino suena hacia donde está: llévala delante. A la salida y a la llegada hay canal balizado y límite de velocidad.")],
    "frases_patron_paga": [tr("Ferry amarrado en {destino}. La naviera te paga {euros} euros. {detalle}")],
    "frases_patron_golpe": [tr("¡Llegas demasiado deprisa y el ferry golpea el muelle! Crujen las defensas y el pasaje se cae de los asientos.")],
    "frases_patron_canal": [tr("¡Te sales del canal balizado! La boya suena por {lado}: corrige el rumbo.")],
    "frases_patron_velero": [tr("Un velero se cruza por {lado}. Toca la bocina con la H para avisarle, o reduce.")],
    "frases_patron_velero_bien": [tr("El velero te ha oído y se aparta. Paso libre.")],
    "frases_patron_velero_mal": [tr("El velero pasa rozándote la proa. El patrón te grita algo por la radio y el pasaje se asusta.")],
    "frases_patron_sin_megafonia": [tr("El pasaje se agolpa en la rampa preguntando si ya hemos llegado: no has anunciado la llegada con la A.")],
}, cero=("mina_nocturnidad", "mina_coop_paga", "mina_esquirol_paga", "mina_resta_error", "esquirol_prestigio", "piquete_prestigio", "campo_jornal",
         "ferry_mareo_pct", "marinero_resta", "patron_multa_golpe", "patron_multa_canal", "patron_multa_exceso", "patron_puntual_extra", "parcela_precio_var",
         "mina_peligrosidad", "campo_deriva", "patron_deriva"))

MINAS = []          # las minas de los datos: el lugar, la compañía, la cooperativa, las misiones de la huelga y la cooperativa
CAMPOS = []         # las cooperativas del campo: el lugar, el jefe, la misión que da confianza y la parcela
FAENAS = []         # las faenas del campo: arar, cosechar, varear, vendimiar, cargar sacos...
CULTIVOS = []       # lo que se siembra en la parcela
FERRIS = []         # las líneas del ferry: el barco, las dos terminales, los horarios, el precio y la paga
_MINA_LUGAR, _CAMPO_LUGAR = {}, {}
TURNOS = (("manana", tr("de mañana"), 6 * 60), ("tarde", tr("de tarde"), 14 * 60), ("noche", tr("de noche"), 22 * 60))
NOMBRE_TRABAJO = {"minero": tr("miner[o|a]"), "jornalero": tr("jornaler[o|a]"), "marinero": tr("mariner[o|a]"), "patron": tr("patr[ón|ona] del ferry")}
TIPOS_FAENA = ("tractor", "recoleccion", "sacos")
# Los nombres de los cultivos de serie son una palabra en minúscula: así entran en el catálogo de traducciones, y los datos
# (su campo nombre) salen traducidos.
CULTIVOS_SERIE = (tr("tomates"), tr("melones"), tr("girasol"), tr("trigo"), tr("habas"), tr("ajos"))
TITULO_PATRON = "patron"


def _num(d, k, serie=0.0):
    try:
        return float(d.get(k, serie))
    except (TypeError, ValueError, AttributeError):
        return float(serie)


def _textos(v):
    return [str(x) for x in v if str(x).strip()] if isinstance(v, list) else []


def hora_min(txt):
    """«14:30» en minutos desde medianoche, o None."""
    try:
        h, m = str(txt).strip().split(":")
        h, m = int(h), int(m)
        return h * 60 + m if 0 <= h < 24 and 0 <= m < 60 else None
    except (ValueError, AttributeError):
        return None


def hora_txt(minutos):
    minutos = int(round(minutos)) % 1440
    return f"{minutos // 60}:{minutos % 60:02d}"


def configurar(datos):
    """Las minas, los campos, las faenas, los cultivos y las líneas del ferry de los datos (y de los mods)."""
    MINAS[:] = [m for m in datos.get("minas", []) if isinstance(m, dict) and m.get("id") and m.get("lugar")]
    CAMPOS[:] = [c for c in datos.get("campos", []) if isinstance(c, dict) and c.get("id") and c.get("lugar")]
    FAENAS[:] = [f for f in datos.get("faenas_campo", []) if isinstance(f, dict) and f.get("id") and f.get("tipo") in TIPOS_FAENA]
    CULTIVOS[:] = [c for c in datos.get("cultivos", []) if isinstance(c, dict) and c.get("id") and c.get("nombre")]
    FERRIS[:] = []
    for x in datos.get("lineas_ferry", []):
        if not isinstance(x, dict) or not x.get("id") or not x.get("origen") or not x.get("destino"):
            continue
        x = dict(x)
        x["_ida"] = sorted({h for h in (hora_min(t) for t in x.get("salidas") or []) if h is not None})
        x["_vuelta"] = sorted({h for h in (hora_min(t) for t in x.get("vueltas") or x.get("salidas") or []) if h is not None})
        if x["_ida"]:
            FERRIS.append(x)
    _MINA_LUGAR.clear()
    _MINA_LUGAR.update({m["lugar"]: m for m in MINAS})
    _CAMPO_LUGAR.clear()
    _CAMPO_LUGAR.update({c["lugar"]: c for c in CAMPOS})


def activo(p):
    return bool(p.cfg["trabajos_mundo"])


def mina_de(l):
    return _MINA_LUGAR.get(getattr(l, "id", l))


def campo_de(l):
    return _CAMPO_LUGAR.get(getattr(l, "id", l))


def ferris_de(l):
    """Las líneas del ferry que salen de este lugar: [(línea, sentido)], sentido «ida» si es su origen y «vuelta» si es su destino."""
    ident = getattr(l, "id", l)
    out = []
    for x in FERRIS:
        if x["origen"] == ident:
            out.append((x, "ida"))
        if x["destino"] == ident:
            out.append((x, "vuelta"))
    return out


def es_suyo(p, l):
    """¿Abre este lugar su menú de trabajo (la mina, la cooperativa o la terminal del ferry)?"""
    return l is not None and activo(p) and (mina_de(l) is not None or campo_de(l) is not None or bool(ferris_de(l)))


def nombre_jornada(ident):
    """Cómo se dice un turno de estos en el contrato fijo («jornada:minero»)."""
    return {"minero": tr("turnos en la mina"), "jornalero": tr("jornales en el campo"), "marinero": tr("travesías de marinero en el ferry"),
            "patron": tr("travesías de patrón del ferry")}.get(ident)


def lugar_jornada(p, ident):
    """Dónde se hace un turno de estos: el lugar de la mina, de la cooperativa o de la terminal."""
    if ident == "minero":
        ls = [m["lugar"] for m in MINAS]
    elif ident == "jornalero":
        ls = [c["lugar"] for c in CAMPOS]
    elif ident in ("marinero", "patron"):
        ls = [x["origen"] for x in FERRIS]
    else:
        return None
    for ident_l in ls:
        l = p.lug(ident_l)
        if l is not None:
            return l
    return None


def tope(pa):
    """Hasta dónde llega la salud de lo sembrado en la parcela: 100, y algo más si se labró antes de sembrar."""
    return 100.0 + (AJ("parcela_labrada") if pa.get("labrada") else 0.0)


CALIDADES = ("normal", "buena", "excelente")


def peor_calidad(a, b):
    """El tope de calidad más bajo de dos (None es sin tope)."""
    if a not in CALIDADES:
        return b if b in CALIDADES else None
    if b not in CALIDADES:
        return a
    return a if CALIDADES.index(a) < CALIDADES.index(b) else b


def euros_txt(n):
    return tr("1 euro") if int(n) == 1 else tr("{n} euros").format(n=int(n))


def estacion(p):
    from . import ocio
    return ocio.estacion(p)[0]


# Cómo se dice la estación: en los datos va «otoño», que no se traduce, y aquí, la frase que sí.
ESTACION_TXT = {"primavera": tr("Es primavera"), "verano": tr("Es verano"), "otoño": tr("Es otoño"), "invierno": tr("Es invierno")}
EN_ESTACION = {"primavera": tr("en primavera"), "verano": tr("en verano"), "otoño": tr("en otoño"), "invierno": tr("en invierno")}


def estacion_txt(est):
    return ESTACION_TXT.get(est, est)


def en_estacion(est):
    return EN_ESTACION.get(est, est)


def lado_txt(pan):
    return tr("izquierda") if pan < 0 else tr("derecha")


class TrabajosMundo:
    """Mixin de Partida."""

    def tm(self):
        d = self.j.oficios
        if not isinstance(d, dict):
            d = self.j.oficios = {}
        d.setdefault("hoy", {})            # {"mina": día, "campo": día}: un turno de mina y un jornal al día
        d.setdefault("parcela", {})        # la parcela alquilada en el campo
        d.setdefault("huelga", "")         # «piquete» o «esquirol»: lo que hiciste en la huelga de la mina
        return d

    def es_trabajo_mundo(self, l):
        """Para el aviso de «Pulsa Intro para entrar» al llegar."""
        return es_suyo(self, l)

    # ------------------------------------------------------------------ por qué no
    def tm_motivo(self, que="trabajar"):
        """Por qué no se puede trabajar ahora, o cadena vacía."""
        if self.en_servidor or self.online_activo():
            return tr("En un servidor en línea y jugando con amigos no se trabaja en la mina, en el campo ni en el ferry: mientras trabajas el mundo se para, y eso no se puede hacer con más gente.")
        if self.j.veh:
            return tr("Bájate antes del vehículo.")
        if self.j.estrellas:
            return tr("Con la policía buscándote no te dejan ni acercarte.")
        if self.mision:
            return tr("No puedes trabajar durante una misión.")
        if self.trabajo:
            return tr("Termina antes el trabajo que tienes entre manos.")
        return ""

    def tm_hoy(self, que):
        return self.tm()["hoy"].get(que) == self.dia

    def tm_apuntar_hoy(self, que):
        self.tm()["hoy"][que] = self.dia

    def tm_cobrar(self, euros, tipo, clave_turno):
        """Cobra un trabajo de estos: el dinero, el rango del oficio, el turno del contrato fijo y el prestigio."""
        euros = int(max(0, euros))
        if euros:
            self.dar_dinero(euros)
        self.j.stats["servicios"] = self.j.stats.get("servicios", 0) + 1
        self.servicio_hecho(tipo, NOMBRE_TRABAJO.get(tipo, tr("trabajador[|a]")))
        self.hon_turno("jornada:" + clave_turno)
        return euros

    # ------------------------------------------------------------------ la mina
    def mina_estado(self, mina):
        """«compania», «huelga» o «cooperativa», según por dónde va la historia."""
        hechas = set(self.completadas)
        if mina.get("mision_coop") and mina["mision_coop"] in hechas:
            return "cooperativa"
        if mina.get("mision_huelga") and mina["mision_huelga"] in hechas:
            return "huelga"
        return "compania"

    def mina_empresa(self, mina):
        return str(mina.get("cooperativa" if self.mina_estado(mina) == "cooperativa" else "compania") or mina.get("nombre", ""))

    def mina_turno_motivo(self, mina, turno):
        """Por qué no puedes coger ese turno, o vacío. turno es (id, nombre, minuto de entrada)."""
        mot = self.tm_motivo()
        if mot:
            return mot
        if self.tm_hoy("mina"):
            return tr("Hoy ya has bajado a la mina. Un turno al día: el cuerpo no da para más.")
        if self.mina_estado(mina) == "huelga" and self.tm()["huelga"] != "esquirol":
            return AJ.frase("frases_mina_huelga")
        espera = self.mina_espera(turno)
        if espera is None:
            return tr("Ese turno ya ha empezado hace rato y el siguiente es muy tarde. Elige otro.")
        if self.vida_realista() and self.j.sueno > 85:
            return tr("Te caes de sueño. En la mina, así, no te dejan bajar: duerme antes.")
        return ""

    def mina_espera(self, turno):
        """Minutos hasta que entra el turno (0 si ya ha entrado hace poco), o None si no se llega."""
        ahora = self.reloj % 1440
        dif = (turno[2] - ahora) % 1440
        if dif <= AJ("mina_espera_max") * 60:
            return dif
        if 1440 - dif <= AJ("mina_tarde_max") * 60:
            return 0
        return None

    def mina_riesgo(self, mina):
        return AJ("mina_riesgo_coop") / 100.0 if self.mina_estado(mina) == "cooperativa" else 1.0

    def mina_paga(self, mina, turno, vagonetas, errores=0, completo=True):
        """(euros, detalle dicho) de un turno: la base, las vagonetas, los pluses y lo que resta perderse."""
        base = _num(mina, "paga_turno", AJ("mina_paga_turno"))
        vag = vagonetas * _num(mina, "paga_vagoneta", AJ("mina_paga_vagoneta"))
        partes = [tr("{n} de base").format(n=int(base)), tr("{n} por {v} vagonetas").format(n=int(vag), v=vagonetas)]
        total = base + vag
        if completo:
            pel = base * AJ("mina_peligrosidad") / 100.0
            total += pel
            partes.append(tr("{n} de plus de peligrosidad").format(n=int(pel)))
            if turno[0] == "noche" and AJ("mina_nocturnidad"):
                noc = base * AJ("mina_nocturnidad") / 100.0
                total += noc
                partes.append(tr("{n} de nocturnidad").format(n=int(noc)))
        estado = self.mina_estado(mina)
        if estado == "cooperativa" and AJ("mina_coop_paga"):
            co = (base + vag) * AJ("mina_coop_paga") / 100.0
            total += co
            partes.append(tr("{n} de la mejora de la cooperativa").format(n=int(co)))
        elif estado == "huelga" and AJ("mina_esquirol_paga"):
            es = (base + vag) * AJ("mina_esquirol_paga") / 100.0
            total += es
            partes.append(tr("{n} que paga la compañía a los esquiroles").format(n=int(es)))
        if errores and AJ("mina_resta_error"):
            resta = base * min(50.0, errores * AJ("mina_resta_error")) / 100.0
            total -= resta
            partes.append(tr("menos {n} por perderte en las galerías").format(n=int(resta)))
        total *= self.mult_trabajo("minero")
        return int(max(0, total)), tr("Incluye {lista}.").format(lista=", ".join(partes))

    def mina_piquete(self, mina):
        d = self.tm()
        if d["hoy"].get("piquete") == self.dia:
            return self.decir(tr("Hoy ya has estado en el piquete."), True)
        d["hoy"]["piquete"] = self.dia
        if d["huelga"] != "esquirol":
            d["huelga"] = "piquete"
        self.j.stats["piquetes"] = self.j.stats.get("piquetes", 0) + 1
        self.pasar_horas(AJ("piquete_horas"))
        self.son("multitud", cat="interfaz", vol=0.5)
        self.cambiar_ciudadania(AJ("piquete_prestigio"))
        self.cambiar_animo(AJ("piquete_animo"))
        self.decir(AJ.frase("frases_piquete") + " " + tr("Son las {hora}.").format(hora=self.hora_txt()), True)

    def mina_esquirol(self, mina):
        d = self.tm()
        if d["huelga"] == "esquirol":
            return
        d["huelga"] = "esquirol"
        self.j.stats["esquirol"] = 1
        self.son("animo_baja", cat="interfaz")
        self.cambiar_ciudadania(-AJ("esquirol_prestigio"))
        self.decir(AJ.frase("frases_esquirol"), True)

    # ------------------------------------------------------------------ el campo
    def campo_confia(self, campo):
        m = campo.get("mision_confianza")
        return not m or m in self.completadas

    def faenas_hoy(self, campo):
        """Las faenas de esta estación: [(faena, motivo por el que hoy no, o vacío)]."""
        est = estacion(self)
        out = []
        for f in FAENAS:
            if f.get("campo") and f["campo"] != campo["id"]:
                continue
            ests = f.get("estaciones") or []
            if ests and est not in ests:
                continue
            motivo = ""
            if self.lluvia and not f.get("lluvia"):
                motivo = AJ.frase("frases_campo_lluvia")
            elif f.get("confianza") and not self.campo_confia(campo):
                motivo = AJ.frase("frases_anselmo_desconfia", jefe=campo.get("jefe", ""))
            out.append((f, motivo))
        return out

    def campo_motivo(self, campo, faena):
        mot = self.tm_motivo()
        if mot:
            return mot
        if self.tm_hoy("campo"):
            return tr("Hoy ya has echado un jornal en el campo. Vuelve mañana.")
        for f, motivo in self.faenas_hoy(campo):
            if f is faena:
                return motivo
        return tr("Esa faena no es de esta estación.")

    def campo_paga(self, campo, faena, hecho, calidad=1.0):
        """(euros, detalle): el jornal, lo hecho y lo que pesa la desconfianza de quien no te conoce."""
        tipo = faena["tipo"]
        jornal = _num(faena, "jornal", AJ("campo_jornal"))
        if tipo == "tractor":
            por = hecho * _num(faena, "paga_surco", AJ("campo_paga_surco")) * calidad
            que = tr("{n} por {h} surcos").format(n=int(por), h=hecho)
        elif tipo == "recoleccion":
            por = hecho * _num(faena, "euros_kg", AJ("campo_euros_kg"))
            que = tr("{n} por {h} kilos").format(n=int(por), h=int(hecho))
        else:
            por = hecho * _num(faena, "euros_saco", AJ("campo_euros_saco"))
            que = tr("{n} por {h} sacos").format(n=int(por), h=hecho)
        total = jornal + por
        partes = [tr("{n} de jornal").format(n=int(jornal)), que]
        if not self.campo_confia(campo):
            total *= AJ("campo_sin_confianza") / 100.0
            partes.append(tr("a precio de forastero"))
        total *= self.mult_trabajo("jornalero")
        return int(max(0, total)), tr("Incluye {lista}.").format(lista=", ".join(partes))

    # ------------------------------------------------------------------ la parcela
    def parcela(self):
        return self.tm()["parcela"]

    def parcela_tiene(self):
        pa = self.parcela()
        return int(pa.get("hasta", 0) or 0) >= self.dia

    def parcela_cultivo(self):
        ident = self.parcela().get("cultivo")
        return next((c for c in CULTIVOS if c["id"] == ident), None) if ident else None

    def parcela_alquilar(self, campo):
        pa = self.parcela()
        precio = int(_num(campo, "parcela_precio", AJ("parcela_precio")))
        if not contenido.permite(self, "parcela_campo"):
            return self.decir(contenido.motivo(self, "parcela_campo"), True)
        if not self.pagar(precio):
            return False
        dias = AJ.entero("parcela_dias")
        nueva = not self.parcela_tiene()
        pa["hasta"] = (self.dia if nueva else int(pa["hasta"])) + dias
        pa["campo"] = campo["id"]
        pa.pop("avisado", None)
        if nueva:
            pa.update(cultivo=None, kg=pa.get("kg", 0), labrada=False, agua=60.0, hierba=0.0, salud=100.0)
            self.j.stats["parcelas"] = self.j.stats.get("parcelas", 0) + 1
            self.son("llaves_local", cat="interfaz")
            self.decir(AJ.frase("frases_parcela_alquiler", jefe=campo.get("jefe", ""), dias=dias), True)
        else:
            self.decir(tr("Renuevas el alquiler de la parcela: ahora es tuya hasta el día {d}.").format(d=pa["hasta"]), True)
        return True

    def parcela_estado_txt(self):
        pa = self.parcela()
        if not self.parcela_tiene():
            return tr("No tienes parcela alquilada.")
        c = self.parcela_cultivo()
        partes = [tr("Tu parcela, alquilada hasta el día {d}").format(d=pa["hasta"])]
        if c is None:
            partes.append(tr("sin sembrar") + (tr(", labrada") if pa.get("labrada") else ""))
        else:
            faltan = int(pa.get("siembra", self.dia)) + int(_num(c, "dias", 7)) - self.dia
            partes.append(tr("con {cultivo}").format(cultivo=c["nombre"]) + (tr(", listo para cosechar") if faltan <= 0 else tr(", le faltan {n} días").format(n=faltan)))
            partes.append(tr("salud del cultivo {n} de 100").format(n=int(pa.get("salud", 100))))
            partes.append(tr("agua {n}").format(n=int(pa.get("agua", 0))))
            partes.append(tr("malas hierbas {n}").format(n=int(pa.get("hierba", 0))))
        if int(pa.get("kg", 0) or 0):
            partes.append(tr("en el almacén, {n} kilos de {cultivo}").format(n=int(pa["kg"]), cultivo=pa.get("kg_nombre", "")))
        return ". ".join(partes) + "."

    def parcela_sembrar(self, c):
        pa = self.parcela()
        if not self.parcela_tiene():
            return self.decir(tr("No tienes parcela."), True)
        if self.parcela_cultivo() is not None:
            return self.decir(tr("La parcela ya está sembrada."), True)
        if estacion(self) not in (c.get("siembra") or []):
            return self.decir(tr("No es tiempo de sembrar {cultivo}.").format(cultivo=c["nombre"]), True)
        mot = self.sis.sanidad_cultivos.motivo_no_sembrar()
        if mot:
            return self.decir(mot, True)
        if not self.pagar(int(_num(c, "semilla", 20))):
            return None
        pa.update(cultivo=c["id"], siembra=self.dia, salud=tope(pa), agua=max(50.0, float(pa.get("agua", 50))), hierba=0.0, lista_dicha=False)
        self.sis.sanidad_cultivos.al_sembrar(c)
        self.pasar_horas(1)
        self.son("hojas_rama", cat="interfaz", vol=0.5)
        self.decir(AJ.frase("frases_parcela_siembra", cultivo=c["nombre"], dias=int(_num(c, "dias", 7))), True)

    def parcela_regar(self):
        pa = self.parcela()
        if self.parcela_cultivo() is None:
            return self.decir(tr("No hay nada sembrado que regar."), True)
        mot = self.sis.agua_campo.al_regar()                 # la concesión de agua de la comunidad de regantes (agua_campo.py)
        if mot:
            self.app.son("error")
            return self.decir(mot, True)
        pa["agua"] = 100.0
        self.pasar_horas(AJ("parcela_regar_horas"))
        self.son("riego", cat="interfaz")
        self.decir(AJ.frase("frases_parcela_regar"), True)

    def parcela_escardar(self):
        pa = self.parcela()
        if self.parcela_cultivo() is None:
            return self.decir(tr("No hay nada sembrado que escardar."), True)
        pa["hierba"] = 0.0
        horas = AJ("parcela_escardar_horas")
        self.pasar_horas(horas)
        self.son("pico_roca", cat="interfaz", vol=0.4, tono=1.4)
        self.cambiar_animo(-1)
        self.decir(AJ.frase("frases_parcela_escardar", horas=int(horas)), True)

    def parcela_lista(self):
        c = self.parcela_cultivo()
        return c is not None and cultivo.lista(self.parcela(), c, self.dia)

    def parcela_cosechar(self):
        pa = self.parcela()
        c = self.parcela_cultivo()
        if c is None or not self.parcela_lista():
            return self.decir(tr("Todavía no hay nada que cosechar."), True)
        mot = self.sis.sanidad_cultivos.motivo_no_cosechar()
        if mot:
            return self.decir(mot, True)
        factor, tope_calidad = self.sis.sanidad_cultivos.al_cosechar(c)
        factor *= self.sis.apicultura.factor_polinizacion(c)     # lo que han polinizado tus colmenas (apicultura.py)
        salud = float(pa.get("salud", 100))
        kg = cultivo.kilos(c, salud, factor, tope(pa))
        if pa.get("kg_nombre") and pa["kg_nombre"] != c["nombre"] and int(pa.get("kg", 0) or 0):
            self.parcela_vender_todo(silencio=True)
        antes = int(pa.get("kg", 0) or 0)
        if antes and pa.get("kg_id") == c["id"]:              # se junta con lo que había del mismo cultivo: la salud media y el peor tope
            pa["kg_salud"] = (float(pa.get("kg_salud", salud)) * antes + salud * kg) / max(1, antes + kg)
            tope_calidad = peor_calidad(pa.get("kg_tope"), tope_calidad)
        else:
            pa["kg_salud"] = salud
        pa["kg_tope"] = tope_calidad
        pa["kg"] = antes + kg
        pa["kg_nombre"], pa["kg_precio"], pa["kg_id"] = c["nombre"], _num(c, "precio_kg", 1.0), c["id"]
        pa.update(cultivo=None, labrada=False, hierba=0.0)
        self.j.stats["cosechas"] = self.j.stats.get("cosechas", 0) + 1
        self.j.stats["kilos_cosechados"] = self.j.stats.get("kilos_cosechados", 0) + kg
        self.pasar_horas(self.sis.maquinaria_campo.horas_cosechar(AJ("parcela_cosechar_horas")))      # con tu cosechadora, mucho menos (maquinaria_campo.py)
        self.son("saco_cargar", cat="interfaz")
        self.cambiar_animo(6)
        self.decir(AJ.frase("frases_parcela_cosecha", cultivo=c["nombre"], kg=kg), True)

    def parcela_precio_hoy(self):
        """Lo que paga hoy la cooperativa por kilo: el precio del cultivo, que sube o baja un poco cada día."""
        pa = self.parcela()
        var = AJ("parcela_precio_var") / 100.0
        f = 1.0 + random.Random(self.dia * 7919).uniform(-var, var)
        return float(pa.get("kg_precio", 1.0)) * f

    def parcela_vender_todo(self, campo=None, silencio=False):
        pa = self.parcela()
        kg = int(pa.get("kg", 0) or 0)
        if kg <= 0:
            return self.decir(tr("No tienes cosecha que vender."), True)
        if not contenido.permite(self, "parcela_campo"):
            return self.decir(contenido.motivo(self, "parcela_campo"), True)
        nombre = pa.get("kg_nombre", "")
        euros = self.sis.registro_productos.al_vender("parcela", tr("{kg} kilos de {cultivo}").format(kg=kg, cultivo=nombre), int(kg * self.parcela_precio_hoy()))
        pa["kg"] = 0
        contenido.ingreso(self, "vida", euros)
        self.dar_dinero(euros)
        self.j.stats["cosecha_vendida"] = self.j.stats.get("cosecha_vendida", 0) + euros
        self.cambiar_ciudadania(0.5)
        if not silencio:
            self.decir(AJ.frase("frases_parcela_venta", jefe=(campo or {}).get("jefe", ""), euros=euros, kg=kg, cultivo=nombre), True)
        return euros

    def _parcela_dia(self):
        """El paso de un día por la parcela: el alquiler, y en lo sembrado el agua, las hierbas, la estación, el suelo, las
        plagas y la cosecha que se pasa (las reglas, en cultivo.py; el suelo y las plagas, en sanidad_cultivos.py)."""
        pa = self.parcela()
        if not pa or not pa.get("hasta"):
            return
        if int(pa["hasta"]) < self.dia:
            if pa.get("cultivo") or int(pa.get("kg", 0) or 0) or not pa.get("perdida_dicha"):
                pa.update(cultivo=None, labrada=False)
                pa["perdida_dicha"] = True
                pa["hasta"] = 0
                self.decir(AJ.frase("frases_parcela_perdida"))
            return
        if int(pa["hasta"]) == self.dia and not pa.get("avisado"):
            pa["avisado"] = True
            self.decir(AJ.frase("frases_parcela_vence"))
        c = self.parcela_cultivo()
        if c is None:
            self.sis.sanidad_cultivos.dia_sin_cultivo()
            return
        est = estacion(self)
        ajuste = self.sis.sanidad_cultivos.dia(pa, c, est)
        n = {"agua_dia": AJ("parcela_agua_dia"), "agua_verano": AJ("parcela_agua_verano"), "hierba_dia": AJ("parcela_hierba_dia"),
             "dano_seca": AJ("parcela_dano_seca"), "dano_hierba": AJ("parcela_dano_hierba"), "dano_fuera": AJ("parcela_dano_fuera"),
             "mejora": AJ("parcela_mejora"), "pasada_dias": AJ.entero("parcela_pasada_dias"), "tope": tope(pa)}
        seca = self.sis.agua_campo.secado()                  # el goteo, la sequía y el calor (agua_campo.py)
        n["agua_dia"], n["agua_verano"] = n["agua_dia"] * seca, n["agua_verano"] * seca
        pasa = cultivo.crecer(pa, c, est, self.lluvia, self.dia, n, ajuste)
        if "seca" in pasa:
            self.decir(AJ.frase("frases_parcela_seca", cultivo=c["nombre"]))
        if "pasada" in pasa:
            self.decir(AJ.frase("frases_parcela_pasada", cultivo=c["nombre"]))
        elif "lista" in pasa:
            self.son("notificacion", cat="interfaz")
            self.decir(AJ.frase("frases_parcela_lista", cultivo=c["nombre"]))
        if "perdida" in pasa:
            pa.update(cultivo=None, labrada=False)
            self.decir(tr("El cultivo de tu parcela se ha secado del todo: se ha perdido."))

    # ------------------------------------------------------------------ el ferry
    def ferry_salidas(self, linea, sentido, n=3):
        """Las próximas salidas, en minutos desde ahora: [(minuto del día, minutos que faltan)]."""
        horas = linea["_ida"] if sentido == "ida" else linea["_vuelta"]
        ahora = self.reloj % 1440
        out = sorted(((h, (h - ahora) % 1440) for h in horas), key=lambda x: x[1])
        return out[:n]

    def ferry_destino(self, linea, sentido):
        return self.lug(linea["destino"] if sentido == "ida" else linea["origen"])

    def ferry_licencia_motivo(self, linea):
        t = linea.get("titulo", TITULO_PATRON)
        if t and self.hon_titulo(t) is not None and t not in self.hon_titulos():
            return tr("Para eso hace falta la {lic}. Se saca en una academia, una sesión cada día.").format(lic=self.hon_titulo_nombre(t).lower())
        return ""

    def ferry_llegar(self, linea, sentido, texto=None):
        """Te deja en la otra terminal: el muelle de la isla o la terminal del puerto."""
        dest = self.ferry_destino(linea, sentido)
        if dest is None:
            return
        self.j.stats["ferris"] = self.j.stats.get("ferris", 0) + 1
        frase = texto if texto is not None else AJ.frase("frases_ferry_atraca", destino=dest.nombre, hora=self.hora_txt())
        if dest.mapa != self.mundo.id:
            self.cambiar_mapa(dest.mapa, dest.x, dest.y, None, frase)
        else:
            self.teletransportar(dest.x, dest.y)
            self.decir(frase)

    # ------------------------------------------------------------------ el paso de los días
    def dia_trabajos_mundo(self):
        if not activo(self):
            return
        self._parcela_dia()
