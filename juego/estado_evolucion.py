"""Lo que guardan del protagonista las mecánicas nuevas de la 1.8.5 que salieron del foro (mensajes 1012 y 1013) y del
estudio de otros juegos accesibles: cada una en su Estado, en j.<nombre> (juego/subsistemas.py)."""
from .subsistemas import Estado


class EstadoJoyas(Estado):
    """j.joyas (joyas_puestas.py): las joyas del joyero que llevas puestas, las que has regalado y quien las lleva."""
    CAMPOS = (("puestas", "jp_puestas", {}),          # {ranura: uid de la pieza del joyero}
              ("regaladas", "jp_regaladas", {}),      # {pid: [pieza]}: lo que le has regalado, que lleva puesto
              ("dia_prestigio", "jp_dia_prestigio", -1),   # el último día en que tu elegancia te dio prestigio
              ("robadas", "jp_robadas", []),          # las que te han quitado de un tirón: [{"pieza", "dia"}], por si aparecen
              ("t_robo", "jp_t_robo", 0.0))           # minutos de juego hasta la próxima vez que se mira el riesgo


class EstadoArsenal(Estado):
    """j.arsenal (arsenal_banda.py): el armero de tu banda y el equipo de cada miembro."""
    CAMPOS = (("armas", "ars_armas", {}),             # {id del arma: cuántas}
              ("municion", "ars_municion", {}),       # {id del arma: balas}
              ("equipo", "ars_equipo", {}),           # {id del miembro: {"pri": id, "sec": id, "balas": n}}
              ("historial", "ars_historial", []))     # los últimos movimientos: [texto]


class EstadoTallerArmas(Estado):
    """j.taller_armas (taller_modelos.py): las existencias por modelo del taller oculto, la cola y las mejoras."""
    CAMPOS = (("stock", "tam_stock", {}),             # {modelo: cuántas hechas}
              ("cola", "tam_cola", []),               # [{"modelo", "n", "hechas", "horas"}]: lo que se fabrica, en orden
              ("mejoras", "tam_mejoras", []),         # los ids de las mejoras compradas
              ("destino", "tam_destino", {}),         # {modelo: "pedido" | "venta" | "banda"}
              ("ventas", "tam_ventas", []),           # el historial: [texto]
              ("clientes", "tam_clientes", {}),       # {banda: pedidos cumplidos}: los fieles repiten
              ("armadas", "tam_armadas", {}))         # {banda: armas que les has vendido}: les da fuerza


class EstadoAscensos(Estado):
    """j.ascensos (ascensos.py): quién espera un ascenso que no cabe, desde cuándo, y lo que le has prometido."""
    CAMPOS = (("esperan", "asc_esperan", {}),         # {id del miembro: día desde el que espera}
              ("grados", "asc_grados", {}),           # {id del miembro: grado dentro de su rango}
              ("promesa", "asc_promesa", {}),         # {id del miembro: día en que le prometiste el siguiente hueco}
              ("aviso", "asc_aviso", -1))             # el último día en que se avisó de quién espera


class EstadoAvisos(Estado):
    """j.avisos (avisos_juego.py): el último parte de la noche y los retos de la semana."""
    CAMPOS = (("parte", "av_parte", []),              # lo que pasó la última medianoche, una cosa por línea
              ("parte_dia", "av_parte_dia", -1),
              ("retos", "av_retos", []),              # [{"id", "n", "euros", "base", "hecho"}]
              ("semana", "av_semana", -1))            # el día en que empezaron los retos de esta semana


class EstadoIntereses(Estado):
    """j.banco_intereses (banco_intereses.py): lo que te dio el banco la última vez, y qué día."""
    CAMPOS = (("ultimo", "bi_ultimo", 0),             # euros
              ("dia", "bi_dia", -1))


class EstadoPlazosFijos(Estado):
    """j.plazos_fijos (plazos_fijos.py): tus plazos fijos del banco."""
    CAMPOS = (("lista", "pf_lista", []),)             # [{"capital", "anos", "pago", "tasa", "inicio", "cobrado", "vencido"}]


