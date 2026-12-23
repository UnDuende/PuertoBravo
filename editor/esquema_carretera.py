"""Esquema del editor para las carreteras entre localidades, los tráileres y el parque de rampas (issues 156 y 166;
data/datos/carreteras.json; juego/carretera.py, juego/carretera_viaje.py, juego/carretera_a_pie.py y juego/parque_rampas.py):
los números y las frases, los tipos de tramo, las carreteras con sus tramos y paradas, los sucesos, las cargas, las rampas
del parque, lo que se encuentra a pie junto a la carretera, y el contrabando: la mercancía que las bandas esconden en el
tráiler o mueven por avión, los retenes y las trastiendas (juego/contrabando_pesado.py).
Añade además a la ficha de los vehículos las marcas «tráiler» y «solo sin conexión», y deja ver la clase especial de un
monumento (la central de cargas y el parque de rampas)."""
from juego.i18n import tr
from juego import carretera, carretera_a_pie, carretera_entorno, contrabando_pesado, parque_rampas


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_G_VIAJE = tr("El viaje")
_G_FIS = tr("Cómo va el vehículo")
_G_TRA = tr("Tráfico y sucesos")
_G_PAR = tr("Paradas")
_G_TRL = tr("El tráiler")
_G_PAGA = tr("La paga")
_G_MUL = tr("Básculas y multas")
_G_CARGA = tr("La carga")
_G_PRQ = tr("El parque")
_G_PIL = tr("El piloto y el freno motor")
_G_VEN = tr("Las ventanillas")
_G_TRY = tr("Como un viaje, sin conducir")
_G_PIE = tr("A pie")
_G_PSON = tr("Lo que se oye a pie")
_G_PMUL = tr("La multa por dejar el vehículo")
_PCT = tr("Por ciento, de 0 a 100.")

