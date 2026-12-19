"""Las pantallas de la vida en las iglesias (versión 1.8.1): el menú de la iglesia y de la congregación, y las ceremonias
que se viven por partes y con sonido: la misa, la confesión, la boda, la procesión, el ensayo del coro, los bautizos y
los funerales.

Una ceremonia (Ceremonia) va pasando sola, momento a momento, con su sonido y lo que se dice. En algunos momentos se
abre un menú pequeño para participar (ponerte en pie, responder, dar la paz, la colecta, comulgar...): su última opción
es no hacer nada, y Escape en ese menú también. Las teclas son las de las demás pantallas, así que con el mando ya tienen
su botón: Escape sale de la ceremonia antes de que acabe, Intro pasa al momento siguiente, N repite lo último, Tabulador
dice en qué momento estás y F1 las teclas (ayuda.TECLAS_CEREMONIA). El contenido sale de iglesias.py, de los datos.
"""
from .i18n import tr
import random

import pygame

from . import iglesias as I
from .iglesias import AJ, euros_txt, hueco, hora_dicha
from .menus import EntradaTexto, Menu, Opcion

INTRO = (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)


class Ceremonia:
    """Una escena de oído con tiempo: los momentos van pasando solos; en algunos se elige. En un servidor no se para el
    mundo de los demás: mientras dura, quedas a salvo (enlinea.sv_estado), y se dice al empezar.

    El momento siguiente espera al menos lo que se tarda en leer lo que se acaba de decir (LECTOR_BASE más LECTOR_LETRAS
    letras por segundo): una explicación larga, como las de la audioguía, ya no la corta el menú siguiente (1.8.6, issue
    136). Intro sigue pasando al momento siguiente cuando quieras."""
    pausa_mundo = True
    a_salvo = True
    LECTOR_BASE = 0.6
    LECTOR_LETRAS = 13.0

    def __init__(self, p, titulo, al_acabar=None, al_salir=None, final=None):
        self.p = p
        self.app = p.app
        self.titulo = titulo
        self.al_acabar = al_acabar
        self.al_salir = al_salir
        self.final = final               # lo último que se dice, antes del título del menú de debajo
        self.pasos = []                  # [segundos de espera, parte, función]
        self.t = 0.0
        self.esperando = False
        self.acabado = False
        self.empezado = False
        self.parte = ""
        self.ultimo = ""
        self.hechos = 0
        self.total = 0
        self.bucles = []
        self._pendiente = None           # lo que pasa si se cierra sin elegir lo que había encima (una entrada de texto)
        self._lectura = 0.0              # lo que se tarda en leer lo dicho en el momento de ahora

    # ------------------------------------------------------------------ montar
    def paso(self, seg, parte, fn):
        self.pasos.append([float(seg), parte, fn])
        self.total += 1
        return self

    def frase(self, seg, parte, clave, son=None, vol=0.8, **kw):
        """Un momento que solo cuenta algo, con su sonido."""
        def f():
            if son:
                self.son(son, vol=vol)
            self.decir(AJ.frase(clave, **kw))
        return self.paso(seg, parte, f)

    # ------------------------------------------------------------------ utilidades
    def decir(self, texto, interrumpir=False):
        texto = I.hueco(texto)
        if texto:
            self.ultimo = texto
            self._lectura += self.LECTOR_BASE + len(texto) / self.LECTOR_LETRAS
            self.app.decir(texto, interrumpir)

    def son(self, nombre, **kw):
        return self.app.son(nombre, cat="interfaz", **kw)

    def bucle(self, nombre, vol=0.4):
        c = self.app.son(nombre, cat="interfaz", bucle=True, vol=vol)
        if c is not None:
            self.bucles.append(c)
        return c

    def elegir(self, texto, ops):
        """Un momento para participar: `ops` son (texto, ayuda, función); la última es no hacer nada, y es lo que pasa con
        Escape. El texto del momento va en el título del menú, para que no lo tape."""
        texto = I.hueco(texto)
        self.ultimo = texto
        self.esperando = True
        hecho = [False]

        def tomar(fn):
            def f():
                if hecho[0]:
                    return
                hecho[0] = True
                self.app.cerrar(menu)
                self.esperando = False
                fn()
            return f

        def al_cerrar():
            if not hecho[0]:
                hecho[0] = True
                self.esperando = False
                ops[-1][2]()
        menu = Menu(self.app, texto, [Opcion(I.hueco(t), tomar(fn), ayuda=I.hueco(a) if a else None) for t, a, fn in ops], al_cerrar=al_cerrar)
        self.app.abrir(menu)

    def pedir_texto(self, ent, al_nada):
        """Abre una entrada de texto encima de la escena, que espera a que se cierre. Lo escrito llega por el al_aceptar
        de la entrada; con Escape, al_nada(). El cuadro de texto de Windows es bloqueante: acepta y cierra la entrada
        antes de que vuelva app.abrir, así que aquí solo se mira la entrada que ya existe (issue 257)."""
        self.esperando = True
        al_aceptar = ent.al_aceptar

        def aceptar(texto):
            self._pendiente = None
            self.esperando = False
            al_aceptar(texto)

        def nada():
            if ent.aceptado:                 # aceptada: lo escrito llega justo después, por aceptar
                return
            self.esperando = False
            al_nada()
        ent.al_aceptar = aceptar
        self._pendiente = nada
        self.app.abrir(ent)
        return ent

    def pedir_euros(self, titulo, al_dar, al_nada):
        """Otra cantidad, escrita: con Intro se da; con Escape, nada."""
        def aceptar(texto):
            try:
                n = int("".join(ch for ch in texto if ch.isdigit()) or 0)
            except ValueError:
                n = 0
            (al_dar(n) if n > 0 else al_nada())
        return self.pedir_texto(EntradaTexto(self.app, titulo, aceptar, maximo=7, ayuda=tr("Escribe cuántos euros quieres dar y pulsa Intro. Escape para no dar nada.")),
                                al_nada)

    # ------------------------------------------------------------------ pantalla
    def al_entrar(self):
        if not self.empezado:
            self.empezado = True
            self.t = self.pasos[0][0] if self.pasos else 0.0
            salvo = getattr(self.p, "en_servidor", False) and self.p.sv_a_salvo()
            self.app.decir(self.titulo + ". " + tr("Escape para salir antes; Intro, al momento siguiente; F1, las teclas.")
                           + (" " + tr("En el servidor el mundo sigue, pero mientras dura la escena estás a salvo: nadie puede hacerte daño.") if salvo else ""), True)
            return
        if self._pendiente is not None and self.app.pila and self.app.pila[-1] is self:
            f, self._pendiente = self._pendiente, None
            f()

    def actualizar(self, dt):
        if self.acabado or self.esperando:
            return
        self.t -= dt
        while self.t <= 0 and not self.esperando and not self.acabado:
            if not self.pasos:
                self.acabar()
                return
            _, parte, fn = self.pasos.pop(0)
            self.parte = parte or self.parte
            self.hechos += 1
            self._lectura = 0.0
            fn()
            self.t = max(self.pasos[0][0] if self.pasos else 1.5, self._lectura)

    def tecla(self, ev):
        k = ev.key
        if self.acabado:
            return
        if k == pygame.K_ESCAPE:
            self.salir()
        elif k == pygame.K_F1:
            self.app.decir(self.ayuda(), True)
        elif k == pygame.K_n:
            self.app.decir(self.ultimo or self.titulo, True)
        elif k == pygame.K_TAB:
            self.app.decir(tr("{titulo}: {parte}. Momento {n} de {total}.").format(titulo=self.titulo, parte=self.parte or tr("empieza"), n=max(1, self.hechos), total=self.total), True)
        elif k in INTRO and not self.esperando:
            self.app.son("menu_mover")
            self.t = 0.0

    def ayuda(self):
        from . import ayuda as A
        mando = getattr(self.app, "mando", None)
        if mando is not None:                                    # con mando, cada tecla dicha con su botón (1.8.4)
            return mando.lineas_teclas(A.TECLAS_CEREMONIA, __import__("juego.mando", fromlist=["x"]).PANTALLA)
        return ". ".join(f"{tecla}: {que}" for tecla, que in A.TECLAS_CEREMONIA) + "."

    def _cerrar(self):
        self.acabado = True
        self.esperando = False
        for c in self.bucles:
            c.parar()
        self.bucles = []
        if self in self.app.pila:
            debajo = self.app.pila[self.app.pila.index(self) - 1] if self.app.pila.index(self) > 0 else None
            final = I.hueco(self.final() if callable(self.final) else (self.final or ""))
            if final and isinstance(debajo, Menu):
                debajo.antes = final
                final = ""
            self.app.cerrar(self)
            if final:
                self.app.decir(final)

    def acabar(self):
        if self.acabado:
            return
        if self.al_acabar:
            self.al_acabar()
        self._cerrar()

    def salir(self):
        if self.acabado:
            return
        self.app.son("menu_atras")
        if self.al_salir:
            self.al_salir()
        self._cerrar()


