"""Esquema del editor para la policía por los dos lados (data/datos/vida.json, sección policia_equipo; juego/policia_equipo.py):
rendirse con la búsqueda alta, el compañero o la compañera de patrulla y sus órdenes por la emisora, la unidad que recoge
a los esposados, lo que da el rango, los detenidos vivos, el informe de las bajas, la cámara corporal con las denuncias y
el conductor que se va tras la multa o el aviso. Al final, la academia de policía y lo dura que es la policía
(secciones policia_academia y policia_dureza)."""
from juego.i18n import tr
from juego import academia_policia, policia_dureza, policia_equipo


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_G_RENDIR = tr("Rendirse con las manos arriba")
_G_COMP = tr("El compañero o la compañera de patrulla")
_G_UNIDAD = tr("La unidad que recoge a los esposados")
_G_RANGO = tr("Lo que da el rango")
_G_CAMARA = tr("La cámara corporal y las denuncias")
_G_ORDENES = tr("Las órdenes por la emisora")
_G_CONDUCTOR = tr("El conductor que se va tras la multa o el aviso")
_G_SERVICIO = tr("El arma de servicio")
_G_AYUDA = tr("Quien patrulla contigo te defiende y te ayuda")
_G_PRUEBAS = tr("Lo que sueltan los caídos, como pruebas")
_G_OPERACION = tr("El coche patrulla de las operaciones")

