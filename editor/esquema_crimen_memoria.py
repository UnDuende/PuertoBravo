"""Esquema del editor para el crimen con memoria (1.8.3; data/datos/crimen_memoria.json; juego/crimen_memoria.py y sus
módulos): los testigos que corren a denunciar, los rivales que te recuerdan (sus apodos y sus clases), las pruebas del
crimen y los sucesos, los rumores de la calle, las conspiraciones de las bandas, la semana de los receptadores (y sus
patrones), la vigilancia de fondo y los grupos de la ciudad. Añade además a la ficha de los lugares si tienen cámara."""
from juego.i18n import tr
from juego import testigos, rivales, pruebas_crimen, rumores, conspiraciones, mercado_semana, vigilancia, grupos_ciudad


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_P = tr("De 0 a 100, por ciento.")
_S = tr("Segundos de juego, de los de verdad.")
_M = tr("En metros.")
_MIN = tr("Minutos del reloj del juego.")

# clave: (etiqueta, grupo, ayuda, mínimo, máximo)
_G = tr("La carrera")
_G2 = tr("Quién no corre")
_G3 = tr("Asustarlo, pagarle o dejarlo ir")
_NUM_TESTIGOS = {
    "radio": (tr("Metros a los que un civil ve el delito"), _G, tr("Como hasta ahora: 35."), 1, 200),
    "segundos": (tr("Segundos que tienes para alcanzarlo"), _G, _S, 3, 300),
    "velocidad": (tr("Velocidad a la que corre"), _G, tr("Metros por segundo. Tú corres a unos 6."), 0.5, 15),
    "alcance": (tr("Metros a los que lo alcanzas"), _G, _M, 0.5, 10),
    "parado_segundos": (tr("Segundos que espera parado a que decidas"), _G, _S, 1, 120),
    "patrulla_metros": (tr("Metros de la patrulla a los que te denuncia"), _G, _M, 0, 60),
    "patrulla_busca": (tr("Metros a los que va hacia una patrulla"), _G, tr("Si no hay ninguna más cerca, se aleja de ti."), 0, 1000),
    "no_corre_base": (tr("Probabilidad de que no corra"), _G2, _P, 0, 100),
    "no_corre_fama": (tr("Lo que suma tu fama en la calle"), _G2, tr("Con toda la fama, por ciento."), 0, 100),
    "no_corre_barrio": (tr("Lo que suma que el barrio sea tuyo"), _G2, _P, 0, 100),
    "no_corre_grupo": (tr("Lo que suman los grupos de la ciudad que te aprecian"), _G2, tr("Resta si te dan la espalda."), 0, 100),
    "no_corre_max": (tr("Como mucho, por ciento"), _G2, _P, 0, 100),
    "no_corre_aviso": (tr("Segundos entre un aviso de que no corre y el siguiente"), _G2, _S, 0, 3600),
    "asustar_base": (tr("Probabilidad de asustarlo"), _G3, _P, 0, 100),
    "asustar_fama": (tr("Lo que suma tu fama"), _G3, tr("Con toda la fama."), 0, 100),
    "asustar_arma": (tr("Lo que suma llevar un arma en la mano"), _G3, _P, 0, 100),
    "asustar_puntos": (tr("Búsqueda que suma si sale mal"), _G3, tr("Las amenazas que contará."), 0, 20),
    "pagar_base": (tr("Lo que pide, como poco"), _G3, tr("En euros."), 0, 100000),
    "pagar_punto": (tr("Euros de más por cada punto de búsqueda"), _G3, "", 0, 100000),
    "pagar_ok": (tr("Probabilidad de que acepte el dinero"), _G3, _P, 0, 100),
    "dejar_calla": (tr("Probabilidad de que se calle si le dejas ir"), _G3, _P, 0, 100),
    "joven": (tr("Por debajo de esta edad, se dice que es joven"), _G, tr("Años."), 1, 120),
    "mayor": (tr("Desde esta edad, se dice que es mayor"), _G, tr("Años."), 1, 120),
}
_FRASES_TESTIGOS = {
    "quien_h": (tr("Cómo se dice un hombre"), tr("Uno por línea, con su artículo en minúscula.")), "quien_m": (tr("Cómo se dice una mujer"), ""),
    "quien_joven_h": (tr("Un hombre joven"), ""), "quien_joven_m": (tr("Una mujer joven"), ""), "quien_mayor_h": (tr("Un hombre mayor"), ""), "quien_mayor_m": (tr("Una mujer mayor"), ""),
    "frases_sale": (tr("Sale corriendo"), "{Quien}, {quien}, {calle}, {o}, {el}"), "frases_no_corre": (tr("No corre"), "{Quien}, {o}, {el}"),
    "frases_alcanzado": (tr("Lo alcanzas"), "{quien}, {o}"), "frases_sigue": (tr("Vuelve a correr"), "{Quien}"),
    "frases_asusta_ok": (tr("Se asusta"), "{Quien}"), "frases_asusta_no": (tr("No se asusta"), "{Quien}"), "frases_paga_ok": (tr("Acepta el dinero"), "{Quien}"),
    "frases_paga_no": (tr("No acepta el dinero"), "{Quien}"), "frases_deja_calla": (tr("Le dejas ir y se calla"), "{Quien}"),
    "frases_deja_denuncia": (tr("Le dejas ir y va a la policía"), "{quien}, {o}"), "frases_denuncia": (tr("Te denuncia"), "{Quien}"), "frases_lejos": (tr("Se pierde de vista"), "{Quien}, {quien}"),
}

