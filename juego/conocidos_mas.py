"""Más formas de tratar a tus conocidos (propuesta en el foro).

Tus conocidos son la gente de la calle que te dio su número: no tienen un sitio donde encontrarlos, solo el móvil. Hasta
ahora se les llamaba y se quedaba con ellos para tomar algo. Desde el móvil (Tus conocidos, y en cada uno, «Más con...»)
también puedes:

- mandarle un mensaje, una vez al día: acerca un poco;
- mandarle un regalo a domicilio (una botella de vino, un libro, entradas...): acerca según lo que sea;
- ofrecerle tu ayuda: algunos días tiene un apuro (una mudanza, el coche que no arranca, unos papeles); si estás en su
  localidad, le echas una mano unas horas y os hacéis mucho más amigos;
- pedirle un favor, según la amistad que tengáis: que te cuente qué se dice por ahí, dinero prestado (que hay que
  devolver a tiempo), que hable bien de ti o, con mucha amistad, que te cubra ante la policía. Cada favor gasta un poco
  de amistad y hay que dejar pasar unos días entre uno y otro.

Los conocidos con más amistad son también los que puedes elegir como padrinos de tus ceremonias (padrinos.py).

Los regalos, los apuros, los favores y los números, en data/datos/relaciones.json (regalos_conocidos, apuros_conocidos,
favores_conocidos y ajuste_conocidos_mas), editables en el editor de mods. Opción «Más formas de tratar a tus conocidos».
Subsistema p.sis.conocidos_mas; lo suyo, en cada conocido (j.conocidos). Solo sin conexión.
"""
import random

from . import relaciones_comun as RC
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("ajuste_conocidos_mas", {
    "mensaje_amistad": 2, "mensaje_animo": 1, "envio": 5, "apuro_pct": 35, "favor_espera_dias": 5, "deuda_dias": 7, "deuda_amistad": 4,
    "devolver_amistad": 5,
}, {
    "frases_mensaje": [tr("Le escribes a {n} un mensaje sin motivo. Te contesta con una foto de lo que está comiendo y un «¿y tú?».")],
    "frases_regalo": [tr("{n} recibe {regalo}. Te llama al momento: «¡Pero bueno! No tenías por qué.» Se le nota contento.")],
    "frases_sin_apuro": [tr("{n} te lo agradece, pero ahora mismo no necesita nada. «Te tomo la palabra para otro día.»")],
    "frases_ayuda": [tr("Le echas una mano a {n} con {apuro}. Al acabar, os tomáis algo y te dice que no se le olvida.")],
    "frases_favor_pronto": [tr("Hace muy poco que le pediste algo a {n}. Mejor dejarlo unos días.")],
    "frases_favor_poca": [tr("Con {n} todavía no hay tanta amistad como para pedirle eso.")],
    "frases_deuda": [tr("{n} te recuerda, con cierta tirantez, que aún le debes {euros}.")],
    "frases_devuelve": [tr("Le devuelves a {n} los {euros} que te prestó. «Así da gusto», te dice.")],
}, cero=("mensaje_amistad", "mensaje_animo", "envio", "apuro_pct", "favor_espera_dias", "deuda_amistad", "devolver_amistad"))


def activo(p):
    return bool(p.cfg["conocidos_mas"]) and not getattr(p, "en_servidor", False)


def _n(v, defecto=0):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return defecto


def amistad(k):
    return max(0, min(100, _n(k.get("amistad"), 0)))


def sumar(p, k, n):
    k["amistad"] = max(0, min(100, amistad(k) + int(n)))
    p.son("afinidad_sube" if n >= 0 else "afinidad_baja", cat="interfaz")


def apuro(p, k):
    """El apuro que tiene hoy este conocido, o None: el mismo todo el día."""
    lista = RC.datos(p, "apuros_conocidos")
    rng = random.Random(f"{k.get('nombre', '')}|{k.get('oficio', '')}|{p.dia}")
    if not lista or rng.random() * 100 >= AJ("apuro_pct"):
        return None
    return rng.choice(lista)


@registrar
class ConocidosMas(Subsistema):
    nombre = "conocidos_mas"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    def _al_dia(self, dia):
        p = self.p
        if not activo(p):
            return
        for k in p.j.conocidos:
            if isinstance(k, dict) and _n(k.get("debe")) > 0 and _n(k.get("debe_dia")) < dia:
                k["amistad"] = max(0, amistad(k) - AJ.entero("deuda_amistad"))
                if not k.get("debe_aviso"):
                    k["debe_aviso"] = True
                    p.son("movil_vibra", cat="interfaz")
                    p.decir(RC.frase(AJ.lista("frases_deuda"), k, euros=euros(_n(k["debe"]))))


