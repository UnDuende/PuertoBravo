"""Menús del juego: principal, pausa, opciones, móvil, lugares, tiendas, casino y guardado."""
from .i18n import tr
import json
import math
import os
import random
import shutil
import time

import zlib

from . import NOMBRE, VERSION, ayuda, categorias_lugar, cifrado, i18n, packs, rutas
from . import inicio_personaje
from . import mundo as M
from .config import OPCIONES
from .combate import ayuda_arma, ficha_corta
from .menus import Dialogo, Menu, Opcion
from . import menus_clasificaciones, venta_lugares

# Lo que vive en otros módulos (issue 102, 1.8.5): se importa aquí para que todo se siga llamando como antes.
from .menus_partidas import NUMERADAS, RANURAS, NOMBRE_RANURA, ANTERIORES, _archivo, _archivos_validos, leer_ranura, estado_ranura, ranura_libre, VACIA, DANADA, BUENA, _apartar_anterior, id_partida, escribir_ranura, por_ranura, _libre_o_nuestra, ranura_para, guardar_por_si_acaso, texto_ranura, mas_reciente, cargar, autoguardar, guardado_rapido, menu_guardar, menu_cargar, CONSERVA, partida_mas  # noqa: E402,F401
from .menus_ajustes import _canciones_txt, abrir_mi_musica, mi_musica, abrir_manual, grupos_de_sonidos, sonidos_aprender, _n_sonidos, buscar_sonido, MUESTRA_PACK, MUESTRA_APRENDER, pack_aprender, pack_usado, nombre_pack_aprender, sonidos, opciones_teclado, teclas_y_mando, ayuda_teclas, MenuVolumenes, volumen_sonidos, menu_sucesos  # noqa: E402,F401
from .menus_opciones import opciones_pantalla, _clave, opciones  # noqa: E402,F401
from .menus_movil import GRUPOS_MOVIL, _prefijos_movil, _grupo_movil, ordenar_movil, movil, menu_viaje  # noqa: E402,F401
from .menus_lugar import lugar, menu_acrobacias, menu_agua, _menu_lugar, _comprar_comida, carta_de, _que_quita, opciones_carta, opcion_pedir_carta, _proteccion, _comprar_walkman, _comprar_escaner, _comprar_objeto, _casa, SIN_SILENCIADOR, donde_se_vende, se_vende_en, armas_en_venta, _armeria, tiene_surtidor_rueda, _surtidor, _tienda, _salud_intima, _farmacia, _agua, _comida, _hospital, _comisaria, _taller, _taller_oficio, _desguace, _negocio, _taxi, _carrera, _periodico, _portada, _portada_txt, _bar, _casino, _tragaperras, _blackjack  # noqa: E402,F401