class EstadoApagones(Estado):
    """j.apagones (apagones.py): el apagón de hoy, si lo hay."""
    CAMPOS = (("mapa", "apg_mapa", ""),
              ("barrio", "apg_barrio", ""),           # el barrio sin luz, o nada
              ("desde", "apg_desde", 0),              # minuto absoluto de la partida (día × 1440 + minuto)
              ("hasta", "apg_hasta", 0),
              ("dicho", "apg_dicho", 0))              # 0, aún no se ha dicho; 1, se ha dicho que empieza; 2, que vuelve la luz


class EstadoSedes(Estado):
    """j.sedes (sedes_banda.py): las sedes de tu banda en el mapa, el asalto que se prepara y el libro de la caja."""
    CAMPOS = (("lista", "sb_lista", []),              # [{"uid", "tipo", "mapa", "barrio", "resistencia", "mando"}]
              ("xy", "sb_xy", {}),                    # {id del lugar: [x, y]}: dónde quedó cada sede y cada base rival
              ("asalto", "sb_asalto", {}),            # {"uid", "rival", "minuto"}: el asalto que se prepara
              ("libro", "sb_libro", []),              # los últimos movimientos de la caja
              ("droga_caja", "sb_droga_caja", False),  # lo que traen los que venden, a la caja
              ("fiesta", "sb_fiesta", -1),            # el día de la última fiesta
              ("celebrado", "sb_celebrado", {}))      # {id del miembro: día en que celebrasteis su cumpleaños}


class EstadoSeguridad(Estado):
    """j.seguridad (seguridad_privada.py): la seguridad contratada en tus casas y negocios, y las ampliaciones de los almacenes."""
    CAMPOS = (("contratos", "seg_contratos", {}),     # {id del lugar: id del escalón}
              ("ampliado", "seg_ampliado", {}))       # {"almacen" o "sotano": veces ampliado}


class EstadoTalentos(Estado):
    """j.talentos (habilidades_mas.py): los talentos que has elegido."""
    CAMPOS = (("elegidos", "tal_elegidos", []),)


class EstadoMascotasMas(Estado):
    """j.mascotas_mas (mascotas_mas.py): tu perro esperando o vigilando, su salud, tu gato, dónde vive cada uno, los perros que
    guardan tus sitios y el vecino que los cuida."""
    CAMPOS = (("espera", "mm_espera", None),          # [x, y] donde le has dicho que espere, o None
              ("vigila", "mm_vigila", False),         # espera vigilando tu coche
              ("enfermo", "mm_enfermo", False),
              ("vacuna", "mm_vacuna", -1),            # hasta qué día está vacunado
              ("gato", "mm_gato", {}),                # {"nombre", "vinculo", "hambre", "casa", "sexo"}, o vacío; "casa", la vivienda donde vive
              ("perro_casa", "mm_perro_casa", ""),    # la vivienda donde espera tu perro cuando está en casa (vacío en las partidas de antes)
              ("perro_sexo", "mm_perro_sexo", ""),    # "m" si es hembra; vacío o "h", macho
              ("perros", "mm_perros", []),            # los otros perros, que guardan tus sitios (perros_guardia.py)
              ("vecino", "mm_vecino", {}))            # {"nombre", "desde"}: el vecino que cuida de tus animales, o vacío


class EstadoDesgaste(Estado):
    """j.desgaste (desgaste.py): lo limpias que están tus armas y las averías de tus casas y negocios."""
    CAMPOS = (("armas", "dg_armas", {}),              # {id del arma: de 0 a 100}
              ("avisar", "dg_avisar", ""),            # el arma de la que avisar al acabar la pelea
              ("locales", "dg_locales", {}))          # {id del lugar: la avería}


class EstadoMercado(Estado):
    """j.mercado_vivo (mercado_vivo.py): lo que has vendido estos días, que baja su precio."""
    CAMPOS = (("ventas", "mv_ventas", {}),)


