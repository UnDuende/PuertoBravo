"""Las pantallas de los hijos (1.8.3, familia.py): lo que se añade a la ficha de tu pareja, a Vida social, a tu casa, al
hospital y a los servicios sociales del Ayuntamiento, y las escenas que se viven por partes y con sonido, como la misa
(menus_iglesia.Ceremonia): la visita del embarazo, el tratamiento, el parto, la adopción y cada momento con tus hijos.
Intro adelanta, N repite, Tabulador dice el momento y Escape sale.
"""
from .i18n import tr
import random

from . import aspecto_gente
from . import embarazo_imprevisto as EI
from . import familia as F
from .familia import AJ, huecos
from .menus import EntradaTexto, Menu, Opcion


def _volver_al_juego(p):
    app = p.app
    while len(app.pila) > 1 and app.pila[-1] is not p:
        app.pila.pop()


def _gps(p, l):
    if l is not None:
        _volver_al_juego(p)
        p.gps_a_lugar(l)


def _cuidado_txt(h):
    c = F._n(h.get("cuidado"), 50)
    return huecos(tr("está muy bien cuidad{o}") if c >= 70 else tr("está bien") if c >= 40 else tr("te echa en falta") if c >= AJ("cuidado_bajo")
                  else tr("está descuidad{o}: necesita que le hagas caso"), h)


def _carino_txt(h):
    c = F._n(h.get("carino"), 50)
    return huecos(tr("te adora") if c >= 70 else tr("te quiere") if c >= 40 else tr("está distante contigo") if c >= 20 else tr("apenas te habla"), h)


def _custodia_txt(p, h):
    return huecos(_custodia_sin_huecos(p, h), h)               # las traducciones pueden llevar marcas {h:él|ella}


def _custodia_sin_huecos(p, h):
    if p.fam_es_adulto(h):
        return huecos(tr("vive por su cuenta"), h)
    if p.fam_retirado(h):
        return tr("está unos días fuera de casa, por los servicios sociales")
    s = p.fp_retenido("hijo", h.get("id"))
    if s:
        return tr("sigue en manos de {quien}").format(quien=s["quien"]["nombre"])
    pers = p.persona_social(h.get("pareja")) or {"nombre": tr("tu ex")}
    c = p.fam_custodia(h)
    if c == "comun":
        return tr("vive con vosotros")
    if c == "pareja":
        return tr("vive con {n}").format(n=pers["nombre"])
    if c == "tuya":
        return tr("vive contigo")
    return tr("custodia compartida: esta semana está contigo") if p.fam_contigo(h) else tr("custodia compartida: esta semana está con {n}").format(n=pers["nombre"])


def nombre_de(m, h):
    return huecos(m["nombre"], h)


# ====================================================================== Opciones
def opciones_tiempo(lista_p, D):
    """«El paso del tiempo en la familia», junto al ritmo de la familia (menus_opciones)."""
    return [lista_p("familia_tiempo", tr("El paso del tiempo en la familia"),
                    {"juntos": tr("todos al mismo ritmo"), "hijos_deprisa": tr("los hijos más deprisa que los adultos")},
                    tr("Tus hijos crecen en pocos días del juego: con el ritmo normal, de bebé a mayor de edad en unos veinte. Con todos al mismo ritmo, que es lo de serie, "
                       "mientras crece un hijo menor de edad, tú y tu pareja cumplís los mismos años que él: si tu hijo pasa diez años, vosotros también, y lo notas en tu edad, "
                       "en la de tu pareja y en la de tu familia. Cuando ya no hay hijos que crecer, volvéis a cumplir años al ritmo de la opción Envejecer. Con los hijos más deprisa "
                       "que los adultos, como antes, ellos crecen a su ritmo y vosotros seguís cumpliendo años despacio, al ritmo de Envejecer. Con Envejecer en no, los adultos "
                       "no cumplen años con ninguna de las dos. Al cambiarla, nadie cumple de golpe los años de antes: solo cambia lo que viene."),
                    depende=D("tener_hijos"))]


# ====================================================================== pedir un nombre
def entrada_nombre(p, sexo, al_aceptar, inicial=""):
    """La entrada de texto del nombre, sin abrir: se escribe, o Tabulador pasa por los nombres de ejemplo de los datos."""
    nombres = list(AJ.lista("nombres_nina" if sexo == "m" else "nombres_nino"))
    random.shuffle(nombres)

    def aceptar(texto):
        texto = " ".join(str(texto or "").split())[:30]
        al_aceptar(texto or (nombres[0] if nombres else tr("Sol")))
    return EntradaTexto(p.app, tr("Cómo se va a llamar tu hija") if sexo == "m" else tr("Cómo se va a llamar tu hijo"), aceptar, inicial=inicial, maximo=30,
                        propuestas=nombres, ayuda=tr("Escribe el nombre y pulsa Intro. Tabulador te propone nombres. Con Escape, se queda para luego."))


def pedir_nombre(p, sexo, al_aceptar, inicial=""):
    """El nombre lo eliges tú, fuera de una escena (en la ficha del hijo)."""
    ent = entrada_nombre(p, sexo, al_aceptar, inicial)
    p.app.abrir(ent)
    return ent


def _ceremonia(p, titulo, **kw):
    from .menus_iglesia import Ceremonia
    return Ceremonia(p, titulo, **kw)


def _nombrar_en(e, p, sexo, al_nombre):
    """Dentro de una escena: pide el nombre y sigue. Con Escape, sigue sin él (se pone luego)."""
    return lambda: e.pedir_texto(entrada_nombre(p, sexo, al_nombre), lambda: al_nombre(""))