# clave: (etiqueta, grupo, ayuda, mínimo, máximo)
_NUM_CARRETERA = {
    "compresion": (tr("Segundos de carretera por cada segundo de juego"), _G_VIAJE, tr("Con 8, un kilómetro a cien por hora se hace en cuatro segundos y medio."), 1, 60),
    "acelerado": (tr("Cuánto acelera el viaje la N"), _G_VIAJE, tr("Multiplicador, con el piloto automático."), 1, 20),
    "largo_larga": (tr("Kilómetros por cada kilómetro del mapa, con carreteras largas"), _G_VIAJE, "", 1, 10),
    "largo_muy_larga": (tr("Kilómetros por cada kilómetro del mapa, con carreteras muy largas"), _G_VIAJE, "", 1, 10),
    "acel_base": (tr("Aceleración en carretera"), _G_FIS, tr("Por la del vehículo: 0,35 es la de serie."), 0.01, 5),
    "freno_base": (tr("Frenada en carretera"), _G_FIS, tr("Por la del vehículo."), 0.01, 5),
    "roce": (tr("Lo que frena sin pisar nada"), _G_FIS, tr("Kilómetros por hora por segundo."), 0.1, 20),
    "freno_motor": (tr("Lo que frena el freno motor"), _G_FIS, tr("Kilómetros por hora por segundo, sin calentar los frenos."), 0.1, 20),
    "pendiente_fuerza": (tr("Cuánto se nota la cuesta"), _G_FIS, tr("Por cada punto de pendiente; con carga, más."), 0, 2),
    "ton_ref": (tr("Toneladas que dejan la aceleración y la frenada a la mitad"), _G_FIS, "", 1, 100),
    "firme_factor": (tr("Velocidad máxima en la tierra"), _G_FIS, tr("Multiplicador, salvo los todoterrenos."), 0.1, 1),
    "bache_cada_km": (tr("Kilómetros entre bache y bache en la tierra"), _G_FIS, tr("Con cero, no hay baches."), 0, 20),
    "bache_dano": (tr("Daño de un bache"), _G_FIS, "", 0, 100),
    "calor_sube": (tr("Lo que se calientan los frenos bajando con carga"), _G_FIS, tr("Por segundo frenando; a 100 ya casi no frenan. Con cero, no se calientan."), 0, 100),
    "calor_baja": (tr("Lo que se enfrían por segundo sin frenar"), _G_FIS, "", 0.1, 100),
    "calor_aviso": (tr("Calor de los frenos con el que se avisa"), _G_FIS, tr("De 0 a 100."), 1, 100),
    "calor_fatiga": (tr("Lo que frenan con los frenos fatigados"), _G_FIS, tr("Multiplicador: 0,35 es un tercio."), 0.05, 1),
    "trafico_poco": (tr("Tráfico con poco"), _G_TRA, tr("Multiplicador de la opción."), 0, 5),
    "trafico_mucho": (tr("Tráfico con mucho"), _G_TRA, tr("Multiplicador de la opción."), 0.1, 10),
    "trafico_vista": (tr("Kilómetros a los que se oye un vehículo delante"), _G_TRA, "", 0.05, 2),
    "trafico_aviso": (tr("Kilómetros a los que avisa el pitido"), _G_TRA, "", 0.02, 1),
    "trafico_choque": (tr("Kilómetros a los que ya chocas"), _G_TRA, "", 0.005, 0.2),
    "carril_libre": (tr("Kilómetros libres para cambiar de carril"), _G_TRA, "", 0.005, 0.5),
    "dano_choque": (tr("Daño por cada kilómetro por hora de más al chocar"), _G_TRA, "", 0, 10),
    "dano_frontal": (tr("Daño de un choque de frente"), _G_TRA, "", 1, 500),
    "suceso_cada_km": (tr("Kilómetros entre suceso y suceso"), _G_TRA, tr("Más o menos. Con cero, no hay sucesos."), 0, 200),
    "suceso_aviso": (tr("Kilómetros de aviso de un suceso"), _G_TRA, "", 0.05, 3),
    "aviso_lejos": (tr("Kilómetros a los que se avisa de una parada"), _G_PAR, "", 0.2, 10),
    "aviso_cerca": (tr("Kilómetros del segundo aviso"), _G_PAR, "", 0.05, 3),
    "vel_parada": (tr("Velocidad para entrar en una parada"), _G_PAR, tr("Kilómetros por hora, por el carril derecho."), 5, 120),
    "ventana_parada": (tr("Kilómetros de entrada de una parada"), _G_PAR, "", 0.02, 2),
    "autonomia_km": (tr("Kilómetros que da un depósito lleno"), _G_PAR, tr("Con la opción de combustible; con carga, menos."), 10, 5000),
    "precio_gasoleo": (tr("Precio del litro de gasóleo profesional"), _G_PAR, "", 0, 20),
    "cafe_precio": (tr("Precio de un café"), _G_PAR, "", 0, 100),
    "comida_precio": (tr("Precio de una comida"), _G_PAR, "", 0, 500),
    "descanso_horas": (tr("Horas que pasan al descansar"), _G_PAR, "", 0.1, 12),
    "dormir_horas": (tr("Horas que pasan al dormir en la cabina"), _G_PAR, "", 0.5, 24),
    "animo_mirador": (tr("Ánimo que da un mirador"), _G_PAR, "", 0, 100),
    "animo_descanso": (tr("Ánimo que da un descanso"), _G_PAR, "", 0, 100),
    "fm_sobre": (tr("Por encima de su velocidad con que el piloto pone el freno motor"), _G_PIL, tr("Kilómetros por hora, en las bajadas."), 0.5, 50),
    "fm_bajo": (tr("Por debajo de su velocidad con que el piloto lo quita"), _G_PIL, tr("Kilómetros por hora. Mientras lo lleva, no acelera."), 0.5, 80),
    "piloto_respeta_s": (tr("Segundos que el piloto respeta el freno motor que pones o quitas tú"), _G_PIL,
                         tr("Como mucho hasta que acaba el tramo. Con cero, todo el tramo."), 0, 3600),
    "reductora_vel": (tr("Velocidad de la marcha corta"), _G_PIL, tr("Kilómetros por hora: con el acelerador, ninguna cuesta te deja por debajo."), 1, 60),
    "reductora_acel": (tr("Lo que tira la marcha corta"), _G_PIL, tr("Kilómetros por hora por segundo. Con cero, una cuesta muy dura puede pararte."), 0, 20),
    "arcen_vel": (tr("Velocidad para apartarte al arcén y bajarte"), _G_PIL, tr("Kilómetros por hora, por el carril derecho."), 1, 120),
    "vent_aire": (tr("Volumen del aire con las ventanillas bajadas"), _G_VEN, tr("A toda velocidad. Con cero, no se oye."), 0, 1),
    "vent_rodar": (tr("Cuánto más se oye el camino con las ventanillas bajadas"), _G_VEN, tr("Multiplicador."), 1, 5),
    "vent_trafico": (tr("Cuánto más se oye el tráfico con las ventanillas bajadas"), _G_VEN, tr("Multiplicador."), 1, 5),
    "vent_ambiente": (tr("Volumen del campo con las ventanillas bajadas"), _G_VEN, "", 0, 1),
    "ambiente_cerrado": (tr("Volumen del campo con las ventanillas subidas"), _G_VEN, "", 0, 1),
    "trayecto_ritmo": (tr("Cuántas veces más deprisa pasa el viaje que conduciendo"), _G_TRY,
                       tr("Con 4, el camino se hace en la cuarta parte del tiempo de verdad que al volante; el tiempo del juego que pasa es el mismo. "
                          "Con los viajes reales del tiempo real, no cuenta."), 1, 50),
    "trayecto_aviso_km": (tr("Cada cuántos kilómetros se dicen los kilómetros y el tiempo que queda"), _G_TRY, tr("Con cero, no se dicen solos."), 0, 500),
    "trayecto_cerca_km": (tr("Kilómetros antes del destino a los que se avisa de que ya llegas"), _G_TRY, tr("Con cero, no se avisa."), 0, 50),
    "trayecto_reserva_pct": (tr("Por debajo de qué combustible para el piloto en la gasolinera"), _G_TRY,
                             tr("Por ciento del depósito o de la batería. Con cero, nunca para solo."), 0, 100),
}
_FRASES_CARRETERA = {
    "frases_empieza": (tr("Al empezar el viaje"), "{carretera}, {destino}, {km}, {tramo}"),
    "frases_tramo": (tr("Al empezar un tramo"), "{tramo}, {carriles}, {limite}"),
    "frases_subida": (tr("Empieza una subida"), "{pendiente}, {km}"), "frases_bajada": (tr("Empieza una bajada"), "{pendiente}, {km}"),
    "frases_tierra": (tr("Empieza la tierra"), ""), "frases_asfalto": (tr("Vuelve el asfalto"), ""),
    "frases_parada_lejos": (tr("Primer aviso de una parada"), "{parada}, {km}"), "frases_parada_cerca": (tr("Segundo aviso de una parada"), "{parada}, {vel}"),
    "frases_parada_entras": (tr("Entras en una parada"), "{parada}"), "frases_parada_pasada": (tr("Pasas de largo una parada"), "{parada}"),
    "frases_bascula_abierta": (tr("La báscula está abierta"), ""), "frases_bascula_cerrada": (tr("La báscula está cerrada"), ""),
    "frases_bascula_saltada": (tr("Te saltas una báscula abierta"), ""), "frases_pesaje": (tr("Al pesar"), "{peso}, {maximo}"),
    "frases_pesaje_bien": (tr("Peso en regla"), ""), "frases_pesaje_mal": (tr("Con sobrepeso"), ""), "frases_control": (tr("Te para un control"), ""),
    "frases_trafico_delante": (tr("Alguien más lento delante"), "{que}"), "frases_trafico_bloquea": (tr("No se puede cambiar de carril"), ""),
    "frases_choque_trafico": (tr("Chocas por detrás"), "{que}"), "frases_frontal": (tr("Choque de frente"), "{que}"),
    "frases_frente_aviso": (tr("Viene alguien de frente"), "{que}"), "frases_calor": (tr("Los frenos se calientan"), ""),
    "frases_fatiga": (tr("Los frenos ya casi no frenan"), ""), "frases_frenos_bien": (tr("Los frenos se enfrían"), ""), "frases_bache": (tr("Un bache"), ""),
    "frases_seco": (tr("Sin combustible en la carretera"), ""), "frases_llegas": (tr("Al llegar"), "{km}, {destino}, {hora}"),
    "frases_vuelta": (tr("Al dar la vuelta"), "{origen}"), "frases_mirador": (tr("En un mirador"), ""), "frases_descanso": (tr("Al descansar"), ""),
    "frases_cafe": (tr("Un café"), ""), "frases_comida": (tr("Una comida"), ""), "frases_dormir": (tr("Al dormir en la cabina"), ""),
    "frases_repostar": (tr("Al repostar"), "{litros}, {euros}"),
    "frases_fm_respeta": (tr("Cambias el freno motor con el piloto puesto"), ""),
    "frases_fm_piloto": (tr("El piloto vuelve a llevar el freno motor"), ""),
    "frases_trayecto_empieza": (tr("Como un viaje: al empezar"), "{carretera}, {destino}, {km}, {tiempo}"),
    "frases_trayecto_km": (tr("Como un viaje: los kilómetros y el tiempo que quedan"), "{km}, {falta}, {destino}, {tiempo}"),
    "frases_trayecto_cerca": (tr("Como un viaje: ya casi llegas"), "{destino}, {falta}"),
    "frases_trayecto_parada": (tr("Como un viaje: segundo aviso de una parada"), "{parada}"),
    "frases_trayecto_entra": (tr("Como un viaje: el piloto va a entrar en la parada"), "{parada}"),
    "frases_trayecto_bascula": (tr("Como un viaje: el piloto parará en la báscula abierta"), "{parada}"),
    "frases_trayecto_gasolina": (tr("Como un viaje: el piloto parará a repostar"), "{parada}"),
    "frases_trayecto_hasta": (tr("Como un viaje: Intro te lleva hasta la báscula"), "{parada}"),
    "frases_trayecto_buscado": (tr("Como un viaje: Intro con la policía buscándote"), ""),
    "frases_trayecto_volante": (tr("Como un viaje: tomas el volante"), ""),
    "frases_trayecto_suelta": (tr("Sueltas el volante y sigues como un viaje"), "{tiempo}"),
}
_LISTAS_CARRETERA = {
    "nombres_descanso": (tr("Nombres de áreas de descanso"), tr("Para las carreteras que no están en los datos. Uno por línea.")),
    "nombres_gasolinera": (tr("Nombres de gasolineras para tráileres"), tr("Uno por línea.")),
    "nombres_bascula": (tr("Nombres de básculas"), tr("Uno por línea.")),
    "nombres_mirador": (tr("Nombres de miradores"), tr("Uno por línea.")),
    "nombres_venta": (tr("Nombres de ventas de carretera"), tr("Uno por línea.")),
    "nombres_trafico_coche": (tr("Cómo se dice un coche de la carretera"), tr("Con su artículo: un coche. Uno por línea.")),
    "nombres_trafico_camion": (tr("Cómo se dice un camión de la carretera"), tr("Con su artículo: un camión. Uno por línea.")),
}
_NUM_TRAILER = {
    "trailer_precio": (tr("Precio del tráiler"), _G_TRL, "", 0, 10000000),
    "tara": (tr("Toneladas del tráiler vacío"), _G_TRL, "", 1, 100),
    "peso_max": (tr("Toneladas como mucho, con la carga"), _G_TRL, "", 1, 200),
    "empresa_pct": (tr("Lo que cobras con un tráiler de la empresa"), _G_TRL, _PCT, 0, 100),
    "marcha_atras_cada": (tr("Segundos entre pitido y pitido marcha atrás"), _G_TRL, "", 0.2, 5),
    "radio_entrega": (tr("Metros del destino para descargar"), _G_TRL, "", 3, 100),
    "carga_minutos": (tr("Minutos que se tarda en cargar"), _G_TRL, "", 0, 600),
    "ofertas": (tr("Encargos que ofrece cada central al día"), _G_TRL, "", 1, 20),
    "cancelar_multa": (tr("Lo que cuesta anular un encargo"), _G_TRL, "", 0, 100000),
    "paga_km": (tr("Euros por kilómetro"), _G_PAGA, "", 0.1, 1000),
    "paga_ton": (tr("Paga de más por tonelada"), _G_PAGA, tr("0,03 es un 3 por ciento más por cada tonelada."), 0, 1),
    "fragil_paga": (tr("Paga de la carga frágil"), _G_PAGA, tr("Multiplicador."), 0.1, 10),
    "refrigerada_paga": (tr("Paga de la refrigerada"), _G_PAGA, tr("Multiplicador."), 0.1, 10),
    "peligrosa_paga": (tr("Paga de la peligrosa"), _G_PAGA, tr("Multiplicador."), 0.1, 10),
    "sobrepeso_paga": (tr("Paga con sobrepeso"), _G_PAGA, tr("Multiplicador."), 0.1, 10),
    "sobrepeso_pct": (tr("Probabilidad de que una carga normal vaya con sobrepeso"), _G_PAGA, _PCT, 0, 100),
    "bascula_abierta_pct": (tr("Probabilidad de que una báscula esté abierta"), _G_MUL, tr("Cada día. Por ciento, de 0 a 100."), 0, 100),
    "multa_sobrepeso": (tr("Multa por sobrepeso"), _G_MUL, "", 0, 100000), "puntos_sobrepeso": (tr("Puntos del carné por sobrepeso"), _G_MUL, "", 0, 15),
    "multa_bascula": (tr("Multa por saltarse una báscula"), _G_MUL, "", 0, 100000), "puntos_bascula": (tr("Puntos del carné por saltársela"), _G_MUL, "", 0, 15),
    "control_pct": (tr("Probabilidad de un control tras saltarte una báscula"), _G_MUL, _PCT, 0, 100),
    "multa_vertido": (tr("Multa por derramar una carga peligrosa"), _G_MUL, "", 0, 1000000),
    "frio_horas_extra": (tr("Horas de margen de la carga refrigerada"), _G_CARGA, tr("Además de lo que se tarda a sesenta por hora."), 0, 100),
    "frio_pct_hora": (tr("Lo que se estropea por hora fuera de plazo"), _G_CARGA, _PCT, 0, 100),
    "fragil_golpe": (tr("Lo que se rompe la frágil por punto de daño"), _G_CARGA, "", 0, 10),
    "fragil_bache": (tr("Lo que se rompe la frágil en un bache"), _G_CARGA, "", 0, 100),
    "fragil_frenazo": (tr("Lo que se rompe la frágil por segundo de frenazo"), _G_CARGA, tr("Frenando a más de sesenta."), 0, 100),
    "peligrosa_umbral": (tr("Salud del tráiler con la que se derrama la peligrosa"), _G_CARGA, tr("Por ciento de su resistencia."), 0, 100),
}
_FRASES_TRAILER = {
    "frases_compra": (tr("Al comprar el tráiler"), "{nombre}"), "frases_empresa": (tr("Con un tráiler de la empresa"), ""),
    "frases_carga": (tr("Al cargar"), "{carga}, {ton}, {destino}"), "frases_entrega": (tr("Al descargar"), "{destino}, {euros}"),
    "frases_entrega_dano": (tr("Si la carga llega dañada"), "{estado}"), "frases_cerca_destino": (tr("Cerca del destino"), "{destino}"),
    "frases_fragil_rota": (tr("Se rompe algo frágil"), ""), "frases_fria_mal": (tr("Se pasa el plazo del frío"), ""),
    "frases_peligrosa": (tr("Se derrama la peligrosa"), ""), "frases_cancela": (tr("Al anular"), "{euros}"),
    "frases_sin_trailer": (tr("Sin tráiler"), ""), "frases_explica": (tr("Cómo funcionan los encargos"), ""),
}
_NUM_PARQUE = {
    "tanda_segundos": (tr("Segundos de una tanda"), _G_PRQ, "", 10, 3600),
    "premio_salto": (tr("Euros por salto limpio en la tanda"), _G_PRQ, "", 0, 100000),
    "premio_record": (tr("Premio por batir tu récord"), _G_PRQ, "", 0, 1000000),
    "entrada": (tr("Precio de la entrada"), _G_PRQ, "", 0, 100000),
}
_FRASES_PARQUE = {
    "frases_entrar": (tr("Al entrar"), ""), "frases_tanda": (tr("Empieza la tanda"), "{segundos}"), "frases_tanda_salto": (tr("Un salto en la tanda"), "{n}"),
    "frases_tanda_fin": (tr("Acaba la tanda"), "{n}, {euros}"), "frases_record": (tr("Récord nuevo"), "{antes}, {euros}"), "frases_salir": (tr("Al salir"), ""),
}
_NUM_PIE = {
    "paso_m": (tr("Metros de cada paso"), _G_PIE, "", 0.3, 10),
    "paso_s": (tr("Segundos entre paso y paso con la flecha mantenida"), _G_PIE, "", 0.1, 3),
    "andar_ms": (tr("Metros por segundo al volver andando con Escape"), _G_PIE, "", 0.3, 10),
    "lejos_max": (tr("Metros que te puedes alejar del vehículo"), _G_PIE, "", 20, 3000),
    "calzada_m": (tr("Metros del arcén hasta la calzada"), _G_PIE, tr("Más allá, a la izquierda, no se pasa."), 0.5, 10),
    "subir_m": (tr("Metros del vehículo para subir sin volver andando"), _G_PIE, "", 1, 50),
    "tocar_m": (tr("Metros para estar junto a una cosa"), _G_PIE, tr("Intro la usa."), 1, 50),
    "cerca_m": (tr("Metros a los que Intro dice lo que hay"), _G_PIE, "", 5, 500),
    "hallazgos_n": (tr("Cosas que hay en cada parada"), _G_PIE, tr("Elegidas al azar entre las del tramo. Con cero, ninguna."), 0, 20),
    "compresion": (tr("Segundos del mundo por cada segundo a pie"), _G_PIE, tr("Con los viajes reales, uno."), 0, 60),
    "oir_m": (tr("Metros a los que se oye algo"), _G_PSON, "", 10, 3000),
    "ref_m": (tr("Metros a los que un sonido ya baja a la mitad"), _G_PSON, "", 1, 200),
    "vol_motor": (tr("Volumen del motor al ralentí"), _G_PSON, "", 0.01, 1),
    "vol_emergencia": (tr("Volumen de las luces de emergencia"), _G_PSON, tr("El faro para volver."), 0.01, 1),
    "vol_ambiente": (tr("Volumen del ambiente del tramo"), _G_PSON, "", 0, 1),
    "vol_hallazgo": (tr("Volumen de lo que hay por ahí"), _G_PSON, "", 0, 1),
    "llamada_s": (tr("Segundos entre llamada y llamada de un animal"), _G_PSON, tr("Para los sonidos que no son un bucle."), 0.5, 120),
    "trafico_cada_s": (tr("Segundos entre vehículo y vehículo que pasa"), _G_PSON, tr("Más o menos, con el tráfico del tramo y el de la opción."), 1, 600),
    "trafico_vol": (tr("Volumen del tráfico que pasa"), _G_PSON, "", 0, 1),
    "multa": (tr("Multa por dejar el vehículo mal parado"), _G_PMUL, "", 0, 100000),
    "multa_metros": (tr("Metros del vehículo a partir de los que te pueden multar"), _G_PMUL, "", 5, 3000),
    "multa_minutos": (tr("Minutos del mundo fuera a partir de los que te pueden multar"), _G_PMUL, "", 0, 1440),
    "multa_pct": (tr("Probabilidad de la multa"), _G_PMUL, tr("Una vez por parada. Por ciento, de 0 a 100."), 0, 100),
}
_FRASES_PIE = {
    "frases_bajas": (tr("Al bajarte"), "{km}"), "frases_paisaje": (tr("El paisaje, si el tramo no dice el suyo"), ""),
    "frases_vuelves": (tr("Al subir"), "{km}"), "frases_vuelves_andando": (tr("Al volver andando"), "{metros}"),
    "frases_calzada": (tr("No se cruza la calzada"), ""), "frases_lejos": (tr("No te alejas más"), ""),
    "frases_llegas": (tr("Llegas junto a una cosa"), "{nombre}"), "frases_nada": (tr("No hay nada a mano"), "{nombre}, {metros}, {hacia}"),
    "frases_nada_todo": (tr("Ya no queda nada"), ""), "frases_vehiculo": (tr("Dónde está el vehículo"), "{metros}, {hacia}"),
    "frases_junto_vehiculo": (tr("Junto al vehículo"), ""), "frases_ya_usado": (tr("Una cosa ya usada"), "{desc}"),
    "frases_multa": (tr("La multa"), ""), "frases_sin": (tr("Con la opción quitada"), ""),
    "frases_arcen_lejos": (tr("Vas demasiado deprisa o no vas por la derecha"), "{vel}"),
    "frases_arcen_pide": (tr("Le pides al piloto que se aparte"), ""), "frases_arcen_anula": (tr("Se lo vuelves a pedir: sigue"), ""),
}
_LISTAS_PIE = {
    "sonidos_paso_campo": (tr("Sonidos de los pasos en el campo"), tr("Nombres de sonido, uno por línea; se van turnando.")),
    "sonidos_paso_tierra": (tr("Sonidos de los pasos junto a un camino de tierra"), tr("Nombres de sonido, uno por línea.")),
    "sonidos_paso_arcen": (tr("Sonidos de los pasos en el arcén"), tr("Nombres de sonido, uno por línea.")),
    "ambiente_noche": (tr("Ambiente de noche"), tr("El nombre de un sonido en bucle: de noche suena en lugar del ambiente del tramo.")),
}
_G_ENT = tr("Avisar con tiempo")
_G_PN = tr("Los pasos a nivel")
_G_CRU = tr("Los cruces")
_G_ESP = tr("Saltárselos")
_G_CIE = tr("El tiempo y la noche")
_G_FRE = tr("Los que vienen de frente")
_G_VOL = tr("Volúmenes")
_NUM_VIDA = {
    "aviso_km": (tr("Kilómetros a los que se avisa de un paso a nivel o un cruce, como poco"), _G_ENT, tr("Si corres o pesas más, se avisa antes."), 0.2, 10),
    "aviso_frenada": (tr("Veces la frenada que se da de aviso"), _G_ENT, tr("Con uno, lo justo para parar con el pedal a fondo."), 1, 10),
    "reaccion_s": (tr("Segundos de más para oír el aviso y reaccionar"), _G_ENT, "", 0, 30),
    "suceso_reaccion_s": (tr("Y en los sucesos de la carretera"), _G_ENT, tr("Unas obras, un animal."), 0, 30),
    "linea_km": (tr("Kilómetros antes de la línea en que vale haber parado"), _G_ENT, tr("Son kilómetros de la carretera, que pasan deprisa."), 0.02, 2),
    "parado_vel": (tr("Kilómetros por hora por debajo de los que cuenta como parar"), _G_ENT, "", 0.5, 30),
    "separacion_km": (tr("Kilómetros entre una cosa y otra, como poco"), _G_ENT, "", 0.2, 20),
    "mucha_cada_km": (tr("Con «muchos», una cosa más cada tantos kilómetros"), _G_ENT, tr("Con cero, ninguna más."), 0, 200),
    "paso_tren_pct": (tr("Probabilidad de que venga un tren"), _G_PN, _PCT, 0, 100),
    "tren_llega_min": (tr("Segundos que tarda el tren desde que baja la barrera, como poco"), _G_PN, "", 2, 120),
    "tren_llega_max": (tr("Y como mucho"), _G_PN, "", 2, 300),
    "tren_pasa_s": (tr("Segundos que tarda en pasar"), _G_PN, "", 1, 60),
    "cruce_coches_min": (tr("Coches que pasan antes de un hueco, como poco"), _G_CRU, "", 1, 50),
    "cruce_coches_max": (tr("Y como mucho"), _G_CRU, "", 1, 50),
    "cruce_cada_s": (tr("Segundos entre coche y coche"), _G_CRU, "", 0.3, 30),
    "cruce_hueco_s": (tr("Segundos que dura el hueco"), _G_CRU, tr("Si ya has arrancado, te espera."), 2, 120),
    "cruce_oir_s": (tr("Segundos que se oye llegar un coche"), _G_CRU, "", 0.5, 20),
    "cruce_peligro_s": (tr("Segundos antes y después de pasar un coche en que chocas con él"), _G_CRU, "", 0.1, 5),
    "multa_barrera": (tr("Multa por saltarte la barrera"), _G_ESP, "", 0, 100000),
    "puntos_barrera": (tr("Puntos del carné por la barrera"), _G_ESP, "", 0, 12),
    "multa_stop": (tr("Multa por no parar en un cruce"), _G_ESP, "", 0, 100000),
    "puntos_stop": (tr("Puntos del carné por el cruce"), _G_ESP, "", 0, 12),
    "dano_barrera": (tr("Daño al llevarte la barrera"), _G_ESP, "", 0, 1000),
    "dano_tren": (tr("Daño del golpe con el tren"), _G_ESP, "", 0, 1000),
    "dano_cruce": (tr("Daño del golpe en un cruce"), _G_ESP, "", 0, 1000),
    "cambia_tiempo_pct": (tr("Probabilidad de que empiece o deje de llover en cada tramo"), _G_CIE, _PCT, 0, 100),
    "trueno_min_s": (tr("Segundos entre truenos, como poco"), _G_CIE, "", 2, 600),
    "trueno_max_s": (tr("Y como mucho"), _G_CIE, "", 2, 1200),
    "frente_poco": (tr("Tráfico de frente con «poco»"), _G_FRE, tr("Uno es lo normal."), 0.05, 1),
    "frente_mucho": (tr("Tráfico de frente con «mucho»"), _G_FRE, tr("Uno es lo normal."), 1, 20),
    "frente_autovia_s": (tr("Los que se oyen por segundo al otro lado de una autovía"), _G_FRE, tr("Multiplica al tráfico del tramo."), 0, 5),
    "autobus_pct": (tr("De los que no son camiones, cuántos son autobuses"), _G_FRE, _PCT, 0, 100),
    "moto_pct": (tr("Y cuántos son motos"), _G_FRE, _PCT, 0, 100),
    "vol_agua": (tr("El agua bajo un puente"), _G_VOL, "", 0, 1), "vol_tunel": (tr("El túnel"), _G_VOL, "", 0, 1),
    "vol_lluvia": (tr("La lluvia con las ventanillas bajadas"), _G_VOL, "", 0, 1), "vol_lluvia_cabina": (tr("La lluvia con las ventanillas subidas"), _G_VOL, "", 0, 1),
    "vol_limpia": (tr("El limpiaparabrisas"), _G_VOL, "", 0, 1), "vol_noche": (tr("La noche"), _G_VOL, "", 0, 1),
    "vol_tiempo": (tr("El tiempo especial: niebla, viento"), _G_VOL, "", 0, 1), "vol_campana": (tr("La campana del paso a nivel"), _G_VOL, "", 0, 1),
    "vol_tren": (tr("El tren que cruza"), _G_VOL, "", 0, 1), "vol_cruce": (tr("Los coches del cruce"), _G_VOL, "", 0, 1),
    "vol_frente": (tr("Los que vienen de frente"), _G_VOL, "", 0, 1), "vol_frente_autovia": (tr("Los del otro lado de la autovía"), _G_VOL, "", 0, 1),
}
_FRASES_VIDA = {
    "frases_puente": (tr("Al cruzar un puente"), "{nombre}, {km}"), "frases_tunel": (tr("Al entrar en un túnel"), "{nombre}, {km}"), "frases_tunel_sale": (tr("Al salir del túnel"), ""),
    "frases_paso_libre": (tr("Un paso a nivel sin tren"), "{nombre}, {km}"), "frases_paso_cerrado": (tr("Bajan las barreras y conduces tú"), "{nombre}, {km}"),
    "frases_paso_piloto": (tr("Bajan las barreras y va el piloto"), "{nombre}, {km}"), "frases_paso_espera": (tr("Paras ante la barrera"), ""),
    "frases_paso_tren": (tr("Llega el tren"), ""), "frases_paso_sube": (tr("Suben las barreras"), ""), "frases_paso_barrera": (tr("Te llevas la barrera"), ""),
    "frases_paso_choque": (tr("Te golpea el tren"), ""), "frases_cruce": (tr("Un cruce y conduces tú"), "{nombre}, {km}"),
    "frases_cruce_piloto": (tr("Un cruce y va el piloto"), "{nombre}, {km}"), "frases_cruce_linea": (tr("Paras en la línea"), ""), "frases_cruce_hueco": (tr("Hay hueco"), ""),
    "frases_cruce_cierra": (tr("Se acaba el hueco"), ""), "frases_cruce_choque": (tr("Chocas en el cruce"), ""), "frases_para_solo": (tr("Con «suave», se para solo"), ""),
    "frases_lejos": (tr("Has parado antes de tiempo"), "{metros}"), "frases_sin_arcen": (tr("No hay arcén donde apartarse"), "{nombre}"), "frases_llueve": (tr("Empieza a llover"), ""),
    "frases_escampa": (tr("Deja de llover"), ""), "frases_anochece": (tr("Se hace de noche"), ""), "frases_amanece": (tr("Se hace de día"), ""),
}
_UNO = tr("Con su artículo, uno por línea.")
_LISTAS_VIDA = {
    "nombres_puente": (tr("Nombres de los puentes de más"), _UNO), "nombres_tunel": (tr("Nombres de los túneles de más"), _UNO),
    "nombres_paso_nivel": (tr("Nombres de los pasos a nivel de más"), _UNO), "nombres_cruce": (tr("Nombres de los cruces de más"), _UNO),
    "nombres_autobus": (tr("Cómo se dice un autobús que viene de frente"), _UNO), "nombres_moto": (tr("Cómo se dice una moto que viene de frente"), _UNO),
}
_ELEMENTOS = [("puente", tr("Puente: se oye el agua")), ("tunel", tr("Túnel: retumba y calla la lluvia")), ("paso_nivel", tr("Paso a nivel: a veces pasa un tren y hay que esperar")),
              ("cruce", tr("Cruce: hay que parar y salir cuando hay hueco"))]