class EstadoNegocios(Estado):
    """j.negocios_vida (negocios_vida.py): la plantilla con nombres, la especialidad de cada negocio y quién falta hoy."""
    CAMPOS = (("plantilla", "nv_plantilla", {}),      # {id del negocio: [{"n", "g", "turno", "animo"}]}
              ("especialidad", "nv_especialidad", {}),
              ("faltan", "nv_faltan", {}))


class EstadoMundoAbierto(Estado):
    """j.mundo_abierto (mundo_abierto.py): las localidades que ya se han abierto."""
    CAMPOS = (("abiertas", "ma_abiertas", []),)


class EstadoClientela(Estado):
    """j.clientela (clientela.py, 1.8.6): los clientes y las ventas de hoy, los repartos en camino y los avisos de tu plantilla."""
    CAMPOS = (("hoy", "cl_hoy", {}),                 # {id del negocio: {"c": clientes, "v": ventas, "p": perdidas, "agot": [secciones], "q", "e"}}
              ("parte", "cl_parte", []),             # el parte de ayer, frase a frase
              ("avisos", "cl_avisos", []),           # lo que espera tu respuesta: [{"local", "tipo", "hasta", "texto", ...}]
              ("repartos", "cl_repartos", []),       # [{"local", "llenar": {sección: cuántas}, "llega": minuto, "empresa"}]
              ("averias", "cl_averias", []),         # los negocios con una avería sin arreglar
              ("incendio", "cl_incendio", []),       # los que han tenido un incendio hoy
              ("rival", "cl_rival", {}),             # {id del negocio: hasta qué día le quita clientes un rival}
              ("llamadas_hoy", "cl_llamadas_hoy", 0),
              ("ultima", "cl_ultima", None),         # el último minuto del juego en que se contaron los clientes
              ("t_sonido", "cl_t_sonido", 0.0),      # segundos hasta el siguiente sonido de clientela, si estás dentro
              ("eventos", "cl_eventos", {}),         # {id del negocio: {"id", "dia", "c", "r", "v"}}: el evento preparado (afluencia.py)
              ("eventos_hechos", "cl_eventos_hechos", {}))   # {id del negocio: {"id", "dia"}}: el último, para la espera hasta el siguiente


class EstadoMercadoPrecios(Estado):
    """j.mercado_precios (mercado_precios.py, issue 171): el mercado de casas, negocios, armas y vehículos sin conexión, lo
    que sigues y lo que comparas. Una partida anterior no lo trae y empieza con el mercado de hoy, sin pasar por nada."""
    CAMPOS = (("estado", "mkp_estado", {}),          # el estado del mercado (cotizacion.py): índices, sucesos y versión
              ("vigila", "mkp_vigila", {}),          # {activo: {"u": umbral, "d": "baja" | "sube", "ul": último precio visto}}
              ("comparar", "mkp_comparar", []))      # los activos que comparas, como mucho tres


class EstadoLlamarEncargado(Estado):
    """j.llamar_encargado (llamar_encargado.py, 1.8.7): las veces que has llamado hoy a cada encargado y quién es cada uno."""
    CAMPOS = (("dia", "le_dia", -1),                 # el día al que se refieren las llamadas
              ("llamadas", "le_llamadas", {}),       # {id del negocio: veces que le has llamado ese día}
              ("nombres", "le_nombres", {}))         # {id del negocio: {"n": nombre, "g": "h" | "m"}}: el encargado que contrataste


class EstadoBandaNegocios(Estado):
    """j.banda_negocios (banda_negocios.py, 1.8.6): los turnos de los tuyos en tus negocios y las sisas que esperan."""
    CAMPOS = (("ultima", "bn_ultima", None),         # el último minuto del juego en que se miraron los turnos
              ("pillados", "bn_pillados", []),       # [{"id", "n", "local", "euros", "dia"}]: sisas pilladas que esperan tu decisión
              ("total", "bn_total", 0))              # lo que han dejado los turnos desde siempre


