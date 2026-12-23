"""Esquema del editor para el modo constructor (1.8.4, issue 91; data/datos/constructor.json y juego/constructor.py): los
números y las frases, las parcelas, las oficinas, los almacenes y las obras de otros, los edificios, las estancias del plano,
las fases de la obra, los materiales, las constructoras, las averías, los vehículos de carga y los planos hechos."""
from juego.i18n import tr
from juego import constructor


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_G_GEN = tr("La obra y el plano")
_G_LIC = tr("El permiso de obra")
_G_INS = tr("El inspector")
_G_TRA = tr("Obreros, jornadas y material")
_G_MAN = tr("El edificio y su mantenimiento")
_G_OPC = tr("Los grados de las opciones")

# clave: (etiqueta, grupo, ayuda, mínimo, máximo)
_NUMEROS = {
    "metros_casilla": (tr("Metros cuadrados de una casilla del plano"), _G_GEN, "", 1, 1000),
    "trabajo_casilla": (tr("Jornadas de trabajo de cada casilla"), _G_GEN, tr("Lo que hace un obrero en un día cuenta uno."), 0.1, 100),
    "equipo_empresa": (tr("Obreros de una constructora"), _G_GEN, tr("Para calcular los días que tarda."), 1, 100),
    "obra_dias_min": (tr("Días que tarda como poco una obra de constructora"), _G_GEN, "", 0, 365),
    "oficina_abre": (tr("Hora a la que abre la ventanilla"), _G_GEN, "", 0, 23),
    "oficina_cierra": (tr("Hora a la que cierra la ventanilla"), _G_GEN, "", 1, 24),
    "licencia_base": (tr("Tasa fija del permiso de obra"), _G_LIC, "", 0, 1000000),
    "licencia_pct": (tr("Y lo que suma, por ciento del presupuesto"), _G_LIC, "", 0, 100),
    "licencia_dias": (tr("Días que tarda el permiso"), _G_LIC, "", 0, 365),
    "licencia_recargo_pct": (tr("Recargo por legalizar tarde, por ciento de la tasa"), _G_LIC, "", 0, 1000),
    "soborno_licencia_pct": (tr("El sobre al funcionario, por ciento de más sobre la tasa"), _G_LIC, "", 1, 1000),
    "soborno_riesgo": (tr("Probabilidad de que te pillen con el sobre, por ciento"), _G_LIC, "", 0, 100),
    "soborno_puntos": (tr("Puntos de búsqueda de un soborno descubierto"), _G_LIC, "", 0, 1000),
    "alcalde_prestigio": (tr("Lo que baja cómo te ven al firmarte tu permiso de alcalde"), _G_LIC, tr("El doble si es escándalo."), 0, 100),
    "alcalde_escandalo": (tr("Probabilidad de escándalo al firmarlo, por ciento"), _G_LIC, "", 0, 100),
    "inspeccion_pct": (tr("Probabilidad diaria del inspector en una obra sin permiso, por ciento"), _G_INS, "", 0, 100),
    "inspeccion_con_licencia_pct": (tr("Y en una obra con permiso (busca material robado)"), _G_INS, "", 0, 100),
    "inspeccion_terminada_pct": (tr("Y en un edificio terminado sin permiso"), _G_INS, "", 0, 100),
    "inspeccion_pocas": (tr("Multiplicador con pocas inspecciones"), _G_INS, "", 0, 10),
    "inspeccion_muchas": (tr("Multiplicador con muchas inspecciones"), _G_INS, "", 0.1, 10),
    "multa_pct": (tr("Multa por construir sin permiso, por ciento del presupuesto"), _G_INS, "", 0, 100),
    "multa_robado": (tr("Multa por material robado en tu obra"), _G_INS, "", 0, 1000000),
    "plazo_legalizar": (tr("Días para legalizar tras el precinto"), _G_INS, "", 1, 365),
    "plazo_derribo": (tr("Días de la orden de derribo hasta que derriban"), _G_INS, "", 1, 365),
    "derribo_pct": (tr("Lo que te cobran por el derribo, por ciento de lo que vale"), _G_INS, "", 0, 100),
    "soborno_inspector_pct": (tr("Lo que pide el inspector, por ciento de la multa"), _G_INS, "", 1, 1000),
    "soborno_inspector_riesgo": (tr("Probabilidad de que el inspector lo denuncie, por ciento"), _G_INS, "", 0, 100),
    "obrero_jornal": (tr("Jornal de un obrero al día"), _G_TRA, "", 1, 100000),
    "obreros_max": (tr("Obreros que puedes contratar como mucho"), _G_TRA, "", 1, 50),
    "obrero_calidad": (tr("Calidad del trabajo de los obreros"), _G_TRA, tr("De 0 a 100, diez arriba o abajo."), 0, 100),
    "vigilante_jornal": (tr("Lo que cobra el vigilante de noche"), _G_TRA, "", 0, 100000),
    "robo_obra_pct": (tr("Probabilidad de que te roben material de noche, por ciento"), _G_TRA, "", 0, 100),
    "robo_obra_parte": (tr("Lo que se llevan del material de la obra, por ciento"), _G_TRA, "", 0, 100),
    "jornada_tu": (tr("Lo que avanza una jornada tuya, con mano media"), _G_TRA, tr("En jornadas de obrero."), 0.1, 50),
    "jornada_horas": (tr("Horas de una jornada en tu obra"), _G_TRA, "", 0.5, 16),
    "habilidad_jornada": (tr("Mano que sube cada jornada, con un compás normal"), _G_TRA, "", 0, 50),
    "compas_golpes": (tr("Golpes del juego de oído al compás"), _G_TRA, "", 2, 40),
    "peon_paga": (tr("Paga de una jornada de peón"), _G_TRA, "", 0, 100000),
    "peon_horas": (tr("Horas de una jornada de peón"), _G_TRA, "", 0.5, 16),
    "portes_base": (tr("Portes del camión del almacén, fijo"), _G_TRA, "", 0, 100000),
    "portes_unidad": (tr("Y por cada unidad de material"), _G_TRA, "", 0, 1000),
    "entrega_dias": (tr("Días que tarda el camión del almacén"), _G_TRA, "", 0, 30),
    "descarga_metros": (tr("Metros a los que se descarga en la obra con la X"), _G_TRA, "", 5, 200),
    "descarga_minutos": (tr("Minutos que lleva descargar diez unidades"), _G_TRA, tr("Una persona sola. Con obreros se reparte entre ellos."), 0.1, 60),
    "robo_material_riesgo": (tr("Probabilidad de que te vea el vigilante al robar material, por ciento"), _G_TRA, "", 0, 100),
    "robo_material_puntos": (tr("Puntos de búsqueda si te ve"), _G_TRA, "", 0, 1000),
    "robo_material_max": (tr("Unidades que te llevas como mucho en un robo"), _G_TRA, "", 1, 1000),
    "noche_desde": (tr("Hora a la que empieza la noche en las obras"), _G_TRA, "", 0, 23),
    "noche_hasta": (tr("Hora a la que acaba"), _G_TRA, "", 0, 23),
    "defecto_pct": (tr("Probabilidad semanal de avería de un edificio de calidad cero, por ciento"), _G_MAN, tr("Baja con la calidad: con 100, nunca."), 0, 100),
    "averias_max": (tr("Averías a la vez como mucho"), _G_MAN, "", 1, 20),
    "incendio_pct": (tr("Probabilidad diaria de incendio, por ciento"), _G_MAN, "", 0, 100),
    "incendio_chapuza": (tr("Y lo que suma si hay una avería eléctrica"), _G_MAN, "", 0, 100),
    "incendio_dano": (tr("Daños de un incendio, por ciento de lo que vale"), _G_MAN, "", 0, 100),
    "seguro_milesimas": (tr("Seguro a la semana, por mil de lo que vale"), _G_MAN, "", 0, 1000),
    "seguro_franquicia": (tr("Franquicia del seguro"), _G_MAN, "", 0, 100000),
    "valor_calidad_min": (tr("Lo que vale un edificio de calidad cero, por ciento de lo que costó"), _G_MAN, "", 0, 100),
    "venta_pct": (tr("Lo que te dan al venderlo, por ciento de lo que vale"), _G_MAN, "", 1, 1000),
    "venta_ilegal_pct": (tr("Y si se hizo sin permiso"), _G_MAN, "", 0, 1000),
    "parcela_venta_pct": (tr("Lo que te dan por una parcela vacía, por ciento de su precio"), _G_MAN, "", 1, 1000),
    "alquiler_parcela_impagos": (tr("Semanas sin pagar el alquiler de la parcela hasta perderla"), _G_MAN, "", 1, 52),
    "renta_piso_casilla": (tr("Renta diaria de cada casilla de un piso de alquiler"), _G_MAN, "", 0, 10000),
    "piso_impago_pct": (tr("Probabilidad diaria de que un inquilino no pague, por ciento"), _G_MAN, "", 0, 100),
    "piso_vacio_pct": (tr("Probabilidad diaria de que un piso esté vacío, por ciento"), _G_MAN, "", 0, 100),
    "plazas_banda_casilla": (tr("Plazas para tu banda por casilla de un escondite"), _G_MAN, "", 0, 10),
    "escondite_estrellas": (tr("Estrellas con las que todavía te escondes en el cuarto secreto"), _G_MAN, "", 1, 5),
    "escondite_horas": (tr("Horas escondido"), _G_MAN, "", 0.5, 24),
    "cambio_uso_pct": (tr("Lo que cuesta cambiar el uso, por ciento de lo que vale"), _G_MAN, "", 0, 100),
    "sin_certificado_ingresos_pct": (tr("Lo que rinde sin permiso de uso, por ciento"), _G_MAN, "", 0, 100),
    "averia_ingresos_pct": (tr("Lo que resta cada avería a lo que rinde, por ciento"), _G_MAN, "", 0, 100),
    "prensa_dias": (tr("Días que la prensa habla de tus obras"), _G_MAN, "", 0, 60),
    "tiempo_rapido": (tr("Multiplicador del tiempo con obras rápidas"), _G_OPC, "", 0.05, 10),
    "tiempo_lento": (tr("Multiplicador del tiempo con obras lentas"), _G_OPC, "", 0.05, 10),
    "precios_baratos": (tr("Multiplicador de precios baratos"), _G_OPC, "", 0.05, 10),
    "precios_caros": (tr("Multiplicador de precios caros"), _G_OPC, "", 0.05, 10),
    "sencillo": (tr("Multiplicador de problemas con el modo sencillo"), _G_OPC, "", 0, 10),
    "exigente": (tr("Multiplicador de problemas con el modo exigente"), _G_OPC, "", 0, 10),
}
_DECIMALES = ("trabajo_casilla", "inspeccion_pocas", "inspeccion_muchas", "jornada_tu", "jornada_horas", "habilidad_jornada", "peon_horas", "descarga_minutos", "portes_unidad",
              "incendio_pct", "incendio_chapuza", "seguro_milesimas", "plazas_banda_casilla", "escondite_horas", "tiempo_rapido", "tiempo_lento",
              "precios_baratos", "precios_caros", "sencillo", "exigente")