_MOMENTOS = [("", tr("A cualquier hora")), ("dia", tr("Solo de día")), ("noche", tr("Solo de noche"))]
_G_CES = tr("Esconder mercancía")
_G_RET = tr("Los retenes")
_G_PIL2 = tr("Si te pillan o huyes")
_G_BAN = tr("La confianza de las bandas")
_G_AVI = tr("Los cargamentos por avión")
_G_TRA2 = tr("Las trastiendas")
_NUM_CONTRABANDO = {
    "ofertas": (tr("Mercancías que ofrecen las bandas en cada central al día"), _G_CES, "", 1, 20),
    "esconder_minutos": (tr("Minutos que se tarda en esconderla"), _G_CES, "", 0, 600),
    "reten_pct": (tr("Probabilidad de un retén en un viaje con algo escondido"), _G_RET, _PCT, 0, 100),
    "blandos_reten_pct": (tr("Retenes con la opción blandos"), _G_RET, tr("Por ciento de la probabilidad de serie."), 0, 500),
    "duros_reten_pct": (tr("Retenes con la opción duros"), _G_RET, tr("Por ciento de la probabilidad de serie."), 0, 500),
    "blandos_duro_pct": (tr("Retenes difíciles con la opción blandos"), _G_RET, tr("Por ciento de lo que salen los que piden más o no aceptan dinero."), 0, 1000),
    "duros_duro_pct": (tr("Retenes difíciles con la opción duros"), _G_RET, tr("Por ciento de lo que salen los que piden más o no aceptan dinero."), 0, 1000),
    "sospecha_factor": (tr("Cuánto pesa la sospecha de la mercancía"), _G_RET, tr("Con 1, una mercancía con sospecha 50 hace los retenes difíciles un 50 por ciento más probables."), 0, 10),
    "sospecha_pide_pct": (tr("Lo que pide el agente que nota algo raro"), _G_RET, tr("Por ciento del soborno de su retén."), 100, 2000),
    "regateo_pct": (tr("Probabilidad de que acepte lo de siempre"), _G_RET, _PCT, 0, 100),
    "registro_pct": (tr("Probabilidad de que lo encuentren si solo enseñas los papeles"), _G_RET, _PCT, 0, 100),
    "registro_sospecha_pct": (tr("Probabilidad de que lo encuentren al abrir la caja"), _G_RET, _PCT, 0, 100),
    "registro_control_pct": (tr("Probabilidad de que lo encuentre el control de la báscula"), _G_RET, _PCT, 0, 100),
    "saltar_pct": (tr("Probabilidad de pasar al saltarte el retén"), _G_PIL2, _PCT, 0, 100),
    "saltar_busqueda": (tr("Nivel de búsqueda al saltártelo"), _G_PIL2, "", 0, 5),
    "saltar_dano": (tr("Daño del tráiler al saltártelo"), _G_PIL2, "", 0, 500),
    "pillado_multa": (tr("Multa si encuentran la mercancía"), _G_PIL2, "", 0, 1000000),
    "pillado_gravedad": (tr("Gravedad del antecedente"), _G_PIL2, tr("De 0 a 5. Por avión, uno más."), 0, 5),
    "pillado_prestigio": (tr("Prestigio que pierdes entre los vecinos"), _G_PIL2, "", 0, 100),
    "abandonar_horas": (tr("Horas andando al abandonar el tráiler"), _G_PIL2, "", 0, 48),
    "abandonar_busqueda": (tr("Nivel de búsqueda al abandonarlo"), _G_PIL2, "", 0, 5),
    "rep_entrega": (tr("Confianza que gana la banda al entregar"), _G_BAN, tr("De -100 a 100 es lo que va de enemigos a aliados."), 0, 100),
    "rep_minima": (tr("Confianza por debajo de la que la banda no te da nada"), _G_BAN, "", -100, 100),
    "rep_perdida": (tr("Confianza que pierde al perder su mercancía"), _G_BAN, "", 0, 100),
    "rep_perdida_mil": (tr("Confianza que pierde además por cada mil euros perdidos"), _G_BAN, "", 0, 100),
    "deuda_pct": (tr("Lo que te reclama de lo perdido"), _G_BAN, _PCT, 0, 100),
    "rep_saldar": (tr("Confianza que recupera al pagarle la deuda"), _G_BAN, "", 0, 100),
    "avion_rep": (tr("Confianza de la banda que hace falta para un avión"), _G_AVI, "", 0, 100),
    "avion_entregas": (tr("Cargamentos en tráiler entregados que hacen falta"), _G_AVI, "", 0, 100),
    "avion_ofertas": (tr("Cargamentos por avión que se ofrecen al día"), _G_AVI, "", 1, 20),
    "avion_soborno": (tr("Lo normal para los agentes de la pista"), _G_AVI, "", 0, 1000000),
    "avion_generoso": (tr("Lo generoso para los agentes de la pista"), _G_AVI, "", 0, 1000000),
    "avion_riesgo_sin": (tr("Riesgo sin pagar a nadie"), _G_AVI, _PCT, 0, 100),
    "avion_riesgo": (tr("Riesgo pagando lo normal"), _G_AVI, _PCT, 0, 100),
    "avion_riesgo_generoso": (tr("Riesgo pagando generoso"), _G_AVI, _PCT, 0, 100),
    "avion_nuevo_pct": (tr("Probabilidad de un agente que no conoces"), _G_AVI, tr("Pagando generoso, nunca. Por ciento, de 0 a 100."), 0, 100),
    "avion_nuevo_pide": (tr("Lo que pide ese agente"), _G_AVI, "", 0, 1000000),
    "avion_horas": (tr("Horas que dura el vuelo"), _G_AVI, "", 0, 48),
    "avion_parte_pct": (tr("Las cajas que son tuyas"), _G_AVI, tr("Por ciento; el resto es de la banda."), 1, 100),
    "avion_multa": (tr("Multa si te pillan en la pista"), _G_AVI, "", 0, 1000000),
    "avion_busqueda": (tr("Nivel de búsqueda si te pillan"), _G_AVI, "", 0, 5),
    "rep_vuelo": (tr("Confianza que gana la banda si el avión llega"), _G_AVI, "", 0, 100),
    "rep_aborta": (tr("Confianza que pierde si haces volver el avión"), _G_AVI, "", 0, 100),
    "trastienda_precio": (tr("Precio de una trastienda"), _G_TRA2, "", 0, 10000000),
    "trastienda_tope": (tr("Cajas que caben en una trastienda"), _G_TRA2, "", 1, 1000),
    "trastienda_lote": (tr("Cajas que se mueven de una vez"), _G_TRA2, "", 1, 100),
    "trastienda_redada_base": (tr("Probabilidad de una inspección cada noche"), _G_TRA2, _PCT, 0, 100),
    "trastienda_redada_caja": (tr("Probabilidad de más por cada caja"), _G_TRA2, _PCT, 0, 10),
    "trastienda_multa": (tr("Multa si la encuentran"), _G_TRA2, "", 0, 1000000),
}
_FRASES_CONTRABANDO = {
    "frases_esconder": (tr("Al esconder la mercancía"), "{banda}, {nombre}"), "frases_entrega": (tr("Al entregarla"), "{destino}, {banda}, {euros}"),
    "frases_anula": (tr("Al anular el encargo con algo escondido"), "{banda}"), "frases_reten": (tr("Aparece un retén"), ""),
    "frases_soborno_ok": (tr("El agente coge el soborno"), ""), "frases_regateo_no": (tr("El agente no acepta lo de siempre"), ""),
    "frases_registro_bien": (tr("Abren la caja y no ven nada"), ""), "frases_registro_mal": (tr("Abren la caja y lo encuentran"), "{multa}"),
    "frases_saltar_ok": (tr("Te saltas el retén"), ""), "frases_saltar_mal": (tr("No consigues saltártelo"), ""),
    "frases_abandonar": (tr("Abandonas el tráiler"), "{horas}, {lugar}"), "frases_vuelta": (tr("Das la vuelta ante el retén"), ""),
    "frases_control": (tr("El control de la báscula lo encuentra"), ""), "frases_perdida": (tr("La banda pierde su mercancía"), "{banda}, {valor}, {deuda}"),
    "frases_saldar": (tr("Pagas la deuda"), "{banda}, {euros}"), "frases_no_se_fian": (tr("La banda no se fía"), "{banda}"),
    "frases_avion_despega": (tr("Despega el avión"), ""), "frases_avion_nuevo": (tr("Un agente que no conoces en la pista"), "{euros}"),
    "frases_avion_ok": (tr("El avión llega"), "{n}, {banda}"), "frases_avion_mal": (tr("Te pillan en la pista"), "{multa}"),
    "frases_avion_aborta": (tr("Haces volver el avión"), "{banda}"), "frases_trastienda": (tr("Al levantar una trastienda"), "{lugar}"),
    "frases_trastienda_redada": (tr("Una inspección encuentra la trastienda"), "{lugar}, {n}, {multa}"),
    "frases_trastienda_vendida": (tr("Vendes un negocio con trastienda"), "{lugar}, {n}"), "frases_explica": (tr("Cómo funciona"), ""),
}
_MEDIOS = [("trailer", tr("Escondida en un tráiler")), ("avion", tr("En un avión de carga, desde tu almacén"))]
_RETENES = [("barato", tr("Se arregla con un soborno pequeño")), ("sospecha", tr("El agente nota algo raro y pide más")),
            ("honrado", tr("No acepta dinero: hay que decidir"))]