class EstadoBandaViva(Estado):
    """j.banda_viva (banda_viva.py, banda_tareas.py, banda_romance.py y banda_chofer.py, 1.8.6, issue 139): la vida de tu banda."""
    CAMPOS = (("relaciones", "bv_relaciones", {}),   # {"id1-id2": de -100 a 100}: cómo se llevan dos de los tuyos
              ("parejas", "bv_parejas", []),         # [[id1, id2]]: los tuyos que son pareja entre ellos
              ("avisos", "bv_avisos", []),           # lo que espera tu respuesta: [{"tipo", "id", "otro", "texto", "hasta", ...}]
              ("vigilados", "bv_vigilados", {}),     # {banda: hasta qué día la sigue uno de los tuyos}
              ("romance", "bv_romance", {}),         # {id: {"afinidad", "pareja": bool, "desde", "citas", "ultima"}}: tú y alguien de tu banda
              ("llamadas_hoy", "bv_llamadas_hoy", 0),
              ("momento", "bv_momento", -1),         # el último día en que hicisteis algo juntos
              ("opiniones", "bv_opiniones", []),     # lo último que han dicho de tus decisiones: [texto]
              ("chofer", "bv_chofer", {}))           # {"id", "hasta"}: quien conduce por ti hoy


class EstadoBandaEncargos(Estado):
    """j.banda_encargos (banda_encargos.py): los tuyos que están fuera de encargo, su experiencia y el reparto de estos días."""
    CAMPOS = (("fuera", "bec_fuera", []),            # [{"id", "enc", "arg", "sale", "vuelve", "antes", "prob"}]: minutos absolutos del juego
              ("exp", "bec_exp", {}),                # {id del miembro: experiencia en encargos}
              ("historial", "bec_historial", []),    # [{"id", "dia"}]: quién ha salido estos días
              ("desplazados", "bec_desplazados", {}),   # {id del miembro: días seguidos sintiéndose desplazado}
              ("hechos", "bec_hechos", 0))           # los que han salido bien desde siempre


class EstadoProteccionVecinos(Estado):
    """j.proteccion_vecinos (proteccion_vecinos.py): la prensa y la ayuda de los barrios según lo que cobras de protección."""
    CAMPOS = (("prensa", "pvc_prensa", {}),          # {barrio: hasta qué día venden menos sus negocios}
              ("avisado", "pvc_avisado", -1),        # hasta qué minuto absoluto del juego vale el aviso de un operativo
              ("chivatazo", "pvc_chivatazo", {}),    # {banda: hasta qué día vale el chivatazo para robarles}
              ("escondido", "pvc_escondido", -1),    # el último minuto absoluto en que un barrio pudo esconderte
              ("ayudas", "pvc_ayudas", 0))           # las veces que te han ayudado


class EstadoSaludVida(Estado):
    """j.salud_vida (salud.py, 1.8.6, issue 141): las enfermedades, el seguro médico, las muletas y las cicatrices."""
    CAMPOS = (("enferma", "sv_enferma", {}),          # {"id", "hasta", "desde"}: lo que tienes ahora
              ("receta", "sv_receta", ""),            # la enfermedad para la que el médico te ha recetado algo
              ("seguro", "sv_seguro", False), ("seguro_dias", "sv_seguro_dias", 0),
              ("muletas", "sv_muletas", 0),           # hasta qué día vas con muletas
              ("cicatrices", "sv_cicatrices", []),    # dónde tienes cicatrices
              ("alergico", "sv_alergico", None),      # si eres alérgico (se decide la primera vez)
              ("crema", "sv_crema", -1),              # el día en que te diste crema solar
              ("sol", "sv_sol", 0.0),                 # minutos de sol en la arena
              ("copas", "sv_copas", 0), ("copas_dia", "sv_copas_dia", -1), ("resaca", "sv_resaca", False),
              ("pareja_mala", "sv_pareja_mala", 0), ("cuidada", "sv_cuidada", -1))


class EstadoMovilVivo(Estado):
    """j.movil_vivo (movil_vivo.py, 1.8.6, issue 141): las notificaciones, el buzón, las llamadas, el modo, el tono y la batería."""
    CAMPOS = (("notifs", "mv2_notifs", []),           # [{"t", "tipo", "dia", "hora", "leida"}]
              ("buzon", "mv2_buzon", []),             # [{"t", "dia", "hora"}]: los recados del buzón de voz
              ("perdidas", "mv2_perdidas", 0),
              ("llamada", "mv2_llamada", {}),         # {"tipo", "hasta", "recado"}: el número desconocido que está sonando
              ("modo", "mv2_modo", "sonido"), ("tono", "mv2_tono", "movil"),
              ("bateria", "mv2_bateria", 100.0))


