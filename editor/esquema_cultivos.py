"""Esquema del editor para lo que se cultiva y lo que se hace con la cosecha (data/datos/trabajos_mundo.json): el silo de
grano (juego/agronomia.py), el suelo y las plagas de la parcela (juego/sanidad_cultivos.py), el huerto y los frutales de
la granja (juego/huerto.py), el obrador (juego/agroindustria.py), el cuaderno de campo (juego/registro_productos.py), los
sellos (juego/certificacion_campo.py), el agua y el tiempo del campo (juego/agua_campo.py) y la despensa del campo (juego/despensa_campo.py): sus números y
frases, las hortalizas, los frutales, las recetas del obrador y qué producto de la despensa sale de cada cosa."""
from juego.i18n import tr
from juego import agroindustria, agronomia, agua_campo, certificacion_campo, despensa_campo, huerto, registro_productos, sanidad_cultivos


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_D = "decimal"
_E = "entero"
_PCT = tr("Por ciento.")

# clave: (etiqueta, ayuda, mínimo, máximo, tipo)
_NUMEROS = {
    "agronomia": {
        "capacidad_silo": (tr("Kilos que caben en el silo"), "", 1, 1000000, _E),
        "horas_guardar": (tr("Horas que lleva guardar la cosecha en el silo"), "", 0, 24, _D),
        "calidad_buena": (tr("Salud de la cosecha para ser de buena calidad"), tr("Sobre 100. La salud pasa de 100 solo con la parcela labrada."), 0, 300, _E),
        "calidad_excelente": (tr("Salud de la cosecha para ser de calidad excelente"), tr("Por encima de 100, solo se llega con la parcela labrada."), 0, 300, _E),
        "factor_normal": (tr("Lo que multiplica el precio la calidad normal"), "", 0, 10, _D),
        "factor_buena": (tr("Lo que multiplica el precio la buena calidad"), "", 0, 10, _D),
        "factor_excelente": (tr("Lo que multiplica el precio la calidad excelente"), "", 0, 10, _D),
        "precio_var": (tr("Cuánto cambia el precio al contado de un día a otro"), _PCT, 0, 100, _E),
        "pedidos_dia": (tr("Pedidos mayoristas que publica la cooperativa cada día"), "", 0, 20, _E),
        "pedido_kg_min": (tr("Kilos de un pedido mayorista, como poco"), "", 1, 100000, _E),
        "pedido_kg_max": (tr("Kilos de un pedido mayorista, como mucho"), "", 1, 100000, _E),
        "pedido_prima": (tr("Lo que paga de más un pedido mayorista"), _PCT, 0, 1000, _E),
        "pedido_peso_normal": (tr("Cuántos pedidos piden calidad normal"), tr("En proporción a los otros dos."), 0, 100, _E),
        "pedido_peso_buena": (tr("Cuántos pedidos piden buena calidad"), tr("En proporción a los otros dos."), 0, 100, _E),
        "pedido_peso_excelente": (tr("Cuántos pedidos piden calidad excelente"), tr("En proporción a los otros dos."), 0, 100, _E),
    },
    "sanidad_cultivos": {
        "fert_salud": (tr("Salud que suma o resta al día el suelo"), tr("Con el suelo a 100 suma esto; a 0, lo resta; a 50, nada."), 0, 50, _D),
        "fert_kilos": (tr("Kilos de más o de menos que da el suelo"), tr("Por ciento, con el suelo a 100 o a 0."), 0, 100, _E),
        "suelo_serie": (tr("Fertilidad que se lleva una cosecha"), tr("La de un cultivo que no dice la suya. En negativo, la quita."), -100, 100, _E),
        "repetir_suelo": (tr("Fertilidad que se pierde al repetir el mismo cultivo"), "", 0, 100, _E),
        "verde_precio": (tr("Precio del abono verde"), "", 0, 100000, _E),
        "verde_dias": (tr("Días que crece el abono verde"), tr("Mientras, no se puede sembrar."), 1, 30, _E),
        "verde_suelo": (tr("Fertilidad que da el abono verde"), "", 0, 100, _E),
        "verde_horas": (tr("Horas que lleva sembrar el abono verde"), "", 0, 24, _D),
        "abono_kg_punto": (tr("Kilos de abono por cada punto de fertilidad"), "", 1, 100000, _E),
        "abono_max_ciclo": (tr("Puntos de fertilidad de abono que admite la parcela entre cosecha y cosecha"), tr("De más, quemaría la planta."), 0, 100, _E),
        "abono_salud": (tr("Salud que da al cultivo en pie cada punto de abono"), "", 0, 10, _D),
        "abono_saco_kg": (tr("Kilos de un saco de abono de la cooperativa"), "", 1, 1000, _E),
        "abono_saco_precio": (tr("Precio de un saco de abono"), "", 0, 10000, _E),
        "abono_sacos": (tr("Sacos de abono que se compran de una vez"), "", 1, 1000, _E),
        "abono_horas": (tr("Horas que lleva echar el abono"), "", 0, 24, _D),
        "plaga_pct": (tr("Probabilidad de plaga cada día"), tr("Por ciento, con el suelo a 50 y sin repetir cultivo. Sube con el suelo pobre, el cultivo repetido y el calor."), 0, 100, _D),
        "plaga_inicio": (tr("Fuerza de una plaga al salir"), tr("De 0 a 100."), 1, 100, _E),
        "plaga_crece": (tr("Lo que crece una plaga cada día"), "", 0, 100, _E),
        "plaga_dano": (tr("Salud que quita la plaga al día"), tr("Por ciento de su fuerza."), 0, 100, _E),
        "plaga_visible": (tr("Fuerza a la que la plaga se nota sola"), tr("Antes, solo se encuentra inspeccionando."), 1, 100, _E),
        "plaga_kilos": (tr("Kilos que se pierden al cosechar con la plaga encima"), tr("Por ciento, con la plaga a 100."), 0, 100, _E),
        "repetir_plaga": (tr("Cuánto sube la probabilidad de plaga cada vez que se repite cultivo"), _PCT, 0, 1000, _E),
        "calor_plaga": (tr("Cuánto sube la probabilidad de plaga en primavera y verano"), _PCT, 0, 1000, _E),
        "inspeccion_horas": (tr("Horas que lleva inspeccionar el cultivo"), "", 0, 24, _D),
        "eco_precio": (tr("Precio del tratamiento ecológico"), "", 0, 100000, _E),
        "eco_horas": (tr("Horas que lleva el tratamiento ecológico"), "", 0, 24, _D),
        "eco_pct": (tr("Probabilidad de que el ecológico acabe con la plaga"), _PCT, 0, 100, _E),
        "eco_baja": (tr("Fuerza que le quita a la plaga el ecológico cuando sale bien"), "", 0, 100, _E),
        "eco_baja_fallo": (tr("Fuerza que le quita a la plaga el ecológico cuando no basta"), "", 0, 100, _E),
        "quimico_precio": (tr("Precio del tratamiento químico"), "", 0, 100000, _E),
        "quimico_horas": (tr("Horas que lleva el tratamiento químico"), "", 0, 24, _D),
        "quimico_pct": (tr("Probabilidad de que el químico acabe con la plaga"), _PCT, 0, 100, _E),
        "quimico_suelo": (tr("Fertilidad que quita el químico"), "", 0, 100, _E),
        "plazo_seguridad": (tr("Días que hay que esperar para cosechar tras el químico"), "", 0, 30, _E),
        "analisis_precio": (tr("Precio del análisis del suelo"), "", 0, 100000, _E),
        "analisis_dias": (tr("Días entre un análisis del suelo y otro"), "", 1, 60, _E),
        "ayuda_euros": (tr("Lo que paga la ayuda de buenas prácticas"), "", 0, 100000, _E),
        "ayuda_dias": (tr("Días entre una ayuda y otra"), "", 1, 60, _E),
        "ayuda_fert": (tr("Fertilidad que pide la ayuda"), "", 0, 100, _E),
        "ayuda_sin_quimico": (tr("Días sin químicos que pide la ayuda"), "", 0, 120, _E),
        "ayuda_analisis": (tr("Días que vale un análisis para la ayuda"), "", 1, 120, _E),
    },
    "huerto": {
        "bancales_serie": (tr("Bancales que trae la granja"), "", 1, 50, _E),
        "bancales_max": (tr("Bancales que caben en el huerto"), "", 1, 50, _E),
        "bancal_precio": (tr("Precio de un bancal más"), "", 0, 100000, _E),
        "invernadero_precio": (tr("Precio del invernadero"), "", 0, 1000000, _E),
        "invernadero_bancales": (tr("Bancales que cubre el invernadero"), "", 1, 50, _E),
        "goteo_precio": (tr("Precio del riego por goteo"), "", 0, 100000, _E),
        "goteo_pct": (tr("Cuánto menos se secan los bancales con goteo"), _PCT, 0, 100, _E),
        "jornal_dia": (tr("Jornal del jornalero, cada día"), "", 0, 10000, _E),
        "cuidar_horas": (tr("Horas que lleva regar y escardar el huerto"), "", 0, 24, _D),
        "sembrar_horas": (tr("Horas que lleva sembrar un bancal"), "", 0, 24, _D),
        "coger_horas": (tr("Horas que lleva coger un bancal"), "", 0, 24, _D),
        "agua_dia": (tr("Agua que pierde un bancal cada día"), tr("De 0 a 100."), 0, 100, _D),
        "agua_verano": (tr("Agua que pierde un bancal cada día de verano"), "", 0, 100, _D),
        "agua_invernadero": (tr("Agua que pierde cada día un bancal bajo el invernadero"), "", 0, 100, _D),
        "lluvia": (tr("Agua que da la lluvia"), "", 0, 100, _D),
        "hierba_dia": (tr("Malas hierbas que crecen cada día"), "", 0, 100, _D),
        "dano_seca": (tr("Salud que pierde un bancal seco"), "", 0, 100, _D),
        "dano_hierba": (tr("Salud que pierde un bancal con malas hierbas"), "", 0, 100, _D),
        "dano_fuera": (tr("Salud que pierde una hortaliza fuera de su estación"), "", 0, 100, _D),
        "mejora": (tr("Salud que gana un bancal cuando todo va bien"), "", 0, 100, _D),
        "pasada_dias": (tr("Días que aguanta lista una hortaliza antes de pasarse"), "", 0, 30, _E),
        "dano_pasada": (tr("Salud que pierde cada día una hortaliza pasada"), "", 0, 100, _D),
        "precio_var": (tr("Cuánto cambia el precio de la cosecha de un día a otro"), _PCT, 0, 100, _E),
        "fila": (tr("Frutales que se plantan en una fila"), "", 1, 100, _E),
        "frutales_max": (tr("Frutales que caben en la granja"), "", 1, 1000, _E),
        "plantar_horas_fila": (tr("Horas que lleva plantar una fila"), "", 0, 24, _D),
        "coger_horas_arbol": (tr("Horas que lleva recoger cada árbol"), "", 0, 24, _D),
        "podar_horas_arbol": (tr("Horas que lleva podar cada árbol"), "", 0, 24, _D),
        "poda_pct": (tr("Cuánto más da un árbol podado"), _PCT, 0, 200, _E),
    },
    "agroindustria": {
        "obrador_precio": (tr("Precio de montar el obrador"), "", 0, 1000000, _E),
        "mejora_precio": (tr("Precio de cada mejora del obrador"), tr("Por el nivel que tiene: la segunda mejora cuesta el doble."), 0, 1000000, _E),
        "niveles": (tr("Niveles del obrador"), "", 1, 10, _E),
        "nivel_rinde": (tr("Cuánto más saca de cada lote cada nivel"), _PCT, 0, 100, _E),
        "demanda_dia": (tr("Cosas tuyas que compra el mercado cada día en tu puesto"), "", 0, 1000, _E),
        "puesto_horas": (tr("Horas que lleva vender en el puesto"), "", 0, 24, _D),
        "precio_var": (tr("Cuánto cambia el precio de lo elaborado de un día a otro"), _PCT, 0, 100, _E),
    },
    "registro_productos": {
        "max_lotes": (tr("Lotes vendidos que guarda el cuaderno de campo"), tr("Los últimos; los más viejos se borran."), 1, 500, _E),
    },
    "certificacion_campo": {
        "camara_precio": (tr("Precio de la cámara frigorífica de la granja"), "", 0, 1000000, _E),
        "merma_dia": (tr("Lo fresco que se estropea cada día sin cámara"), _PCT, 0, 100, _D),
        "merma_camara": (tr("Lo fresco que se estropea cada día con cámara"), _PCT, 0, 100, _D),
        "inspeccion_precio": (tr("Precio de la inspección sanitaria"), "", 0, 100000, _E),
        "inspeccion_dias": (tr("Días que vale la inspección sanitaria"), "", 1, 1000, _E),
        "inspeccion_horas": (tr("Horas que lleva la inspección sanitaria"), "", 0, 24, _D),
        "suspenso_pct": (tr("Probabilidad de suspender la inspección guardando fresco sin cámara"), _PCT, 0, 100, _E),
        "suspenso_camara": (tr("Probabilidad de suspender la inspección guardando fresco con cámara"), _PCT, 0, 100, _E),
        "eco_precio": (tr("Precio del sello ecológico"), "", 0, 100000, _E),
        "eco_dias": (tr("Días que vale el sello ecológico"), "", 1, 1000, _E),
        "eco_sin_quimico": (tr("Días sin tratar con químico que pide el sello ecológico"), "", 0, 1000, _E),
        "eco_prima": (tr("Cuánto más se paga con el sello ecológico"), _PCT, 0, 500, _E),
        "origen_precio": (tr("Precio del sello de origen"), "", 0, 100000, _E),
        "origen_dias": (tr("Días que vale el sello de origen"), "", 1, 1000, _E),
        "origen_prima": (tr("Cuánto más se paga lo del obrador con el sello de origen"), _PCT, 0, 500, _E),
    },
    "agua_campo": {
        "dotacion_m3": (tr("Metros cúbicos de agua de la parcela en cada estación"), tr("La concesión de la comunidad de regantes."), 0, 1000000, _E),
        "riego_m3": (tr("Metros cúbicos que gasta un riego de la parcela"), tr("También es lo que trae un turno de agua suelto."), 1, 100000, _E),
        "agua_precio_m3": (tr("Euros por metro cúbico de un turno de agua suelto"), "", 0, 100, _D),
        "goteo_precio": (tr("Precio del riego por goteo de la parcela"), "", 0, 1000000, _E),
        "goteo_ahorro": (tr("Agua que ahorra el goteo en cada riego"), tr("Por ciento. La tierra se seca otro tanto más despacio."), 0, 100, _E),
        "sequia_dias": (tr("Días seguidos sin llover para que pueda declararse la sequía"), tr("Fuera del verano."), 1, 365, _E),
        "sequia_pct": (tr("Probabilidad de que se declare la sequía cada día, pasados esos días"), _PCT, 0, 100, _D),
        "sequia_corte": (tr("Lo que recorta la sequía la concesión de agua"), _PCT, 0, 100, _E),
        "sequia_secado": (tr("Cuánto más se seca la tierra con sequía"), _PCT, 0, 500, _E),
        "calor_secado": (tr("Cuánto más se seca la tierra con calor"), _PCT, 0, 500, _E),
        "helada_pct": (tr("Probabilidad de helada cada noche de invierno"), _PCT, 0, 100, _D),
        "helada_primavera_pct": (tr("Probabilidad de helada cada noche al empezar la primavera"), _PCT, 0, 100, _D),
        "helada_primavera_dias": (tr("Días de primavera en que todavía puede helar"), "", 0, 90, _E),
        "antiheladas_precio": (tr("Precio de la protección antiheladas de los frutales"), "", 0, 1000000, _E),
        "antiheladas_pct": (tr("Daño de la helada que quita la protección antiheladas"), _PCT, 0, 100, _E),
        "granizo_pct": (tr("Probabilidad de granizo cada día de primavera y verano"), _PCT, 0, 100, _D),
        "granizo_dano": (tr("Salud o fruta que se lleva el granizo"), _PCT, 0, 100, _E),
        "malla_precio": (tr("Precio de la malla antigranizo de los frutales"), "", 0, 1000000, _E),
        "malla_pct": (tr("Daño del granizo que quita la malla"), _PCT, 0, 100, _E),
        "seguro_pct": (tr("Cuota semanal del seguro de las cosechas"), tr("Por ciento de lo que vale lo sembrado y plantado."), 0, 100, _D),
        "seguro_cubre": (tr("Lo que paga el seguro de lo perdido"), _PCT, 0, 100, _E),
        "seguro_min": (tr("Lo mínimo que paga el seguro"), tr("Si lo perdido da menos, no paga: es la franquicia."), 0, 100000, _E),
    },
    "despensa_campo": {
        "coger_horas": (tr("Horas que lleva llenar la cesta en la granja"), "", 0, 24, _D),
        "restaurante_pct": (tr("Lo que paga un restaurante de más que la cooperativa"), _PCT, 0, 200, _E),
        "restaurante_tope": (tr("Unidades de tu granja que compran los restaurantes cada día"), tr("Entre todos los locales. Cero: no compran nada."), 0, 1000, _E),
        "restaurante_horas": (tr("Horas que lleva hacer el reparto a un restaurante"), "", 0, 24, _D),
        "menu_platos": (tr("Cosas de la cesta que pide cada día el menú del día"), "", 0, 20, _E),
        "menu_pct": (tr("Lo que pagan de más por lo que pide el menú del día"), _PCT, 0, 200, _E),
        "desayuno_ahorro": (tr("Euros que ahorra cada desayuno de la casa rural hecho con lo de tu granja"), tr("Cero: los desayunos no salen de la granja."), 0, 100, _E),
        "cata_cada": (tr("Días entre una cata y la siguiente en tu casa rural"), "", 1, 365, _E),
        "cata_precio": (tr("Euros que paga cada asistente a una cata"), "", 1, 1000, _E),
        "cata_personas_hab": (tr("Personas que vienen a la cata por cada habitación llena"), "", 0, 10, _D),
        "cata_por_unidad": (tr("Asistentes que se reparten cada unidad de lo elaborado"), "", 1, 50, _E),
        "cata_minimo": (tr("Unidades de lo elaborado que hacen falta para una cata"), "", 1, 100, _E),
        "cata_horas": (tr("Horas que lleva una cata"), "", 0, 24, _D),
        "cata_prestigio": (tr("Prestigio en la cooperativa que da cada cata"), "", 0, 20, _E),
        "compost_kg_unidad": (tr("Kilos de compost de cada unidad de comida que se echa a perder"), "", 0, 10, _D),
        "compost_bancal_kg": (tr("Kilos de compost de un bancal del huerto que se seca"), "", 0, 1000, _D),
    },
}

