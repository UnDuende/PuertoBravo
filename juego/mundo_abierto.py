"""El mundo que se abre, el guardado por tiempo, «mientras no estabas» y la ficha de los mods (1.8.5, del estudio de otros
juegos accesibles). Opciones «mundo_se_abre», «autoguardado_minutos» y «mientras_no_estabas» (Opciones, Partidas
guardadas; y El tiempo, las noticias y las fiestas).

- El mundo se abre poco a poco (desactivado de serie): algunas localidades se abren al cumplir algo (tener barco,
  haber completado misiones, tener dinero). Al intentar ir a una cerrada, se dice qué falta; al abrirse, se anuncia.
- Guardar cada pocos minutos de juego, sin hacer nada (si el modo de guardar de Opciones lo deja).
- Mientras no estabas (desactivado de serie): al volver a una partida tras días sin jugar, tus negocios han dado algo,
  con un tope de días, como en un servidor.
- La ficha de un mod («info») puede decir qué otros mods necesita («requiere»), con cuáles choca («incompatible»), por su
  identificador fijo o por el nombre de su archivo (ficha_mod.py), y desde qué versión del juego vale («juego_min»). Si no se cumple, el mod no se carga y se dice por qué, como los demás errores
  de los mods.

Subsistema p.sis.mundo_abierto; el estado en j.mundo_abierto (estado_evolucion.py). Los números, lo que abre cada
localidad y las frases, en los datos (evolucion.json, secciones mundo_abierto y aperturas) y en el editor.
"""
import time

from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar
from . import menus_partidas

AJ = Ajustes("mundo_abierto", {"fuera_dias_max": 3, "fuera_pct": 50, "fuera_horas_min": 48}, {
    "frases_cerrada": [tr("Aún no puedes ir a {mapa}: {falta}.")],
    "frases_abierta": [tr("Se ha abierto {mapa}: ya puedes ir.")],
    "frases_fuera": [tr("Mientras no estabas, tus negocios han dado {euros} euros.")],
})

APERTURAS_SERIE = [
    {"id": "isla_tortuga", "mapa": "isla_tortuga", "requiere": "barco", "n": 1, "texto": tr("hace falta tener un barco")},
    {"id": "plataforma", "mapa": "plataforma", "requiere": "misiones", "n": 15, "texto": tr("hace falta haber completado {n} misiones")},
    {"id": "san_lucero", "mapa": "san_lucero", "requiere": "dinero", "n": 20000, "texto": tr("hace falta tener {n} euros")},
]
_DATOS = {"aperturas": [dict(x) for x in APERTURAS_SERIE]}


def configurar(d):
    v = [x for x in d.get("aperturas", []) if isinstance(x, dict) and x.get("mapa")]
    _DATOS["aperturas"] = v or [dict(x) for x in APERTURAS_SERIE]


def _version(texto):
    try:
        return tuple(int(x) for x in str(texto).strip().split("."))
    except ValueError:
        return ()


FORMATO_MODS = 2          # la versión del formato de los mods: 1 hasta la 1.8.5, 2 desde la 1.8.6 (reglas del mundo, issue 146)


def problema_mod(mod, nombre, presentes, version, ids=()):
    """Lo que falla en la ficha de un mod, o vacío (mundo.cargar_datos). presentes: los nombres de los mods de la carpeta;
    ids: sus identificadores (el «id» de su ficha, o el nombre del archivo: ficha_mod.py). «requiere» e «incompatible» valen
    con cualquiera de los dos."""
    info = mod.get("info") if isinstance(mod, dict) else None
    if not isinstance(info, dict):
        return ""
    bases = {n.rsplit(".", 1)[0].lower() for n in presentes} | {str(i).lower() for i in ids}
    try:
        formato = int(info.get("formato", 1) or 1)
    except (TypeError, ValueError):
        formato = 1
    if formato > FORMATO_MODS:
        return tr("{nombre} está hecho con un formato de mods más nuevo ({f}) que el de este juego ({t}): actualiza el juego para usarlo.").format(nombre=nombre, f=formato, t=FORMATO_MODS)
    minimo = info.get("juego_min")
    if minimo and _version(minimo) and _version(version) and _version(version) < _version(minimo):
        return tr("{nombre} necesita la versión {v} del juego o una más nueva, y tienes la {t}: no se ha cargado.").format(nombre=nombre, v=minimo, t=version)
    falta = [str(r) for r in (info.get("requiere") or []) if str(r).lower() not in bases]
    if falta:
        return tr("{nombre} necesita estos mods, que no tienes: {lista}. No se ha cargado.").format(nombre=nombre, lista=", ".join(falta))
    choca = [str(r) for r in (info.get("incompatible") or []) if str(r).lower() in bases]
    if choca:
        return tr("{nombre} no se lleva bien con {lista}: no se ha cargado. Quita uno de los dos.").format(nombre=nombre, lista=", ".join(choca))
    return ""


def _cfg(p, k, serie):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


