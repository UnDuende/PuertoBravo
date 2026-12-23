"""Menús del contenido para adultos: activación, vida social, sustancias, clubes y proveedores."""
from .i18n import tr
import random

from . import aspecto_gente
from . import encuentros, suenos
from .adultos import FASES
from .menus import Dialogo, Menu, Opcion


def _volver_al_juego(p):
    while len(p.app.pila) > 1 and p.app.pila[-1] is not p:
        p.app.pila.pop()
    p.app.teclas.clear()


# ================================================================== activación
def alternar_modo(app):
    cfg = app.cfg
    if cfg["adultos"]:
        cfg["adultos"] = False
        app.aplicar_adultos()
        app.decir(tr("Contenido para adultos desactivado. Esos lugares y opciones desaparecen del juego."), True)
        return

    def si():
        cfg["adultos"] = True
        cfg.guardar()
        app.aplicar_adultos()
        app.cerrar(m)
        app.decir(tr("Contenido para adultos activado. En el móvil aparecen Vida social y Sustancias, y en las ciudades hay clubes nocturnos y proveedores. "
                  "Con Mayúsculas Z abres tus sustancias."), True)

    m = Menu(app, tr("El contenido para adultos incluye relaciones sentimentales y sexuales, compañía de pago, drogas y venta de drogas, siempre sin escenas explícitas. ¿Eres mayor de 18 años y quieres activarlo?"),
             [Opcion(tr("No, dejarlo desactivado"), lambda: app.cerrar(m),
                     ayuda=tr("Todo sigue como está: sin relaciones sexuales, compañía de pago ni drogas. Puedes activarlo cuando quieras desde las opciones.")),
              Opcion(tr("Sí, soy mayor de 18 años: activarlo"), si,
                     ayuda=tr("En el móvil aparecen Vida social y Sustancias, y en las ciudades, clubes nocturnos y proveedores. Se desactiva desde las opciones cuando quieras."))])
    app.abrir(m)


