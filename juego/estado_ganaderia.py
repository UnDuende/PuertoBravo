"""j.ganaderia (ganaderia.py y ganado_aprovecha.py): el ganado de tu granja, el pienso, lo que da, la carne, el estiércol, el
seguro y la ayuda, y lo que se aprovecha de él (pieles, sebo, plumas, compost, heno y biogás). Es el único almacén de lo
que sale del ganado.

Las claves del guardado llevan el prefijo gb_ para no chocar con las de otras mecánicas."""
from .subsistemas import Estado


class EstadoGanaderia(Estado):
    """Lo que se guarda de la ganadería."""
    CAMPOS = (("rebano", "gb_rebano", {}),              # {especie: {"adultos", "crias": [días que faltan], "gestantes": [días], "salud", "hambre", "enfermo"}}
              ("pienso", "gb_pienso", 0.0),             # kilos de pienso en el almacén
              ("productos", "gb_productos", {}),        # {especie: lo que ha dado y no se ha vendido}
              ("carne", "gb_carne", {}),                # {especie: kilos en la cámara}
              ("despojos", "gb_despojos", {}),          # {especie: kilos de despojos sin vender}
              ("calidad", "gb_calidad", {}),            # {especie: {"buena": cantidad, "excelente": cantidad}}
              ("brotes", "gb_brotes", {}),              # {especie: {"id", "dias", "enfermos"}}
              ("vacuna", "gb_vacuna", {}),              # {especie: días de protección que quedan}
              ("retirada", "gb_retirada", {}),          # {especie: día en que acaba su periodo de retirada tras un tratamiento}
              ("cuarentena", "gb_cuarentena", False),   # sin brotes nuevos, pero se da algo menos
              ("estiercol", "gb_estiercol", 0.0),       # kilos de estiércol
              ("ultimo", "gb_ultimo", -1),              # el último día pasado por el ganado
              ("pasto", "gb_pasto", -1),                # el último día que salió a pastar
              ("seguro", "gb_seguro", False),           # el seguro agrario del ganado
              ("seguro_dia", "gb_seguro_dia", -1),      # el día del alta: la cuota se paga cada siete
              ("ayuda", "gb_ayuda", ""),                # la temporada de la última ayuda por cabeza pedida
              ("aviso", "gb_aviso", {}),                # {"pienso": día}: para no repetir el aviso cada día
              ("retirada", "gb_retirada", {}),          # {especie: [último día sin leche, último día sin sacrificar]}: el medicamento del veterinario
              ("subproductos", "gb_subproductos", {}),  # {"piel_vaca": pieles, "sebo": kilos, "plumas": kilos}: lo que queda al sacrificar y despiezar
              ("despiezada", "gb_despiezada", {}),      # {especie: kilos de la cámara ya despiezados en cortes}
              ("compost", "gb_compost", 0.0),           # kilos de compost hecho
              ("pilas", "gb_pilas", []),                # [{"kg": compost que saldrá, "listo": día}]: el estiércol que se está haciendo compost
              ("heno", "gb_heno", ""),                  # la temporada en que se segó el prado por última vez
              ("digestor", "gb_digestor", False),       # el digestor de biogás
              ("stats", "gb_stats", {}))                # lo comprado, vendido, nacido, sacrificado y perdido


class EstadoApicultura(Estado):
    """j.apicultura (apicultura.py): las colmenas de la granja, la miel y la cera."""
    CAMPOS = (("colmenas", "ap_colmenas", 0),           # colmenas montadas
              ("enfermas", "ap_enfermas", False),       # tienen varroa
              ("en_colmena", "ap_en_colmena", 0.0),     # kilos de miel en las colmenas, sin catar
              ("cera_colmena", "ap_cera_colmena", 0.0),  # kilos de cera de los opérculos, sin catar
              ("miel", "ap_miel", 0.0),                 # kilos de miel catada en el almacén
              ("cera", "ap_cera", 0.0),                 # kilos de cera catada en el almacén
              ("poliniza", "ap_poliniza", 0.0),         # las colmenas sanas de la última floración (las enfermas cuentan media)
              ("stats", "ap_stats", {}))


class EstadoRiesgosCampo(Estado):
    """j.riesgos_campo (riesgos_campo.py): el equipo de protección y la vacuna del tétanos."""
    CAMPOS = (("epi", "rcm_epi", 0),                     # faenas con riesgo que le quedan al equipo de protección
              ("tetanos", "rcm_tetanos", -1),            # el último día que protege la vacuna del tétanos
              ("stats", "rcm_stats", {}))