def _seg(k):
    return AJ("seg_" + k)


def _cura(ig):
    return ig["cura"]


def _con_mayuscula(t):
    return t[:1].upper() + t[1:] if t else t


def _nombre_cura(ig):
    """Como se le nombra dentro de una frase: «el padre Anselmo», en minúscula; contraer() lo arregla al decirlo."""
    return _cura(ig)


# ====================================================================== la misa
def misa(p, ig, l, minuto):
    """La misa, por partes, con su sonido. Al acabar: un poco de ánimo (una vez al día) y el tiempo que ha pasado."""
    cura = _nombre_cura(ig)
    fiesta = p.igl_fiesta(ig) and minuto == ig["fiesta_misa"]
    from .encuentros import dia_semana
    domingo = dia_semana(p) == 6
    estado = {"hecho": 0.0, "comulga": False}
    titulo = tr("Misa en {iglesia}").format(iglesia=l.nombre)
    if fiesta:
        titulo = tr("Misa mayor de {patron} en {iglesia}").format(patron=ig["patron"], iglesia=l.nombre)

    def fin():
        j = p.j
        j.stats["misas"] = j.stats.get("misas", 0) + 1
        if estado["comulga"]:
            j.stats["comuniones"] = j.stats.get("comuniones", 0) + 1
        p.pasar_horas(AJ("misa_horas"))
        if p.igl_una_vez("misa"):
            p.cambiar_animo(AJ("misa_animo"))

    def antes():
        p.pasar_horas(AJ("misa_horas") * max(0.1, c.hechos / max(1, c.total)))
    c = Ceremonia(p, titulo, al_acabar=fin)
    c.al_salir = lambda: (antes(), setattr(c, "final", AJ.frase("frases_misa_sales_antes")))
    c.bucle("nave_iglesia", 0.2)

    c.frase(0.5, tr("las campanas"), "frases_misa_campanas", son="campanas_misa", vol=0.9)
    if fiesta:
        c.frase(_seg("corto"), tr("las campanas"), "frases_misa_fiesta", patron=ig["patron"])

    def entrada():
        c.son("organo", vol=0.8)
        c.elegir(AJ.frase("frases_misa_entrada", cura=cura) + " " + tr("¿Qué haces?"), [
            (tr("Ponerte en pie con los demás"), tr("Te levantas cuando entra el sacerdote, como todos."), lambda: (c.son("pasos_nave", vol=0.5), c.decir(tr("Te pones en pie.")))),
            (tr("Seguir sentad[o|a] en el banco"), tr("Nadie te dice nada: cada uno vive la misa a su manera."), lambda: c.decir(tr("Te quedas sentad[o|a], escuchando.")))])
    c.paso(_seg("medio"), tr("la entrada"), entrada)
    c.frase(_seg("corto"), tr("el canto de entrada"), "frases_misa_canto", son="canto_asamblea", vol=0.8)

    def saludo():
        c.elegir(AJ.frase("frases_misa_saludo", cura=cura), [
            (tr("Responder: «Y con tu espíritu»"), tr("Respondes con la asamblea."), lambda: (c.son("rezo_murmullo", vol=0.5), c.decir(AJ.frase("frases_misa_respuesta")))),
            (tr("Seguir en silencio"), tr("Escuchas sin responder."), lambda: c.decir(tr("Escuchas en silencio.")))])
    c.paso(_seg("largo"), tr("el saludo"), saludo)
    c.frase(_seg("corto"), tr("el acto penitencial"), "frases_misa_perdon", son="rezo_murmullo", vol=0.5)
    c.frase(_seg("medio"), tr("las lecturas"), "frases_misa_lectura")
    c.frase(_seg("largo"), tr("las lecturas"), "frases_misa_fin_lectura", son="rezo_murmullo", vol=0.4)
    c.frase(_seg("corto"), tr("el salmo"), "frases_misa_salmo", son="canto_asamblea", vol=0.7)
    if p.igl_en_coro(ig) and (domingo or fiesta):
        c.frase(_seg("corto"), tr("el salmo"), "frases_misa_coro")
    # La homilía casa con el evangelio (issue 78): cada sermón trae el suyo en los datos; antes se elegían por separado.
    sermones = [s for s in I.SERMONES if not s["iglesias"] or ig["id"] in s["iglesias"]] or I.SERMONES
    sermon = random.choice(sermones) if sermones else None
    if sermon is not None and sermon.get("evangelio"):
        evangelio = sermon["evangelio"]
        c.paso(_seg("medio"), tr("el evangelio"), lambda: (c.son("pasos_nave", vol=0.4), c.decir(hueco(evangelio, cura=cura, iglesia=l.nombre, patron=ig["patron"] or l.nombre))))
    else:
        c.frase(_seg("medio"), tr("el evangelio"), "frases_misa_evangelio", son="pasos_nave", vol=0.4, cura=cura)
    if sermon is not None:
        c.frase(_seg("largo"), tr("la homilía"), "frases_misa_homilia", cura=cura)
        for parte in sermon["partes"]:
            c.paso(_seg("medio"), tr("la homilía"), lambda t=parte: c.decir(hueco(t, cura=cura, iglesia=l.nombre, patron=ig["patron"] or l.nombre)))
    c.frase(_seg("largo"), tr("el credo"), "frases_misa_credo", son="rezo_murmullo", vol=0.6)

    def colecta():
        c.son("canto_asamblea", vol=0.5)
        texto = AJ.frase("frases_misa_colecta")
        if p.igl_motivo():
            c.decir(texto + " " + tr("En un servidor en línea no hay colecta: la cesta pasa de largo."))
            return

        def dar(n):
            if p.igl_dar(n, ig):
                c.decir(AJ.frase("frases_misa_colecta_das", euros=euros_txt(n)))
            else:
                c.decir(AJ.frase("frases_misa_colecta_nada"))

        def otra():
            c.pedir_euros(tr("¿Cuántos euros das en la colecta? Llevas {dinero}.").format(dinero=p.j.dinero), dar, lambda: c.decir(AJ.frase("frases_misa_colecta_nada")))
        ops = [(tr("Dar {euros}").format(euros=euros_txt(n)), tr("Lo que des va a la parroquia. Llevas {dinero} euros.").format(dinero=p.j.dinero), lambda n=n: dar(n))
               for n in _cantidades() if n <= p.j.dinero]
        ops.append((tr("Dar otra cantidad"), tr("Escribes cuánto quieres dar."), otra))
        ops.append((tr("No dar nada esta vez"), tr("Nadie mira lo que echa cada uno."), lambda: c.decir(AJ.frase("frases_misa_colecta_nada"))))
        c.elegir(texto + " " + tr("¿Cuánto das?"), ops)
    c.paso(_seg("largo"), tr("la colecta"), colecta)
    c.frase(_seg("medio"), tr("la consagración"), "frases_misa_consagracion", son="campanilla", vol=0.8, cura=cura)
    c.frase(_seg("largo"), tr("el padrenuestro"), "frases_misa_padrenuestro", son="rezo_murmullo", vol=0.6)

    def paz():
        def dar():
            c.decir(AJ.frase("frases_misa_paz_das"))
            if p.igl_una_vez("paz"):
                p.cambiar_animo(AJ("paz_animo"))
        c.elegir(AJ.frase("frases_misa_paz"), [
            (tr("Dar la paz a quien tienes al lado"), tr("Le das la mano y le deseas la paz."), dar),
            (tr("Saludar con una inclinación de cabeza"), tr("Un gesto, sin tocar a nadie."), lambda: c.decir(tr("Inclinas la cabeza hacia los de al lado, que te devuelven el gesto."))),
            (tr("Seguir en tu sitio"), tr("No pasa nada por no darla."), lambda: c.decir(tr("Te quedas en tu sitio.")))])
    c.paso(_seg("medio"), tr("la paz"), paz)

    def comunion():
        gracia = p.igl_en_gracia()

        def comulgar():
            estado["comulga"] = True
            c.son("pasos_nave", vol=0.5)
            c.decir(AJ.frase("frases_misa_comunion", cura=cura))
            if p.igl_una_vez("comunion"):
                p.cambiar_animo(AJ("comunion_animo"))

        def bendicion():
            c.son("pasos_nave", vol=0.5)
            c.decir(AJ.frase("frases_misa_bendicion_sola", cura=cura))
            if p.igl_una_vez("bendicion"):
                p.cambiar_animo(AJ("bendicion_animo"))
        ops = []
        if gracia:
            ops.append((tr("Acercarte a comulgar"), tr("Haces la fila con los demás y recibes la comunión."), comulgar))
        ops.append((tr("Acercarte a recibir la bendición"), tr("Con los brazos cruzados sobre el pecho: el sacerdote te bendice. Vale siempre, también sin confesarte."), bendicion))
        ops.append((tr("Seguir en el banco"), tr("Te quedas sentad[o|a] mientras los demás se acercan."), lambda: c.decir(AJ.frase("frases_misa_comunion_no"))))
        aviso = AJ.frase("frases_misa_comunion_aviso", cura=cura)
        if not gracia:
            aviso += " " + tr("Llevas cosas graves sin confesar: puedes acercarte a recibir la bendición, o confesarte antes de otra misa.")
        c.elegir(aviso, ops)
    c.paso(_seg("medio"), tr("la comunión"), comunion)
    c.frase(_seg("largo"), tr("la bendición"), "frases_misa_bendicion", son="organo", vol=0.6, cura=cura)
    c.frase(_seg("medio"), tr("la salida"), "frases_misa_salida", son="campanas_misa", vol=0.8)
    p.app.abrir(c)
    return c