# ====================================================================== en la ficha de tu pareja
def opciones_ficha(p, pers, refrescar):
    """Lo que se añade a la ficha de tu pareja o de tu ex: hablar de tener hijos, lo que habéis decidido y vuestros hijos."""
    if p.en_servidor:
        return []
    j = p.j
    pid = pers["id"]
    f = p.fam()
    hijos = p.fam_hijos(pid)
    ops = []
    if not F.activo(p):
        if hijos:
            ops.append(Opcion(tr("Vuestros hijos: {lista}. Tener hijos está desactivado en Opciones: vuestra familia está en pausa").format(
                lista=", ".join(h.get("nombre") or tr("el bebé") for h in hijos)),
                ayuda=tr("Con la opción Tener hijos, en Vida, reputación y consecuencias, vuelven a crecer y a necesitarte.")))
        return ops
    if hijos or (f.get("embarazo") or {}).get("pareja") == pid or (f.get("adopcion") or {}).get("pareja") == pid:
        ops.append(Opcion(lambda: tr("Vuestra familia: {txt}").format(txt=_familia_con(p, pid)), lambda: menu_familia(p),
                          ayuda=tr("Intro abre Tu familia: el embarazo o la adopción, y cada hijo con lo que necesita y lo que podéis hacer juntos.")))
    if j.pareja != pid:
        return ops
    plan = f.get("plan") or {}
    if plan.get("pareja") == pid:
        ops.append(Opcion(lambda: _plan_txt(p, pers) + tr(". Intro para dejarlo para más adelante"), lambda: _confirmar_dejarlo(p, refrescar),
                          ayuda=tr("Lo que habéis decidido juntos. Si lo dejáis, se puede volver a hablar cuando queráis.")))
    elif (f.get("adopcion") or {}).get("pareja") == pid and p.fam_adopcion_retirable():
        ops.append(_opcion_retirar(p, refrescar))
    elif not f.get("embarazo") and not f.get("adopcion") and len(p.fam_hijos()) < AJ.entero("max_hijos"):
        texto = tr("Hablar de tener un hijo") if not hijos else tr("Hablar de tener otro hijo")
        if f.get("propuesta") == pid:
            texto += tr(": te lo ha pedido")
        ops.append(Opcion(texto, lambda: _hablar(p, pers, refrescar),
                          ayuda=tr("Se decide entre los dos. Hace falta vivir juntos y que la relación vaya bien; cada persona tiene su opinión, y hay quien no quiere hijos. "
                                   "Si dice que sí, elegís cómo: un embarazo, un tratamiento en el hospital o la adopción, que es para cualquier pareja.")))
    return ops


def _familia_con(p, pid):
    f = p.fam()
    partes = [tr("{n}, {edad}").format(n=h.get("nombre") or tr("el bebé"), edad=p.fam_edad_txt(h)) for h in p.fam_hijos(pid)]
    if (f.get("embarazo") or {}).get("pareja") == pid:
        partes.append(p.fam_embarazo_txt())
    if (f.get("adopcion") or {}).get("pareja") == pid:
        partes.append(_adopcion_txt(p))
    return "; ".join(partes)


def _plan_txt(p, pers):
    plan = p.fam().get("plan") or {}
    if plan.get("via") == "natural":
        return tr("Estáis buscando un bebé")
    if plan.get("via") == "tratamiento":
        return tr("Queréis un tratamiento de fertilidad en el hospital: lo gestarás tú") if plan.get("quien") == "tu" else tr("Queréis un tratamiento de fertilidad en el hospital: lo gestará {n}").format(n=pers["nombre"])
    return tr("Habéis decidido adoptar: la solicitud se entrega en los servicios sociales, en {l}").format(l=(p.fam_servicios() or p).nombre if p.fam_servicios() else tr("el Ayuntamiento"))


def _confirmar_dejarlo(p, refrescar, adopcion=False):
    app = p.app

    def si():
        app.cerrar(m)
        app.decir(p.fam_dejarlo(), True)
        refrescar()
    if adopcion:
        m = Menu(app, tr("¿Retiráis la solicitud de adopción?"), [
            Opcion(tr("No, seguir adelante"), lambda: app.cerrar(m), ayuda=tr("La adopción sigue su curso.")),
            Opcion(tr("Sí, retirarla"), si, ayuda=tr("Se acaba la adopción en marcha. Lo que pagasteis por la solicitud no se devuelve; se puede volver a hablar cuando queráis."))])
    else:
        m = Menu(app, tr("¿Lo dejáis para más adelante?"), [Opcion(tr("No, seguir con ello"), lambda: app.cerrar(m)),
                                                           Opcion(tr("Sí, dejarlo"), si, ayuda=tr("Se cancela lo decidido. La solicitud de adopción, si la había, no se devuelve."))])
    app.abrir(m)


def _opcion_retirar(p, refrescar):
    return Opcion(tr("Retirar la solicitud de adopción"), lambda: _confirmar_dejarlo(p, refrescar, adopcion=True),
                  ayuda=tr("Mientras están los papeles, la visita o la espera, podéis echaros atrás. Pide confirmación."))


def _hablar(p, pers, refrescar):
    app = p.app
    ok, texto = p.fam_hablar(pers)
    if not ok:
        app.decir(texto, True)
        return
    app.decir(texto, True)
    nombres = {("natural", "pareja"): tr("Buscar un bebé: lo gesta {n}"), ("natural", "tu"): tr("Buscar un bebé: lo gestas tú"),
               ("tratamiento", "tu"): tr("Un tratamiento de fertilidad: lo gestas tú"), ("tratamiento", "pareja"): tr("Un tratamiento de fertilidad: lo gesta {n}"),
               ("adopcion", ""): tr("Adoptar")}
    ayudas = {"natural": (tr("Cuando paséis la noche juntos, elegís si lo intentáis; si sale, la noticia llega a medianoche. Luego, las visitas al hospital y el parto.")
                          if p.fam_por_noches() else tr("Cada noche hay una posibilidad; un día llega la noticia. Luego, las visitas al hospital y el parto.")),
              "tratamiento": tr("En el hospital, pagando el tratamiento; no siempre sale a la primera. Luego, como cualquier embarazo."),
              "adopcion": tr("La vía de cualquier pareja: la solicitud y el papeleo en los servicios sociales, la visita a casa de la trabajadora social, la espera y conocer al niño o a la niña.")}

    def elegir(via, quien):
        def f():
            app.cerrar(m)
            app.decir(p.fam_empezar(pers, via, quien), True)
            app.son("pareja", cat="interfaz", vol=0.5)
            refrescar()
        return f
    ops = [Opcion(nombres[v].format(n=pers["nombre"]), elegir(*v), ayuda=ayudas[v[0]]) for v in p.fam_vias(pers)]
    ops.append(Opcion(tr("Pensarlo un poco más"), lambda: app.cerrar(m), ayuda=tr("Lo dejáis aquí. Se puede volver a hablar cuando queráis.")))
    m = Menu(app, tr("¿Cómo queréis tener vuestro hijo?"), ops)
    app.abrir(m)


