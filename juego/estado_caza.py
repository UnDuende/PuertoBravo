"""Lo que guardan del protagonista las partes de la caza que van aparte de ocio.py, cada una en su j.<nombre>.

Las claves van sueltas dentro de «jugador», como las de los demás estados: una partida de antes las lee como una partida
nueva (sin encargo, sin rastro, sin trofeos y sin nada en el mercado negro)."""
from .subsistemas import Estado


class EstadoEncargosCaza(Estado):
    """j.encargos_caza (encargos_caza.py): el encargo del coto, su avance, su plazo y la patrulla contra furtivos."""
    CAMPOS = (("contrato", "ec_contrato", ""),        # id del encargo que llevas, vacío si no hay
              ("progreso", "ec_progreso", 0),          # piezas válidas que llevas para el encargo
              ("dia_limite", "ec_limite", -1),         # día en que vence
              ("ultima_ronda", "ec_ronda", -1),        # día de la última patrulla contra furtivos
              ("pillados", "ec_pillados", {}),         # {coto: día} en que sorprendiste a los furtivos de ese coto
              ("stats", "ec_stats", {}))               # {"aceptados", "cumplidos", "fallidos", "rondas", "furtivos": n}


class EstadoRastreoCaza(Estado):
    """j.rastreo_caza (rastreo_caza.py): la pieza localizada para hoy y los rastros de sangre de las piezas heridas."""
    CAMPOS = (("ventaja", "rc_ventaja", {}),          # {"presa": id, "dia": día, "perro": quién te ayudó}
              ("sangre", "rc_sangre", {}),             # {presa: día en que la heriste}
              ("stats", "rc_stats", {}))               # {"intentos", "aciertos", "con_perro": n}


class EstadoCazaMayor(Estado):
    """j.caza_mayor (caza_mayor.py): los animales jefe, las batidas, los trofeos y los guisos para la taberna."""
    CAMPOS = (("jefes", "cm_jefes", {}),              # {jefe: día de su último rececho}
              ("abatidos", "cm_abatidos", {}),         # {jefe: veces que lo has abatido}
              ("batida", "cm_batida", -1),             # día de la última batida
              ("trofeos", "cm_trofeos", []),           # [{"presa", "nombre", "puntos", "montado", "listo", "furtivo"}]
              ("colgados", "cm_colgados", []),         # los trofeos montados que te has quedado: [{"presa", "nombre", "puntos"}]
              ("guisos", "cm_guisos", {}),             # {"dia": día, "n": ollas vendidas a la taberna ese día}
              ("embestidas", "cm_embestidas", 0))      # las veces que te ha embestido una pieza


class EstadoCazaFurtiva(Estado):
    """j.caza_furtiva (caza_furtiva.py): lo que has hecho en el mercado negro de la caza y lo que te ha costado."""
    CAMPOS = (("ventas", "cf_ventas", 0),             # ventas en el mercado negro
              ("ingresos", "cf_ingresos", 0),          # lo que has cobrado allí
              ("gastos", "cf_gastos", 0),              # lo que has pagado: lotes de medicinas y multas
              ("pillado", "cf_pillado", 0),            # las veces que te han pillado
              ("medicinas", "cf_medicinas", -99),      # día del último lote de medicinas
              ("comido", "cf_comido", -1))             # día en que comiste carne sin inspeccionar