_FRASES = {
    "frases_entrar_urbanismo": (tr("Al entrar en una oficina de urbanismo"), ""),
    "frases_entrar_inmobiliaria": (tr("Al entrar en una inmobiliaria"), ""),
    "frases_entrar_materiales": (tr("Al entrar en un almacén de materiales"), ""),
    "frases_comprar_parcela": (tr("Al comprar una parcela"), "{parcela}"),
    "frases_alquilar_parcela": (tr("Al alquilar una parcela"), "{parcela}, {renta}"),
    "frases_licencia_pedida": (tr("Al pedir el permiso de obra"), "{euros}, {dias}"),
    "frases_licencia_concedida": (tr("Al llegar el permiso de obra"), "{parcela}"),
    "frases_licencia_denegada": (tr("Al denegarlo"), "{parcela}, {motivo}"),
    "frases_soborno_ok": (tr("Al pasar el sobre al funcionario, si sale bien"), ""),
    "frases_soborno_mal": (tr("Y si te pillan"), ""),
    "frases_alcalde_firma": (tr("Al firmarte tu permiso de alcalde o alcaldesa"), "{parcela}"),
    "frases_prensa_alcalde": (tr("La prensa, del permiso del alcalde"), "{parcela}"),
    "frases_prensa_soborno": (tr("La prensa, de un soborno descubierto"), ""),
    "frases_prensa_derribo": (tr("La prensa, de un derribo"), "{parcela}"),
    "frases_prensa_obra": (tr("La prensa, de una obra terminada"), "{parcela}, {edificio}"),
    "frases_obra_empieza": (tr("Al empezar la obra"), "{parcela}"),
    "frases_fase": (tr("Al empezar cada fase"), "{parcela}, {fase}"),
    "frases_falta_material": (tr("Cuando la obra se para por falta de material"), "{parcela}, {fase}, {falta}"),
    "frases_obra_terminada": (tr("Al terminar la obra"), "{edificio}, {parcela}"),
    "frases_obreros_sin_paga": (tr("Cuando no hay para pagar a los obreros"), "{parcela}"),
    "frases_robo_obra": (tr("Cuando te roban material de noche"), "{parcela}, {que}"),
    "frases_inspector": (tr("El inspector en una obra sin permiso"), "{parcela}, {euros}, {dias}"),
    "frases_inspector_robado": (tr("El inspector encuentra material robado"), "{parcela}, {euros}"),
    "frases_inspector_limpio": (tr("El inspector no encuentra nada"), "{parcela}"),
    "frases_orden_derribo": (tr("La orden de derribo"), "{parcela}, {dias}"),
    "frases_derribo": (tr("El derribo"), "{parcela}, {euros}"),
    "frases_soborno_inspector_ok": (tr("Al untar al inspector, si sale bien"), "{parcela}"),
    "frases_soborno_inspector_mal": (tr("Y si lo denuncia"), ""),
    "frases_jornada": (tr("Al acabar una jornada en tu obra"), "{tarea}, {avance}, {hora}"),
    "frases_peon": (tr("Al acabar una jornada de peón"), "{euros}, {hora}"),
    "frases_robar_material": (tr("Al robar material de otra obra"), "{n}, {material}"),
    "frases_descarga_obreros": (tr("Al descargar con la X, si lo hacen los obreros"), "{material}"),
    "frases_descarga_tu": (tr("Al descargar con la X, si lo haces tú"), "{material}"),
    "frases_robar_pillado": (tr("Si te ve el vigilante"), ""),
    "frases_averia": (tr("Cuando aparece una avería"), "{edificio}, {averia}, {euros}"),
    "frases_incendio": (tr("Un incendio en tu edificio"), "{edificio}, {euros}"),
    "frases_seguro_paga": (tr("Cuando el seguro cubre los daños"), "{edificio}, {euros}"),
    "frases_pisos": (tr("Las rentas de la semana de los pisos"), "{edificio}, {euros}, {n}"),
    "frases_piso_impago": (tr("Un inquilino que no paga"), "{edificio}"),
    "frases_parcela_renta": (tr("Al pagar el alquiler de una parcela"), "{parcela}, {euros}"),
    "frases_parcela_impago": (tr("Al no poder pagarlo"), "{parcela}, {euros}, {n}"),
    "frases_parcela_perdida": (tr("Al perder la parcela por impago"), "{parcela}"),
    "frases_vender": (tr("Al vender"), "{cosa}, {euros}"),
    "frases_escondite": (tr("Al esconderte en el cuarto secreto"), "{hora}"),
    "frases_arreglo": (tr("Al arreglar una avería"), "{averia}, {edificio}"),
    "tareas_jornada": (tr("Lo que haces en una jornada de obra"), tr("Una por línea, en minúscula")),
    "inquilinos_pisos": (tr("Quién vive en los pisos de alquiler"), tr("Una por línea, con su artículo: una pareja de enfermeros")),
}