# ================================================================== vida social
def vida_social(p, directo=None):
    app = p.app
    j = p.j
    aqui = p.lugar_cercano(16)

    def ficha(pers):
        pid = pers["id"]
        nuevo = pid not in j.relaciones

        def en_persona():
            return encuentros.cara_a_cara(p, pers)

        def en_coche(que):
            """Vas en su coche: lo que no se hace en un coche lo dice quien conduce (con `que`, la frase). True si lo ha dicho."""
            if not encuentros.en_su_coche(p, pers):
                return False
            app.son("error")
            app.decir(encuentros.coche_txt(p, pers, que), True)
            return True

        def exige(f, mision=False, coche=None):
            """Lo que se hace cara a cara: si no estáis juntos, se dice dónde anda y qué se puede hacer por teléfono. Con
            `coche`, además, no se hace yendo en su coche."""
            def g(*a):
                if not en_persona():
                    app.son("error")
                    app.decir(encuentros.lejos_txt(p, pers), True)
                    return None
                if coche and en_coche(coche):
                    return None
                if mision and p.mision:
                    app.son("error")
                    app.decir(tr("Estás en mitad de una misión. Esto, mejor cuando acabes."), True)
                    return None
                return f(*a)
            return g

        def en_mi_mapa():
            return encuentros.juntos(p, pers) or encuentros.misma_localidad(p, pers)    # también si vive contigo aquí (foro 907, 1.8.4)

        def lejos():
            l = encuentros.base(p, pers)
            app.son("error")
            app.decir(tr('{nombre} está en {v}. Para quedar tenéis que estar en la misma localidad.').format(nombre=(pers['nombre']), v=(p.nombre_lugar(l) if l else tr('otra localidad'))), True)

        def charlar():
            r = p.relacion(pid)
            cara = en_persona()
            if not cara and not encuentros.en_persona_activo(p) and not en_mi_mapa():
                return lejos()
            if p._hecho_hoy(r, "charla"):
                app.decir(tr('Ya habéis hablado hoy. {nombre} tiene cosas que hacer.').format(nombre=(pers['nombre'])), True)
                return
            if p.hielo_ex(r):                                    # recién rota la relación: corta o cuelga, y no acerca nada
                if not cara:
                    p.son("movil", cat="interfaz", vol=0.6)
                app.decir(p.frase_hielo("charla" if cara else "llamada", pers), True)
                return
            if cara:
                p.sumar_afinidad(pid, 3)
                p.cambiar_animo(2)
                comenta = p.vp_comentario("pareja" if j.pareja == pid else "calle", pers["nombre"], pers)      # tu aspecto nuevo (vida_protagonista.py)
                if comenta:
                    app.decir(comenta, True)
                    return
                gusto = p.vs_descubrir("s:" + pid, pers["nombre"], pers, pers.get("genero", "h"))      # a veces descubres un gusto suyo (vida_sigue.py)
                app.decir(tr('Charláis un rato. {choice} Ahora {afinidad_txt}.').format(choice=(random.choice([tr('Te cuenta cómo le ha ido el día.'), tr('Os reís de una tontería.'), tr('Te pregunta por tu vida.'), tr('Te habla de sus planes.')])), afinidad_txt=(p.afinidad_txt(r))) + (" " + gusto if gusto else ""), True)
                return
            p.son("movil", cat="interfaz", vol=0.6)
            p.sumar_afinidad(pid, encuentros.AJ.entero("llamada_afinidad"))
            p.cambiar_animo(1)
            app.decir(tr('Llamas a {nombre}. {choice} Ahora {afinidad_txt}.').format(nombre=(pers['nombre']), choice=(random.choice([tr('Habláis un rato de nada en particular.'), tr('Te cuenta en dos frases cómo va su día.'), tr('Se alegra de oírte.'), tr('Os reís por teléfono de una tontería.')])), afinidad_txt=(p.afinidad_txt(r))), True)

        def cita(act):
            def f():
                r = p.relacion(pid)
                if p.hielo_ex(r):
                    app.son("error")
                    app.decir(p.frase_hielo("cita", pers), True)
                    return
                from . import estadio
                if estadio.es_plan(act) and p.est_cita_partido() is None:     # ir al fútbol: solo un día con partido en casa (estadio.py)
                    app.son("error")
                    app.decir(p.est_sin_partido_txt(), True)
                    return
                if en_coche("cita"):                             # ya vais juntos en su coche: que te lleve al sitio
                    return
                if encuentros.en_persona_activo(p):              # cara a cara: se viene contigo y el plan pasa al llegar al sitio
                    if not en_persona():
                        app.son("error")
                        app.decir(encuentros.lejos_txt(p, pers) + tr(" Para una cita, propón quedar."), True)
                        return
                    if p.mision:
                        app.son("error")
                        app.decir(tr("Estás en mitad de una misión. La cita, mejor cuando acabes."), True)
                        return
                    if j.estrellas:
                        app.son("error")
                        app.decir(tr("Con la policía detrás no es momento de citas."), True)
                        return
                    if r["afinidad"] < 10:
                        app.decir(tr('{nombre} apenas te conoce. Charlad primero algún día.').format(nombre=(pers['nombre'])), True)
                        return
                    if r.get("hoy", {}).get("cita") == p.dia:
                        app.decir(tr("Ya habéis quedado hoy. Mejor otro día."), True)
                        return
                    from . import sistemas
                    if p.acompanante and p.acompanante.get("pid") == pid:
                        if not encuentros.sitios_de(act):
                            app.decir(tr('Ya vais juntos. Seguid paseando.'), True)
                            return
                        p.acompanante["plan"] = act["id"]
                        sitio = encuentros.sitio_para(p, act, p.lugar_cercano(16) or encuentros.base(p, pers))
                        _volver_al_juego(p)
                        if sitio is not None:
                            p.gps_a_lugar(sitio)
                        p.decir(tr('{nombre}: el plan pasa al llegar a {v}.').format(nombre=(act['nombre']), v=(sitio.nombre if sitio else tr('un sitio que sirva'))), True)
                        return
                    if sistemas.empezar_paseo(p, pers, plan=act if encuentros.sitios_de(act) else None):
                        _volver_al_juego(p)
                    return
                if not en_mi_mapa():
                    return lejos()
                if j.estrellas:
                    app.son("error")
                    app.decir(tr("Con la policía detrás no es momento de citas."), True)
                    return
                if r["afinidad"] < 10:
                    app.decir(tr('{nombre} apenas te conoce. Charlad primero algún día.').format(nombre=(pers['nombre'])), True)
                    return
                if p._hecho_hoy(r, "cita"):
                    app.decir(tr("Ya habéis quedado hoy. Mejor otro día."), True)
                    return
                r["hoy"].pop("cita", None)
                encuentros.iniciar_cita(p, pers, act)
            return f

        def menu_cita():
            app.abrir(Menu(app, tr('Cita con {nombre}. Tienes {dinero} euros').format(nombre=(pers['nombre']), dinero=(j.dinero)),
                           [Opcion(tr('{nombre}: {precio} euros').format(nombre=(a['nombre']), precio=(encuentros.precio_plan(p, a))), cita(a),
                                   ayuda=tr('Dura {horas} horas. Si es uno de sus planes favoritos, os acerca mucho más y te sube más el ánimo. Una cita al día, y hace falta que ya os conozcáis un poco.').format(horas=(a['horas'])))
                            for a in encuentros.planes(p)] + [Opcion(tr("Volver"), lambda: app.cerrar())],
                           intro=tr("Cada persona tiene sus planes favoritos. Descúbrelos") + (tr(". Se viene contigo y el plan pasa al llegar al sitio") if encuentros.en_persona_activo(p) else "")))

        def regalo(g):
            def f():
                r = p.relacion(pid)
                mano = en_persona()
                if not mano and not encuentros.en_persona_activo(p) and not en_mi_mapa():
                    return lejos()
                if p._hecho_hoy(r, "regalo"):
                    app.decir(tr("Ya le has hecho un regalo hoy. No hay que agobiar."), True)
                    return
                envio = 0 if mano else encuentros.AJ.entero("regalo_envio")
                if not p.pagar(g["precio"] + envio):
                    r["hoy"].pop("regalo", None)
                    return
                favorito = pers.get("regalo") == g["id"]
                p.son("regalo", cat="interfaz")
                afin = g["afinidad"] * (2 if favorito else 1)
                afin, gusto_txt = p.vs_regalo(pid, pers, g["id"], afin)      # sus gustos y su cumpleaños (vida_sigue.py)
                if not mano:                                     # a domicilio se agradece, pero no es lo mismo que en mano
                    afin = max(1, int(round(afin * encuentros.AJ("regalo_envio_pct") / 100.0)))
                p.sumar_afinidad(pid, afin)
                if j.convive == pid:
                    p.peticion_cumplida("regalo")
                if mano:
                    app.decir(tr('Le regalas {lower}. {v} Ahora {afinidad_txt}.').format(lower=(g['nombre'].lower()), v=(tr('¡Le encanta! Has acertado de lleno.') if favorito else tr('Lo agradece con una sonrisa.')), afinidad_txt=(p.afinidad_txt(r))), True)
                else:
                    app.decir(tr('Le mandas {lower} a domicilio, con {envio} euros de envío. {nombre} te escribe para darte las gracias{v}. En mano le habría hecho más ilusión. Ahora {afinidad_txt}.').format(lower=(g['nombre'].lower()), envio=(envio), nombre=(pers['nombre']), v=(tr(': ha acertado de lleno') if favorito else ''), afinidad_txt=(p.afinidad_txt(r))), True)
                if gusto_txt:
                    app.decir(gusto_txt)
            return f

        def menu_regalo():
            mano = en_persona() or not encuentros.en_persona_activo(p)
            app.abrir(Menu(app, tr('Regalo para {nombre}').format(nombre=(pers['nombre'])) + ("" if mano else tr(', a domicilio, con {entero} euros de envío').format(entero=(encuentros.AJ.entero('regalo_envio')))) + tr('. Tienes {dinero} euros').format(dinero=(j.dinero)),
                           [Opcion(tr('{nombre}: {precio} euros').format(nombre=(g['nombre']), precio=(g['precio'])), regalo(g),
                                   ayuda=tr("Si es su regalo favorito, le encanta y os acerca el doble. Un regalo al día; a domicilio se paga el envío y se agradece menos."))
                            for g in p.dato_adulto("regalos")]
                           + __import__("juego.menus_joyeria", fromlist=["x"]).opciones_regalo(      # las joyas de tu joyero (joyeria.py, 1.8.4)
                               p, pid, pers, en_persona, lambda: en_persona() or encuentros.en_persona_activo(p) or en_mi_mapa(), lejos)
                           + [Opcion(tr("Volver"), lambda: app.cerrar())]))

        def pedir():
            r = p.relacion(pid)
            if not en_persona():
                app.son("error")
                app.decir(encuentros.lejos_txt(p, pers) + tr(" Algo así se pide a la cara."), True)
                return
            if j.pareja == pid:
                app.decir(tr("Ya sois pareja."), True)
            elif j.pareja:
                app.decir(tr('Ya tienes pareja: {nombre}. Tendrías que romper antes.').format(nombre=p.nombre_social(j.pareja)), True)
            elif p.hielo_ex(r):
                app.decir(p.frase_hielo("pedir", pers), True)
            elif p.sis.esquiva.veto_decir(pid, "pareja"):        # la persona que no se deja conquistar pide más (esquiva.py)
                pass
            elif r["afinidad"] < 60:
                app.decir(tr('{nombre} sonríe, pero te dice que aún es pronto. Necesitáis más tiempo juntos.').format(nombre=(pers['nombre'])), True)
            else:
                r["estado"] = "pareja"
                j.pareja = pid
                r["ultimo"] = r["pareja_dia"] = p.dia
                p.son("pareja", cat="interfaz")
                p.cambiar_animo(20)
                app.decir(tr('{nombre} dice que sí. Desde hoy sois pareja. Cuida la relación: si pasas días sin dar señales, o si se entera de que hay alguien más, lo vuestro se resentirá.').format(nombre=(pers['nombre'])), True)

        def noche():
            r = p.relacion(pid)
            if encuentros.en_persona_activo(p) and not en_persona():
                app.son("error")
                app.decir(encuentros.lejos_txt(p, pers), True)
                return
            if en_coche("noche"):                                # en su coche no: que os lleve a una casa o a un hotel
                return
            if p.mision:
                app.son("error")
                app.decir(tr("Estás en mitad de una misión. Mejor cuando acabes."), True)
                return
            if p.apesta():                                       # primero, una ducha (necesidades.py)
                from .necesidades import AJ as NEC
                app.decir(NEC.frase("frases_gesto_sucio", n=pers["nombre"]), True)
                return
            if p.sin_consentimiento(pers["nombre"]):              # muy afectado, nada íntimo (issue 51)
                return
            if not en_mi_mapa():
                return lejos()
            if r["afinidad"] < 55 and j.pareja != pid:
                app.decir(tr('{nombre} te dice que prefiere ir despacio.').format(nombre=(pers['nombre'])), True)
                return
            if p.sis.esquiva.veto_decir(pid, "noche"):           # con ella, solo siendo pareja y tras unos días (esquiva.py)
                return
            if j.estrellas:
                app.son("error")
                app.decir(tr("Con la policía detrás, mejor otro día."), True)
                return
            from . import noches
            if r.get("hoy", {}).get("noche") == p.dia:
                app.decir(tr("Hoy ya habéis estado juntos."), True)
                return
            det = noches.sitio_noche_detalle(p, pid)             # dónde estáis de verdad: casa, hotel, tu barco o la playa (issue 53)
            sitio, donde, coste = det["sitio"], det["donde"], det["coste"]
            if encuentros.en_persona_activo(p) and not det["aqui"]:
                return noches.ir_juntos(p, pers, det)            # sin saltos: id juntos al sitio y la noche empieza allí (foro 1075)
            if coste and r.get("hoy", {}).get("habitacion") != p.dia:      # la habitación ya pagada hoy no se paga otra vez
                if not p.pagar(coste):
                    return
                p._hecho_hoy(r, "habitacion")
            p._noche_hijo = None                                # lo que elijáis de buscar un hijo, para esta noche (menus_familia.antes_de_la_noche)
            from .intimidad import ENCUENTROS

            def elegir(tipo):
                def f():
                    from .menus_familia import antes_de_la_noche
                    antes_de_la_noche(p, pid, pers, lambda: empezar(tipo))
                return f

            def empezar(tipo):
                gusta = tipo == pers.get("noche", "romantico")

                def despues():
                    if gusta:
                        p.decir(tr('Era justo lo que le apetecía a {nombre}.').format(nombre=(pers['nombre'])))
                    por_la_manana()
                p.encuentro(pers["nombre"], tipo, donde, pid=pid, sitio=sitio, al_terminar=despues,
                            al_contar=lambda: empieza("afinidad_preferida" if gusta else "afinidad_noche"))

            def empieza(clave):
                """La noche empieza de verdad: hasta aquí, salir del menú con Escape o decir que no no la gasta."""
                p._hecho_hoy(r, "noche")
                p.visto_con_pareja(pid)                          # una noche juntos cuenta como estar en casa (1.8.4, foro)
                p.sumar_afinidad(pid, noches.AJ.entero(clave))
                encuentros.ya_juntos(p, pid)                     # la quedada que teníais para más tarde queda hecha, sin plantón

            def por_la_manana():
                p.celos(pid, "noche")
                noches.despues_de_la_noche(p, pid, det)

            def fantasia(fid, preguntado):
                from .menus_familia import antes_de_la_noche
                antes_de_la_noche(p, pid, pers, lambda: fantasia_ya(fid))

            def fantasia_ya(fid):
                f = noches.fantasia(p, fid)
                if f is None:
                    return
                p.encuentro(pers["nombre"], f.get("tipo") or "romantico", donde, pid=pid, fantasia=fid, sitio=sitio,
                            al_contar=lambda: empieza("afinidad_noche"), al_terminar=por_la_manana)

            def ops_noche():
                lista = []
                propuesta = noches.propuesta_de_hoy(p, pid, pers)          # a veces es tu pareja quien propone
                if propuesta:
                    lista.append(noches.opcion_propuesta(p, pid, pers, propuesta, fantasia))
                lista += [Opcion(ENCUENTROS[t][0], elegir(t), ayuda=tr("Pasáis la noche y pasan unas horas. Si es la manera que prefiere, os acerca más. Lo que compraste para la ocasión se gasta y se nota."))
                          for t in ENCUENTROS]
                if noches.fantasias(p):
                    lista.append(Opcion(tr("Proponerle una fantasía"), lambda: noches.menu_fantasias(p, pid, pers, fantasia),
                                        ayuda=tr("Juegos con los pies, una venda, unas esposas forradas, un juego de rol, un masaje que va a más... Algunas piden algo de la tienda discreta del club. "
                                              "Se lo puedes preguntar antes o proponérselo sin más; si no quiere, es que no, y la noche sigue libre. Lo que le encanta os acerca mucho.")))
                lista.append(Opcion(tr("Mejor otro día"), lambda: app.cerrar(mm),
                                    ayuda=tr("Esta noche no pasa nada y no cuenta como hecho hoy. El hotel, si lo has pagado, no se devuelve.")))
                return lista
            mm = Menu(app, tr('La noche con {nombre}').format(nombre=(pers['nombre'])) + tr(", en {donde}").format(donde=donde), ops_noche,
                      intro=tr("Cada persona tiene su manera preferida. Lo que hayas comprado para la ocasión se nota"))
            app.abrir(mm)

        def romper():
            r = p.relacion(pid)
            if p.sep_separar(pid, "tu"):                         # casados y con la opción: os separáis, sin borrar la boda (divorcio.py)
                app.cerrar()
                return
            p.marcar_ruptura(r)
            r["afinidad"] = max(0, r["afinidad"] - 40)
            r.pop("compromiso", None)
            if j.pareja == pid:
                j.pareja = ""
            if j.convive == pid:                                 # y si vivía contigo, se va de casa
                p.fin_convivencia("sola", callar=True)
            p.son("ruptura", cat="interfaz")
            p.cambiar_animo(-10)
            app.cerrar()
            app.decir(tr('Lo dejas con {nombre}. No ha sido agradable.').format(nombre=(pers['nombre'])), True)

        def hablar():
            """Hablarle con tus palabras, como a cualquiera de la calle, pero a alguien que ya conoces. Si no estáis juntos, por teléfono."""
            from .charla import interpretar
            from .entidades import Persona
            from .menus import EntradaTexto
            r = p.relacion(pid)
            fichas = p.__dict__.setdefault("_fichas_conocidos", {})          # lo que os habéis dicho hoy: se recuerda mientras dure la sesión
            f = fichas.get(pid)
            if f is None:
                mujer = pers.get("genero", "m" if pers["nombre"].lower().endswith(("a", "e")) and pers["id"] not in ("andres", "ibai") else "h") == "m"
                oficio = suenos.desc_de(p, pers).split(".")[0].split(" de ")[0].split(" del ")[0].strip().lower()
                f = fichas[pid] = {"nombre": pers["nombre"], "genero": "m" if mujer else "h", "edad": p.vs_edad_de(pers), "oficio": oficio or "vecino",
                                   "caracter": "hablador", "confianza": 0, "frases": 0, "disponible": True, "le_atraen": "hm", "invitado": True,
                                   "limosna": False, "presentado": True, "ofendido": False}
            nuevo = suenos.oficio_de(p, pers)                      # cumplió su sueño y cambió de oficio (suenos.py)
            if nuevo:
                f["oficio"] = nuevo[:1].lower() + nuevo[1:]
            f["confianza"] = int(min(60, r["afinidad"] * 0.6)) + (15 if j.pareja == pid else 0)
            f["caracter"] = "amable" if r["afinidad"] >= 40 or j.pareja == pid else "hablador"
            f["relacion"] = p.relacion_ia_txt(pid)                 # pareja, prometidos o casados, desde cuándo y si vivís juntos: la IA lo sabe
            x, y = p.pos()
            q = Persona("civil", x, y, pers["nombre"])
            q.ficha = f

            def hecho(texto):
                if not texto.strip():
                    return
                if p.hielo_ex(r):                                # recién rota la relación: no contesta, o te corta
                    return app.decir(p.frase_hielo("mensaje", pers), True)
                antes = f["confianza"]
                if not p.ia_disponible() and interpretar(texto)[0] == "ligar":
                    return app.decir(f"{pers['nombre']}: " + random.choice([tr("Eso me lo dices en persona, y con una cena delante."), tr("Qué cosas tienes. Anda, proponme un plan."), tr("Mira que eres. Luego hablamos.")]), True)
                if p.ia_disponible():
                    app.decir(tr("Espera un momento."), True)
                app.decir(p.responder_libre(q, texto), True)
                if f["confianza"] > antes and not p._hecho_hoy(r, "hablar"):
                    p.sumar_afinidad(pid, 2)                             # hablar acerca, pero una vez al día
                    p.cambiar_animo(1)
                elif f["confianza"] < antes - 5:
                    p.sumar_afinidad(pid, -3)
            donde = "" if (aqui is not None and aqui.id == pers["lugar"]) or encuentros.juntos(p, pers) else tr(" por teléfono")
            app.abrir(EntradaTexto(app, tr('Qué le dices a {nombre}{donde}').format(nombre=(pers['nombre']), donde=(donde)), hecho, maximo=200,
                                   ayuda=tr("Escribe con tus palabras: cómo te ha ido, una pregunta, un cumplido, lo que quieras. ") +
                                         (tr("Con el modo IA, contesta con libertad.") if p.ia_disponible() else tr("El juego entiende de qué va lo que escribes y contesta a eso."))))

        def ops():
            r = j.relaciones.get(pid)
            l = p.lug(pers["lugar"])
            from . import vestuario
            lista = [Opcion(tr('{nombre}, {edad} años. {desc} ').format(nombre=(pers['nombre']), edad=(p.vs_edad_de(pers)), desc=suenos.desc_de(p, pers)) + encuentros.donde_txt(p, pers)
                            + (" " + vestuario.estilo_sabido(p, pers) if vestuario.estilo_sabido(p, pers) else ""),
                            ayuda=tr("Quién es, dónde suele estar y, si ya lo sabes, el estilo de ropa que le gusta. Ir vestido a su gusto se nota en las citas."))]
            if aspecto_gente.activo(p):                          # cómo es: para quien no ve (issue 213)
                lista.append(Opcion(lambda: tr("Cómo es: ") + aspecto_gente.texto(p, pers, p.vs_edad_de(pers)), ayuda=aspecto_gente.AYUDA))
            if encuentros.retenida(p, pers):                     # secuestrada: ni en persona ni por el móvil (familia_peligro.py)
                return lista + [Opcion(tr("Volver"), lambda: app.cerrar())]
            miedo = p.sis.agresion_social.rechazo_txt(pid, pers)       # le atacaste: no quiere saber nada de ti (agresion_social.py)
            if miedo:
                return lista + [Opcion(miedo, ayuda=p.sis.agresion_social.ayuda_ficha()), Opcion(tr("Volver"), lambda: app.cerrar())]
            if r is None:
                return lista + [Opcion(tr("Aún no os conocéis. Ve a ese lugar y preséntate desde este mismo menú"),
                                       ayuda=tr("Cuando estés en el sitio donde suele estar, abre su ficha desde Vida social y os presentáis. Hasta entonces no podéis hacer nada juntos.")),
                                Opcion(tr("Volver"), lambda: app.cerrar())]
            estado = {"pareja": tr("Sois pareja"), "ex": tr("Lo dejasteis")}.get(r["estado"], tr("Os estáis conociendo"))
            if r.get("de_antes") and r["estado"] == "conocida":      # la conocía quien murió: a ti te trata por eso (foro 1142)
                estado += tr(". Conocía a {difunto}, y a ti te trata por ser de su familia").format(difunto=r["de_antes"])
            if p.hielo_ex(r):
                d = p.hielo_ex(r)
                estado += tr(", y aún no quiere saber nada de ti: se le pasará en un día") if d == 1 else tr(', y aún no quiere saber nada de ti: se le pasará en unos {d} días').format(d=(d))
            if r["estado"] == "pareja" and r.get("compromiso"):
                estado = tr("Estáis prometidos") if r["compromiso"] == "prometidos" else tr("Estáis casados") if r["compromiso"] == "casados" else tr("Estáis ") + r["compromiso"]
            if r.get("sep"):                                     # separados, pero aún casados (divorcio.py)
                estado = p.sep_estado_txt(r)
            herida = encuentros.desconfianza(p, pid) if j.pareja == pid else 0
            lista.append(Opcion(lambda: tr('{estado}. {capitalize}. Habéis tenido {get} citas').format(estado=(estado), capitalize=(p.afinidad_txt(p.relacion(pid)).capitalize()), get=(p.relacion(pid).get('citas', 0)))
                                + p.sis.pareja_altibajos.estado_txt(pid)      # la racha en que estáis y si te ha sido infiel (pareja_altibajos.py)
                                + (". " + encuentros.AJ.frase("frases_desconfia", d=encuentros.desconfianza(p, pid)) if j.pareja == pid and encuentros.desconfianza(p, pid) else ""),
                                ayuda=tr("Cómo va vuestra relación y cuántas citas lleváis. Las charlas, las citas y los regalos os acercan; si pasas días sin dar señales, se resiente.")))
            from .intimidad import GESTOS
            cara = en_persona()
            lista += p.sis.salud.opciones_pareja(pid)            # si está mala, cuidarla (salud.py, issue 141)
            lista += [Opcion(tr("Charlar un rato") if cara else tr("Llamarle por teléfono"), charlar,
                             ayuda=tr("En persona, charlar os acerca más que una llamada. Una vez al día.")),
                      Opcion(tr("Hablarle con tus palabras"), hablar, ayuda=tr("Le escribes lo que quieras y te contesta, igual que al hablar con la gente de la calle. Si no estáis en el mismo sitio, por teléfono. "
                                                                         "Hablar a menudo os acerca un poco, una vez al día.")),
                      Opcion(tr("Proponer una cita"), menu_cita, ayuda=tr("En persona: elige el plan y se viene contigo; el plan pasa al llegar al sitio. Si no estáis juntos, propón quedar.")),
                      Opcion(tr("Quedar en un sitio a una hora"), lambda: encuentros.menu_quedar(p, pers, al_terminar=lambda: mf.refrescar(False)),
                             ayuda=tr("Desde el móvil: eliges el plan y la hora, y el juego busca un sitio que sirva. Media hora antes te lo recuerda. "
                                   "Si llegas a tiempo, el plan se vive allí; si no apareces, plantón, y le sienta mal.")),
                      Opcion(tr("Hacerle un regalo") if cara else tr("Mandarle un regalo a domicilio"), menu_regalo,
                             ayuda=tr("En mano, como siempre. A domicilio cuesta el envío y se agradece algo menos."))]
            lista += __import__("juego.menus_mente_vida", fromlist=["x"]).opciones_ficha_social(p, pid, pers)      # hablarle de algo y sus gustos (vida_sigue.py)
            lista += __import__("juego.social_foro", fromlist=["x"]).opciones_ficha(p, pid, pers, lambda: mf.refrescar(False))      # que te lleve, su coche y su sueño (1.8.3)
            lista += p.sis.esquiva.opciones_ficha(pid, pers)       # lo que sabes de la persona que no se deja conquistar (esquiva.py)
            lista += p.sis.joyas.opciones_ficha(pid)               # las joyas que le regalaste y lleva (joyas_puestas.py)
            lista += p.sis.adicciones.opciones_ficha(pid, pers, cara, lambda: mf.refrescar(False))     # su adicción, si la tiene (adicciones_pareja.py)
            lista += p.sis.complices.opciones_ficha(pid, pers, cara, lambda: mf.refrescar(False))      # proponerle el lado malo (pareja_complice.py)
            lista += p.sis.pareja_altibajos.opciones_ficha(pid, pers, cara, lambda: mf.refrescar(False))      # hablar de lo vuestro, preguntarle, el detective (pareja_altibajos.py)
            lista += p.sis.pareja_banda.opciones_ficha(pid, pers, cara, lambda: mf.refrescar(False))      # tu banda y tu oficio (pareja_banda.py)
            lista += p.sis.amistades.opciones_ficha(pid, pers, lambda: mf.refrescar(False))      # dejar claro que solo sois amigos (amistades.py)
            if herida:
                lista.append(Opcion(tr("Pedirle perdón"), exige(lambda: (encuentros.pedir_perdon(p, pers), mf.refrescar(False))),
                                    ayuda=tr("En persona, una vez al día. Si te escucha, la herida se cierra antes; si no, insistir hoy no sirve.")))
            from . import sistemas
            if p.acompanante and p.acompanante["pid"] == pid:
                lista.append(Opcion(tr("Despedirte: el paseo termina aquí"), lambda: (app.cerrar(), sistemas.terminar_paseo(p, calle=True)),
                                    ayuda=tr("Se despide y vuelve a lo suyo. Si lo habéis pasado bien, os acerca, te sube el ánimo y cuenta como una cita.")))
            elif aqui is not None and aqui.id == pers["lugar"]:
                lista.append(Opcion(tr("Proponerle salir contigo a dar una vuelta"), lambda: sistemas.empezar_paseo(p, pers) and [app.cerrar(x) for x in list(app.pila) if x is not p],
                                    ayuda=tr("Se viene contigo de verdad: te sigue a pie y sube al vehículo que lleves. Pasear, llevarle a comer, a un bar, al cine o a la feria le gusta y os acerca. "
                                          "Si te metes en líos con la policía, no. Una vez al día; dura como mucho tres horas del juego.")))
            adulto = p.modo_adulto()                             # sin el contenido para adultos: un beso, un baile, y nada de noches
            atrae = (te_atrae(p, pers) and not p.sis.amistades.solo_amigos(pid)) or j.pareja == pid     # a quien no te atrae (Me atraen), o es solo amistad, como amistad
            lista += [Opcion(GESTOS[g][0], exige(lambda g=g: p.gesto(pid, pers, g), coche="gesto" if g in ("baile", "masaje") else None), ayuda=tr("Un gesto de cariño, cara a cara. Hace falta cierta confianza, y cada uno se puede repetir una vez al día."))
                      for g in GESTOS if atrae and (adulto or g in ("beso", "baile"))]
            if adulto and atrae:
                from . import noches
                lista += [
                      Opcion(tr("Pasar la noche juntos"), noche, ayuda=tr('Necesitáis mucha confianza. Vais a una de tus casas en esta localidad o, si no tienes, a un hotel por {precio} euros.').format(precio=(p.precio('hotel_cita', 70)))
                             + tr(" Si estás en tu barco, en la puerta de un hotel o de una casa tuya, o de noche en la playa, la noche es allí, y el ambiente cambia con el sitio, la hora y el tiempo."))]
                if noches.fantasias(p) and pers.get("edad", 18) >= 18:
                    lista += [Opcion(tr("Preguntarle qué le gustaría probar"), lambda: noches.contar_deseo(p, pid, pers),
                                     ayuda=tr("En persona o por teléfono, una vez al día, cuando ya hay confianza. Te cuenta una fantasía, que luego le puedes proponer una noche; "
                                           "cuando ya te lo ha contado todo, te dice lo que no quiere.")),
                              Opcion(lambda: noches.gustos_txt(p, pid, pers),
                                     ayuda=tr("Lo que has descubierto de sus gustos preguntando o probando. La partida lo recuerda."))]
            if j.pareja == pid:
                from . import convivencia
                lista.append(Opcion(tr("Hacer un plan juntos"), exige(lambda: convivencia.menu_planes(p, pers), mision=True, coche="otro"),
                                    ayuda=tr("Planes para parejas: un paseo sin rumbo, el cine, una cena, una travesía en barco, una tarde de playa... Cada uno se cuenta con una escena distinta cada vez. Uno al día.")))
                lista.append(Opcion(tr('Darle dinero a {nombre} para que se compre algo').format(nombre=(pers['nombre'])), lambda: convivencia.menu_dinero(p, pers, al_terminar=lambda: mf.refrescar(False)),
                                    ayuda=tr("Le das algo de dinero, a tu elección. Os acerca más cuanto más le das, una vez al día, y al día siguiente te cuenta qué se compró.")))
                from . import mudanza
                lista += mudanza.opciones_ficha(p, pers, lambda: mf.refrescar(False))     # mudarte a su casa, su propuesta o irte de ella (issue 83)
                if j.convive == pid and p.mud_vive_en_su_casa():
                    pass                                         # vives en su casa: lo dice mudanza.py, justo arriba
                elif j.convive == pid:
                    casa = p.casa_comun()
                    lista.append(Opcion(tr('Vive contigo, en {v}').format(v=(p.nombre_lugar(casa) if casa else tr('tu casa'))) + (". " + p.peticion_txt() if p.peticion_txt() else "") + tr(". Intro para mudaros a otra casa tuya"),
                                        lambda: convivencia.menu_mudanza(p, pers, al_terminar=lambda: mf.refrescar(False)),
                                        ayuda=tr("Te la encuentras en esa casa: en su menú puedes hablar, comer en compañía, hacer planes o pedirle que se vaya. "
                                              "Intro aquí elige otra de tus casas, de esta localidad o de otra, para iros a vivir allí los dos.")))
                elif p.convivencia_activa():
                    def mudarse():
                        casas = p.casas_para_vivir()
                        if len(casas) > 1:                       # con varias casas, eliges tú a cuál
                            convivencia.menu_mudanza(p, pers, al_terminar=lambda: mf.refrescar(False), pedir=True)
                            return
                        ok, frase = p.pedir_convivir(pers, (casas or [None])[0])
                        app.decir(frase, True)
                    lista.append(Opcion(tr("Pedirle que se venga a vivir contigo"), exige(mudarse),
                                        ayuda=tr("Cada persona decide. Hace falta que la relación vaya muy bien y haber tenido varias citas, y hay quien no deja su casa por nadie. "
                                              "Si tienes varias casas, eliges en cuál vivís, de esta localidad o de otra; luego os podéis mudar a otra.")))
                from .honrado import AJ as HON
                comp = p.relacion(pid).get("compromiso", "")
                if not comp:
                    lista.append(Opcion(tr("Pedirle que os prometáis"), exige(lambda: (p.sis.esquiva.comprometerse(pid, pers), mf.refrescar(False))),
                                        ayuda=tr("Hace falta que estéis muy unidos y haber tenido bastantes citas. Prometidos, podéis vivir juntos y preparar la boda.")))
                elif comp == "prometidos":
                    lista.append(Opcion(tr('Casaros: una boda sencilla, {entero} euros').format(entero=(HON.entero('boda_precio'))), exige(lambda: (p.hon_casarse(pers), mf.refrescar(False)), mision=True, coche="otro"),
                                        ayuda=tr('Unos días después de prometeros. Una ceremonia sencilla con la familia y los amigos. Los vecinos lo ven con buenos ojos.')))
                    from . import menus_contrato, menus_iglesia
                    lista += menus_contrato.opciones_prometidos(p, pers, lambda: mf.refrescar(False))     # el contrato prematrimonial (foro 1112)
                    lista += menus_iglesia.opcion_boda_pareja(p, pers)     # o por la iglesia, con el sacerdote (iglesias.py)
                else:
                    from . import divorcio, menus_mejoras, menus_iglesia
                    if j.pareja == pid and menus_iglesia.religiosa(p, p.relacion(pid)):
                        lista += menus_iglesia.opcion_boda_pareja(p, pers)          # casados por lo civil: también por la iglesia (1.8.3)
                    lista.append(Opcion(tr('Estáis casados desde el día {get}').format(get=(p.relacion(pid).get('boda_dia', p.dia))),
                                        ayuda=tr("Es el último paso de la relación. Si rompéis, os separáis y seguís casados hasta que se firme el divorcio.") if divorcio.activo(p)
                                        else tr("Es el último paso de la relación. Si rompéis, se acaba también el matrimonio.")))
                    lista += menus_mejoras.opciones_casados(p, pers, lambda: mf.refrescar(False))
                from . import menus_familia
                lista += menus_familia.opciones_ficha(p, pers, lambda: mf.refrescar(False))     # tener un hijo y vuestra familia (familia.py)
                lista += p.sis.padrinos.opciones_pareja(pid, pers, lambda: mf.refrescar(False))         # los padrinos de la boda y la renovación de los votos (padrinos.py)
                lista.append(Opcion(tr("Romper la relación"), romper,
                                    ayuda=tr("Lo dejáis al momento, sin pedir confirmación. La relación cae mucho, tu ánimo baja y, si vivíais juntos, se va de casa.")))
            elif r.get("sep"):                                   # separados: reconciliarse o divorciarse (divorcio.py)
                from . import menus_mejoras
                lista += menus_mejoras.opciones_separados(p, pers, lambda: mf.refrescar(False))
            elif atrae:
                lista.append(Opcion(tr("Pedirle que sea tu pareja"), pedir, ayuda=tr("Hace falta mucha química. Tener pareja sube tu ánimo cada día, pero hay que cuidarla.")))
            if j.pareja != pid and p.fam_hijos(pid):
                from . import menus_familia
                lista += menus_familia.opciones_ficha(p, pers, lambda: mf.refrescar(False))     # vuestros hijos (familia.py)
            if j.pareja != pid and not r.get("sep"):
                lista.append(Opcion(tr('Quitar a {nombre} de tu móvil').format(nombre=pers["nombre"]), lambda: quitar_del_movil(pers),
                                    ayuda=tr("Deja de salir en Vida social. No se pierde lo que habéis vivido: al final de la lista, en Personas que has quitado, la puedes recuperar.")))
            lista.append(Opcion(tr("Volver"), lambda: app.cerrar()))
            return lista
        if nuevo and aqui is not None and aqui.id == pers["lugar"]:
            p.relacion(pid)
            j.stats["conocidos"] = j.stats.get("conocidos", 0) + 1
            app.decir(tr('Te presentas a {nombre}. {desc}').format(nombre=(pers['nombre']), desc=suenos.desc_de(p, pers)), True)
        mf = Menu(app, pers["nombre"], ops)
        app.abrir(mf)

    def quitar_del_movil(pers):
        if pers["id"] not in j.ocultos_social:
            j.ocultos_social.append(pers["id"])
        app.cerrar()
        app.son("menu_atras")
        app.decir(tr('{nombre} ya no sale en tu móvil. La puedes recuperar al final de la lista.').format(nombre=pers["nombre"]), True)
        if app.pila and getattr(app.pila[-1], "es_vida_social", False):
            app.pila[-1].refrescar(False)

    def recuperar():
        def ops_ocultos():
            lista = []
            for pers in p.dato_adulto("personas"):
                if pers["id"] in j.ocultos_social:
                    lista.append(Opcion(pers["nombre"], (lambda pers=pers: (j.ocultos_social.remove(pers["id"]), app.decir(tr('{nombre} vuelve a salir en tu móvil.').format(nombre=pers["nombre"]), True),
                                                                           mo.refrescar(False))), ayuda=tr("Intro la vuelve a poner en Vida social.")))
            return lista + [Opcion(tr("Volver"), lambda: app.cerrar())]
        mo = Menu(app, tr("Personas que has quitado de tu móvil"), ops_ocultos, al_cerrar=lambda: m_social.refrescar(False) if m_social else None)
        app.abrir(mo)

    m_social = None
    filtro = {"mapa": p.mundo.id, "barrio": None}
    por_ciudad = p.cfg["social_por_ciudad"] != "todas"   # opción en Opciones (PR 223)

    def zona_de(pers):
        """El lugar de la persona, su localidad y su barrio, o None si el lugar ya no existe."""
        l = p.lug(pers.get("lugar"))
        m = p.mapas.get(getattr(l, "mapa", None)) if l is not None else None
        if m is None:
            return None
        barras = getattr(m, "barrios", None) or []
        b = m.barrio(l.x, l.y) if barras else None
        return l, m, (b or {}).get("id")

    def zona_txt(m, barrio_id=None):
        if barrio_id:
            b = next((x for x in (getattr(m, "barrios", None) or []) if x["id"] == barrio_id), None)
            if b is not None:
                return tr("{ciudad}, {barrio}").format(ciudad=m.nombre, barrio=b["nombre"])
        if m.id == p.mundo.id:
            return tr("Aquí, en {ciudad}").format(ciudad=m.nombre)
        return m.nombre

    def por_conocer(pers):
        """Alguien con quien aún no tienes relación y a quien la lista puede ofrecerte."""
        return pers["id"] not in j.relaciones and pers["id"] not in j.ocultos_social and te_atrae(p, pers)

    def cuenta(mid, barrio_id=None):
        n = 0
        for pers in p.dato_adulto("personas"):
            z = zona_de(pers)
            if z is None or z[1].id != mid:
                continue
            if barrio_id and z[2] != barrio_id:
                continue
            if not por_conocer(pers) or not encuentros.sale_en_vida_social(p, pers["id"]):
                continue
            n += 1
        return n

    def mapas_con_gente():
        return [m for m in p.mapas.values() if m.tipo != "mar" and cuenta(m.id)]

    def aplicar(mid, barrio_id=None, menus=()):
        filtro["mapa"], filtro["barrio"] = mid, barrio_id
        for menu in menus:
            if menu in app.pila:
                app.cerrar(menu)
        if m_social in app.pila:
            m_social.refrescar(False)

    def abrir_barrios(m, mz):
        barras = [(b, cuenta(m.id, b["id"])) for b in (getattr(m, "barrios", None) or [])]
        barras = [(b, n) for b, n in barras if n]
        if len(barras) <= 1:
            aplicar(m.id, None, (mz,))
            return

        def opciones_barrios():
            lista = [Opcion(tr("Toda la ciudad: {n} por conocer").format(n=cuenta(m.id)),
                            lambda: aplicar(m.id, None, (mz, mb)),
                            ayuda=tr("Gente nueva de cualquier barrio de {ciudad}.").format(ciudad=m.nombre))]
            for b, n in barras:
                lista.append(Opcion(tr("{barrio}: {n} por conocer").format(barrio=b["nombre"], n=n),
                                    (lambda b=b: aplicar(m.id, b["id"], (mz, mb))),
                                    ayuda=tr("Gente nueva de {barrio}, en {ciudad}.").format(barrio=b["nombre"], ciudad=m.nombre)))
            return lista
        mb = Menu(app, tr("{ciudad}: elige el barrio").format(ciudad=m.nombre), opciones_barrios)
        app.abrir(mb)

    def elegir_zona():
        def opciones_ciudades():
            lista = [Opcion(tr("Aquí, donde estás: {ciudad}").format(ciudad=p.mundo.nombre),
                            lambda: aplicar(p.mundo.id, None, (mz,)),
                            ayuda=tr("La gente nueva que hay ahora mismo en tu localidad."))]
            for m in mapas_con_gente():
                if m.id == p.mundo.id:
                    continue
                lista.append(Opcion(tr("{ciudad}: {n} por conocer").format(ciudad=m.nombre, n=cuenta(m.id)),
                                    (lambda m=m: abrir_barrios(m, mz)),
                                    ayuda=tr("Mira quién hay por conocer en {ciudad}. Si tiene varios barrios, podrás elegir uno.").format(ciudad=m.nombre)))
            return lista
        mz = Menu(app, tr("¿Dónde buscas?"), opciones_ciudades)
        app.abrir(mz)

    def ops():
        lista = []
        ocultas = 0
        m_actual = p.mapas.get(filtro["mapa"]) or p.mundo
        if por_ciudad:
            lista.append(Opcion(lambda: tr("Ciudad y barrio: {zona}").format(zona=zona_txt(m_actual, filtro["barrio"])), elegir_zona,
                                ayuda=tr("La lista muestra a quien aún no conoces en esta zona. Intro cambia de ciudad o de barrio; tus contactos siguen siempre en el móvil.")))
        for pers in p.dato_adulto("personas"):
            z = zona_de(pers)
            if z is None:
                continue
            l, m, barrio_id = z
            if pers["id"] in j.ocultos_social:
                ocultas += 1
                continue
            r = j.relaciones.get(pers["id"])
            if r is None and not te_atrae(p, pers):              # a quien no conoces y no te atrae no se te ofrece como relación
                continue
            if not encuentros.sale_en_vida_social(p, pers["id"]):      # con En Vida social, solo quien me atrae, tampoco a quien ya conoces
                continue
            if r is None and por_ciudad and (m.id != filtro["mapa"] or (filtro["barrio"] and filtro["barrio"] != barrio_id)):
                continue
            if r is None:
                if aqui is not None and aqui.id == pers["lugar"]:
                    lista.append(Opcion(tr('Presentarte a {nombre}, que está aquí mismo').format(nombre=(pers['nombre'])), (lambda pers=pers: ficha(pers)),
                                        ayuda=tr("Te presentas y se abre su ficha: desde ahí podéis charlar, quedar o haceros regalos.")))
                else:
                    lista.append(Opcion(tr('Alguien a quien no conoces suele estar en {nombre_lugar}').format(nombre_lugar=(p.nombre_lugar(l))), (lambda pers=pers: ficha(pers)),
                                        ayuda=tr("Abre lo que sabes de esa persona. Para conoceros, ve a ese lugar y preséntate desde este menú.")))
            else:
                marca = tr(", tu pareja") if j.pareja == pers["id"] else tr(", ex") if r["estado"] == "ex" else ""
                sitio = tr(", en {ciudad}").format(ciudad=m.nombre) if m.id != p.mundo.id else ""
                lista.append(Opcion(f"{pers['nombre']}{marca}: {p.afinidad_txt(r)}{sitio}", (lambda pers=pers: ficha(pers)),
                                    ayuda=tr("Abre su ficha: cómo va lo vuestro y lo que podéis hacer, en persona o por teléfono.")))
                plan = encuentros.invitacion_valida(p, r)       # te ha invitado a salir y no has contestado (1.7.7)
                detalle = encuentros.texto_invitacion(p, plan) if plan else ""
                if detalle and not p.en_servidor:
                    lista.append(Opcion(tr("Invitación de {n}").format(n=pers["nombre"]) + ": " + detalle,
                                        (lambda pers=pers: encuentros.atender_invitacion(p, pers)),
                                        ayuda=tr("Intro para contestar: aceptar el plan o decirle que mejor otro día.")))
        from . import menus_familia
        lista += menus_familia.opcion_social(p)                  # tu familia (familia.py, 1.8.3)
        if encuentros.quedadas(p):
            lista.append(Opcion(tr('Tus quedadas: {len}').format(len=(len(encuentros.quedadas(p)))), lambda: encuentros.menu_quedadas(p),
                                ayuda=tr("Con quién has quedado, dónde y a qué hora. Intro marca el sitio en el GPS; también puedes anularla.")))
        lista.append(Opcion(lambda: tr('Tu ánimo es {animo_txt}. En la calle, {reputacion_txt}').format(animo_txt=(p.animo_txt()), reputacion_txt=(p.reputacion_txt())),
                            ayuda=tr("Cómo estás de ánimo y lo que se dice de ti en la calle. Tener pareja sube el ánimo cada día; las citas y los buenos ratos también, y romper lo baja.")))
        if ocultas:
            lista.append(Opcion(tr('Personas que has quitado de tu móvil: {n}').format(n=ocultas), recuperar,
                                ayuda=tr("Intro abre la lista para volver a poner a alguien en Vida social.")))
        lista.append(Opcion(tr("Volver"), lambda: app.cerrar()))
        return lista
    if directo:                                              # desde el propio local, vas derecho a la persona
        pers = next((x for x in p.dato_adulto("personas") if x["id"] == directo), None)
        if pers is not None:
            ficha(pers)
        return
    m_social = Menu(app, tr("Vida social") if p.modo_adulto() else tr("Vida sentimental"), ops,
                    intro=tr("Aquí están las personas con las que puedes tener una relación"))
    m_social.es_vida_social = True
    app.abrir(m_social)