def _cantidades():
    out = []
    for x in AJ.lista("colecta_cantidades"):
        try:
            n = int(float(x))
        except (TypeError, ValueError):
            continue
        if n > 0 and n not in out:
            out.append(n)
    return out or [1, 2, 5, 10, 20, 50]


# ====================================================================== la confesión
def confesion(p, ig, l):
    """El sacerdote pregunta; cuentas lo que has hecho de verdad (o no). Nunca te denuncia."""
    cura = _nombre_cura(ig)
    st = {"contados": [], "mentira": False, "pequenas": False}

    def fin():
        contados = st["contados"]
        quedan = [x for x in p.igl_pecados() if x[0]["id"] not in {pe["id"] for pe, _ in contados}]
        j = p.j
        p.pasar_horas(0.25)
        if st["mentira"]:
            return
        if contados:
            p.igl_confesar(contados)
            j.stats["confesiones"] = j.stats.get("confesiones", 0) + 1
            p.igl()["confesion_dia"] = p.dia
            pen = p.igl_penitencia_para(contados)
            if pen:
                pen["cura"] = cura
                p.igl()["penitencia"] = pen
            if p.igl_una_vez("confesion"):
                p.cambiar_animo(AJ("confesion_animo"))
        elif st["pequenas"]:
            j.stats["confesiones"] = j.stats.get("confesiones", 0) + 1
            if p.igl_una_vez("confesion"):
                p.cambiar_animo(AJ("pequenas_animo"))
        st["quedan"] = quedan

    def final():
        if st["mentira"]:
            return ""
        t = ""
        if st["contados"]:
            t = AJ.frase("frases_confesion_absolucion", cura=cura)
            pen = p.igl_penitencia()
            if pen:
                t += " " + tr("Como penitencia: {texto}").format(texto=p.igl_penitencia_txt(pen))
            t += " " + AJ.frase("frases_confesion_secreto", cura=cura)
            if st.get("quedan"):
                t += " " + AJ.frase("frases_confesion_calla", cura=cura)
        elif st["pequenas"]:
            t = AJ.frase("frases_confesion_absolucion", cura=cura)
        return t
    c = Ceremonia(p, tr("El confesionario de {iglesia}").format(iglesia=l.nombre), al_acabar=fin, final=final,
                  al_salir=lambda: setattr(c, "final", tr("Te levantas y sales del confesionario.")))

    def inicio():
        c.son("confesionario", vol=0.8)
        c.elegir(AJ.frase("frases_confesion_inicio", cura=cura), [
            (tr("Responder: «Sin pecado concebida»"), tr("La respuesta de siempre."), lambda: c.decir(AJ.frase("frases_confesion_respuesta"))),
            (tr("Seguir en silencio"), tr("No hace falta saberse las fórmulas."), lambda: c.decir(tr("Te quedas en silencio un momento.")))])
    c.paso(0.5, tr("el saludo"), inicio)

    def preguntar(primera=True):
        pend = [x for x in p.igl_pecados() if x[0]["id"] not in {pe["id"] for pe, _ in st["contados"]}]
        ops = []
        for pe, n in pend:
            ops.append((_con_mayuscula(hueco(pe["confiesas"], n=n)), tr("Lo cuentas tal cual. Sale de lo que has hecho en la partida."), lambda x=(pe, n): contar([x])))
        if len(pend) > 1:
            ops.append((tr("Contárselo todo"), tr("Todo lo que llevas dentro, de una vez."), lambda: contar(pend)))
        if not pend and not st["contados"]:
            ops.append((tr("Contarle las pequeñas cosas de cada día"), tr("No has hecho nada grave, pero hay cosas que pesan igual."), pequenas))
        if pend and not st["contados"]:
            ops.append((tr("Decir que no has hecho nada malo"), tr("Mientes. El sacerdote no te va a delatar, pero tampoco te puede absolver de lo que no cuentas."), mentir))
        ops.append((tr("Terminar: no contar nada más"), tr("Lo que no cuentes sigue ahí; puedes volver otro día."), terminar))
        texto = AJ.frase("frases_confesion_pregunta", cura=cura) if primera else tr("«¿Algo más?»")
        c.elegir(texto, ops)

    def contar(lista):
        for pe, n in lista:
            st["contados"].append((pe, n))
        pe = max(lista, key=lambda x: x[0]["gravedad"])[0]
        resp = random.choice(pe["respuestas"]) if pe["respuestas"] else tr("«Gracias por contármelo. No es fácil»."
                                                                           )
        c.decir(cura + ": " + hueco(resp, cura=cura))
        c.pasos.insert(0, [_seg("medio"), tr("lo que cuentas"), lambda: preguntar(False)])
        c.total += 1

    def pequenas():
        st["pequenas"] = True
        c.decir(AJ.frase("frases_confesion_pequenas", cura=cura))

    def mentir():
        st["mentira"] = True
        c.decir(AJ.frase("frases_confesion_mientes", cura=cura))

    def terminar():
        if not st["contados"] and not st["pequenas"] and not st["mentira"]:
            c.decir(AJ.frase("frases_confesion_nada", cura=cura) if not p.igl_pecados() else AJ.frase("frases_confesion_calla", cura=cura))
    c.paso(_seg("medio"), tr("lo que cuentas"), preguntar)
    c.paso(_seg("corto"), tr("la absolución"), lambda: c.son("rezo_murmullo", vol=0.4))
    p.app.abrir(c)
    return c