_ENTEROS = ("trailer_precio", "ofertas", "cancelar_multa", "multa_sobrepeso", "puntos_sobrepeso", "multa_bascula", "puntos_bascula", "multa_vertido",
            "sobrepeso_pct", "bascula_abierta_pct", "control_pct", "empresa_pct", "radio_entrega", "carga_minutos", "tanda_segundos", "premio_salto",
            "premio_record", "entrada", "vel_parada", "dano_frontal", "cafe_precio", "comida_precio", "autonomia_km", "hallazgos_n", "multa",
            "cruce_coches_min", "cruce_coches_max", "multa_barrera", "puntos_barrera", "multa_stop", "puntos_stop", "multa_pct", "lejos_max", "esconder_minutos", "reten_pct", "regateo_pct", "registro_pct", "registro_sospecha_pct",
            "registro_control_pct", "saltar_pct", "saltar_busqueda", "pillado_multa", "pillado_gravedad", "abandonar_busqueda", "deuda_pct",
            "avion_entregas", "avion_ofertas", "avion_soborno", "avion_generoso", "avion_nuevo_pide", "avion_parte_pct", "avion_multa", "avion_busqueda",
            "trastienda_precio", "trastienda_tope", "trastienda_lote", "trastienda_multa", "blandos_reten_pct", "duros_reten_pct", "blandos_duro_pct",
            "duros_duro_pct", "sospecha_pide_pct")