# ====================================================================== principal
def principal(app):
    def ops():
        lista = []
        r = mas_reciente()
        if r:
            lista.append(Opcion(tr("Continuar"), lambda: cargar(app, r), ayuda=tr("Carga la partida guardada más reciente.")))
        lista += [
            Opcion(tr("Nueva partida"), lambda: __import__("juego.menus_vida", fromlist=["x"]).elegir_personaje(app),
                   ayuda=tr("Eliges con qué personaje juegas y empiezas la historia desde el principio. Tus partidas guardadas no se tocan.")),
            Opcion(tr("Cargar partida"), lambda: menu_cargar(app), ayuda=tr("Elige una de tus partidas guardadas: cada ranura es una partida, y debajo están las copias anteriores de cada una. Intro en una partida la carga o le pone una nota, la copia, la exporta o la borra; al final, importar una partida de un archivo.")),
            Opcion(tr("Nueva partida conservando lo ganado"), lambda: partida_mas(app),
                   ayuda=tr("Empiezas la historia desde el principio, pero con el dinero, las armas, las habilidades, las casas, los vehículos y los barcos de una partida guardada. "
                         "Los enemigos de las misiones aguantan algo más cada vez. La partida guardada no se toca.")),
            Opcion(tr("Jugar en un servidor"), lambda: __import__("juego.menus_enlinea", fromlist=["x"]).servidores(app),
                   ayuda=tr("Un servidor es un mundo que no se apaga, con jugadores de verdad: puedes hacer todo lo que haces jugando por tu cuenta, y además encontrarte con los demás, "
                         "comerciar, formar bandas, pelear por los barrios o hacer misiones en grupo. Tu personaje se guarda en el servidor.")),
            Opcion(tr("Jugar con amigos"), lambda: app.decir(tr("Para jugar con amigos, empieza o carga tu partida, abre el móvil con la tecla M y entra en Jugar con amigos. "
                                                        "Desde ahí puedes abrir tu partida, con o sin contraseña, y darles tu dirección, o unirte a la de un amigo."), True),
                   ayuda=tr("El propio juego monta el servidor en tu ordenador. No hace falta ningún programa más.")),
            Opcion(tr("Clasificaciones"), lambda: menus_clasificaciones.principal(app),
                   ayuda=tr("Las clasificaciones de tus partidas en este ordenador, sin verificar, y las de los servidores de tu lista, sin entrar en ellos. "
                         "Cada tabla mide una cosa: la historia, la exploración, la fortuna, las carreras... Son solo honor.")),
            Opcion(tr("Aprender los sonidos del juego"), lambda: sonidos(app),
                   ayuda=tr("Escucha cada sonido del juego con su explicación: primero los más importantes y después todos, por grupos, con un buscador.")),
            Opcion(tr("Opciones"), lambda: opciones(app), ayuda=tr("Sonido, voz, movimiento, orientación, dificultad, teclas, mando y el resto de ajustes, por secciones. Los cambios se guardan al salir.")),
            Opcion(tr("Teclas y mando"), lambda: ayuda_teclas(app, "todo"),
                   ayuda=tr("Todas las teclas y los botones del mando, por categorías: el teclado y el mando, cada uno con sus subcategorías. Dicen los tuyos: los de serie o los que hayas cambiado.")),
            Opcion(tr("Abrir el manual"), lambda: abrir_manual(app), ayuda=tr("Abre el manual completo del juego en tu navegador. El juego sigue abierto detrás.")),
            Opcion(tr("Comunidad de jugadores, no oficial"), lambda: __import__("juego.comunidad", fromlist=["x"]).menu(app),
                   ayuda=tr("Grupos de mensajería, foros, servidores y otros sitios que crean y llevan los propios jugadores. No es oficial: el autor solo les da visibilidad.")),
            Opcion(tr("Acerca de"), lambda: acerca(app), ayuda=tr("La versión que tienes, quién ha hecho el juego, dónde avisar de un fallo y cómo invitarle a un café.")),
            Opcion(tr("Salir"), app.salir, ayuda=tr("Cierra el juego.")),
        ]
        return lista
    app.abrir(Menu(app, tr('{NOMBRE}. Menú principal').format(NOMBRE=(NOMBRE)), ops, escapable=False,
                   intro=tr("Usa las flechas arriba y abajo para moverte y pulsa Intro para elegir")))
    __import__("juego.recuperado", fromlist=["x"]).preguntar_al_empezar(app)      # si el juego se cerró con una partida sin guardar (1.8.3)
    __import__("juego.asistente", fromlist=["x"]).al_empezar(app)                  # el asistente del primer arranque y el informe tras un fallo (1.8.3)