def genero_que_atrae(p, rng=random):
    """El género de alguien que te atrae, según Me atraen: con «todos», cualquiera de los dos, a partes iguales."""
    pref = p.cfg["atraccion"]
    return "m" if pref == "mujeres" else "h" if pref == "hombres" else rng.choice("hm")


def te_atrae(p, pers):
    """¿Te puede atraer esa persona, según la opción Me atraen? Sin género en sus datos (un mod antiguo), sí."""
    g = pers.get("genero")
    return g not in ("h", "m") or p.me_atrae(g)


# =================================================================== sustancias
def menu_sustancias(p):
    app = p.app
    j = p.j
    if not p.modo_adulto():
        return

    def tomar(ident):
        def f():
            p.consumir(ident)
            if app.pila and app.pila[-1] is m:
                m.refrescar(False)
        return f

    def ops():
        lista = []
        for s in p.dato_adulto("sustancias"):
            n = j.sustancias.get(s["id"], 0)
            if n > 0:
                lista.append(Opcion(tr('Tomar {lower}: tienes {n}').format(lower=(s['nombre'].lower()), n=(n)), tomar(s["id"]), ayuda=p.ficha_sustancia(s)))
        if not lista:
            lista.append(Opcion(tr("No llevas nada encima"), ayuda=tr("Lo que compres a un proveedor aparece aquí para tomarlo.")))
        activos = [p.sustancia(e["id"])["nombre"] + ", " + FASES[p.fase_efecto(e)[0]] + tr(', {int} segundos').format(int=(int(e['t']))) for e in j.efectos if p.sustancia(e["id"])]
        lista.append(Opcion(tr("Efectos ahora mismo: ") + ("; ".join(activos) if activos else "ninguno"),
                            ayuda=tr("Lo que tienes en el cuerpo, si está subiendo, en lo más fuerte o bajando, y los segundos que le quedan a cada efecto. Detrás de algunos llega un bajón.")))
        lista.append(Opcion(tr("Cómo vas: {deterioro_txt}").format(deterioro_txt=p.deterioro_txt()),
                            ayuda=tr("Junta todo lo que llevas encima. Muy afectad[o|a], no puedes ligar, ni pasar la noche con nadie, ni pagar por compañía, ni hacer gestos de cariño: nadie da su consentimiento así. Sentirte despiert[o|a] no quiere decir que vayas bien.")))
        enganches = [tr('{nombre} {int} de 100').format(nombre=(p.sustancia(s)['nombre']), int=(int(n))) for s, n in j.adiccion.items() if p.sustancia(s)]
        lista.append(Opcion(tr("Dependencia: ") + (", ".join(enganches) if enganches else "ninguna") + (tr(". Tienes síndrome de abstinencia") if p._abstinencia() else ""),
                            ayuda=tr("A partir de 40 necesitas tomar cada día o sufres abstinencia. Baja sola poco a poco, y en un hospital te desintoxican.")))
        lista.append(Opcion(tr("Enciclopedia de sustancias"), lambda: enciclopedia(p),
                            ayuda=tr("Los tipos de sustancia del juego, con lo que hace cada uno, sus riesgos y qué sustancias son de ese tipo.")))
        lista.append(Opcion(tr('Llevas {carga} de {v} unidades de mercancía; te caben {hueco_mercancia} más. {moc_txt}. Para vender, ponte junto a un peatón sin arma en la mano y pulsa E').format(carga=(p.carga()), v=(100), hueco_mercancia=(p.hueco_mercancia()), moc_txt=(p.moc_txt())),
                            ayuda=tr("La mercancía va en la mochila: cada diez unidades ocupan un hueco. Lo que no quieras llevar encima, guárdalo en el armario de una de tus casas.")))
        lista.append(Opcion(tr("Volver"), lambda: app.cerrar()))
        return lista
    m = Menu(app, tr("Sustancias"), ops, intro=tr("F1 explica el efecto de cada una"))
    app.abrir(m)