def _campos(aj, numeros, frases=None, listas=None):
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, grupo, ayuda, minimo, maximo = numeros[k]
        campos.append(c(k, e, "entero" if k in _ENTEROS else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=grupo,
                        defecto=int(serie) if float(serie).is_integer() else serie))
    for k in aj._l:
        if listas and k in listas:
            e, ayuda = listas[k]
            campos.append(c(k, e, "textos", ayuda, grupo=tr("Listas")))
            continue
        e, huecos = frases[k]
        campos.append(c(k, e, "textos", (tr("Una por línea; se dice una al azar. ") + (tr("Huecos: ") + huecos + "." if huecos else "")).strip(), grupo=tr("Frases")))
    return campos


_FIRMES = [("asfalto", tr("Asfalto")), ("tierra", tr("Tierra: terracería, más despacio y con baches"))]
_PARADAS = [("descanso", tr("Área de descanso: descansar, dormir y café")), ("gasolinera", tr("Gasolinera para tráileres: gasóleo, café y comida")),
            ("bascula", tr("Báscula: pesar el tráiler cargado")), ("mirador", tr("Mirador: el paisaje, que anima")), ("venta", tr("Venta de carretera: comida y café"))]
_CARGAS = [("normal", tr("Normal")), ("fragil", tr("Frágil: sufre con golpes, baches y frenazos")), ("refrigerada", tr("Refrigerada: con plazo")),
           ("peligrosa", tr("Peligrosa: paga más; un golpe fuerte la derrama"))]