def _campos_ajuste():
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in constructor.AJ._n.items():
        e, grupo, ayuda, minimo, maximo = _NUMEROS[k]
        campos.append(c(k, e, "decimal" if k in _DECIMALES else "entero", ayuda, minimo=minimo, maximo=maximo, grupo=grupo,
                        defecto=int(serie) if float(serie).is_integer() else serie))
    for k in constructor.AJ._l:
        e, huecos = _FRASES[k]
        ayuda = tr("Una por línea; se dice una al azar. ") + (tr("Huecos: ") + huecos + "." if huecos.startswith("{") else huecos)
        campos.append(c(k, e, "textos", ayuda.strip(), grupo=tr("Frases")))
    return campos


ZONAS = [("ciudad", tr("En la ciudad")), ("campo", tr("En el campo")), ("costa", tr("En la costa")), ("montaña", tr("En la montaña"))]
SUELOS = [("urbano", tr("Urbano, para edificar")), ("industrial", tr("Industrial")), ("rustico", tr("Rústico, de campo"))]
USOS = [("vivienda", tr("Vivienda")), ("comercio", tr("Comercio")), ("industria", tr("Industria")), ("agricola", tr("Agrícola"))]
TIPOS_SITIO = [("urbanismo", tr("Oficina de urbanismo: parcelas municipales, permisos, multas y ventas")), ("inmobiliaria", tr("Inmobiliaria: parcelas y ventas")),
               ("materiales", tr("Almacén de materiales")), ("obra_ajena", tr("Obra de otros: peón de día, robar material de noche"))]