# ====================================================================== buscar un hijo en la noche (mensaje 802 del foro)
def antes_de_la_noche(p, pid, pers, seguir):
    """Con el contenido para adultos y la opción, antes de la noche con tu pareja: intentar tener un hijo o con protección.
    Si no hay nada que preguntar, la noche empieza sin más. Escape vuelve al menú de la noche."""
    caso = p.fam_noche_caso(pers)
    if caso is None:
        seguir()
        return
    app = p.app
    n = pers["nombre"]
    quedan = p.j.intimos.get("preservativos", 0)

    def empezar(eleccion):
        app.cerrar(m)
        p._noche_hijo = (pid, eleccion)
        seguir()

    def intentar():
        app.son("pareja", cat="interfaz", vol=0.5)
        empezar("intentar")

    def proponer():
        ok, texto = p.fam_hablar(pers)
        if not ok:                                           # un no se respeta: la noche sigue, sin buscarlo
            app.son("error")
            app.decir(texto + " " + tr("Esta noche no buscáis un hijo; elige cómo seguir."), True)
            return
        p.fam_empezar(pers, "natural", p.fam_quien_natural(pers))
        app.decir(texto + " " + tr("Decidís buscar un bebé, y esta noche lo intentáis."), True)
        app.son("pareja", cat="interfaz", vol=0.5)
        empezar("intentar")
    if caso == "plan":
        ops = [Opcion(tr("Intentar tener un hijo"), intentar,
                      ayuda=tr("Esta noche lo intentáis, sin protección. No siempre sale a la primera: si sale, la noticia llega a medianoche."))]
    else:
        ops = [Opcion(tr("Proponerle intentar tener un hijo"), proponer,
                      ayuda=tr("Aún no lo habíais hablado. {n} tiene su opinión según su carácter y cómo os va: si dice que sí, decidís buscar un bebé y esta noche lo "
                               "intentáis; si dice que no, se respeta y la noche sigue sin buscarlo.").format(n=n))]
    riesgo = EI.activo(p)                                    # con la opción, sin protección puede llegar sin buscarlo (embarazo_imprevisto.py)
    if quedan:
        ops.append(Opcion(tr("Con protección"), lambda: empezar("proteccion"),
                          ayuda=(tr("Usáis un preservativo: esta noche no buscáis un hijo. Llevas {n}.").format(n=quedan)
                                 + (" " + tr("Casi nunca falla: un {pct} por ciento de las veces.").format(pct=_pct(EI.probabilidad(p, "proteccion"))) if riesgo else ""))))
    if riesgo:
        def sin_proteccion():
            if p.fam_disposicion(pers) == "no":              # quien no quiere hijos no se arriesga: se respeta
                app.son("error")
                app.decir(tr("{n} prefiere no arriesgarse: no quiere tener hijos. Elige otra cosa.").format(n=n), True)
                return
            empezar("sin")
        ops.append(Opcion(tr("Sin protección"), sin_proteccion,
                          ayuda=tr("Esta noche no buscáis un hijo, pero sin protección puede llegar igual: un {pct} por ciento de las veces, y la noticia llegaría a medianoche. "
                                   "Si {n} no quiere tener hijos, prefiere no arriesgarse. Cuánto, en Opciones, en Embarazo sin buscarlo.").format(pct=_pct(EI.probabilidad(p, "sin")), n=n)))
    elif not quedan:
        ops.append(Opcion(tr("Esta noche no buscar un hijo"), lambda: empezar("sin"),
                          ayuda=tr("No llevas preservativos: os cuidáis de otra manera y esta noche no buscáis un hijo. Los preservativos se compran en la tienda discreta del club.")))
    m = Menu(app, tr("Antes de empezar, {n} y tú habláis de si buscáis un hijo.").format(n=n), ops)
    app.abrir(m)


def _pct(x):
    """Un porcentaje dicho sin decimales de más: 15, 1 o 0,5."""
    return str(int(x)) if float(x).is_integer() else (f"{x:.1f}").rstrip("0").replace(".", ",")


def opciones_imprevisto(lista_p, D):
    """La opción del embarazo sin buscarlo, junto a la de buscar un hijo en la noche (menus_opciones.py)."""
    return [lista_p("embarazo_imprevisto", tr("Embarazo sin buscarlo"),
                    {"normal": tr("normal"), "poco": tr("poco probable"), "mucho": tr("muy probable"), "no": tr("no, solo si lo buscáis")},
                    tr("Con el contenido para adultos, tener hijos y Buscar un hijo en la noche puesto en «se decide en cada noche». Antes de pasar la noche con tu pareja, además "
                       "de buscar un hijo o usar protección, se puede elegir sin protección: no lo buscáis, pero puede llegar un embarazo, y la noticia llega a "
                       "medianoche; desde ahí, todo como un embarazo buscado. Con protección, casi nunca. Vale igual si eres protagonista hombre o mujer: queda "
                       "embarazada quien puede, tú o tu pareja. Con una pareja del mismo sexo no hay embarazo así: para tener hijos, la adopción o, entre dos mujeres, "
                       "el tratamiento en el hospital. Si tu pareja no quiere tener hijos, prefiere no arriesgarse. Con normal, que es lo de serie, un {sin} por ciento "
                       "sin protección y un {con} con ella; con poco probable, la mitad; con muy probable, el doble; con no, solo hay embarazo si lo buscáis, "
                       "como antes. Los porcentajes están en los datos. En un servidor en línea no hay hijos.").format(sin=_pct(AJ("imprevisto_sin_prob")), con=_pct(AJ("imprevisto_con_prob"))),
                    depende=D("adultos", "tener_hijos", "hijos_noches",
                              cuando=lambda c: c["adultos"] and c["tener_hijos"] and c["hijos_noches"] == "noches"))]


# ====================================================================== tu familia (desde el móvil, tu casa o la ficha)
def opcion_social(p):
    """La línea de Tu familia en Vida social."""
    if p.en_servidor or (not F.activo(p) and not p.fam_hijos()):
        return []
    return [Opcion(lambda: tr("Tu familia: {txt}").format(txt=p.fam_resumen_txt()), lambda: menu_familia(p),
                   ayuda=tr("Tus hijos, cómo están y lo que podéis hacer; el embarazo o la adopción, si estáis esperando uno. Para cuidarlos, en vuestra casa."))]


def _adopcion_txt(p):
    a = p.fam().get("adopcion") or {}
    fase = a.get("fase")
    if fase == "papeles":
        return tr("la adopción: papeles entregados; la trabajadora social irá a casa en unos días")
    if fase == "visita":
        return tr("la adopción: la trabajadora social os espera en casa")
    if fase == "espera":
        return tr("la adopción: esperando la llamada, en unos {d} días").format(d=max(0, int(F._n(a.get("listo"), p.dia)) - p.dia))
    if fase == "lista":
        return tr("la adopción: os esperan en los servicios sociales para conocer a vuestro hijo")
    return ""


