"""Los golpes grandes en grupo en un servidor en línea (issue 171, apartado 3.4): el subsistema p.sis.golpes_red. Lo
decide el servidor (servidor/golpes_grandes.py), con el contrato de las escenas privadas; aquí se prepara, se juega y se
dice lo que contesta.

- En la puerta de un local con caja (y en el banco), «Preparar un golpe grande con los jugadores en línea de tu grupo o banda»: eliges a quién de
  esos jugadores tengas al lado te llevas y su papel (conductor, vigilante, escolta, el de la caja, tirador), y se
  lo propones. Cada uno dice si se apunta, según su opción «Cuando te proponen un golpe grande en línea»: preguntar, que es
  lo de serie, apuntarse siempre con los jugadores en línea de su grupo o banda, o no apuntarse nunca.
- Cuando todos dicen que sí, el servidor abre la escena: nadie más entra y nadie de fuera os puede herir. Quien lo prepara
  juega el golpe (los guardias, la caja y la huida) y su juego va diciendo al servidor cada fase; los demás la oyen por la
  radio, con su papel. El botín lo valora el servidor y lo reparte a partes iguales; la búsqueda la pone él.
- Si sale mal (os cogen, caéis, se pierde el botín), se acaba sin botín y con la búsqueda. Si quien lo lleva se desconecta,
  la escena le espera; si al volver su golpe sigue en marcha, sigue; si no, se da por perdido, sin botín ni búsqueda.

Si el servidor no lo tiene (lo ha apagado, no tiene los delitos encendidos o es de una versión anterior), la entrada del
local dice por qué. No se guarda nada en la partida: el golpe es del servidor.
"""
import math

from . import contenido, golpes
from .formato import euros
from .i18n import tr, tr_servidor
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

MENSAJES = ("golpe_propuesta", "golpe_espera", "golpe_ok", "golpe_no", "golpe_fase", "golpe_fin", "golpe_pausa")
MODOS = ("preguntar", "aceptar", "no")
METROS = 28.0                     # un poco menos que lo que pide el servidor, para no proponer a quien está justo en el borde
ID_MISION = "golpe_grande"


def modo(p):
    try:
        v = p.cfg["golpes_en_linea"]
    except (KeyError, TypeError, AttributeError):
        v = "preguntar"
    return v if v in MODOS else "preguntar"


def opciones(lista_p):
    return [lista_p("golpes_en_linea", tr("Cuando te proponen un golpe grande en línea"),
                    {"preguntar": tr("te pregunta si te apuntas"), "aceptar": tr("te apuntas siempre con los jugadores en línea de tu grupo o banda"), "no": tr("no te apuntas nunca")},
                    tr("En un servidor en línea, un jugador en línea de tu grupo o banda que esté a tu lado puede proponerte un golpe grande en un local con caja, "
                       "con tu papel. Con te pregunta si te apuntas, que es lo de serie, se abre un menú con Sí y No. Con te apuntas siempre, entras sin "
                       "preguntar. Con no te apuntas nunca, se le dice que no. Dentro, el botín lo reparte el servidor a partes iguales y la búsqueda os "
                       "cae a todos."))]


def papeles():
    """Los papeles de un golpe, los de los datos (vida.json, papeles_golpe): los mismos que con tu banda sin conexión."""
    return [x["id"] for x in golpes.PAPELES]


def nombre_papel(pid):
    if pid == "jefe":
        return tr("quien lo lleva")
    x = golpes.papel(pid)
    return str(x["nombre"]).lower() if x else str(pid)


def tarea_papel(pid):
    return {"jefe": tr("Entras primero, acabas con los guardias, coges la caja y llevas la huida."),
            "conductor": tr("Espera fuera con el motor en marcha y llévate a la gente en la huida."),
            "vigilante": tr("Vigila la calle y avisa de la policía: con un vigilante, la búsqueda baja una estrella."),
            "escolta": tr("Entra con quien lo lleva y ten a raya a la gente."),
            "caja": tr("Cubre a quien abre la caja hasta que la tenga."),
            "tirador": tr("En la huida, dispara a los que os persigan.")}.get(pid) or str((golpes.papel(pid) or {}).get("desc", ""))


