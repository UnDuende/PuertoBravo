"""Esquema del editor para la ganadería, la vida rural y lo malo del campo (ganaderia.py, ganado_aprovecha.py, apicultura.py,
riesgos_campo.py, campo_vida.py, campo_conflictos.py y campo_crimen.py, con sus datos en data/datos/evolucion.json): los
números y las frases de cada ajuste, las especies de ganado, sus enfermedades y los encargos de sabotaje. Además, a los
cultivos, las hortalizas y los frutales les pone cuánto les importan las abejas, y a las recetas del obrador cómo se dice
lo que no se pesa en kilos (las pieles)."""
from juego.i18n import tr
from juego import apicultura, campo_conflictos, campo_crimen, campo_vida, ganaderia, ganado_aprovecha, riesgos_campo


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_EUROS = tr("En euros.")
_PCT = tr("Por ciento.")
_DIAS = tr("En días del juego.")
_HORAS = tr("En horas del juego.")

# clave: (etiqueta, ayuda, mínimo, máximo)
_NUM_GANADERIA = {
    "precio_saco": (tr("Precio de un saco de pienso"), _EUROS, 0, 10000),
    "kilos_saco": (tr("Kilos que trae un saco de pienso"), "", 1, 1000),
    "capacidad_ugm": (tr("Unidades de ganado que caben en la granja"), tr("Una vaca es una unidad; una oveja, 0,15. Las crías cuentan la mitad."), 1, 1000),
    "hambre_dia": (tr("Hambre que pierde o gana un animal al día"), tr("De 100. Si come, baja; si no come, sube."), 0, 100),
    "salud_hambre": (tr("Salud que pierde al día un animal que no come"), "", 0, 100),
    "salud_recupera": (tr("Salud que recupera al día un animal sano que come"), "", 0, 100),
    "salud_min_prod": (tr("Salud mínima para dar leche, huevos o lana"), "", 0, 100),
    "cria_salud": (tr("Salud mínima para quedarse preñada"), "", 0, 100),
    "enfermo_pct": (tr("Probabilidad diaria de que enferme un animal"), tr("Por ciento, por especie con adultos."), 0, 100),
    "enfermo_dias": (tr("Días que dura la enfermedad suelta"), "", 1, 60),
    "enfermo_salud": (tr("Salud que pierde al enfermar"), "", 0, 100),
    "enfermo_prod": (tr("Lo que da mientras está enfermo"), tr("De 0 a 1: con 0,5 da la mitad."), 0, 1),
    "vet_precio": (tr("Lo que cobra el veterinario"), _EUROS, 0, 100000),
    "vet_salud": (tr("Salud que recupera el ganado con el veterinario"), "", 0, 100),
    "remedio_cura_pct": (tr("Probabilidad de que el remedio de hierbas cure"), _PCT, 0, 100),
    "remedio_salud": (tr("Salud que recupera el ganado con el remedio de hierbas"), "", 0, 100),
    "vacuna_precio": (tr("Lo que cuesta vacunar a un animal"), _EUROS, 0, 100000),
    "vacuna_meses": (tr("Meses que protege la vacuna"), tr("Meses de la vida real: se pasan al año del juego."), 0, 60),
    "cuarentena_prod": (tr("Lo que da el ganado en cuarentena"), tr("De 0 a 1: con 0,9 da un 10 por ciento menos."), 0, 1),
    "brote_min": (tr("Adultos de una especie para que pueda haber brotes"), "", 1, 1000),
    "brotes_pct": (tr("Probabilidad diaria de un brote"), tr("Por ciento, por especie con rebaño bastante."), 0, 100),
    "brote_contagio": (tr("Probabilidad diaria de contagio en un brote"), tr("Si la enfermedad no trae la suya."), 0, 100),
    "brote_muerte": (tr("Probabilidad diaria de muerte en un brote"), tr("Si la enfermedad no trae la suya."), 0, 100),
    "estiercol_lote": (tr("Kilos de estiércol de un remolque"), tr("El estiércol se vende por remolques enteros."), 1, 100000),
    "estiercol_precio": (tr("Lo que pagan por un remolque de estiércol"), _EUROS, 0, 100000),
    "venta_vivo_pct": (tr("Lo que paga el tratante por un animal vivo"), tr("Por ciento de su precio de compra."), 0, 100),
    "precio_var": (tr("Lo que sube o baja cada día el precio de lo que da el ganado y de la carne"), _PCT, 0, 100),
    "despojos_pct": (tr("Despojos al sacrificar"), tr("Por ciento de los kilos de carne."), 0, 100),
    "despojos_precio_pct": (tr("Lo que pagan por el kilo de despojos"), tr("Por ciento del precio de la carne."), 0, 100),
    "calidad_buena": (tr("Lo que se paga de más por la calidad buena"), _PCT, 0, 200),
    "calidad_excelente": (tr("Lo que se paga de más por la calidad excelente"), _PCT, 0, 200),
    "pasto_horas": (tr("Horas de sacar el ganado a pastar"), _HORAS, 0.25, 24),
    "pasto_salud": (tr("Salud que gana el ganado al pastar"), "", 0, 100),
    "pasto_primavera": (tr("Pienso que ahorra pastar en primavera"), _PCT, 0, 100),
    "pasto_verano": (tr("Pienso que ahorra pastar en verano"), _PCT, 0, 100),
    "pasto_otono": (tr("Pienso que ahorra pastar en otoño"), _PCT, 0, 100),
    "pasto_invierno": (tr("Pienso que ahorra pastar en invierno"), _PCT, 0, 100),
    "lobos_pct": (tr("Probabilidad de lobos al pastar"), tr("Por ciento cada vez que sale el ganado."), 0, 100),
    "lobos_invierno_pct": (tr("Lobos en invierno"), tr("Por ciento de la probabilidad de siempre: con 200, el doble."), 0, 1000),
    "lobos_noche_pct": (tr("Probabilidad de lobos de noche sin perro pastor"), tr("Por ciento cada noche que el ganado no ha salido a pastar."), 0, 100),
    "lobos_bajas_max": (tr("Animales que matan los lobos como mucho"), "", 1, 100),
    "lobos_fuerza": (tr("Fuerza de los lobos contra el perro pastor"), tr("Cuanto más, más les cuesta a los perros pararlos."), 0, 100),
    "perro_precio": (tr("Precio de un cachorro de pastor"), _EUROS, 0, 100000),
    "seguro_pct": (tr("Cuota semanal del seguro agrario"), tr("Por ciento de lo que vale el ganado."), 0, 100),
    "seguro_cubre": (tr("Lo que paga el seguro agrario de una pérdida"), tr("Por ciento de lo que valían los animales."), 0, 100),
    "ayuda_ugm": (tr("Ayuda de la temporada por unidad de ganado"), _EUROS, 0, 100000),
    "retirada_leche_dias": (tr("Días sin vender la leche tras el veterinario"), tr("Días de la vida real: se pasan al año del juego. Cero, sin retirada."), 0, 365),
    "retirada_carne_dias": (tr("Días sin sacrificar tras el veterinario"), tr("Días de la vida real: se pasan al año del juego. Cero, sin retirada."), 0, 365),
    "retirada_remedio_leche_dias": (tr("Días sin vender la leche tras el remedio de hierbas"), tr("Días de la vida real: se pasan al año del juego. Cero, sin retirada."), 0, 365),
    "retirada_remedio_carne_dias": (tr("Días sin sacrificar tras el remedio de hierbas"), tr("Días de la vida real: se pasan al año del juego. Cero, sin retirada."), 0, 365),
    "sebo_precio": (tr("Lo que paga el tratante por un kilo de sebo"), _EUROS, 0, 1000),
    "plumas_precio": (tr("Lo que paga el tratante por un kilo de plumas"), _EUROS, 0, 1000),
}
_NUM_APROVECHA = {
    "despiece_pct": (tr("Lo que se paga de más por la carne despiezada"), _PCT, 0, 200),
    "despiece_kg_hora": (tr("Kilos de carne que se despiezan en una hora"), "", 1, 1000),
    "compost_lote": (tr("Kilos de estiércol de una pila de compost"), "", 1, 100000),
    "compost_merma": (tr("Peso que pierde el estiércol al hacerse compost"), _PCT, 0, 99),
    "compost_dias": (tr("Días que tarda en hacerse el compost"), tr("Días de la vida real: se pasan al año del juego."), 1, 1000),
    "compost_horas": (tr("Horas de apilar el estiércol"), _HORAS, 0, 24),
    "compost_abono": (tr("Lo que abona un kilo de compost"), tr("En kilos de estiércol: con 2, el doble."), 0.1, 10),
    "compost_precio": (tr("Lo que paga un vivero por un kilo de compost"), _EUROS, 0, 100),
    "heno_primavera": (tr("Kilos de heno de una siega en primavera"), tr("Cero: en esa estación no se siega."), 0, 100000),
    "heno_verano": (tr("Kilos de heno de una siega en verano"), tr("Cero: en esa estación no se siega."), 0, 100000),
    "heno_otono": (tr("Kilos de heno de una siega en otoño"), tr("Cero: en esa estación no se siega."), 0, 100000),
    "heno_invierno": (tr("Kilos de heno de una siega en invierno"), tr("Cero: en esa estación no se siega."), 0, 100000),
    "heno_equivale": (tr("Lo que vale un kilo de heno como pienso"), _PCT, 1, 200),
    "heno_horas": (tr("Horas de segar y empacar el prado"), _HORAS, 0, 24),
    "heno_coste": (tr("Alquiler de la empacadora y el gasóleo de una siega"), _EUROS, 0, 100000),
    "pienso_trigo": (tr("Kilos de trigo de una molienda para pienso"), "", 1, 100000),
    "pienso_corrector": (tr("Kilos de corrector que se le mezclan"), "", 0, 100000),
    "corrector_precio": (tr("Precio del kilo de corrector"), _EUROS, 0, 100),
    "pienso_horas": (tr("Horas de una molienda"), _HORAS, 0, 24),
    "digestor_precio": (tr("Precio del digestor de biogás"), _EUROS, 0, 1000000),
    "digestor_kwh_kg": (tr("Kilovatios hora que da un kilo de estiércol"), "", 0, 10),
    "kwh_precio": (tr("Lo que paga la red por un kilovatio hora"), _EUROS, 0, 10),
}
_NUM_APICULTURA = {
    "precio_colmena": (tr("Precio de una colmena con su enjambre"), _EUROS, 0, 100000),
    "colmenas_max": (tr("Colmenas que caben en la granja"), "", 1, 1000),
    "miel_dia": (tr("Kilos de miel que hace una colmena sana un día de flor"), "", 0.01, 10),
    "cera_dia": (tr("Kilos de cera que deja una colmena con esa miel"), "", 0, 10),
    "flor_primavera": (tr("Flor en primavera"), tr("Por ciento: lo que hacen las abejas y si polinizan."), 0, 100),
    "flor_verano": (tr("Flor en verano"), tr("Por ciento: lo que hacen las abejas y si polinizan."), 0, 100),
    "flor_otono": (tr("Flor en otoño"), tr("Por ciento: lo que hacen las abejas y si polinizan."), 0, 100),
    "flor_invierno": (tr("Flor en invierno"), tr("Por ciento: lo que hacen las abejas y si polinizan."), 0, 100),
    "colmena_llena": (tr("Kilos de miel que caben en una colmena sin catar"), "", 1, 1000),
    "catar_min": (tr("Kilos por colmena para poder catar"), "", 0, 100),
    "catar_horas": (tr("Horas de catar cada colmena"), _HORAS, 0.01, 24),
    "miel_precio": (tr("Lo que paga la cooperativa por un kilo de miel a granel"), _EUROS, 0, 1000),
    "cera_precio": (tr("Lo que paga la cooperativa por un kilo de cera"), _EUROS, 0, 1000),
    "precio_var": (tr("Lo que sube o baja cada día el precio de la miel y la cera"), _PCT, 0, 100),
    "varroa_pct": (tr("Probabilidad diaria de que entre la varroa"), _PCT, 0, 100),
    "varroa_prod": (tr("Lo que dejan de hacer las colmenas con varroa"), _PCT, 0, 100),
    "varroa_muerte_pct": (tr("Probabilidad diaria de perder una colmena con varroa"), _PCT, 0, 100),
    "tratar_precio": (tr("Lo que cuesta tratar una colmena de varroa"), _EUROS, 0, 10000),
    "tratar_horas": (tr("Horas de tratar cada colmena"), _HORAS, 0.01, 24),
    "robo_pct": (tr("Probabilidad diaria de que roben una colmena"), _PCT, 0, 100),
    "bono_colmena": (tr("Lo que sube la cosecha cada colmena sana"), tr("Por ciento, en un cultivo que depende del todo de las abejas."), 0, 100),
    "bono_max": (tr("Lo que sube la cosecha como mucho"), _PCT, 0, 200),
}
_NUM_RIESGOS = {
    "calor_pct": (tr("Probabilidad de un golpe de calor"), tr("Por ciento cada tres horas al sol en verano."), 0, 100),
    "garrapata_pct": (tr("Probabilidad de una garrapata al pastar"), _PCT, 0, 100),
    "corte_pct": (tr("Probabilidad de cortarte al despiezar, sacrificar o segar"), _PCT, 0, 100),
    "coz_pct": (tr("Probabilidad de una coz al sujetar a un animal"), _PCT, 0, 100),
    "zoonosis_brote_pct": (tr("Probabilidad de brucelosis al sacrificar un animal con brote"), _PCT, 0, 100),
    "zoonosis_pct": (tr("Probabilidad de brucelosis al sacrificar un animal sin vacunar"), _PCT, 0, 100),
    "fitosanitario_pct": (tr("Probabilidad de intoxicarte al tratar una plaga con química"), _PCT, 0, 100),
    "picadura_pct": (tr("Probabilidad de picaduras al catar"), _PCT, 0, 100),
    "alergia_pct": (tr("Probabilidad de reacción a las picaduras si eres alérgico"), _PCT, 0, 100),
    "tetanos_pct": (tr("Probabilidad de tétanos en una herida sin vacunar"), _PCT, 0, 100),
    "corte_dano": (tr("Salud que quita un corte"), "", 1, 100),
    "coz_dano": (tr("Salud que quita una coz"), "", 1, 100),
    "picadura_dano": (tr("Salud que quitan las picaduras"), "", 0, 100),
    "epi_precio": (tr("Precio del equipo de protección del campo"), _EUROS, 0, 100000),
    "epi_usos": (tr("Faenas con riesgo que dura el equipo"), "", 1, 1000),
    "epi_quita": (tr("Riesgo que quita el equipo"), _PCT, 0, 100),
    "vacuna_precio": (tr("Precio de la vacuna del tétanos"), _EUROS, 0, 10000),
    "vacuna_anios": (tr("Años que protege la vacuna del tétanos"), tr("Años de la vida real: se pasan al año del juego."), 1, 100),
    "pocos_pct": (tr("Riesgo que queda con la opción en pocos"), tr("Por ciento del de siempre."), 1, 100),
}
_NUM_VIDA = {
    "obras_pct": (tr("Obras para abrir una casa rural"), tr("Por ciento del precio de la casa."), 0, 100),
    "licencia": (tr("Licencia de la casa rural"), _EUROS, 0, 100000),
    "euros_habitacion": (tr("Euros de precio de la casa por cada habitación de huéspedes"), tr("Una casa de 7000 euros, con 2500, tiene dos habitaciones."), 1, 1000000),
    "habitaciones_max": (tr("Habitaciones de una casa rural como mucho"), "", 1, 50),
    "precio_noche": (tr("Lo que paga un huésped por noche y habitación"), _EUROS, 0, 10000),
    "gasto_huesped": (tr("Gasto de cada habitación ocupada"), tr("La limpieza y el desayuno, en euros."), 0, 10000),
    "gasto_dia": (tr("Gasto fijo de la casa rural cada día"), tr("La luz, el agua y el seguro, en euros."), 0, 10000),
    "ocupa_primavera": (tr("Habitaciones que se llenan en primavera"), _PCT, 0, 100),
    "ocupa_verano": (tr("Habitaciones que se llenan en verano"), _PCT, 0, 100),
    "ocupa_otono": (tr("Habitaciones que se llenan en otoño"), _PCT, 0, 100),
    "ocupa_invierno": (tr("Habitaciones que se llenan en invierno"), _PCT, 0, 100),
    "ocupa_fiesta": (tr("Lo que se llena de más en las fiestas del pueblo"), tr("Puntos por ciento."), 0, 100),
    "ocupa_lluvia": (tr("Lo que se llena de menos cuando llueve"), tr("Puntos por ciento."), 0, 100),
    "ocupa_prestigio": (tr("Lo que se llena de más con todo el prestigio en la cooperativa"), tr("Puntos por ciento con 100 de prestigio."), 0, 100),
    "tranquila_pct": (tr("Huéspedes con las casas rurales en tranquila"), tr("Por ciento de los de siempre."), 0, 100),
    "resena_pct": (tr("Probabilidad de una reseña mala"), tr("Por ciento cada noche con huéspedes."), 0, 100),
    "desperfecto_pct": (tr("Probabilidad de que se rompa algo"), tr("Por ciento cada noche con huéspedes."), 0, 100),
    "desperfecto_min": (tr("Lo que cuesta un arreglo, como poco"), _EUROS, 0, 100000),
    "desperfecto_max": (tr("Lo que cuesta un arreglo, como mucho"), _EUROS, 0, 100000),
    "concurso_cada": (tr("Días entre concursos agropecuarios"), _DIAS, 1, 365),
    "concurso_horas": (tr("Horas que dura el concurso"), _HORAS, 0, 24),
    "premio_1": (tr("Primer premio del concurso"), _EUROS, 0, 100000),
    "premio_2": (tr("Segundo premio del concurso"), _EUROS, 0, 100000),
    "rival_min": (tr("Nota del ganado rival, como poco"), tr("De 100."), 0, 200),
    "rival_max": (tr("Nota del ganado rival, como mucho"), tr("De 100."), 0, 200),
    "concurso_azar": (tr("Lo que el azar suma a tu nota en el concurso, como mucho"), "", 0, 100),
    "concurso_perro": (tr("Lo que suma el perro pastor en el concurso"), "", 0, 100),
    "verbena_cada": (tr("Días entre verbenas"), _DIAS, 1, 365),
    "verbena_coste": (tr("Lo que cuesta organizar una verbena"), tr("La orquesta, la barra y los permisos, en euros."), 0, 100000),
    "verbena_horas": (tr("Horas que dura la verbena"), _HORAS, 0, 24),
    "verbena_gente": (tr("Gente que va a una verbena"), tr("Más o menos un 30 por ciento, y más con prestigio."), 0, 10000),
    "verbena_gasto": (tr("Lo que gasta en la barra cada persona"), _EUROS, 0, 1000),
    "verbena_lluvia_pct": (tr("Gente que se queda si llueve"), _PCT, 0, 100),
    "verbena_fiesta_pct": (tr("Gente en las fiestas del pueblo"), tr("Por ciento de la de siempre."), 0, 1000),
    "rescate_horas": (tr("Horas de buscar animales heridos"), _HORAS, 0, 24),
    "rescate_pct": (tr("Probabilidad de encontrar un animal herido"), _PCT, 0, 100),
    "rescate_perro": (tr("Lo que suma el perro pastor al buscar"), tr("Puntos por ciento."), 0, 100),
    "rescate_ciudadania": (tr("Ciudadanía que da un rescate"), "", 0, 100),
    "donar_euros": (tr("Donación en una catástrofe"), _EUROS, 0, 100000),
    "donar_ciudadania": (tr("Ciudadanía que da ayudar en una catástrofe"), "", 0, 100),
    "prestigio_bono_max": (tr("Lo que paga de más la cooperativa con todo el prestigio"), tr("Por ciento con 100 de prestigio."), 0, 100),
    "prestigio_olvido_dias": (tr("Días sin hacer nada para perder un punto de prestigio"), _DIAS, 1, 365),
}
_NUM_CONFLICTOS = {
    "rastro_pct": (tr("Probabilidad diaria de que rondes cuatreros"), tr("Por ciento, con ganado bastante."), 0, 100),
    "rastro_ugm": (tr("Unidades de ganado para que vengan cuatreros"), "", 0, 1000),
    "rastro_dias": (tr("Días que rondan antes de irse"), _DIAS, 1, 60),
    "robo_pct": (tr("Probabilidad de que entren cada noche mientras rondan"), _PCT, 0, 100),
    "bajas_max": (tr("Animales que se llevan como mucho"), "", 1, 100),
    "cuatreros_fuerza": (tr("Fuerza de los cuatreros"), tr("Contra tu puntería, tu arma, tu gente y tus perros."), 0, 20),
    "guardia_horas": (tr("Horas de la guardia"), _HORAS, 0, 24),
    "guardia_viene_pct": (tr("Probabilidad de que vengan la noche que haces guardia"), tr("Por ciento, si rondan."), 0, 100),
    "captura_pct": (tr("Probabilidad de coger a uno"), tr("Por ciento, si ganas."), 0, 100),
    "recompensa": (tr("Recompensa por coger a un cuatrero"), _EUROS, 0, 100000),
    "denuncia_dias": (tr("Días para denunciar un robo"), _DIAS, 1, 60),
    "recupera_pct": (tr("Probabilidad de que la policía recupere el ganado"), _PCT, 0, 100),
    "recupera_dias_min": (tr("Días hasta recuperarlo, como poco"), _DIAS, 0, 60),
    "recupera_dias_max": (tr("Días hasta recuperarlo, como mucho"), _DIAS, 0, 60),
    "herida_min": (tr("Salud que pierdes al perder una pelea, como poco"), "", 0, 100),
    "herida_max": (tr("Salud que pierdes al perder una pelea, como mucho"), "", 0, 100),
    "jabali_pct": (tr("Probabilidad diaria de jabalíes en la parcela"), tr("Por ciento, en verano y en otoño, con algo sembrado."), 0, 100),
    "jabali_granja_pct": (tr("Probabilidad diaria de jabalíes en la granja"), tr("Por ciento, en verano y en otoño: el huerto al aire libre y la fruta madura."), 0, 100),
    "jabali_dano": (tr("Salud del cultivo que se comen los jabalíes"), tr("También el tanto por ciento de la fruta madura que se comen en los frutales."), 0, 100),
    "cerca_precio": (tr("Precio del pastor eléctrico"), _EUROS, 0, 100000),
    "cerca_pct": (tr("Jabalíes con pastor eléctrico"), tr("Por ciento de los de siempre."), 0, 100),
    "perro_jabali_pct": (tr("Probabilidad de que el perro pastor espante a los jabalíes"), _PCT, 0, 100),
    "robo_horas": (tr("Horas de robar ganado"), _HORAS, 0, 24),
    "guardas_fuerza": (tr("Fuerza de los guardas de la finca"), "", 0, 20),
    "robo_cabezas_min": (tr("Cabezas que robas, como poco"), "", 1, 100),
    "robo_cabezas_max": (tr("Cabezas que robas, como mucho"), "", 1, 100),
    "tratante_pct": (tr("Lo que paga el tratante sin papeles"), tr("Por ciento de lo que vale el animal."), 0, 100),
    "robo_busqueda": (tr("Búsqueda por robar ganado"), tr("Puntos de búsqueda de la denuncia."), 0, 10),
    "robo_visto_pct": (tr("Probabilidad de que alguien te haya visto"), _PCT, 0, 100),
    "robo_cada": (tr("Días entre robos de ganado"), _DIAS, 1, 60),
    "pocos_pct": (tr("Cuatreros y jabalíes con la opción en pocos"), tr("Por ciento de los de siempre."), 0, 100),
}
_NUM_CRIMEN = {
    "proteccion_cada": (tr("Días entre cobros de protección"), _DIAS, 1, 60),
    "proteccion_horas": (tr("Horas de cobrar la protección"), _HORAS, 0, 24),
    "proteccion_min": (tr("Lo que paga un agricultor, como poco"), _EUROS, 0, 10000),
    "proteccion_max": (tr("Lo que paga un agricultor, como mucho"), _EUROS, 0, 10000),
    "agricultores_min": (tr("Agricultores que pagan, como poco"), "", 0, 100),
    "agricultores_max": (tr("Agricultores que pagan, como mucho"), "", 0, 100),
    "proteccion_fuerza": (tr("Fuerza de los agricultores que no se dejan"), "", 0, 20),
    "proteccion_denuncia_pct": (tr("Probabilidad de que uno te denuncie"), _PCT, 0, 100),
    "proteccion_busqueda": (tr("Búsqueda por la extorsión"), tr("Puntos de búsqueda de la denuncia."), 0, 10),
    "herida_min": (tr("Salud que pierdes si sale mal, como poco"), "", 0, 100),
    "herida_max": (tr("Salud que pierdes si sale mal, como mucho"), "", 0, 100),
    "sabotaje_cada": (tr("Días entre encargos de sabotaje"), _DIAS, 1, 60),
    "sabotaje_denuncia_pct": (tr("Probabilidad de que alguien te vea en un sabotaje"), _PCT, 0, 100),
    "golpe_cada": (tr("Días de calma entre un golpe del campo y otro"), _DIAS, 0, 60),
    "golpe_ciudadania": (tr("Prestigio entre los vecinos que pierdes si te pillan en un golpe"), "", 0, 100),
    "fraude_cada": (tr("Días entre partes al seguro agrario"), _DIAS, 1, 365),
    "fraude_cabezas": (tr("Animales que dices muertos en un parte falso"), "", 1, 100),
    "fraude_pillado_pct": (tr("Probabilidad de que el perito te pille"), tr("Por ciento, que cambia con el grado de la opción Fraude al seguro."), 0, 100),
    "fraude_busqueda": (tr("Búsqueda por el fraude al seguro"), tr("Puntos de búsqueda de la denuncia."), 0, 10),
    "inflar_pct": (tr("Ganado de más que declaras en la ayuda"), _PCT, 0, 1000),
    "ayuda_inspeccion_pct": (tr("Probabilidad de inspección de la ayuda inflada"), _PCT, 0, 100),
    "ayuda_multa_veces": (tr("Multa por la ayuda inflada"), tr("Veces lo cobrado de más."), 0, 100),
    "ayuda_busqueda": (tr("Búsqueda por el fraude en las ayudas"), tr("Puntos de búsqueda de la denuncia."), 0, 10),
    "engorde_precio": (tr("Precio de los anabolizantes por animal"), _EUROS, 0, 10000),
    "engorde_dias": (tr("Días que duran los anabolizantes"), _DIAS, 1, 60),
    "engorde_pct": (tr("Carne de más con anabolizantes"), _PCT, 0, 200),
    "engorde_pillado_pct": (tr("Probabilidad de que el matadero los encuentre"), _PCT, 0, 100),
    "engorde_multa": (tr("Multa por la carne con sustancias prohibidas"), _EUROS, 0, 100000),
    "engorde_busqueda": (tr("Búsqueda por los anabolizantes"), tr("Puntos de búsqueda de la denuncia."), 0, 10),
    "lavado_ugm": (tr("Dinero negro que explica cada unidad de ganado a la semana"), _EUROS, 0, 100000),
    "lavado_comision": (tr("Lo que se queda la gestoría al blanquear"), _PCT, 0, 100),
    "lavado_riesgo_pct": (tr("Probabilidad de que Hacienda cruce las cuentas"), _PCT, 0, 100),
    "lavado_multa_pct": (tr("Multa por blanquear"), tr("Por ciento de lo que querías blanquear."), 0, 1000),
    "lavado_busqueda": (tr("Búsqueda por blanquear"), tr("Puntos de búsqueda de la denuncia."), 0, 10),
    "soborno_veces": (tr("Lo que pide el inspector por romper el acta"), tr("Veces la multa."), 0, 100),
    "soborno_min": (tr("Lo que pide el inspector, como poco"), _EUROS, 0, 1000000),
    "soborno_cada": (tr("Días entre intentos de soborno"), _DIAS, 1, 365),
    "soborno_acepta_pct": (tr("Probabilidad de que el inspector acepte"), _PCT, 0, 100),
    "soborno_busqueda": (tr("Búsqueda de más si no acepta el soborno"), tr("Puntos de búsqueda."), 0, 10),
    "suave_pct": (tr("Riesgo con los delitos del campo en suave"), tr("Por ciento del de siempre."), 0, 1000),
    "realista_pct": (tr("Riesgo con los delitos del campo en realista"), tr("Por ciento del de siempre."), 0, 1000),
}
_FRASES_HUECOS = {
    "frases_compra_animal": "{animales}, {euros}", "frases_venta_animal": "{animal}, {euros}", "frases_compra_pienso": "{kilos}, {euros}",
    "frases_enfermo": "{animales}", "frases_curado": "{euros}", "frases_remedio_bien": "{animales}", "frases_remedio_mal": "{animales}", "frases_sacrificio": "{animal}, {carne}", "frases_venta_productos": "{lista}, {euros}",
    "frases_venta_carne": "{kilos}, {euros}", "frases_venta_estiercol": "{kilos}, {euros}", "frases_venta_despojos": "{kilos}, {euros}",
    "frases_muerte": "{animales}", "frases_sin_sitio": "{animales}, {euros}", "frases_brote": "{enfermedad}, {animales}",
    "frases_muerte_brote": "{animales}, {enfermedad}", "frases_vacuna": "{euros}, {dias}", "frases_pasto": "{horas}, {pct}",
    "frases_lobos_ahuyentados": "{perro}", "frases_lobos_bajas": "{bajas}", "frases_lobos_noche": "{bajas}", "frases_perro_comprado": "{nombre}",
    "frases_perro_pastor": "{nombre}", "frases_seguro_alta": "{euros}, {pct}", "frases_seguro_paga": "{euros}, {motivo}", "frases_ayuda": "{euros}, {ugm}",
    "frases_casa_lista": "{casa}, {euros}, {n}", "frases_casa_cierra": "{casa}", "frases_casa_noche": "{casa}, {huespedes}, {euros}",
    "frases_casa_vacia": "{casa}, {euros}", "frases_casa_desperfecto": "{casa}, {euros}", "frases_concurso_1": "{animal}, {euros}",
    "frases_concurso_2": "{animal}, {euros}", "frases_concurso_3": "{animal}", "frases_verbena": "{gente}, {euros}", "frases_verbena_lluvia": "{euros}",
    "frases_donar_granja": "{lista}", "frases_donar_euros": "{euros}", "frases_robo": "{animales}", "frases_robo_perros": "{perro}",
    "frases_guardia_gana": "{con}", "frases_guardia_captura": "{euros}", "frases_guardia_pierde": "{animales}", "frases_denuncia": "{animales}",
    "frases_recuperado": "{animales}", "frases_jabali": "{cultivo}", "frases_jabali_perro": "{perro}", "frases_jabali_granja": "{lista}", "frases_jabali_granja_perro": "{perro}", "frases_cerca": "{euros}",
    "frases_robar_bien": "{con}, {animales}, {euros}", "frases_proteccion": "{con}, {n}, {euros}", "frases_fraude_bien": "{animales}, {euros}",
    "frases_ayuda_inflada": "{ugm}, {real}, {euros}", "frases_inspeccion_ayuda": "{euros}", "frases_engorde": "{animales}, {dias}",
    "frases_decomiso": "{animal}, {euros}", "frases_lavado": "{euros}, {comision}", "frases_lavado_mal": "{euros}", "frases_multa_pagada": "{euros}",
    "frases_soborno_bien": "{euros}", "frases_inspeccion_vence": "{euros}", "frases_golpe_multa": "{delito}, {euros}",
    "frases_retirada_leche": "{animales}, {dias}", "frases_retirada_carne": "{animales}, {dias}", "frases_retirada": "{leche}, {carne}",
    "frases_subproductos": "{lista}",
    "frases_despiece": "{horas}, {kilos}, {sebo}", "frases_despiece_sin_sebo": "{horas}, {kilos}", "frases_compost": "{kilos}, {dias}, {compost}",
    "frases_compost_listo": "{kilos}", "frases_venta_compost": "{kilos}, {euros}", "frases_heno": "{horas}, {euros}, {kilos}, {pienso}",
    "frases_pienso_propio": "{trigo}, {corrector}, {euros}, {pienso}", "frases_digestor": "{euros}", "frases_venta_subproductos": "{lista}, {euros}",
    "frases_montar": "{n}, {euros}", "frases_catar": "{miel}, {cera}, {colmenas}", "frases_muere": "{n}", "frases_tratada": "{euros}, {horas}",
    "frases_venta": "{lista}, {euros}", "frases_epi": "{euros}, {usos}", "frases_robada": "{n}",
}
_LISTAS = {"nombres_perro": tr("Nombres de los cachorros de pastor"), "tipos_localidad": tr("Tipos de localidad donde puede haber casas rurales")}