_GR = tr("Cuántos")
_GV = tr("Cuándo vuelven")
_GD = tr("Al volver")
_NUM_RIVALES = {
    "pocos_prob": (tr("Con pocos: probabilidad de que el que escapa sea rival"), _GR, _P, 0, 100),
    "normal_prob": (tr("Con normal: probabilidad"), _GR, _P, 0, 100), "muchos_prob": (tr("Con muchos: probabilidad"), _GR, _P, 0, 100),
    "pocos_max": (tr("Con pocos: rivales a la vez, como mucho"), _GR, "", 1, 50), "normal_max": (tr("Con normal: como mucho"), _GR, "", 1, 50),
    "muchos_max": (tr("Con muchos: como mucho"), _GR, "", 1, 50),
    "vuelve_min": (tr("Días hasta que vuelve, como poco"), _GV, "", 0, 365), "vuelve_max": (tr("Días hasta que vuelve, como mucho"), _GV, "", 0, 365),
    "noche_prob": (tr("De noche, probabilidad cada minuto de que te encuentre"), _GV, _P, 0, 100),
    "noche_desde": (tr("Hora desde la que es de noche"), _GV, "", 0, 23), "noche_hasta": (tr("Hora hasta la que es de noche"), _GV, "", 0, 23),
    "mision_prob": (tr("Probabilidad de que esté en una misión o un tiroteo"), _GV, _P, 0, 100),
    "carcel_prob": (tr("Probabilidad de encontrarlo en el patio de la cárcel"), _GV, _P, 0, 100),
    "lejos_metros": (tr("Metros a los que cuenta que ha escapado"), _GD, _M, 10, 1000),
    "salud_extra": (tr("Salud de más al volver"), _GD, "", 0, 1000), "fama_salud": (tr("Salud de más por cada vez que se te escapa"), _GD, "", 0, 1000),
    "acompanantes_max": (tr("Gente que trae, como mucho, por la calle"), _GD, "", 0, 10),
    "carcel_dano": (tr("Salud que te quita en el patio"), _GD, "", 0, 100), "carcel_animo": (tr("Ánimo que te quita en el patio"), _GD, "", 0, 100),
    "vence_fama": (tr("Fama en la calle que ganas al vencerlo"), _GD, "", 0, 100), "gana_animo": (tr("Ánimo que pierdes si se te escapa"), _GD, "", 0, 100),
}
_FRASES_RIVALES = {
    "armas_corte": (tr("Armas que dejan el apodo de un arma blanca"), tr("Identificadores de armas, uno por línea; las demás de cuerpo a cuerpo cuentan como paliza.")),
    "frases_nace": (tr("Se convierte en tu rival"), "{n}, {apodo}, {o}"), "frases_aparece": (tr("Aparece"), "{n}, {apodo}"), "frases_vence": (tr("Le vences"), "{n}, {apodo}"),
    "frases_gana": (tr("Se te vuelve a escapar"), "{n}, {apodo}, {el}"), "frases_fama": (tr("Lo que añade a su frase si ya se te ha escapado"), "{veces}"),
    "frases_carcel": (tr("En el patio de la cárcel"), "{n}, {apodo}"),
}