def enciclopedia(p):
    """Los arquetipos de las sustancias (sustancias.json): qué hace cada uno en el juego, sus riesgos y sus sustancias."""
    app = p.app

    def ops():
        lista = []
        for a in p.datos.get("arquetipos_sustancias", []):
            suyas = [s["nombre"] for s in p.dato_adulto("sustancias") if s.get("arquetipo") == a.get("id")]
            lista.append(Opcion(tr("{nombre}: {sustancias}").format(nombre=a.get("nombre", a.get("id", "")), sustancias=", ".join(suyas) if suyas else tr("ninguna en el juego")),
                                ayuda=a.get("desc", "") + " " + tr("Riesgos: ") + a.get("riesgos", "")))
        lista.append(Opcion(tr("Volver"), lambda: app.cerrar()))
        return lista
    app.abrir(Menu(app, tr("Enciclopedia de sustancias"), ops, intro=tr("F1 explica cada tipo. Todo es inventado para el juego: no son efectos ni consejos reales")))


# ========================================================================= club
def club(p, l):
    app = p.app
    j = p.j

    def copa():
        if p.pagar(p.precio("club_copa", 15)):
            p.consumir("alcohol", de_inventario=False)

    def espectaculo():
        if p.pagar(p.precio("club_espectaculo", 20)):
            p.pasar_horas(1)
            p.cambiar_animo(5)
            app.decir(tr('Ves el espectáculo desde la barra. Sales una hora después, a las {hora_txt}.').format(hora_txt=(p.hora_txt())), True)

    def compania():
        if j.estrellas:
            app.son("error")
            app.decir(tr("El portero te ha reconocido de las noticias y no te deja pasar al reservado."), True)
            return
        if p.sin_consentimiento():                               # muy afectado, nada íntimo (issue 51)
            return
        if not p.pagar(p.precio("club_compania", 150)):
            return
        p.pasar_horas(1)
        j.stats["pagos"] = j.stats.get("pagos", 0) + 1
        p.son("pasan_horas", cat="interfaz")
        _volver_al_juego(p)
        app.abrir(Dialogo(app, [(tr("Narrador"), tr('Pagas, subís a una habitación y la puerta se cierra. Una hora después estás otra vez en la calle. Son las {hora_txt}.').format(hora_txt=(p.hora_txt())))]))
        p.cambiar_animo(14)
        if j.intimos.get("preservativos", 0) > 0:
            j.intimos["preservativos"] -= 1
        elif not j.its and random.random() < 0.15:
            j.its = p.dia
        azar = random.random()
        if azar < 0.08 and p.mundo.policia:
            multa = min(j.dinero, p.precio("club_redada", 300))
            j.dinero -= multa
            p.decir(tr('¡Redada! La policía entra en el club y te cae una multa de {multa} euros.').format(multa=(multa)))
            p.poner_busqueda(1)
        elif azar < 0.14:
            robo = int(j.dinero * 0.1)
            j.dinero -= robo
            p.decir(tr('Al salir notas la cartera más ligera: te faltan {robo} euros.').format(robo=(robo)))
        p.celos(tipo="club")
    def bailar():
        if not p.pagar(p.precio("club_baile", 5)):
            return
        p.pasar_horas(1)
        p.cambiar_animo(6)
        p.son("cita", cat="interfaz")
        if random.random() < 0.45:
            from .charla import ficha
            from .entidades import Persona
            x, y = p.mundo.punto_libre(j.x + random.uniform(-3, 3), j.y + random.uniform(-3, 3))
            q = Persona("civil", x, y)
            q.estado = "quieto"
            g = genero_que_atrae(p)                              # quien te mira es de quien te atrae (antes, al azar: la mitad no)
            q.tono = random.uniform(1.22, 1.42) if g == "m" else random.uniform(0.80, 0.98)
            f = ficha(q)
            f["confianza"], f["disponible"] = 25, True
            if p.cfg["mi_genero"] != "x" and p.cfg["mi_genero"] not in f["le_atraen"]:
                f["le_atraen"] += p.cfg["mi_genero"]
            p.personas.append(q)
            app.decir(tr('Bailas una hora en la pista. Alguien no deja de mirarte: al salir está a tu lado. Háblale con la tecla J. Son las {hora_txt}.').format(hora_txt=(p.hora_txt())), True)
        else:
            app.decir(tr('Bailas una hora en la pista y sales con otra cara. Son las {hora_txt}.').format(hora_txt=(p.hora_txt())), True)

    def privado():
        if not p.sin_consentimiento() and p.pagar(p.precio("club_privado", 60)):
            p.pasar_horas(0.5)
            p.cambiar_animo(9)
            p.son("cita", cat="interfaz")
            app.decir(tr("Pase privado. Luces bajas, música lenta y un baile solo para ti, a un palmo y sin tocar. Sales con el pulso acelerado."), True)

    def tienda():
        mt = Menu(app, lambda: tr('Tienda discreta del club. Tienes {dinero} euros').format(dinero=(j.dinero)),
                  [Opcion((lambda a=a: tr('{nombre}: {precio} euros. Tienes {get}').format(nombre=(a['nombre']), precio=(a['precio']), get=(j.intimos.get(a['id'], 0)))), (lambda a=a: p.comprar_articulo(a)), ayuda=a["desc"]) for a in p.articulos_intimos()]
                  + [Opcion(tr("Volver"), lambda: app.cerrar(mt))])
        app.abrir(mt)
    m = Menu(app, lambda: tr('{nombre}. Tienes {dinero} euros').format(nombre=(l.nombre), dinero=(j.dinero)), [
        Opcion(tr('Tomar una copa: {precio} euros').format(precio=(p.precio('club_copa', 15))), copa, ayuda=tr("Es alcohol: sube el ánimo, pero cada copa te hace caminar más torcido y apuntar peor.")),
        Opcion(tr('Bailar en la pista: {precio} euros').format(precio=(p.precio('club_baile', 5))), bailar, ayuda=tr("Sube el ánimo, y es buen sitio para conocer a alguien.")),
        Opcion(tr('Ver el espectáculo: {precio} euros').format(precio=(p.precio('club_espectaculo', 20))), espectaculo, ayuda=tr("Lo ves desde la barra: pasa una hora y te sube un poco el ánimo.")),
        Opcion(tr('Pase privado: {precio} euros').format(precio=(p.precio('club_privado', 60))), privado, ayuda=tr("Un baile sensual solo para ti. Sube el ánimo.")),
        Opcion(tr("Tienda discreta: preservativos, lencería y más"), tienda, ayuda=tr("Lo que compres aquí mejora tus noches y sirve de regalo. La venda, las esposas forradas, los disfraces, el aceite y el juguete abren fantasías nuevas para una noche en pareja.")),
        Opcion(tr('Pagar por compañía: {precio} euros').format(precio=(p.precio('club_compania', 150))), compania, ayuda=tr("Sube el ánimo. Puede haber redada, pueden robarte y, si tienes pareja, puede enterarse. Sin preservativos hay riesgo para tu salud.")),
        Opcion(tr("Volver"), lambda: app.cerrar())])
    app.abrir(m)