def menu_familia(p, l=None):
    app = p.app

    def ops():
        lista = []
        if p.en_servidor:
            return [Opcion(tr("En un servidor en línea no hay hijos: tu familia te espera en tu partida sin conexión"),
                           ayuda=tr("Tus hijos son de tu partida sin conexión: siguen ahí, como los dejaste, cuando vuelvas a ella."))]
        f = p.fam()
        if not F.activo(p):
            lista.append(Opcion(tr("Tener hijos está desactivado en Opciones: tu familia está en pausa"),
                                ayuda=tr("Se activa en Opciones, Vida, reputación y consecuencias. Mientras tanto, no crecen ni necesitan nada.")))
        if f.get("embarazo"):
            hosp = p.fam_hospital_cercano()
            lista.append(Opcion(lambda: p.fam_embarazo_txt() + ("" if not p.fam_visita_toca() else tr(". Toca la visita al hospital")),
                                lambda: _gps(p, hosp), ayuda=tr("Intro marca el hospital en el GPS. Allí, las visitas del embarazo y, cuando llegue el momento, el parto.")))
        if f.get("adopcion"):
            s = p.fam_servicios()
            lista.append(Opcion(lambda: _adopcion_txt(p).capitalize(), lambda: _gps(p, s if (f.get("adopcion") or {}).get("fase") == "lista" else p.fam_casa_adopcion() or s),
                                ayuda=tr("Intro marca en el GPS adonde tienes que ir ahora.")))
            if p.fam_adopcion_retirable() and (f.get("adopcion") or {}).get("pareja") == p.j.pareja:
                lista.append(_opcion_retirar(p, lambda: m.refrescar(False)))
        for h in p.fam_hijos():
            lista.append(Opcion(lambda h=h: tr("{n}, {edad}: {estado}").format(n=h.get("nombre") or tr("tu bebé, aún sin nombre"), edad=p.fam_edad_txt(h),
                                                                              estado=_custodia_txt(p, h) if p.fam_es_adulto(h) else _cuidado_txt(h) + "; " + _carino_txt(h) + "; " + _custodia_txt(p, h)),
                                lambda h=h: menu_hijo(p, h, l), ayuda=tr("Intro abre lo que podéis hacer juntos.")))
        if not lista:
            lista.append(Opcion(tr("Aún no tenéis hijos. Se habla en la ficha de tu pareja, en Vida social"),
                                ayuda=tr("Hace falta vivir juntos y que los dos queráis.")))
        if F.activo(p):
            lista += __import__("juego.familia_vida", fromlist=["x"]).opciones_familia(p, l, lambda: m.refrescar(False))     # salir en familia (issue 96)
        lista += p.sis.vida_en_casa.opciones_familia(lambda: m.refrescar(False))      # lo de casa, los hermanos y el embarazo (vida_en_casa.py)
        lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
        return lista
    m = Menu(app, tr("Tu familia"), ops)
    app.abrir(m)


def menu_hijo(p, h, l=None):
    app = p.app
    en_casa = l is not None and p.fam_en_casa(h, l)
    en_hospital = l is not None and l.tipo == "hospital"

    def ops():
        lista = [Opcion(lambda: tr("{n}, {edad}. {cuidado}; {carino}; {custodia}.").format(n=h.get("nombre") or tr("Tu bebé"), edad=p.fam_edad_txt(h), cuidado=_cuidado_txt(h).capitalize(),
                                                                                         carino=_carino_txt(h), custodia=_custodia_txt(p, h)),
                        ayuda=tr("Cómo está y con quién vive. Cuidarle, jugar y estar a su lado le hacen bien; si pasas de largo, lo nota, y tu pareja también."))]
        if aspecto_gente.activo(p):                              # cómo es a su edad (issue 213)
            lista.append(Opcion(lambda: tr("Cómo es: ") + aspecto_gente.texto_hijo(p, h), ayuda=aspecto_gente.AYUDA))
        if not F.activo(p):
            return lista + [Opcion(tr("Volver"), lambda: app.cerrar(mh))]
        if p.fp_retenido("hijo", h.get("id")):                   # secuestrado: solo lo que queda de plazo y cómo traerle
            return lista + [Opcion(lambda: p.fp_retenido_txt(), ayuda=tr("Mientras no vuelva, ni está en casa ni coge el móvil.")),
                            Opcion(tr("Volver"), lambda: app.cerrar(mh))]
        if not h.get("nombre"):
            lista.append(Opcion(tr("Ponerle nombre"), lambda: pedir_nombre(p, h.get("genero"), lambda n: (h.update(nombre=n), app.decir(huecos(tr("Se llamará {n}."), h), True), mh.refrescar(False))),
                                ayuda=tr("Lo eliges tú. Tabulador propone nombres.")))
        for m, motivo in p.fam_momentos(h, en_casa=en_casa, en_hospital=en_hospital):
            lista.append(Opcion(nombre_de(m, h) + (": " + motivo if motivo else "") + (tr(", {e} euros").format(e=m["coste"]) if m["coste"] and not motivo else ""),
                                (lambda m=m, motivo=motivo: app.decir(motivo.capitalize(), True) if motivo else momento(p, h, m, al_acabar=lambda: mh.refrescar(False))),
                                callado=not motivo, ayuda=huecos(m["ayuda"], h) or None))
        if not p.fam_es_adulto(h) and not p.fam_contigo(h):
            lista.append(Opcion(lambda: tr("Pasar la tarde con {n}").format(n=h.get("nombre") or tr("el bebé")) + (tr(": ya habéis estado juntos hoy") if (h.get("hoy") or {}).get("visita") == p.dia else ""),
                                lambda: visita(p, h, al_acabar=lambda: mh.refrescar(False)),
                                ayuda=tr("Cuando no vive contigo: quedáis, un paseo y una merienda. Una vez al día; pasan unas horas.")))
        elif not p.fam_es_adulto(h) and not en_casa and p.fam_casa(h) is None:
            lista.append(Opcion(huecos(tr("No tienes casa donde vivir con {n}: mientras no tengas una, no puedes cuidarl{lo} en casa, pero tampoco se descuida"), h),
                                ayuda=tr("Consigue una casa, o vete a vivir con tu pareja: allí salen los momentos de cada día. Hasta entonces, su cuidado no baja.")))
        elif not p.fam_es_adulto(h) and not en_casa:
            casa = p.fam_casa(h)
            lista.append(Opcion(tr("Para cuidarle y estar con {n}, ve a casa: Intro la marca en el GPS").format(n=h.get("nombre") or tr("el bebé")), lambda: _gps(p, casa),
                                ayuda=tr("En casa salen los momentos de cada día: comer, jugar, el baño, un cuento, el colegio. Recogerle del colegio se hace desde aquí, estés donde estés, "
                                         "y el médico, en el hospital.")))
        lista += p.sis.ninera.opciones_hijo(h, en_casa, lambda: mh.refrescar(False))          # la niñera y la guardería (issue 114)
        lista += p.sis.instituto.opciones_hijo(h, en_casa, lambda: mh.refrescar(False))       # el instituto y el permiso para salir (issue 224)
        lista += p.sis.ropa_hijos.opciones_hijo(h, en_casa, lambda: mh.refrescar(False))      # vestirle con lo suyo (issue 114)
        lista += p.sis.padrinos.opciones_hijo(h, lambda: mh.refrescar(False))                  # sus padrinos y su bautizo o su fiesta de bienvenida (padrinos.py)
        lista += __import__("juego.familia_vida", fromlist=["x"]).opciones_hijo(p, h, l, lambda: mh.refrescar(False))     # salir juntos y su vida de adulto (issue 96)
        lista.append(Opcion(tr("Volver"), lambda: app.cerrar(mh)))
        return lista
    mh = Menu(app, h.get("nombre") or tr("Tu bebé"), ops)
    app.abrir(mh)