_GH = tr("La policía las encuentra")
_GL = tr("Limpiar")
_GJ = tr("En el juicio")
_NUM_PRUEBAS = {
    "hallar_min": (tr("Minutos hasta que la policía las encuentra, como poco"), _GH, _MIN, 0, 10000),
    "hallar_max": (tr("Minutos hasta que las encuentra, como mucho"), _GH, _MIN, 1, 10000),
    "caduca_dias": (tr("Días que duran"), _GH, tr("Pasados, se archivan."), 1, 365),
    "casquillos_segundos": (tr("Segundos desde el último disparo en que cuentan los casquillos"), _GH, _S, 1, 3600),
    "casquillos_metros": (tr("Metros desde el disparo en que cuentan"), _GH, _M, 1, 500),
    "camara_metros": (tr("Metros a los que te graba una cámara"), _GH, _M, 1, 200),
    "coche_segundos": (tr("Segundos desde que bajas del coche en que cuenta como el de la huida"), _GH, _S, 0, 3600),
    "guantes_desgaste": (tr("Probabilidad de que se rompan los guantes"), _GL, _P, 0, 100),
    "soborno_camara": (tr("Soborno para borrar la grabación"), _GL, tr("En euros."), 0, 100000),
    "soborno_ok": (tr("Probabilidad de que acepte"), _GL, _P, 0, 100), "soborno_puntos": (tr("Búsqueda si se niega"), _GL, "", 0, 20),
    "soborno_metros": (tr("Metros del local para sobornar"), _GL, _M, 1, 500),
    "quemar_segundos": (tr("Segundos que arde el coche antes de explotar"), _GL, _S, 1, 120), "quemar_metros": (tr("Metros del coche para quemarlo"), _GL, _M, 1, 30),
    "peso_absolucion": (tr("Lo que resta cada prueba a la absolución"), _GJ, tr("Por ciento. Se suma a lo que ya resta cada prueba de la causa."), 0, 100),
    "sin_nada_absolucion": (tr("Lo que suma a la absolución no tener pruebas ni testigos"), _GJ, _P, 0, 100),
    "sin_nada_pena": (tr("Pena sin pruebas ni testigos"), _GJ, tr("Por ciento de la que pedían."), 1, 100),
    "vigilancia_hallada": (tr("Vigilancia de fondo por prueba, sin juicio"), _GH, tr("Cuando el juicio y la cárcel están apagados."), 0, 100),
    "maximo": (tr("Pruebas que se recuerdan, como mucho"), _GH, "", 1, 200),
}
_FRASES_PRUEBAS = {
    "tipos_camara": (tr("Tipos de lugar con cámara"), tr("Uno por línea. Un lugar puede decir aparte si la tiene o no.")),
    "nombre_huellas": (tr("Cómo se dicen las huellas"), "{donde}"), "nombre_casquillos": (tr("Cómo se dicen los casquillos"), "{donde}"),
    "nombre_camara": (tr("Cómo se dice la grabación"), "{donde}"), "nombre_coche": (tr("Cómo se dice el coche"), "{vehiculo}"),
    "frases_dejas": (tr("Las pruebas que quedan"), "{lista}"), "frases_guantes": (tr("Con guantes"), ""), "frases_guantes_rotos": (tr("Se rompen los guantes"), ""),
    "radio_huellas": (tr("La radio: huellas"), "{donde}"), "radio_casquillos": (tr("La radio: casquillos"), "{donde}"), "radio_camara": (tr("La radio: la grabación"), "{donde}"),
    "radio_coche": (tr("La radio: el coche"), "{vehiculo}"), "causa_huellas": (tr("En la causa: huellas"), "{donde}, {dia}"),
    "causa_casquillos": (tr("En la causa: casquillos"), "{donde}"), "causa_camara": (tr("En la causa: la grabación"), "{donde}"), "causa_coche": (tr("En la causa: el coche"), "{vehiculo}"),
    "frases_recoges": (tr("Recoges los casquillos"), "{donde}"), "frases_quemar": (tr("Quemas el coche"), "{vehiculo}"),
    "frases_soborno_ok": (tr("El dueño borra la grabación"), "{donde}"), "frases_soborno_no": (tr("El dueño no se deja sobornar"), "{donde}"),
}