TIPOS_LUGAR = [("casa", tr("Casa: vivir, dormir, garaje y alquilarla")), ("negocio", tr("Negocio: da dinero cada día, con empleados"))]
ACCIONES = [("mirar", tr("Solo se describe")), ("salon", tr("El salón: la tele y la consola")), ("cocina", tr("La cocina")), ("bano", tr("El baño: la ducha y el espejo")),
            ("dormitorio", tr("El dormitorio: dormir")), ("garaje", tr("El garaje")), ("escalera", tr("La escalera")), ("jardin", tr("El jardín: sentarse un rato")),
            ("piscina", tr("La piscina: bañarse")), ("establo", tr("El establo: los animales")), ("oficina", tr("La oficina: cómo va el edificio")),
            ("secreto", tr("El cuarto secreto: esconderse"))]
ACCIONES_LOCAL = [("mirar", tr("Solo se describe")), ("mostrador", tr("Donde te atienden")), ("sentarse", tr("Sentarse un rato")), ("escuchar", tr("Oír a la gente")),
                  ("aseo", tr("Lavarse la cara"))]
TIPOS_CONSTRUCTORA = [("empresa", tr("Una constructora: pone el material y se paga entera al empezar")), ("obreros", tr("Una cuadrilla a jornal")),
                      ("tu", tr("Tú, con tus manos"))]