class EstadoFiestasMas(Estado):
    """j.fiestas_mas (fiestas_mas.py, 1.8.6, issue 141): lo hecho en cada fiesta y los décimos del sorteo de Navidad."""
    CAMPOS = (("hecho", "fm_hecho", {}),             # {qué: el día en que lo hiciste}
              ("decimos", "fm_decimos", []),         # los números de tus décimos
              ("sorteado", "fm_sorteado", -1))       # el día del último sorteo


class EstadoCarnes(Estado):
    """j.carnes (carnes.py, 1.8.6, issue 141): los carnés y licencias que tienes y el último día que te examinaste de cada uno."""
    CAMPOS = (("tiene", "ca_tiene", []), ("intento", "ca_intento", {}))


class EstadoOficiosJugados(Estado):
    """j.oficios_jugados (oficios_jugados.py, 1.8.6, issue 141): {oficio: {"jornadas", "bien", "categoria", "ultima"}}."""
    CAMPOS = (("oficios", "oj_oficios", {}),)


class EstadoDeportes(Estado):
    """j.deportes (deportes.py, 1.8.6, issue 141): la liga del barrio, lo que llevas de surf, las clases y tu caballo."""
    CAMPOS = (("liga", "dp_liga", {}), ("surf", "dp_surf", 0), ("equitacion", "dp_equitacion", 0), ("caballo", "dp_caballo", {}))


class EstadoMetas(Estado):
    """j.metas (metas.py, 1.8.6, issue 141): tus metas de vida, las cumplidas y los resúmenes de cómo te va."""
    CAMPOS = (("activas", "mt_activas", []), ("cumplidas", "mt_cumplidas", []), ("resumenes", "mt_resumenes", []),
              ("semana", "mt_semana", 0), ("foto_semana", "mt_foto_semana", {}), ("estacion", "mt_estacion", ""),
              ("foto_estacion", "mt_foto_estacion", {}), ("limpio_desde", "mt_limpio_desde", 0))


class EstadoAlquiler(Estado):
    """j.alquiler (alquileres.py, 1.8.6, issue 141): lo que tienes alquilado, desde qué día y, la moto de agua, en qué
    embarcadero está amarrada ("" si no lo está)."""
    CAMPOS = (("que", "al_que", ""), ("nombre", "al_nombre", ""), ("dia", "al_dia", -1), ("en", "al_en", ""))


class EstadoFamiliaProta(Estado):
    """j.familia_prota (familia_prota.py): el cariño con cada uno de tu familia, lo que te piden y la familia que viene de
    quien murió cuando la historia sigue con otra persona (extra: sus hermanos, sus abuelos...)."""
    CAMPOS = (("gente", "fp_gente", {}), ("favor", "fp_favor", {}), ("preocupada", "fp_preocupada", -99), ("extra", "fp_extra", []))


class EstadoReglasMundo(Estado):
    """j.reglas_mundo (reglas.py, 1.8.6, issues 146 a 148): cuántas veces y cuándo se cumplió cada regla, sus marcas y lo que espera."""
    CAMPOS = (("veces", "rg_veces", {}), ("ultima", "rg_ultima", {}), ("marcas", "rg_marcas", {}), ("cola", "rg_cola", []))


class EstadoRoboCasas(Estado):
    """j.robo_casas (robo_casas.py, 1.8.6, issue 143): la casa que tienes vista, lo que sabes de ella y cómo va el robo."""
    CAMPOS = (("casa", "rc_casa", {}),)


class EstadoAdultosCiudad(Estado):
    """j.adultos_ciudad (adultos_ciudad.py, 1.8.6, issue 141): las noches para adultos de tus locales, la resaca y las despedidas."""
    CAMPOS = (("noches", "ac_noches", []), ("resaca", "ac_resaca", -1), ("despedidas", "ac_despedidas", 0))