_GN = tr("Cuántos y cuánto duran")
_GC = tr("Cómo se cuentan")
_GO = tr("Oírlos")
_GVE = tr("Vender y desmentir")
_GF = tr("La familia de la víctima")
_NUM_RUMORES = {
    "pocos_prob": (tr("Con pocos: probabilidad de que se hable de un suceso"), _GN, _P, 0, 100), "normal_prob": (tr("Con normal: probabilidad"), _GN, _P, 0, 100),
    "muchos_prob": (tr("Con muchos: probabilidad"), _GN, _P, 0, 100), "maximo": (tr("Rumores a la vez, como mucho"), _GN, "", 1, 100),
    "olvido_dia": (tr("Lo que se olvida cada medianoche"), _GN, tr("Un rumor empieza en 100."), 0, 100),
    "olvido_muchos": (tr("Con muchos, multiplica el olvido"), _GN, tr("Por debajo de 1, se olvida más despacio."), 0.05, 10),
    "olvido_pocos": (tr("Con pocos, multiplica el olvido"), _GN, "", 0.05, 10),
    "charla_prob": (tr("Probabilidad de que la charla al pasar sea un rumor"), _GO, _P, 0, 100),
    "conocido_prob": (tr("Lo que suma cada conocido"), _GO, tr("Cuanta más gente conoces, más te enteras."), 0, 100),
    "conocido_max": (tr("Lo que suman los conocidos, como mucho"), _GO, _P, 0, 100),
    "exagera_pct": (tr("Barrios que exageran"), _GC, tr("Por ciento, si los datos no dicen cuáles."), 0, 100),
    "suaviza_pct": (tr("Barrios que suavizan"), _GC, tr("Por ciento; los demás lo cuentan tal cual."), 0, 100),
    "exagera_min": (tr("Al exagerar, multiplica la cifra, como poco"), _GC, "", 1, 100), "exagera_max": (tr("Al exagerar, como mucho"), _GC, "", 1, 100),
    "fama_nombre": (tr("Fama desde la que dicen tu nombre"), _GC, tr("Antes, «un tipo de fuera»."), 0, 1000),
    "chismes_dia": (tr("Chismes de bandas cada día"), _GVE, "", 0, 20), "venta_rep": (tr("Relación que ganas con la banda que lo compra"), _GVE, "", 0, 100),
    "venta_euros": (tr("Lo que te pagan por un chisme"), _GVE, tr("En euros."), 0, 100000),
    "venta_pillado": (tr("Probabilidad de que se entere la banda del chisme"), _GVE, _P, 0, 100),
    "venta_pillado_rep": (tr("Relación que pierdes con ella"), _GVE, "", 0, 100),
    "desmentir_base": (tr("Probabilidad de desmentir un rumor"), _GVE, _P, 0, 100),
    "desmentir_prestigio": (tr("Lo que suma tu prestigio entre los vecinos"), _GVE, tr("Con todo el prestigio."), 0, 100),
    "desmentir_quita": (tr("Lo que quita al rumor desmentirlo"), _GVE, _P, 0, 100), "desmentir_coste": (tr("Lo que cuesta desmentirlo"), _GVE, tr("En euros."), 0, 100000),
    "familia_pocos": (tr("Con pocos: probabilidad de que la familia te busque"), _GF, tr("Por ciento, si muere."), 0, 100),
    "familia_normal": (tr("Con normal: probabilidad"), _GF, _P, 0, 100), "familia_muchos": (tr("Con muchos: probabilidad"), _GF, _P, 0, 100),
    "familia_herido": (tr("Si solo le heriste, por ciento de esa probabilidad"), _GF, _P, 0, 100),
    "familia_dias_min": (tr("Días hasta que aparece, como poco"), _GF, "", 0, 365), "familia_dias_max": (tr("Días, como mucho"), _GF, "", 0, 365),
    "familia_venganza": (tr("Probabilidad de que venga a vengarse"), _GF, tr("Si no, no te atiende en su trabajo."), 0, 100),
    "familia_dura": (tr("Días que te busca"), _GF, "", 1, 365), "familia_prob_minuto": (tr("Probabilidad cada minuto de que te encuentre"), _GF, _P, 0, 100),
}
_FRASES_RUMORES = {
    "barrios_exageran": (tr("Barrios que siempre exageran"), tr("Identificadores de barrio, uno por línea. Vacío, lo decide cada partida.")),
    "barrios_suavizan": (tr("Barrios que siempre suavizan"), tr("Identificadores de barrio, uno por línea.")),
    "barrios_fieles": (tr("Barrios que lo cuentan tal cual"), tr("Identificadores de barrio, uno por línea.")),
    "tu_h": (tr("Cómo llaman a un protagonista sin fama"), ""), "tu_m": (tr("Cómo llaman a una protagonista sin fama"), ""),
    "parentescos": (tr("Parentescos"), tr("Uno por línea: h=parentesco o m=parentesco, según sea hombre o mujer.")),
    "chismes": (tr("Chismes de las bandas"), "{banda}, {otra}, {barrio}"), "frases_paso": (tr("Al pasar"), "{rumor}"), "frases_peluquero": (tr("En la peluquería"), "{rumor}"),
    "frases_taxista": (tr("En el taxi"), "{rumor}"), "frases_venta_ok": (tr("Vendes un chisme"), "{banda}, {chisme}, {euros}"),
    "frases_venta_pillado": (tr("Se entera la otra banda"), "{banda}, {otra}"), "frases_desmentir_ok": (tr("Lo desmientes"), "{donde}"),
    "frases_desmentir_no": (tr("No te creen"), ""), "frases_venganza": (tr("Lo que grita el familiar"), "{parentesco}, {victima}, {donde}"),
    "frases_venganza_aviso": (tr("Aviso de que viene"), "{quien}"), "frases_rechazo": (tr("No te atiende"), "{quien}, {parentesco}, {victima}"),
    "frases_rumor_familia": (tr("Se dice que te busca"), "{quien}, {parentesco}, {victima}"),
}