# clave: (etiqueta, grupo, ayuda, mínimo, máximo)
_NUMEROS = {
    "rendicion_espera": (tr("Segundos con las manos arriba hasta que otro agente te esposa"), _G_RENDIR, tr("Si el agente que viene a por ti no llega hasta ti."), 1, 600),
    "rendicion_metros": (tr("Metros a los que tiene que estar ese agente"), _G_RENDIR, tr("Pasado el doble de tiempo, vale cualquier agente a cuatro veces esa distancia."), 1, 200),
    "companero_metros": (tr("Metros de la patrulla a partir de los que va a por ella"), _G_COMP, tr("Si corres detrás de alguien o llevas a alguien esposado."), 1, 1000),
    "companero_trae_min": (tr("Segundos que tarda en traerla, como poco"), _G_COMP, "", 0, 600),
    "companero_trae_max": (tr("Y como mucho"), _G_COMP, "", 1, 600),
    "companero_trae_vel": (tr("Metros por segundo a los que se cuenta lo que tarda"), _G_COMP, "", 0.5, 60),
    "companero_vel": (tr("Velocidad a pie al seguirte, en metros por segundo"), _G_COMP, "", 0.5, 15),
    "recogida_llegada": (tr("Segundos que tarda la unidad en llegar"), _G_UNIDAD, "", 1, 600),
    "recogida_paga": (tr("Lo que se paga del traslado, por ciento"), _G_UNIDAD, tr("Del extra de llevarlo tú a comisaría."), 0, 100),
    "rango_patrulla_fija": (tr("Rango desde el que tienes patrulla fija"), _G_RANGO, tr("0 es agente en prácticas, 1 agente, 2 oficial, 3 subinspector, 4 inspector y 5 comisario."), 0, 20),
    "patrulla_fija_blindaje": (tr("Aguante de la patrulla fija, por ciento del normal"), _G_RANGO, "", 10, 1000),
    "rango_equipo": (tr("Rango desde el que el armero te da mejor equipo"), _G_RANGO, "", 0, 20),
    "equipo_chaleco": (tr("Blindaje del chaleco del equipo"), _G_RANGO, tr("0, sin chaleco."), 0, 100),
    "equipo_municion": (tr("Munición de reserva de las armas del equipo"), _G_RANGO, "", 0, 1000),
    "rango_escuadron": (tr("Rango desde el que te acompaña el escuadrón"), _G_RANGO, tr("En las redadas y al detener a un cabecilla."), 0, 20),
    "escuadron_n": (tr("Agentes del escuadrón"), _G_RANGO, tr("0, sin escuadrón."), 0, 10),
    "escuadron_salud": (tr("Salud de cada agente del escuadrón"), _G_RANGO, "", 1, 1000),
    "vivo_extra": (tr("Euros de más por cada detenido vivo"), _G_RANGO, "", 0, 100000),
    "denuncia_pct": (tr("Probabilidad de una denuncia tras un aviso con detenidos o bajas, por ciento"), _G_CAMARA, tr("Con la opción en de vez en cuando; el doble si te pasaste."), 0, 100),
    "denuncia_pocas": (tr("Con pocas veces, por ciento de lo normal"), _G_CAMARA, "", 0, 1000),
    "denuncia_muchas": (tr("Con a menudo, por ciento de lo normal"), _G_CAMARA, "", 0, 1000),
    "denuncia_min": (tr("Segundos tras el aviso hasta la denuncia, como poco"), _G_CAMARA, "", 0, 3600),
    "denuncia_max": (tr("Y como mucho"), _G_CAMARA, "", 1, 3600),
    "chantaje_pct": (tr("De ellas, las que son un chantaje, por ciento"), _G_CAMARA, tr("Te piden dinero por no denunciarte."), 0, 100),
    "chantaje_euros": (tr("Euros que te piden en un chantaje"), _G_CAMARA, "", 1, 1000000),
    "denuncia_prospera": (tr("Probabilidad de que una denuncia sin grabación te cueste un apercibimiento, por ciento"), _G_CAMARA,
                          tr("Si en el aviso te pasaste, siempre."), 0, 100),
    "orden_persigue_vel": (tr("Velocidad a la que persigue a un sospechoso, en metros por segundo"), _G_ORDENES, tr("Quien huye corre a unos 4,6."), 0.5, 20),
    "orden_alcance": (tr("Metros a los que le alcanza"), _G_ORDENES, "", 0.5, 20),
    "orden_forcejeo": (tr("Segundos que forcejea al alcanzarle"), _G_ORDENES, "", 0, 60),
    "orden_reduce_pct": (tr("Probabilidad de reducirle tras el forcejeo, por ciento"), _G_ORDENES, tr("Si no, se le suelta y vuelve a correr."), 0, 100),
    "orden_informe_cada": (tr("Segundos entre lo que dice por la emisora mientras persigue"), _G_ORDENES, "", 1, 600),
    "orden_patrulla_metros": (tr("Metros a los que te sigue con la patrulla"), _G_ORDENES, tr("Más cerca, para y espera."), 2, 200),
    "orden_patrulla_vel": (tr("Velocidad de la patrulla al seguirte, en metros por segundo"), _G_ORDENES, "", 1, 60),
    "conductor_vel_min": (tr("Velocidad a la que se va, como poco, en metros por segundo"), _G_CONDUCTOR, "", 1, 60),
    "conductor_vel_max": (tr("Y como mucho"), _G_CONDUCTOR, "", 1, 60),
    "conductor_salud_min": (tr("Lo que tiene que quedarle al coche para irse, por ciento"), _G_CONDUCTOR, tr("Más destrozado, se queda donde está."), 0, 100),
    "servicio_municion": (tr("Balas de reserva que te presta el armero con el arma de servicio"), _G_SERVICIO,
                          tr("Con la opción en «con su munición de reserva». Se devuelven al acabar el turno."), 0, 1000),
    "defiende_metros": (tr("Metros a los que tiene que estar quien te ataca para que te defienda"), _G_AYUDA, "", 1, 200),
    "defiende_cada": (tr("Segundos entre dos disparos suyos, más o menos"), _G_AYUDA, "", 0.2, 30),
    "defiende_acierto": (tr("Disparos que acierta, por ciento"), _G_AYUDA, "", 0, 100),
    "defiende_dano": (tr("Daño de cada disparo que acierta"), _G_AYUDA, tr("A un sospechoso del aviso no le remata: le deja tocado hasta que se rinde."), 0, 500),
    "defiende_aviso_cada": (tr("Segundos entre dos veces que dice que dispara al mismo"), _G_AYUDA, "", 1, 600),
    "ayuda_metros": (tr("Metros de ti a los que tiene que estar quien se resiste para que te ayude"), _G_AYUDA, "", 1, 100),
    "ayuda_forcejeo": (tr("Segundos que forcejea con él"), _G_AYUDA, "", 0, 60),
    "ayuda_reduce_pct": (tr("Probabilidad de dejarle rendido para que le esposes, por ciento"), _G_AYUDA, tr("Si no, se le suelta."), 0, 100),
    "ayuda_espera": (tr("Segundos que espera antes de volver a meterse a reducir a alguien"), _G_AYUDA, tr("Para que el trabajo siga siendo tuyo."), 0, 600),
    "pruebas_max": (tr("Pruebas que caben en la bolsa"), _G_PRUEBAS, tr("Con la bolsa llena, lo demás se queda en el suelo."), 1, 1000),
    "pruebas_paga_arma": (tr("Gratificación por cada arma entregada, en euros"), _G_PRUEBAS, "", 0, 100000),
    "pruebas_paga_objeto": (tr("Gratificación por cada objeto entregado, en euros"), _G_PRUEBAS, "", 0, 100000),
    "pruebas_dinero_pct": (tr("Gratificación por el dinero entregado, por ciento de lo que es"), _G_PRUEBAS, "", 0, 100),
    "pruebas_por_servicio": (tr("Pruebas entregadas que cuentan como un aviso para ascender"), _G_PRUEBAS, tr("0, no cuentan."), 0, 1000),
    "operacion_devolver_metros": (tr("Metros de una comisaría a los que se deja el coche patrulla"), _G_OPERACION, tr("Al bajarte de él, acabada la operación."), 1, 500),
}
_DECIMALES = ("companero_trae_vel", "companero_vel", "orden_persigue_vel", "orden_alcance", "orden_forcejeo", "defiende_cada", "ayuda_forcejeo")
_LISTAS = {
    "companeros": (tr("Nombres de los compañeros"), tr("Uno por línea.")),
    "companeras": (tr("Nombres de las compañeras"), tr("Uno por línea.")),
    "trato_companero": (tr("Cómo se dice «tu compañero»"), ""),
    "trato_companera": (tr("Cómo se dice «tu compañera»"), ""),
    "agentes_escuadron": (tr("Los agentes del escuadrón"), tr("Uno por línea, como se dicen en una frase: el agente Robles, la agente Lozano...")),
    "denunciantes": (tr("Quién te denuncia o te chantajea"), tr("Uno por línea, como empieza una frase.")),
    "equipo_armas": (tr("Armas del equipo del rango"), tr("Identificadores de armas.json, uno por línea.")),
    "servicio_armas": (tr("Armas de servicio que da el armero al entrar de servicio"), tr("Identificadores de armas.json, uno por línea. Se devuelven al acabar el turno.")),
    "nombre_chaleco": (tr("Cómo se dice el chaleco del equipo"), ""),
    "nombre_patrulla_fija": (tr("El nombre de la patrulla fija"), ""),
    "motivo_resistia": (tr("Motivo de la baja: se resistía"), ""),
    "motivo_rendido": (tr("Motivo de la baja: se había rendido o no se resistía"), ""),
    "motivo_denuncia": (tr("El motivo del apercibimiento por una denuncia"), ""),
    "motivo_investigacion": (tr("El motivo de una investigación por lo grabado"), ""),
}
_HUECOS = {
    "frases_turno_companero": "{nombre}, {quien}", "frases_trae": "{nombre}", "frases_trae_llega": "{nombre}, {situar}", "frases_companero_caido": "{nombre}",
    "frases_lleno_queda": "{nombre}, {plazas}", "frases_recogida_pedida": "{nombres}, {segundos}", "frases_recogida_llega": "{nombres}",
    "frases_equipo": "{lista}", "frases_escuadron": "{nombres}", "frases_vivos": "{euros}", "frases_informe": "{nombre}, {motivo}",
    "frases_camara_estado": "{estado}", "frases_chantaje": "{nombre}, {euros}", "frases_chantaje_grabado": "{nombre}", "frases_pagas": "{euros}",
    "frases_denuncia": "{nombre}",
    "frases_orden_conmigo": "{nombre}", "frases_orden_patrulla": "{nombre}", "frases_orden_espera": "{nombre}", "frases_orden_detener": "{nombre}, {sospechoso}",
    "frases_persigue_informe": "{nombre}, {sospechoso}, {metros}", "frases_forcejeo": "{nombre}, {sospechoso}", "frases_se_suelta": "{nombre}, {sospechoso}",
    "frases_companero_detiene": "{nombre}, {sospechoso}", "frases_companero_pierde": "{nombre}, {sospechoso}", "frases_objetivo_fuera": "{nombre}, {sospechoso}",
    "frases_estado_conmigo": "{nombre}", "frases_estado_coche": "{nombre}", "frases_estado_patrulla": "{nombre}, {metros}", "frases_estado_espera": "{nombre}, {metros}",
    "frases_estado_persigue": "{nombre}, {sospechoso}, {metros}", "frases_estado_trae": "{nombre}",
    "frases_arma_servicio": "{lista}", "frases_arma_servicio_tuya": "{arma}, {balas}", "frases_municion_devuelta": "{lista}",
    "frases_defiende": "{nombre}, {agresor}", "frases_ayuda_va": "{nombre}, {sospechoso}", "frases_ayuda_reduce": "{nombre}, {sospechoso}",
    "frases_ayuda_suelta": "{nombre}, {sospechoso}",
    "frases_prueba_arma": "{arma}, {n}", "frases_prueba_objeto": "{objeto}, {n}", "frases_prueba_dinero": "{euros}, {n}", "frases_pruebas_entrega": "{n}, {euros}",
    "frases_patrulla_operacion": "{situar}",
}
_ETIQUETAS = {
    "frases_rendirse_pista": tr("Al llegar al nivel de búsqueda en que disparan: cómo rendirse"),
    "frases_rendicion_llega": tr("Cuando otro agente llega hasta ti y te esposa"),
    "frases_turno_companero": tr("Al empezar el turno con compañía"), "frases_trae": tr("Cuando va a por la patrulla"),
    "frases_trae_llega": tr("Cuando te trae la patrulla"), "frases_companero_caido": tr("Si cae herido o herida"),
    "frases_lleno_queda": tr("Quien no cabe en la patrulla"), "frases_recogida_pedida": tr("Al pedir la unidad"),
    "frases_recogida_llega": tr("Cuando llega la unidad"), "frases_recogida_no": tr("Si no hay nadie a quien recoger"),
    "frases_patrulla_fija": tr("La patrulla fija, al empezar el turno"), "frases_equipo": tr("El equipo del rango"),
    "frases_escuadron": tr("Cuando llega el escuadrón"), "frases_escuadron_fin": tr("Cuando se retira"), "frases_vivos": tr("La paga por los detenidos vivos"),
    "frases_informe": tr("El informe de una baja"), "frases_camara_estado": tr("La cámara, al empezar el turno"),
    "frases_camara_on": tr("Al encender la cámara"), "frases_camara_off": tr("Al apagarla"), "frases_camara_investiga": tr("Un exceso grabado en un aviso"),
    "frases_camara_falta": tr("Una falta grabada fuera de un aviso"), "frases_chantaje": tr("El chantaje"), "frases_chantaje_grabado": tr("El chantaje, con el aviso grabado"),
    "frases_pagas": tr("Si pagas el chantaje"), "frases_denuncia": tr("La denuncia"), "frases_denuncia_grabada": tr("La denuncia, desmentida por la grabación"),
    "frases_denuncia_archivada": tr("La denuncia, archivada sin pruebas"),
    "frases_orden_conmigo": tr("Orden: ven conmigo"), "frases_orden_patrulla": tr("Orden: sígueme con la patrulla"), "frases_orden_espera": tr("Orden: espérame aquí"),
    "frases_orden_detener": tr("Orden: ve a por un sospechoso"), "frases_persigue_informe": tr("Mientras persigue, por la emisora"),
    "frases_forcejeo": tr("Al alcanzarle, el forcejeo"), "frases_se_suelta": tr("Si se le suelta"), "frases_companero_detiene": tr("Cuando le esposa"),
    "frases_companero_pierde": tr("Si le pierde"), "frases_objetivo_fuera": tr("Si ya no hace falta (lo has detenido tú o ha caído)"),
    "frases_estado_conmigo": tr("¿Cómo vas?: va contigo a pie"), "frases_estado_coche": tr("¿Cómo vas?: va contigo en el coche"),
    "frases_estado_patrulla": tr("¿Cómo vas?: te sigue con la patrulla"), "frases_estado_espera": tr("¿Cómo vas?: te espera"),
    "frases_estado_persigue": tr("¿Cómo vas?: persigue a alguien"), "frases_estado_trae": tr("¿Cómo vas?: te trae la patrulla"),
    "frases_conductor_marcha": tr("El conductor se va tras la multa o el aviso"),
    "frases_arma_servicio": tr("Al entregarte el arma de servicio"), "frases_arma_servicio_tuya": tr("Si ya llevas una tuya: te prestan la reserva"),
    "frases_municion_devuelta": tr("Al devolver la reserva prestada"), "frases_defiende": tr("Cuando dispara a quien te ataca"),
    "frases_ayuda_va": tr("Cuando va a por quien se te resiste"), "frases_ayuda_reduce": tr("Cuando le deja rendido para que le esposes"),
    "frases_ayuda_suelta": tr("Si se le suelta"),
    "frases_prueba_arma": tr("Guardas un arma como prueba"), "frases_prueba_objeto": tr("Guardas un objeto como prueba"),
    "frases_prueba_dinero": tr("Guardas dinero como prueba"), "frases_prueba_desarme": tr("Al desarmar a alguien, de servicio"),
    "frases_pruebas_llena": tr("La bolsa de pruebas, llena"), "frases_pruebas_entrega": tr("Al entregar las pruebas en la comisaría"),
    "frases_pruebas_merito": tr("Si cuentan para ascender"), "frases_patrulla_operacion": tr("Te dejan el coche patrulla para la operación"),
    "frases_patrulla_volver": tr("Acabada la operación: que lo devuelvas"), "frases_patrulla_devuelta": tr("Lo dejas en una comisaría"),
    "frases_patrulla_recogida": tr("Si no lo devuelves, se lo lleva una grúa"),
}


