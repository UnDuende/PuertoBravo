"""Las reglas del mundo, en los datos: «cuándo, si, qué pasa» (1.8.6, issues 146, 147 y 148).

Una regla dice cuándo se mira (uno de los eventos públicos del vigía, vigia.EVENTOS, o uno que lance otra regla), si se cumple
lo que pide (condiciones que solo miran la partida) y qué pasa entonces (efectos de una lista cerrada). Con una probabilidad,
una espera de días entre una vez y otra, una sola vez si se quiere, y un retraso en minutos de juego. Así un mod, o los datos
de serie, cambian cómo se comporta el mundo sin escribir código: «si llueve, vas en moto y es de noche, avisa de que el
suelo resbala»; «si te detienen con un barrio tuyo, tu banda se queda sin jefe un día».

Una regla puede lanzar un evento propio («evento», en sus efectos), y otra escucharlo: así se encadenan, como fichas de
dominó, hasta tres saltos como mucho.

No hay scripts ni nada que toque archivos, la red o las partidas: las condiciones solo leen y los efectos son los de EFECTOS.
Las reglas están en evolucion.json (sección reglas) y en los mods, y se editan con el editor. Opción «Reglas del mundo»
(Opciones, Vida, reputación y consecuencias): sí o no. Subsistema p.sis.reglas; lo que llevan, en j.reglas_mundo.
"""
import random

from . import contenido, contenido_techos, genero
from .i18n import tr
from .subsistemas import Subsistema, registrar
from . import ocio
from .motos import dos_ruedas

# Lo que se puede mirar en una condición: «que», y si hace falta, «op» (>=, <=, ==, !=, >, <) y «valor».
CONDICIONES = {
    "hora": tr("la hora (0 a 23)"), "estacion": tr("la estación"), "dia_semana": tr("el día de la semana (1 lunes a 7 domingo)"),
    "llueve": tr("si llueve"), "noche": tr("si es de noche"), "mapa": tr("la localidad"), "lugar": tr("el sitio donde estás"),
    "tipo_lugar": tr("el tipo de sitio"), "dinero": tr("el dinero que llevas"), "banco": tr("el dinero del banco"),
    "estrellas": tr("la búsqueda de la policía"), "fama": tr("tu fama en la calle"), "prestigio": tr("tu prestigio"),
    "animo": tr("tu ánimo"), "salud": tr("tu salud"), "en_vehiculo": tr("si vas en un vehículo"), "modelo": tr("el modelo del vehículo"),
    "dos_ruedas": tr("si vas en moto, bici o scooter"), "banda": tr("la gente de tu banda"), "barrios": tr("los barrios tuyos"),
    "pareja": tr("si tienes pareja"), "hijos": tr("los hijos que tienes"), "enfermo": tr("si estás malo"), "marca": tr("una marca que puso otra regla"),
    "stat": tr("una estadística de la partida (en «dato» su nombre)"), "opcion": tr("una opción (en «dato» su nombre)"),
    "rep_banda": tr("cómo te llevas con una banda, de -100 a 100 (en «dato» su nombre)"), "confianza_barrio": tr("lo que confían en ti en el barrio donde estás"),
    "comunidad": tr("lo que cuenta contigo la comunidad, de 0 a 100, con ese estilo de juego"), "fase": tr("la fase de un suceso por fases, desde 1; 0 si no está pasando (en «dato» su identificador)"),
    "azar": tr("una tirada, por ciento"), "dato": tr("un dato del evento (en «dato» su nombre)"), "dia": tr("el día de la partida"),
}
# Lo que puede hacer un efecto: «que», y «valor» o «texto».
EFECTOS = {
    "decir": tr("decir un texto"), "sonido": tr("hacer sonar un sonido"), "notificar": tr("mandar un aviso al móvil"), "pedir_fiesta": tr("tu pareja te pide ir juntos a la fiesta de ahora, y se puede contestar"),
    "dinero": tr("dar o quitar dinero de lo que llevas"), "banco": tr("dar o quitar dinero del banco"), "animo": tr("subir o bajar el ánimo"),
    "prestigio": tr("subir o bajar el prestigio"), "fama": tr("subir o bajar la fama en la calle"), "salud": tr("subir o bajar la salud"),
    "busqueda": tr("subir o bajar la búsqueda de la policía"), "marca": tr("poner una marca (valor: lo que vale; vacío la quita)"),
    "evento": tr("lanzar un evento propio, que otra regla puede escuchar"), "gps": tr("marcar un sitio en el GPS"),
    "enfermar": tr("ponerte malo de una enfermedad"), "stat": tr("sumar a una estadística"),
    "rep_banda": tr("llevarte mejor o peor con una banda (en «dato» su nombre)"), "confianza_barrio": tr("que confíen más o menos en ti en el barrio donde estás"),
    "comunidad": tr("que cuente como echar una mano a la comunidad, con ese estilo de juego"),
    "suceso": tr("empezar un suceso por fases"), "acaba_suceso": tr("acabar un suceso por fases"), "llover": tr("que empiece a llover"),
    "hambre": tr("subir o bajar el hambre"), "sed": tr("subir o bajar la sed"), "sueno": tr("subir o bajar el sueño"),
}
_OPS = {">=": lambda a, b: a >= b, "<=": lambda a, b: a <= b, "==": lambda a, b: a == b, "!=": lambda a, b: a != b,
        ">": lambda a, b: a > b, "<": lambda a, b: a < b}