@registrar
class GolpesRed(Subsistema):
    nombre = "golpes_red"

    def conectar(self, eventos):
        eventos.escuchar("tiempo", self._vigilar)
        self.g = None                         # el golpe en marcha: {"id", "lider", "lugar", "nombre", "papel", "mdef", "fase", "hecho", "stats"}
        self.espera = False                   # has propuesto uno y esperas a que contesten

    # ------------------------------------------------------------------ cuándo se puede
    def motivo(self):
        """Por qué no hay golpes grandes en este servidor, o cadena vacía."""
        p = self.p
        if not getattr(p, "en_servidor", False):
            return tr("Los golpes grandes en grupo son de los servidores en línea. Sin conexión, el golpe se prepara con tu banda.")
        texto = contenido.fuera(p, "golpes_grandes")
        if texto:
            return texto
        bandas = (contenido.perfil(p) or {}).get("bandas")
        if not isinstance(bandas, dict):
            return tr("Este servidor es de una versión anterior: los golpes grandes en grupo se juegan en servidores de la 1.8.7 o posteriores.")
        if not bandas.get("golpes"):
            return tr("Quien lleva este servidor tiene apagados los golpes grandes en grupo.")
        return ""

    def opciones_local(self, l, Opcion_):
        """La entrada del menú de un local con caja, en un servidor. Sin conexión, nada (está la de la banda de siempre)."""
        if not getattr(self.p, "en_servidor", False):
            return []
        texto = self.motivo()
        if texto:
            return [Opcion_(tr("Preparar un golpe grande con los jugadores en línea de tu grupo o banda: no se juega en este servidor"), lambda: self._no(texto), ayuda=texto)]
        minimo = int(((contenido.perfil(self.p) or {}).get("bandas") or {}).get("grupo_min", 2))
        return [Opcion_(tr("Preparar un golpe grande con los jugadores en línea de tu grupo o banda"), lambda: self.preparar(l),
                        ayuda=tr("Con los jugadores en línea de tu grupo o banda que tengas al lado, {n} como poco contándote a ti, cada uno con su papel. Va en una escena "
                                 "privada: nadie más entra. El botín lo valora y lo reparte el servidor a partes iguales, y la búsqueda os cae a todos. El "
                                 "local, y cada uno, quedan en espera un rato después.").format(n=minimo))]

    def _no(self, texto):
        self.p.app.son("error")
        self.p.decir(texto, True)

    def enviar(self, op, **mas):
        return self.p.sis.contenido.enviar("golpe", op=op, **mas)

    # ------------------------------------------------------------------ prepararlo
    def candidatos(self):
        """Los jugadores en línea de tu grupo o banda que tienes al lado."""
        p = self.p
        x, y = p.pos()
        mapa = getattr(p.mundo, "id", None)
        out = []
        for r in (getattr(p, "remotos", None) or {}).values():
            if getattr(r, "ia", False) or (r.mapa is not None and r.mapa != mapa) or not p.sv_relacion(r):
                continue
            if math.hypot(r.x - x, r.y - y) <= METROS:
                out.append(r)
        return out

    def preparar(self, l):
        p, app = self.p, self.p.app
        if self.motivo():
            return self._no(self.motivo())
        if self.g or self.espera:
            return self._no(tr("Ya tienes un golpe grande entre manos."))
        if p.mision or p.trabajo:
            return self._no(tr("Termina antes lo que tienes entre manos."))
        gente = self.candidatos()
        if not gente:
            return self._no(tr("Para un golpe grande necesitas a otro jugador en línea de tu grupo o banda a tu lado. Invítale a tu grupo desde En línea."))
        lista = papeles()
        plan = {r.id: lista[k % len(lista)] for k, r in enumerate(gente)}

        def cambiar(r):
            def f():
                actual = plan.get(r.id)
                orden = list(lista) + [None]
                plan[r.id] = orden[(orden.index(actual) + 1) % len(orden)]
                m.refrescar(False)
                m.leer()
            return f

        def lanzar():
            con = [i for i, v in plan.items() if v]
            if not con:
                return self._no(tr("No te llevas a nadie: elige al menos a uno."))
            app.cerrar(m)
            self.espera = True
            self.enviar("crear", lugar=l.id, con=con, papeles={str(i): v for i, v in plan.items() if v})

        def ops():
            out = [Opcion(tr("Cómo va un golpe grande en línea"), lambda: p.decir(tr(
                "Tú lo llevas: entras, acabas con los guardias, coges la caja y te llevas a todos en la huida. Cada jugador de tu grupo o banda tiene su papel y oye las "
                "fases por la radio. Se propone a todos y cada jugador dice si se apunta. El botín lo valora el servidor y lo reparte a partes iguales, también a "
                "quien se caiga por el camino; si os cogen, si caéis o si se pierde la caja, no hay botín y la búsqueda os cae a todos."), True),
                          ayuda=tr("Intro para oírlo entero."))]
            for r in gente:
                out.append(Opcion(lambda r=r: tr("{n}: {papel}").format(n=r.nombre, papel=nombre_papel(plan[r.id]) if plan.get(r.id) else tr("no viene")), cambiar(r),
                                  ayuda=tr("Intro cambia su papel, hasta no viene, y vuelta a empezar.")))
            out.append(Opcion(tr("Proponer el golpe a los que vienen"), lanzar, ayuda=tr("Se lo dice el servidor a cada uno. Cuando todos dicen que sí, empieza.")))
            return out
        m = Menu(app, tr("Golpe grande en {l}").format(l=l.nombre), ops)
        app.abrir(m)
        return None

    # ------------------------------------------------------------------ jugarlo
    def _empezar(self, m):
        """Quien lo lleva juega el golpe: los guardias de la caja, la caja y la huida, como un atraco de los de siempre."""
        p = self.p
        l = p.lugares.get(m.get("lugar"))
        caja = p.caja_de_local(l) if l is not None else None
        if l is None or caja is None:
            self.enviar("fin", id=m.get("id"), res="cortado")
            return
        n = max(1, len(m.get("papeles") or []))
        pasos = []
        if caja.get("guardia"):
            pasos.append({"tipo": "eliminar", "lugar": l.id, "ya": True, "enemigos": [{"n": int(caja.get("guardias") or 1) + n - 1, "clase": caja["guardia"]}],
                          "texto": tr("Fase uno: dentro hay guardia. Acabad con ella antes de que se haga fuerte.")})
        pasos += [{"tipo": "recoger", "lugar": l.id, "objeto": tr("La caja de {nombre}").format(nombre=l.nombre),
                   "texto": tr("Fase dos: la caja. Cogedla y salid.")},
                  {"tipo": "policia", "nivel": int(m.get("estrellas") or 3), "texto": tr("Fase tres: la huida. Despistad a la policía y el botín es vuestro.")}]
        st = p.j.stats

        def hecho():
            if self.g and self.g.get("mdef") is mdef:
                self.g["hecho"] = True
                self.enviar("fase", id=self.g["id"], fase="huida")
                self.enviar("fin", id=self.g["id"], res="ok")
        mdef = {"id": ID_MISION, "titulo": tr("Golpe grande en {nombre}").format(nombre=l.nombre), "lugar": l.id, "contador": "golpes_grandes",
                "pasos": pasos, "recompensa": {"dinero": 0}, "al_completar": hecho}
        self.g.update(mdef=mdef, fases=[{"eliminar": "control", "recoger": "caja", "policia": "huida"}[x["tipo"]] for x in pasos],
                      stats=(int(st.get("muertes", 0)), int(st.get("detenciones", 0))))
        self.enviar("fase", id=self.g["id"], fase="entrada")
        p._empezar_repetible(mdef)

    def _vigilar(self, minutos=0, dt=0.0):
        """Quien lo lleva: cada fase nueva se dice al servidor; si la misión se acaba sin completarse, cómo ha salido."""
        g = self.g
        if not g or not g.get("lider") or not g.get("mdef") or g.get("cerrado"):
            return
        ms = self.p.mision
        if ms is not None and ms.get("def") is g["mdef"]:
            k = int(ms.get("paso", -1))
            fases = g.get("fases") or []
            if 0 <= k < len(fases) and fases[k] != g.get("fase"):
                g["fase"] = fases[k]
                if fases[k] != "control":
                    self.enviar("fase", id=g["id"], fase="control")            # sin guardia, el control es al momento
                self.enviar("fase", id=g["id"], fase=fases[k])
            return
        if g.get("hecho"):
            return
        st = self.p.j.stats
        muertes, detenciones = g.get("stats", (0, 0))
        if int(st.get("detenciones", 0)) > detenciones:
            res = "detenido"
        elif int(st.get("muertes", 0)) > muertes:
            res = "caidos"
        elif self.p.j.estrellas > 0:
            res = "policia"
        else:
            res = "fallo"
        g["cerrado"] = True
        self.enviar("fin", id=g["id"], res=res)

    def salir(self):
        """Te sales del golpe en marcha: quien lo lleva lo da por perdido; los demás pierden su parte."""
        if self.g:
            self.enviar("salir", id=self.g["id"])

    # ------------------------------------------------------------------ lo que contesta el servidor
    def mensaje(self, m):
        que = m.get("que")
        if que not in MENSAJES:
            return False
        p = self.p
        if que == "golpe_propuesta":
            self._propuesta(m)
        elif que == "golpe_espera":
            p.decir(tr("Propones el golpe a {gente}. Esperas a que digan si se apuntan.").format(gente=", ".join(m.get("faltan") or [])))
        elif que == "golpe_no":
            self.espera = False
            if self.g and m.get("id") is not None and m.get("id") == self.g.get("id"):
                self.g = None
            self._no(tr_servidor(str(m.get("motivo", ""))) or tr("El golpe no sigue."))
        elif que == "golpe_ok":
            self.espera = False
            self.g = {"id": m.get("id"), "lider": bool(m.get("lo_llevas")), "lugar": m.get("lugar"), "nombre": m.get("nombre", ""), "papel": m.get("papel")}
            reparto = ", ".join(tr("{n}, {papel}").format(n=n, papel=nombre_papel(pp)) for n, pp in m.get("papeles") or [])
            p.son("notificacion", cat="interfaz")
            p.decir(tr("Empieza el golpe grande en {l}. Vais {gente}. Tu papel: {papel}. {tarea}").format(
                l=m.get("nombre", ""), gente=reparto, papel=nombre_papel(m.get("papel")), tarea=tarea_papel(m.get("papel"))), True)
            if self.g["lider"]:
                self._empezar(m)
        elif que == "golpe_fase":
            frase = {"control": tr("Radio: dentro, controlando a la gente."), "caja": tr("Radio: vamos a por la caja."),
                     "huida": tr("Radio: ¡ya tenemos la caja! Huida, todos fuera.")}.get(m.get("fase"))
            if frase:
                p.son("emisora", cat="interfaz", vol=0.6)
                p.decir(frase)
        elif que == "golpe_pausa":
            p.decir(tr("{q} se ha desconectado en mitad del golpe. La escena le espera {n} minutos; si no vuelve, se da por perdido.").format(
                q=m.get("quien", ""), n=m.get("minutos", 0)))
        elif que == "golpe_fin":
            self._fin(m)
        return True

    def _propuesta(self, m):
        p, app = self.p, self.p.app
        texto = tr("{q} te propone un golpe grande en {l}. Vais {gente}. Tu papel: {papel}. {tarea}").format(
            q=m.get("lider", ""), l=m.get("nombre", ""), gente=", ".join(m.get("miembros") or []), papel=nombre_papel(m.get("papel")), tarea=tarea_papel(m.get("papel")))
        v = modo(p)
        if v == "aceptar":
            p.decir(texto + " " + tr("Te apuntas, como dice tu opción."), True)
            return self.enviar("responder", si=True)
        if v == "no":
            p.decir(texto + " " + tr("Le dices que no, como dice tu opción."))
            return self.enviar("responder", si=False)

        def responder(si):
            return lambda: (app.cerrar(menu), self.enviar("responder", si=si))
        menu = Menu(app, texto + " " + tr("¿Te apuntas?"),
                    [Opcion(tr("Sí, me apunto"), responder(True), ayuda=tr("Entras en una escena privada con los demás. El botín se reparte a partes iguales y la búsqueda os cae a todos.")),
                     Opcion(tr("No"), responder(False), ayuda=tr("El golpe no se hace: se le dice que no te apuntas."))])
        p.son("notificacion", cat="interfaz")
        app.abrir(menu)
        return None

    def _fin(self, m):
        p = self.p
        res, n, estrellas = str(m.get("res", "")), max(0, int(m.get("reparto") or 0)), max(0, int(m.get("estrellas") or 0))
        g, self.g, self.espera = self.g, None, False
        if g and g.get("lider") and p.mision is not None and p.mision.get("def") is g.get("mdef") and res not in ("ok", "no_vale"):
            p._limpiar_mision()                               # el servidor lo ha cerrado: la misión de este golpe se acaba aquí
        if n > 0:
            p.j.dinero += n
            p.j.stats["dinero_ganado"] = p.j.stats.get("dinero_ganado", 0) + n
            p.sis.contenido.cobrado("golpes", n)                # va en la liquidación de la hora
            p.son("dinero", cat="interfaz")
        if estrellas:
            p.poner_busqueda(estrellas)
        texto = {"ok": tr("El golpe grande ha salido bien. El servidor reparte el botín, {b} en total: te tocan {e}.").format(b=euros(int(m.get("botin") or 0)), e=euros(n)),
                 "no_vale": tr("El servidor no da por bueno el golpe: ha acabado demasiado pronto o sin llegar a la huida. No hay botín."),
                 "policia": tr("La policía os ha cortado el paso: el golpe sale mal y no hay botín."),
                 "detenido": tr("Han detenido a quien lo llevaba: el golpe sale mal y no hay botín."),
                 "caidos": tr("Quien lo llevaba ha caído: el golpe sale mal y no hay botín."),
                 "perdido": tr("Se ha perdido la caja: el golpe sale mal y no hay botín."),
                 "fallo": tr("El golpe sale mal: no hay botín."),
                 "fuera": tr("Te sales del golpe: no te toca nada."),
                 "abandonada": tr("Quien lo llevaba lo ha dejado: el golpe se da por perdido, sin botín ni búsqueda."),
                 "caducada": tr("Quien lo llevaba no ha vuelto a tiempo: el golpe se da por perdido, sin botín ni búsqueda."),
                 "cortado": tr("El golpe se quedó a medias al cortarse la conexión o pararse el servidor: se da por perdido, sin botín ni búsqueda.")}.get(res, tr("El golpe ha acabado."))
        if estrellas:
            texto += " " + tr("La policía os busca: nivel {n}.").format(n=estrellas)
        p.decir(texto, True)

    def recuperar(self, m):
        """El servidor tenía el golpe a medias (quien lo lleva se desconectó, o se paró el servidor): si tu juego aún lo está
        jugando, sigue; si no, se da por perdido."""
        g = self.g
        if g and g.get("id") == m.get("id"):
            if not g.get("lider"):
                return self.p.decir(tr("El golpe sigue."))
            ms = self.p.mision
            if ms is not None and ms.get("def") is g.get("mdef"):
                if g.get("fase"):
                    self.enviar("fase", id=g["id"], fase=g["fase"])
                return self.p.decir(tr("Vuelve la conexión: el golpe sigue donde estaba."))
        if g is None and m.get("lider") is False:
            self.g = {"id": m.get("id"), "lider": False}
            return self.p.decir(tr("Tienes un golpe grande a medias: esperas a quien lo lleva."))
        self.enviar("fin", id=m.get("id"), res="cortado")
        return None