def _campos_ajuste():
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in policia_equipo.AJ._n.items():
        e, grupo, ayuda, minimo, maximo = _NUMEROS[k]
        entero = float(serie).is_integer() and k not in _DECIMALES
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=grupo,
                        defecto=int(serie) if entero else serie))
    for k in policia_equipo.AJ._l:
        if k in _LISTAS:
            e, ayuda = _LISTAS[k]
            campos.append(c(k, e, "textos", ayuda, grupo=tr("Listas")))
            continue
        huecos = _HUECOS.get(k, "")
        campos.append(c(k, _ETIQUETAS.get(k) or k.replace("frases_", "").replace("_", " ").capitalize(), "textos",
                        (tr("Una por línea; se dice una al azar. ") + (tr("Huecos: ") + huecos + "." if huecos else "")).strip()
                        + tr(" Las marcas como [o|a] eligen la forma del protagonista."), grupo=tr("Frases")))
    return campos


# ---------------------------------------------------------------------- la academia de policía (academia_policia.py)
_G_AC_CURSO = tr("El curso")
_G_AC_PRUEBAS = tr("Las pruebas")
_NUMEROS_ACADEMIA = {
    "dias_corta": (tr("Días de clase de la academia corta"), _G_AC_CURSO, tr("Una clase al día."), 1, 100),
    "dias_normal": (tr("Días de clase de la academia normal"), _G_AC_CURSO, tr("La de serie."), 1, 100),
    "dias_larga": (tr("Días de clase de la academia larga"), _G_AC_CURSO, "", 1, 100),
    "clase_horas": (tr("Horas que dura cada clase"), _G_AC_CURSO, "", 0.5, 16),
    "clase_desde": (tr("Hora desde la que se puede empezar la clase o una prueba"), _G_AC_CURSO, "", 0, 23),
    "clase_hasta": (tr("Hora hasta la que se puede empezar"), _G_AC_CURSO, "", 0, 23),
    "prueba_horas": (tr("Horas que dura cada prueba"), _G_AC_PRUEBAS, "", 0.5, 16),
    "n_preguntas": (tr("Cuántas preguntas tiene la prueba teórica"), _G_AC_PRUEBAS, tr("Salen al azar de las preguntas de abajo."), 1, 30),
    "aciertos": (tr("Aciertos para aprobar la teórica"), _G_AC_PRUEBAS, "", 1, 30),
    "repetir_dias": (tr("Días hasta poder repetir una prueba suspendida"), _G_AC_PRUEBAS, tr("0, el mismo día."), 0, 30),
    "fisica_base": (tr("Prueba física: probabilidad de aprobar sin preparación, por ciento"), _G_AC_PRUEBAS, "", 0, 100),
    "fisica_prep": (tr("Prueba física: lo que suma haber ido a todas las clases, por ciento"), _G_AC_PRUEBAS, "", 0, 100),
    "fisica_nivel": (tr("Prueba física: lo que suma cada nivel de aguante, por ciento"), _G_AC_PRUEBAS, "", 0, 50),
    "fisica_herido": (tr("Prueba física: lo que resta ir herido o herida, por ciento"), _G_AC_PRUEBAS, tr("Con menos de la mitad de la salud."), 0, 100),
    "tiro_base": (tr("Prueba de tiro: probabilidad de aprobar sin preparación, por ciento"), _G_AC_PRUEBAS, "", 0, 100),
    "tiro_prep": (tr("Prueba de tiro: lo que suma haber ido a todas las clases, por ciento"), _G_AC_PRUEBAS, "", 0, 100),
    "tiro_nivel": (tr("Prueba de tiro: lo que suma cada nivel de puntería, por ciento"), _G_AC_PRUEBAS, "", 0, 50),
    "jura_prestigio": (tr("Prestigio entre los vecinos al jurar el cargo"), _G_AC_PRUEBAS, "", 0, 50),
}
_DECIMALES_ACADEMIA = ("clase_horas", "prueba_horas")
_LISTAS_ACADEMIA = {
    "instructores": (tr("Quién da las clases"), tr("Uno por línea, como se dice en una frase: la instructora Salcedo, el instructor Brea...")),
    "temas": (tr("Los temas de las clases"), tr("Uno por línea, en orden: la primera clase es el primero.")),
}
_HUECOS_ACADEMIA = {
    "frases_matricula": "{dias}, {desde}, {hasta}", "frases_clase": "{n}, {total}, {tema}, {instructor}, {horas}", "frases_ya_hoy": "{desde}, {hasta}",
    "frases_fuera_hora": "{desde}, {hasta}", "frases_fisica_entra": "{instructor}", "frases_fisica_mal": "{dia}", "frases_tiro_entra": "{instructor}",
    "frases_tiro_bien": "{instructor}", "frases_tiro_mal": "{dia}", "frases_teorica_entra": "{n}, {aciertos}", "frases_teorica_bien": "{bien}, {n}",
    "frases_teorica_mal": "{bien}, {n}, {dia}", "frases_jura": "{instructor}",
}
_ETIQUETAS_ACADEMIA = {
    "frases_matricula": tr("Al matricularte"), "frases_clase": tr("Cada clase"), "frases_ya_hoy": tr("Si hoy ya has ido a clase"),
    "frases_fuera_hora": tr("Fuera del horario de clase"), "frases_fin_clases": tr("Al acabar las clases"),
    "frases_fisica_entra": tr("Empieza la prueba física"), "frases_fisica_bien": tr("Apruebas la física"), "frases_fisica_mal": tr("Suspendes la física"),
    "frases_tiro_entra": tr("Empieza la prueba de tiro"), "frases_tiro_bien": tr("Apruebas la de tiro"), "frases_tiro_mal": tr("Suspendes la de tiro"),
    "frases_teorica_entra": tr("Empieza la teórica"), "frases_teorica_bien": tr("Apruebas la teórica"), "frases_teorica_mal": tr("Suspendes la teórica"),
    "frases_jura": tr("La jura del cargo"), "frases_dejar": tr("Si dejas la academia"),
}