# ====================================================================== los momentos
def _puede_pagar(p, euros):
    """¿Llevas encima lo que cuesta? Se comprueba al empezar y se cobra al final de la escena; si no llega, pagar lo dice."""
    if not euros or p.j.dinero >= euros:
        return True
    p.pagar_sin_fiar(euros)
    return False


def momento(p, h, m, al_acabar=None):
    """Un momento con tu hijo, por partes: lo que pasa, el rato que dura y cómo acaba."""
    app = p.app
    if not _puede_pagar(p, m["coste"]):
        return
    if m["especial"] == "hablar":
        return hablar_hijo(p, h, m, al_acabar)
    estado = {"opcion": "", "hecho": False}
    e = _ceremonia(p, nombre_de(m, h), al_acabar=al_acabar, final=lambda: estado.get("final", ""))

    def empezar():
        if m["sonido"]:
            e.son(m["sonido"], vol=0.7)
        if m["frases"]:
            e.decir(huecos(random.choice(m["frases"]), h, opcion=estado["opcion"]))
    if m["opciones"]:
        def elegir():
            ops = [(o, "", (lambda o=o: estado.update(opcion=o))) for o in m["opciones"]]
            ops.append((tr("Lo que salga"), "", lambda: estado.update(opcion=random.choice(m["opciones"]))))
            e.elegir(huecos(tr("¿Qué eliges?"), h), ops)
        e.paso(0.3, tr("elegir"), elegir)
    e.paso(0.4, tr("empieza"), empezar)
    if m["especial"] == "colegio" and len(m["frases"]) > 1:
        e.paso(4.0, tr("el camino"), lambda: e.decir(huecos(m["frases"][-1], h)))

    def acabar():
        if m["coste"] and not p.pagar_sin_fiar(m["coste"]):     # se paga al final: con Escape antes, ni se paga ni cuenta
            return
        if m["especial"] in ("colegio", "recoger", "cumple"):
            e.son(m["sonido"] or "nino_risa", vol=0.7)
        estado["hecho"] = True
        if m["especial"] == "recoger":
            h.setdefault("hoy", {})["recoger"] = p.dia
        if m["especial"] == "colegio":
            h.setdefault("hoy", {})["colegio"] = p.dia
        t = p.fam_hacer(h, m, opcion=estado["opcion"])
        e.decir(t)
        if h.get("genero") and F.etapa("bebe") and p.fam_etapa(h)["id"] == "bebe" and m["especial"] not in ("medico",):
            e.son("bebe_balbuceo", vol=0.5)
    e.paso(4.0, tr("acaba"), acabar)
    app.abrir(e)


def hablar_hijo(p, h, m, al_acabar=None):
    """Una charla: lo que te cuenta según su edad y, a veces, la pregunta de a qué te dedicas."""
    app = p.app
    e = _ceremonia(p, nombre_de(m, h), al_acabar=al_acabar)
    lejos = not p.fam_contigo(h)
    if lejos:
        e.paso(0.3, tr("la llamada"), lambda: (e.son("movil", vol=0.5), e.decir(huecos(tr("Llamas a {n}."), h))))
    charla = p.fam_etapa(h).get("frases_charla") or [tr("Charláis un rato.")]
    e.paso(0.5 if not lejos else 2.0, tr("la charla"), lambda: e.decir(huecos(random.choice(charla), h)))
    if p.fam_pregunta_toca(h):
        def preguntar():
            def resp(como):
                return lambda: e.decir(p.fam_responder(h, como))
            e.elegir(huecos(tr("De pronto, {n} te pregunta: «¿A qué te dedicas tú de verdad? En el colegio dicen cosas.»"), h),
                     [(tr("Decirle la verdad"), tr("Le cuesta, pero no le has mentido. Si alguna vez se entera por otros, no te lo echará en cara."), resp("verdad")),
                      (tr("Contarle una mentira"), huecos(tr("Se queda tranquil{o} hoy; pero con lo que se dice en la calle, puede acabar sabiéndolo, y le dolerá más."), h), resp("mentira")),
                      (tr("Cambiar de tema"), huecos(tr("Ni sí ni no. No se queda convencid{o}."), h), resp("evasiva"))])
        e.paso(3.0, tr("la pregunta"), preguntar)
    def fin():
        if m["coste"] and not p.pagar_sin_fiar(m["coste"]):
            return
        e.decir(p.fam_hacer(h, m) or huecos(tr("Os despedís con un abrazo."), h))
    e.paso(3.0, tr("se acaba"), fin)
    app.abrir(e)


def visita(p, h, al_acabar=None):
    """Pasar la tarde con tu hijo cuando no vive contigo."""
    app = p.app
    if (h.get("hoy") or {}).get("visita") == p.dia:
        app.decir(tr("Hoy ya habéis estado juntos."), True)
        return
    e = _ceremonia(p, tr("Una tarde con {n}").format(n=h.get("nombre") or tr("el bebé")), al_acabar=al_acabar)
    etapa = p.fam_etapa(h)["id"]
    clave = "frases_visita_llegada_" + (etapa if AJ.l.get("frases_visita_llegada_" + etapa) else "nino")
    e.paso(0.4, tr("el encuentro"), lambda: (e.son("bebe_balbuceo" if etapa == "bebe" else "nino_risa", vol=0.6), e.decir(F.frase(clave, h))))

    def fin():
        h.setdefault("hoy", {})["visita"] = p.dia
        h["carino"] = min(100.0, F._n(h.get("carino"), 50) + AJ("visita_carino"))
        h["ultimo"] = p.dia
        p.pasar_horas(AJ("visita_minutos") / 60.0)
        e.decir(F.frase("frases_visita", h))
    e.paso(3.5, tr("la tarde"), fin)
    app.abrir(e)