_GCU = tr("Cuándo conspiran")
_GPI = tr("Las pistas")
_GQ = tr("Lo que puedes hacer")
_GSU = tr("La guerra de sucesión")
_NUM_CONSPIRA = {
    "pocas_prob": (tr("Con pocas: probabilidad cada día"), _GCU, _P, 0, 100), "normal_prob": (tr("Con normal: probabilidad cada día"), _GCU, _P, 0, 100),
    "muchas_prob": (tr("Con muchas: probabilidad cada día"), _GCU, _P, 0, 100),
    "prepara_min": (tr("Días que lo preparan, como poco"), _GCU, "", 1, 60), "prepara_max": (tr("Días, como mucho"), _GCU, "", 1, 60),
    "descanso_dias": (tr("Días de descanso entre una y otra"), _GCU, "", 0, 365), "respeto_rep": (tr("Relación desde la que una banda no conspira"), _GCU, tr("De -100 a 100."), -100, 100),
    "pista_base": (tr("Probabilidad de pista cada día"), _GPI, _P, 0, 100), "pista_informante": (tr("Lo que suma cada nivel de informantes"), _GPI, _P, 0, 100),
    "pista_lealtad": (tr("Lo que suma la lealtad del barrio"), _GPI, tr("Con toda la lealtad."), 0, 100),
    "soborno_euros": (tr("Soborno"), _GQ, tr("En euros."), 0, 100000), "soborno_ok": (tr("Probabilidad de que acepte"), _GQ, _P, 0, 100),
    "soborno_rep": (tr("Relación que ganas al sobornar"), _GQ, "", 0, 100), "trampa_euros": (tr("Lo que cuesta la trampa"), _GQ, tr("En euros."), 0, 100000),
    "trampa_fama": (tr("Fama que ganas si cae en la trampa"), _GQ, "", 0, 100), "adelantar_enemigos": (tr("Enemigos en su escondite"), _GQ, "", 2, 20),
    "adelantar_paga": (tr("Lo que sacas del escondite"), _GQ, tr("En euros."), 0, 100000),
    "jefe_pct": (tr("Probabilidad de que esté el jefe en el escondite"), _GSU, _P, 0, 100),
    "jefe_golpe_pct": (tr("Probabilidad de que caiga el jefe en el golpe de la reconquista"), _GSU, _P, 0, 100),
    "negocio_pierde_pct": (tr("Lo que pierde un negocio en el golpe"), _GQ, tr("Por ciento de lo que da en un día."), 0, 1000),
    "rep_golpe": (tr("Relación que pierde la banda al fallar o al golpearla"), _GQ, "", 0, 100),
    "sucesion_min": (tr("Días de guerra de sucesión, como poco"), _GSU, "", 1, 60), "sucesion_max": (tr("Días, como mucho"), _GSU, "", 1, 60),
    "sucesion_precio": (tr("Lo que pagan los receptadores de allí"), _GSU, tr("Por ciento de lo normal."), 1, 200),
    "sucesion_tiros_cada": (tr("Segundos entre tiroteos lejanos"), _GSU, _S, 5, 3600), "sucesion_tiros_prob": (tr("Probabilidad de oírlos"), _GSU, _P, 0, 100),
}
_FRASES_CONSPIRA = {
    "frases_pista_1": (tr("Primera pista"), "{banda}, {objetivo}, {cuando}"), "frases_pista_2": (tr("Segunda pista"), "{banda}, {objetivo}, {cuando}"),
    "frases_pista_3": (tr("Tercera pista"), "{banda}, {objetivo}, {cuando}"), "frases_soborno_ok": (tr("Acepta el soborno"), "{banda}, {objetivo}"),
    "frases_soborno_no": (tr("No acepta"), "{banda}, {objetivo}"), "frases_trampa": (tr("Pones la trampa"), "{objetivo}"),
    "frases_trampa_funciona": (tr("Caen en la trampa"), "{banda}, {objetivo}"), "frases_golpe_negocio": (tr("Golpe a un negocio"), "{banda}, {objetivo}, {euros}"),
    "frases_golpe_barrio": (tr("Golpe a un barrio"), "{banda}, {objetivo}"), "frases_golpe_local": (tr("Golpe a un local tomado"), "{banda}, {objetivo}"),
    "frases_adelanta_ok": (tr("Te adelantas"), "{banda}, {objetivo}"), "frases_jefe": (tr("Cae el jefe"), "{banda}"),
    "frases_sucesion_empieza": (tr("Empieza la guerra de sucesión"), "{banda}, {a}, {b}, {c}, {barrio}"), "frases_sucesion_tiros": (tr("Tiros lejanos"), "{banda}"),
    "frases_sucesion_fin": (tr("Acaba la guerra de sucesión"), "{banda}, {ganador}"),
}

_NUM_SEMANA = {"pista_prob": (tr("Probabilidad de que un rumor sea de un receptador"), tr("Los rumores"), _P, 0, 100)}
_FRASES_SEMANA = {"frases_pista": (tr("El rumor"), "{receptor}, {bajo}, {alto}"), "frases_menu": (tr("En el móvil"), "{bajo}, {alto}")}

_GSUB = tr("Sube y baja")
_GEF = tr("Lo que pasa")
_NUM_VIGILANCIA = {
    "suave": (tr("Con suave, multiplica lo que sube"), _GSUB, "", 0.05, 10), "fuerte": (tr("Con fuerte, multiplica lo que sube"), _GSUB, "", 0.05, 10),
    "sin_testigos": (tr("Lo que sube por cada punto de un delito que nadie ve"), _GSUB, "", 0, 100),
    "mercancia": (tr("Lo que sube por cada unidad de mercancía"), _GSUB, "", 0, 100),
    "baja_dia": (tr("Lo que baja cada medianoche"), _GSUB, "", 0, 100), "baja_quieto": (tr("Lo que baja si ayer y hoy no hiciste nada"), _GSUB, "", 0, 100),
    "soborno_euros": (tr("Soborno"), _GSUB, tr("En euros."), 0, 100000), "soborno_baja": (tr("Lo que baja con el soborno"), _GSUB, "", 0, 100),
    "soborno_ok": (tr("Probabilidad de que salga bien"), _GSUB, _P, 0, 100),
    "umbral_mostrar": (tr("Desde cuánto se dice en la V"), _GEF, tr("De 0 a 100."), 0, 100), "umbral_patrullas": (tr("Desde cuánto se oyen sirenas"), _GEF, "", 0, 100),
    "umbral_camuflado": (tr("Desde cuánto aparece el coche camuflado"), _GEF, "", 0, 100),
    "sirena_cada_min": (tr("Segundos entre sirenas, como poco"), _GEF, _S, 5, 3600), "sirena_cada_max": (tr("Segundos entre sirenas, como mucho"), _GEF, _S, 5, 3600),
    "camuflado_cada": (tr("Segundos entre una oportunidad de coche camuflado y otra"), _GEF, _S, 5, 3600),
    "camuflado_prob": (tr("Probabilidad de que aparezca"), _GEF, _P, 0, 100), "camuflado_min": (tr("Metros a los que aparca, como poco"), _GEF, _M, 5, 300),
    "camuflado_max": (tr("Metros, como mucho"), _GEF, _M, 5, 300), "camuflado_ve": (tr("Metros a los que te ve"), _GEF, _M, 1, 300),
    "camuflado_dura": (tr("Segundos que se queda"), _GEF, _S, 10, 3600),
    "camuflado_agentes": (tr("Agentes que se bajan del coche camuflado"), _GEF, tr("Los que lleva dentro cuando lo tocas."), 1, 4),
}
_FRASES_VIGILANCIA = {
    "niveles": (tr("Cómo se dice, de menos a más"), tr("Uno por línea, cuatro: nada, poco, patrullas y coche camuflado. Pueden llevar [o|a].")),
    "modelos_camuflado": (tr("Vehículos que hacen de coche camuflado"), tr("Identificadores de vehículo, uno por línea.")),
    "nombre_camuflado": (tr("Cómo se llama en el radar"), ""), "nombre_paisano": (tr("Cómo se llama a los agentes de paisano"), ""),
    "frases_sube": (tr("Al subir de nivel"), "{nivel}"), "frases_camuflado": (tr("Aparece el coche camuflado"), ""),
    "frases_camuflado_forcejeo": (tr("Tocas el coche camuflado"), ""),
    "frases_soborno_ok": (tr("El soborno sale bien"), ""), "frases_soborno_no": (tr("El soborno sale mal"), ""),
}