_SUCESOS = [("obras", tr("Obras: un carril cortado")), ("animal", tr("Algo en el camino: hay que frenar"))]
_HACIA = [("N", tr("Norte")), ("E", tr("Este")), ("S", tr("Sur")), ("O", tr("Oeste"))]

ESQUEMAS = {
    "ajuste_carretera": {"titulo": tr("Las carreteras: números y frases"), "resumen": lambda d: tr("Compresión {n}").format(n=d.get("compresion", 8)),
                         "campos": _campos(carretera.AJ, _NUM_CARRETERA, _FRASES_CARRETERA, _LISTAS_CARRETERA)},
    "ajuste_carretera_vida": {"titulo": tr("Lo que se oye por la carretera: números y frases"), "resumen": lambda d: tr("Tren en un {n} por ciento de los pasos a nivel").format(n=d.get("paso_tren_pct", 65)),
                              "campos": _campos(carretera_entorno.AJE, _NUM_VIDA, _FRASES_VIDA, _LISTAS_VIDA)},
    "elemento_de_carretera": {"titulo": tr("Puente, túnel, paso a nivel o cruce"), "resumen": lambda d: f"{d.get('nombre', '?')} ({d.get('tipo', '?')})", "campos": [
        c("tipo", tr("Qué es"), "opcion", ops=_ELEMENTOS, req=True, defecto="puente"),
        c("nombre", tr("Cómo se dice"), ayuda=tr("Con su artículo: el puente viejo.")),
        c("en", tr("Dónde empieza"), "decimal", tr("De 0, la salida, a 1, la llegada. Un paso a nivel o un cruce solo sale donde hay un carril por sentido y lejos de las paradas."), minimo=0.01, maximo=0.99, defecto=0.5),
        c("largo", tr("Kilómetros que mide"), "decimal", tr("Solo un puente o un túnel."), minimo=0.1, maximo=20, defecto=0.8, si=lambda d: d.get("tipo") not in ("paso_nivel", "cruce"))]},
    "ajuste_trailer": {"titulo": tr("Los tráileres y los encargos de carga: números y frases"),
                       "resumen": lambda d: tr("Tráiler a {n} euros").format(n=d.get("trailer_precio", 32000)), "campos": _campos(carretera.AJT, _NUM_TRAILER, _FRASES_TRAILER)},
    "ajuste_carretera_pie": {"titulo": tr("A pie junto a la carretera: números y frases"),
                             "resumen": lambda d: tr("Hasta {n} metros del vehículo").format(n=d.get("lejos_max", 400)),
                             "campos": _campos(carretera_a_pie.AJP, _NUM_PIE, _FRASES_PIE, _LISTAS_PIE)},
    "hallazgo_carretera": {"titulo": tr("Algo que se encuentra a pie junto a la carretera"), "resumen": lambda d: f"{d.get('id', '?')}: {d.get('nombre', '?')}", "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Cómo se dice"), req=True, ayuda=tr("Con su artículo: un arroyo.")),
        c("desc", tr("Cómo es"), "largo", tr("Se dice al usarlo con Intro.")),
        c("tramos", tr("Tipos de tramo en que sale"), "textos", tr("Uno por línea: autovia, nacional, puerto, lomas, terraceria, o el identificador "
                                                                   "de un tipo de tramo. «puerto» vale para puerto_sube y puerto_baja. Vacío: en todos.")),
        c("momento", tr("Cuándo sale"), "opcion", ops=_MOMENTOS, defecto=""),
        c("sonido", tr("Sonido desde donde está"), "texto", tr("El nombre de un sonido. Vacío: no suena, y se encuentra andando.")),
        c("bucle", tr("El sonido es un bucle"), "si_no", tr("Sí, para el agua o una iglesia; no, para un animal que llama de vez en cuando."), defecto=False),
        c("usar_sonido", tr("Sonido al usarlo"), "texto", tr("Beber, comer, la cámara de fotos... Vacío: ninguno.")),
        c("frase", tr("Lo que pasa al usarlo"), "largo", req=True),
        c("sed", tr("Sed que quita"), "entero", tr("Con la vida realista."), minimo=0, maximo=100, defecto=0),
        c("hambre", tr("Hambre que quita"), "entero", tr("Con la vida realista."), minimo=0, maximo=100, defecto=0),
        c("animo", tr("Ánimo que da"), "entero", minimo=-20, maximo=20, defecto=0),
        c("minutos", tr("Minutos que pasan al usarlo"), "entero", minimo=0, maximo=600, defecto=0),
        c("lejos_min", tr("Metros del vehículo, como poco"), "entero", minimo=5, maximo=3000, defecto=30),
        c("lejos_max", tr("Metros del vehículo, como mucho"), "entero", minimo=5, maximo=3000, defecto=180),
        c("peso", tr("Cuánto sale"), "decimal", minimo=0, maximo=100, defecto=1)]},
    "ajuste_parque_rampas": {"titulo": tr("El parque de rampas: números y frases"), "resumen": lambda d: tr("Tandas de {n} segundos").format(n=d.get("tanda_segundos", 180)),
                             "campos": _campos(parque_rampas.AJ, _NUM_PARQUE, _FRASES_PARQUE)},
    "tramo_carretera": {"titulo": tr("Tipo de tramo de carretera"), "resumen": lambda d: f"{d.get('id', '?')}: {d.get('nombre', '?')}", "campos": [
        c("id", tr("Identificador"), req=True, ayuda=tr("Los que acaban en _sube y _baja son pareja: la subida de ida es la bajada de vuelta.")),
        c("nombre", tr("Cómo se dice"), req=True, ayuda=tr("Con su artículo: la autovía.")),
        c("carriles", tr("Carriles por sentido"), "entero", tr("Con uno, a la izquierda va el contrario."), minimo=1, maximo=6, defecto=1),
        c("limite", tr("Límite de velocidad"), "entero", tr("Kilómetros por hora."), minimo=10, maximo=200, defecto=90),
        c("pendiente", tr("Pendiente"), "decimal", tr("Por ciento: positiva sube, negativa baja."), minimo=-20, maximo=20, defecto=0),
        c("firme", tr("Firme"), "opcion", ops=_FIRMES, defecto="asfalto"),
        c("trafico", tr("Vehículos por kilómetro en tu sentido"), "decimal", minimo=0, maximo=30, defecto=2),
        c("camiones", tr("De ellos, camiones"), "decimal", _PCT, minimo=0, maximo=100, defecto=25),
        c("contrario", tr("Los que vienen de frente, en las de un carril"), "decimal", tr("Cuantos más, más arriesgado adelantar."), minimo=0, maximo=30, defecto=0),
        c("ambiente", tr("Ambiente del tramo"), "texto", tr("El nombre de un sonido en bucle: se oye con las ventanillas bajadas y al bajarte a pie."), defecto="amb_campo"),
        c("paisaje", tr("Lo que hay a los lados"), "largo", tr("Se dice al bajarte a pie: a la izquierda, la carretera; a la derecha, el campo.")),]},
    "tramo_de_carretera": {"titulo": tr("Tramo"), "resumen": lambda d: f"{d.get('tipo', '?')} ({d.get('parte', 1)})", "campos": [
        c("tipo", tr("Tipo de tramo"), "texto", tr("El identificador de un tipo de tramo."), req=True, defecto="nacional"),
        c("parte", tr("Parte de la carretera"), "decimal", tr("Lo que mide frente a los demás tramos: con 7 y 3, el primero es el 70 por ciento."), minimo=0.01, maximo=1000, defecto=1),
        c("nombre", tr("Nombre"), ayuda=tr("Con su artículo: la subida al Puerto del Cuervo. Vacío: el de su tipo.")),
        c("nombre_vuelta", tr("Nombre en el otro sentido"), ayuda=tr("Para las cuestas: la bajada del Puerto del Cuervo. Vacío: el mismo.")),
        c("carriles", tr("Carriles por sentido, si son otros"), "entero", minimo=1, maximo=6)]},
    "parada_de_carretera": {"titulo": tr("Parada"), "resumen": lambda d: f"{d.get('nombre', '?')} ({d.get('tipo', '?')})", "campos": [
        c("tipo", tr("Tipo de parada"), "opcion", ops=_PARADAS, req=True, defecto="descanso"),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Con su artículo: el Área de descanso El Pinar.")),
        c("en", tr("Dónde está"), "decimal", tr("De 0, la salida, a 1, la llegada: 0,5 es la mitad."), minimo=0, maximo=1, defecto=0.5),
        c("desc", tr("Descripción"), "largo")]},
    "carretera": {"titulo": tr("Carretera entre dos localidades"), "resumen": lambda d: f"{d.get('nombre', '?')}: {d.get('de', '?')} - {d.get('a', '?')}", "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("Con su artículo: la Autovía del Norte.")),
        c("de", tr("Desde la localidad"), "ref", ref="mapa", req=True, defecto="puerto_bravo"),
        c("a", tr("Hasta la localidad"), "ref", ref="mapa", req=True, defecto="villaseca", ayuda=tr("Vale para los dos sentidos: a la vuelta, los tramos van al revés.")),
        c("tramos", tr("Tramos"), "lista", tr("En orden, desde la salida."), sub="tramo_de_carretera", req=True),
        c("paradas", tr("Paradas"), "lista", sub="parada_de_carretera"),
        c("elementos", tr("Puentes, túneles, pasos a nivel y cruces"), "lista", sub="elemento_de_carretera")]},
    "suceso_carretera": {"titulo": tr("Suceso en la carretera"), "resumen": lambda d: d.get("texto", "?")[:70], "campos": [
        c("id", tr("Identificador"), req=True),
        c("tipo", tr("Qué pasa"), "opcion", ops=_SUCESOS, req=True, defecto="animal"),
        c("texto", tr("Lo que se dice"), "largo", req=True, ayuda=tr("Huecos: {metros} y {vel}.")),
        c("carril", tr("Carril cortado, en las obras"), "opcion", ops=[("izquierdo", tr("El izquierdo")), ("derecho", tr("El derecho"))], defecto="izquierdo"),
        c("velocidad", tr("Velocidad para pasar sin golpe"), "entero", tr("Kilómetros por hora, en lo que se cruza."), minimo=0, maximo=200, defecto=20),
        c("firme", tr("Solo en este firme"), "opcion", ops=[("", tr("En cualquiera"))] + _FIRMES, defecto=""),
        c("peso", tr("Cuánto sale"), "decimal", minimo=0, maximo=100, defecto=1)]},
    "carga_trailer": {"titulo": tr("Carga del tráiler"), "resumen": lambda d: f"{d.get('nombre', '?')} ({d.get('tipo', '?')})", "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Qué es"), req=True, ayuda=tr("Tras «toneladas de»: palés de ladrillo.")),
        c("tipo", tr("Clase de carga"), "opcion", ops=_CARGAS, req=True, defecto="normal"),
        c("ton_min", tr("Toneladas como poco"), "entero", minimo=1, maximo=60, defecto=5),
        c("ton_max", tr("Toneladas como mucho"), "entero", minimo=1, maximo=60, defecto=15),
        c("peso", tr("Cuánto sale"), "decimal", minimo=0, maximo=100, defecto=1),
        c("desc", tr("Descripción"), "largo", tr("Se dice con F1 en el encargo."))]},
    "ajuste_contrabando_trailer": {"titulo": tr("El contrabando en los tráileres y por avión: números y frases"),
                                   "resumen": lambda d: tr("Retén en un {n} por ciento de los viajes").format(n=d.get("reten_pct", 55)),
                                   "campos": _campos(contrabando_pesado.AJ, _NUM_CONTRABANDO, _FRASES_CONTRABANDO)},
    "alijo": {"titulo": tr("Mercancía de una banda"), "resumen": lambda d: f"{d.get('nombre', '?')} ({d.get('banda', '?')})", "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Qué es"), req=True, ayuda=tr("Con su artículo o en plural: cajas de tabaco sin precinto.")),
        c("banda", tr("La banda que la pone"), req=True, ayuda=tr("Su nombre, como se dice en el juego: Los Tiburones. Su confianza en ti sube al entregarla y baja si se pierde.")),
        c("medio", tr("Cómo se mueve"), "opcion", ops=_MEDIOS, req=True, defecto="trailer"),
        c("valor", tr("Lo que vale"), "entero", tr("El dinero de la banda: si se pierde, de aquí sale lo que te reclaman."), minimo=0, maximo=10000000, defecto=5000),
        c("paga", tr("Lo que te pagan al entregarla"), "entero", tr("Solo en el tráiler: por avión, te quedas parte de las cajas."), minimo=0, maximo=10000000, defecto=1500),
        c("cajas", tr("Cajas del cargamento"), "entero", tr("Solo por avión."), minimo=1, maximo=1000, defecto=20),
        c("sospecha", tr("Lo que levanta sospechas"), "decimal", tr("De 0 a 100: cuanto más, más fácil un retén difícil."), minimo=0, maximo=100, defecto=10),
        c("peso", tr("Cuánto sale"), "decimal", minimo=0, maximo=100, defecto=1),
        c("desc", tr("Descripción"), "largo", tr("Se dice con F1."))]},
    "reten": {"titulo": tr("Retén de la carretera"), "resumen": lambda d: f"{d.get('id', '?')} ({d.get('tipo', '?')})", "campos": [
        c("id", tr("Identificador"), req=True),
        c("tipo", tr("Cómo es el agente"), "opcion", ops=_RETENES, req=True, defecto="barato"),
        c("texto", tr("Lo que se dice al llegar"), "largo", req=True),
        c("soborno", tr("Lo que pide"), "entero", tr("Al que nota algo raro, se le multiplica. Al que no acepta dinero, no se le ofrece."), minimo=0, maximo=1000000, defecto=200),
        c("sonido", tr("Sonido al llegar"), "texto", tr("El nombre de un sonido."), defecto="sirena"),
        c("peso", tr("Cuánto sale"), "decimal", minimo=0, maximo=100, defecto=1)]},
    "rampa_parque": {"titulo": tr("Rampa del parque"), "resumen": lambda d: f"{d.get('nombre', '?')} ({d.get('velocidad', '?')})", "campos": [
        c("id", tr("Identificador"), req=True), c("nombre", tr("Nombre"), req=True),
        c("mapa", tr("Localidad"), "ref", ref="mapa", defecto="parque_rampas"),
        c("cruce", tr("Cruce"), "par", tr("Avenida y calle del cruce desde el que se cuenta."), etiquetas=(tr("Cruce: avenida"), tr("Cruce: calle")), req=True),
        c("hacia", tr("Hacia dónde se salta"), "opcion", ops=_HACIA, defecto="N"),
        c("metros", tr("Metros desde el cruce"), "entero", minimo=5, maximo=80, defecto=30),
        c("velocidad", tr("Velocidad que hace falta"), "entero", tr("Kilómetros por hora."), minimo=10, maximo=250, defecto=60),
        c("largo", tr("Metros que vuela"), "entero", minimo=5, maximo=200, defecto=25),
        c("pista", tr("Dónde está"), "largo")]},
}
SECCIONES = [("ajuste_carretera", tr("Las carreteras: números y frases"), "ajuste_carretera"),
             ("ajuste_carretera_vida", tr("Las carreteras: puentes, pasos a nivel, tiempo y tráfico de frente"), "ajuste_carretera_vida"),
             ("tramos_carretera", tr("Las carreteras: tipos de tramo"), "tramo_carretera"),
             ("carreteras", tr("Las carreteras entre localidades"), "carretera"),
             ("sucesos_carretera", tr("Las carreteras: sucesos"), "suceso_carretera"),
             ("ajuste_trailer", tr("Los tráileres y los encargos: números y frases"), "ajuste_trailer"),
             ("cargas_trailer", tr("Los tráileres: cargas"), "carga_trailer"),
             ("ajuste_contrabando_trailer", tr("El contrabando: números y frases"), "ajuste_contrabando_trailer"),
             ("alijos", tr("El contrabando: la mercancía de las bandas"), "alijo"),
             ("retenes", tr("El contrabando: los retenes"), "reten"),
             ("ajuste_parque_rampas", tr("El parque de rampas: números y frases"), "ajuste_parque_rampas"),
             ("rampas_parque", tr("El parque de rampas: rampas"), "rampa_parque"),
             ("ajuste_carretera_pie", tr("A pie junto a la carretera: números y frases"), "ajuste_carretera_pie"),
             ("hallazgos_carretera", tr("A pie junto a la carretera: lo que se encuentra"), "hallazgo_carretera")]