# ====================================================================== en tu casa
def opciones_casa(p, l):
    """En el menú de tu casa: tu familia si viven aquí, y la visita de la trabajadora social de la adopción."""
    if p.en_servidor or not F.activo(p):
        return []
    ops = []
    s = p.fp_retenido("hijo")
    if s and p.fp_casa() is not None and p.fp_casa().id == l.id:      # tu hijo, secuestrado: la casa sin él
        ops.append(Opcion(lambda: p.fp_retenido_txt(), ayuda=tr("Mientras no vuelva, ni está en casa ni coge el móvil. Lo que puedes hacer está en el móvil, en La calle y la policía, Los tuyos en peligro.")))
    aqui = [h for h in p.fam_hijos() if p.fam_en_casa(h, l)]
    if aqui:
        bebe_mal = next((h for h in aqui if p.fam_etapa(h)["id"] == "bebe" and F._n(h.get("cuidado"), 50) < AJ("cuidado_bajo")), None)
        if bebe_mal is not None:
            p.son("bebe_llanto", cat="interfaz", vol=0.7)
            p.decir(huecos(tr("Se oye llorar a {n}."), bebe_mal))
        elif any(p.fam_etapa(h)["id"] == "bebe" for h in aqui):
            p.son("bebe_balbuceo", cat="interfaz", vol=0.5)
        ops.append(Opcion(lambda: tr("Tu familia en casa: {lista}").format(lista=", ".join(h.get("nombre") or tr("el bebé") for h in aqui)), lambda: menu_familia(p, l),
                          ayuda=tr("Cada hijo con lo que necesita hoy: comer, el baño, jugar, un cuento, el colegio o su cumpleaños.")))
    a = p.fam().get("adopcion") or {}
    if a.get("fase") == "visita" and p.fam_casa_adopcion(l) is not None:         # vuestra casa o, si no tenéis una en común, cualquiera tuya
        ops.append(Opcion(tr("Recibir a la trabajadora social de la adopción"), lambda: visita_social(p, l), callado=True,
                          ayuda=tr("Viene a conoceros y a ver la casa. Si en tu vida hay peligro, el informe no será bueno y la adopción se retrasa.")))
    return ops


def visita_social(p, l=None):
    app = p.app
    from . import sistemas
    casa = l if l is not None else p.fam_casa_adopcion()
    muebles = len(sistemas.muebles_de(p.j, casa)) if casa is not None else 0
    pers = p.conviviente() or {"nombre": tr("tu pareja")}
    res = {}
    e = _ceremonia(p, tr("La visita de la trabajadora social"), final=lambda: res.get("t", ""))
    e.paso(0.4, tr("la puerta"), lambda: (e.son("timbre", vol=0.6), e.decir(tr("Llaman al timbre: es la trabajadora social, con una carpeta bajo el brazo."))))
    e.paso(3.5, tr("la casa"), lambda: e.decir(tr("Recorre la casa despacio y apunta cosas.") + " " + (tr("Le gusta lo bien puesta que está.") if muebles >= 3 else tr("Pregunta dónde dormiría el niño."))))
    e.paso(3.5, tr("las preguntas"), lambda: e.elegir(tr("Se sienta con {n} y contigo: «¿Por qué queréis adoptar?»").format(n=pers["nombre"]),
                                                      [(tr("Porque tenemos mucho cariño que dar"), "", lambda: None),
                                                       (tr("Porque queremos formar una familia"), "", lambda: None),
                                                       (tr("Dejar que conteste {n}").format(n=pers["nombre"]), "", lambda: None)]))

    def fin():
        ok, t = p.fam_adopcion_visita()
        res["t"] = t
        e.decir(t)
    e.paso(3.0, tr("el informe"), fin)
    app.abrir(e)


# ====================================================================== en el hospital y en los servicios sociales
def opciones_lugar(p, l, menu):
    from .menus_mejoras import _insertar
    if not isinstance(menu, Menu) or menu is p or p.en_servidor or not F.activo(p):
        return
    extra = []
    if l.tipo == "hospital":
        extra = opciones_hospital(p, l)
    elif p.fam_es_servicios(l):
        extra = opciones_servicios(p, l)
    _insertar(menu, extra)


def tiene_menu(p, l):
    """Los servicios sociales (el Ayuntamiento) abren menú cuando tienes una adopción a medias."""
    return F.activo(p) and p.fam_es_servicios(l) and bool(opciones_servicios(p, l))


def menu_lugar(p, l):
    from .menus_juego import _menu_lugar
    _menu_lugar(p, l, [Opcion(l.desc or l.nombre, ayuda=tr("Cómo es este sitio. Intro lo vuelve a leer."))])


def opciones_hospital(p, l):
    f = p.fam()
    ops = []
    e = f.get("embarazo")
    if isinstance(e, dict) and e.get("rompe") is not None:
        ops.append(Opcion(tr("¡El parto! Entrar en la sala de partos"), lambda: parto(p), callado=True,
                          ayuda=tr("Ha llegado el momento. Se vive por partes: Intro adelanta, Escape sale.")))
    elif isinstance(e, dict) and p.fam_visita_toca():
        k = p.fam_visita_toca()
        ops.append(Opcion(tr("La visita del embarazo: la ecografía {k} de {v}").format(k=k, v=AJ.entero("visitas")), lambda: visita_embarazo(p, k), callado=True,
                          ayuda=tr("Una revisión con la ecografía: oiréis su corazón. En la segunda, si queréis, sabréis si es niño o niña.")))
    plan = f.get("plan") or {}
    if plan.get("via") == "tratamiento" and p.j.pareja == plan.get("pareja"):
        ops.append(Opcion(tr("Tratamiento de fertilidad: {e} euros").format(e=AJ.entero("tratamiento_coste")), lambda: tratamiento(p), callado=True,
                          ayuda=tr("Un intento al día. No siempre sale a la primera; si sale, empieza el embarazo.")))
    for h in p.fam_hijos():
        for m, motivo in p.fam_momentos(h, en_hospital=True):
            if m["especial"] == "medico":
                ops.append(Opcion(nombre_de(m, h) + ": " + (h.get("nombre") or tr("el bebé")) + (": " + motivo if motivo else ""),
                                  (lambda h=h, m=m, motivo=motivo: p.app.decir(motivo.capitalize(), True) if motivo else momento(p, h, m)), callado=not motivo,
                                  ayuda=huecos(m["ayuda"], h) or None))
    return ops