# ---------------------------------------------------------------------- lo dura que es la policía (policia_dureza.py)
_G_DU_SERIE = tr("Por grados")
_G_DU_NIVEL = tr("Según el nivel de búsqueda")
_NUMEROS_DUREZA = {
    "punteria_suave": (tr("Puntería con «más suave», por ciento de la normal"), _G_DU_SERIE, "", 0, 500),
    "punteria_dura": (tr("Puntería con «dura», por ciento"), _G_DU_SERIE, "", 0, 500),
    "punteria_implacable": (tr("Puntería con «implacable», por ciento"), _G_DU_SERIE, "", 0, 500),
    "dano_suave": (tr("Daño con «más suave», por ciento del normal"), _G_DU_SERIE, "", 0, 500),
    "dano_dura": (tr("Daño con «dura», por ciento"), _G_DU_SERIE, "", 0, 500),
    "dano_implacable": (tr("Daño con «implacable», por ciento"), _G_DU_SERIE, "", 0, 500),
    "cadencia_suave": (tr("Tiempo entre disparos con «más suave», por ciento del normal"), _G_DU_SERIE, tr("Menos de 100, disparan más seguido."), 10, 500),
    "cadencia_dura": (tr("Tiempo entre disparos con «dura», por ciento"), _G_DU_SERIE, "", 10, 500),
    "cadencia_implacable": (tr("Tiempo entre disparos con «implacable», por ciento"), _G_DU_SERIE, "", 10, 500),
    "caida_suave": (tr("Puntería que pierden a su máximo alcance con «más suave», por ciento"), _G_DU_SERIE, tr("Cuanto más alto, más fallan de lejos."), 0, 100),
    "caida_normal": (tr("Puntería que pierden a su máximo alcance con «normal», por ciento"), _G_DU_SERIE, tr("Lo de siempre, 60."), 0, 100),
    "caida_dura": (tr("Puntería que pierden a su máximo alcance con «dura», por ciento"), _G_DU_SERIE, "", 0, 100),
    "caida_implacable": (tr("Puntería que pierden a su máximo alcance con «implacable», por ciento"), _G_DU_SERIE, "", 0, 100),
    "nivel_desde": (tr("Nivel de búsqueda desde el que se endurece más"), _G_DU_NIVEL, tr("Con «dura» e «implacable»."), 1, 5),
    "nivel_punteria_dura": (tr("Puntería de más por cada nivel, con «dura», por ciento"), _G_DU_NIVEL, "", 0, 200),
    "nivel_dano_dura": (tr("Daño de más por cada nivel, con «dura», por ciento"), _G_DU_NIVEL, "", 0, 200),
    "nivel_punteria_implacable": (tr("Puntería de más por cada nivel, con «implacable», por ciento"), _G_DU_NIVEL, "", 0, 200),
    "nivel_dano_implacable": (tr("Daño de más por cada nivel, con «implacable», por ciento"), _G_DU_NIVEL, "", 0, 200),
    "punteria_tope": (tr("Probabilidad de acierto más alta, por ciento"), _G_DU_NIVEL, tr("Con los grados que no son el normal: nunca aciertan siempre."), 1, 100),
}


