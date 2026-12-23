"""Un móvil que se nota vivo (1.8.6, issue 141).

- Notificaciones: todo lo que te llega al móvil (las llamadas de tu plantilla, de los tuyos, de tu pareja, los avisos de
  la banda...) suena con tu tono y queda guardado, con su hora. En el móvil, «Notificaciones», con las que no has leído
  primero; y con Control M oyes la última sin abrir el móvil. Lo que pide respuesta (los tuyos que te piden dinero, tu
  familia que necesita un favor) se contesta desde la propia notificación: Intro abre lo que se puede contestar, y al
  resolverse deja de pedirla y dice cómo acabó (peticion, resuelta).
- Llamadas de desconocidos: números equivocados, anuncios, estafas (si das tus datos, te vacían parte de la cuenta), el
  banco, el centro de salud o una oferta de trabajo. Suenan un rato: se contestan en el móvil, arriba del todo; si no
  contestas, queda como llamada perdida y, si es alguien que deja recado, en el buzón de voz.
- Modos: con sonido, en vibración (más bajo) o no molestar (sin sonar; las notificaciones se guardan igual), y el tono que
  elijas, en el móvil, «Ajustes del móvil».
- La batería se gasta con el uso y se carga durmiendo o en un vehículo. Con «se apaga», sin batería no te llega nada ni
  puedes usarlo; con «solo avisa», te avisa cuando le queda poca, pero nunca se apaga. Y la cobertura: en el mar o bajo
  tierra no llegan las llamadas.

Opciones en Vida, reputación y consecuencias: «Llamadas de desconocidos» (sí, pocas o no) y «La batería del móvil» (solo
avisa, se apaga o no). Subsistema p.sis.movil; el estado en j.movil_vivo (estado_evolucion.py).
"""
import random

from . import contenido
from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar
from .menus import Menu, Opcion
from .formato import euros

AJ = Ajustes("movil_vivo", {
    "guardadas": 60, "desconocida_pct": 5, "suena_segundos": 40, "estafa_pct": 40, "estafa_min": 200, "estafa_max": 900,
    "gasto_hora": 1.0, "gasto_llamada": 2.0, "carga_hora": 25.0, "aviso_bajo": 20, "aviso_muy_bajo": 5,
}, {
    "frases_desconocido": [tr("Te llama un número que no conoces. Contesta en el móvil.")],
    "frases_perdida": [tr("Llamada perdida de un número que no conoces.")],
    "frases_buzon": [tr("Tienes un mensaje en el buzón de voz.")],
    "frases_equivocado": [tr("«¿Mari Carmen? Ah, perdone, me he equivocado». Cuelga."), tr("«¿Es la pescadería? ¿No? Uy, perdone»."),
                          tr("Una señora mayor pregunta por su nieto. No eres tú. Se disculpa y cuelga.")],
    "frases_anuncio": [tr("Una voz grabada te ofrece una tarifa de internet «increíble». Cuelgas."),
                       tr("«Le llamamos de una compañía de luz para mejorar su factura». Les dices que no."),
                       tr("Una encuesta sobre hábitos de compra. A la tercera pregunta, cuelgas.")],
    "frases_estafa": [tr("«Le llamamos de su banco: han detectado un cargo extraño. Para anularlo, necesitamos que nos confirme sus claves»."),
                      tr("«Ha ganado un premio de nuestra promoción. Para enviárselo, solo necesitamos los datos de su tarjeta».")],
    "frases_estafa_cuelgas": [tr("Cuelgas. Tu banco nunca te pediría eso por teléfono.")],
    "frases_estafa_caes": [tr("Das los datos. Al rato, te llega un aviso: te han sacado {euros} de la cuenta. Era una estafa.")],
    "frases_banco": [tr("Tu banco: «Le informamos de que su saldo es de {saldo}»."), tr("Tu banco te ofrece una tarjeta nueva. Le dices que ya lo pensarás.")],
    "frases_salud": [tr("El centro de salud: «Le recordamos que es bueno hacerse una revisión de vez en cuando»."),
                     tr("El centro de salud: «Ya puede pedir cita para la vacuna de la gripe»."),],
    "frases_trabajo": [tr("Una empresa de trabajo temporal: «Tenemos ofertas para usted; pásese por la oficina de empleo»."),
                       tr("«Hemos visto su perfil y buscamos a alguien como usted. Llámenos cuando pueda»."),],
    "frases_bateria_baja": [tr("Al móvil le queda poca batería: {n} por ciento.")],
    "frases_bateria_muy_baja": [tr("El móvil está a punto de apagarse: {n} por ciento. Cárgalo durmiendo o en un vehículo.")],
    "frases_bateria_cero": [tr("El móvil se ha apagado: sin batería. Se carga durmiendo o en un vehículo.")],
    "frases_sin_bateria": [tr("El móvil no enciende: no le queda batería. Se carga durmiendo o en un vehículo.")],
    "frases_cargado": [tr("El móvil está cargado.")],
    "frases_sin_cobertura": [tr("Aquí no hay cobertura.")],
}, cero=("desconocida_pct", "estafa_pct", "gasto_hora", "gasto_llamada"))