_GOP = tr("La opinión")
_GEF2 = tr("Lo que hacen")
_NUM_GRUPOS = {
    "inicial": (tr("Opinión de partida"), _GOP, tr("De -100 a 100."), -100, 100), "fuera_factor": (tr("Lo que cuenta lo que haces fuera de su barrio"), _GOP, tr("1 es lo mismo que dentro."), 0, 1),
    "respeto": (tr("Opinión desde la que te tienen respeto"), _GOP, "", -100, 100), "aprecio": (tr("Desde la que te aprecian"), _GOP, "", -100, 100),
    "desconfianza": (tr("Hasta la que desconfían de ti"), _GOP, tr("Negativa."), -100, 100), "desprecio": (tr("Hasta la que te dan la espalda"), _GOP, tr("Negativa."), -100, 100),
    "vuelve_dia": (tr("Lo que vuelve cada día a la opinión de partida"), _GOP, "", 0, 100),
    "precio_aprecio": (tr("Rebaja en sus comercios si te aprecian"), _GEF2, _P, 0, 90), "precio_desprecio": (tr("Recargo si te dan la espalda"), _GEF2, _P, 0, 300),
    "fiado": (tr("Lo que te fían si te tienen respeto"), _GEF2, tr("En euros."), 0, 100000),
    "aviso_cada": (tr("Segundos entre avisos de la policía"), _GEF2, _S, 5, 3600), "aviso_metros": (tr("Metros a los que ven la patrulla"), _GEF2, _M, 10, 2000),
    "favor_sube": (tr("Opinión que gana con un favor"), _GEF2, "", 0, 100), "favor_rival": (tr("Opinión que pierde su rival"), _GEF2, "", 0, 100),
    "entrar_cada": (tr("Minutos entre una frase al entrar en su zona y la siguiente"), _GEF2, _MIN, 0, 100000),
    "testigo_respeto": (tr("Cuánto cuenta su opinión para los testigos"), _GEF2, tr("1 es lo normal; 0, nada."), 0, 5),
}
_FRASES_GRUPOS = {
    "frases_respeto": (tr("Te tienen respeto"), "{Grupo}, {grupo}"), "frases_aprecio": (tr("Te aprecian"), "{Grupo}, {grupo}"), "frases_neutral": (tr("Ni fu ni fa"), "{Grupo}, {grupo}"),
    "frases_desconfianza": (tr("Desconfían"), "{Grupo}, {grupo}"), "frases_desprecio": (tr("Te dan la espalda"), "{Grupo}, {grupo}"),
    "frases_aviso": (tr("Te avisan de la policía"), "{grupo}, {policia}"), "frases_favor": (tr("Les haces un favor"), "{favor}, {Grupo}"),
    "frases_favor_rival": (tr("Se enfada su rival"), "{rival}, {grupo}"),
}

_ENTEROS = ("pocos_max", "normal_max", "muchos_max", "vuelve_min", "vuelve_max", "noche_desde", "noche_hasta", "acompanantes_max", "maximo", "caduca_dias",
            "chismes_dia", "exagera_min", "exagera_max", "familia_dias_min", "familia_dias_max", "familia_dura", "prepara_min", "prepara_max", "descanso_dias",
            "adelantar_enemigos", "sucesion_min", "sucesion_max", "joven", "mayor")


def _campos(aj, numeros, frases):
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, grupo, ayuda, minimo, maximo = numeros[k]
        ent = k in _ENTEROS
        campos.append(c(k, e, "entero" if ent else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=grupo,
                        defecto=int(serie) if ent or float(serie).is_integer() else serie))
    for k in aj._l:
        e, huecos = frases[k]
        ayuda = huecos if huecos and not huecos.startswith("{") else (tr("Una por línea; se dice una al azar. ") + (tr("Huecos: ") + huecos + "." if huecos else "")).strip()
        campos.append(c(k, e, "textos", ayuda, grupo=tr("Frases y listas")))
    return campos


