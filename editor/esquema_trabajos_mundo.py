"""Esquema del editor para los trabajos de los que el mundo ya habla (issue 68, versión 1.8.1; data/datos/trabajos_mundo.json,
juego/trabajos_mundo.py y juego/faenas.py): los números y las frases, las minas, las cooperativas del campo, sus faenas, lo
que se siembra en la parcela y las líneas del ferry; y lo que se añade al contrato fijo (la mejora de la nómina que trae
una misión de la historia, como la mina que pasa a la cooperativa)."""
from juego.i18n import tr
from juego import trabajos_mundo


def c(k, e, t="texto", ayuda="", **kw):
    d = {"k": k, "e": e, "t": t, "ayuda": ayuda}
    d.update(kw)
    return d


_G_MPAGA = tr("La mina: la paga")
_G_MTURNO = tr("La mina: el turno")
_G_MPELI = tr("La mina: peligro y cansancio")
_G_HUELGA = tr("La mina: la huelga")
_G_CAMPO = tr("El campo: los jornales")
_G_TRACTOR = tr("El campo: el tractor")
_G_RECO = tr("El campo: varear, vendimiar y sacos")
_G_PARCELA = tr("La parcela")
_G_FERRY = tr("El ferry: pasaje y marinero")
_G_PATRON = tr("El ferry: el patrón")