TONOS = (("movil", tr("el de siempre")), ("telefono_taller", tr("teléfono antiguo")), ("timbre", tr("timbre")),
         ("notificacion", tr("aviso corto")), ("red_notificacion", tr("burbuja")))
MODOS = (("sonido", tr("con sonido")), ("vibracion", tr("en vibración")), ("no_molestar", tr("no molestar")))
TIPOS_DESCONOCIDO = ("equivocado", "anuncio", "estafa", "banco", "salud", "trabajo")
NIVELES = ("normal", "contestar", "urgente")                    # de menos a más importante (avisar.py)
_AZAR = random.Random()                                         # sus tiradas no tocan el azar del resto del juego


def _cfg(p, k, serie):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


def _minuto(p):
    return int(p.dia) * 1440 + int(p.reloj % 1440)


@registrar
class Movil(Subsistema):
    nombre = "movil"

    def conectar(self, eventos):
        eventos.escuchar("tiempo", self._al_tiempo)
        self._oyendo = None                                     # lo que se va diciendo tras sonar el móvil
        self._t_llamada = 0.0
        voz = getattr(self.p, "voz", None)
        if voz is not None:
            base = getattr(voz, "_al_hablar_juego", voz.al_hablar)
            voz._al_hablar_juego = base

            def al_hablar(texto, base=base):
                self._oido(texto)
                if base is not None:
                    base(texto)
            voz.al_hablar = al_hablar

    def activo(self):
        return contenido.permite(self.p, "movil_vivo")

    def st(self):
        return self.j.movil_vivo

    # ------------------------------------------------------------------ batería y cobertura
    def modo_bateria(self):
        v = _cfg(self.p, "movil_bateria", "avisa")
        return v if v in ("avisa", "apaga", "no") else "avisa"

    def sin_bateria(self):
        return self.activo() and self.modo_bateria() == "apaga" and float(self.st().bateria) <= 0

    def sin_bateria_txt(self):
        return AJ.frase("frases_sin_bateria")

    def cobertura(self):
        p = self.p
        try:
            return getattr(p.mundo, "tipo", "") not in ("mar", "recinto")
        except AttributeError:
            return True

    def gastar(self, n):
        if self.modo_bateria() == "no" or not self.activo():
            return
        st = self.st()
        antes = float(st.bateria)
        st.bateria = max(0.0, antes - n)
        for umbral, clave in ((AJ("aviso_bajo"), "frases_bateria_baja"), (AJ("aviso_muy_bajo"), "frases_bateria_muy_baja")):
            if antes > umbral >= st.bateria:
                self.p.decir(AJ.frase(clave, n=int(st.bateria)))
        if antes > 0 >= st.bateria and self.modo_bateria() == "apaga":
            self.p.decir(AJ.frase("frases_bateria_cero"))

    def cargar(self, horas):
        """Durmiendo, o con el móvil enchufado en un vehículo."""
        st = self.st()
        if self.modo_bateria() == "no" or float(st.bateria) >= 100:
            return
        st.bateria = min(100.0, float(st.bateria) + AJ("carga_hora") * horas)

    def bateria_txt(self):
        if self.modo_bateria() == "no":
            return ""
        return tr("Batería: {n} por ciento.").format(n=int(self.st().bateria))

    # ------------------------------------------------------------------ el sonido del móvil y lo que llega
    def al_sonar(self, kw, nivel="normal"):
        """Cuando suena el móvil: tu tono y tu modo. Empieza a apuntar lo que se diga como notificación de ese nivel (avisar.py)."""
        if not self.activo():
            return None
        st = self.st()
        o = self._oyendo
        if o is not None and o["t"] == self.p.t and NIVELES.index(o["nivel"]) > NIVELES.index(nivel):
            nivel = o["nivel"]                                   # varios avisos a la vez: cuentan como el más importante
        self._oyendo = {"textos": [], "t": self.p.t, "nivel": nivel}
        if st.modo == "no_molestar":
            kw["vol"] = 0.0
            return None
        if st.modo == "vibracion":
            kw["vol"] = min(float(kw.get("vol", 1.0)), 0.35)
            return "movil_vibra" if "movil_vibra" in self.p.mez.sonidos else "notificacion"
        tono = st.tono if st.tono in dict(TONOS) else "movil"
        return tono if tono != "movil" else None

    def _oido(self, texto):
        self.p.eventos.emitir("dicho", texto=str(texto))
        o = self._oyendo
        if o is not None and len(o["textos"]) < 3:
            o["textos"].append(str(texto))

    def notificar(self, texto, tipo="aviso", accion=None, nivel="normal"):
        """Guarda lo que te llega. Con accion ({"sis": subsistema, "ref": identificador}), pide respuesta: Intro en
        Notificaciones llama a p.sis.<sis>.abrir_peticion(ref)."""
        st = self.st()
        if not texto:
            return
        n = {"t": str(texto), "tipo": tipo, "dia": self.p.dia, "hora": self.p.hora_txt(), "leida": False}
        if nivel != "normal":
            n["nivel"] = nivel
        if accion:
            n["accion"] = {"sis": str(accion.get("sis", "")), "ref": str(accion.get("ref", ""))}
        st.notifs.append(n)
        del st.notifs[:-AJ.entero("guardadas")]

    def peticion(self, texto, sis, ref):
        """Lo que te piden y espera respuesta: se guarda con su acción, una sola vez (no también como lo oído al sonar)."""
        self._oyendo = None
        self.notificar(texto, "peticion", {"sis": sis, "ref": ref}, "contestar")

    def resuelta(self, sis, ref, estado):
        """Lo que te pedían ya no espera respuesta: la notificación deja de pedirla y dice cómo acabó."""
        clave = [str(sis), str(ref)]
        for n in self.st().notifs:
            a = n.get("accion")
            if a and a.get("sis") == sis and a.get("ref") == str(ref):
                n.pop("accion", None)
                n["hecha"], n["estado"] = clave, str(estado or "")
            elif n.get("hecha") == clave and estado:             # quien la resolvió dice después cómo acabó
                n["estado"] = str(estado)

    def pendientes(self):
        return [n for n in self.st().notifs if n.get("accion")]

    def urgentes(self):
        """Los avisos urgentes que no has leído, el último primero."""
        return [n for n in reversed(self.st().notifs) if n.get("nivel") == "urgente" and not n.get("leida")]

    def abrir_notificacion(self, n, al_resolver=None):
        """Abre lo que se puede contestar de una notificación. Si ya no espera respuesta, lo apunta y devuelve False."""
        n["leida"] = True
        a = n.get("accion") or {}
        abrir = getattr(getattr(self.p.sis, a.get("sis", ""), None), "abrir_peticion", None)
        if abrir is not None and abrir(a.get("ref"), al_resolver):
            return True
        self.resuelta(a.get("sis"), a.get("ref"), tr("Ya no espera respuesta."))
        return False

    def sin_leer(self):
        return sum(1 for n in self.st().notifs if not n.get("leida"))

    def oir_ultima(self):
        """Control M: la última notificación, sin abrir el móvil."""
        p, st = self.p, self.st()
        if self.sin_bateria():
            return p.decir(AJ.frase("frases_sin_bateria"), True)
        if not st.notifs:
            return p.decir(tr("No tienes notificaciones."), True)
        n = st.notifs[-1]
        n["leida"] = True
        resto = self.sin_leer()
        p.decir(tr("{hora}: {t}").format(hora=n["hora"], t=n["t"]) + (" " + tr("Espera tu respuesta: en el móvil, Por contestar.") if n.get("accion") else "")
                + (tr(" Te quedan {n} sin leer.").format(n=resto) if resto else ""), True)

    # ------------------------------------------------------------------ cada rato
    def _al_tiempo(self, minutos, dt=0.0):
        if not self.activo():
            return
        p, st = self.p, self.st()
        o = self._oyendo
        if o is not None and (o["textos"] and p.t - o["t"] > 0.3 or p.t - o["t"] > 3.0):
            self._oyendo = None
            if o["textos"]:
                self.notificar(" ".join(o["textos"]), nivel=o["nivel"])
        if minutos:
            if minutos >= 60 or p.j.veh is not None:
                self.cargar(minutos / 60.0)                      # durmiendo o descansando unas horas, o enchufado en el coche
            else:
                self.gastar(AJ("gasto_hora") * minutos / 60.0)
        x = st.llamada
        if x and _minuto(p) > int(x.get("hasta", 0)):
            st.llamada = {}
            st.perdidas = int(st.perdidas) + 1
            self.notificar(AJ.frase("frases_perdida"), "perdida")
            if x.get("recado"):
                st.buzon.append({"t": x["recado"], "dia": p.dia, "hora": p.hora_txt()})
                del st.buzon[:-20]
                p.decir(AJ.frase("frases_buzon"))
        if not dt:
            return
        self._t_llamada -= dt
        if self._t_llamada <= 0:
            self._t_llamada = 60.0
            self._quizas_desconocido()

    def _quizas_desconocido(self, azar=_AZAR):
        p, st = self.p, self.st()
        modo = _cfg(p, "llamadas_desconocidos", "si")
        if modo == "no" or st.llamada or self.sin_bateria() or not self.cobertura() or st.modo == "no_molestar":
            return
        hora = int(p.reloj // 60) % 24
        if not 9 <= hora < 21 or getattr(p, "mision", None):
            return
        prob = AJ("desconocida_pct") / 60.0 * (0.5 if modo == "pocas" else 1.0)      # por minuto, de lo dicho por hora
        if azar.random() * 100 >= prob:
            return
        tipo = "estafa" if azar.random() * 100 < AJ("estafa_pct") else azar.choice([t for t in TIPOS_DESCONOCIDO if t != "estafa"])
        recado = ""
        if tipo == "banco":
            recado = AJ.frase("frases_banco", saldo=euros(int(p.j.banco)))
        elif tipo == "salud":
            recado = AJ.frase("frases_salud")
        elif tipo == "trabajo":
            recado = AJ.frase("frases_trabajo")
        st.llamada = {"tipo": tipo, "hasta": _minuto(p) + max(1, AJ.entero("suena_segundos") // 10), "recado": recado}
        self.p.son("movil", cat="interfaz", vol=0.8)
        p.decir(AJ.frase("frases_desconocido"))

    def contestar(self, azar=_AZAR):
        """Contestas la llamada del número que no conoces."""
        p, st = self.p, self.st()
        x = st.llamada
        st.llamada = {}
        if not x:
            return ""
        self.gastar(AJ("gasto_llamada"))
        tipo = x.get("tipo")
        if tipo == "equivocado":
            return AJ.frase("frases_equivocado")
        if tipo == "anuncio":
            return AJ.frase("frases_anuncio")
        if tipo in ("banco", "salud", "trabajo"):
            return x.get("recado", "")
        return "estafa"

    def menu_estafa(self, al_acabar=None):
        p = self.p

        def colgar():
            p.app.cerrar(m)
            p.app.decir(AJ.frase("frases_estafa_cuelgas"), True)
            if al_acabar:
                al_acabar()

        def caer():
            p.app.cerrar(m)
            n = min(int(p.j.banco), _AZAR.randint(*sorted((AJ.entero("estafa_min"), AJ.entero("estafa_max")))))
            p.j.banco -= n
            p.j.stats["estafado"] = p.j.stats.get("estafado", 0) + n
            p.app.decir(AJ.frase("frases_estafa_caes", euros=euros(n)), True)
            if al_acabar:
                al_acabar()
        m = Menu(p.app, AJ.frase("frases_estafa"), [Opcion(tr("Colgar"), colgar, ayuda=tr("Ningún banco ni ninguna promoción de verdad te pide tus claves por teléfono.")),
                                                    Opcion(tr("Darles los datos"), caer, ayuda=tr("Lo que te piden. Piénsatelo bien."))])
        p.app.abrir(m)

    # ------------------------------------------------------------------ el móvil
    def opciones_movil(self, Opcion_, refrescar):
        if not self.activo():
            return []
        p, st = self.p, self.st()
        ops = []
        if st.llamada:
            def contestar():
                t = self.contestar()
                if t == "estafa":
                    return self.menu_estafa(refrescar)
                p.app.decir(t, True)
                refrescar()
            ops.append(Opcion_(tr("Contestar al número que no conoces"), contestar, ayuda=tr("Puede ser cualquiera: alguien que se ha equivocado, un anuncio, tu banco... o una estafa.")))
        ops += p.sis.por_contestar.opciones_movil(Opcion_, refrescar)
        if self.urgentes():
            ops.append(Opcion_(tr("Avisos urgentes: {n} sin leer").format(n=len(self.urgentes())), lambda: self.menu_urgentes(refrescar),
                               ayuda=tr("Lo que no puede esperar: robos, ataques a lo tuyo, tu familia en peligro. Al leerlos salen de aquí y quedan en Notificaciones.")))
        ops.append(Opcion_(lambda: tr("Notificaciones: {n} sin leer").format(n=self.sin_leer()) if self.sin_leer() else tr("Notificaciones"),
                           self.menu_notificaciones, ayuda=tr("Todo lo que te ha llegado al móvil, con su hora: primero lo que no has leído. Fuera del móvil, Control M lee la última.")))
        if st.buzon or int(st.perdidas):
            ops.append(Opcion_(lambda: tr("Buzón de voz: {b} mensajes. Llamadas perdidas: {p}").format(b=len(st.buzon), p=int(st.perdidas)), self.menu_buzon,
                               ayuda=tr("Los recados de quien te llamó y no contestaste.")))
        ops.append(Opcion_(lambda: tr("Ajustes del móvil: {m}, tono {t}. {b}").format(m=dict(MODOS).get(st.modo, ""), t=dict(TONOS).get(st.tono, ""), b=self.bateria_txt()),
                           self.menu_ajustes, ayuda=tr("El modo (con sonido, en vibración o no molestar), el tono y cuánta batería le queda.")))
        return ops

    def menu_urgentes(self, al_cerrar=None):
        app = self.p.app

        def leer(n):
            def f():
                n["leida"] = True
                app.decir(n["t"], True)
            return f
        lista = self.urgentes()
        m = Menu(app, tr("Avisos urgentes"), [Opcion(tr("{hora}, día {dia}: {t}").format(hora=n["hora"], dia=n["dia"], t=n["t"]), leer(n), callado=True,
                                                     ayuda=tr("Intro lo repite y lo marca como leído.")) for n in lista], al_cerrar=al_cerrar)
        app.abrir(m)

    def menu_notificaciones(self):
        p, st = self.p, self.st()

        def leer(n):
            def f():
                n["leida"] = True
                if n.get("accion") and self.abrir_notificacion(n, lambda: m.refrescar(False)):
                    return
                p.app.decir(n["t"] + ((" " + n["estado"]) if n.get("estado") else ""), True)
                m.refrescar(False)
            return f

        def borrar():
            st.notifs[:] = self.pendientes()                    # lo que espera respuesta no se borra: se contesta
            p.app.decir(tr("Notificaciones borradas.") + (" " + tr("Quedan las {n} que esperan tu respuesta.").format(n=len(st.notifs)) if st.notifs else ""), True)
            m.refrescar(False)

        def ops():
            orden = sorted(reversed(st.notifs), key=lambda n: (bool(n.get("leida")) or n.get("nivel") != "urgente", not n.get("accion"), bool(n.get("leida"))))
            lista = [Opcion(tr("{nueva}{hora}, día {dia}: {t}").format(nueva=(tr("Urgente. ") if n.get("nivel") == "urgente" else "") + (tr("Espera tu respuesta. ") if n.get("accion") else "") + ("" if n.get("leida") else tr("Sin leer. ")),
                                                                     hora=n["hora"], dia=n["dia"], t=n["t"]) + ((" " + n["estado"]) if n.get("estado") else ""),
                            leer(n), ayuda=tr("Intro abre lo que puedes contestar: pagar, decir que no o pedir tiempo, según lo que te pidan.") if n.get("accion")
                            else tr("Intro la lee y la marca como leída.")) for n in orden]
            if st.notifs:
                lista.append(Opcion(tr("Borrar todas"), borrar, ayuda=tr("Vacía la lista.")))
            else:
                lista.append(Opcion(tr("No tienes notificaciones"), ayuda=tr("Lo que te llegue al móvil aparecerá aquí.")))
            lista.append(Opcion(tr("Volver"), lambda: p.app.cerrar(m)))
            return lista
        m = Menu(p.app, tr("Notificaciones"), ops)
        p.app.abrir(m)

    def menu_buzon(self):
        p, st = self.p, self.st()

        def oir(x):
            def f():
                p.app.decir(x["t"], True)
            return f

        def vaciar():
            st.buzon.clear()
            st.perdidas = 0
            p.app.decir(tr("Buzón vacío."), True)
            m.refrescar(False)

        def ops():
            lista = [Opcion(tr("{hora}, día {dia}").format(hora=x["hora"], dia=x["dia"]), oir(x), ayuda=tr("Intro escucha el mensaje.")) for x in reversed(st.buzon)]
            lista.append(Opcion(tr("Vaciar el buzón"), vaciar, ayuda=tr("Borra los mensajes y las llamadas perdidas.")))
            lista.append(Opcion(tr("Volver"), lambda: p.app.cerrar(m)))
            return lista
        m = Menu(p.app, tr("Buzón de voz"), ops)
        p.app.abrir(m)

    def menu_ajustes(self):
        p, st = self.p, self.st()

        def cambiar_modo():
            ids = [k for k, _ in MODOS]
            st.modo = ids[(ids.index(st.modo) + 1) % len(ids)] if st.modo in ids else ids[0]
            p.app.decir(tr("Móvil {m}.").format(m=dict(MODOS)[st.modo]), True)

        def cambiar_tono():
            ids = [k for k, _ in TONOS]
            st.tono = ids[(ids.index(st.tono) + 1) % len(ids)] if st.tono in ids else ids[0]
            p.app.son(st.tono, cat="interfaz")
            p.app.decir(tr("Tono: {t}.").format(t=dict(TONOS)[st.tono]), True)
        m = Menu(p.app, tr("Ajustes del móvil"), lambda: [
            Opcion(lambda: tr("Modo: {m}").format(m=dict(MODOS).get(st.modo, "")), cambiar_modo, callado=True,
                   ayuda=tr("Con sonido, suena tu tono; en vibración, un zumbido bajo; con no molestar no suena nada, y lo que llega se guarda igual en las notificaciones.")),
            Opcion(lambda: tr("Tono: {t}").format(t=dict(TONOS).get(st.tono, "")), cambiar_tono, callado=True, ayuda=tr("Cada pulsación pasa al siguiente y lo oyes.")),
            *p.sis.avisador.opciones_tonos(),
            Opcion(lambda: self.bateria_txt() or tr("Batería: sin contar, según tus opciones."), ayuda=tr("Se gasta con el uso y se carga durmiendo o en un vehículo.")),
            Opcion(tr("Volver"), lambda: p.app.cerrar(m))])
        p.app.abrir(m)


def opciones(lista_p):
    return [lista_p("llamadas_desconocidos", tr("Llamadas de desconocidos al móvil"), {"si": tr("sí"), "pocas": tr("pocas"), "no": tr("no")},
                    tr("Con sí, que es lo de serie, de vez en cuando te llama alguien que no conoces: un número equivocado, un anuncio, tu banco, el centro de salud, "
                       "una oferta de trabajo o una estafa, que te vacía parte de la cuenta si das tus datos. Con pocas, la mitad. Con no, nunca.")),
            lista_p("movil_bateria", tr("La batería del móvil"), {"avisa": tr("solo avisa"), "apaga": tr("se apaga"), "no": tr("no")},
                    tr("Con solo avisa, que es lo de serie, la batería se gasta con el uso y se carga durmiendo o en un vehículo, y te avisa cuando le queda poca, pero "
                       "el móvil nunca se apaga. Con se apaga, sin batería no te llega nada ni puedes usarlo hasta cargarlo. Con no, no se cuenta."))]