# clave: (etiqueta, huecos)
_FRASES = {
    "agronomia": {
        "frases_guardar": (tr("Guardar la cosecha en el silo"), "{kg}, {cultivo}, {calidad}, {libre} y {capacidad}"),
        "frases_guardar_parcial": (tr("Guardar solo lo que cabe en el silo"), "{kg}, {cultivo}, {calidad} y {resto}"),
        "frases_silo_lleno": (tr("El silo está lleno"), "{capacidad}"),
        "frases_sin_cosecha": (tr("No hay cosecha que guardar"), ""),
        "frases_venta_silo": (tr("Vender del silo"), "{kg}, {cultivo}, {calidad} y {euros}"),
        "frases_sin_lote": (tr("Ya no queda eso en el silo"), ""),
        "frases_pedido_hecho": (tr("Entregar un pedido mayorista"), "{kg}, {cultivo}, {calidad} y {euros}"),
        "frases_sin_existencia": (tr("No hay bastante para un pedido"), "{kg}, {cultivo} y {calidad}"),
    },
    "sanidad_cultivos": {
        "sonidos_abonar": (tr("Cómo suena echar abono"), ""),
        "sonidos_tratar": (tr("Cómo suena tratar la plaga"), ""),
        "frases_plaga_vista": (tr("Encuentras la plaga al inspeccionar"), "{cultivo}"),
        "frases_plaga_sola": (tr("La plaga se nota sola"), "{cultivo}"),
        "frases_sano": (tr("El cultivo está sano"), "{cultivo}"),
        "frases_eco_bien": (tr("El ecológico acaba con la plaga"), ""),
        "frases_eco_mal": (tr("El ecológico no basta"), ""),
        "frases_quimico_bien": (tr("El químico acaba con la plaga"), "{dias}"),
        "frases_quimico_mal": (tr("El químico no basta"), ""),
        "frases_verde": (tr("Sembrar el abono verde"), "{dias}"),
        "frases_verde_enterrado": (tr("Se entierra el abono verde"), ""),
        "frases_abonar": (tr("Echar abono"), "{kilos}, {origen} y {fert}"),
        "frases_abono_tope": (tr("La parcela no admite más abono"), ""),
        "frases_ayuda": (tr("Cobrar la ayuda de buenas prácticas"), "{euros}"),
    },
    "huerto": {
        "sonidos_podar": (tr("Cómo suena podar los frutales"), ""),
        "frases_sembrar": (tr("Sembrar un bancal"), "{cultivo}, {n} y {dias}"),
        "frases_cuidar": (tr("Regar y escardar el huerto"), ""),
        "frases_coger": (tr("Coger un bancal"), "{kg}, {cultivo} y {n}"),
        "frases_lista": (tr("Hay hortalizas para coger"), "{cultivo}"),
        "frases_pasada": (tr("Se pasan las hortalizas"), "{cultivo}"),
        "frases_perdida": (tr("Se seca un bancal"), "{cultivo}"),
        "frases_invernadero": (tr("Montar el invernadero"), "{n}"),
        "frases_bancal": (tr("Hacer un bancal"), "{n}"),
        "frases_goteo": (tr("Poner el riego por goteo"), ""),
        "frases_jornalero": (tr("Contratar al jornalero"), "{euros}"),
        "frases_jornalero_fuera": (tr("Despedir al jornalero"), ""),
        "frases_jornalero_impagado": (tr("El jornalero se va sin cobrar"), ""),
        "frases_plantar": (tr("Plantar una fila de frutales"), "{n}, {arboles} y {dias}"),
        "frases_frutales_listos": (tr("Los frutales tienen la cosecha lista"), "{arboles}"),
        "frases_coger_frutales": (tr("Recoger los frutales"), "{n}, {arboles}, {kg} y {fruto}"),
        "frases_podar": (tr("Podar los frutales"), "{n} y {arboles}"),
        "frases_venta": (tr("Vender a la cooperativa lo cosechado"), "{detalle} y {euros}"),
    },
    "agroindustria": {
        "frases_obrador": (tr("Montar el obrador"), ""),
        "frases_mejora": (tr("Mejorar el obrador"), "{n}"),
        "frases_elaborar": (tr("Elaborar un lote"), "{horas}, {lote}, {kg} y {crudo}"),
        "frases_proceso": (tr("El lote queda reposando"), "{dias}"),
        "frases_listo": (tr("El lote ya está listo"), "{lote}"),
        "frases_puesto": (tr("Vender en tu puesto del mercado"), "{lista} y {euros}"),
        "frases_mayor": (tr("Vender a la cooperativa al por mayor"), "{lista} y {euros}"),
    },
    "registro_productos": {
        "frases_vacio": (tr("El cuaderno de campo está vacío"), ""),
        "frases_sin_lotes": (tr("Todavía no se ha vendido nada"), ""),
    },
    "certificacion_campo": {
        "sonidos_camara": (tr("Cómo suena montar la cámara frigorífica"), ""),
        "sonidos_sello": (tr("Cómo suena recibir un sello"), ""),
        "sonidos_inspeccion": (tr("Cómo suena la inspección"), ""),
        "frases_camara": (tr("Montar la cámara frigorífica"), ""),
        "frases_merma": (tr("Se estropea algo de lo fresco"), "{lista}"),
        "frases_inspeccion_bien": (tr("Aprobar la inspección"), "{dia}"),
        "frases_inspeccion_mal": (tr("Suspender la inspección"), ""),
        "frases_eco": (tr("Recibir el sello ecológico"), "{dia} y {pct}"),
        "frases_origen": (tr("Recibir el sello de origen"), "{dia} y {pct}"),
        "frases_eco_retirado": (tr("Te retiran el sello ecológico"), ""),
        "frases_caducado": (tr("Se acaba la inspección o un sello"), "{que}"),
    },
    "agua_campo": {
        "sonidos_helada": (tr("Cómo suena una helada"), ""),
        "sonidos_granizo": (tr("Cómo suena una granizada"), ""),
        "sonidos_agua": (tr("Cómo suena comprar un turno de agua"), ""),
        "frases_sin_agua": (tr("No queda agua para regar"), "{m3} y {riego}"),
        "frases_turno": (tr("Comprar un turno de agua"), "{m3} y {euros}"),
        "frases_goteo": (tr("Poner el goteo en la parcela"), ""),
        "frases_antiheladas": (tr("Poner la protección antiheladas"), ""),
        "frases_malla": (tr("Poner la malla antigranizo"), ""),
        "frases_helada": (tr("Hiela en el campo"), "{lista}"),
        "frases_granizo": (tr("Graniza en el campo"), "{lista}"),
        "frases_sequia": (tr("Se declara la sequía"), "{dias}"),
        "frases_sequia_fin": (tr("Se acaba la sequía"), ""),
        "frases_seguro_alta": (tr("Asegurar las cosechas"), "{euros} y {pct}"),
        "frases_seguro_baja": (tr("Dar de baja el seguro de las cosechas"), ""),
        "frases_seguro_paga": (tr("El seguro paga los daños"), "{euros}"),
        "frases_seguro_impago": (tr("Baja del seguro por no poder pagar"), ""),
    },
    "despensa_campo": {
        "tipos_restaurante": (tr("Tipos de lugar que compran lo de tu granja"), ""),
        "frases_cesta": (tr("Llevar a casa lo de la granja"), "{detalle}"),
        "frases_falta_sitio": (tr("No cabe más en la bolsa de la compra"), ""),
        "frases_no_queda": (tr("Ya no queda de eso en la granja"), ""),
        "frases_rest": (tr("Vender lo de tu granja a un restaurante"), "{lugar}, {detalle} y {euros}"),
        "frases_rest_hecho": (tr("Hoy los restaurantes ya no compran más"), ""),
        "frases_rest_nada": (tr("No hay nada que interese a la cocina"), ""),
        "frases_desayunos": (tr("Los desayunos de la casa rural salen de tu granja"), "{n} y {euros}"),
        "frases_cata": (tr("Una cata en tu casa rural"), "{personas}, {detalle} y {euros}"),
    },
}
_MODULOS = {"agronomia": agronomia, "sanidad_cultivos": sanidad_cultivos, "huerto": huerto, "agroindustria": agroindustria,
            "registro_productos": registro_productos, "certificacion_campo": certificacion_campo, "agua_campo": agua_campo,
            "despensa_campo": despensa_campo}