_AZAR = random.Random()                                         # sus tiradas no tocan el azar del resto del juego
_DATOS = {"reglas": []}
SALTOS_MAX = 3


def configurar(d):
    _DATOS["reglas"] = [r for r in d.get("reglas", []) if isinstance(r, dict) and r.get("id") and r.get("cuando")]


def reglas():
    return _DATOS["reglas"]


def _num(v, serie=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return serie


def _cfg(p, k, serie):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


@registrar
class Reglas(Subsistema):
    nombre = "reglas"

    def conectar(self, eventos):
        eventos.escuchar("evento", self._al_evento)
        eventos.escuchar("tiempo", self._al_tiempo)
        self._saltos = 0
        self._tope = None                                        # lo que aún puede dar la acción de un sitio que se está haciendo (acciones_lugar.py)

    def activo(self):
        return _cfg(self.p, "reglas_mundo", True) is not False and bool(reglas())

    def st(self):
        return self.j.reglas_mundo

    # ------------------------------------------------------------------ mirar
    def valor(self, que, dato, datos):
        """Lo que vale ahora lo que pide una condición."""
        p, j = self.p, self.p.j
        hora = int(p.reloj // 60) % 24
        if que == "hora":
            return hora
        if que == "estacion":
            return {"otoño": "otono"}.get(ocio.estacion(p)[0], ocio.estacion(p)[0])
        if que == "dia_semana":
            return (int(p.dia) - 1) % 7 + 1
        if que == "llueve":
            return bool(getattr(p, "lluvia", False))
        if que == "noche":
            return hora >= 21 or hora < 7
        if que == "mapa":
            return getattr(p.mundo, "id", "")
        l = p.lugar_cercano(12) if que in ("lugar", "tipo_lugar") and hasattr(p, "lugar_cercano") else None
        if que == "lugar":
            return getattr(l, "id", "")
        if que == "tipo_lugar":
            return getattr(l, "tipo", "")
        simples = {"dinero": lambda: j.dinero, "banco": lambda: j.banco, "estrellas": lambda: j.estrellas, "fama": lambda: j.reputacion,
                   "prestigio": lambda: j.ciudadania, "animo": lambda: j.animo, "salud": lambda: j.salud, "en_vehiculo": lambda: j.veh is not None,
                   "modelo": lambda: (j.veh.modelo or {}).get("id") if j.veh else "", "banda": lambda: j.banda, "barrios": lambda: len(j.territorios or []),
                   "pareja": lambda: bool(j.pareja) and p.vida_sentimental(),
                   "hijos": lambda: len((j.familia or {}).get("hijos") or []) if p.cfg["perfil_juego"] != "accion" else 0, "dia": lambda: p.dia,
                   "enfermo": lambda: bool((getattr(j, "salud_vida", None) and j.salud_vida.enferma) or False),
                   "dos_ruedas": lambda: bool(j.veh is not None and dos_ruedas(j.veh.modelo))}
        if que in simples:
            try:
                return simples[que]()
            except (AttributeError, TypeError, KeyError):
                return None
        if que == "marca":
            return self.st().marcas.get(str(dato))
        if que == "rep_banda":
            return p.rep_banda(str(dato or ""))
        if que == "confianza_barrio":
            return p.sis.emergencias.confianza_aqui()[0]
        if que == "comunidad":
            return float(j.estilos.comunidad)
        if que == "fase":
            return p.sis.fases.fase(dato)
        if que == "stat":
            return j.stats.get(str(dato), 0)
        if que == "opcion":
            return _cfg(p, str(dato), None)
        if que == "dato":
            return (datos or {}).get(str(dato))
        return None

    def cumple(self, c, datos=None, azar=_AZAR):
        que = c.get("que")
        if que == "azar":
            return azar.random() * 100 < _num(c.get("valor"), 0)
        v = self.valor(que, c.get("dato"), datos)
        op = c.get("op") or "=="
        objetivo = c.get("valor")
        if isinstance(v, bool):
            objetivo = str(objetivo).lower() in ("1", "true", "si", "sí") if not isinstance(objetivo, bool) else objetivo
        elif isinstance(v, (int, float)) and not isinstance(v, bool):
            objetivo = _num(objetivo, 0)
        elif v is None:
            v = ""
            objetivo = "" if objetivo is None else str(objetivo)
        else:
            v, objetivo = str(v), str(objetivo)
        try:
            return bool(_OPS.get(op, _OPS["=="])(v, objetivo))
        except TypeError:
            return False

    # ------------------------------------------------------------------ hacer
    def _topar(self, n):
        """El dinero que se da de verdad: en la acción de un sitio, lo que quede de su tope."""
        if self._tope is None or n <= 0:
            return n
        n = min(n, self._tope)
        self._tope -= n
        return n

    def hacer_con_tope(self, efectos, tope, datos):
        """Hace los efectos de la acción de un sitio y lanza su evento, sin dar más dinero que el tope entre todo. Devuelve lo dado."""
        self._tope = tope
        try:
            self.hacer(efectos)
            self.p.eventos.emitir("evento", cual="accion_lugar", datos=datos)
            return int(tope - self._tope)
        finally:
            self._tope = None

    def hacer(self, efectos):
        p, j = self.p, self.p.j
        for e in efectos or []:
            que, v = e.get("que"), e.get("valor")
            texto = genero.resolver(str(e.get("texto") or ""))   # [o|a], con quien juega
            n = _num(v, 0)
            if que == "decir" and texto:
                p.decir(texto)
            elif que == "sonido" and v:
                p.son(str(v), cat="interfaz")
            elif que == "notificar" and texto:
                p.son("movil", cat="interfaz", vol=0.6)
                p.decir(texto)
            elif que == "pedir_fiesta" and texto:
                p.sis.avisador.avisar(texto, "contestar" if p.sis.por_contestar.pedir_fiesta() else "normal")
            elif que == "dinero":
                n = self._topar(n)
                contenido.ingreso(p, "reglas", n)                 # en un servidor con las reglas en privado, se justifica
                j.dinero = max(0, int(j.dinero + n))
            elif que == "banco":
                n = self._topar(n)
                contenido.ingreso(p, "reglas", n)
                j.banco = int(j.banco + n)
            elif que == "animo" and hasattr(p, "cambiar_animo"):
                p.cambiar_animo(n)
            elif que == "prestigio" and hasattr(p, "cambiar_ciudadania"):
                p.cambiar_ciudadania(n)
            elif que == "fama" and hasattr(p, "cambiar_reputacion"):
                p.cambiar_reputacion(n)
            elif que == "salud":
                j.salud = max(1.0, min(float(j.salud_max), float(j.salud) + n))
            elif que == "busqueda":
                j.estrellas = max(0, min(5, int(j.estrellas or 0) + int(n)))
            elif que == "marca":
                if v in (None, ""):
                    self.st().marcas.pop(texto or str(e.get("dato") or ""), None)
                else:
                    self.st().marcas[texto or str(e.get("dato") or "")] = v
            elif que == "evento" and texto and self._saltos < SALTOS_MAX:
                self._saltos += 1
                try:
                    p.eventos.emitir("evento", cual=texto, datos={})
                finally:
                    self._saltos -= 1
            elif que == "gps" and v and v in p.lugares:
                p.gps_a_lugar(p.lugares[v], callar=True)
            elif que == "enfermar" and v and hasattr(p.sis, "salud"):
                p.sis.salud.enfermar(str(v))
            elif que == "rep_banda" and e.get("dato"):
                p.cambiar_rep_banda(str(e["dato"]), n)
            elif que == "confianza_barrio":
                p.sis.emergencias._confianza(dict(p.cm_barrio() or {}, mapa=p.mundo.id), n)
            elif que == "comunidad":
                p.sis.estilos.al_ayudar()
            elif que == "suceso" and v:
                p.sis.fases.empezar(v)
            elif que == "acaba_suceso" and v:
                p.sis.fases.acabar(v)
            elif que == "llover":
                p.sis.fases.llover()
            elif que in ("hambre", "sed", "sueno"):
                setattr(j, que, max(0.0, min(100.0, float(getattr(j, que)) + n)))
            elif que == "stat" and e.get("dato"):
                j.stats[str(e["dato"])] = j.stats.get(str(e["dato"]), 0) + n

    # ------------------------------------------------------------------ cuándo
    def _al_evento(self, cual, datos=None, azar=_AZAR):
        if not self.activo() or not contenido.permite(self.p, "reglas"):
            return
        p, st = self.p, self.st()
        servidor = getattr(p, "en_servidor", False)
        comunes = contenido_techos.anunciables(reglas()) if contenido.comun(p, "reglas") else ()
        for r in reglas():
            if r.get("cuando") != cual:
                continue
            rid = str(r["id"])
            if rid in comunes:                                   # la anuncia el servidor a todos a la vez (contenido en línea)
                continue
            if servidor:                                         # en un servidor, el azar de cada regla sale de la semilla de todos
                azar = random.Random("%s:%s:%s:%s" % (p.j.semilla, p.dia, rid, int(p.reloj // 60)))
            if r.get("una_vez") and st.veces.get(rid):
                continue
            espera = int(_num(r.get("espera_dias"), 0))
            if espera and rid in st.ultima and p.dia - int(st.ultima[rid]) < espera:
                continue
            if r.get("probabilidad") not in (None, "") and azar.random() * 100 >= _num(r.get("probabilidad"), 100):
                continue
            if not all(self.cumple(c, datos, azar) for c in r.get("si") or []):
                continue
            st.veces[rid] = int(st.veces.get(rid, 0)) + 1
            st.ultima[rid] = p.dia
            retraso = int(_num(r.get("retraso_minutos"), 0))
            if retraso > 0:
                st.cola.append({"t": int(p.dia) * 1440 + int(p.reloj % 1440) + retraso, "regla": rid})
            else:
                self.hacer(r.get("hacer"))

    def _al_tiempo(self, minutos, dt=0.0):
        st = self.st()
        if not st.cola:
            return
        ahora = int(self.p.dia) * 1440 + int(self.p.reloj % 1440)
        listos = [x for x in st.cola if int(x.get("t", 0)) <= ahora]
        if not listos:
            return
        st.cola = [x for x in st.cola if x not in listos]
        for x in listos:
            r = next((r for r in reglas() if str(r["id"]) == x.get("regla")), None)
            if r is not None:
                self.hacer(r.get("hacer"))


def opciones(si_no):
    return [si_no("reglas_mundo", tr("Reglas del mundo"),
                  tr("Con sí, que es lo de serie, valen las reglas del mundo de los datos y de los mods: lo que pasa cuando se cumple algo, como que con lluvia y "
                     "de noche en moto el suelo resbale. Se escriben en el editor de mods, sin código. Con no, ninguna regla hace nada."))]