# ==================================================================== proveedor
def proveedor(p, l):
    app = p.app
    j = p.j
    ilegales = [s for s in p.dato_adulto("sustancias") if not s.get("legal")]

    def comprar(s, n):
        def f():
            precio, _ = p.precio_sustancia(s["id"], l)
            if n > p.hueco_mercancia():                          # el tope de cien y el sitio de la mochila (mochila.py)
                app.son("error")
                app.decir(tr('No te cabe: llevas {carga} de 100 unidades y te caben {hueco_mercancia} más. {moc_txt}.').format(carga=(p.carga()), hueco_mercancia=(p.hueco_mercancia()), moc_txt=(p.moc_txt())), True)
                return
            if p.pagar(precio * n):
                j.sustancias[s["id"]] = j.sustancias.get(s["id"], 0) + n
                p.son("trato", cat="interfaz")
                app.decir(tr('Compras {n} de {lower} por {v} euros. Llevas {v2}.').format(n=(n), lower=(s['nombre'].lower()), v=(precio * n), v2=(j.sustancias[s['id']])), True)
        return f

    def vender(s, n):
        def f():
            tengo = j.sustancias.get(s["id"], 0)
            k = tengo if n is None else min(n, tengo)
            if k <= 0:
                app.son("error")
                app.decir(tr("No llevas de eso."), True)
                return
            precio, _ = p.precio_sustancia(s["id"], l)
            cobro = int(precio * 0.85) * k
            j.sustancias[s["id"]] = tengo - k
            j.stats["vendido"] = j.stats.get("vendido", 0) + cobro
            p.son("trato", cat="interfaz")
            p.dar_dinero(cobro)
            p.hon_negro(cobro)                                   # dinero negro (capo.py)
            p.cambiar_reputacion(0.02 * k)
            app.decir(tr('Vendes {k} de {lower} por {cobro} euros. Te quedan {v}.').format(k=(k), lower=(s['nombre'].lower()), cobro=(cobro), v=(j.sustancias[s['id']])), True)
        return f

    def tratar(s):
        def titulo():
            precio, nota = p.precio_sustancia(s["id"], l)
            extra = {"ganga": tr(" Hoy está tirado de precio."), "escasez": tr(" Hoy hay escasez: está carísimo.")}.get(nota, "")
            if nota:
                p.son("precio_" + nota, cat="interfaz")
            return tr('{nombre}: {precio} euros la unidad.{extra} Llevas {get}. Tienes {dinero} euros').format(nombre=(s['nombre']), precio=(precio), extra=(extra), get=(j.sustancias.get(s['id'], 0)), dinero=(j.dinero))
        app.abrir(Menu(app, titulo, [Opcion(tr("Comprar 1"), comprar(s, 1), ayuda=tr("Pagas una unidad al precio de hoy en este proveedor. Va a la mochila, si te cabe.")),
                                     Opcion(tr("Comprar 10"), comprar(s, 10), ayuda=tr("Pagas diez unidades al precio de hoy. Tienen que caberte: cada diez unidades ocupan un hueco de la mochila, y llevas cien como mucho.")),
                                     Opcion(tr("Vender 10 al 85 por ciento del precio"), vender(s, 10), ayuda=tr("Si llevas menos de diez, vendes las que tengas. Te pagan en dinero negro y sube tu fama en la calle.")),
                                     Opcion(tr("Vender todo"), vender(s, None), ayuda=tr("Vendes todo lo que llevas de esto al 85 por ciento del precio de hoy, en dinero negro. Sube tu fama en la calle.")),
                                     Opcion(s["desc"], ayuda=p.ficha_sustancia(s) + " " + tr("Lo que hace al tomarla. Lo que llevas se toma desde tus sustancias, con Mayúsculas Z.")),
                                     Opcion(tr("Volver"), lambda: app.cerrar())]))

    def ops():
        lista = []
        veto = p.proveedor_vetado(l)
        if veto:                                                 # le asaltaste: no te vende nada hasta que se le pase
            lista.append(Opcion(tr('Aquí no te venden nada: no han olvidado el asalto. Vuelve dentro de {veto} {v}').format(veto=(veto), v=(tr('día') if veto == 1 else tr('días'))),
                                ayuda=tr("Mientras dure el veto, compra a otro proveedor. Cuando pase, te vuelven a vender.")))
        elif p.factor_proveedor(l) > 1.0:
            lista.append(Opcion(tr("Te siguen vendiendo, pero más caro: es lo que tiene haberles asaltado"),
                                ayuda=tr("Durante unos días este proveedor te cobra más. Los demás te venden a su precio de siempre.")))
        for s in ilegales if not veto else []:
            precio, nota = p.precio_sustancia(s["id"], l)
            marca = {"ganga": tr(", ganga"), "escasez": tr(", escasez")}.get(nota, "")
            lista.append(Opcion(tr('{nombre}: {precio} euros{marca}. Llevas {get}').format(nombre=(s['nombre']), precio=(precio), marca=(marca), get=(j.sustancias.get(s['id'], 0))), (lambda s=s: tratar(s)), ayuda=s["desc"]))
        from . import laboratorio
        if not veto:
            lista.append(laboratorio.opcion_proveedor(p, Opcion))
        lista.append(Opcion(tr("Asaltar a este proveedor"), lambda: p.asaltar_proveedor(l),
                            ayuda=tr("Necesitas un arma de fuego en la mano. Tienen guardia, y a veces refuerzos que llegan en un vehículo. Si acabas con ellos te llevas la mercancía que te quepa y el dinero de la caja. "
                                  "Pero no se les olvida: ese proveedor deja de venderte unos días, o te sube los precios, o manda gente a por ti.")))
        if j.banda and not p.en_servidor:
            from . import golpes
            from .atracos import AYUDA_GOLPE, TEXTO_GOLPE
            lista.append(Opcion(TEXTO_GOLPE, lambda: golpes.preparar(p, l, lambda plan: p.asaltar_proveedor(l, plan), tr("el asalto")), ayuda=AYUDA_GOLPE))
        lista.append(Opcion(tr('Mochila: {carga} de 100 unidades. En la calle, {reputacion_txt}').format(carga=(p.carga()), reputacion_txt=(p.reputacion_txt())),
                            ayuda=tr("Los precios cambian cada día y en cada localidad: compra donde esté barato y vende donde esté caro, o al menudeo en la calle, que se paga mejor pero es más arriesgado.")))
        lista.append(Opcion(tr("Volver"), lambda: app.cerrar()))
        return lista
    app.abrir(Menu(app, lambda: tr('{nombre}. Tienes {dinero} euros').format(nombre=(l.nombre), dinero=(j.dinero)), ops, intro=tr("Los precios cambian cada día y son distintos en cada localidad")))


def desintoxicar(p):
    j = p.j
    if not j.adiccion:
        p.app.decir(tr("No tienes ninguna dependencia."), True)
    elif p.pagar(p.precio("desintoxicacion", 800)):
        j.adiccion = {}
        j.efectos = []
        p.pasar_horas(48)
        p.cambiar_animo(10)
        p.son("curar", cat="interfaz")
        p.app.decir(tr('Dos días en la clínica. Sales limpi[o|a] y con la cabeza despejada. Es el día {dia}, las {hora_txt}.').format(dia=(p.dia), hora_txt=(p.hora_txt())), True)