# ====================================================================== la boda
def religiosa(p, r):
    """¿Es la boda por la iglesia de quien ya está casado por lo civil (1.8.3, issue 78)? Con la opción, y una sola vez."""
    return r.get("compromiso") == "casados" and not r.get("boda_iglesia") and bool(p.cfg["boda_iglesia_casados"])


def _motivo(p, pers, pronto=True):
    """Por qué no os podéis casar por la iglesia ahora, o vacío. Ya casados por lo civil, solo pesan la policía y estar
    separados; si no, lo de siempre (hon_boda_motivo)."""
    r = p.relacion(pers["id"])
    if r.get("boda_iglesia"):
        return tr("Ya os casasteis por la iglesia.")
    if r.get("compromiso") == "casados":
        if not p.cfg["boda_iglesia_casados"]:
            return tr("Ya estáis casados.")
        if r.get("sep"):
            return tr("Estáis separados: primero tendríais que reconciliaros.")
        if p.j.pareja != pers["id"]:
            return tr("Antes tenéis que volver a estar juntos.")
        return tr("Con la policía buscándote no hay boda que valga.") if p.j.estrellas else ""
    return p.hon_boda_motivo(pers, pronto=pronto)


def boda(p, ig, l, pers):
    """La boda por la iglesia, vivida: entrada, lecturas, los votos que eliges, los anillos, el beso y el arroz. Acaba en la
    misma boda de la vida honrada (hon_boda_celebrar): estáis casados. Si ya lo estabais por lo civil (1.8.3), es vuestra
    boda religiosa, con su entrada y su homilía, y seguís casados como estabais."""
    from .foro_183c import AJ as F
    cura = _nombre_cura(ig)
    nombre = pers["nombre"]
    precio = int(ig["boda_precio"])
    r = p.relacion(pers["id"])
    ya_casados = religiosa(p, r)
    motivo = _motivo(p, pers)
    if motivo:
        p.app.son("error")
        p.app.decir(motivo, True)
        return None
    if not p.pagar_sin_fiar(precio):
        return None

    def fin():
        p.igl().pop("boda", None)
        p.j.stats["bodas_iglesia"] = p.j.stats.get("bodas_iglesia", 0) + 1
        r["boda_iglesia"] = p.dia
        if ya_casados:                                           # ya casados por lo civil: seguís igual, y lo celebráis
            p.pasar_horas(F("boda_religiosa_horas"))
            p.sumar_afinidad(pers["id"], F.entero("boda_religiosa_afinidad"))
            p.son("pareja", cat="interfaz")
            p.cambiar_animo(F("boda_religiosa_animo"))
            p.cambiar_ciudadania(F("boda_religiosa_prestigio") + AJ("boda_prestigio"))
            p.decir(F.frase("frases_boda_religiosa_hecha", iglesia=l.nombre, pareja=nombre) + " " + tr("Son las {hora}.").format(hora=p.hora_txt()), True)
            return
        p.hon_boda_celebrar(pers, frase=AJ.frase("frases_boda_hecha", iglesia=l.nombre, pareja=nombre), horas=AJ("boda_horas"), prestigio=AJ("boda_prestigio"))

    def salir():
        p.j.dinero += precio                                     # la boda queda a medias: no se cobra
        c.final = tr("La boda queda a medias. Podéis empezarla otra vez mientras dure la hora.")
    c = Ceremonia(p, tr("Vuestra boda por la iglesia en {iglesia}").format(iglesia=l.nombre) if ya_casados else tr("Vuestra boda en {iglesia}").format(iglesia=l.nombre),
                  al_acabar=fin, al_salir=salir)
    c.bucle("nave_iglesia", 0.2)
    c.frase(0.5, tr("las campanas"), "frases_boda_campanas", son="campanas_misa", vol=0.9)
    if ya_casados:                                               # su ceremonia aparte: ya casados ante el juez, lo celebráis ante el altar
        c.paso(_seg("medio"), tr("la entrada"), lambda: (c.son("organo", vol=0.9), c.decir(F.frase("frases_boda_religiosa_entrada", pareja=nombre))))
    else:
        c.frase(_seg("medio"), tr("la entrada"), "frases_boda_entrada", son="organo", vol=0.9, pareja=nombre)
    c.frase(_seg("largo"), tr("la lectura"), "frases_boda_lectura", pareja=nombre)
    if ya_casados:
        c.paso(_seg("largo"), tr("la homilía"), lambda: c.decir(F.frase("frases_boda_religiosa_homilia", cura=cura)))
    else:
        c.frase(_seg("largo"), tr("la homilía"), "frases_boda_homilia", cura=cura)

    def votos():
        ops = [(v, tr("Lo dices tú, mirando a {nombre}.").format(nombre=nombre), lambda v=v: c.decir(tr("Dices: «{v}»").format(v=v))) for v in [I.hueco(x) for x in AJ.lista("votos")]]
        ops.append((tr("Seguir: decir el «sí, quiero» y nada más"), tr("Lo justo, sin adornos."), lambda: c.decir(tr("Dices: «Sí, quiero»."))))
        c.elegir(AJ.frase("frases_boda_votos", cura=cura) + " " + tr("¿Qué le dices?"), ops)
    c.paso(_seg("largo"), tr("los votos"), votos)
    c.frase(_seg("medio"), tr("los votos"), "frases_boda_votos_pareja", pareja=nombre)

    def anillos():
        c.son("anillos", vol=0.8)
        c.decir(AJ.frase("frases_boda_anillos", pareja=nombre))
    c.paso(_seg("medio"), tr("los anillos"), anillos)

    def beso():
        def besar():
            c.son("boda_arroz", vol=0.5)
            c.decir(AJ.frase("frases_boda_beso", pareja=nombre))

        def abrazar():
            c.son("boda_arroz", vol=0.5)
            c.decir(AJ.frase("frases_boda_abrazo", pareja=nombre))
        c.elegir(AJ.frase("frases_boda_declara", cura=cura), [
            (tr("Besar a {nombre}").format(nombre=nombre), tr("El beso de los novios."), besar),
            (tr("Seguir: abrazar a {nombre}").format(nombre=nombre), tr("Un abrazo largo, delante de todos."), abrazar)])
    c.paso(_seg("medio"), tr("el beso"), beso)
    c.frase(_seg("medio"), tr("la salida"), "frases_boda_arroz", son="boda_arroz", vol=0.9)
    p.app.abrir(c)
    return c


# ====================================================================== bautizos, funerales, procesión y coro
def evento(p, ig, l, e):
    """Un bautizo o un funeral de un vecino, al que asistes."""
    cura = _nombre_cura(ig)
    kw = {"cura": cura, "nombre": e["nombre"], "apellido": e["apellido"]}
    bautizo = e["tipo"] == "bautizo"

    def fin():
        d = p.igl()
        d["asistidos"] = (list(d.get("asistidos", [])) + [e["id"]])[-30:]
        clave = "bautizos" if bautizo else "funerales"
        p.j.stats[clave] = p.j.stats.get(clave, 0) + 1
        p.pasar_horas(AJ("ceremonia_horas"))
    titulo = (tr("El bautizo de {nombre}") if bautizo else tr("El funeral de {nombre} {apellido}")).format(**kw)
    c = Ceremonia(p, titulo, al_acabar=fin)
    c.bucle("nave_iglesia", 0.2)
    frases = AJ.lista("frases_bautizo" if bautizo else "frases_funeral")
    sonidos = (["organo", "canto_asamblea", "boda_arroz"] if bautizo else ["toque_difuntos", "rezo_murmullo", "pasos_nave"])
    for k, f in enumerate(frases):
        c.paso(0.5 if k == 0 else _seg("medio"), titulo, lambda f=f, s=sonidos[min(k, len(sonidos) - 1)]: (c.son(s, vol=0.7), c.decir(hueco(f, **kw))))

    def despedida():
        if bautizo:
            def felicitar():
                c.decir(tr("Felicitas a los padres, que te dan las gracias y un puñado de caramelos."))
                if p.igl_una_vez("bautizo"):
                    p.cambiar_animo(AJ("bautizo_animo"))
            c.elegir(tr("La familia {apellido} recibe a la gente en la puerta.").format(**kw), [
                (tr("Felicitar a la familia"), tr("Unas palabras para los padres."), felicitar),
                (tr("Seguir tu camino"), "", lambda: c.decir(tr("Sales sin molestar.")))])
        else:
            def pesame():
                c.decir(tr("Das el pésame a la familia. Te aprietan la mano: «Gracias por venir»."))
                if p.igl_una_vez("funeral"):
                    p.cambiar_ciudadania(AJ("funeral_prestigio"))
            c.elegir(tr("La familia de {nombre} recibe el pésame en la puerta.").format(**kw), [
                (tr("Dar el pésame a la familia"), tr("Acompañar en el dolor también es estar."), pesame),
                (tr("Seguir: salir en silencio"), "", lambda: c.decir(tr("Sales en silencio.")))])
    c.paso(_seg("medio"), tr("la despedida"), despedida)
    p.app.abrir(c)
    return c


