"""Amistades sin dramas (propuesta en GitHub).

Una salida con una amistad no es un ligue, y tu pareja lo distingue:

- Es una amistad quien no te atrae (Opciones, Me atraen) y quien te atrae pero con quien has dejado claro que solo sois
  amigos (en su ficha de Vida social: «Dejar claro que solo sois amigos»; se puede deshacer). Con una amistad no hay besos,
  bailes agarrados, noches ni pedirle que sea tu pareja: las citas son salidas de amigos.
- Los celos de tu pareja, con la opción «Celos de tu pareja»: con normales, lo de serie, una salida de amigos casi nunca
  le preocupa (una de cada cinco veces cuenta como una cita, y aun así tiene que enterarse); con solo si ligas, nunca; con
  nunca, no se pone celosa por nada, tampoco por un ligue o una noche. Los besos, los bailes, las noches y el club son
  siempre ligue.
- Planes de amigos con tus conocidos, desde el móvil (Tus conocidos, en cada uno): dar un paseo, el cine, el gimnasio,
  comer juntos, los bolos, el fútbol en un bar, salir a bailar en grupo o invitarle a cenar a casa. Uno al día con cada
  uno, en su localidad; cuesta lo suyo, lleva su tiempo y sube la amistad y el ánimo. Con la opción «Planes de amigos con
  tus conocidos». Nada de esto da celos.

Igual para protagonistas hombres y mujeres y para parejas de cualquier sexo. Los números, las frases y los planes, en
data/datos/relaciones.json (secciones ajuste_amistades y planes_amigos), editables en el editor de mods. Subsistema
p.sis.amistades; lo suyo, en cada relación (solo_amigos) y en cada conocido (hoy_amigos). Los planes, solo sin conexión;
los celos y las amistades valen también en un servidor.
"""
import random

from . import relaciones_comun as RC
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Dialogo, Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("ajuste_amistades", {
    "amistad_celos_pct": 20,
}, {
    "frases_solo_amigos": [tr("Le dejas claro a {n} que lo vuestro es amistad. {n} sonríe: «Me parece perfecto. Así es más fácil.»")],
    "frases_otros_ojos": [tr("Le dices a {n} que a lo mejor lo vuestro no es solo amistad. Se queda pensándolo, sin prisa.")],
    "frases_plan_hecho": [tr("Hoy ya habéis hecho un plan. {n} tiene sus cosas: mejor otro día.")],
    "frases_plan_lejos": [tr("{n} vive en {v}: para hacer un plan juntos tenéis que estar en la misma localidad.")],
    "frases_plan_casa": [tr("Para invitarle a casa necesitas una casa tuya en esta localidad.")],
    "frases_plan_fin": [tr("Al despediros, {n} te dice que a ver cuándo repetís.")],
}, cero=("amistad_celos_pct",))

CELOS = ("normales", "solo_ligue", "nunca")

# Los planes de serie, por si faltan en los datos: uno, para que el menú nunca esté vacío.
_PLANES_SERIE = [{"id": "paseo", "nombre": tr("Dar un paseo"), "precio": 0, "horas": 1, "amistad": 5, "animo": 3, "sonido": "cita",
                  "escenas": [tr("Dais una vuelta sin rumbo y {n} te cuenta cómo le va la semana.")]}]


def celos_grado(p):
    v = p.cfg["celos_pareja"]
    return v if v in CELOS else "normales"


def sin_celos(p):
    """¿Tu pareja no se pone celosa por nada? (Opciones, Celos de tu pareja, en nunca)."""
    return celos_grado(p) == "nunca"


def planes_activos(p):
    return bool(p.cfg["planes_amigos"]) and not getattr(p, "en_servidor", False)


def planes(p):
    return RC.datos(p, "planes_amigos") or [dict(x) for x in _PLANES_SERIE]


def _n(v, defecto=0):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return defecto


