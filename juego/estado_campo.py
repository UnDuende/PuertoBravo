"""Lo que se guarda de los cultivos del jugador: el silo de grano (agronomia.py), el suelo y las plagas de la parcela
(sanidad_cultivos.py), el huerto y los frutales de la granja (huerto.py) y el obrador (agroindustria.py)."""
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