def procesion(p, ig, l):
    """La procesión de las fiestas: caminas con la banda y la gente por las calles, y vuelves a la iglesia."""
    patron = ig["patron"]

    def fin():
        p.j.stats["procesiones"] = p.j.stats.get("procesiones", 0) + 1
        quedan = max(0.0, ig["procesion"] + AJ("procesion_minutos") - p.reloj) / 60.0
        p.pasar_horas(max(0.25, quedan))
        if p.igl_una_vez("procesion"):
            p.cambiar_animo(AJ("procesion_animo"))
            p.cambiar_ciudadania(AJ("procesion_prestigio"))
    c = Ceremonia(p, tr("La procesión de {patron}").format(patron=patron), al_acabar=fin)
    c.bucle("procesion_banda", 0.5)
    c.bucle("multitud", 0.25)
    c.frase(0.5, tr("la salida"), "frases_procesion_empieza", son="campanas_misa", vol=0.8, patron=patron, iglesia=l.nombre)
    frases = AJ.lista("frases_procesion")
    for k, f in enumerate(frases):
        c.paso(_seg("largo"), tr("por las calles"), lambda f=f: c.decir(hueco(f, patron=patron)))
        if k == 0:
            def acompanar():
                c.elegir(tr("¿Cómo la acompañas?"), [
                    (tr("Llevar una vela encendida"), tr("Como muchos vecinos, con una vela en la mano."), lambda: (c.son("vela_encender", vol=0.6), c.decir(tr("Te dan una vela y la llevas encendida, protegiéndola del aire con la mano.")))),
                    (tr("Cantar con la gente"), tr("Las coplas de siempre."), lambda: (c.son("canto_asamblea", vol=0.6), c.decir(tr("Cantas las coplas con los vecinos, aunque no te sabes la letra entera.")))),
                    (tr("Seguir caminando en silencio"), "", lambda: c.decir(tr("Caminas en silencio, entre la gente.")))])
            c.paso(_seg("corto"), tr("por las calles"), acompanar)
    c.frase(_seg("largo"), tr("la vuelta"), "frases_procesion_fin", son="campanas_misa", vol=0.9, iglesia=l.nombre)
    p.app.abrir(c)
    return c


def ensayo(p, ig, l):
    """El ensayo del coro, si cantas en él."""
    patron = ig["patron"] or l.nombre

    def fin():
        p.j.stats["ensayos_coro"] = p.j.stats.get("ensayos_coro", 0) + 1
        p.pasar_horas(AJ("coro_horas"))
        if p.igl_una_vez("coro"):
            p.cambiar_animo(AJ("coro_animo"))
            p.cambiar_ciudadania(AJ("coro_prestigio"))
    c = Ceremonia(p, tr("Ensayo del coro de {iglesia}").format(iglesia=l.nombre), al_acabar=fin)
    frases = AJ.lista("frases_coro_ensayo")
    for k, f in enumerate(frases):
        c.paso(0.5 if k == 0 else _seg("medio"), tr("el ensayo"), lambda f=f, k=k: (c.son("organo" if k == 0 else "canto_asamblea", vol=0.7), c.decir(hueco(f, patron=patron))))
        if k == 0:
            c.paso(_seg("corto"), tr("el ensayo"), lambda: c.elegir(tr("Os toca. ¿Cómo cantas?"), [
                (tr("Cantar con fuerza"), tr("Que se te oiga."), lambda: c.decir(tr("Cantas con fuerza. La directora te pide, con un gesto, que no tanto."))),
                (tr("Cantar bajito, siguiendo a los demás"), tr("Para aprenderte la melodía."), lambda: c.decir(tr("Cantas bajito, pegad[o|a] a la voz de tu compañero, hasta que te la sabes."))),
                (tr("Seguir escuchando"), tr("Hoy solo escuchas."), lambda: c.decir(tr("Escuchas a los demás y tarareas por lo bajo.")))]))
    p.app.abrir(c)
    return c