def acerca(app):
    """Versión, autor, licencia, enlaces y la invitación a un café."""
    from . import ANIO, AUTOR, CAFE, FALLOS, MASTODON, VERSION, WEB

    def abrir(url, que):
        def hacer():
            try:
                os.startfile(url)
                app.decir(tr('Abriendo {que} en tu navegador.').format(que=(que)), True)
            except (OSError, AttributeError):
                app.son("error")
                app.decir(tr('No se pudo abrir el navegador. La dirección es {url}').format(url=(url)), True)
        return hacer
    m = Menu(app, tr('Acerca de {NOMBRE}').format(NOMBRE=(NOMBRE)), [
        Opcion(tr('{NOMBRE}, versión {VERSION}').format(NOMBRE=(NOMBRE), VERSION=(VERSION)), ayuda=tr("La versión que tienes instalada. Las versiones nuevas se buscan en Opciones, Actualizaciones.")),
        Opcion(tr('Hecho por {AUTOR}').format(AUTOR=(AUTOR)), ayuda=tr("Más abajo están la página del proyecto, dónde avisar de un fallo y el perfil del autor en Mastodon.")),
        Opcion(tr('Copyright {ANIO}, {AUTOR}. Licencia Creative Commons Reconocimiento-NoComercial: puedes usarlo, cambiarlo y repartirlo gratis, diciendo de dónde sale, pero no venderlo').format(ANIO=(ANIO), AUTOR=(AUTOR)),
               ayuda=tr("El texto completo está en el archivo LICENSE, en la carpeta del juego y en la página del proyecto. Lo que es de terceros, con su licencia, está en LICENCIAS.md.")),
        Opcion(tr("Un audiojuego de mundo abierto, en español, pensado desde el principio para jugarse sin ver la pantalla"),
               ayuda=tr("Todo se juega de oído, con tu lector de pantalla o con la voz de Windows, y con el teclado o con un mando.")),
        Opcion(tr("Invítame a un café si te gusta mi trabajo"), abrir(CAFE, tr("la página de donaciones de PayPal")),
               ayuda=tr("El juego es gratis y lo seguirá siendo. Si te ha hecho pasar un buen rato y quieres agradecerlo, Intro abre la página de donaciones en el navegador.")),
        Opcion(tr("Página del proyecto en GitHub"), abrir(WEB, tr("la página del proyecto")), ayuda=tr("La descripción completa, el código fuente y todas las versiones.")),
        Opcion(tr("Avisar de un fallo o proponer una mejora"), abrir(FALLOS, tr("la página de incidencias")),
               ayuda=tr("En Opciones, Registro para informar de fallos, se explica qué carpeta adjuntar.")),
        Opcion(tr("Mastodon del autor"), abrir(MASTODON, tr("el perfil de Mastodon")), ayuda=tr("Abre en tu navegador el perfil del autor en Mastodon.")),
        Opcion(tr("Novedades de esta versión"), abrir(i18n.doc("novedades"), tr("las novedades")),
               ayuda=tr("Abre en tu navegador lo que ha cambiado en cada versión del juego, empezando por la última.")),
        Opcion(tr("Agradecimientos: a quienes prueban el juego y avisan de los fallos. Los sonidos son mejorables y toda ayuda con ellos es bienvenida"),
               ayuda=tr("La guía cambiar sonidos, en la carpeta data, docs, explica cómo sustituir cualquier sonido o montar un pack completo.")),
        Opcion(tr("Componentes: las voces de las escenas están generadas por ordenador con Phonon 40m, un modelo de voz de Gradium con licencia "
               "Creative Commons de reconocimiento y uso no comercial. El modelo local de inteligencia artificial, si lo instalas, funciona con llama punto c p p"),
               ayuda=tr("El texto de la licencia de Phonon va con el juego, en el archivo LICENCIA Phonon Gradium, y en la carpeta data, phonon.")),
        Opcion(tr("Volver"), lambda: app.cerrar(m)),
    ])
    app.abrir(m)


# ========================================================================== intro
def intro(p):
    app = p.app
    ini = inicio_personaje.resolver(p)
    parrafos = inicio_personaje.apertura(p)             # la narración propia del personaje, si la trae (inicio.intro)

    def empezar():
        lugar = ini["lugar"] if ini else p.mundo.lugares["bar_gaviota"]
        p.decir(tr('Estás en la {describir}. {situar}. Camina con las flechas y pulsa Intro ante la puerta. Pulsa F1 para ver las teclas.').format(describir=(p.mundo.describir(p.j.x, p.j.y)), situar=(p.situar(lugar.x, lugar.y, lugar.nombre))))
        p.gps_a_lugar(lugar, callar=True)

    def tras_intro():
        def con():
            app.cerrar(m)
            app.abrir(Dialogo(app, ayuda.TUTORIAL, empezar))

        def sin():
            app.cerrar(m)
            empezar()
        m = Menu(app, tr("¿Quieres escuchar el tutorial?"), [Opcion(tr("Sí, explícame cómo se juega"), con, ayuda=tr("Un narrador te explica cómo se juega: el sonido, el movimiento y las teclas básicas. Se puede saltar con Escape.")),
                                                          Opcion(tr("No, ya sé jugar"), sin, ayuda=tr("Empiezas a jugar al momento, con el GPS marcando el sitio donde empieza tu historia. Las teclas están siempre en F1."))], escapable=False)
        app.abrir(m)
    if parrafos:                                        # cada párrafo del personaje, en boca del narrador, en lugar de la introducción de serie
        lineas = [(tr("Narrador"), p.txt(t)) for t in parrafos]
    else:
        lineas = [(q, p.txt(t)) for q, t in ayuda.INTRO]
    app.abrir(Dialogo(app, lineas, tras_intro))