# ====================================================================== el menú de cada conocido
def opcion(p, k):
    """En Tus conocidos: «Más con...», para cada uno."""
    if not activo(p):
        return []
    return [Opcion(tr("Más con {n}: mensajes, regalos, echarle una mano y favores").format(n=k.get("nombre", "")), lambda: menu(p, k),
                   ayuda=tr("Otras formas de cuidar la amistad sin quedar: un mensaje, un regalo a domicilio, ayudarle cuando tiene un apuro, "
                            "o pedirle un favor si ya hay bastante amistad."))]


def menu(p, k):
    app = p.app

    def decir(texto):
        if texto:
            app.decir(texto, True)
        m.refrescar(False)

    def mensaje():
        hoy = k.setdefault("hoy_mas", {})
        if hoy.get("mensaje") == p.dia:
            return decir(tr("Hoy ya le has escrito. Mejor no agobiar."))
        hoy["mensaje"] = p.dia
        p.son("movil", cat="interfaz", vol=0.6)
        sumar(p, k, AJ.entero("mensaje_amistad"))
        p.cambiar_animo(AJ("mensaje_animo"))
        decir(RC.frase(AJ.lista("frases_mensaje"), k))

    def regalos():
        def dar(g):
            def f():
                hoy = k.setdefault("hoy_mas", {})
                if hoy.get("regalo") == p.dia:
                    app.cerrar(mr)
                    return decir(tr("Hoy ya le has mandado un regalo."))
                if not p.pagar_sin_fiar(_n(g.get("precio")) + AJ.entero("envio")):
                    return
                hoy["regalo"] = p.dia
                app.cerrar(mr)
                p.son("regalo", cat="interfaz")
                sumar(p, k, _n(g.get("amistad"), 3))
                decir(RC.frase(AJ.lista("frases_regalo"), k, regalo=g.get("nombre", "")))
            return f
        ops = [Opcion(tr("{regalo}: {precio}, con el envío").format(regalo=str(g.get("nombre", "")).capitalize(), precio=euros(_n(g.get("precio")) + AJ.entero("envio"))), dar(g),
                      ayuda=tr("Se lo llevan a casa. Cuanto mejor el regalo, más os acerca. Un regalo al día."))
               for g in RC.datos(p, "regalos_conocidos")]
        mr = Menu(app, tr("Qué le mandas a {n}").format(n=k.get("nombre", "")), ops + [Opcion(tr("Volver"), lambda: app.cerrar(mr))])
        app.abrir(mr)

    def ayudar():
        hoy = k.setdefault("hoy_mas", {})
        if hoy.get("ayuda") == p.dia:
            return decir(tr("Hoy ya le has echado una mano."))
        a = apuro(p, k)
        if a is None:
            return decir(RC.frase(AJ.lista("frases_sin_apuro"), k))
        if p.mision:
            return decir(tr("Estás en mitad de una misión. Mejor cuando acabes."))
        if k.get("mapa") and k["mapa"] != getattr(p.mundo, "id", None):
            nombre = p.mapas[k["mapa"]].nombre if k["mapa"] in getattr(p, "mapas", {}) else tr("su localidad")
            return decir(tr("{n} vive en {v}: para echarle una mano tienes que estar allí.").format(n=k.get("nombre", ""), v=nombre))
        hoy["ayuda"] = p.dia
        p.son("herramienta_banco", cat="interfaz", vol=0.6)
        sumar(p, k, _n(a.get("amistad"), 8))
        p.cambiar_animo(_n(a.get("animo"), 2))
        horas = max(0, _n(a.get("horas"), 1))
        texto = RC.frase(AJ.lista("frases_ayuda"), k, apuro=a.get("texto", ""))
        if horas:
            p.pasar_horas(horas)
        decir(texto)

    def favor(fv):
        def f():
            if amistad(k) < _n(fv.get("amistad_minima")):
                return decir(RC.frase(AJ.lista("frases_favor_poca"), k))
            if _n(k.get("favor_dia"), -999) + AJ.entero("favor_espera_dias") > p.dia and _n(fv.get("coste")):
                return decir(RC.frase(AJ.lista("frases_favor_pronto"), k))
            efecto = fv.get("efecto")
            valor = _n(fv.get("valor"))
            j = p.j
            if efecto == "rumor":
                hoy = k.setdefault("hoy_mas", {})
                if hoy.get("rumor") == p.dia:
                    return decir(tr("{n} ya te ha contado hoy lo que sabía.").format(n=k.get("nombre", "")))
                hoy["rumor"] = p.dia
                texto = f"{k.get('nombre', '')}: {p.rumor()}"
            elif efecto == "dinero":
                if _n(k.get("debe")) > 0:
                    return decir(tr("Aún le debes lo de la otra vez. Primero devuélveselo."))
                j.dinero += valor
                k["debe"], k["debe_dia"], k["debe_aviso"] = valor, p.dia + AJ.entero("deuda_dias"), False
                p.son("dinero", cat="interfaz")
                texto = tr("{n} te presta {euros}. Tienes {d} días para devolvérselo.").format(n=k.get("nombre", ""), euros=euros(valor), d=AJ.entero("deuda_dias"))
            elif efecto == "ciudadania":
                p.cambiar_ciudadania(valor)
                texto = tr("{n} habla bien de ti a quien quiera escucharle. Los vecinos te miran un poco mejor.").format(n=k.get("nombre", ""))
            elif efecto == "busqueda":
                if not j.estrellas and j.puntos_busqueda <= 0:
                    return decir(tr("Ahora mismo no te busca nadie. Guárdate ese favor."))
                j.puntos_busqueda = max(0, j.puntos_busqueda - valor)
                p.son("estrella_baja", cat="interfaz")
                texto = tr("{n} jura a la policía que estabais juntos. Te buscan con menos ganas.").format(n=k.get("nombre", ""))
            else:
                return
            if _n(fv.get("coste")):
                k["favor_dia"] = p.dia
                sumar(p, k, -_n(fv.get("coste")))
            decir(texto)
        return f

    def devolver():
        debe = _n(k.get("debe"))
        if debe <= 0 or not p.pagar_sin_fiar(debe):
            return
        k["debe"], k["debe_aviso"] = 0, False
        sumar(p, k, AJ.entero("devolver_amistad"))
        decir(RC.frase(AJ.lista("frases_devuelve"), k, euros=euros(debe)))

    def ops():
        lista = [Opcion(lambda: tr("{n}: amistad {a} de 100").format(n=k.get("nombre", ""), a=amistad(k))
                        + (tr(". Le debes {euros}").format(euros=euros(_n(k.get("debe")))) if _n(k.get("debe")) > 0 else ""),
                        ayuda=tr("Cuanta más amistad, más favores le puedes pedir. Los mensajes, los regalos, las quedadas y echarle una mano la suben."))]
        lista += [Opcion(tr("Mandarle un mensaje"), mensaje, ayuda=tr("Un mensaje sin motivo, para saber de su vida. Acerca un poco. Uno al día.")),
                  Opcion(tr("Mandarle un regalo a domicilio"), regalos, ayuda=tr("Eliges el regalo; pagas también el envío. Uno al día.")),
                  Opcion(tr("Ofrecerle tu ayuda"), ayudar,
                         ayuda=tr("Algunos días tiene un apuro: si estás en su localidad, le echas una mano unas horas y os hacéis mucho más amigos. Una vez al día."))]
        if _n(k.get("debe")) > 0:
            lista.append(Opcion(tr("Devolverle lo que te prestó: {euros}").format(euros=euros(_n(k["debe"]))), devolver,
                                ayuda=tr("Le devuelves el préstamo. A tiempo, os acerca; si se pasa el plazo, cada día que pasa la amistad se resiente.")))
        for fv in RC.datos(p, "favores_conocidos"):
            lista.append(Opcion(tr("{favor}, con amistad {a}").format(favor=fv.get("nombre", ""), a=_n(fv.get("amistad_minima"))), favor(fv),
                                ayuda=RC.frase([fv.get("ayuda") or tr("Un favor de amigo.")], k) + " "
                                + (tr("Gasta {c} de amistad y hay que dejar pasar unos días antes de pedirle otro.").format(c=_n(fv.get("coste"))) if _n(fv.get("coste"))
                                   else tr("No gasta amistad."))))
        return lista + [Opcion(tr("Volver"), lambda: app.cerrar(m))]
    m = Menu(app, tr("Más con {n}").format(n=k.get("nombre", "")), ops)
    app.abrir(m)


def opciones(si_no):
    """La opción, en Vida, reputación y consecuencias (menus_opciones.py)."""
    return [si_no("conocidos_mas", tr("Más formas de tratar a tus conocidos"),
                  tr("Con sí, que es lo de serie, en el móvil, en Tus conocidos, cada uno tiene «Más con...»: mandarle un mensaje, un regalo a domicilio, "
                     "ofrecerle tu ayuda cuando tiene un apuro (una mudanza, el coche, unos papeles) y pedirle favores según vuestra amistad: lo que se "
                     "cuenta por ahí, dinero prestado que hay que devolver, que hable bien de ti o que te cubra ante la policía. Con no, a tus conocidos "
                     "solo se les llama y se queda con ellos, como antes."))]