@registrar
class Amistades(Subsistema):
    nombre = "amistades"

    # ------------------------------------------------------------------ amistad o ligue
    def solo_amigos(self, pid):
        r = self.j.relaciones.get(pid) if pid else None
        return bool(isinstance(r, dict) and r.get("solo_amigos"))

    def es_amistad(self, pid):
        """¿Esta persona de tu vida social es una amistad? Quien no te atrae, o con quien has dejado claro que solo sois amigos."""
        p = self.p
        pers = p.persona_social(pid) if pid else None
        if pers is None or pid == self.j.pareja:
            return False
        g = pers.get("genero")
        return self.solo_amigos(pid) or (g in ("h", "m") and not p.me_atrae(g))

    def tipo_celos(self, con_quien, tipo):
        """Lo que ve tu pareja en lo que has hecho con otra persona, con la opción Celos de tu pareja: el mismo `tipo`, «cita»
        si una salida de amigos le llega a preocupar, o None si no le da celos."""
        grado = celos_grado(self.p)
        if grado == "nunca":
            return None
        if tipo == "cita" and self.es_amistad(con_quien):
            if grado == "solo_ligue" or random.random() * 100 >= AJ("amistad_celos_pct"):
                return None
        return tipo

    def opciones_ficha(self, pid, pers, refrescar):
        """En la ficha de alguien que te atrae y no es tu pareja: dejar claro que solo sois amigos, o deshacerlo."""
        p, j = self.p, self.j
        g = pers.get("genero")
        if pid == j.pareja or (j.relaciones.get(pid) or {}).get("sep") or (g in ("h", "m") and not p.me_atrae(g)):
            return []

        def cambiar():
            r = p.relacion(pid)
            if r.get("solo_amigos"):
                r.pop("solo_amigos", None)
                texto = RC.frase(AJ.lista("frases_otros_ojos"), pers)
            else:
                r["solo_amigos"] = True
                texto = RC.frase(AJ.lista("frases_solo_amigos"), pers)
            p.son("afinidad_sube", cat="interfaz", vol=0.5)
            p.app.decir(texto, True)
            refrescar()
        if self.solo_amigos(pid):
            return [Opcion(tr("Solo sois amigos. Intro para dejar la puerta abierta a algo más"), cambiar,
                           ayuda=tr("Mientras seáis solo amigos, vuestras citas son salidas de amigos: tu pareja, si la tienes, casi nunca se pone celosa, o nunca, "
                                    "según la opción Celos de tu pareja. No hay besos, bailes agarrados ni noches. Con Intro, lo vuestro puede volver a ser algo más."))]
        return [Opcion(tr("Dejar claro que solo sois amigos"), cambiar,
                       ayuda=tr("Las citas pasan a ser salidas de amigos, sin ligue: si tienes pareja, casi nunca se pone celosa, o nunca, según la opción Celos de tu pareja. "
                                "Dejan de salir los besos, los bailes agarrados, las noches y pedirle que sea tu pareja. Se puede deshacer cuando quieras."))]

    # ------------------------------------------------------------------ planes de amigos con tus conocidos
    def opcion_conocido(self, k):
        """En Tus conocidos, para cada uno: hacer un plan de amigos."""
        if not planes_activos(self.p):
            return []
        return [Opcion(tr("Hacer un plan de amigos con {n}").format(n=k.get("nombre", "")), lambda: self.menu_planes(k),
                       ayuda=tr("Un paseo, el cine, el gimnasio, comer juntos, los bolos, el fútbol en un bar, salir a bailar en grupo o invitarle a cenar a casa. "
                                "Uno al día, en su localidad. Sube la amistad y el ánimo, y a tu pareja no le da celos."))]

    def menu_planes(self, k):
        p = self.p
        app = p.app
        ops = [Opcion(tr("{plan}: {precio}, {horas}").format(plan=pl.get("nombre", ""), precio=euros(_n(pl.get("precio"))) if _n(pl.get("precio")) else tr("gratis"),
                                                         horas=tr("una hora") if _n(pl.get("horas"), 1) == 1 else tr("{h} horas").format(h=_n(pl.get("horas"), 1))),
                      lambda pl=pl: self.hacer_plan(k, pl, m),
                      ayuda=str(pl.get("ayuda") or tr("Un plan de amigos. Cuanto más os guste, más os acerca.")) + (" " + tr("En una casa tuya de esta localidad.") if pl.get("casa") else ""))
               for pl in planes(p)]
        m = Menu(app, tr("Qué plan le propones a {n}").format(n=k.get("nombre", "")), ops + [Opcion(tr("Volver"), lambda: app.cerrar(m))])
        app.abrir(m)

    def _casa_aqui(self):
        p = self.p
        return any(i in p.mundo.lugares and p.mundo.lugares[i].tipo == "casa" for i in self.j.propiedades)

    def hacer_plan(self, k, pl, menu=None):
        """Hace el plan con el conocido `k`. Devuelve True si se ha hecho."""
        p, j = self.p, self.j
        app = p.app
        hoy = k.setdefault("hoy_amigos", {})

        def no(texto):
            app.son("error")
            app.decir(texto, True)
            return False
        if hoy.get("plan") == p.dia:
            return no(RC.frase(AJ.lista("frases_plan_hecho"), k))
        if p.mision or getattr(p, "trabajo", None):
            return no(tr("Termina antes lo que tienes entre manos."))
        if j.estrellas:
            return no(tr("Con la policía detrás, {n} prefiere dejarlo para otro día.").format(n=k.get("nombre", "")))
        if k.get("mapa") and k["mapa"] != getattr(p.mundo, "id", None):
            nombre = p.mapas[k["mapa"]].nombre if k["mapa"] in getattr(p, "mapas", {}) else tr("su localidad")
            return no(RC.frase(AJ.lista("frases_plan_lejos"), k, v=nombre))
        if pl.get("casa") and not self._casa_aqui():
            return no(RC.frase(AJ.lista("frases_plan_casa"), k))
        if _n(pl.get("precio")) and not p.pagar(_n(pl.get("precio"))):
            return False
        hoy["plan"] = p.dia
        k["amistad"] = max(0, min(100, _n(k.get("amistad")) + _n(pl.get("amistad"), 5)))
        k["ultimo"] = p.dia
        j.stats["planes_amigos"] = j.stats.get("planes_amigos", 0) + 1
        horas = max(0, _n(pl.get("horas"), 1))
        if horas:
            p.pasar_horas(horas)
        p.cambiar_animo(_n(pl.get("animo"), 3))
        son = str(pl.get("sonido") or "cita")
        p.son(son if son in getattr(p.mez, "sonidos", {}) else "cita", cat="interfaz", vol=0.7)
        p.son("afinidad_sube", cat="interfaz", vol=0.5)
        if menu is not None and app.pila and app.pila[-1] is menu:
            app.cerrar(menu)
        escenas = [str(e) for e in (pl.get("escenas") or []) if str(e).strip()]
        lineas = [tr("{plan}, con {n}.").format(plan=pl.get("nombre", ""), n=k.get("nombre", ""))]
        if escenas:
            lineas.append(RC.frase([random.choice(escenas)], k))
        lineas.append(RC.frase(AJ.lista("frases_plan_fin"), k) or tr("Os despedís hasta la próxima."))
        lineas.append(tr("Son las {hora}. Amistad {a} de 100.").format(hora=p.hora_txt(), a=_n(k.get("amistad"))))
        app.abrir(Dialogo(app, [(tr("Narrador"), x) for x in lineas if x]))
        return True