def opciones_servicios(p, l):
    f = p.fam()
    ops = []
    if (f.get("plan") or {}).get("via") == "adopcion" and p.j.pareja == f["plan"].get("pareja"):
        ops.append(Opcion(tr("Servicios sociales: entregar la solicitud de adopción, {e} euros").format(e=AJ.entero("adopcion_coste")), lambda: solicitud(p), callado=True,
                          ayuda=tr("El papeleo y unas preguntas. Eliges si queréis un bebé o un niño algo mayor.")))
    if (f.get("adopcion") or {}).get("fase") == "lista":
        ops.append(Opcion(tr("Servicios sociales: conocer a vuestro hijo"), lambda: conocer(p), callado=True,
                          ayuda=tr("Le conocéis y se viene a casa con vosotros. El nombre lo eliges tú.")))
    return ops


def visita_embarazo(p, k):
    app = p.app
    e = p.fam().get("embarazo") or {}
    pers = p.persona_social(e.get("pareja")) or {"nombre": tr("tu pareja")}
    c = _ceremonia(p, tr("La ecografía"))
    c.paso(0.4, tr("la consulta"), lambda: (c.son("puerta_entrar", vol=0.5), c.decir(tr("Una consulta en penumbra. La ginecóloga extiende el gel frío y mueve la sonda despacio."))))
    c.paso(3.5, tr("el latido"), lambda: (c.bucle("ecografia_latido", vol=0.6), c.decir(tr("Y de pronto, un galope rápido llena la sala: es su corazón."))))
    if k == 2 and not e.get("sabe"):
        def saber(si):
            def f():
                if si:
                    e["sabe"] = True
                    c.decir(tr("«Es una niña», dice la ginecóloga sonriendo.") if e.get("sexo") == "m" else tr("«Es un niño», dice la ginecóloga sonriendo."))
                else:
                    c.decir(tr("Preferís que sea una sorpresa."))
            return f
        c.paso(4.0, tr("la pregunta"), lambda: c.elegir(tr("«¿Queréis saber si es niño o niña?»"), [(tr("Sí, queremos saberlo"), "", saber(True)), (tr("No, que sea sorpresa"), "", saber(False))]))

    def fin():
        p.fam_visita_hecha(k)
        if AJ.entero("visita_coste"):
            p._fam_cobrar(AJ.entero("visita_coste"))
        if e.get("quien") != "tu" and e.get("pareja"):
            p.sumar_afinidad(e["pareja"], 3)
        p.pasar_horas(1)
        c.decir(tr("Todo va bien. Salís con una foto en blanco y negro que {n} no deja de mirar.").format(n=pers["nombre"]))
    c.paso(4.0, tr("el final"), fin)
    app.abrir(c)


def tratamiento(p):
    app = p.app
    f = p.fam()
    plan = f.get("plan") or {}
    if f.get("trat_dia") == p.dia:
        app.decir(tr("Hoy ya lo habéis intentado. Mañana, otra vez."), True)
        return
    if not p.fam_puede_gestar(plan.get("quien") or "tu", p.persona_social(plan.get("pareja")) or {}):
        app.son("error")
        app.decir(AJ.frase("frases_edad_gestar"), True)
        return
    if not _puede_pagar(p, AJ.entero("tratamiento_coste")):
        return
    res = {}
    c = _ceremonia(p, tr("El tratamiento de fertilidad"), final=lambda: res.get("t", ""))
    c.paso(0.4, tr("la consulta"), lambda: (c.son("puerta_entrar", vol=0.5), c.decir(tr("La doctora os explica cada paso con calma y os da la mano al acabar."))))

    def fin():
        if not p.pagar_sin_fiar(AJ.entero("tratamiento_coste")):  # se paga al final: con Escape antes, ni se paga ni gasta el intento del día
            res["t"] = ""
            return
        f["trat_dia"] = p.dia
        p.pasar_horas(2)
        if random.random() * 100 < AJ("tratamiento_prob"):
            res["t"] = p.fam_concebir(plan.get("quien") or "tu")
        else:
            res["t"] = tr("Esta vez no ha salido. La doctora os anima: otro día, otro intento.")
        c.decir(res["t"])
    c.paso(4.0, tr("el resultado"), fin)
    app.abrir(c)


def parto(p, ambulancia=False):
    """El parto, por partes, con su sonido. El nombre lo eliges tú."""
    app = p.app
    f = p.fam()
    e = f.get("embarazo") or {}
    if not e:
        return
    pers = p.persona_social(e.get("pareja")) or {"nombre": tr("tu pareja"), "genero": ""}
    tu = e.get("quien") == "tu"
    p.fam_en_parto = True
    hecho = {"h": None}

    def nacer(nombre=""):
        if hecho["h"] is None:
            hecho["h"] = p.fam_nacer(nombre, presente=True)
            p.pasar_horas(AJ("parto_escena_horas"))
        elif nombre:
            hecho["h"]["nombre"] = nombre

    def al_salir():
        p.fam_en_parto = False
        nacer()

    def al_acabar():
        p.fam_en_parto = False
    c = _ceremonia(p, tr("El parto"), al_acabar=al_acabar, al_salir=al_salir,
                   final=lambda: huecos(tr("Bienvenid{o} al mundo, {n}."), hecho["h"]) if hecho["h"] and hecho["h"].get("nombre") else "")
    if ambulancia:
        c.paso(0.4, tr("la ambulancia"), lambda: (c.son("sirena_ambulancia", vol=0.6), c.decir(huecos(AJ.frase("frases_parto_ambulancia"), n=pers["nombre"]))))
    c.paso(0.4 if not ambulancia else 4.0, tr("la llegada"), lambda: (c.son("puerta_entrar", vol=0.5), c.decir(
        tr("Os llevan a una sala con mucha luz. Una matrona te sonríe: «Vamos allá».") if tu else tr("Entras con {n} en la sala de partos. Te aprieta la mano como nunca.").format(n=pers["nombre"]))))
    opciones = ([(tr("Respirar hondo, como en las clases"), "", lambda: c.decir(tr("Respiras al ritmo de la matrona. Cada ola pasa."))),
                 (tr("Agarrar la mano de {n}").format(n=pers["nombre"]), "", lambda: (p.sumar_afinidad(pers.get("id"), 3) if pers.get("id") else None, c.decir(tr("{n} no te suelta en ningún momento.").format(n=pers["nombre"])))),
                 (tr("Pedir la epidural"), "", lambda: c.decir(tr("Al rato, el dolor se aleja. Puedes pensar.")))] if tu else
                [(tr("Darle la mano a {n}").format(n=pers["nombre"]), "", lambda: (p.sumar_afinidad(pers.get("id"), 3) if pers.get("id") else None, c.decir(tr("Te clava las uñas, y no te importa.")))),
                 (tr("Respirar con {n}").format(n=pers["nombre"]), "", lambda: (p.sumar_afinidad(pers.get("id"), 2) if pers.get("id") else None, c.decir(tr("Respiráis juntos, al ritmo de la matrona.")))),
                 (tr("Esperar fuera, en el pasillo"), "", lambda: c.decir(tr("Esperas en el pasillo, sin poder estarte quiet[o|a].")))])
    c.paso(4.0, tr("las contracciones"), lambda: c.elegir(tr("Las contracciones vienen cada vez más seguidas. ¿Qué haces?"), opciones))
    c.paso(3.0, tr("el momento"), lambda: c.decir(tr("«Ya casi está», dice la matrona. «Una vez más.»")))
    sexo = e.get("sexo") or random.choice("hm")
    c.paso(4.0, tr("el primer llanto"), lambda: (c.son("recien_nacido", vol=0.8), c.decir(tr("Un llanto pequeño y furioso llena la sala. ¡Es una niña!") if sexo == "m" else tr("Un llanto pequeño y furioso llena la sala. ¡Es un niño!"))))
    c.paso(4.0, tr("el nombre"), _nombrar_en(c, p, sexo, nacer))
    c.paso(1.0, tr("en brazos"), lambda: (c.son("bebe_balbuceo", vol=0.6), c.decir(huecos(tr("Te ponen a {n} en brazos. Es pequeñ{o} y caliente, y huele a nuevo.") if hecho["h"] and hecho["h"].get("nombre")
                                                                                        else tr("Te ponen al bebé en brazos. Pequeño y caliente; el nombre, ya lo pensaréis."), hecho["h"]))))
    app.abrir(c)