# ====================================================================== el menú de la iglesia
def menu_lugar(p, l):
    """El menú de un lugar de iglesia o de congregación. Lo llama la entrada a los lugares (menus_juego) en lugar del monumento."""
    if I.templo(l) is None:
        return menu_congregacion(p, l)
    ig = I.templo(l)
    app = p.app
    if p.j.veh:
        app.decir(tr("{nombre}. Bájate del vehículo con F para entrar.").format(nombre=l.nombre), True)
        return None
    if not p.igl_abierta(ig):
        app.son("error")
        prox = p.igl_proxima_misa(ig)
        app.decir(AJ.frase("frases_cerrada", iglesia=l.nombre, abre=hora_dicha(ig["abre"] * 60)) + (" " + tr("Próxima misa: {cuando}.").format(cuando=p.igl_cuando(*prox)) if prox else ""), True)
        return None
    p.igl_cumplir("voluntariado")
    cura = _nombre_cura(ig)
    servidor = p.igl_motivo()

    def titulo():
        t = l.nombre
        if p.igl_misa_ahora(ig) is not None and not p.en_servidor:
            t += ". " + tr("Está a punto de empezar la misa")
        else:
            prox = p.igl_proxima_misa(ig)
            if prox:
                t += ". " + tr("Próxima misa: {cuando}").format(cuando=p.igl_cuando(*prox))
        return t + ". " + tr("Tienes {dinero} euros").format(dinero=p.j.dinero)

    def refrescar():
        m.refrescar(False)

    def oir(minuto):
        misa(p, ig, l, minuto)

    def no_confesar():
        p.son("pasos_nave", vol=0.4)
        app.decir(AJ.frase("frases_confesion_misa", cura=cura), True)

    def esperar(minuto):
        p.son("pasan_horas", cat="interfaz")
        p.pasar_horas(max(0.0, minuto - p.reloj) / 60.0)
        misa(p, ig, l, minuto)

    def opciones():
        ops = []
        ahora = p.igl_misa_ahora(ig)
        if ahora is not None:
            fiesta = p.igl_fiesta(ig) and ahora == ig["fiesta_misa"]
            ops.append(Opcion(tr("Oír la misa mayor de {patron}").format(patron=ig["patron"]) if fiesta else tr("Oír misa"), lambda: oir(ahora), callado=True,
                              ayuda=tr("La misa, por partes y con su sonido: las campanas, la entrada, las lecturas, la homilía, la colecta, la paz, la comunión y la bendición. En algunos momentos participas con un menú pequeño. Escape para salir antes.")
                              + (" " + tr("En un servidor en línea la misa empieza cuando llegas.") if servidor else "")))
        else:
            prox = p.igl_proxima_misa(ig)
            if prox and prox[0] == p.dia and (prox[1] - p.reloj) / 60.0 <= AJ("esperar_max") and not servidor:
                ops.append(Opcion(tr("Esperar en un banco a la misa de las {hora}").format(hora=hora_dicha(prox[1])), lambda: esperar(prox[1]), callado=True,
                                  ayuda=tr("Pasa el tiempo sentad[o|a] en la iglesia hasta que empieza la misa.")))
        ops.append(Opcion(lambda: tr("Horario: ") + p.igl_horario_txt(ig), ayuda=tr("Las misas de entre semana y las de los domingos. Se puede entrar un rato antes y hasta poco después de que empiecen.")))
        if p.igl_confesion_espera(ig):
            ops.append(Opcion(I.contraer(tr("Confesarte con {cura}: ahora no, va a empezar la misa").format(cura=cura)), lambda: no_confesar(), callado=True,
                              ayuda=tr("La misa está a punto de empezar o ya ha empezado: el sacerdote te pedirá que vuelvas al terminar, para que no te quedes sin misa. Se cambia en Opciones, Vida, reputación y consecuencias.")))
        else:
            ops.append(Opcion(I.contraer(tr("Confesarte con {cura}").format(cura=cura)), lambda: confesion(p, ig, l), callado=True,
                          ayuda=tr("En el confesionario: le cuentas lo que de verdad has hecho, lo callas o mientes. Te responde según lo que cuentes y te pone una penitencia. Lo que se dice allí no sale de allí: nunca te denuncia. Alivia el ánimo.")))
        ops.append(Opcion(I.contraer(tr("Hablar con {cura}").format(cura=cura)), lambda: charla(p, ig, l), ayuda=ig["cura_desc"] or tr("El sacerdote de esta iglesia.")))
        precio = AJ.entero("vela_precio")
        ops.append(Opcion((tr("Encender una vela") if servidor else tr("Encender una vela: {euros}").format(euros=euros_txt(precio))), lambda: vela(p, ig, l), callado=True,
                          ayuda=tr("Ante el altar, por quien quieras. Te deja un momento de calma.")))
        ops.append(Opcion(tr("Rezar en silencio"), lambda: rezar(p, ig, l), callado=True,
                          ayuda=tr("Un rato sentad[o|a] en un banco del fondo, en silencio. Pasa un cuarto de hora y te tranquiliza. Si tu penitencia es rezar, la cumples.")))
        if servidor:
            ops.append(Opcion(tr("Donativos: ") + servidor, ayuda=tr("En un servidor en línea no hay colecta ni donativos.")))
        else:
            ops.append(Opcion(tr("Dejar un donativo en el cepillo"), lambda: donativo(p, ig, l, refrescar),
                              ayuda=tr("Lo que quieras, para la parroquia. Cuenta para tu prestigio, poco a poco, y para una penitencia de limosna o de devolver algo.")))
        pen = p.igl_penitencia()
        if pen:
            ops.append(Opcion(lambda: tr("Tu penitencia: ") + p.igl_penitencia_txt(pen), ayuda=tr("La que te puso el sacerdote al confesarte. Cumplirla te da algo de prestigio. Se pasa sola en unos días si no la cumples.")))
        # bautizos, funerales y fiestas
        e = p.igl_evento_ahora(ig)
        if e:
            t = tr("Asistir al bautizo de {nombre}") if e["tipo"] == "bautizo" else tr("Asistir al funeral de {nombre} {apellido}")
            ops.append(Opcion(t.format(nombre=e["nombre"], apellido=e["apellido"]), lambda: evento(p, ig, l, e), callado=True,
                              ayuda=tr("Un vecino del pueblo. La ceremonia se vive por partes; al acabar puedes saludar a la familia.")))
        else:
            for ev in p.igl_eventos(ig):
                if ev["hora"] > p.reloj:
                    ops.append(Opcion(hueco(AJ.frase("frases_" + ev["tipo"] + "_anuncio", hora=hora_dicha(ev["hora"]), nombre=ev["nombre"], apellido=ev["apellido"])),
                                      ayuda=tr("Puedes venir a esa hora.")))
        if p.igl_fiesta(ig):
            if p.igl_procesion_ahora(ig) and not servidor:
                ops.append(Opcion(tr("Acompañar la procesión de {patron}").format(patron=ig["patron"]), lambda: procesion(p, ig, l), callado=True,
                                  ayuda=tr("Caminas con la banda y los vecinos por las calles, detrás de la imagen, y vuelves con ella a la iglesia.")))
            else:
                ops.append(Opcion(AJ.frase("frases_fiesta_anuncio", patron=ig["patron"], lugar=p.mapas[l.mapa].nombre, misa=hora_dicha(ig["fiesta_misa"]), procesion=hora_dicha(ig["procesion"])),
                                  ayuda=tr("Las fiestas del patrón: la misa mayor y la procesión por las calles, que se oye desde lejos.")))
        else:
            dia = p.igl_proxima_fiesta(ig)
            if dia is not None:
                ops.append(Opcion(tr("Las fiestas de {patron}: el {dia}").format(patron=ig["patron"], dia=p.fecha_txt(dia)),
                                  ayuda=tr("Ese día hay misa mayor y procesión por las calles.")))
        # el coro
        if ig["coro_dia"]:
            if p.igl_en_coro(ig):
                if p.igl_ensayo_ahora(ig):
                    ops.append(Opcion(tr("Ensayar con el coro"), lambda: ensayo(p, ig, l), callado=True, ayuda=tr("Un rato cantando con los demás. Sube el ánimo.")))
                ops.append(Opcion(tr("Dejar el coro"), lambda: (p.igl()["coro"].remove(ig["id"]), app.decir(tr("Te despides de la directora del coro."), True), refrescar()),
                                  ayuda=tr("Dejas de cantar en él. Puedes volver cuando quieras.")))
            else:
                ops.append(Opcion(tr("Apuntarte al coro"), lambda: apuntarte(p, ig, refrescar),
                                  ayuda=tr("Ensaya una vez a la semana y canta en las misas de los domingos y de las fiestas.")))
        # la boda
        ops += _ops_boda(p, ig, l, refrescar)
        # el lado oscuro: el cepillo
        if not servidor and p.j.reputacion >= AJ("cepillo_fama"):
            ops.append(Opcion(tr("Forzar el cepillo de los donativos"), lambda: robar_cepillo(p, ig, l, m), callado=True,
                              ayuda=tr("Es un delito: si alguien te ve, llama a la policía y los vecinos lo sabrán. Lo que saques es dinero que no puedes justificar.")))
        return ops
    intro = AJ.frase("frases_entrar", iglesia=l.nombre, cura=cura) if p.igl_una_vez("entrar:" + ig["id"]) else None
    m = Menu(app, titulo, opciones, intro=intro)
    app.abrir(m)
    return m


def _ops_boda(p, ig, l, refrescar):
    j = p.j
    if not ig["bodas"] or not p.vida_sentimental() or not j.pareja:
        return []
    r = p.relacion(j.pareja)
    ya_casados = religiosa(p, r)
    if r.get("compromiso") != "prometidos" and not ya_casados:
        return []
    pers = p.persona_social(j.pareja)
    if not pers:
        return []
    if p.igl_motivo():
        return [Opcion(tr("La boda por la iglesia: ") + p.igl_motivo(), ayuda=tr("En un servidor en línea no hay bodas."))]
    b = p.igl_boda()
    if b and b.get("iglesia") == ig["id"] and p.igl_boda_ahora(ig):
        return [Opcion(tr("Celebrar vuestra boda: {n} euros").format(n=ig["boda_precio"]), lambda: boda(p, ig, l, pers), callado=True,
                       ayuda=tr("Ya casados por lo civil, es vuestra boda religiosa: la entrada, la lectura, la homilía, los votos que eliges, los anillos, el beso y el arroz. Seguís casados como estabais.")
                       if ya_casados else tr("La ceremonia, vivida: la entrada, la lectura, los votos que eliges, los anillos, el beso y el arroz a la salida. Al acabar, estáis casados."))]
    if b:
        otra = next((x for x in I.IGLESIAS if x["id"] == b.get("iglesia")), ig)
        return [Opcion(tr("Vuestra boda: {cuando}, en {iglesia}").format(cuando=p.igl_cuando(b["dia"], b["hora"]), iglesia=I.nombre_iglesia(p, otra)),
                       ayuda=tr("Venid un rato antes. Si faltáis, se pierde la fecha y hay que fijar otra."))]
    if ya_casados:
        return [Opcion(I.contraer(tr("Hablar con {cura} de vuestra boda por la iglesia").format(cura=_nombre_cura(ig))), lambda: fijar_boda(p, ig, l, pers, refrescar),
                       ayuda=tr("Ya estáis casados por lo civil: elegís el día y {cura} celebra aquí vuestra boda religiosa, con su ceremonia. Cuesta {n} euros, que se pagan ese día.").format(cura=_cura(ig), n=ig["boda_precio"]))]
    return [Opcion(I.contraer(tr("Hablar con {cura} de vuestra boda").format(cura=_nombre_cura(ig))), lambda: fijar_boda(p, ig, l, pers, refrescar),
                   ayuda=tr("Estáis prometidos: elegís el día y {cura} os casa aquí, en una ceremonia de verdad. Cuesta {n} euros, que se pagan el día de la boda.").format(cura=_cura(ig), n=ig["boda_precio"]))]


