"""Los menús del trabajo de periodista (periodismo.py): la mesa en la redacción, lo que se hace en el sitio del tema y el
móvil. Todo con teclado y lector de pantalla: cada opción dice lo que hace y F1 lo explica."""
from . import periodismo as PR
from .i18n import tr
from .formato import euros
from .menus import Menu, Opcion


def _decir(p, t, m=None):
    if t:
        p.app.decir(t, True)
    if m is not None and m in p.app.pila:
        m.refrescar(False)


def opciones_lugar(p, l):
    """En una redacción, tu mesa; en el sitio del tema, lo que se hace allí."""
    s = p.sis.periodismo
    if l is None or getattr(p, "en_servidor", False) or PR.grado(p) == "no":
        return []
    out = []
    if s.es_redaccion(l):
        if s.st.contratado:
            out.append(Opcion(tr("Tu mesa en la redacción: temas y crónicas"), lambda: menu_mesa(p, l),
                              ayuda=tr("Pides un tema de los que hay hoy, escribes la crónica del que llevas y ves cómo te va de periodista.")))
        else:
            out.append(Opcion(tr("Pedir trabajo de periodista"), lambda: _decir(p, s.contratar()),
                              ayuda=lambda: tr("Con el {grado} te dan una mesa en la redacción. Sin él, puedes hacer jornadas de becario en los oficios "
                                               "que se juegan.").format(grado=s.nombre_grado())))
    a = s.st.actual
    if a and a["tema"].get("lugar") == getattr(l, "id", None) and s.st.contratado:
        out.append(Opcion(tr("Entrevistas para tu crónica"), lambda: menu_sitio(p),
                          ayuda=tr("Aquí está tu tema: fíjate en el sitio y entrevista a la gente.")))
    return out


def opciones_movil(p, Opcion_=Opcion):
    s = p.sis.periodismo
    if getattr(p, "en_servidor", False):
        if PR.grado(p) == "no":
            return []
        return [Opcion_(tr("Tu trabajo de periodista: no se juega en este servidor"), lambda: _decir(p, PR.frase("frases_fuera_servidor")),
                        ayuda=PR.frase("frases_fuera_servidor"))]
    if not s.activo() or not s.st.contratado:
        return []
    return [Opcion_(tr("Tu trabajo de periodista"), lambda: menu_movil(p),
                    ayuda=tr("El tema que llevas, las entrevistas en el sitio, las crónicas para la radio y la red, y cómo te va."))]


# ====================================================================== la mesa de la redacción
def menu_mesa(p, l):
    s = p.sis.periodismo
    p.son("pr_redaccion", cat="interfaz", vol=0.6)

    def ops():
        out = [Opcion(lambda: s.resumen(), ayuda=tr("Tu categoría, tus crónicas y lo que llevas ganado."))]
        a = s.st.actual
        if a:
            out.append(Opcion(tr("Tu tema: {t}").format(t=a["tema"]["titulo"]), ayuda=tr("Lo que llevas entre manos. Intro lo vuelve a leer.")))
            out.append(Opcion(tr("Escribir la crónica"), lambda: menu_escribir(p, l), callado=True,
                              ayuda=tr("Eliges el medio y el enfoque. La calidad sale de lo que has averiguado.")))
            out.append(Opcion(tr("Dejar este tema"), lambda: _decir(p, s.dejar(), m), ayuda=tr("Lo dejas y puedes pedir otro.")))
        else:
            out.append(Opcion(tr("Pedir un tema"), lambda: menu_temas(p), callado=True, ayuda=tr("Los temas de hoy, de lo que ha pasado de verdad en la ciudad.")))
        out.append(Opcion(tr("Volver"), lambda: p.app.cerrar(m)))
        return out
    m = Menu(p.app, tr("Tu mesa en la redacción"), ops, intro=PR.frase("frases_entrar"))
    p.app.abrir(m)
    return m