# clave: (etiqueta, grupo, ayuda, mínimo, máximo)
_NUMEROS = {
    "mina_paga_turno": (tr("Paga de base de un turno en la mina"), _G_MPAGA, tr("La de una mina que no dice la suya."), 0, 1000000),
    "mina_paga_vagoneta": (tr("Paga por cada vagoneta"), _G_MPAGA, "", 0, 100000),
    "mina_peligrosidad": (tr("Plus de peligrosidad, por ciento de la base"), _G_MPAGA, tr("Solo con el turno entero."), 0, 500),
    "mina_nocturnidad": (tr("Plus de nocturnidad del turno de noche, por ciento de la base"), _G_MPAGA, "", 0, 500),
    "mina_coop_paga": (tr("Mejora de la paga con la cooperativa, por ciento"), _G_MPAGA, tr("Cuando la mina pasa a los mineros."), 0, 500),
    "mina_esquirol_paga": (tr("Lo que paga de más la compañía a un esquirol, por ciento"), _G_MPAGA, "", 0, 500),
    "mina_resta_error": (tr("Lo que resta cada vez que te pierdes en las galerías, por ciento de la base"), _G_MPAGA, "", 0, 100),
    "mina_baja_pct": (tr("Paga de baja tras un accidente grave, por ciento"), _G_MPAGA, "", 0, 100),
    "mina_horas": (tr("Horas que dura un turno"), _G_MTURNO, tr("Lo que pasa el reloj del juego al acabar."), 1, 16),
    "mina_espera_max": (tr("Horas que se puede esperar en la bocamina a que entre el turno"), _G_MTURNO, "", 0, 24),
    "mina_tarde_max": (tr("Horas de retraso con las que aún se entra al turno"), _G_MTURNO, "", 0, 8),
    "mina_jaula_s": (tr("Segundos reales que tarda la jaula"), _G_MTURNO, tr("Intro llega antes."), 1, 60),
    "mina_cruces_min": (tr("Cruces de galerías hasta el tajo, como poco"), _G_MTURNO, "", 1, 20),
    "mina_cruces_max": (tr("Y como mucho"), _G_MTURNO, "", 1, 20),
    "mina_pasos_tramo": (tr("Pasos entre un cruce y el siguiente"), _G_MTURNO, "", 1, 30),
    "mina_barrenos": (tr("Barrenos que hay que perforar"), _G_MTURNO, "", 1, 30),
    "mina_golpes_barreno": (tr("Pulsaciones de Espacio por barreno"), _G_MTURNO, "", 1, 30),
    "mina_refugio_s": (tr("Segundos para llegar al refugio antes de la pega"), _G_MTURNO, "", 1, 60),
    "mina_golpes_sanear": (tr("Golpes de pico para sanear el techo"), _G_MTURNO, "", 1, 30),
    "mina_vagonetas": (tr("Vagonetas de un turno entero"), _G_MTURNO, "", 1, 30),
    "mina_paladas": (tr("Paladas para llenar una vagoneta"), _G_MTURNO, "", 1, 30),
    "mina_empujes": (tr("Empujones hasta el pozo"), _G_MTURNO, "", 1, 30),
    "mina_crujido_cada": (tr("Segundos de media entre un crujido del entibado y el siguiente"), _G_MPELI, tr("Más a menudo con mucho cansancio; menos con la cooperativa."), 5, 3600),
    "mina_grisu_cada": (tr("Segundos de media entre un aviso de grisú y el siguiente"), _G_MPELI, "", 5, 3600),
    "mina_reaccion_s": (tr("Segundos para apartarse de un entibado que cruje"), _G_MPELI, tr("Menos con mucho cansancio."), 1, 60),
    "mina_grisu_s": (tr("Segundos que dura un aviso de grisú"), _G_MPELI, "", 1, 120),
    "mina_riesgo_coop": (tr("Riesgo con la cooperativa, por ciento del de la compañía"), _G_MPELI, tr("Entibado nuevo y más ventilación."), 1, 100),
    "mina_reaccion_coop": (tr("Segundos de más para apartarse con la cooperativa"), _G_MPELI, "", 0, 60),
    "mina_dano_derrumbe": (tr("Salud que quita un derrumbe"), _G_MPELI, "", 0, 100),
    "mina_dano_grisu": (tr("Salud que quita una explosión de grisú"), _G_MPELI, "", 0, 100),
    "mina_dano_voladura": (tr("Salud que quita la pega si no te retiras"), _G_MPELI, "", 0, 100),
    "mina_dano_mareo": (tr("Salud que quita marearse con el gas"), _G_MPELI, "", 0, 100),
    "mina_grave_salud": (tr("Salud por debajo de la cual un accidente es grave"), _G_MPELI, tr("Un accidente grave acaba el turno en el hospital."), 1, 100),
    "mina_cansancio_golpe": (tr("Cansancio de cada golpe, palada o empujón"), _G_MPELI, tr("También en el campo, al varear o cortar."), 0, 50),
    "mina_cansancio_paso": (tr("Cansancio de cada paso por las galerías"), _G_MPELI, "", 0, 50),
    "mina_descanso": (tr("Cansancio que quita descansar con la R"), _G_MPELI, tr("En todos los trabajos de la mina y el campo."), 1, 100),
    "mina_agotado": (tr("Cansancio desde el que estás agotado"), _G_MPELI, tr("Más lento para reaccionar y más accidentes."), 1, 100),
    "esquirol_prestigio": (tr("Prestigio que cuesta cruzar el piquete"), _G_HUELGA, "", 0, 100),
    "piquete_prestigio": (tr("Prestigio que da unirse al piquete"), _G_HUELGA, "", 0, 100),
    "piquete_animo": (tr("Ánimo que da unirse al piquete"), _G_HUELGA, "", 0, 100),
    "piquete_horas": (tr("Horas en el piquete"), _G_HUELGA, "", 0.25, 12),
    "campo_horas": (tr("Horas que dura un jornal entero en el campo"), _G_CAMPO, "", 0.5, 16),
    "campo_jornal": (tr("Jornal de base de una faena que no dice el suyo"), _G_CAMPO, "", 0, 100000),
    "campo_sin_confianza": (tr("Lo que se paga, por ciento, a quien aún no se ha ganado la confianza"), _G_CAMPO, tr("La de la misión de la cooperativa."), 1, 100),
    "campo_surcos": (tr("Surcos de una faena con el tractor"), _G_TRACTOR, "", 1, 30),
    "campo_largo": (tr("Metros de un surco"), _G_TRACTOR, "", 10, 1000),
    "campo_vel": (tr("Metros por segundo del tractor"), _G_TRACTOR, "", 0.5, 20),
    "campo_deriva": (tr("Lo que se tuerce el tractor solo, en metros por segundo"), _G_TRACTOR, "", 0, 5),
    "campo_deriva_lluvia": (tr("Y con el suelo mojado"), _G_TRACTOR, "", 0, 5),
    "campo_volante": (tr("Metros que corrige cada toque de volante"), _G_TRACTOR, "", 0.05, 3),
    "campo_margen": (tr("Metros a un lado del surco que aún cuentan como bien"), _G_TRACTOR, "", 0.05, 5),
    "campo_fuera": (tr("Metros a los que te sales del surco"), _G_TRACTOR, "", 0.1, 10),
    "campo_cabecera": (tr("Metros antes del final en que se avisa de la cabecera"), _G_TRACTOR, "", 2, 100),
    "campo_paga_surco": (tr("Paga por surco bien hecho"), _G_TRACTOR, "", 0, 100000),
    "campo_arboles": (tr("Árboles o cepas de una recolección"), _G_RECO, "", 1, 30),
    "campo_ramas_min": (tr("Ramas con fruto por árbol, como poco"), _G_RECO, "", 1, 20),
    "campo_ramas_max": (tr("Y como mucho"), _G_RECO, "", 1, 20),
    "campo_kg_rama": (tr("Kilos de cada rama"), _G_RECO, "", 0.1, 1000),
    "campo_cubo_kg": (tr("Kilos que caben en el cubo de vendimia"), _G_RECO, "", 1, 1000),
    "campo_euros_kg": (tr("Euros por kilo de una faena que no dice los suyos"), _G_RECO, "", 0, 1000),
    "campo_sacos": (tr("Sacos de una faena de carga"), _G_RECO, "", 1, 50),
    "campo_pasos_remolque": (tr("Pasos hasta el remolque"), _G_RECO, "", 1, 20),
    "campo_euros_saco": (tr("Euros por saco de una faena que no dice los suyos"), _G_RECO, "", 0, 10000),
    "campo_cansancio_saco": (tr("Cansancio de cada saco"), _G_RECO, "", 0, 100),
    "campo_espalda": (tr("Cansancio desde el que un saco da un tirón en la espalda"), _G_RECO, "", 1, 100),
    "campo_dano_espalda": (tr("Salud que quita el tirón"), _G_RECO, "", 0, 100),
    "parcela_precio": (tr("Alquiler de la parcela de una cooperativa que no dice el suyo"), _G_PARCELA, "", 0, 100000),
    "parcela_dias": (tr("Días de cada alquiler"), _G_PARCELA, "", 1, 365),
    "parcela_agua_dia": (tr("Agua que pierde la parcela cada día"), _G_PARCELA, tr("De 100. La lluvia la sube."), 0, 100),
    "parcela_agua_verano": (tr("Agua que pierde cada día en verano"), _G_PARCELA, "", 0, 100),
    "parcela_hierba_dia": (tr("Malas hierbas que crecen cada día"), _G_PARCELA, "", 0, 100),
    "parcela_dano_seca": (tr("Salud que pierde el cultivo un día seco"), _G_PARCELA, "", 0, 100),
    "parcela_dano_hierba": (tr("Salud que pierde con muchas malas hierbas"), _G_PARCELA, "", 0, 100),
    "parcela_dano_fuera": (tr("Salud que pierde un día fuera de su estación"), _G_PARCELA, "", 0, 100),
    "parcela_mejora": (tr("Salud que gana un día bien cuidado"), _G_PARCELA, "", 0, 100),
    "parcela_labrada": (tr("Salud de más si se siembra en tierra labrada"), _G_PARCELA, tr("Más salud, más kilos."), 0, 100),
    "parcela_pasada_dias": (tr("Días que aguanta la cosecha lista sin echarse a perder"), _G_PARCELA, "", 1, 60),
    "parcela_regar_horas": (tr("Horas de regar"), _G_PARCELA, "", 0.25, 12),
    "parcela_escardar_horas": (tr("Horas de escardar"), _G_PARCELA, "", 0.25, 12),
    "parcela_cosechar_horas": (tr("Horas de cosechar"), _G_PARCELA, "", 0.25, 12),
    "parcela_labrar_surcos": (tr("Surcos para labrar la parcela"), _G_PARCELA, "", 1, 20),
    "parcela_precio_var": (tr("Lo que sube o baja cada día el precio de la cosecha, por ciento"), _G_PARCELA, "", 0, 100),
    "parcela_abono_max": (tr("Abono máximo que admite la parcela"), _G_PARCELA, tr("Cada nivel gasta estiércol al abonar."), 0, 10),
    "parcela_abono_rendimiento": (tr("Kilos de más por cada nivel de abono, por ciento"), _G_PARCELA, "", 0, 100),
    "parcela_abono_estiercol": (tr("Unidades de estiércol que gasta cada abonado"), _G_PARCELA, "", 1, 1000),
    "parcela_abono_horas": (tr("Horas de abonar la parcela"), _G_PARCELA, "", 0.25, 12),
    "ferry_espera_max": (tr("Horas que se puede esperar en la terminal"), _G_FERRY, "", 0, 24),
    "ferry_cafe": (tr("Precio del café a bordo"), _G_FERRY, "", 0, 1000),
    "ferry_bocadillo": (tr("Precio del bocadillo a bordo"), _G_FERRY, "", 0, 1000),
    "ferry_mareo_pct": (tr("Probabilidad de marearse con mala mar, por ciento"), _G_FERRY, "", 0, 100),
    "ferry_seg": (tr("Segundos reales de cada momento de la travesía"), _G_FERRY, tr("Intro pasa antes."), 1, 60),
    "marinero_orden_s": (tr("Segundos para cumplir una voz del contramaestre"), _G_FERRY, "", 1, 30),
    "marinero_ordenes": (tr("Voces al zarpar"), _G_FERRY, "", 1, 30),
    "marinero_sucesos": (tr("Cosas que pasan en la travesía"), _G_FERRY, "", 0, 20),
    "marinero_resta": (tr("Lo que resta cada fallo de la paga del marinero, por ciento"), _G_FERRY, "", 0, 100),
    "marinero_estachas": (tr("Intentos de lanzar la estacha"), _G_FERRY, "", 1, 10),
    "patron_metros": (tr("Metros de la travesía de una línea que no dice los suyos"), _G_PATRON, "", 200, 100000),
    "patron_canal": (tr("Metros del canal balizado a la salida y a la llegada"), _G_PATRON, "", 0, 10000),
    "patron_ancho": (tr("Metros a cada lado de la derrota que tiene el canal"), _G_PATRON, "", 5, 1000),
    "patron_lim_canal": (tr("Límite en el canal, en nudos"), _G_PATRON, "", 1, 60),
    "patron_lim_mar": (tr("Límite en mar abierto, en nudos"), _G_PATRON, "", 1, 60),
    "patron_vel_max": (tr("Nudos del ferry a toda máquina"), _G_PATRON, "", 1, 60),
    "patron_puntos": (tr("Puntos avante del telégrafo"), _G_PATRON, "", 1, 10),
    "patron_timon": (tr("Grados de cada toque de timón"), _G_PATRON, "", 1, 45),
    "patron_deriva": (tr("Lo que empuja la mar a un lado"), _G_PATRON, "", 0, 20),
    "patron_deriva_lluvia": (tr("Y con mal tiempo"), _G_PATRON, "", 0, 20),
    "patron_atraque_vel": (tr("Nudos a los que, como mucho, se llega al muelle"), _G_PATRON, tr("Más rápido, golpe al muelle."), 0.1, 20),
    "patron_megafonia": (tr("Metros del muelle desde los que hay que anunciar la llegada"), _G_PATRON, "", 50, 10000),
    "patron_velero_cada": (tr("Segundos de media entre un velero y el siguiente"), _G_PATRON, "", 5, 3600),
    "patron_velero_s": (tr("Segundos para avisar al velero con la bocina"), _G_PATRON, "", 1, 60),
    "patron_queja": (tr("Lo que resta cada queja del pasaje, por ciento"), _G_PATRON, "", 0, 100),
    "patron_multa_golpe": (tr("Sanción por golpear el muelle"), _G_PATRON, "", 0, 100000),
    "patron_multa_canal": (tr("Sanción por salirse del canal"), _G_PATRON, "", 0, 100000),
    "patron_multa_exceso": (tr("Sanción por exceso de velocidad"), _G_PATRON, "", 0, 100000),
    "patron_puntual_extra": (tr("Extra por llegar a la hora, por ciento"), _G_PATRON, "", 0, 500),
    "patron_escala": (tr("Lo que corre el tiempo en el puente"), _G_PATRON, tr("Veces más rápido que la realidad, para que una travesía no dure una hora."), 1, 60),
}
_FRASES = {
    "frases_mina_jaula": (tr("La mina: bajar en la jaula"), "{metros} y {planta}"), "frases_mina_abajo": (tr("La mina: abajo"), "{planta}"),
    "frases_mina_cruce": (tr("La mina: un cruce"), ""), "frases_mina_ciega": (tr("La mina: galería sin salida"), ""), "frases_mina_bien": (tr("La mina: buen camino"), ""),
    "frases_mina_tajo": (tr("La mina: el tajo"), "{capataz} y {barrenos}"), "frases_mina_barreno": (tr("La mina: barreno hecho"), "{n} y {total}"),
    "frases_mina_pega": (tr("La mina: ¡pega!"), "{segundos}"), "frases_mina_pega_bien": (tr("La mina: la pega, desde el refugio"), ""),
    "frases_mina_pega_mal": (tr("La mina: la pega te alcanza"), ""), "frases_mina_sanear": (tr("La mina: sanear el techo"), ""),
    "frases_mina_saneado": (tr("La mina: techo saneado"), ""), "frases_mina_cargar": (tr("La mina: a cargar"), ""), "frases_mina_llena": (tr("La mina: vagoneta llena"), ""),
    "frases_mina_vagoneta": (tr("La mina: vagoneta en el pozo"), "{n} y {total}"), "frases_mina_cumplido": (tr("La mina: turno cumplido"), ""),
    "frases_mina_crujido": (tr("La mina: cruje el entibado"), "{lado}"), "frases_mina_crujido_bien": (tr("La mina: te apartas a tiempo"), ""),
    "frases_mina_derrumbe": (tr("La mina: derrumbe"), ""), "frases_mina_grisu": (tr("La mina: grisú"), ""), "frases_mina_grisu_bien": (tr("La mina: el grisú se va"), ""),
    "frases_mina_grisu_explota": (tr("La mina: explota el grisú"), ""), "frases_mina_mareo": (tr("La mina: te mareas con el gas"), ""),
    "frases_mina_agotado": (tr("Agotado"), ""), "frases_mina_descanso": (tr("Descansar"), ""), "frases_mina_herido": (tr("La mina: herido leve"), ""),
    "frases_mina_grave": (tr("La mina: accidente grave"), "{euros}"), "frases_mina_paga": (tr("La mina: la paga"), "{euros} y {detalle}"),
    "frases_mina_coop": (tr("La mina, de la cooperativa"), ""), "frases_mina_huelga": (tr("La mina, en huelga"), ""), "frases_piquete": (tr("Con el piquete"), ""),
    "frases_esquirol": (tr("Cruzas el piquete"), ""), "frases_anselmo": (tr("El campo: el jefe de la cooperativa"), "{jefe}"),
    "frases_anselmo_desconfia": (tr("El campo: el jefe aún no se fía"), "{jefe}"), "frases_tractor": (tr("El campo: subir al tractor"), "{surcos} y {largo}"),
    "frases_surco_bien": (tr("Surco derecho"), "{n} y {total}"), "frases_surco_regular": (tr("Surco torcido"), "{n} y {total}"), "frases_cabecera": (tr("La cabecera"), ""),
    "frases_ribazo": (tr("Te pasas de la cabecera"), ""), "frases_fuera_surco": (tr("Te sales del surco"), ""),
    "frases_recoleccion": (tr("Empieza una recolección"), "{faena}, {arboles}, {plantas} y {accion}"), "frases_arbol_fin": (tr("Árbol terminado"), "{planta} y {kg}"),
    "frases_recoger_manta": (tr("Recoger la manta"), ""), "frases_cubo_lleno": (tr("El cubo lleno"), ""), "frases_sacos": (tr("Empiezan los sacos"), "{sacos}"),
    "frases_espalda": (tr("Un tirón en la espalda"), ""), "frases_campo_paga": (tr("El campo: la paga"), "{jefe}, {euros} y {detalle}"),
    "frases_campo_lluvia": (tr("El campo: con lluvia no se puede"), ""), "frases_parcela_alquiler": (tr("Alquilar la parcela"), "{jefe} y {dias}"),
    "frases_parcela_siembra": (tr("Sembrar"), "{cultivo} y {dias}"), "frases_parcela_regar": (tr("Regar"), ""), "frases_parcela_escardar": (tr("Escardar"), "{horas}"),
    "frases_parcela_lista": (tr("La cosecha está lista"), "{cultivo}"), "frases_parcela_seca": (tr("La parcela está seca"), "{cultivo}"),
    "frases_parcela_pasada": (tr("Se pasa la cosecha"), "{cultivo}"), "frases_parcela_cosecha": (tr("Cosechar"), "{cultivo} y {kg}"),
    "frases_parcela_venta": (tr("Vender la cosecha"), "{jefe}, {euros}, {kg} y {cultivo}"), "frases_parcela_vence": (tr("Se acaba el alquiler"), ""),
    "frases_parcela_perdida": (tr("Se pierde la parcela"), ""), "frases_ferry_embarque": (tr("El ferry: embarcar"), "{barco} y {destino}"),
    "frases_ferry_bienvenida": (tr("El ferry: bienvenida por megafonía"), "{barco}, {destino} y {minutos}"), "frases_ferry_cafeteria_abre": (tr("El ferry: abre la cafetería"), ""),
    "frases_ferry_mar": (tr("El ferry: el mar"), ""), "frases_ferry_delfines": (tr("El ferry: delfines"), ""), "frases_ferry_picado": (tr("El ferry: mala mar"), ""),
    "frases_ferry_mareo": (tr("El ferry: te mareas"), ""), "frases_ferry_llegada": (tr("El ferry: aviso de llegada"), "{destino}"),
    "frases_ferry_atraca": (tr("El ferry: atraca"), "{destino} y {hora}"), "frases_marinero": (tr("Marinero: empieza el turno"), "{contramaestre}"),
    "frases_marinero_orden_bien": (tr("Marinero: voz cumplida"), ""), "frases_marinero_orden_mal": (tr("Marinero: voz fallada"), "{contramaestre}"),
    "frases_marinero_estacha": (tr("Marinero: lanzar la estacha"), "{destino}"), "frases_marinero_estacha_bien": (tr("Marinero: estacha en el bolardo"), ""),
    "frases_marinero_estacha_mal": (tr("Marinero: estacha al agua"), ""), "frases_marinero_paga": (tr("Marinero: la paga"), "{euros} y {detalle}"),
    "frases_patron": (tr("Patrón: subir al puente"), "{barco}, {destino} y {distancia}"), "frases_patron_paga": (tr("Patrón: la paga"), "{destino}, {euros} y {detalle}"),
    "frases_patron_golpe": (tr("Patrón: golpe al muelle"), ""), "frases_patron_canal": (tr("Patrón: fuera del canal"), "{lado}"),
    "frases_patron_velero": (tr("Patrón: un velero"), "{lado}"), "frases_patron_velero_bien": (tr("Patrón: el velero se aparta"), ""),
    "frases_patron_velero_mal": (tr("Patrón: el velero por la proa"), ""), "frases_patron_sin_megafonia": (tr("Patrón: sin anunciar la llegada"), ""),
}
_ENTEROS = ("mina_paga_turno", "mina_paga_vagoneta", "mina_cruces_min", "mina_cruces_max", "mina_pasos_tramo", "mina_barrenos", "mina_golpes_barreno",
            "mina_golpes_sanear", "mina_vagonetas", "mina_paladas", "mina_empujes", "campo_surcos", "campo_arboles", "campo_ramas_min", "campo_ramas_max",
            "campo_sacos", "campo_pasos_remolque", "parcela_precio", "parcela_dias", "parcela_pasada_dias", "parcela_labrar_surcos", "ferry_cafe", "ferry_bocadillo",
            "marinero_ordenes", "marinero_sucesos", "marinero_estachas", "patron_puntos", "patron_multa_golpe", "patron_multa_canal", "patron_multa_exceso")


