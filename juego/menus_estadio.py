"""Las pantallas del Estadio Municipal y del Atlético Bravo (versión 1.8.1): la taquilla, con quién vas, el partido
vivido desde la grada (o por la radio, en una casa de apuestas), la clasificación, el calendario y las apuestas.

El partido es una Escena (ciudad_viva.py): los momentos pasan solos con su sonido y el narrador habla por el lector; en
algunos se elige con un menú pequeño cuya última opción es no hacer nada. Escape sale antes de que acabe. El resultado
no depende de que vayas: sale de la semilla de la partida (estadio.py), así que la temporada es la misma si no vas. En
un servidor que lleva la liga, el resultado lo da el servidor al empezar el partido, el mismo para todos.
"""
from .i18n import tr
import random

from . import estadio as E, grada as G, menus_grada as MG
from .ciudad_viva import Escena
from .estadio import AJ, euros, cuota_txt, puesto_txt, hora_txt
from .menus import Menu, Opcion


# ====================================================================== el partido
def _cronologia(p, k, a, b):
    """Lo que pasa en el partido, minuto a minuto: [(minuto, tipo, lado)], con lado «p» (el Atlético) o «r» (el rival).
    Siempre la misma para el mismo partido."""
    ga, gb = p.est_resultado(k, a, b)
    propios, rivales = (ga, gb) if a == 0 else (gb, ga)
    rng = random.Random(f"cronologia:{p.j.semilla}:{p.est()['temporada']}:{k}")
    ev = [(rng.randint(3, 89), "gol", "p") for _ in range(propios)] + [(rng.randint(3, 89), "gol", "r") for _ in range(rivales)]
    for lado in ("p", "r"):
        n = rng.randint(min(AJ.entero("ocasiones_min"), AJ.entero("ocasiones_max")), max(AJ.entero("ocasiones_min"), AJ.entero("ocasiones_max")))
        ev += [(rng.randint(2, 90), "ocasion", lado) for _ in range(n // 2 + (1 if lado == "p" else 0))]
    ev += [(rng.randint(10, 88), "tarjeta", "") for _ in range(rng.randint(0, max(0, AJ.entero("tarjetas_max"))))]
    ev += [(rng.randint(5, 85), "relleno", "") for _ in range(max(0, AJ.entero("relleno")))]
    return sorted(ev, key=lambda e: (e[0], e[1] != "gol")), rng


def partido(p, l, k, a, b, compania=None, radio=False, cita=None, tele=False):
    """Un partido del Atlético Bravo, por partes y con su sonido. compania: [{"tipo", "nombre", "pid" o "ficha"}].
    cita: (persona, plan) si es el plan de Vida social de ir al fútbol: al acabar cuenta como una cita (encuentros.vivir_cita)."""
    compania = compania or []
    eq = p.est_equipos()
    local, visitante = eq[a]["nombre"], eq[b]["nombre"]
    rival = visitante if a == 0 else local
    arbitro = random.choice(AJ.lista("arbitros")) if AJ.lista("arbitros") else tr("el árbitro")
    jugadores = AJ.lista("jugadores") or [tr("el nueve")]
    cron, rng = _cronologia(p, k, a, b)
    marcador = {"p": 0, "r": 0}
    estado = {"celebrado": False, "salido": False}
    n_comp = compania[0]["nombre"] if compania else ""
    titulo = (tr("Partido en la tele: {local} contra {visitante}") if tele else tr("Partido por la radio: {local} contra {visitante}") if radio
              else tr("Partido en el Estadio Municipal: {local} contra {visitante}")).format(local=local, visitante=visitante)      # en la tele, desde el sofá de casa (issue 60)

    def marcador_txt():
        ga, gb = (marcador["p"], marcador["r"]) if a == 0 else (marcador["r"], marcador["p"])
        return p.est_marcador(a, b, ga, gb)

    def comp(clave):
        if n_comp and (not radio or tele):
            c.decir(c.ultimo + " " + AJ.frase(clave, n=n_comp))

    def fin():
        j = p.j
        p.pasar_horas(AJ("partido_horas"))
        clave_st = "partidos_tele" if tele else "partidos_vistos" if not radio else "partidos_radio"
        j.stats[clave_st] = j.stats.get(clave_st, 0) + 1
        st = p.est()
        clave = f"{st['temporada']}:{k}"
        if clave not in st["vistos"]:
            st["vistos"].append(clave)
            if not radio:
                st["apoyo"] = float(st.get("apoyo", 0.0)) + 1.0 + G.apoyo_extra(p)      # la grada cuenta, y más con los colores del equipo
                p.est_sv_visto(k)                                        # en un servidor, la grada de todos
        mp, mr = marcador["p"], marcador["r"]
        if p.est_una_vez("animo_partido"):
            f = 0.5 if radio else 1.0
            p.cambiar_animo((AJ("animo_gana") if mp > mr else AJ("animo_empata") if mp == mr else -AJ("animo_pierde")) * f)
        for cp in compania:
            if cp["tipo"] == "pareja" and cp.get("pid"):
                p.sumar_afinidad(cp["pid"], AJ.entero("afinidad_partido"))
            elif cp["tipo"] == "acompanante" and p.acompanante:
                p.acompanante["puntos"] = int(p.acompanante.get("puntos", 0)) + AJ.entero("afinidad_partido")
            elif cp["tipo"] == "amigo" and cp.get("ficha") is not None:
                cp["ficha"]["amistad"] = min(100, int(cp["ficha"].get("amistad", 0) or 0) + AJ.entero("amistad_partido"))
                cp["ficha"]["ultimo"] = p.dia
        dicho = p.est_resolver(decir=False)
        tabla = p.est_clasificacion()
        puesto = p.est_puesto(tabla)
        partes = [AJ.frase("frases_clasificacion", puesto=puesto_txt(puesto), total=len(tabla), puntos=tabla[puesto - 1]["pts"])] + dicho
        if compania and (not radio or tele):
            partes.insert(0, AJ.frase("frases_comp_final", n=n_comp))
        c.final = " ".join(x for x in partes if x)
        if cita is not None:                                     # el plan de ir al fútbol: cuenta como una cita, con lo que pasa al final
            from . import encuentros
            pers, act = cita
            texto, c.final = c.final, None
            encuentros.vivir_cita(p, pers, dict(act, precio=0, horas=0), l, cobrar=False, solo_despedida=True, previo=[texto])

    def antes():
        p.pasar_horas(AJ("partido_horas") * max(0.1, c.hechos / max(1, c.total)))
    c = Escena(p, titulo, al_acabar=fin) if radio or tele else MG.Grada(p, titulo, compania, rival, al_acabar=fin)
    c.al_salir = lambda: (antes(), setattr(c, "final", tr("Te vas antes de que acabe. El resultado lo sabrás por la radio o en el móvil.")))
    c.bucle("estadio_publico", 0.12 if radio else 0.3)

    if tele:
        c.paso(0.5, tr("la previa"), lambda: (c.son("tele_encender", vol=0.5), c.decir(tr("La tele conecta con el estadio: {local} contra {visitante}. Se oye a la grada desde el sofá.").format(local=local, visitante=visitante))))
    elif radio:
        c.paso(0.5, tr("la previa"), lambda: (c.son("megafonia_estadio", vol=0.4), c.decir(AJ.frase("frases_radio_inicio", local=local, visitante=visitante))))
    else:
        c.paso(0.5, tr("la previa"), lambda: (c.son("megafonia_estadio", vol=0.8), c.decir(AJ.frase("frases_megafonia", local=local, visitante=visitante, rival=rival))))

        def salida():
            c.son("estadio_canticos", vol=0.8)

            def cantar():
                c.decir(AJ.frase("frases_cantar"))
                if p.est_una_vez("cantar"):
                    p.cambiar_animo(2)
            c.elegir(AJ.frase("frases_salida") + G.al_salir_equipos(p, n_comp) + " " + tr("¿Qué haces?"), [
                (tr("Cantar con la grada"), tr("A pleno pulmón, con la bufanda al aire. Sube el ánimo."), cantar),
                (tr("Aplaudir a los jugadores"), tr("Un aplauso para el equipo."), lambda: c.decir(tr("Aplaudes con los demás mientras los jugadores saludan."))),
                (tr("Seguir sentad[o|a] en tu asiento"), tr("Cada uno vive el fútbol a su manera."), lambda: c.decir(tr("Te quedas sentad[o|a], mirando el césped.")))])
        c.paso(AJ("seg_medio"), tr("la salida de los equipos"), salida)
        if cita is not None:
            c.paso(AJ("seg_corto"), tr("en la grada con {n}").format(n=n_comp), lambda: c.decir(AJ.frase("frases_cita_grada", n=n_comp)))
    c.paso(AJ("seg_corto"), tr("el pitido inicial"), lambda: (c.son("silbato_arbitro", vol=0.8), c.decir(AJ.frase("frases_inicio", arbitro=arbitro))))

    def evento(minuto, tipo, lado):
        def f():
            jugador = rng.choice(jugadores)
            c.ultimo_momento = (tipo, lado)                      # para la vuvuzela: en un gol del Atlético no molesta a nadie
            if tipo == "gol" and lado == "p":
                marcador["p"] += 1
                c.son("estadio_gol", vol=0.4 if radio else 0.9)
                c.decir(AJ.frase("frases_gol_propio", minuto=minuto, jugador=jugador) + " " + marcador_txt() + ".")
                comp("frases_comp_gol")
                if not radio and not estado["celebrado"] and compania:
                    estado["celebrado"] = True
                    c.elegir(c.ultimo + " " + tr("¿Cómo lo celebras?"), [
                        (tr("Abrazarte a {n}").format(n=n_comp), tr("Os abrazáis saltando: os acerca."), lambda: c.decir(tr("Os abrazáis saltando entre la gente."))),
                        (tr("Seguir celebrándolo con toda la grada"), tr("Saltas y gritas con todos."), lambda: c.decir(tr("Saltas con toda la grada hasta quedarte sin aire."))),
                    ])
            elif tipo == "gol":
                marcador["r"] += 1
                c.son(G.sonido(p, "estadio_gol_rival", "estadio_pitos"), vol=0.3 if radio else 0.6)
                c.decir(AJ.frase("frases_gol_rival", minuto=minuto, rival=rival) + " " + marcador_txt() + ".")
                comp("frases_comp_rival")
            elif tipo == "ocasion":
                if rng.random() < 0.3:
                    c.son("balon_poste", vol=0.6)
                c.son(G.sonido(p, "estadio_ocasion_propia" if lado == "p" else "estadio_ocasion_rival", "estadio_ocasion"), vol=0.4 if radio else 0.8)
                c.decir(AJ.frase("frases_ocasion_propia" if lado == "p" else "frases_ocasion_rival", minuto=minuto, jugador=jugador, rival=rival))
            elif tipo == "tarjeta":
                a_quien = "" if radio else MG.lado_tarjeta(p, rng)     # en la grada: al rival lo jalea; al Atlético, pita al árbitro
                c.son("silbato_arbitro", vol=0.6)
                c.son(G.sonido(p, "estadio_tarjeta_rival", "estadio_pitos") if a_quien == "r" else "estadio_pitos", vol=0.3 if radio else 0.5)
                c.decir(AJ.frase("frases_tarjeta_rival" if a_quien == "r" else "frases_tarjeta", minuto=minuto, arbitro=arbitro, rival=rival))
            else:
                c.son("estadio_canticos", vol=0.25 if radio else 0.5)
                c.decir(AJ.frase("frases_relleno"))
        return f
    for minuto, tipo, lado in [e for e in cron if e[0] <= 45]:
        c.paso(AJ("seg_medio"), tr("la primera parte, minuto {m}").format(m=minuto), evento(minuto, tipo, lado))

    def descanso():
        c.son("silbato_arbitro", vol=0.7)
        texto = AJ.frase("frases_descanso", marcador=marcador_txt())
        if radio:
            return c.decir(texto)
        precio = 0 if p.est_gratis() else AJ.entero("bocadillo_precio")

        def bocadillo():
            if precio and not p.pagar(precio):
                return
            p.j.hambre = max(0.0, p.j.hambre - AJ("bocadillo_hambre"))
            p.j.sed = max(0.0, p.j.sed - AJ("bocadillo_sed"))
            c.son("comer", vol=0.6)
            c.decir(AJ.frase("frases_bocadillo"))
        ops = [(tr("Bajar al bar a por un bocadillo y un refresco: {euros}").format(euros=euros(precio)) if precio else tr("Bajar al bar a por un bocadillo y un refresco"),
                tr("Quita el hambre y la sed."), bocadillo)]
        if compania:
            ops.append((tr("Charlar con {n}").format(n=n_comp), tr("Comentáis la primera parte."), lambda: c.decir(AJ.frase("frases_comp_descanso", n=n_comp))))
        ops.append((tr("Seguir en tu asiento"), tr("Esperas a que vuelvan los equipos."), lambda: c.decir(tr("Te quedas en tu asiento, oyendo la música de la megafonía."))))
        c.elegir(texto + " " + tr("¿Qué haces en el descanso?"), ops)
    c.paso(AJ("seg_medio"), tr("el descanso"), descanso)
    c.paso(AJ("seg_largo"), tr("la segunda parte"), lambda: (c.son("silbato_arbitro", vol=0.7), c.decir(AJ.frase("frases_segunda"))))
    for minuto, tipo, lado in [e for e in cron if e[0] > 45]:
        c.paso(AJ("seg_medio"), tr("la segunda parte, minuto {m}").format(m=minuto), evento(minuto, tipo, lado))

    def final():
        c.son("silbato_arbitro", vol=0.9)
        mp, mr = marcador["p"], marcador["r"]
        clave = "frases_final_gana" if mp > mr else "frases_final_empata" if mp == mr else "frases_final_pierde"
        if mp > mr:
            c.son("estadio_gol", vol=0.4 if radio else 0.7)
        elif mp < mr:
            c.son("estadio_pitos", vol=0.3 if radio else 0.5)
        c.decir(AJ.frase(clave, marcador=marcador_txt()))
    c.paso(AJ("seg_medio"), tr("el final"), final)
    p.app.abrir(c)
    return c


# ====================================================================== la taquilla y con quién vas
def _candidatos(p):
    """Quién puede venir contigo: tu pareja, quien va contigo y tus amigos."""
    out = []
    pid = getattr(p.j, "pareja", "")
    pers = p.persona_social(pid) if pid else None
    if pers is not None:
        out.append({"tipo": "pareja", "nombre": pers["nombre"], "pid": pid})
    a = p.acompanante
    if a and a.get("nombre") and (pers is None or a.get("pid") != pid):
        out.append({"tipo": "acompanante", "nombre": a["nombre"], "pid": a.get("pid")})
    from . import ocio
    for c in ocio.amigos(p)[:6]:
        out.append({"tipo": "amigo", "nombre": c["nombre"], "ficha": c})
    return out


def entrar_al_partido(p, l, k, a, b, previo=None):
    """La taquilla: con quién vas, pagar las entradas y, si es pronto, esperar en la grada."""
    app = p.app
    if MG.vetado(p):
        return None
    precio = 0 if p.est_gratis() else int(p.est_liga()["precio"])

    def ir(cand):
        def f():
            from . import encuentros
            if cand is not None:
                if cand["tipo"] == "pareja" and encuentros.rechaza_por_planton(p, cand["nombre"], p.relacion(cand["pid"])):
                    return
                if cand["tipo"] == "amigo":
                    if encuentros.rechaza_por_planton(p, cand["nombre"], cand["ficha"]):
                        return
                    if random.random() * 100 >= AJ("viene_pct"):
                        app.son("error")
                        return app.decir(AJ.frase("frases_comp_no", n=cand["nombre"]), True)
            n = 1 + (1 if cand is not None else 0)
            if precio and not p.pagar(precio * n):
                return
            app.cerrar(m)
            if previo is not None and previo in app.pila:
                app.cerrar(previo)
            p.j.stats["entradas_futbol"] = p.j.stats.get("entradas_futbol", 0) + n
            espera = p.est_minuto() - p.reloj
            if espera > 0:
                p.son("pasan_horas", cat="interfaz")
                p.pasar_horas(espera / 60.0)
            if cand is not None and cand["tipo"] != "acompanante":
                p.decir(AJ.frase("frases_comp_viene", n=cand["nombre"]))
            partido(p, l, k, a, b, [cand] if cand is not None else [])
        return f
    ops = [Opcion(tr("Ir sol[o|a]: una entrada, {euros}").format(euros=euros(precio)) if precio else tr("Ir sol[o|a]"), ir(None), callado=True,
                  ayuda=tr("Una entrada de grada. Si falta un rato para el partido, esperas sentad[o|a] en tu asiento."))]
    for cand in _candidatos(p):
        texto = {"pareja": tr("Con tu pareja, {n}: dos entradas, {euros}"), "acompanante": tr("Con {n}, que va contigo: dos entradas, {euros}"),
                 "amigo": tr("Llamar a {n} para que venga: dos entradas, {euros}")}[cand["tipo"]]
        ops.append(Opcion(texto.format(n=cand["nombre"], euros=euros(precio * 2)), ir(cand), callado=True,
                          ayuda=tr("Ir juntos al fútbol os acerca, y lo vivís a tu lado: los goles, el descanso y la vuelta. Un amigo puede estar ocupado; tu pareja viene si no está dolida contigo.")))
    m = Menu(app, tr("Taquilla: {partido}. ¿Con quién vas?").format(partido=p.est_partido_txt(k, a, b)), ops)
    app.abrir(m)
    return m


def cita(p, pers, act, lugar=None, al_confirmar=None):
    """El plan de Vida social de ir al fútbol (adultos.json, actividades: futbol) al llegar al estadio con la cita en curso
    (encuentros.iniciar_cita): te espera en la puerta y, al entrar, el partido de casa se vive juntos y cuenta como una cita.
    False si no es el estadio o la opción está apagada; si hoy no hay partido en casa, lo dice y no pasa nada."""
    if not E.activo(p):
        return False
    if lugar is None:                                            # una cita desde el móvil, sin ir en persona: en el estadio
        lugar = next((p.lug(x) for x in E.lugares() if p.lug(x) is not None), None)
    if not E.es_estadio(p, lugar):
        return False
    app = p.app
    p.est_resolver()
    hoy = p.est_cita_partido()
    if hoy is None:
        app.son("error")
        app.decir(p.est_sin_partido_txt(), True)
        return True
    if MG.vetado(p):
        return True
    k, a, b = hoy
    from .iglesias import hora_dicha
    precio = 0 if p.en_servidor else int(p.est_liga()["precio"]) * 2
    nombre = pers["nombre"]

    def entrar():
        if precio and not p.pagar(precio):
            return
        app.cerrar(m)
        if al_confirmar:
            al_confirmar()
        p.j.stats["entradas_futbol"] = p.j.stats.get("entradas_futbol", 0) + 2
        espera = p.est_minuto() - p.reloj
        if espera > 0:
            p.son("pasan_horas", cat="interfaz")
            p.pasar_horas(espera / 60.0)
        partido(p, lugar, k, a, b, [{"tipo": "pareja", "nombre": nombre, "pid": pers["id"]}], cita=(pers, act))
    texto = (tr("Entrar juntos: dos entradas, {euros}").format(euros=euros(precio)) if precio else tr("Entrar juntos al partido"))
    ayuda = tr("Veis el partido juntos desde la grada: los goles, el descanso y la vuelta. Al acabar cuenta como una cita y os acerca. Si os vais antes, no cuenta.")
    if p.en_servidor:
        ayuda += " " + tr("En un servidor en línea la entrada es gratis.")
    m = Menu(app, AJ.frase("frases_cita_puerta", n=nombre, partido=p.est_partido_txt(k, a, b), hora=hora_dicha(p.est_minuto())),
             [Opcion(texto, entrar, callado=True, ayuda=ayuda),
              Opcion(tr("Ahora no"), lambda: app.cerrar(m), ayuda=tr("Os vais sin entrar y sin gastar nada. Como Escape."))])
    app.abrir(m)
    return True


def menu_lugar(p, l):
    """El menú del Estadio Municipal."""
    app = p.app
    if p.j.veh:
        app.decir(tr("{nombre}. Bájate del vehículo con F para entrar.").format(nombre=l.nombre), True)
        return None
    p.est_resolver()

    def titulo():
        t = l.nombre + ". " + tr("Tienes {dinero} euros").format(dinero=p.j.dinero)
        if p.en_servidor and p.est_sv() is not None:
            t += ". " + tr("La temporada es la del servidor, la misma para todos")
        return t

    def esperar(k, a, b):
        def f():
            p.son("pasan_horas", cat="interfaz")
            p.pasar_horas(max(0.0, p.est_minuto() - AJ("abre_antes") - p.reloj) / 60.0)
            m.refrescar(True)
        return f

    def abre():
        return hora_txt(p.est_abre())

    def opciones():
        ops = [Opcion(lambda: p.est_resumen(), ayuda=tr("La temporada del Atlético Bravo: la categoría, el puesto y el próximo partido."))]
        st = p.est()
        ahora = p.est_en_casa_ahora()
        hoy = p.est_hoy()
        if ahora:
            k, a, b = ahora
            visto = f"{st['temporada']}:{k}" in st["vistos"]
            if visto:
                ops.insert(0, Opcion(tr("Ya has visto el partido de hoy"), ayuda=tr("El resultado está en la clasificación.")))
            elif G.vetado(p) is not None:
                ops.insert(0, Opcion(tr("Tienes prohibida la entrada al estadio hasta el día {dia}").format(dia=G.vetado(p)),
                                     ayuda=tr("Te echaron por una bronca en la grada. Mientras tanto, el partido se oye por la radio o se sigue en el móvil.")))
            else:
                precio = 0 if p.est_gratis() else int(p.est_liga()["precio"])
                txt = tr("Comprar entrada y ver el partido: {partido}, a las {hora}. {euros} la entrada").format(partido=p.est_partido_txt(k, a, b), hora=hora_txt(p.est_minuto()), euros=euros(precio)) \
                    if precio else tr("Entrar a ver el partido: {partido}, a las {hora}").format(partido=p.est_partido_txt(k, a, b), hora=hora_txt(p.est_minuto()))
                ops.insert(0, Opcion(txt, lambda: entrar_al_partido(p, l, k, a, b, m),
                                     ayuda=tr("Eliges con quién vas y el partido se vive desde la grada, por partes, con el público, los cánticos, el silbato y los goles. Escape para irte antes.")
                                     + (" " + tr("En un servidor en línea la entrada es gratis.") if p.est_gratis() else "")
                                     + (" " + tr("En este servidor el partido es el mismo para todos, y mientras lo ves desde la grada estás a salvo.") if p.est_sv() is not None else "")))
        elif hoy and hoy[1] == 0 and p.reloj < p.est_abre():
            k, a, b = hoy
            ops.insert(0, Opcion(tr("Hoy hay partido: {partido}, a las {hora}. La taquilla abre a las {abre}").format(
                partido=p.est_partido_txt(k, a, b), hora=hora_txt(p.est_minuto()), abre=abre()),
                esperar(k, a, b) if not p.en_servidor and p.est_abre() - p.reloj <= 240 else None,
                ayuda=tr("En este servidor la taquilla abre a la hora del partido: hasta que empieza, nadie sabe cómo acabará.") if p.est_sv() is not None else
                tr("Si falta poco, Intro te deja esperando por aquí hasta que abre la taquilla.")))
        elif hoy and hoy[1] == 0 and p.est_sv() is not None and p.reloj <= p.est_minuto() + AJ("tarde") and not p._est_sabido(hoy[0]):
            k, a, b = hoy
            ops.insert(0, Opcion(tr("Abriendo la taquilla: {partido}. Un momento").format(partido=p.est_partido_txt(k, a, b)),
                                 ayuda=tr("El servidor está a punto de dar el partido. En unos segundos se puede entrar.")))
        elif hoy and hoy[2] == 0:
            k, a, b = hoy
            ops.insert(1, Opcion(tr("Hoy el Atlético juega fuera, en el campo del {rival}. Se oye por la radio en las casas de apuestas").format(rival=p.est_rival(a, b)),
                                 ayuda=tr("Los partidos de fuera no se ven desde aquí. En una casa de apuestas ponen la radio a su hora.")))
        ops.append(Opcion(tr("La clasificación"), lambda: menu_clasificacion(p), ayuda=tr("Todos los equipos de la categoría, con sus puntos. Los primeros suben y los últimos bajan.")))
        ops.append(Opcion(tr("Los partidos del Atlético: resultados y calendario"), lambda: menu_calendario(p),
                          ayuda=tr("Cada jornada, con el resultado si ya se ha jugado o el día y la hora si no.")))
        ops += opciones_apostar(p)
        ops += MG.opciones_estadio(p, lambda: m.refrescar(False))
        ops.append(Opcion(tr("Hablar con los aficionados"), lambda: app.decir(AJ.frase("frases_aficion") + G.charla(p), True), ayuda=tr("Lo que se dice en la grada del equipo.")))
        if st["historial"]:
            ops.append(Opcion(tr("La historia reciente del club"), lambda: menu_historial(p), ayuda=tr("Cómo acabó cada temporada que has vivido.")))
        return ops
    m = Menu(app, titulo, opciones, intro=l.desc if p.est_una_vez("entrar_estadio") else None)
    p._est_menu = m                                              # para ponerlo al día cuando el servidor da un partido
    app.abrir(m)
    return m


def opciones_apostar(p):
    if p.est_motivo():
        return [Opcion(tr("Apuestas: ") + p.est_motivo(), ayuda=tr("En un servidor en línea anterior a la 1.8.1, o en uno que no lleva la liga, no se apuesta."))]
    ops = []
    prox = p.est_proximo()
    if prox and not (p.est_dia(prox[0]) == p.dia and p.reloj >= p.est_minuto()):
        ops.append(Opcion(tr("Apostar al próximo partido del Atlético"), lambda: menu_apostar(p),
                          ayuda=tr("A que gana uno, a empate o a que gana el otro, con su cuota. Se cobra al acabar el partido, aunque no lo veas.")
                          + (" " + tr("En este servidor la apuesta la cobra, la apunta y la paga el servidor, con un máximo por apuesta.") if p.est_sv() is not None else "")))
    if p.est()["apuestas"]:
        ops.append(Opcion(lambda: tr("Tus apuestas al fútbol: {n}").format(n=len(p.est()["apuestas"])), lambda: menu_mis_apuestas(p),
                          ayuda=tr("Las que tienes hechas y aún no se han jugado.")))
    return ops


def opciones_casa_apuestas(p, l, cerrar=None):
    """Lo que hay del Atlético en una casa de apuestas o en el hipódromo: apostar y, si juega fuera, oírlo por la radio."""
    if not E.es_apuestas(p, l):
        return []
    p.est_resolver()
    ops = []
    fuera = p.est_fuera_ahora()
    if fuera:
        k, a, b = fuera
        st = p.est()
        if f"{st['temporada']}:{k}" not in st["vistos"]:
            def oir():
                if cerrar:
                    cerrar()
                espera = p.est_minuto() - p.reloj
                if espera > 0:
                    p.son("pasan_horas", cat="interfaz")
                    p.pasar_horas(espera / 60.0)
                partido(p, l, k, a, b, radio=True)
            ops.append(Opcion(tr("Oír por la radio el partido del Atlético: {partido}").format(partido=p.est_partido_txt(k, a, b)), oir, callado=True,
                              ayuda=tr("El Atlético juega fuera: la radio de El Faro lo cuenta en directo. Escape para dejar de oírlo.")))
    return ops + opciones_apostar(p)


# ====================================================================== la clasificación, el calendario y las apuestas
def menu_clasificacion(p):
    tabla = p.est_clasificacion()
    lg = p.est_liga()

    def linea(n, f):
        zona = p.est_zona(n, len(tabla))
        t = tr("{puesto} {nombre}: {pts} puntos. {pj} jugados: {g} ganados, {e} empatados, {pe} perdidos. Goles: {gf} a favor y {gc} en contra").format(
            puesto=puesto_txt(n), nombre=f["nombre"], pts=f["pts"], pj=f["pj"], g=f["g"], e=f["e"], pe=f["p"], gf=f["gf"], gc=f["gc"])
        if zona == "ascenso":
            t += tr(". Ascenso")
        elif zona == "descenso":
            t += tr(". Descenso")
        return t
    ops = [Opcion(linea(n + 1, f), ayuda=tr("Tu equipo.") if f["i"] == 0 else None) for n, f in enumerate(tabla)]
    m = Menu(p.app, tr("Clasificación de {liga}, temporada {t}").format(liga=lg["nombre"], t=p.est()["temporada"]), ops)
    m.i = max(0, p.est_puesto(tabla) - 1)
    p.app.abrir(m)
    return m


def menu_calendario(p):
    ops = []
    primero = None
    for k in range(p.est_jornadas()):
        par = p.est_partido_propio(k)
        if not par:
            ops.append(Opcion(tr("Jornada {n}: el Atlético descansa").format(n=k + 1), ayuda=tr("Esa jornada el Atlético no juega.")))
            continue
        a, b = par
        if p.est_jugada(k):
            ga, gb = p.est_resultado(k, a, b)
            ops.append(Opcion(tr("Jornada {n}: {marcador}").format(n=k + 1, marcador=p.est_marcador(a, b, ga, gb)), ayuda=tr("Un partido ya jugado, con su resultado.")))
        else:
            if primero is None:
                primero = len(ops)
            donde = tr("en casa") if a == 0 else tr("fuera")
            ops.append(Opcion(tr("Jornada {n}, {cuando}: {partido}, {donde}").format(n=k + 1, cuando=p.est_cuando(k), partido=p.est_partido_txt(k, a, b), donde=donde),
                              ayuda=tr("Un partido por jugar: cuándo es, contra quién y si es en casa, en el Estadio Municipal, o fuera, por la radio.")))
    m = Menu(p.app, tr("Los partidos del Atlético Bravo, temporada {t}").format(t=p.est()["temporada"]), ops)
    m.i = primero if primero is not None else max(0, len(ops) - 1)
    p.app.abrir(m)
    return m


def menu_historial(p):
    ops = []
    for h in reversed(p.est()["historial"]):
        lg = next((x for x in p.est_ligas() if x["id"] == h.get("liga")), None)
        zona = {"ascenso": tr(": subió de categoría"), "descenso": tr(": bajó de categoría")}.get(h.get("zona"), "")
        ops.append(Opcion(tr("Temporada {t}, en {liga}: acabó {puesto}{zona}").format(t=h["temporada"], liga=lg["nombre"] if lg else h.get("liga"), puesto=puesto_txt(h["puesto"]), zona=zona),
                          ayuda=tr("Cómo acabó el Atlético esa temporada.")))
    p.app.abrir(Menu(p.app, tr("La historia reciente del Atlético Bravo"), ops))


def menu_apostar(p):
    app = p.app
    prox = p.est_proximo()
    if not prox:
        app.son("error")
        return app.decir(tr("No quedan partidos esta temporada."), True)
    k, a, b = prox
    cuotas = p.est_cuotas(k, a, b)
    cantidades = []
    for x in AJ.lista("apuestas"):
        try:
            n = int(float(x))
        except (TypeError, ValueError):
            continue
        if n > 0 and n not in cantidades:
            cantidades.append(n)
    cantidades = cantidades or [5, 20, 100]
    sv = p.est_sv()
    if sv is not None and sv.get("max"):                         # en un servidor, hasta lo que admite él
        cantidades = [n for n in cantidades if n <= int(sv["max"])] or [int(sv["max"])]
    sel = {"s": 0, "c": min(1, len(cantidades) - 1)}

    def seleccion_txt():
        s = E.SELECCIONES[sel["s"]]
        return tr("A qué apuestas: {que}, se paga {cuota}").format(que=p.est_seleccion_txt(s, a, b), cuota=cuota_txt(cuotas[s]))

    def apostar():
        if p.est_apostar(k, a, b, E.SELECCIONES[sel["s"]], cantidades[sel["c"]]):
            app.cerrar(m)
    ops = [Opcion(seleccion_txt, None, ajuste=lambda d: sel.update(s=(sel["s"] + d) % 3),
                  ayuda=tr("Con izquierda y derecha: gana el de casa, empate o gana el de fuera. La cuota dice cuánto te pagan por cada euro: cuanto más alta, menos favorito.")),
           Opcion(lambda: tr("Cantidad: {v}").format(v=euros(cantidades[sel["c"]])), None, ajuste=lambda d: sel.update(c=(sel["c"] + d) % len(cantidades)), ayuda=tr("Con izquierda y derecha.")),
           Opcion(lambda: tr("Apostar {v}").format(v=euros(cantidades[sel["c"]])), apostar, ayuda=tr("Pagas ahora. Si sale, cobras la apuesta por la cuota al acabar el partido, aunque no lo veas."))]
    m = Menu(app, tr("Apuesta: {partido}, {cuando}").format(partido=p.est_partido_txt(k, a, b), cuando=p.est_cuando(k)), ops)
    app.abrir(m)
    return m


def menu_mis_apuestas(p):
    ops = []
    for ap in p.est()["apuestas"]:
        eq = p.est_equipos(ap["liga"], ap.get("fuerza"))
        partido_t = tr("{local} contra {visitante}").format(local=eq[ap["a"]]["nombre"], visitante=eq[ap["b"]]["nombre"])
        que = tr("empate") if ap["sel"] == "X" else tr("gana el {equipo}").format(equipo=eq[ap["a"] if ap["sel"] == "1" else ap["b"]]["nombre"])
        ops.append(Opcion(tr("{partido}: {euros} a que {que}, a {cuota}").format(partido=partido_t, euros=euros(ap["euros"]), que=que, cuota=cuota_txt(ap["cuota"])),
                          ayuda=tr("Una apuesta que aún no se ha resuelto: se cobra sola al acabar el partido si aciertas.")))
    p.app.abrir(Menu(p.app, tr("Tus apuestas al fútbol"), ops or [Opcion(tr("No tienes ninguna"))]))


def menu_movil(p):
    """En el móvil: la temporada del Atlético, sin ir al estadio."""
    p.est_resolver()
    ops = [Opcion(lambda: p.est_resumen(), ayuda=tr("La temporada del Atlético Bravo.")),
           Opcion(tr("La clasificación"), lambda: menu_clasificacion(p), ayuda=tr("Todos los equipos de la categoría, con sus puntos.")),
           Opcion(tr("Los partidos del Atlético: resultados y calendario"), lambda: menu_calendario(p), ayuda=tr("Cada jornada, con su resultado o su día."))]
    if p.est()["apuestas"]:
        ops.append(Opcion(tr("Tus apuestas al fútbol"), lambda: menu_mis_apuestas(p), ayuda=tr("Las que aún no se han jugado. Se apuesta en el estadio o en una casa de apuestas.")))
    if p.est()["historial"]:
        ops.append(Opcion(tr("La historia reciente del club"), lambda: menu_historial(p), ayuda=tr("Cómo acabó cada temporada.")))
    p.app.abrir(Menu(p.app, tr("El Atlético Bravo"), ops))