def menu_temas(p):
    s = p.sis.periodismo
    temas = s.temas()
    if not temas:
        return _decir(p, PR.frase("frases_sin_temas"))
    clases = {"sucesos": tr("Sucesos"), "politica": tr("Política"), "deportes": tr("Deportes"), "sociedad": tr("Sociedad"),
              "catastrofe": tr("Catástrofe"), "investigacion": tr("Investigación")}

    def tomar(t):
        def f():
            p.app.cerrar(m)
            _decir(p, s.elegir(t))
        return f
    ops = [Opcion(tr("{clase}: {t} En {donde}").format(clase=clases.get(t["clase"], t["clase"]), t=t["titulo"], donde=t["donde"]), tomar(t), callado=True,
                  ayuda=tr("Investigación delicada: puede traer presiones.") if t.get("turbio") else tr("Te lo quedas y el GPS te lleva al sitio."))
           for t in temas]
    ops.append(Opcion(tr("Volver"), lambda: p.app.cerrar(m)))
    m = Menu(p.app, tr("Los temas de hoy"), ops, intro=PR.frase("frases_temas"))
    p.app.abrir(m)
    return m


# ====================================================================== en el sitio
def menu_sitio(p):
    s = p.sis.periodismo

    def ops():
        a = s.st.actual
        if not a:
            return [Opcion(tr("Volver"), lambda: p.app.cerrar(m))]
        if a.get("presion") == "llamada":
            return opciones_presion(p, m)
        out = [Opcion(lambda: tr("Llevas datos para {n} de calidad").format(n=min(100, int(a["datos"] * PR.AJ("calidad_por_dato")))),
                      ayuda=tr("Lo que has averiguado. Con más datos, mejor crónica y menos demandas."))]
        if not s.en_sitio():
            out.append(Opcion(PR.frase("frases_lejos", donde=a["tema"]["donde"]), lambda: p.fijar_gps(a["tema"]["x"], a["tema"]["y"], a["tema"]["donde"]),
                              ayuda=tr("Intro vuelve a marcarlo en el GPS.")))
        else:
            if not a["obs"]:
                out.append(Opcion(tr("Fijarte en el sitio"), lambda: _decir(p, s.observar(), m), ayuda=tr("Unos minutos mirando y apuntando. Siempre suma algo.")))
            for f, quien in s.fuentes():
                if f["id"] in a["hechas"]:
                    continue
                out.append(Opcion(tr("Entrevistar a {quien}").format(quien=quien), lambda f=f, quien=quien: menu_manera(p, f, quien, m), callado=True,
                                  ayuda=str(f.get("desc") or tr("Eliges cómo le preguntas."))))
        out.append(Opcion(tr("Volver"), lambda: p.app.cerrar(m)))
        return out
    m = Menu(p.app, tr("Tu tema: {t}").format(t=s.st.actual["tema"]["titulo"]) if s.st.actual else tr("Tu tema"), ops)
    p.app.abrir(m)
    return m


def menu_manera(p, f, quien, padre):
    s = p.sis.periodismo

    def hacer(manera):
        def accion():
            p.app.cerrar(mm)
            _decir(p, s.entrevistar(f, quien, manera), padre)
        return accion
    ops = [Opcion(tr("Con tacto"), hacer("tacto"), callado=True, ayuda=tr("Con calma y respeto: se cierra poca gente, pero sacas algo menos.")),
           Opcion(tr("Directo, sin rodeos"), hacer("directo"), callado=True, ayuda=tr("Sacas más, pero hay quien se cierra en banda.")),
           Opcion(tr("Prometiéndole el anonimato"), hacer("anonimato"), callado=True,
                  ayuda=tr("Casi todo el mundo habla, y una fuente anónima protege tu crónica de las demandas.")),
           Opcion(tr("Volver"), lambda: p.app.cerrar(mm))]
    mm = Menu(p.app, tr("¿Cómo le preguntas a {quien}?").format(quien=quien), ops)
    p.app.abrir(mm)
    return mm