class EstadoHistoriaMas(Estado):
    """j.historia_mas (historia_mas.py, 1.8.6, issues 145, 147 y 141): tu origen, tus relaciones, el caso y la historia en curso."""
    CAMPOS = (("origen", "hm_origen", ""),
              ("ajustes", "hm_ajustes", {}),         # {persona: {eje: lo que se ha movido}}
              ("heredero", "hm_heredero", ""), ("antes", "hm_antes", []),     # los que fuiste antes de pasar el testigo
              ("caso", "hm_caso", {}), ("casos", "hm_casos", 0),
              ("cadena", "hm_cadena", {}), ("cadenas", "hm_cadenas", 0))


class EstadoSonidoMas(Estado):
    """j.sonido_mas (sonido_mas.py, 1.8.6, issue 144): lo que has oído, tu grabadora y tu oído."""
    CAMPOS = (("oidos", "sm_oidos", []),             # los sonidos del juego que ya has oído
              ("grabadora", "sm_grabadora", False),
              ("archivo", "sm_archivo", []),         # tus paisajes sonoros
              ("vendidas", "sm_vendidas", []),
              ("oido", "sm_oido", 0.0))              # lo gastado del oído


class EstadoMundoVida(Estado):
    """j.mundo_vida (mundo_vida.py, 1.8.6, issues 144, 141 y 147): viajes, la granja, la sociedad y la catástrofe en curso."""
    CAMPOS = (("viajes", "mv2_viajes", 0), ("granja", "mv2_granja", False), ("faena", "mv2_faena", -1),
              ("manifestacion", "mv2_manifestacion", ""), ("huelga", "mv2_huelga", False), ("sindicato", "mv2_sindicato", False),
              ("sangre", "mv2_sangre", -999),
              ("catastrofe", "mv2_catastrofe", {}))  # {"cat", "fase": aviso | golpe | rescate | reconstruccion, "dia", "ayudado", "obra"}


class EstadoVidaMas(Estado):
    """j.vida_mas (vida_mas.py, 1.8.6, issues 144, 141 y 147): el sueño, el crédito, los seguros, el directo, las crónicas y las aficiones."""
    CAMPOS = (("sueno", "vm_sueno", 1.0),            # cómo dormiste la última vez, de 0 a 1
              ("deuda", "vm_deuda", 0), ("cuota", "vm_cuota", 0), ("impagadas", "vm_impagadas", 0), ("moroso", "vm_moroso", False),
              ("seguros", "vm_seguros", []),         # "coche", "vida", "hogar"
              ("directo", "vm_directo", False), ("seguidores", "vm_seguidores", 0), ("hoy_seguidores", "vm_hoy_seg", 0), ("hoy_donado", "vm_hoy_don", 0),
              ("cronica", "vm_cronica", ""), ("diagnosticada", "vm_diagnosticada", False), ("medicada", "vm_medicada", -1),
              # la crónica y sus causas (enfermedades_cronicas.py): su id ("" o "azar" si la encontró un chequeo al azar), por qué
              # empezó y qué día; las noches de pasarte con el alcohol y las heridas graves, que se van olvidando
              ("cronica_id", "vm_cronica_id", ""), ("cronica_causa", "vm_cronica_causa", ""), ("cronica_dia", "vm_cronica_dia", -1),
              ("excesos", "vm_excesos", 0.0), ("heridas", "vm_heridas", 0.0),
              ("aficiones", "vm_aficiones", {}))     # {afición: nivel}


class EstadoCiudadMas(Estado):
    """j.ciudad_mas (ciudad_mas.py, 1.8.6, issues 144 y 141): el día, el barrio de moda, el aire y tus compras por internet."""
    CAMPOS = (("hoy", "cm_hoy", ""),                 # "crucero" | "feria" | ""
              ("moda", "cm_moda", ""), ("decae", "cm_decae", ""),
              ("aire", "cm_aire", 20.0),             # de 0, limpio, a 100
              ("pedidos", "cm_pedidos", []),         # [{"id", "nombre", "precio", "llega"}]
              ("robados", "cm_robados", []))         # los paquetes que se llevaron del portal