def _etiqueta(k):
    """Cómo se llama en el editor una lista de frases: lo que dice su clave, en palabras."""
    return _LISTAS.get(k) or tr("Frases: {que}").format(que=k.replace("frases_", "").replace("_", " "))


def _campos(aj, nums):
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, ayuda, minimo, maximo = nums[k]
        entero = float(serie).is_integer() and float(minimo).is_integer() and float(maximo).is_integer()
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=tr("Números"),
                        defecto=int(serie) if entero else serie))
    for k in aj._l:
        if k.startswith("sonidos_"):
            campos.append(c(k, tr("Sonidos: {que}").format(que=k.replace("sonidos_", "").replace("_", " ")), "refs",
                            tr("Uno o varios sonidos del juego o de tu mod: suena uno al azar."), ref="sonido", grupo=tr("Sonidos")))
            continue
        huecos = _FRASES_HUECOS.get(k, "")
        ayuda = tr("Uno por línea.") if k in _LISTAS else (tr("Una por línea; se dice una al azar. ") + ((tr("Huecos: ") + huecos + ". ") if huecos else "")
                                                          + tr("[o|a] cambia con tu protagonista."))
        campos.append(c(k, _etiqueta(k), "textos", ayuda, grupo=tr("Frases")))
    return campos


_ESPECIE = [
    c("id", tr("Identificador"), req=True, ayuda=tr("Una palabra en minúscula: vaca, oveja, cerdo...")),
    c("nombre", tr("Nombre en plural"), req=True, ayuda=tr("Sin artículo: vacas, gallinas. Va en frases como «Hay un animal con fiebre entre tus vacas».")),
    c("uno", tr("Uno, con su artículo"), req=True, ayuda=tr("Una vaca, un cerdo.")),
    c("varios", tr("Varios"), req=True, ayuda=tr("Con el hueco {n}: {n} vacas.")),
    c("cria_uno", tr("Una cría"), ayuda=tr("Un ternero, un cordero, un pollito.")),
    c("crias_varias", tr("Varias crías"), ayuda=tr("Con el hueco {n}: {n} terneros.")),
    c("prenada", tr("Aviso de que una está preñada"), ayuda=tr("Frase entera, con el hueco {dias}: «Una de tus vacas está preñada: parirá dentro de {dias} días».")),
    c("parto_uno", tr("Aviso de que nace una cría"), ayuda=tr("Frase entera: «Ha nacido un ternero en tu granja».")),
    c("parto_varios", tr("Aviso de que nacen varias crías"), ayuda=tr("Frase entera, con el hueco {n}: «Han nacido {n} lechones en tu granja».")),
    c("precio", tr("Precio de compra de un adulto"), "entero", _EUROS, minimo=0, maximo=1000000, req=True),
    c("ugm", tr("Unidades de ganado que ocupa un adulto"), "decimal", tr("Una vaca, 1; una oveja o una cabra, 0,15; un cerdo, 0,3; una gallina, 0,014."), minimo=0, maximo=100, defecto=1),
    c("pienso", tr("Kilos de pienso al día por adulto"), "decimal", tr("Una cría come la mitad."), minimo=0, maximo=1000),
    c("pasta", tr("Sale a pastar"), "si_no", tr("Con sí, al sacarlo a pastar ahorra pienso; también es lo que atacan los lobos.")),
    c("producto", tr("Clave de lo que da"), ayuda=tr("leche, leche_cabra, huevos, lana... Vacío si solo da carne. El obrador pide la leche por esta clave.")),
    c("producto_uno", tr("Una unidad de lo que da"), ayuda=tr("1 litro de leche, 1 huevo.")),
    c("producto_varios", tr("Varias unidades de lo que da"), ayuda=tr("Con el hueco {n}: {n} litros de leche.")),
    c("producto_cada", tr("Cada cuántos días lo da"), "entero", tr("1, todos los días; 7, una vez por semana."), minimo=1, maximo=365, defecto=1),
    c("producto_cantidad", tr("Lo que da cada adulto sano"), "decimal", tr("Cada vez que lo da."), minimo=0, maximo=10000),
    c("producto_precio", tr("Lo que paga la cooperativa por unidad"), "decimal", _EUROS, minimo=0, maximo=100000),
    c("producto_temporada", tr("Estaciones en las que lo da"), "textos", tr("Vacío: todo el año. La lana, en primavera, con el esquileo.")),
    c("carne", tr("Cómo se llama su carne"), ayuda=tr("Carne de ternera, carne de cerdo.")),
    c("carne_kg", tr("Kilos de carne al sacrificar un adulto"), "decimal", "", minimo=0, maximo=100000),
    c("carne_precio", tr("Precio del kilo de carne"), "decimal", _EUROS, minimo=0, maximo=100000),
    c("estiercol", tr("Kilos de estiércol al día por adulto"), "decimal", "", minimo=0, maximo=1000),
    c("cria_pct", tr("Probabilidad diaria de quedarse preñada"), "decimal", tr("Por ciento, con al menos los adultos mínimos, sanos, bien comidos y en su época."), minimo=0, maximo=100, defecto=5),
    c("crias_parto", tr("Crías de un parto"), "entero", tr("Más o menos un 30 por ciento si es de camada: la vaca, una; la cerda, unas diez."), minimo=1, maximo=100, defecto=1),
    c("cria_min", tr("Adultos mínimos para criar"), "entero", "", minimo=1, maximo=100, defecto=2),
    c("cria_temporada", tr("Estaciones en las que se queda preñada"), "textos", tr("Primavera, verano, otoño, invierno. Vacío: todo el año.")),
    c("gestacion_dias", tr("Días que dura la preñez en la vida real"), "entero", tr("Se pasan al año del juego: la vaca, 283; la oveja y la cabra, 150; la cerda, 114; la gallina incuba 21."),
      minimo=1, maximo=1000, defecto=150),
    c("madurez_meses", tr("Meses que tarda una cría en hacerse adulta en la vida real"), "decimal", tr("Se pasan al año del juego."), minimo=0.1, maximo=120, defecto=12),
    c("sonido", tr("Cómo suena"), "ref", ref="sonido"),
    c("piel", tr("Clave de su piel"), ayuda=tr("piel_vaca, piel_oveja... Vacío si no se aprovecha. Es lo que piden las recetas del obrador para curtirla."), grupo=tr("Lo que se aprovecha")),
    c("piel_uno", tr("Una piel"), ayuda=tr("una piel de vaca."), grupo=tr("Lo que se aprovecha")),
    c("piel_varios", tr("Varias pieles"), ayuda=tr("Con el hueco {n}: {n} pieles de vaca."), grupo=tr("Lo que se aprovecha")),
    c("piel_precio", tr("Lo que paga el tratante por una piel"), "decimal", _EUROS, minimo=0, maximo=100000, grupo=tr("Lo que se aprovecha")),
    c("sebo_pct", tr("Sebo que sale al despiezar"), "decimal", tr("Por ciento de los kilos de carne. Cero si no da sebo."), minimo=0, maximo=50, grupo=tr("Lo que se aprovecha")),
    c("plumas_kg", tr("Kilos de plumas al sacrificar"), "decimal", tr("Las aves. Cero si no tiene."), minimo=0, maximo=100, grupo=tr("Lo que se aprovecha")),
    c("pieza", tr("Clave de la pieza que se aparta al sacrificar"), ayuda=tr("pernil_cerdo: los perniles para curar jamones. Vacío si no tiene."), grupo=tr("Lo que se aprovecha")),
    c("pieza_n", tr("Piezas de cada animal"), "entero", tr("El cerdo, dos perniles."), minimo=0, maximo=100, grupo=tr("Lo que se aprovecha")),
    c("pieza_kg", tr("Kilos de carne de cada pieza"), "decimal", tr("Se quitan de la carne del animal."), minimo=0, maximo=1000, grupo=tr("Lo que se aprovecha")),
    c("pieza_uno", tr("Una pieza"), ayuda=tr("un pernil de cerdo."), grupo=tr("Lo que se aprovecha")),
    c("pieza_varios", tr("Varias piezas"), ayuda=tr("Con el hueco {n}: {n} perniles de cerdo."), grupo=tr("Lo que se aprovecha")),
]