def opciones_presion(p, m):
    s = p.sis.periodismo

    def resp(que):
        return lambda: _decir(p, s.responder_presion(que), m)
    return [Opcion(s.presion_txt(), ayuda=tr("Te presionan por lo que investigas. Decide qué haces.")),
            Opcion(tr("Colgar y seguir con el tema"), resp("seguir"), ayuda=tr("Sigues adelante. Si publicas una denuncia, puede haber represalias.")),
            Opcion(tr("Aceptar el sobre: {e}").format(e=euros(PR.AJ.entero("sobre_euros"))), resp("sobre"),
                   ayuda=tr("Cobras en negro y el tema se queda en un cajón. Tu prestigio lo nota.")),
            Opcion(tr("Dejar el tema"), resp("dejar"), ayuda=tr("No merece la pena. Lo dejas sin cobrar nada."))]


# ====================================================================== escribir
def menu_escribir(p, l=None):
    s = p.sis.periodismo
    mot = s.puede_escribir()
    if mot:
        if s.st.actual and s.st.actual.get("presion") == "llamada":
            return menu_sitio(p)
        return _decir(p, mot)
    medios = s.medios_aqui(l)
    if not medios:
        return _decir(p, tr("Desde aquí no puedes entregar la crónica a nadie: ve a la redacción."))

    def con_medio(medio):
        def f():
            p.app.cerrar(mm)
            menu_enfoque(p, medio)
        return f
    ops = [Opcion(tr("{n}: {d}").format(n=x.get("nombre", x["id"]), d=x.get("desc", "")), con_medio(x), callado=True,
                  ayuda=tr("Paga de base: {e}.").format(e=euros(int(PR.num(x.get("paga"), 100))))) for x in medios]
    ops.append(Opcion(tr("Volver"), lambda: p.app.cerrar(mm)))
    mm = Menu(p.app, tr("¿Para qué medio escribes?"), ops)
    p.app.abrir(mm)
    return mm


def menu_enfoque(p, medio):
    s = p.sis.periodismo

    def con(enf):
        def f():
            p.app.cerrar(me)
            _decir(p, s.escribir(medio, enf))
            for x in list(p.app.pila):
                if isinstance(x, Menu) and x is not p:
                    x.refrescar(False)
        return f
    ops = [Opcion(str(e.get("nombre") or e["id"]), con(e), callado=True, ayuda=str(e.get("desc") or "")) for e in s.enfoques()]
    ops.append(Opcion(tr("Volver"), lambda: p.app.cerrar(me)))
    me = Menu(p.app, tr("¿Con qué enfoque la escribes?"), ops)
    p.app.abrir(me)
    return me


# ====================================================================== el móvil
def menu_movil(p):
    s = p.sis.periodismo

    def ops():
        out = [Opcion(lambda: s.resumen(), ayuda=tr("Tu categoría, tus crónicas y lo que llevas ganado."))]
        a = s.st.actual
        if a:
            out.append(Opcion(tr("Tu tema: {t} En {donde}").format(t=a["tema"]["titulo"], donde=a["tema"]["donde"]), lambda: menu_sitio(p), callado=True,
                              ayuda=tr("Intro abre lo que se hace en el sitio: fijarte y entrevistar. Si te están presionando, ahí lo decides.")))
            out.append(Opcion(tr("Escribir la crónica para la radio o la red"), lambda: menu_escribir(p), callado=True,
                              ayuda=tr("Radio Puerto y El Muelle te compran la crónica a distancia. Para El Faro, ve a la redacción.")))
            out.append(Opcion(tr("Dejar este tema"), lambda: _decir(p, s.dejar(), m), ayuda=tr("Lo dejas y puedes elegir otro.")))
        else:
            out.append(Opcion(tr("Los temas de hoy"), lambda: menu_temas(p), callado=True, ayuda=tr("Lo que ha pasado en la ciudad y se puede contar.")))
        u = s.st.ultima
        if isinstance(u, dict) and not u.get("compartida") and p.cfg["red_social_movil"]:
            out.append(Opcion(tr("Compartir tu última crónica en El Muelle"), lambda: _decir(p, s.compartir(), m),
                              ayuda=tr("La publicas en la red social: ganas seguidores.")))
        out.append(Opcion(tr("Volver"), lambda: p.app.cerrar(m)))
        return out
    m = Menu(p.app, tr("Tu trabajo de periodista"), ops)
    p.app.abrir(m)
    return m