def fijar_boda(p, ig, l, pers, refrescar):
    app = p.app
    motivo = _motivo(p, pers, pronto=False)
    if motivo:
        app.son("error")
        app.decir(motivo, True)
        return
    from .honrado import AJ as HON
    r = p.relacion(pers["id"])
    desde = p.dia + 1 if religiosa(p, r) else max(p.dia + 1, int(r.get("compromiso_dia", p.dia)) + HON.entero("boda_dias"))
    hora = int(AJ("boda_hora") * 60)

    def fijar(dia):
        p.igl()["boda"] = {"iglesia": ig["id"], "dia": dia, "hora": hora, "pareja": pers["id"]}
        app.cerrar(mf)
        p.son("pareja", cat="interfaz", vol=0.5)
        app.decir(AJ.frase("frases_boda_fecha", cura=_nombre_cura(ig), dia=p.fecha_txt(dia), hora=hora_dicha(hora), iglesia=l.nombre), True)
        refrescar()
    dice = hueco(random.choice(ig["charla"]["boda"] or AJ.lista("charla_boda")), cura=_nombre_cura(ig))
    ops = [Opcion(tr("El {dia}, a las {hora}").format(dia=p.fecha_txt(d), hora=hora_dicha(hora)), lambda d=d: fijar(d),
                  ayuda=tr("Ese día, aquí, en {iglesia}.").format(iglesia=l.nombre)) for d in range(desde, desde + max(1, AJ.entero("boda_dias_max")))]
    mf = Menu(app, tr("¿Qué día os casáis?"), ops, intro=dice)
    app.abrir(mf)


def opcion_boda_pareja(p, pers):
    """En la ficha de tu pareja (menus_adultos), si estáis prometidos: la boda por la iglesia, si está fijada, o cómo fijarla."""
    if not I.activo(p) or not I.IGLESIAS:
        return []
    b = p.igl_boda()
    if b and b.get("pareja") == pers["id"]:
        ig = next((x for x in I.IGLESIAS if x["id"] == b.get("iglesia")), None)
        if ig is not None:
            return [Opcion(tr("Vuestra boda por la iglesia: {cuando}, en {iglesia}").format(cuando=p.igl_cuando(b["dia"], b["hora"]), iglesia=I.nombre_iglesia(p, ig)),
                           ayuda=tr("Id a la iglesia ese día, un rato antes, y elegid Celebrar vuestra boda."))]
    if religiosa(p, p.relacion(pers["id"])):
        return [Opcion(tr("Casaros también por la iglesia: habla con el sacerdote de una iglesia"),
                       ayuda=tr("Ya estáis casados por lo civil. En cualquier iglesia, el sacerdote fija con vosotros la fecha de vuestra boda religiosa, con su ceremonia aparte. Seguís casados como estabais."))]
    return [Opcion(tr("Casaros por la iglesia: habla con el sacerdote de una iglesia"),
                   ayuda=tr("En cualquier iglesia, el sacerdote fija con vosotros la fecha. La ceremonia se vive por partes, con los votos que eliges, y al acabar estáis casados, como con la boda sencilla."))]


# ====================================================================== lo de cada día en la iglesia
def charla(p, ig, l):
    cura = _nombre_cura(ig)
    app = p.app

    def responde(clave):
        frases = ig["charla"].get(clave) or AJ.lista("charla_" + clave) if clave in ("saludo", "fe", "consejo", "vida", "boda") else ig["charla"].get(clave)
        if clave == "iglesia" and not frases:
            frases = [cura + ": «" + (l.desc or l.nombre) + "»"]
        t = random.choice(frases) if frases else ""
        t = hueco(t, cura=cura, iglesia=l.nombre, patron=ig["patron"] or l.nombre)
        p.son("charla", cat="interfaz", vol=0.3)
        app.decir(t, True)

    def fiestas():
        partes = [p.igl_horario_txt(ig)]
        dia = p.igl_proxima_fiesta(ig)
        if dia is not None:
            partes.append(tr("Las fiestas de {patron} son el {dia}, con misa mayor a las {misa} y procesión a las {procesion}.").format(
                patron=ig["patron"], dia=p.fecha_txt(dia), misa=hora_dicha(ig["fiesta_misa"]), procesion=hora_dicha(ig["procesion"])))
        if ig["coro_dia"]:
            partes.append(tr("El coro ensaya los {dia} a las {hora}.").format(dia=tr(ig["coro_dia"]), hora=hora_dicha(ig["coro_hora"])))
        partes += p.igl_anuncio_dia()
        app.decir(cura + ": " + " ".join(partes), True)

    def ops():
        lista = [Opcion(I.contraer(tr("Saludar a {cura}").format(cura=cura)), lambda: responde("saludo"), ayuda=ig["cura_desc"] or None),
                 Opcion(tr("Preguntarle por {iglesia}").format(iglesia=l.nombre), lambda: responde("iglesia"), ayuda=tr("La historia de la iglesia, contada por él.")),
                 Opcion(tr("Hablar de la fe"), lambda: responde("fe"), ayuda=tr("Lo que piensa, sin sermones. No hace falta ser creyente para preguntar.")),
                 Opcion(tr("Pedirle consejo"), lambda: responde("consejo"), ayuda=tr("Para cuando algo te pesa y no sabes qué hacer.")),
                 Opcion(tr("Preguntarle por su vida"), lambda: responde("vida"), ayuda=tr("Quién es y cómo llegó aquí.")),
                 Opcion(tr("Preguntarle por las misas, las fiestas y el coro"), fiestas, ayuda=tr("Los horarios, las próximas fiestas, el coro y lo que hay hoy: bautizos y funerales."))]
        if p.vida_sentimental() and p.j.pareja and p.relacion(p.j.pareja).get("compromiso") == "prometidos" and ig["bodas"]:
            lista.append(Opcion(tr("Contarle que os queréis casar"), lambda: responde("boda"), ayuda=tr("Para fijar el día, elige en la iglesia Hablar de vuestra boda.")))
        lista.append(Opcion(tr("Despedirte"), lambda: app.cerrar(mc), ayuda=tr("Vuelves a la iglesia.")))
        return lista
    mc = Menu(app, I.contraer(tr("Hablas con {cura}").format(cura=cura)), ops)
    app.abrir(mc)


def vela(p, ig, l):
    precio = AJ.entero("vela_precio")
    if not p.en_servidor and not p.pagar_sin_fiar(precio):
        return
    p.son("vela_encender", cat="interfaz", vol=0.8)
    p.j.stats["velas"] = p.j.stats.get("velas", 0) + 1
    if not p.en_servidor:
        p.igl()["cepillo"][ig["id"]] = p.igl_cepillo(ig) + precio
    p.app.decir(hueco(AJ.frase("frases_vela", patron=ig["patron"] or tr("la Virgen"), iglesia=l.nombre)), True)
    if p.igl_una_vez("vela"):
        p.cambiar_animo(AJ("vela_animo"))