# ========================================================================== pausa
def pausa(p):
    app = p.app

    def salir():
        def si():
            app.volver_al_menu()
        app.abrir(Menu(app, tr("¿Salir al menú principal? Se perderá lo que no hayas guardado"), [Opcion(tr("No, seguir jugando"), lambda: app.cerrar()), Opcion(tr("Sí, salir"), si, ayuda=tr("Vuelves al menú principal. Lo que no hayas guardado se pierde."))]))
    ops = [
        Opcion(tr("Reanudar"), lambda: app.cerrar()),
        *p.sis.suenos_noche.opciones_pausa(lambda: app.cerrar()),      # soñando en el mundo: despertar ahora (suenos_noche.py)
        Opcion(tr("Objetivo actual"), lambda: app.decir(p.objetivo_txt(), True), ayuda=tr("Dice qué tienes que hacer ahora en la misión o el trabajo en curso, o qué misión te espera si no tienes ninguna.")),
        Opcion(tr("Guardar partida"), lambda: menu_guardar(p), ayuda=tr("Elige una ranura para guardar la partida tal como está. Si todas están ocupadas, eliges cuál sustituir o borras alguna. Durante una misión no se puede.")),
        Opcion(tr("Cargar partida"), lambda: menu_cargar(app), ayuda=tr("Elige una de tus partidas guardadas y sigues desde ahí. Lo que no hayas guardado de esta partida se pierde. También se le pone una nota, se copia, se exporta, se borra o se importa una de un archivo.")),
        Opcion(tr("Opciones"), lambda: opciones(app), ayuda=tr("Sonido, voz, movimiento, orientación, dificultad, teclas, mando y el resto de ajustes, por secciones. Los cambios se guardan al salir.")),
        Opcion(tr("Teclas y mando"), lambda: ayuda_teclas(app, "todo"), ayuda=tr("Todas las teclas y los botones del mando, por categorías: el teclado y el mando, cada uno con sus subcategorías. Dicen los tuyos: los de serie o los que hayas cambiado.")),
        Opcion(tr("Aprender las teclas: cada tecla dice lo que hace, sin hacerlo"), lambda: __import__("juego.aprender_teclas", fromlist=["x"]).abrir(p, desde_pausa=True),
               ayuda=tr("Vuelves al juego en un modo en el que cada tecla que pulsas dice lo que hace ahí, a pie o al volante, sin hacerlo, con tus teclas cambiadas. "
                        "Escape, o Control F1 otra vez, sale. Jugando se entra también con Control F1.")),
        Opcion(tr("Aprender los sonidos"), lambda: sonidos(app), ayuda=tr("Escucha cada sonido del juego con su explicación: primero los más importantes y después todos, por grupos, con un buscador.")),
        Opcion(tr("Mi música: poner tus canciones en la radio"), lambda: mi_musica(app),
               ayuda=tr("Los cuatro pasos para oír tu propia música en la radio de los vehículos, y la opción que abre la carpeta donde se copian las canciones.")),
        Opcion(tr("Abrir el manual"), lambda: abrir_manual(app), ayuda=tr("Abre el manual completo del juego en tu navegador. El juego sigue abierto detrás.")),
        Opcion(tr("Salir al menú principal"), salir, ayuda=tr("Antes de salir te pregunta. Lo que no hayas guardado se pierde.")),
    ]
    app.abrir(Menu(app, tr("Pausa"), ops))


def _salida_txt(app):
    from . import salidas
    elegida = app.cfg["salida_sonido"]
    if not elegida:
        ahora = salidas.por_defecto()
        return tr('Salida de sonido: la de Windows{v}').format(v=(tr(', ahora {nombre}').format(nombre=ahora) if ahora else ""))
    if not salidas.presente(elegida):
        return tr('Salida de sonido: {nombre}, desconectada: suena por la de Windows hasta que vuelva').format(nombre=elegida)
    return tr('Salida de sonido: {nombre}').format(nombre=elegida)


def _salida_extra_txt(app):
    extra = app.cfg["salida_extra"]
    t = tr('Segunda salida, para grabar o retransmitir: {nombre}').format(nombre=(extra or tr("ninguna")))
    if extra and getattr(app.mez, "envolvente", False):
        t += tr(". Solo funciona con el motor clásico")
    return t