def _campos(seccion):
    aj = _MODULOS[seccion].AJ
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, ayuda, minimo, maximo, t = _NUMEROS[seccion][k]
        campos.append(c(k, e, t, ayuda, minimo=minimo, maximo=maximo, grupo=tr("Números"), defecto=int(serie) if t == _E else serie))
    for k in aj._l:
        e, huecos = _FRASES[seccion][k]
        if k == "tipos_restaurante":
            campos.append(c(k, e, "textos", tr("Uno por línea, como en el campo Tipo de un lugar: comida, taberna, bar, pizzeria, hotel."), grupo=tr("Números")))
            continue
        if k.startswith("sonidos_"):
            campos.append(c(k, e, "refs", tr("Uno o varios sonidos del juego o de tu mod: suena uno al azar."), ref="sonido", grupo=tr("Sonidos")))
            continue
        campos.append(c(k, e, "textos", (tr("Una por línea; se dice una al azar. ") + (tr("Huecos: ") + huecos + ". " if huecos else "")
                                         + tr("[o|a] cambia con tu protagonista.")).strip(), grupo=tr("Frases")))
    return campos


ESQUEMAS = {
    "ajuste_agronomia": {"titulo": tr("El silo de grano: números y frases"), "campos": _campos("agronomia")},
    "ajuste_sanidad_cultivos": {"titulo": tr("El suelo y las plagas de la parcela: números y frases"), "campos": _campos("sanidad_cultivos")},
    "ajuste_huerto": {"titulo": tr("El huerto y los frutales: números y frases"), "campos": _campos("huerto")},
    "ajuste_agroindustria": {"titulo": tr("El obrador de la granja: números y frases"), "campos": _campos("agroindustria")},
    "ajuste_registro_productos": {"titulo": tr("El cuaderno de campo: números y frases"), "campos": _campos("registro_productos")},
    "ajuste_certificacion_campo": {"titulo": tr("La cámara, la inspección y los sellos: números y frases"), "campos": _campos("certificacion_campo")},
    "ajuste_agua_campo": {"titulo": tr("El agua de riego, el tiempo del campo y el seguro de las cosechas: números y frases"), "campos": _campos("agua_campo")},
    "ajuste_despensa_campo": {"titulo": tr("La despensa del campo: números y frases"), "campos": _campos("despensa_campo")},
    "cesta_granja": {"titulo": tr("De la granja a la despensa de casa"), "resumen": lambda d: tr('{get}: {get2}').format(get=d.get("producto") or d.get("id", "?"), get2=d.get("clave", "?")), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Si coincide con un producto de las tiendas de comida, es ese producto: tomates, leche.")),
        c("producto", tr("Producto de las tiendas de comida"), ayuda=tr("Para dar el mismo producto desde dos sitios, como la carne picada de la vaca y la del cerdo. "
                                                                        "Sin valor, el del identificador.")),
        c("origen", tr("De dónde sale"), "opcion", req=True, defecto="huerto",
          ops=[("huerto", tr("El huerto y los frutales")), ("agronomia", tr("El silo de la parcela")), ("ganaderia", tr("Lo que da tu ganado: leche y huevos")),
               ("carne", tr("La carne de tu ganado")), ("apicultura", tr("Tus colmenas: la miel y la cera")),
               ("agroindustria", tr("El obrador"))]),
        c("clave", tr("Identificador en su origen"), req=True,
          ayuda=tr("La hortaliza o el fruto (lechugas, manzanas), el cultivo de la parcela (tomate), lo que da el ganado (leche, leche_cabra, huevos, huevos_pato), "
                   "la especie para la carne (gallina, vaca), lo de tus colmenas (miel) o la receta del obrador (harina, queso).")),
        c("kg_por_unidad", tr("Kilos, litros o unidades de origen de cada lote"), "decimal", tr("Seis huevos hacen media docena; dos kilos, un melón."),
          minimo=0.01, maximo=1000, defecto=1, req=True),
        c("da", tr("Unidades de la despensa que salen de cada lote"), "entero", tr("Un queso curado de un kilo son cuatro cuñas. Sin valor, una."), minimo=1, maximo=100),
        c("desayuno", tr("Sirve para los desayunos de la casa rural"), "si_no", tr("Solo vale en lotes de una unidad.")),
        c("cata", tr("Se da a probar en las catas de la casa rural"), "si_no", tr("Lo elaborado en el obrador: el vino, el queso, el aceite."))]},
    "hortaliza": {"titulo": tr("Hortaliza del huerto"), "resumen": lambda d: tr('{get}: {get2} días').format(get=d.get("nombre", "?"), get2=d.get("dias", 5)), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("En minúscula y en plural, como va en una frase: lechugas, judías verdes.")),
        c("siembra", tr("Estaciones en que se siembra al aire libre"), "refs", tr("Bajo el invernadero, en cualquiera."), ref="estacion_campo", req=True),
        c("crece", tr("Estaciones en que crece bien"), "refs", tr("Fuera de ellas sufre cada día, si no está bajo el invernadero. Sin marcar, las de la siembra."), ref="estacion_campo"),
        c("dias", tr("Días hasta que se coge"), "entero", minimo=1, maximo=120, defecto=5, req=True),
        c("kg", tr("Kilos de un bancal perfecto"), "entero", minimo=1, maximo=100000, defecto=10, req=True),
        c("precio_kg", tr("Euros por kilo en la cooperativa"), "decimal", minimo=0, maximo=10000, defecto=1),
        c("semilla", tr("Precio de la semilla o el plantel de un bancal"), "entero", minimo=0, maximo=100000, defecto=5),
        c("grupo", tr("Grupo para el obrador"), ayuda=tr("Un identificador: fruta, para que valga para la mermelada; medicinal, para las plantas medicinales. Sin valor, ninguno.")),
        c("perecedero", tr("Se estropea guardado"), "si_no", tr("Con sí, lo guardado en la granja se echa a perder un poco cada día si no hay cámara frigorífica.")),
        c("helada", tr("Salud que le quita una helada"), "entero", tr("De 0, si aguanta el frío, a 100, si la helada la mata."), minimo=0, maximo=100, defecto=0)]},
    "frutal": {"titulo": tr("Frutal, olivo o viña de la granja"), "resumen": lambda d: tr('{get}: {get2}').format(get=d.get("arboles", "?"), get2=d.get("nombre", "?")), "campos": [
        c("id", tr("Identificador"), req=True),
        c("arboles", tr("Cómo se llaman, en plural"), req=True, ayuda=tr("Va detrás de cuántos son: olivos, cepas, manzanos.")),
        c("fruto", tr("Identificador de lo que dan"), req=True, ayuda=tr("El que piden las recetas del obrador: aceituna, uva. Cada frutal, el suyo.")),
        c("nombre", tr("Nombre de lo que dan"), req=True, ayuda=tr("En minúscula, como va detrás de «kilos de»: aceituna, manzanas.")),
        c("grupo", tr("Grupo para el obrador"), ayuda=tr("Un identificador: fruta, para que valga para la mermelada. Sin valor, ninguno.")),
        c("precio", tr("Precio de cada plantón"), "entero", minimo=0, maximo=100000, defecto=20),
        c("dias", tr("Días hasta su primera cosecha"), "entero", tr("Son plantones ya formados: unos días, no años."), minimo=0, maximo=1000, defecto=28),
        c("kg", tr("Kilos por árbol en cada cosecha"), "decimal", minimo=0, maximo=10000, defecto=10, req=True),
        c("cosecha", tr("Estaciones en que se recoge"), "refs", tr("Una cosecha al año, en cualquiera de ellas."), ref="estacion_campo", req=True),
        c("precio_kg", tr("Euros por kilo en la cooperativa"), "decimal", minimo=0, maximo=10000, defecto=1),
        c("perecedero", tr("Lo que dan se estropea guardado"), "si_no", tr("Con sí, lo guardado en la granja se echa a perder un poco cada día si no hay cámara frigorífica.")),
        c("helada", tr("Cosecha que le quita una helada"), "entero", tr("Por ciento de la cosecha del año: la helada de primavera quema la flor. De 0 a 100."), minimo=0, maximo=100, defecto=0)]},
    "receta_obrador": {"titulo": tr("Receta del obrador"), "resumen": lambda d: tr('{get}: de {get2}').format(get=d.get("nombre", "?"), get2=d.get("crudo_nombre", "?")), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Como se dice en el menú: Aceite de oliva.")),
        c("crudo", tr("Identificador de lo que gasta"), req=True,
          ayuda=tr("Un cultivo de la parcela (trigo, tomate), lo que da un frutal (aceituna, uva), una hortaliza, un grupo (fruta), un producto del ganado (leche) o lo que sale de otra receta (harina, para el pan).")),
        c("crudo_nombre", tr("Cómo se dice lo que gasta"), req=True, ayuda=tr("En minúscula, como va detrás de «kilos de»: trigo, aceituna.")),
        c("kg", tr("Kilos que gasta cada lote"), "entero", minimo=1, maximo=100000, defecto=10, req=True),
        c("sale", tr("Unidades que salen de cada lote"), "entero", minimo=1, maximo=100000, defecto=5, req=True),
        c("una", tr("Una unidad, con su artículo"), req=True, ayuda=tr("una botella de aceite de un litro.")),
        c("unidades", tr("Las unidades, en plural y sin número"), req=True, ayuda=tr("botellas de aceite de un litro.")),
        c("coste", tr("Lo demás que cuesta cada lote"), "entero", tr("Botellas, tarros, azúcar, la almazara..."), minimo=0, maximo=100000, defecto=0),
        c("horas", tr("Horas que lleva cada lote"), "entero", minimo=1, maximo=24, defecto=2),
        c("dias", tr("Días que reposa hasta estar listo"), "entero", tr("Lo que fermenta o cura. Cero, listo al momento."), minimo=0, maximo=120, defecto=0),
        c("precio", tr("Precio de cada unidad en tu puesto del mercado"), "decimal", minimo=0, maximo=100000, defecto=2),
        c("precio_mayor", tr("Precio de cada unidad a la cooperativa"), "decimal", minimo=0, maximo=100000, defecto=1),
        c("nivel", tr("Nivel del obrador que pide"), "entero", minimo=1, maximo=10, defecto=1),
        c("sonido", tr("Cómo suena al elaborarlo"), "ref", tr("Sin valor, una olla que hierve. La prensa y el molino: obrador_prensa."), ref="sonido"),
        c("comprar", tr("Euros por kilo si se compra lo que gasta"), "decimal", tr("En la cooperativa, si no lo tienes de lo tuyo. Cero: no se compra, sale de tu cosecha."),
          minimo=0, maximo=10000, defecto=0),
        c("remedio_ganado", tr("Es un remedio para el ganado"), "si_no",
          tr("Con sí, cada unidad es una dosis para tratar a tu ganado enfermo sin el veterinario (Tu ganado), y no se vende con lo demás."))]},
}
SECCIONES = [("agronomia", tr("El silo de grano: números y frases"), "ajuste_agronomia"),
             ("sanidad_cultivos", tr("El suelo y las plagas de la parcela: números y frases"), "ajuste_sanidad_cultivos"),
             ("huerto", tr("El huerto y los frutales: números y frases"), "ajuste_huerto"),
             ("hortalizas", tr("Hortalizas del huerto"), "hortaliza"),
             ("frutales", tr("Frutales, olivos y viñas de la granja"), "frutal"),
             ("agroindustria", tr("El obrador de la granja: números y frases"), "ajuste_agroindustria"),
             ("recetas_obrador", tr("Recetas del obrador"), "receta_obrador"),
             ("registro_productos", tr("El cuaderno de campo: números y frases"), "ajuste_registro_productos"),
             ("certificacion_campo", tr("La cámara, la inspección y los sellos: números y frases"), "ajuste_certificacion_campo"),
             ("agua_campo", tr("El agua de riego, el tiempo del campo y el seguro de las cosechas: números y frases"), "ajuste_agua_campo"),
             ("despensa_campo", tr("La despensa del campo: números y frases"), "ajuste_despensa_campo"),
             ("cesta_granja", tr("De la granja a la despensa de casa"), "cesta_granja")]
CAMPO_SUELO = c("suelo", tr("Fertilidad que deja o se lleva al cosecharlo"), "entero",
                tr("En negativo agota el suelo (el trigo, el girasol); en positivo lo devuelve (las legumbres, como las habas). Sin valor, el de los números del suelo."),
                minimo=-100, maximo=100)
CAMPO_HELADA = c("helada", tr("Salud que le quita una helada"), "entero", tr("De 0, si aguanta el frío (el trigo, los ajos), a 100, si la helada lo mata."), minimo=0, maximo=100)


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    campos = esquemas.get("cultivo", {}).get("campos")
    for nuevo in (CAMPO_SUELO, CAMPO_HELADA):
        if campos is not None and not any(x["k"] == nuevo["k"] for x in campos):
            campos.append(dict(nuevo))
    pos = next((k for k, x in enumerate(secciones) if x[0] == "cultivos"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