def rezar(p, ig, l):
    p.son("rezo_murmullo", cat="interfaz", vol=0.6)
    p.pasar_horas(AJ("rezar_minutos") / 60.0)
    p.j.stats["rezos"] = p.j.stats.get("rezos", 0) + 1
    p.app.decir(hueco(AJ.frase("frases_rezar", iglesia=l.nombre)), True)
    if p.igl_una_vez("rezar"):
        p.cambiar_animo(AJ("rezar_animo"))
    p.igl_cumplir("rezar")


def donativo(p, ig, l, refrescar=None):
    app = p.app
    if p.igl_motivo():
        app.son("error")
        app.decir(tr("Donativos: ") + p.igl_motivo() + ".", True)
        return

    def dar(n):
        if n > 0 and p.igl_dar(n, ig):
            app.decir(AJ.frase("frases_donativo", euros=euros_txt(n)), True)
        if refrescar:
            refrescar()

    def otra():
        app.cerrar(md)
        app.abrir(EntradaTexto(app, tr("¿Cuántos euros dejas en el cepillo? Llevas {dinero}.").format(dinero=p.j.dinero),
                               lambda t: dar(int("".join(ch for ch in t if ch.isdigit()) or 0)), maximo=7,
                               ayuda=tr("Escribe cuántos euros y pulsa Intro. Escape para no dejar nada.")))
    ops = [Opcion(tr("Dejar {euros}").format(euros=euros_txt(n)), lambda n=n: (app.cerrar(md), dar(n)), callado=True, ayuda=tr("Va al cepillo de la parroquia.")) for n in _cantidades() if n <= p.j.dinero]
    ops.append(Opcion(tr("Otra cantidad"), otra, ayuda=tr("Escribes cuánto.")))
    md = Menu(app, tr("Dejar un donativo. Llevas {dinero} euros").format(dinero=p.j.dinero), ops)
    app.abrir(md)


def apuntarte(p, ig, refrescar):
    p.igl()["coro"].append(ig["id"])
    p.son("canto_asamblea", cat="interfaz", vol=0.4)
    p.app.decir(hueco(AJ.frase("frases_coro_apuntarte", dia=tr(ig["coro_dia"]), hora=hora_dicha(ig["coro_hora"]))), True)
    refrescar()


def robar_cepillo(p, ig, l, m):
    """El cepillo de la iglesia: un delito. Si te ven, la policía y el prestigio; y lo que sacas es dinero negro."""
    app = p.app
    euros = int(p.igl_cepillo(ig))
    if euros < 5:
        app.son("error")
        app.decir(AJ.frase("frases_cepillo_vacio"), True)
        return
    j = p.j
    p.son("cepillo_monedas", cat="interfaz", vol=0.9)
    p.igl()["cepillo"][ig["id"]] = 0.0
    j.dinero += euros
    p.hon_negro(euros)
    j.stats["cepillos"] = j.stats.get("cepillos", 0) + 1
    j.stats["hurtos"] = j.stats.get("hurtos", 0) + 1
    t = AJ.frase("frases_cepillo_robas", euros=euros)
    pct = AJ("cepillo_visto_misa_pct") if p.igl_misa_ahora(ig) is not None else AJ("cepillo_visto_pct")
    app.cerrar(m)
    if random.random() * 100 < pct:
        app.son("error")
        app.decir(t + " " + AJ.frase("frases_cepillo_visto"), True)
        p.cambiar_ciudadania(-AJ("cepillo_prestigio"))
        p.delito(AJ("cepillo_puntos"), tr("robo en una iglesia"), siempre=True)
    else:
        app.decir(t + " " + tr("Nadie te ha visto. Sales sin prisa."), True)


# ====================================================================== la congregación
def menu_congregacion(p, l):
    """La «congregación» de puerta abierta: para quien lleva dinero negro, una tapadera para blanquearlo con donativos."""
    c = I.congregacion(l)
    app = p.app
    if c is None:
        return None
    desc = c["desc"] or l.desc
    if p.j.veh:
        app.decir(tr("{nombre}. Bájate del vehículo con F para entrar.").format(nombre=l.nombre), True)
        return None
    puerta = random.choice(c["frases"]["puerta"]) if c["frases"]["puerta"] else ""
    if p.imp_motivo():
        app.decir(" ".join(x for x in (l.nombre + ".", desc, p.imp_motivo()) if x), True)
        return None
    cerrada = int(p.igl()["cerradas"].get(c["id"], 0))
    if cerrada > p.dia:
        app.son("error")
        app.decir(l.nombre + ". " + (random.choice(c["frases"]["cerrada"]) if c["frases"]["cerrada"] else tr("Está precintado.")).replace("{dias}", str(cerrada - p.dia)), True)
        return None
    if not (p.blanqueo_activo() and p.negro() > 0):
        app.decir(" ".join(x for x in (l.nombre + ".", desc, hueco(puerta, nombre=c["nombre"])) if x), True)
        return None
    aj = I.AjusteCongregacion(c)
    fundador = c["fundador"] or tr("el fundador")

    def presentar():
        app.decir(hueco(random.choice(c["frases"]["presenta"]) if c["frases"]["presenta"] else "", nombre=c["nombre"], fundador=fundador), True)

    def blanquear(cant):
        n, texto = p.imp_blanquear(l, aj, cant, como=tr("Entregas como donativo a la {nombre}").format(nombre=c["nombre"]))
        if n <= 0:
            app.son("error")
            app.decir(texto, True)
            return
        p.son("cepillo_monedas", cat="interfaz", vol=0.7)
        p.j.stats["donativos_tapadera"] = p.j.stats.get("donativos_tapadera", 0) + 1
        frase = hueco(random.choice(c["frases"]["donativo"]), nombre=c["nombre"], fundador=fundador) + " " if c["frases"]["donativo"] else ""
        if random.random() * 100 < c["inspeccion_pct"]:
            app.son("inspeccion")
            p.imp_multa(c["multa"])
            p.imp_pillado(tr("Blanqueo de dinero con donativos a una falsa congregación"), 2, c["prestigio_pillado"])
            p.igl()["cerradas"][c["id"]] = p.dia + c["cierre_dias"]
            ins = hueco(random.choice(c["frases"]["inspeccion"]) if c["frases"]["inspeccion"] else "", nombre=c["nombre"], multa=c["multa"], dias=c["cierre_dias"])
            app.cerrar(mc)
            app.decir(frase + texto + " " + ins, True)
            return
        app.decir(frase + texto, True)
        mc.refrescar(False)

    def ops():
        tope = min(p.imp_blanqueo_tope(l, aj), int(p.negro()), p.j.dinero)
        lista = [Opcion(tr("Hablar con {fundador}").format(fundador=fundador), presentar, ayuda=tr("Quién lleva esto y cómo funcionan los «donativos»."))]
        if tope > 0:
            for n in sorted({x for x in (500, 1000, 2000, tope) if 0 < x <= tope}):
                lista.append(Opcion(tr("Hacer un «donativo» de {n} euros sin justificar").format(n=n), lambda n=n: blanquear(n), callado=True,
                                    ayuda=tr("Te dan un recibo de donación y sale limpio, menos su comisión del {pct} por ciento. Tiene su riesgo: Hacienda puede hacer preguntas, y una inspección de la congregación te costaría una multa y antecedentes.").format(pct=aj.entero("blanqueo_comision"))))
        else:
            lista.append(Opcion(tr("Hoy ya no admiten más donativos, o no llevas dinero negro encima"), ayuda=tr("Cada día admiten hasta un tope. Vuelve mañana.")))
        return lista
    mc = Menu(app, lambda: tr("{nombre}. Llevas {dinero} euros, {negro} sin justificar").format(nombre=c["nombre"], dinero=p.j.dinero, negro=int(min(p.negro(), p.j.dinero))),
              ops, intro=" ".join(x for x in (desc, hueco(puerta, nombre=c["nombre"])) if x) or None)
    app.abrir(mc)
    return mc