def opciones(lista_p, si_no, D):
    """Las opciones, en la sección de la vida sentimental (menus_opciones.py)."""
    return [lista_p("celos_pareja", tr("Celos de tu pareja"),
                    {"normales": tr("normales"), "solo_ligue": tr("solo si ligas"), "nunca": tr("nunca")},
                    tr("Cuándo se pone celosa tu pareja si sales con otra persona. Una amistad es quien no te atrae, según Me atraen, o alguien con quien has dejado "
                       "claro que solo sois amigos, en su ficha de Vida social; con una amistad no hay besos, bailes agarrados ni noches. Con normales, que es lo de serie, "
                       "una salida con una amistad casi nunca le preocupa: una de cada {pct} veces cuenta como una cita, y aun así tiene que enterarse, como dice Cómo se "
                       "entera tu pareja; un beso, un baile, una noche o el club, siempre son ligue. Con solo si ligas, las salidas de amigos nunca le dan celos. Con nunca, "
                       "no se pone celosa por nada, tampoco si ligas. Con tus conocidos nunca hay celos. Igual para cualquier protagonista y pareja.").format(
                        pct=max(1, round(100 / AJ("amistad_celos_pct"))) if AJ("amistad_celos_pct") > 0 else 100),
                    depende=D("adultos", "pareja_familiar", cuando=lambda c: c["adultos"] or c["pareja_familiar"], cadena=False)),
            si_no("planes_amigos", tr("Planes de amigos con tus conocidos"),
                  tr("Con sí, que es lo de serie, en el móvil, en Tus conocidos, cada uno tiene Hacer un plan de amigos: dar un paseo, ir al cine, al gimnasio, comer "
                     "juntos, echar unos bolos, ver el fútbol en un bar, salir a bailar en grupo o invitarle a cenar a una casa tuya. Uno al día con cada uno, estando en "
                     "su localidad; cuesta lo suyo, lleva su tiempo y sube la amistad y tu ánimo. Así se hace círculo sin dramas: a tu pareja no le da celos. Los planes "
                     "están en los datos. Con no, no hay planes de amigos. Solo jugando en solitario: en un servidor en línea no hay."))]