class EstadoPescaMas(Estado):
    """j.pesca_mas (pesca_mas.py, 1.8.6, issue 144): el vivero de peces."""
    CAMPOS = (("vivero", "pm_vivero", False),)


class EstadoNegociosVivos(Estado):
    """j.negocios_vivos (negocios_vivos.py, 1.8.6, issues 144 y 141): la nota, la limpieza y lo que pasa en cada negocio tuyo."""
    CAMPOS = (("nota", "nv_nota", {}),               # {id del negocio: estrellas de 1 a 5}
              ("limpieza", "nv_limpieza", {}),       # {id: de 0 a 100}
              ("resena", "nv_resena", {}),           # {id: la última reseña}
              ("malos", "nv_malos", {}),             # {id: días seguidos vendiendo poco}
              ("espiado", "nv_espiado", {}),         # {id: hasta qué día dura la ventaja}
              ("premios", "nv_premios", 0))


class EstadoHeridas(Estado):
    """j.heridas (heridas.py, 1.8.6, issue 143): dónde te han dado, si sangras, el shock y la pólvora en la ropa."""
    CAMPOS = (("zonas", "her_zonas", {}),            # {"brazo" | "pierna": minuto en que te dieron}
              ("sangra", "her_sangra", 0.0),         # segundos de hemorragia que quedan
              ("shock", "her_shock", False),
              ("polvora", "her_polvora", 0),         # minuto hasta el que la ropa huele a pólvora
              ("alto", "her_alto", 0.0))             # hasta cuándo no te vuelven a dar el alto por un arma larga


class EstadoBajosFondos(Estado):
    """j.bajos_fondos (bajos_fondos.py, issue 143): la cara nueva, la oferta de cumplir condena por otro, el recurso, el infiltrado y
    la última vez que moviste mercancía en el sótano."""
    CAMPOS = (("cara", "bf_cara", -999),             # el día de la última cara nueva
              ("sotano", "bf_sotano", -99999),       # el minuto del juego (día por 1440 más la hora) en que bajaste al sótano
              ("oferta", "bf_oferta", {}),           # {"dias", "euros", "quien", "hasta"}: quien paga por que cumplas su condena
              ("recurso", "bf_recurso", {}),         # {"dia"}: cuándo llega la respuesta del recurso
              ("infiltrado", "bf_infiltrado", {}))   # {"id", "desde"}: quién de tu banda trabaja para la policía


class EstadoTratosHampa(Estado):
    """j.tratos_hampa (tratos_hampa.py): tu infiltrado en la comisaría, el abogado de la banda, lo tuyo con el dueño del casino y
    el último golpe contra la policía."""
    CAMPOS = (("topo", "th_topo", {}),              # {"n", "g", "desde", "usos", "sospecha", "turno", "investiga"}: quien te avisa desde dentro
              ("topo_fin", "th_topo_fin", -999),     # el día en que perdiste al último, para la espera hasta el siguiente
              ("abogado", "th_abogado", {}),         # {"n", "g", "contratado", "usos", "debe", "hasta"}
              ("casino", "th_casino", {}),           # {"n", "g", "favores", "favor_dia", "favor", "deuda", "deuda_hasta", "veto"}
              ("golpe", "th_golpe", -999))           # el día del último asalto al almacén de pruebas


class EstadoNegociosMas(Estado):
    """j.negocios_mas (negocios_mas.py, tragaperras.py y tragaperras_historia.py): lo de cada negocio nuevo tuyo, los botes de
    las máquinas y por dónde vas en cada tragaperras con historia."""
    CAMPOS = (("negocios", "nm_negocios", {}),       # {id del negocio: {"flota": n, "programa": id, "produce": bool}}
              ("botes", "nm_botes", {}),             # {id de la máquina: euros del bote}
              ("historias", "nm_historias", {}))     # {id de una tragaperras con historia: {"cap", "avance", "ultimo"}}