ESQUEMAS = {
    "ajuste_ganaderia": {"titulo": tr("Ganadería: números y frases"), "campos": _campos(ganaderia.AJ, _NUM_GANADERIA)},
    "ajuste_ganado_aprovecha": {"titulo": tr("Aprovechar el ganado: números y frases"), "campos": _campos(ganado_aprovecha.AJ, _NUM_APROVECHA)},
    "ajuste_apicultura": {"titulo": tr("Las colmenas: números y frases"), "campos": _campos(apicultura.AJ, _NUM_APICULTURA)},
    "ajuste_riesgos_campo": {"titulo": tr("Los riesgos del campo: números y frases"), "campos": _campos(riesgos_campo.AJ, _NUM_RIESGOS)},
    "ajuste_campo_vida": {"titulo": tr("Vida rural y casas rurales: números y frases"), "campos": _campos(campo_vida.AJ, _NUM_VIDA)},
    "ajuste_campo_conflictos": {"titulo": tr("Cuatreros, jabalíes y robo de ganado: números y frases"), "campos": _campos(campo_conflictos.AJ, _NUM_CONFLICTOS)},
    "ajuste_campo_crimen": {"titulo": tr("Delitos del campo: números y frases"), "campos": _campos(campo_crimen.AJ, _NUM_CRIMEN)},
    "especie_ganaderia": {"titulo": tr("Especie de ganado"), "resumen": lambda d: tr("{n} ({i})").format(n=d.get("nombre", "?"), i=d.get("id", "?")), "campos": _ESPECIE},
    "enfermedad_ganado": {"titulo": tr("Enfermedad del ganado"), "resumen": lambda d: tr("{n} ({i})").format(n=d.get("nombre", "?"), i=d.get("id", "?")), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Una palabra en minúscula: fiebre_aftosa, mastitis...")),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Sin artículo, como sale en los avisos: «Un brote de mastitis entre tus vacas».")),
        c("especies", tr("Especies a las que afecta"), "textos", tr("Un identificador de especie por línea.")),
        c("prod", tr("Lo que da el animal enfermo"), "decimal", tr("De 0 a 1: con 0,35 da el 35 por ciento."), minimo=0, maximo=1, defecto=0.5),
        c("muerte", tr("Probabilidad diaria de muerte"), "decimal", tr("Por ciento mientras dura el brote."), minimo=0, maximo=100, defecto=6),
        c("dias", tr("Días que dura el brote"), "entero", _DIAS, minimo=1, maximo=365, defecto=4),
        c("contagio", tr("Probabilidad diaria de contagiar a otro animal"), "decimal", _PCT, minimo=0, maximo=100, defecto=25),
    ]},
    "sabotaje_campo": {"titulo": tr("Encargo de sabotaje del campo"), "resumen": lambda d: tr("{n} ({i})").format(n=d.get("nombre", "?"), i=d.get("id", "?")), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Una palabra en minúscula: riego, pajar...")),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Lo que se elige en el menú: «Cortar el riego de una finca rival».")),
        c("ayuda", tr("Ayuda"), ayuda=tr("Lo que se dice con F1 en el menú.")),
        c("hecho", tr("Frase al hacerlo"), req=True, ayuda=tr("Frase entera. Huecos: {con} (« con tu gente», si la tienes) y {euros}.")),
        c("pago", tr("Lo que paga el cacique"), "entero", tr("En euros, en negro. Sube o baja un poco cada vez."), minimo=0, maximo=1000000, defecto=200),
        c("riesgo", tr("Fuerza de los que vigilan"), "decimal", tr("Contra tu puntería, tu arma y tu gente."), minimo=0, maximo=20, defecto=2),
        c("horas", tr("Horas que lleva"), "decimal", _HORAS, minimo=0, maximo=24, defecto=3),
        c("busqueda", tr("Búsqueda si te pillan o te ven"), "entero", tr("Puntos de búsqueda de la denuncia."), minimo=0, maximo=10, defecto=2),
        c("delito", tr("Delito"), ayuda=tr("Cómo se llama en tus antecedentes y en la denuncia: daños en una finca, incendio provocado...")),
        c("sonido", tr("Cómo suena"), "ref", ref="sonido"),
    ]},
    "golpe_campo": {"titulo": tr("Golpe del campo por tu cuenta"), "resumen": lambda d: tr("{n} ({i})").format(n=d.get("nombre", "?"), i=d.get("id", "?")), "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Una palabra en minúscula: robo_gasoil, tala_ilegal...")),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Lo que se elige en Los golpes del campo, en la cooperativa.")),
        c("ayuda", tr("Ayuda"), ayuda=tr("Lo que se dice con F1 en el menú.")),
        c("hecho", tr("Frase si sale bien"), req=True, ayuda=tr("Frase entera. Hueco: {euros}. [o|a] cambia con tu protagonista.")),
        c("pillado", tr("Frase si te pillan"), req=True, ayuda=tr("Frase entera; detrás se dice la multa.")),
        c("botin_min", tr("Lo que sacas como poco"), "entero", tr("En euros, en negro."), minimo=0, maximo=1000000, defecto=100),
        c("botin_max", tr("Lo que sacas como mucho"), "entero", tr("En euros, en negro."), minimo=0, maximo=1000000, defecto=200),
        c("riesgo", tr("Probabilidad de que te pillen"), "decimal", tr("Por ciento; la mitad en suave y más en realista."), minimo=0, maximo=100, defecto=20),
        c("multa", tr("Multa si te pillan"), "entero", tr("En euros, del banco. Mejor que sea varias veces lo que se saca: si no, sale a cuenta."), minimo=0, maximo=1000000, defecto=500),
        c("busqueda", tr("Búsqueda si te pillan"), "entero", tr("Puntos de búsqueda de la denuncia."), minimo=0, maximo=10, defecto=2),
        c("delito", tr("Delito"), ayuda=tr("Cómo se llama en tus antecedentes y en la denuncia: robo de gasóleo, tala ilegal...")),
        c("horas", tr("Horas que lleva"), "decimal", _HORAS, minimo=0, maximo=24, defecto=3),
        c("cada", tr("Días hasta poder repetirlo"), "entero", _DIAS, minimo=1, maximo=365, defecto=7),
        c("sonido", tr("Cómo suena"), "ref", ref="sonido"),
    ]},
}
SECCIONES = [("ganaderia", tr("Ganadería: números y frases"), "ajuste_ganaderia"),
             ("especies_ganaderia", tr("Ganadería: especies"), "especie_ganaderia"),
             ("enfermedades_ganado", tr("Ganadería: enfermedades"), "enfermedad_ganado"),
             ("ganado_aprovecha", tr("Aprovechar el ganado: números y frases"), "ajuste_ganado_aprovecha"),
             ("apicultura", tr("Las colmenas: números y frases"), "ajuste_apicultura"),
             ("riesgos_campo", tr("Los riesgos del campo: números y frases"), "ajuste_riesgos_campo"),
             ("campo_vida", tr("Vida rural y casas rurales: números y frases"), "ajuste_campo_vida"),
             ("campo_conflictos", tr("Cuatreros, jabalíes y robo de ganado: números y frases"), "ajuste_campo_conflictos"),
             ("campo_crimen", tr("Delitos del campo: números y frases"), "ajuste_campo_crimen"),
             ("sabotajes_campo", tr("Delitos del campo: encargos de sabotaje"), "sabotaje_campo"),
             ("delitos_campo", tr("Delitos del campo: los golpes por tu cuenta"), "golpe_campo")]