@registrar
class MundoAbierto(Subsistema):
    nombre = "mundo_abierto"

    def __init__(self, p):
        super().__init__(p)
        self._t_guardar = None

    def conectar(self, eventos):
        eventos.escuchar("tiempo", self._al_tiempo)
        eventos.escuchar("dia_nuevo", self._al_dia)

    # ------------------------------------------------------------------ lo que se abre
    def _cumple(self, a):
        p = self.p
        req, n = a.get("requiere"), int(a.get("n", 1) or 1)
        if req == "barco":                       # amarrado, o el que llevas: tuyo, alquilado, robado o el de una misión
            v = p.j.veh
            return bool(p.j.barcos or p.j.barco_actual or (v is not None and v.modelo.get("barco")))
        if req == "misiones":
            return len(getattr(p, "completadas", []) or []) >= n
        if req == "dinero":
            return p.j.dinero + p.j.banco >= n
        return True

    def cerrada(self, mapa):
        """Por qué no se puede ir a esa localidad, o vacío (viajes entre localidades)."""
        p = self.p
        if not _cfg(p, "mundo_se_abre", False) or p.en_servidor or mapa in self.j.mundo_abierto.abiertas:
            return ""
        a = next((x for x in _DATOS["aperturas"] if x.get("mapa") == mapa), None)
        if a is None or self._cumple(a) or self._lo_pide_la_mision(mapa):
            return ""
        nombre = getattr((getattr(p, "mapas", {}) or {}).get(mapa), "nombre", mapa)
        return AJ.frase("frases_cerrada", mapa=nombre, falta=str(a.get("texto", "")).format(n=a.get("n", 1)))

    def _lo_pide_la_mision(self, mapa):
        """Adonde manda la misión en curso está siempre abierto: si no, no se podría acabar."""
        m = self.p.mision
        if not m:
            return False
        pasos, k = m["def"].get("pasos") or [], m.get("paso", -1)
        lugar = self.p.lug(pasos[k].get("lugar")) if 0 <= k < len(pasos) else None
        return lugar is not None and lugar.mapa == mapa

    def llegar(self, mapa):
        """Llegas a una localidad cerrada cumpliendo lo que pide (en barco, a Isla Tortuga): queda abierta, y lo sigue
        estando aunque al bajar a tierra ya no lleves el barco."""
        st = self.j.mundo_abierto
        if _cfg(self.p, "mundo_se_abre", False) and not self.p.en_servidor and mapa not in st.abiertas and not self.cerrada(mapa):
            st.abiertas.append(mapa)

    def _al_dia(self, dia):
        p, st = self.p, self.j.mundo_abierto
        if not _cfg(p, "mundo_se_abre", False) or p.en_servidor:
            return
        for a in _DATOS["aperturas"]:
            if a["mapa"] not in st.abiertas and self._cumple(a):
                st.abiertas.append(a["mapa"])
                nombre = getattr((getattr(p, "mapas", {}) or {}).get(a["mapa"]), "nombre", a["mapa"])
                p.son("logro", cat="interfaz")
                p.decir(AJ.frase("frases_abierta", mapa=nombre))

    # ------------------------------------------------------------------ guardar cada poco
    def _al_tiempo(self, minutos, dt=0.0):
        p = self.p
        cada = _cfg(p, "autoguardado_minutos", "no")
        if cada in ("no", None, 0) or p.en_servidor or p.mision:
            self._t_guardar = None
            return
        try:
            seg = float(cada) * 60.0
        except (TypeError, ValueError):
            return
        if self._t_guardar is None:
            self._t_guardar = seg
        self._t_guardar -= dt
        if self._t_guardar <= 0 and p.app.pila and p.app.pila[-1] is p:
            self._t_guardar = seg
            menus_partidas.autoguardar(p)

    # ------------------------------------------------------------------ mientras no estabas
    def al_cargar(self, momento):
        """Al cargar una partida guardada hace tiempo: tus negocios dan lo de unos días (partida.cargar_dict). momento es
        cuándo se guardó, en segundos de reloj."""
        p = self.p
        if not _cfg(p, "mientras_no_estabas", False) or p.en_servidor or not momento:
            return
        horas = (time.time() - float(momento)) / 3600.0
        if horas < AJ("fuera_horas_min"):
            return
        dias = min(AJ.entero("fuera_dias_max"), int(horas // 24))
        total = 0
        for lid in p.j.propiedades:
            l = p.lugares.get(lid)
            if l is not None and l.tipo == "negocio":
                total += int(p.ingreso_negocio(l) * dias * AJ("fuera_pct") / 100.0)
        if total > 0:
            p.j.banco += total
            p.decir(AJ.frase("frases_fuera", euros=total))


def opciones(lista_p, si_no):
    return [
        si_no("mundo_se_abre", tr("El mundo se abre poco a poco"),
              tr("Con sí, algunas localidades se abren al cumplir algo: Isla Tortuga al tener un barco, la plataforma al haber hecho bastantes misiones, San Lucero "
                 "al tener dinero ahorrado. Al intentar ir antes, se dice qué falta; al abrirse, se anuncia. Con no, que es lo de serie, todo está abierto desde el "
                 "principio, como siempre. En un servidor en línea no cuenta.")),
        lista_p("autoguardado_minutos", tr("Guardar solo cada poco"),
                {"no": tr("no"), "10": tr("cada 10 minutos"), "20": tr("cada 20 minutos"), "30": tr("cada 30 minutos")},
                tr("Guarda la partida sola cada tantos minutos de juego, fuera de las misiones y si el modo de guardar lo deja. Con no, que es lo de serie, solo se "
                   "guarda al acabar las misiones y cuando tú quieras, como siempre.")),
        si_no("mientras_no_estabas", tr("Mientras no estabas, tus negocios siguen"),
              tr("Con sí, al volver a una partida tras días sin jugar, tus negocios han dado la mitad de lo de cada día, hasta tres días, y se ingresa en el banco. "
                 "Con no, que es lo de serie, el mundo se para cuando cierras el juego.")),
    ]