ESQUEMAS = {
    "ajuste_constructor": {"titulo": tr("El modo constructor: números y frases"), "resumen": lambda d: tr("Permiso en {v} días").format(v=d.get("licencia_dias", 4)),
                           "campos": _campos_ajuste()},
    "parcela_constructor": {"titulo": tr("Parcela"), "resumen": lambda d: tr("{n}: {w} por {h}, {p} euros").format(n=d.get("nombre", "?"), w=d.get("ancho", "?"), h=d.get("fondo", "?"),
                                                                                                               p=d.get("precio", "?")), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Con su artículo y en minúscula: el Solar del Puerto.")),
        c("sitio", tr("Dónde, para el nombre del edificio"), ayuda=tr("Va detrás del tipo: del Puerto, de la Marina. Una casa del Puerto.")),
        c("mapa", tr("Localidad"), "ref", ref="mapa", req=True, defecto="puerto_bravo"),
        c("junto", tr("Junto a qué lugar está"), "ref", tr("Se pone en la misma fachada, en un hueco libre."), ref="lugar", req=True),
        c("zona", tr("Zona"), "opcion", ops=ZONAS, defecto="ciudad"),
        c("suelo", tr("Clase de suelo"), "opcion", ops=SUELOS, defecto="urbano"),
        c("ancho", tr("Ancho en casillas"), "entero", minimo=1, maximo=12, defecto=4, req=True),
        c("fondo", tr("Fondo en casillas"), "entero", minimo=1, maximo=12, defecto=3, req=True),
        c("plantas_max", tr("Plantas que se permiten"), "entero", minimo=1, maximo=10, defecto=2),
        c("usos", tr("Usos que se permiten"), "textos", tr("Uno por línea: vivienda, comercio, industria o agricola.")),
        c("precio", tr("Precio de compra"), "entero", minimo=0, maximo=100000000, defecto=8000, req=True),
        c("alquiler_semana", tr("Alquiler a la semana"), "entero", minimo=0, maximo=1000000, defecto=150),
        c("oficina", tr("Oficina donde se compra"), "texto", tr("El identificador de una de las oficinas de esta misma sección de datos. Vacío, la de urbanismo de su localidad.")),
        c("revalorizacion", tr("Lo que gana de valor, por ciento"), "entero", minimo=-100, maximo=1000, defecto=0),
        c("desc", tr("Descripción"), "largo")]},
    "lugar_constructor": {"titulo": tr("Oficina, almacén u obra"), "resumen": lambda d: tr("{n}: {t}").format(n=d.get("nombre", "?"), t=d.get("tipo", "?")), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Empieza por cons_, como los demás.")),
        c("nombre", tr("Nombre"), req=True),
        c("tipo", tr("Qué es"), "opcion", ops=TIPOS_SITIO, req=True, defecto="urbanismo"),
        c("mapa", tr("Localidad"), "ref", ref="mapa", req=True, defecto="puerto_bravo"),
        c("junto", tr("Junto a qué lugar está"), "ref", ref="lugar", req=True),
        c("sonido", tr("Sonido propio"), "ref", tr("Sin valor, el de su tipo."), ref="sonido"),
        c("desc", tr("Descripción"), "largo")]},
    "edificio_constructor": {"titulo": tr("Edificio que se puede construir"), "resumen": lambda d: tr("{n}: {e} la casilla").format(n=d.get("nombre", "?"), e=d.get("coste_casilla", "?")),
                             "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("En minúscula y sin artículo: bar o restaurante.")),
        c("corto", tr("Nombre corto, para el del edificio"), ayuda=tr("Va delante del sitio de la parcela: bar, chalé. Un escondite se llama casa, para disimular.")),
        c("un", tr("Con su artículo"), ayuda=tr("Como va en una frase: un bar, una gasolinera.")),
        c("uso", tr("Uso"), "opcion", ops=USOS, req=True, defecto="vivienda"),
        c("tipo_lugar", tr("Qué es al terminarlo"), "opcion", ops=TIPOS_LUGAR, req=True, defecto="casa"),
        c("coste_casilla", tr("Lo que cuesta cada casilla con una constructora normal"), "entero", minimo=1, maximo=1000000, defecto=700, req=True),
        c("plantas_max", tr("Plantas que puede tener"), "entero", minimo=1, maximo=10, defecto=2),
        c("plantas_min", tr("Plantas que tiene como poco"), "entero", minimo=1, maximo=10, defecto=1),
        c("obligatorias", tr("Estancias que pide"), "textos", tr("Una por línea: el identificador de cada estancia.")),
        c("surtidor", tr("Tiene surtidor"), "si_no", tr("Una gasolinera: repostas en la puerta.")),
        c("banda", tr("Hace sitio a tu banda"), "si_no", tr("Un escondite: plazas para tu banda según sus casillas.")),
        c("sonido", tr("Sonido de fuera"), "ref", ref="sonido", defecto="lugar_casa"),
        c("desc", tr("Descripción"), "largo")]},
    "estancia_constructor": {"titulo": tr("Estancia del plano"), "resumen": lambda d: tr("{n}, letra {l}").format(n=d.get("nombre", "?"), l=d.get("letra", "?")), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Con su artículo: la cocina, los aseos.")),
        c("letra", tr("Letra en el plano"), req=True, ayuda=tr("Una sola letra, distinta de las demás. El punto es una casilla vacía.")),
        c("accion", tr("Qué hace Intro en una casa"), "opcion", ops=ACCIONES, defecto="mirar"),
        c("accion_local", tr("Qué hace Intro en un negocio"), "opcion", ops=ACCIONES_LOCAL, defecto="mirar"),
        c("ventana", tr("Necesita ventana"), "si_no"),
        c("solo_baja", tr("Solo en la planta baja"), "si_no"),
        c("sin_techo", tr("Sin techo: no sostiene otra planta"), "si_no"),
        c("garaje", tr("Plazas de garaje por casilla"), "decimal", minimo=0, maximo=10, defecto=0),
        c("rinde", tr("Lo que rinde al día cada casilla en un negocio"), "decimal", minimo=0, maximo=100000, defecto=0),
        c("coste_extra", tr("Lo que cuesta de más cada casilla"), "entero", minimo=0, maximo=1000000, defecto=0),
        c("desc", tr("Descripción"), "largo")]},
    "material_fase": {"titulo": tr("Material de una fase"), "campos": [
        c("clave", tr("Material"), "texto", tr("El identificador de un material."), req=True),
        c("valor", tr("Unidades por casilla"), "decimal", req=True, defecto=1.0, minimo=0, maximo=1000)]},
    "fase_obra": {"titulo": tr("Fase de la obra"), "resumen": lambda d: tr("{n}: {p} por ciento").format(n=d.get("nombre", "?"), p=d.get("pct", "?")), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Como va en una frase: los cimientos.")),
        c("pct", tr("Parte de la obra, por ciento"), "decimal", minimo=0, maximo=100, defecto=20, req=True),
        c("sonido", tr("Cómo suena"), "ref", ref="sonido"),
        c("solo_suelo", tr("Solo cuenta la planta baja"), "si_no", tr("Preparar el terreno y los cimientos.")),
        c("materiales", tr("Materiales por casilla"), "lista", sub="material_fase", como_dicc=("clave", "valor"))]},
    "material_constructor": {"titulo": tr("Material de obra"), "resumen": lambda d: tr("{n}: {p} euros").format(n=d.get("nombre", "?"), p=d.get("precio", "?")), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("En plural y sin artículo: sacos de cemento.")),
        c("un", tr("Una unidad, con su artículo"), ayuda=tr("Un saco de cemento.")),
        c("precio", tr("Precio de una unidad"), "entero", minimo=0, maximo=1000000, defecto=10, req=True)]},
    "constructora": {"titulo": tr("Quién construye"), "resumen": lambda d: tr("{n}: {p} por ciento").format(n=d.get("nombre", "?"), p=d.get("precio_pct", "?")), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True),
        c("tipo", tr("Qué es"), "opcion", ops=TIPOS_CONSTRUCTORA, req=True, defecto="empresa"),
        c("precio_pct", tr("Precio, por ciento del normal"), "entero", minimo=0, maximo=1000, defecto=100),
        c("dias_pct", tr("Lo que tarda, por ciento de lo normal"), "entero", minimo=1, maximo=1000, defecto=100),
        c("calidad_min", tr("Calidad, como poco"), "entero", minimo=0, maximo=100, defecto=50),
        c("calidad_max", tr("Calidad, como mucho"), "entero", minimo=0, maximo=100, defecto=80),
        c("desc", tr("Descripción"), "largo")]},
    "averia_constructor": {"titulo": tr("Avería de un edificio"), "resumen": lambda d: d.get("nombre", "?"), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Con su artículo: una gotera en el techo.")),
        c("coste_pct", tr("Arreglarla cuesta, por ciento de lo que vale"), "decimal", minimo=0, maximo=100, defecto=2),
        c("incendio", tr("Puede provocar un incendio"), "si_no"),
        c("desc", tr("Descripción"), "largo")]},
    "vehiculo_carga": {"titulo": tr("Vehículo de carga"), "resumen": lambda d: tr("{n}: {c}").format(n=d.get("id", "?"), c=d.get("carga", "?")), "campos": [
        c("id", tr("Modelo"), "ref", ref="modelo", req=True),
        c("carga", tr("Unidades de material que caben"), "entero", minimo=1, maximo=10000, defecto=20, req=True)]},
    "planta_plano": {"titulo": tr("Planta del plano"), "resumen": lambda d: " / ".join(d.get("filas", [])), "campos": [
        c("filas", tr("Filas"), "textos", tr("Una por línea, la primera la de la calle. Una letra por casilla (la de su estancia) y un punto para la vacía."))]},
    "plano_constructor": {"titulo": tr("Plano hecho"), "resumen": lambda d: d.get("nombre", "?"), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True),
        c("edificio", tr("Para qué edificio"), "texto", tr("El identificador del edificio.")),
        c("ancho", tr("Ancho en casillas"), "entero", minimo=1, maximo=12, defecto=4, req=True),
        c("fondo", tr("Fondo en casillas"), "entero", minimo=1, maximo=12, defecto=3, req=True),
        c("plantas", tr("Plantas, de abajo arriba"), "lista", sub="planta_plano", req=True),
        c("puertas", tr("Puertas a la calle"), "textos", tr("Una por línea: columna, fila y planta, desde cero. Por ejemplo 1,0,0.")),
        c("ventanas", tr("Ventanas"), "textos", tr("Una por línea: columna, fila y planta, desde cero."))]},
    "ajuste_casas_encargo": {"titulo": tr("Casas por encargo: números y frases"), "campos": [
        c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero.")),
        c("aviso_cada", tr("Cada cuántos días avisa la constructora de cómo va"), "entero", tr("En días del juego."), minimo=1, maximo=60, defecto=2),
        c("frases_encargo", tr("Al firmar el encargo"), "textos", tr("Una por línea; se dice una al azar. Huecos: {casa}, {parcela}, {dias}.")),
        c("frases_avance", tr("El aviso de cómo va"), "textos", tr("Una por línea. Huecos: {parcela}, {pct}, {fase}."))]},
    "casa_encargo": {"titulo": tr("Casa por encargo, llave en mano"), "resumen": lambda d: tr("{n}: plano {p}").format(n=d.get("nombre", "?"), p=d.get("plano", "?")), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Con su artículo y en minúscula: una casa de campo con porche.")),
        c("plano", tr("Plano hecho que se levanta"), "ref", tr("Uno de los planos hechos. Solo se ofrece en las parcelas en las que cabe y cumple las normas."), ref="plano_constructor", req=True),
        c("constructora", tr("Quién la construye"), "ref", tr("Una constructora de tipo empresa: pone el material, su precio y sus días."), ref="constructora", req=True),
        c("gestion_pct", tr("Lo que cobran por la gestión, por ciento"), "entero", tr("Sobre la obra y el permiso: llevar los papeles y no tener que ocuparte de nada."), minimo=0, maximo=300, defecto=10),
        c("zonas", tr("Zonas donde se ofrece"), "textos", tr("Una por línea: ciudad, campo, costa o montaña. Vacío, en todas.")),
        c("desc", tr("Descripción"), "largo", tr("Lo que dice F1 en la lista: cómo es la casa y quién la hace."))]},
}
SECCIONES = [("constructor", tr("Modo constructor: números y frases"), "ajuste_constructor"), ("parcelas_constructor", tr("Modo constructor: parcelas"), "parcela_constructor"),
             ("lugares_constructor", tr("Modo constructor: oficinas, almacenes y obras"), "lugar_constructor"),
             ("edificios_constructor", tr("Modo constructor: edificios"), "edificio_constructor"), ("estancias_constructor", tr("Modo constructor: estancias del plano"), "estancia_constructor"),
             ("fases_obra", tr("Modo constructor: fases de la obra"), "fase_obra"), ("materiales_constructor", tr("Modo constructor: materiales"), "material_constructor"),
             ("constructoras", tr("Modo constructor: quién construye"), "constructora"), ("averias_constructor", tr("Modo constructor: averías"), "averia_constructor"),
             ("vehiculos_carga", tr("Modo constructor: vehículos de carga"), "vehiculo_carga"), ("planos_constructor", tr("Modo constructor: planos hechos"), "plano_constructor"),
             ("ajuste_casas_encargo", tr("Casas por encargo: números y frases"), "ajuste_casas_encargo"),
             ("casas_encargo", tr("Casas por encargo, llave en mano"), "casa_encargo")]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    pos = next((k for k, x in enumerate(secciones) if x[0] == "lineas_ferry"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