def _campos_de(aj, numeros, decimales=(), listas=None, huecos=None, etiquetas=None):
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in aj._n.items():
        e, grupo, ayuda, minimo, maximo = numeros[k]
        entero = float(serie).is_integer() and k not in decimales
        campos.append(c(k, e, "entero" if entero else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=grupo, defecto=int(serie) if entero else serie))
    for k in aj._l:
        if k in (listas or {}):
            e, ayuda = listas[k]
            campos.append(c(k, e, "textos", ayuda, grupo=tr("Listas")))
            continue
        h = (huecos or {}).get(k, "")
        campos.append(c(k, (etiquetas or {}).get(k) or k.replace("frases_", "").replace("_", " ").capitalize(), "textos",
                        (tr("Una por línea; se dice una al azar. ") + (tr("Huecos: ") + h + "." if h else "")).strip()
                        + tr(" Las marcas como [o|a] eligen la forma del protagonista."), grupo=tr("Frases")))
    return campos


ESQUEMAS = {
    "ajuste_policia_equipo": {"titulo": tr("La policía: compañero, rango, cámara corporal y rendirse"),
                              "resumen": lambda d: tr("Escuadrón de {n} desde el rango {r}").format(n=d.get("escuadron_n", 3), r=d.get("rango_escuadron", 4)),
                              "campos": _campos_ajuste()},
    "ajuste_policia_academia": {"titulo": tr("La academia de policía"),
                                "resumen": lambda d: tr("{n} días de clase y {p} preguntas").format(n=d.get("dias_normal", 5), p=len(d.get("preguntas") or [])),
                                "campos": _campos_de(academia_policia.AJ, _NUMEROS_ACADEMIA, _DECIMALES_ACADEMIA, _LISTAS_ACADEMIA, _HUECOS_ACADEMIA, _ETIQUETAS_ACADEMIA)
                                + [c("preguntas", tr("Preguntas de la prueba teórica"), "lista", tr("En cada prueba salen unas cuantas al azar."), sub="pregunta_examen",
                                     grupo=tr("Las pruebas"))]},
    "ajuste_policia_dureza": {"titulo": tr("Lo dura que es la policía cuando te dispara"),
                              "resumen": lambda d: tr("Implacable: {p} por ciento de puntería y {d} de daño").format(p=d.get("punteria_implacable", 160), d=d.get("dano_implacable", 175)),
                              "campos": _campos_de(policia_dureza.AJ, _NUMEROS_DUREZA)},
}
SECCIONES = [("policia_equipo", tr("La policía: compañero, rango, cámara corporal y rendirse"), "ajuste_policia_equipo"),
             ("policia_academia", tr("La academia de policía"), "ajuste_policia_academia"),
             ("policia_dureza", tr("Lo dura que es la policía cuando te dispara"), "ajuste_policia_dureza")]
assert set(_NUMEROS) == set(policia_equipo.AJ._n)
assert set(_NUMEROS_ACADEMIA) == set(academia_policia.AJ._n) and set(_NUMEROS_DUREZA) == set(policia_dureza.AJ._n)


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    nuevas = [x for x in SECCIONES if not any(s[0] == x[0] for s in secciones)]
    if not nuevas:
        return
    pos = next((k for k, x in enumerate(secciones) if x[0] == "policia_oficio"), len(secciones) - 1) + 1
    secciones[pos:pos] = nuevas