def _cambiar_salida(app, clave, d):
    """Pasa a la salida siguiente o a la anterior y la pone al momento: la elegida, la de Windows o, la segunda, ninguna."""
    from . import salidas
    lista = [""] + [n for n in salidas.disponibles() if clave == "salida_sonido" or not salidas.coincide(n, app.cfg["salida_sonido"] or salidas.por_defecto())]
    actual = app.cfg[clave]
    i = next((k for k, n in enumerate(lista) if n and salidas.coincide(actual, n)), 0)
    app.cfg[clave] = lista[(i + d) % len(lista)]
    try:
        app.mez.poner_salida(app.cfg["salida_sonido"], extra=app.cfg["salida_extra"])
    except Exception:
        pass
    app.son("menu_ok")                                   # la muestra, ya por la salida nueva


def lista_lugares(p, al_elegir=None, titulo=None, mapa=None, otras=True):
    from . import encuentros, mando as mando_
    app = p.app
    mundo = mapa or p.mundo
    titulo = titulo or tr('Lugares de {nombre}').format(nombre=(mundo.nombre))

    def nombre_localidad(m):
        """El nombre de otra localidad; si es de otra época que la tuya, con su época, para no confundir los mundos."""
        epoca = getattr(m, "epoca", None)
        if epoca == getattr(p.mundo, "epoca", None):
            return m.nombre
        return tr("{nombre}, en {epoca}").format(nombre=m.nombre, epoca=(str(epoca) if epoca else tr("el presente")))

    def otras_localidades():
        ops = [Opcion(f"{nombre_localidad(m)}. {p.desc_localidad(m)}", (lambda m=m: lista_lugares(p, al_elegir, None, m, False)),
                      ayuda=tr("Abre la lista de lugares de esa localidad. Al elegir uno, el GPS te lleva primero hasta la carretera, la estación o el embarcadero que va allí."))
               for m in p.mapas.values() if m.id != p.mundo.id and m.tipo != "recinto"]
        app.abrir(Menu(app, tr("Otras localidades"), ops, intro=tr("El GPS te guiará hasta la carretera, la estación o el embarcadero que lleva allí")))

    aqui = mundo is p.mundo                                      # en otra localidad la distancia no dice nada: siempre alfabético

    def por_cercania():
        return aqui and p.cfg["orden_lugares"] == "cercania"

    def orden_txt():
        return tr("De más cerca a más lejos") if por_cercania() else tr("En orden alfabético")

    def ordenados():
        if por_cercania():
            x, y = p.pos()
            return sorted(mundo.lugares.values(), key=lambda l: (math.hypot(l.x - x, l.y - y), l.nombre.lower()))
        return sorted(mundo.lugares.values(), key=lambda l: l.nombre.lower())

    class MenuLugares(Menu):
        """Un grupo de la lista: el Tabulador, o el botón Vista del mando, cambia el orden y lo deja apuntado en Opciones."""
        botones_mando = mando_.MENU_LUGARES                  # con mando, el gatillo derecho es la F2: el horario (1.8.4)
        textos_mando = True                                  # y lo que dice nombra los botones, no las teclas

        def tecla(self, ev):
            import pygame
            if ev.key == pygame.K_F2:                                # el horario del local, sin ir hasta allí (issue 44)
                l = getattr(self.opciones[self.i], "lugar", None) if self.opciones else None
                horario = encuentros.horario_consulta(p, l)
                if horario is None:
                    app.son("error")
                    _dice_menu_l(tr("Sin horario: con los horarios de los locales apagados, todo abre siempre.") if encuentros.modo(p) != "todo"
                                 else tr("Este sitio no tiene horario: abre siempre."))
                else:
                    _dice_menu_l(horario)
                return
            if ev.key != pygame.K_TAB:
                return super().tecla(ev)
            if not aqui:
                app.son("error")
                _dice_menu_l(tr("Los lugares de otra localidad van siempre en orden alfabético: desde aquí, la distancia no dice nada."))
                return
            p.cfg["orden_lugares"] = "alfabetico" if p.cfg["orden_lugares"] == "cercania" else "cercania"
            app.son("menu_ajuste")
            self.i = 0
            self.refrescar(False)
            primero = self.opciones[0].texto if self.opciones else ""
            _dice_menu_l(f"{orden_txt()}. {primero}")

    def _dice_menu_l(texto):
        app.decir_menu(texto)

    cats = categorias_lugar.para(p.datos, mundo)                 # los grupos de esta localidad, de los datos (issues 188 y 189)

    def abrir_grupo(nombre, cat):
        def ops():
            lista = []
            for l in categorias_lugar.lugares(p, cat, ordenados(), cats):
                marca = ("" if l.id in p.j.visitados else tr(", sin visitar")) + (tr(", lo controlas, sin ser tuyo") if venta_lugares.controlado(p, l) else "")

                def ir(l=l):
                    while len(app.pila) > 1 and app.pila[-1] is not p:
                        app.pila.pop()
                    app.teclas.clear()
                    if al_elegir:
                        al_elegir(l)
                    else:
                        p.gps_a_lugar(l)
                texto = p.situar(l.x, l.y, l.nombre) if l.mapa == p.mundo.id else l.nombre
                horario = encuentros.horario_consulta(p, l)
                op = Opcion(texto + marca, ir, ayuda=(f"{l.desc} {horario}" if horario else l.desc))
                op.lugar = l
                lista.append(op)
            return lista or [Opcion(tr("No hay ningún lugar en esta lista"), ayuda=tr("En este grupo no hay nada ahora mismo. Prueba con otro grupo o con Todos los lugares."))]
        mg = MenuLugares(app, nombre, ops, intro=orden_txt() + tr(". Pulsa una letra para saltar, Intro para elegir, F1 para la descripción y Tabulador para cambiar el orden"))
        app.abrir(mg)
    ayuda_grupo = tr("Los lugares de este grupo, con dónde está cada uno, en orden alfabético o de más cerca a más lejos, según Opciones, Orientación y avisos. "
                     "Dentro, el Tabulador cambia el orden. Sobre un lugar, F1 dice cómo es.")
    grupos = []
    for c in cats:
        nombre = str(c.get("nombre") or c["id"])
        cuantos = len(categorias_lugar.lugares(p, c, mundo.lugares.values(), cats)) if (p.cfg["cuenta_lugares"] or c.get("ocultar_vacia")) else None
        if c.get("ocultar_vacia") and not cuantos:
            continue
        texto = tr("{grupo}, {n}").format(grupo=nombre, n=cuantos) if p.cfg["cuenta_lugares"] else nombre
        grupos.append(Opcion(texto, (lambda nombre=nombre, c=c: abrir_grupo(nombre, c)), ayuda=str(c.get("ayuda") or "") or ayuda_grupo))
    if al_elegir is None and mapa is None and (p.mision or p.trabajo):
        def al_objetivo():
            while len(app.pila) > 1 and app.pila[-1] is not p:
                app.pila.pop()
            app.teclas.clear()
            p.enfocar_objetivo()
        grupos.insert(0, Opcion(lambda: tr("Objetivo de la misión. ") + (p.objetivo_posicion_txt() or tr("Pulsa Intro para oír qué toca ahora.")), al_objetivo,
                                ayuda=tr("El sitio, el vehículo o la persona que pide ahora la misión o el trabajo, con su nombre tal como sale en el mapa. Intro lo marca en el GPS, dejando cualquier desvío. "
                                      "Sin abrir esta lista se hace con Mayúsculas O.")))
    if otras and len(p.mapas) > 1:
        grupos.append(Opcion(tr("Otras localidades"), otras_localidades,
                              ayuda=tr("Las demás localidades del juego, cada una con sus lugares. El GPS te guía hasta la salida que lleva a la que elijas.")))
    mp = Menu(app, titulo, grupos)
    mp.textos_mando = True                                   # con mando, lo que dice nombra los botones (1.8.4)
    app.abrir(mp)


def menu_armas(p):
    app = p.app
    j = p.j

    def elegir(ident):
        def f():
            app.cerrar(m)
            p.elegir_arma(ident)
        return f
    ops = []
    for ident in p.orden_armas:
        if ident in j.armas:
            a = p.armas_d[ident]
            t = a["nombre"]
            if a["tipo"] in ("fuego", "explosivo"):
                t += tr(', {v} disparos').format(v=(j.armas[ident]['cargador'] + j.armas[ident]['reserva']))
            elif a["tipo"] == "defensa":
                from .combate import municion_txt
                t += ", " + municion_txt(a, j.armas[ident])
            ops.append(Opcion(t + ", " + ficha_corta(a) + (tr(", en la mano") if ident == j.arma else ""), elegir(ident), ayuda=ayuda_arma(a)))
    m = Menu(app, tr("Tus armas"), ops, intro=tr("Intro para empuñar. F1 describe el arma: daño, alcance, cadencia y precisión"))
    m.i = next((k for k, i in enumerate([i for i in p.orden_armas if i in j.armas]) if i == j.arma), 0)
    app.abrir(m)