_FRASES_SUC = tr("Una por línea; se dice una al azar. Huecos: {tu}, quien eres para la calle; {donde}, el barrio; {n}, cuántos.")
_DIAS = [("lunes", tr("Lunes")), ("martes", tr("Martes")), ("miercoles", tr("Miércoles")), ("jueves", tr("Jueves")), ("viernes", tr("Viernes")),
         ("sabado", tr("Sábado")), ("domingo", tr("Domingo"))]

ESQUEMAS = {
    "ajuste_testigos": {"titulo": tr("Los testigos que corren: números y frases"),
                        "resumen": lambda d: tr('{a} segundos para alcanzarlo').format(a=d.get("segundos", 25)), "campos": _campos(testigos.AJ, _NUM_TESTIGOS, _FRASES_TESTIGOS)},
    "ajuste_rivales": {"titulo": tr("Los rivales que te recuerdan: números y frases"),
                       "resumen": lambda d: tr('Vuelven de {a} a {b} días después').format(a=d.get("vuelve_min", 2), b=d.get("vuelve_max", 5)),
                       "campos": _campos(rivales.AJ, _NUM_RIVALES, _FRASES_RIVALES)},
    "apodo_rival": {"titulo": tr("Cómo acabó el encuentro con un rival"), "resumen": lambda d: f"{d.get('id', '?')}: {d.get('que', '')}", "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Los que usa el juego: bala, navaja, golpe, atropello, explosion y sucesion.")),
        c("que", tr("Lo que le hiciste"), ayuda=tr("En minúscula: le metiste un tiro.")),
        c("apodos_h", tr("Apodos si es hombre"), "textos", tr("Uno por línea, con su artículo: el Cojo.")),
        c("apodos_m", tr("Apodos si es mujer"), "textos", tr("Uno por línea: la Coja.")),
        c("frases", tr("Lo que te dice al volver"), "textos", tr("Una por línea; se dice una al azar. Huecos: {donde}, {dias}, {tu}, {apodo}, {n}, {o}.")),
    ]},
    "clase_rival": {"titulo": tr("Quién puede ser rival"), "resumen": lambda d: f"{d.get('nombre_h', '?')}", "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre_h", tr("Cómo se dice si es hombre"), req=True, ayuda=tr("En minúscula: pandillero.")),
        c("nombre_m", tr("Cómo se dice si es mujer"), ayuda=tr("pandillera.")),
        c("tipos", tr("Tipos de persona"), "textos", tr("Uno por línea: banda, enemigo o policia.")),
        c("tipo_enemigo", tr("Con qué tipo de enemigo vuelve"), ayuda=tr("El identificador de Tipos de enemigo; vacío, un matón.")),
    ]},
    "ajuste_pruebas_crimen": {"titulo": tr("Las pruebas del crimen: números y frases"),
                              "resumen": lambda d: tr('La policía las encuentra de {a} a {b} minutos después').format(a=d.get("hallar_min", 20), b=d.get("hallar_max", 90)),
                              "campos": _campos(pruebas_crimen.AJ, _NUM_PRUEBAS, _FRASES_PRUEBAS)},
    "suceso_crimen": {"titulo": tr("Suceso que la ciudad recuerda"), "resumen": lambda d: f"{d.get('id', '?')}: {d.get('nombre', '')}", "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Los que usa el juego: homicidio, atropello, agresion, disparos, atraco_local, atraco_calle, atraco_banco, golpe, robo_coche, abatido y buena_accion.")),
        c("nombre", tr("Nombre"), ayuda=tr("En minúscula, con su artículo.")),
        c("grande", tr("Es un golpe grande"), "si_no", tr("Deja pruebas también con la opción Solo los golpes grandes.")),
        c("pruebas", tr("Pruebas que puede dejar"), "textos", tr("Una por línea: huellas, casquillos, camara o coche.")),
        c("vigilancia", tr("Lo que sube la vigilancia de fondo"), "decimal", minimo=0, maximo=100, defecto=0),
        c("rumor", tr("La calle habla de él"), "si_no"),
        c("familia", tr("La víctima puede tener familia que te busque"), "si_no"),
        c("frases_fiel", tr("Cómo se cuenta tal cual"), "textos", _FRASES_SUC),
        c("frases_exagera", tr("Cómo se cuenta exagerado"), "textos", _FRASES_SUC),
        c("frases_suaviza", tr("Cómo se cuenta suavizado"), "textos", _FRASES_SUC),
    ]},
    "ajuste_rumores": {"titulo": tr("Los rumores de la calle: números y frases"),
                       "resumen": lambda d: tr('Se olvidan {a} cada noche').format(a=d.get("olvido_dia", 18)), "campos": _campos(rumores.AJ, _NUM_RUMORES, _FRASES_RUMORES)},
    "ajuste_conspiraciones": {"titulo": tr("Las conspiraciones de las bandas: números y frases"),
                              "resumen": lambda d: tr('Preparan el golpe de {a} a {b} días').format(a=d.get("prepara_min", 3), b=d.get("prepara_max", 6)),
                              "campos": _campos(conspiraciones.AJ, _NUM_CONSPIRA, _FRASES_CONSPIRA)},
    "ajuste_receptador_semana": {"titulo": tr("La semana de los receptadores: números y frases"),
                                 "resumen": lambda d: tr('Un rumor de cada {a} por ciento').format(a=d.get("pista_prob", 30)), "campos": _campos(mercado_semana.AJ, _NUM_SEMANA, _FRASES_SEMANA)},
    "patron_receptador": {"titulo": tr("Patrón semanal de un receptador"), "resumen": lambda d: f"{d.get('id', '?')}: {d.get('nombre', '')}", "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), ayuda=tr("Cómo es esa semana: bajando, con un pico grande...")),
    ] + [c(k, tr("{dia}: lo que multiplica el precio").format(dia=e), "decimal", tr("1 es lo normal."), minimo=0.05, maximo=10, defecto=1, grupo=tr("Los días")) for k, e in _DIAS] + [
        c("azar", tr("Azar de cada día, por ciento"), "decimal", tr("Lo que sube o baja al azar sobre lo de ese día."), minimo=0, maximo=90, defecto=0),
        c("siguiente", tr("Qué patrón viene la semana siguiente"), "textos", tr("Uno por línea: patrón=peso, como baja=30. Cuanto más peso, más probable.")),
    ]},
    "ajuste_vigilancia": {"titulo": tr("La vigilancia de fondo: números y frases"),
                          "resumen": lambda d: tr('Coche camuflado desde {a}').format(a=d.get("umbral_camuflado", 65)), "campos": _campos(vigilancia.AJ, _NUM_VIGILANCIA, _FRASES_VIGILANCIA)},
    "ajuste_grupos_ciudad": {"titulo": tr("Los grupos de la ciudad: números y frases"),
                             "resumen": lambda d: tr('Respeto desde {a}').format(a=d.get("respeto", 40)), "campos": _campos(grupos_ciudad.AJ, _NUM_GRUPOS, _FRASES_GRUPOS)},
    "grupo_ciudad": {"titulo": tr("Grupo de la ciudad"), "resumen": lambda d: f"{d.get('nombre', '?')}", "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("En minúscula y con su artículo: los pescadores.")),
        c("barrios", tr("Sus barrios"), "textos", tr("Identificadores de barrio, uno por línea.")),
        c("gusta", tr("Lo que le gusta y lo que no"), "textos", tr("Uno por línea: suceso=peso, como homicidio=-8 o buena_accion=4. En su barrio cuenta entero; fuera, menos.")),
        c("rival", tr("Grupo rival"), ayuda=tr("El identificador del grupo al que no le gusta que le ayudes. Vacío, ninguno.")),
        c("favor", tr("El favor que se le hace"), ayuda=tr("Lo que haces por ellos, como frase: Echas una mano en la lonja. Vacío, no se puede.")),
        c("favor_euros", tr("Lo que cuesta el favor"), "entero", tr("En euros."), minimo=0, maximo=100000, defecto=0),
        c("favor_horas", tr("Horas que lleva el favor"), "decimal", minimo=0, maximo=24, defecto=1),
        c("frases_saludo", tr("Cómo te saludan si te aprecian"), "textos", tr("Una por línea; se dice una al azar.")),
    ]},
}
SECCIONES = [("testigos_corren", tr("Los testigos que corren: números y frases"), "ajuste_testigos"),
             ("rivales", tr("Los rivales que te recuerdan: números y frases"), "ajuste_rivales"),
             ("apodos_rival", tr("Los rivales: cómo acabó el encuentro y sus apodos"), "apodo_rival"),
             ("clases_rival", tr("Los rivales: quién puede serlo"), "clase_rival"),
             ("pruebas_crimen", tr("Las pruebas del crimen: números y frases"), "ajuste_pruebas_crimen"),
             ("sucesos_crimen", tr("Los sucesos que la ciudad recuerda"), "suceso_crimen"),
             ("rumores_calle", tr("Los rumores de la calle: números y frases"), "ajuste_rumores"),
             ("conspiraciones", tr("Las conspiraciones de las bandas: números y frases"), "ajuste_conspiraciones"),
             ("receptador_semana", tr("La semana de los receptadores: números y frases"), "ajuste_receptador_semana"),
             ("patrones_receptador", tr("La semana de los receptadores: patrones"), "patron_receptador"),
             ("vigilancia_fondo", tr("La vigilancia de fondo: números y frases"), "ajuste_vigilancia"),
             ("grupos_ciudad_ajustes", tr("Los grupos de la ciudad: números y frases"), "ajuste_grupos_ciudad"),
             ("grupos_ciudad", tr("Los grupos de la ciudad"), "grupo_ciudad")]

_CAMPO_LUGAR = c("camara", tr("Tiene cámara de seguridad"), "opcion", tr("Sin valor, lo dice su tipo (Las pruebas del crimen: tipos de lugar con cámara)."),
                 ops=[("si", tr("Sí, tiene cámara")), ("no", tr("No tiene cámara"))])


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    lug = esquemas.get("lugar")
    if lug is not None and not any(x["k"] == "camara" for x in lug["campos"]):
        lug["campos"].append(dict(_CAMPO_LUGAR, grupo=tr("Más opciones")))
    pos = next((k for k, x in enumerate(secciones) if x[0] == "mercado_barrios"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