CAMPO_POLINIZACION = c("polinizacion", tr("Cuánto le importan las abejas"), "entero",
                       tr("De 0 a 100: lo que suben su cosecha tus colmenas sanas. El almendro, el cerezo o el melón, 100; el melocotonero, 70; el girasol, 50; "
                          "las habas, 40; el tomate, 10; el trigo, el olivo, la vid y lo que se coge antes de florecer, 0."), minimo=0, maximo=100, defecto=0)
CAMPOS_RECETA = [c("crudo_uno", tr("Lo que gasta, si no se pesa: uno"), ayuda=tr("Para las pieles y los perniles: una piel de vaca. Vacío si se pesa en kilos.")),
                 c("crudo_varios", tr("Lo que gasta, si no se pesa: varios"), ayuda=tr("Con el hueco {n}: {n} pieles de vaca. Vacío si se pesa en kilos."))]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    for clave in ("cultivo", "hortaliza", "frutal"):
        campos = esquemas.get(clave, {}).get("campos")
        if campos is not None and not any(x["k"] == "polinizacion" for x in campos):
            campos.append(dict(CAMPO_POLINIZACION))
    campos = esquemas.get("receta_obrador", {}).get("campos")
    if campos is not None:
        campos += [dict(x) for x in CAMPOS_RECETA if not any(y["k"] == x["k"] for y in campos)]
    pos = next((k for k, x in enumerate(secciones) if x[0] == "mundo_vida"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