def parto_tarde(p):
    """Se pasó el plazo sin llegar al hospital."""
    f = p.fam()
    e = f.get("embarazo") or {}
    if not e:
        return
    if e.get("quien") == "tu":
        e["rompe"] = p.dia * 1440 + p.reloj                     # que no vuelva a saltar mientras dura la escena
        _volver_al_juego(p)
        parto(p, ambulancia=True)
        return
    pers = p.persona_social(e.get("pareja")) or {"nombre": tr("tu pareja")}
    p.fam_nacer("", presente=False)
    p.son("recien_nacido", cat="interfaz", vol=0.6)
    p.decir(huecos(AJ.frase("frases_parto_sin_ti"), n=pers["nombre"]))


def solicitud(p):
    app = p.app
    res = {}
    estado = {"edad": "bebe"}

    def fin():
        ok, t = p.fam_adopcion_solicitar(estado["edad"])
        res["t"] = t if ok else (t or tr("No se ha podido entregar la solicitud."))
        c.decir(res["t"])
    c = _ceremonia(p, tr("La solicitud de adopción"), final=lambda: res.get("t", ""))
    c.paso(0.4, tr("la ventanilla"), lambda: (c.son("puerta_entrar", vol=0.5), c.decir(tr("Una oficina con plantas y carteles de colores. Os atiende una trabajadora social muy amable."))))
    c.paso(3.0, tr("la edad"), lambda: c.elegir(tr("«¿Pensáis en un bebé o en un niño algo mayor? Los mayores esperan más tiempo una familia.»"),
                                                [(tr("Un bebé"), "", lambda: estado.update(edad="bebe")),
                                                 (tr("Un niño o una niña algo mayor"), "", lambda: estado.update(edad="nino")),
                                                 (tr("Lo que haga falta"), "", lambda: estado.update(edad=random.choice(("bebe", "nino"))))]))
    c.paso(3.0, tr("los papeles"), lambda: (c.son("firma_divorcio", vol=0.4), c.decir(tr("Rellenáis formularios, firmáis y entregáis los certificados."))))
    c.paso(3.0, tr("la entrega"), fin)
    app.abrir(c)


def conocer(p):
    app = p.app
    a = p.fam().get("adopcion") or {}
    if a.get("fase") != "lista":                                 # ya adoptado: la opción seguía en el menú (foro 1090)
        app.son("error")
        app.decir(tr("No hay ninguna adopción esperando. Para otra, hay que empezar los papeles de nuevo."), True)
        return None
    sexo = a.get("sexo") or random.choice("hm")
    a["sexo"] = sexo
    nombre_antes = random.choice(AJ.lista("nombres_nina" if sexo == "m" else "nombres_nino") or ["Sol"])
    hecho = {"h": None}

    def nacer(nombre=""):
        if hecho["h"] is None:
            hecho["h"] = p.fam_adoptar(nombre or nombre_antes)
            p.pasar_horas(2)

    con_pareja = bool(a.get("pareja")) and p.j.pareja == a.get("pareja")       # si os separasteis, vas tú
    bebe = a.get("edad") == "bebe"

    def a_casa():
        if not hecho["h"]:
            return ""
        clave = "frases_adopcion_a_casa" + ("" if con_pareja else "_solo") + ("_bebe" if bebe else "")
        return F.frase(clave, hecho["h"])
    c = _ceremonia(p, tr("Conocer a vuestro hijo"), al_salir=nacer,
                   final=lambda: (huecos(tr("{n} ya está en casa con vosotros.") if con_pareja else tr("{n} ya está en casa contigo."), hecho["h"]) if hecho["h"] else ""))
    c.paso(0.4, tr("la sala"), lambda: (c.son("puerta_entrar", vol=0.5), c.decir(tr("Os llevan a una sala con juguetes. Alguien os mira desde detrás de un cojín."))))
    c.paso(3.5, tr("el encuentro"), lambda: (c.son("nino_risa" if a.get("edad") != "bebe" else "bebe_balbuceo", vol=0.6),
                                            c.decir(tr("Hasta ahora la llamaban {x}. Te da la mano, muy seria, y luego se ríe.").format(x=nombre_antes) if sexo == "m"
                                                    else tr("Hasta ahora lo llamaban {x}. Te da la mano, muy serio, y luego se ríe.").format(x=nombre_antes))))
    c.paso(3.5, tr("el nombre"), _nombrar_en(c, p, sexo, nacer))
    c.paso(1.0, tr("a casa"), lambda: c.decir(a_casa()))
    app.abrir(c)
    return nombre_antes
