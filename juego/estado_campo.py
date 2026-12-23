"""Lo que se guarda de los cultivos del jugador: el silo de grano (agronomia.py), el suelo y las plagas de la parcela
(sanidad_cultivos.py), el huerto y los frutales de la granja (huerto.py), el obrador (agroindustria.py), el cuaderno de campo
(registro_productos.py), los sellos (certificacion_campo.py) y el agua y el tiempo del campo (agua_campo.py)."""
from .subsistemas import Estado


class EstadoAgronomia(Estado):
    """j.agronomia: el silo, con los kilos de cada cultivo por calidad, y los pedidos mayoristas del día."""
    CAMPOS = (
        ("silo", "ag_silo", {}),          # {cultivo: {calidad: kilos}}
        ("pedidos", "ag_pedidos", {}),    # {"dia": día, "items": [pedidos]}
        ("stats", "ag_stats", {}),        # guardados, kilos_guardados, pedidos, euros_pedidos, euros_silo
    )


class EstadoSanidadCultivos(Estado):
    """j.sanidad_cultivos: el suelo de la parcela, la rotación, la plaga y los tratamientos."""
    CAMPOS = (
        ("fertilidad", "sc_fertilidad", 60.0),     # de 0 a 100
        ("ultimo_cultivo", "sc_ultimo_cultivo", ""),  # identificador del último cultivo sembrado
        ("repetido", "sc_repetido", 0),            # veces seguidas que se ha sembrado el mismo
        ("plaga", "sc_plaga", 0.0),                # de 0 (sin plaga) a 100
        ("plaga_vista", "sc_plaga_vista", False),  # si ya la has visto (inspeccionando o porque se nota sola)
        ("quimico_dia", "sc_quimico_dia", -99),    # el último día que trataste con químico: el plazo de seguridad
        ("quimico_ciclo", "sc_quimico_ciclo", False),  # este cultivo lleva químico: no llega a calidad excelente
        ("abono_ciclo", "sc_abono_ciclo", 0.0),    # puntos de fertilidad abonados desde la última cosecha
        ("verde_hasta", "sc_verde_hasta", -1),     # el abono verde está creciendo hasta ese día
        ("ultima", "sc_ultima", {}),               # {analisis | inspeccion | ayuda: día}
        ("stats", "sc_stats", {}),                 # plagas, tratamientos, rotaciones, ayudas...
    )


class EstadoHuerto(Estado):
    """j.huerto: los bancales, el invernadero, los frutales, lo cosechado y el jornalero."""
    CAMPOS = (
        ("bancales", "hu_bancales", []),           # [{"cultivo": id o None, "siembra", "agua", "hierba", "salud", "invernadero"}]
        ("extra", "hu_extra", 0),                  # bancales comprados además de los de serie
        ("invernadero", "hu_invernadero", 0),      # bancales cubiertos por el invernadero
        ("goteo", "hu_goteo", False),              # riego por goteo en todos los bancales
        ("frutales", "hu_frutales", {}),           # {especie: {"n", "plantado", "cosechado" (año), "podado" (año)}}
        ("cosecha", "hu_cosecha", {}),             # {producto: kilos} guardados en la granja
        ("jornalero", "hu_jornalero", False),
        ("stats", "hu_stats", {}),
    )


class EstadoAgroindustria(Estado):
    """j.agroindustria: el obrador, lo que está curando o fermentando, lo elaborado y lo vendido hoy en el puesto."""
    CAMPOS = (
        ("obrador", "ai_obrador", 0),              # nivel del obrador: 0, sin montar
        ("crudo", "ai_crudo", {}),                 # {producto: kilos} comprados para elaborar
        ("proceso", "ai_proceso", []),             # [{"receta", "n", "listo" (día)}]: lo que cura o fermenta
        ("producto", "ai_producto", {}),           # {receta: unidades} listas para vender
        ("puesto_dia", "ai_puesto_dia", -1),       # el día de lo vendido en el puesto
        ("puesto_hoy", "ai_puesto_hoy", 0),        # unidades vendidas hoy en el puesto
        ("stats", "ai_stats", {}),
    )


class EstadoRegistroProductos(Estado):
    """j.registro_productos: el cuaderno de campo, con los últimos lotes vendidos."""
    CAMPOS = (
        ("lotes", "rp_lotes", []),                 # [{"codigo", "dia", "origen", "que", "euros", "sellos"}], los últimos
        ("contador", "rp_contador", 0),            # para el código de cada lote
        ("stats", "rp_stats", {}),                 # {origen: euros vendidos}
    )


class EstadoCertificacionCampo(Estado):
    """j.certificacion_campo: la cámara frigorífica de la granja, la inspección sanitaria y los sellos."""
    CAMPOS = (
        ("camara", "cs_camara", False),
        ("inspeccion_hasta", "cs_inspeccion_hasta", -1),   # el último día en que vale la inspección
        ("eco_hasta", "cs_eco_hasta", -1),                 # el último día del sello ecológico
        ("origen_hasta", "cs_origen_hasta", -1),           # el último día del sello de origen
        ("stats", "cs_stats", {}),
    )


class EstadoAguaCampo(Estado):
    """j.agua_campo: el agua de riego de la parcela, la sequía, las protecciones de los frutales y el seguro de las cosechas."""
    CAMPOS = (
        ("dotacion", "ad_dotacion", 0),            # metros cúbicos que quedan esta estación
        ("periodo", "ad_periodo", ""),             # la estación de la dotación: «año-estación»
        ("goteo", "ad_goteo", False),              # riego por goteo en la parcela
        ("antiheladas", "ad_antiheladas", False),  # protección antiheladas de los frutales
        ("malla", "ad_malla", False),              # malla antigranizo de los frutales
        ("sin_lluvia", "ad_sin_lluvia", 0),        # días seguidos sin llover, fuera del verano
        ("sequia", "ad_sequia", False),
        ("sequia_suceso", "ad_sequia_suceso", False),   # la sequía es la de un suceso por fases, y acaba con él (sucesos_fases.py)
        ("seguro", "ad_seguro", False),            # el seguro agrario de las cosechas
        ("seguro_dia", "ad_seguro_dia", -1),       # el día del alta: la cuota se paga cada siete
        ("stats", "ad_stats", {}),
    )