_CAMPOS_VEHICULO = [
    c("trailer", tr("Es un tráiler con caja"), "si_no", tr("Carga los encargos de las centrales de cargas: lo que lleva pesa, pita marcha atrás y suena su freno de aire.")),
    c("solo_sin_conexion", tr("Solo sin conexión"), "si_no", tr("No existe en los servidores en línea: no entra en la huella del mundo ni se manda al servidor."), defecto=False),
]
_ESPECIALES = ("central_cargas", "parque_rampas", "caseta_rampas")


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    veh = esquemas.get("vehiculo")
    if veh is not None:
        pos = next((k for k, x in enumerate(veh["campos"]) if x["k"] == "desc"), len(veh["campos"]))
        for campo in _CAMPOS_VEHICULO:
            if not any(x["k"] == campo["k"] for x in veh["campos"]):
                veh["campos"].insert(pos, dict(campo))
                pos += 1
    lugar = esquemas.get("lugar")
    esp = next((x for x in lugar["campos"] if x["k"] == "especial"), None) if lugar is not None else None
    if esp is not None and callable(esp.get("si")):                # en un monumento: la central de cargas o el parque de rampas
        antes = esp["si"]
        esp["si"] = lambda d, antes=antes: antes(d) or (d.get("tipo") == "monumento" and d.get("especial") in _ESPECIALES)
        esp["ayuda"] = esp.get("ayuda", "") + " " + tr("En un monumento: central_cargas es una central de cargas, parque_rampas la puerta del parque de rampas y caseta_rampas su caseta.")
    mapa = esquemas.get("mapa")
    tipo = next((x for x in mapa["campos"] if x["k"] == "tipo"), None) if mapa is not None else None
    if tipo is not None and not any(o[0] == "recinto" for o in tipo.get("ops", [])):    # el pabellón, la galería de tiro y el parque de rampas
        tipo["ops"] = list(tipo["ops"]) + [("recinto", tr("Recinto cerrado, solo sin conexión: un pabellón, una galería o un parque"))]
    pos = next((k for k, x in enumerate(secciones) if x[0] == "sucesos_inquilino"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