def _campos_ajuste():
    campos = [c("id", tr("Identificador"), req=True, defecto="general", ayuda=tr("Déjalo en general: solo se usa el primero."))]
    for k, serie in trabajos_mundo.AJ._n.items():
        e, grupo, ayuda, minimo, maximo = _NUMEROS[k]
        campos.append(c(k, e, "entero" if k in _ENTEROS else "decimal", ayuda, minimo=minimo, maximo=maximo, grupo=grupo,
                        defecto=int(serie) if float(serie).is_integer() else serie))
    for k in trabajos_mundo.AJ._l:
        e, huecos = _FRASES[k]
        campos.append(c(k, e, "textos", (tr("Una por línea; se dice una al azar. ") + (tr("Huecos: ") + huecos + "." if huecos else "")).strip(), grupo=tr("Frases")))
    return campos


ESTACIONES = [("primavera", tr("Primavera")), ("verano", tr("Verano")), ("otoño", tr("Otoño")), ("invierno", tr("Invierno"))]
TIPOS_FAENA = [("tractor", tr("Con el tractor: arar o cosechar siguiendo el surco")), ("recoleccion", tr("Recolección: varear o cortar rama a rama")),
               ("sacos", tr("Cargar sacos en el remolque"))]

ESQUEMAS = {
    "ajuste_trabajos_mundo": {"titulo": tr("La mina, el campo y el ferry: números y frases"),
                              "resumen": lambda d: tr('Mina: {get} euros el turno').format(get=d.get("mina_paga_turno", 420)),
                              "campos": _campos_ajuste()},
    "mina": {"titulo": tr("Mina"), "resumen": lambda d: tr('{get}, en {get2}').format(get=d.get("nombre", "?"), get2=d.get("lugar", "?")), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True),
        c("lugar", tr("Lugar del mapa"), "ref", tr("Un lugar que ya está en el mapa: al entrar, abre la bocamina."), ref="lugar", req=True),
        c("compania", tr("De quién es, con su artículo"), ayuda=tr("Va en mitad de una frase: la Compañía Minera de Belmonte.")),
        c("cooperativa", tr("De quién es después de la misión de la cooperativa"), ayuda=tr("Con su artículo.")),
        c("mision_huelga", tr("Misión desde la que hay huelga"), "ref", tr("Desde que la acabas hasta que acabas la de la cooperativa, la mina está en huelga: piquete o esquirol."), ref="mision"),
        c("mision_coop", tr("Misión con la que pasa a la cooperativa"), "ref", tr("Desde entonces, más paga, mejor nómina y menos riesgo."), ref="mision"),
        c("empleo", tr("Contrato fijo de la mina"), "ref", tr("Se firma en la bocamina o en la oficina de empleo."), ref="empleo_fijo"),
        c("hospital", tr("Hospital al que te llevan tras un accidente grave"), "ref", ref="lugar"),
        c("capataz", tr("Quién te recibe en el tajo"), ayuda=tr("Con su artículo, si lo lleva: Ramiro, el capataz.")),
        c("plantas", tr("Plantas que tiene"), "entero", minimo=1, maximo=20, defecto=3),
        c("paga_turno", tr("Paga de base de un turno"), "entero", tr("Sin valor, la de los números."), minimo=0, maximo=1000000),
        c("paga_vagoneta", tr("Paga por vagoneta"), "entero", tr("Sin valor, la de los números."), minimo=0, maximo=100000)]},
    "campo_coop": {"titulo": tr("Cooperativa del campo"), "resumen": lambda d: tr('{get}: {get2}').format(get=d.get("nombre", "?"), get2=d.get("jefe", "?")), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True),
        c("lugar", tr("Lugar del mapa"), "ref", tr("Un lugar que ya está en el mapa: al entrar, abre la cooperativa."), ref="lugar", req=True),
        c("jefe", tr("Quién la lleva"), ayuda=tr("Va al principio de una frase: El tío Anselmo.")),
        c("mision_confianza", tr("Misión con la que se gana su confianza"), "ref", tr("Hasta acabarla, solo los sacos y a precio de forastero."), ref="mision"),
        c("empleo", tr("Contrato fijo del campo"), "ref", ref="empleo_fijo"),
        c("parcela_precio", tr("Alquiler de su parcela"), "entero", tr("Sin valor, el de los números."), minimo=0, maximo=100000)]},
    "faena_campo": {"titulo": tr("Faena del campo"), "resumen": lambda d: tr('{get}: {get2}').format(get=d.get("nombre", "?"), get2=", ".join(d.get("estaciones") or []) or tr("todo el año")), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True),
        c("tipo", tr("Cómo se juega"), "opcion", ops=TIPOS_FAENA, req=True, defecto="sacos"),
        c("campo", tr("Solo en esta cooperativa"), "texto", tr("El identificador de la cooperativa. Sin valor, en todas.")),
        c("estaciones", tr("Estaciones en que se hace"), "refs", tr("Sin marcar ninguna, todo el año."), ref="estacion_campo"),
        c("lluvia", tr("Se puede hacer con lluvia"), "si_no"),
        c("confianza", tr("Pide la confianza del jefe"), "si_no", tr("Hasta acabar su misión, no la ofrece.")),
        c("desc", tr("Descripción"), "largo", tr("Se dice como ayuda en el menú.")),
        c("jornal", tr("Jornal de base"), "entero", minimo=0, maximo=100000),
        c("surcos", tr("Surcos, con el tractor"), "entero", minimo=1, maximo=30),
        c("largo", tr("Metros de cada surco"), "entero", minimo=10, maximo=1000),
        c("paga_surco", tr("Paga por surco"), "entero", minimo=0, maximo=100000),
        c("arboles", tr("Árboles o cepas, en una recolección"), "entero", minimo=1, maximo=30),
        c("euros_kg", tr("Euros por kilo, en una recolección"), "decimal", minimo=0, maximo=1000),
        c("sonido", tr("Sonido al varear o cortar"), "ref", ref="sonido"),
        c("accion", tr("Qué se hace con Espacio"), ayuda=tr("En infinitivo: varear la rama, cortar el racimo.")),
        c("planta", tr("Cómo se llama cada planta, con su artículo"), ayuda=tr("el olivo, la cepa.")),
        c("plantas", tr("Y en plural, con dónde están"), ayuda=tr("Va detrás de cuántas son: olivos en la finca, cepas en la viña.")),
        c("cubo", tr("Se recoge en cubo"), "si_no", tr("Con sí, hay que vaciar el cubo en el remolque cuando se llena; con no, se recogen las mantas en cada árbol.")),
        c("sacos", tr("Sacos, en una carga"), "entero", minimo=1, maximo=50),
        c("euros_saco", tr("Euros por saco"), "entero", minimo=0, maximo=10000)]},
    "cultivo": {"titulo": tr("Cultivo de la parcela"), "resumen": lambda d: tr('{get}: {get2} días').format(get=d.get("nombre", "?"), get2=d.get("dias", 7)), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre"), req=True, ayuda=tr("En minúscula, como va en una frase: tomates, trigo.")),
        c("siembra", tr("Estaciones en que se siembra"), "refs", ref="estacion_campo", req=True),
        c("crece", tr("Estaciones en que crece bien"), "refs", tr("Fuera de ellas sufre cada día. Sin marcar, las de la siembra."), ref="estacion_campo"),
        c("dias", tr("Días hasta la cosecha"), "entero", minimo=1, maximo=120, defecto=7, req=True),
        c("kg", tr("Kilos de una cosecha perfecta"), "entero", minimo=1, maximo=100000, defecto=100, req=True),
        c("precio_kg", tr("Euros por kilo en la cooperativa"), "decimal", minimo=0, maximo=10000, defecto=1),
        c("semilla", tr("Precio de la semilla"), "entero", minimo=0, maximo=100000, defecto=20)]},
    "linea_ferry": {"titulo": tr("Línea del ferry"), "resumen": lambda d: tr('{get}: {get2}').format(get=d.get("nombre", "?"), get2=", ".join(d.get("salidas") or [])), "campos": [
        c("id", tr("Identificador"), req=True),
        c("nombre", tr("Nombre, con su artículo"), req=True),
        c("barco", tr("Nombre del barco"), req=True),
        c("origen", tr("Terminal de salida"), "ref", tr("Un lugar que ya está en el mapa: la terminal del ferry del puerto."), ref="lugar", req=True),
        c("destino", tr("Terminal de llegada"), "ref", tr("Un lugar que ya está en el mapa: el muelle de la isla. Desde allí sale la vuelta."), ref="lugar", req=True),
        c("salidas", tr("Horas de salida a la ida"), "textos", tr("Una por línea, como 08:00. 00:00 es medianoche."), req=True),
        c("vueltas", tr("Horas de salida a la vuelta"), "textos", tr("Una por línea. Sin valor, las de la ida.")),
        c("minutos", tr("Minutos que dura la travesía"), "entero", minimo=5, maximo=1440, defecto=50),
        c("precio", tr("Precio del billete"), "entero", minimo=0, maximo=100000, defecto=18),
        c("paga_marinero", tr("Paga de una travesía de marinero"), "entero", minimo=0, maximo=100000, defecto=140),
        c("paga_patron", tr("Paga de una travesía de patrón"), "entero", minimo=0, maximo=100000, defecto=320),
        c("metros", tr("Metros de la travesía, desde el puente"), "entero", minimo=200, maximo=100000, defecto=2400),
        c("titulo", tr("Licencia que pide para llevarlo"), "ref", ref="titulo_estudios"),
        c("empleo", tr("Contrato fijo de la naviera"), "ref", ref="empleo_fijo")]},
}
SECCIONES = [("trabajos_mundo", tr("La mina, el campo y el ferry: números y frases"), "ajuste_trabajos_mundo"), ("minas", tr("Minas"), "mina"),
             ("campos", tr("Cooperativas del campo"), "campo_coop"), ("faenas_campo", tr("Faenas del campo"), "faena_campo"),
             ("cultivos", tr("Cultivos de la parcela"), "cultivo"), ("lineas_ferry", tr("Líneas del ferry"), "linea_ferry")]
CAMPOS_EMPLEO = [c("mejora_mision", tr("Misión que mejora la nómina"), "ref", tr("Desde que la acabas, la nómina de todos los puestos sube. Como la mina cuando pasa a la cooperativa."), ref="mision"),
                 c("mejora_pct", tr("Cuánto sube, por ciento"), "entero", minimo=0, maximo=500)]


def aplicar(esquemas, secciones):
    esquemas.update(ESQUEMAS)
    campos = esquemas.get("empleo_fijo", {}).get("campos")
    if campos is not None:
        for cp in CAMPOS_EMPLEO:
            if not any(x["k"] == cp["k"] for x in campos):
                campos.insert(len(campos) - 1, dict(cp))
    pos = next((k for k, x in enumerate(secciones) if x[0] == "lineas_tren"), len(secciones) - 1) + 1
    secciones[pos:pos] = SECCIONES
