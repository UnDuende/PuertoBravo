"""El contenido en línea por perfiles, del lado del juego (issues 154 y 155): el subsistema p.sis.contenido.

Lo que decide qué se juega está en contenido.py (permite, motivo...). Aquí, lo que habla con el servidor:

- ingreso(): el dinero de una mecánica privada se justifica al momento ({"t": "cn", "que": "ing"});
- cada hora del juego, y al salir, la liquidación ({"t": "liq"}), con su número, que no se repite, y la firma de la sesión;
  la que no tiene respuesta se guarda en j.contenido y se vuelve a mandar al volver a entrar;
- los negocios propios que compras se apuntan en el libro del servidor;
- las escenas privadas (instancia_abrir, instancia_punto, instancia_cerrar); los golpes grandes y el armero de la banda
  tienen sus mensajes en golpes_red.py y arsenal_red.py;
- la semilla del azar de las tragaperras y de los caballos, y las apuestas a los caballos que acepta el servidor;
- lo que el servidor cuenta: el perfil nuevo, lo liberado, las fiestas y los sucesos comunes;
- lo que arbitra del combate (las heridas, los destrozos y las peleas con las bandas), en contenido_arbitro.py.

Sin conexión, o con un servidor que no sabe de esto, no hace nada. consultar() pregunta a un servidor qué se juega en él sin
entrar.
"""
import hashlib
import hmac
import json
import os
import time

from . import contenido, contenido_arbitro, red, registro
from .enlinea import PUERTO, ClienteServidor, _Lineas
from .i18n import tr, tr_servidor
from .formato import euros
from .subsistemas import Subsistema, registrar

TIPOS_INSTANCIA = {"robo_casa": "robo_casas", "turbio": "trabajos_turbios", "bajos_fondos": "bajos_fondos", "historia": "historias",
                   "joyeria": "joyeria"}


def canonico(m):
    """Lo mismo que servidor/liquidacion.canonico: el texto que se firma."""
    return json.dumps({k: v for k, v in m.items() if k != "mac"}, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def firma_liq(reto, m):
    clave = hashlib.sha256(("puertobravo-liq|" + str(reto or "")).encode("utf-8")).digest()
    return hmac.new(clave, canonico(m).encode("utf-8"), hashlib.sha256).hexdigest()[:16]


@registrar
class ContenidoRed(Subsistema):
    nombre = "contenido"

    def conectar(self, eventos):
        eventos.escuchar("tiempo", self._al_tiempo)
        eventos.escuchar("epoca_cambia", self._al_epoca)
        self._sesion = None           # la conexión con la que se empezó a contar
        self._sid = ""
        self._hora = None
        self._acum = {}               # fuente -> [bruto, gastos, veces] desde la última liquidación
        self._obj = {}
        self._dicho = set()
        self._azar = {}               # máquina -> [sid, semilla, último número de tirada]
        self._azar_pedido = set()
        self.botes = {}
        self.caballo = {}             # la apuesta a los caballos que espera al servidor: {"estado": espera | ok | no, ...}
        self._azar_no = set()         # las máquinas de las que el servidor no da semilla
        self.de = None                # la fuente de la búsqueda que se sube ahora (una escena privada)
        self.fiestas = []
        self.marca = False
        self.retenido = 0

    # ------------------------------------------------------------------ cuándo
    def _red(self):
        r = getattr(self.p, "red", None)
        return r if r is not None and getattr(r, "conectado", False) and getattr(self.p, "en_servidor", False) else None

    def activo(self):
        return contenido.sabe(self.p) and contenido.perfil(self.p) is not None and self._red() is not None

    def con_economia(self):
        return bool((self.p.sv.get("info") or {}).get("economia"))

    def enviar(self, que, **mas):
        r = self._red()
        if r is None:
            return False
        r.enviar(dict(mas, t="cn", que=que))
        return True

    def _al_tiempo(self, minutos, dt=0.0):
        p = self.p
        if not getattr(p, "en_servidor", False):
            self._sesion = None
            return
        if not self.activo():
            return
        clave = (id(p.red), p.sv.get("id"))
        if self._sesion != clave:
            self._empieza(clave)
        hora = int(p.reloj // 60)
        if self._hora is None:
            self._hora = hora
        elif hora != self._hora:
            self._hora = hora
            self.liquidar()
            self._mirar_activos()

    def _empieza(self, clave):
        """Una sesión nueva en el servidor: lo que quedó sin respuesta se vuelve a mandar, firmado con esta sesión."""
        self._sesion = clave
        self._sid = os.urandom(4).hex()
        self._acum, self._obj, self._dicho = {}, {}, set()
        self._azar, self._azar_pedido = {}, set()
        self.caballo, self._azar_no = {}, set()
        st = self.j.contenido
        for liq in list(st.pend)[-4:]:
            if isinstance(liq, dict) and liq.get("id"):
                self._firmar_y_mandar(dict(liq))
        if st.ins:
            st.ins = None                                       # si se puede recuperar, el servidor lo dice (recuperar)
        self._mirar_activos()

    def avisar(self, sistema):
        """Por qué esto no se juega aquí, una vez por sesión y sistema."""
        if sistema in self._dicho or not getattr(self.p, "en_servidor", False):
            return
        texto = contenido.motivo(self.p, sistema)
        if texto:
            self._dicho.add(sistema)
            self.p.decir(texto)

    # ------------------------------------------------------------------ el dinero
    def ingreso(self, fuente, n, **mas):
        a = self._acum.setdefault(fuente, [0, 0, 0])
        a[0] += int(n)
        a[2] += 1
        return self.enviar("ing", f=fuente, n=int(n), **mas)

    def cobrado(self, fuente, n):
        """Dinero que ha pagado el propio servidor (el botín de un golpe grande): va en la liquidación de la hora."""
        if contenido.sabe(self.p) and fuente in contenido.FUENTES and n > 0:
            self._acum.setdefault(fuente, [0, 0, 0])[0] += int(n)

    def gasto(self, fuente, n):
        if contenido.sabe(self.p) and fuente in contenido.FUENTES and n > 0:
            self._acum.setdefault(fuente, [0, 0, 0])[1] += int(n)

    def objeto(self, ident, n):
        """Un objeto que da una mecánica privada (una joya, un pez): va en la liquidación, con su techo."""
        if contenido.sabe(self.p):
            self._obj[str(ident)[:30]] = self._obj.get(str(ident)[:30], 0) + int(n)

    def liquidar(self, fin=False):
        """El resumen de la hora: lo justificado por fuente, los objetos y el dinero que llevas. No da dinero: el servidor lo
        contrasta y lo audita."""
        p = self.p
        if not self.activo() or not self.con_economia() or (not self._acum and not self._obj and not fin):
            return None
        st = self.j.contenido
        st.seq = int(st.seq or 0) + 1
        st.hora = [int(p.dia), int(p.reloj // 60) % 24]
        total = int(self.j.dinero) + int(self.j.banco)
        liq = {"t": "liq", "id": "%s:%d" % (self._sid, st.seq), "h": st.hora, "f": {f: list(v) for f, v in self._acum.items()}, "o": dict(self._obj), "r": {},
               "ins": (st.ins or {}).get("id"), "sh": hashlib.sha256(str(total).encode("ascii")).hexdigest()[:8], "fin": int(bool(fin))}
        self._acum, self._obj = {}, {}
        st.pend = (list(st.pend) + [liq])[-4:]
        self._firmar_y_mandar(liq)
        return liq

    def _firmar_y_mandar(self, liq):
        r = self._red()
        if r is None:
            return
        liq.pop("mac", None)
        liq["mac"] = firma_liq(getattr(r, "reto", ""), liq)
        r.enviar(liq)

    def al_salir(self):
        """Lo último antes de irse: la liquidación de la hora a medias, marcada como la de salida."""
        if self.activo():
            self.liquidar(fin=True)

    def _mirar_activos(self):
        """Los negocios propios (los que solo existen en tu juego) que aún no conoce el servidor: se le dicen."""
        if not contenido.permite(self.p, "negocios_mas"):
            return
        st = self.j.contenido
        for pid in list(getattr(self.j, "propiedades", []) or []):
            l = self.p.lugares.get(pid)
            if l is None or not l.get("solo_sin_conexion") or pid in st.activos:
                continue
            st.activos = list(st.activos) + [pid]
            self.enviar("activo", lugar=pid, precio=int(l.get("precio", 0) or 0))

    # ------------------------------------------------------------------ escenas privadas
    def instancia_abrir(self, tipo, lugar="", con=()):
        """Empieza una escena privada en el servidor. Devuelve si se ha pedido: la respuesta llega luego (ins_ok)."""
        if tipo not in TIPOS_INSTANCIA or not self.activo() or not int(((contenido.perfil(self.p) or {}).get("limites") or {}).get("instancias_max", 0) or 0):
            return False
        if not contenido.permite(self.p, TIPOS_INSTANCIA[tipo]):
            return False
        if self.j.contenido.ins:                                 # la de antes se quedó sin acabar (una misión fallida): se cierra
            self.instancia_cerrar(0, 0.0, "otra")
        self.de = TIPOS_INSTANCIA[tipo]
        return self.enviar("ins", op="crear", tipo=tipo, lugar=str(lugar)[:40], con=[int(x) for x in con][:8])

    def instancia_punto(self, valor):
        st = self.j.contenido
        if st.ins:
            self.enviar("ins", op="punto", id=st.ins.get("id"), valor=int(valor))

    def instancia_cerrar(self, valor, delito=0.0, res="ok", botin=()):
        """Acaba la escena: el servidor reconoce el botín con su techo y lo reparte a partes iguales. Devuelve la parte que
        te toca, o None si no había escena: entonces el dinero se justifica como un ingreso más."""
        st = self.j.contenido
        self.de = None
        if not st.ins or not self.activo():
            return None
        n = max(1, int(st.ins.get("n", 1) or 1))
        self.enviar("ins", op="fin", id=st.ins.get("id"), valor=int(valor), delito=round(float(delito), 2), res=res, botin=[list(b) for b in botin][:20])
        fuente = TIPOS_INSTANCIA.get(st.ins.get("tipo"))
        if fuente and valor > 0:
            self._acum.setdefault(fuente, [0, 0, 0])[0] += int(valor) // n
        st.ins = None
        return int(valor) // n

    def _al_epoca(self, antes=None, despues=None, textos=None):
        """Ir a otra época en un servidor es una escena privada, como una historia: nadie más entra en ella."""
        if not getattr(self.p, "en_servidor", False):
            return
        if despues is not None and antes is None:
            self.instancia_abrir("historia", "epoca_%s" % despues)
        elif despues is None and self.j.contenido.ins:
            self.instancia_cerrar(0, 0.0, "vuelta")

    def delito_de(self):
        """Lo que va en el mensaje «delito»: de dónde viene la búsqueda, si es de lo privado."""
        return {"de": self.de} if self.de and contenido.sabe(self.p) else {}

    # ------------------------------------------------------------------ el azar
    def azar_tirada(self, maquina):
        """La semilla y el número de la próxima tirada de esa máquina, o None (y se pide una para las siguientes)."""
        if not contenido.permite(self.p, "tragaperras") or not self.activo():
            return None
        s = self._azar.get(maquina)
        if s is None:
            if maquina not in self._azar_pedido:
                self._azar_pedido.add(maquina)
                self.enviar("azar", m=maquina)
            return None
        s[2] += 1
        return s[0], s[1], s[2]

    def olvidar_azar(self, maquina):
        """La semilla de esa máquina ya no vale (el servidor guarda solo las últimas): se pedirá otra."""
        self._azar.pop(maquina, None)
        self._azar_pedido.discard(maquina)

    def caballos_semilla(self):
        """(sid, semilla) de la casa de apuestas en un servidor que repite las carreras; "espera" si aún no ha llegado (y se
        pide); None sin conexión o si no las repite: entonces las carreras son las de siempre."""
        if not contenido.repite(self.p, "caballos") or not self.activo() or "caballos" in self._azar_no:
            return None
        s = self._azar.get("caballos")
        if s is None:
            if "caballos" not in self._azar_pedido:
                self._azar_pedido.add("caballos")
                self.enviar("azar", m="caballos")
            return "espera"
        return s[0], s[1]

    def caballo_apostar(self, sv, caballo, tipo, apuesta):
        """Pide al servidor que acepte una apuesta: contesta con la semilla de la carrera (caballo_ok) o que no."""
        self.caballo = {"estado": "espera"}
        if not self.enviar("caballo", sid=int(sv[0]), idx=int(sv[1]), c=str(caballo), tipo=tipo, a=int(apuesta)):
            self.caballo = {"estado": "no", "motivo": tr("Se ha perdido la conexión con el servidor.")}

    def caballo_estado(self):
        return self.caballo

    def apuesta_bote(self, maquina, n):
        if contenido.comun(self.p, "tragaperras"):
            self.enviar("apuesta", m=maquina, n=int(n))

    # ------------------------------------------------------------------ lo que dice el servidor
    def mensaje(self, m):
        p = self.p
        que = m.get("que")
        if que == "perfil" and isinstance(m.get("c"), dict):
            p.sv.setdefault("info", {})["contenido"] = m["c"]
            self._dicho = set()
        elif que == "liq_ok":
            st = self.j.contenido
            st.pend = [x for x in st.pend if not (isinstance(x, dict) and x.get("id") == m.get("id"))]
            marca, retenido = bool(m.get("marca")), int(m.get("retenido") or 0)
            if retenido > self.retenido:
                p.decir(tr("El servidor te retiene {e} de lo que has ganado por tu cuenta: tus cuentas no le cuadran. Quien lo lleva puede devolvértelo.").format(e=euros(retenido)))
            self.marca, self.retenido = marca, retenido
        elif que == "liq_no":
            st = self.j.contenido
            st.pend = [x for x in st.pend if not (isinstance(x, dict) and x.get("id") == m.get("id"))]
            registro.info("red", "El servidor no acepta una liquidación", motivo=str(m.get("motivo"))[:20])
        elif que == "liberado":
            n = max(0, int(m.get("n") or 0))
            self.j.dinero += n
            self.retenido = 0
            p.son("dinero", cat="interfaz", vol=0.6)
        elif que == "azar" and m.get("semilla"):
            self._azar[str(m.get("m"))] = [int(m["sid"]), str(m["semilla"]), -1]
            if m.get("bote") is not None:
                self.botes[str(m.get("m"))] = int(m["bote"])
        elif que == "ins_ok":
            self.j.contenido.ins = {"id": m.get("id"), "tipo": m.get("tipo"), "n": len(m.get("miembros") or [1])}
        elif que == "recuperar" and m.get("tipo") == "golpe":
            p.sis.golpes_red.recuperar(m)                       # un golpe grande va por su cuenta (golpes_red.py)
        elif que == "recuperar":
            # La escena local no se puede reconstruir al volver: antes se marcaba como activa sin abrir su interfaz y el
            # jugador quedaba «a salvo» para siempre (sin atacar, sin policía y sin salir). Se cierra por el mismo camino
            # que una escena abandonada; si es la persona que la empezó, se reconoce el último punto de control.
            self.j.contenido.ins = None
            self.de = None
            try:
                punto = max(0, int(m.get("punto") or 0))
            except (TypeError, ValueError):
                punto = 0
            if m.get("lider"):
                self.enviar("ins", op="fin", id=m.get("id"), valor=punto, delito=0, res="cortado")
                p.decir(tr("La escena privada anterior no se puede reabrir: se cierra y se reconoce el último punto de control. Ya puedes volver a moverte con normalidad."))
            else:
                self.enviar("ins", op="salir", id=m.get("id"))
                p.decir(tr("La escena privada anterior no se puede reabrir: sales de ella. Ya puedes volver a moverte con normalidad."))
        elif que == "ins_fin" and self.j.contenido.ins and self.j.contenido.ins.get("id") == m.get("id") and int(m.get("reparto") or 0) > 0:
            n = int(m["reparto"])                               # la ha acabado otro de tu grupo: tu parte del botín
            self.j.dinero += n
            self.j.contenido.ins, self.de = None, None
            p.son("dinero", cat="interfaz", vol=0.5)
            p.decir(tr("La escena privada ha acabado: te toca {e}.").format(e=euros(n)))
        elif que in ("ins_fin", "ins_no"):
            if que == "ins_no" and m.get("motivo"):
                p.decir(tr_servidor(str(m["motivo"])))
            if que == "ins_fin" and m.get("res") in ("caducada", "abandonada"):
                p.decir(tr("La escena privada se ha acabado sin terminar."))
            self.j.contenido.ins = None
            self.de = None
        elif que == "fiesta":
            self.fiestas = [str(x) for x in m.get("nombres") or []][:4]
        elif que == "suceso" and m.get("texto"):
            p.decir(tr_servidor(str(m["texto"])))
        elif que == "azar_no":
            self._azar_no.add(str(m.get("m")))
        elif not contenido_arbitro.mensaje(self, m) and not p.sis.arsenal_red.mensaje(m):
            p.sis.golpes_red.mensaje(m)                         # el armero de la banda y los golpes grandes (arsenal_red.py, golpes_red.py)


def consultar(servidor, timeout=6):
    """Pregunta a un servidor qué se juega en él, sin entrar. Devuelve su respuesta, o None si no contesta (uno anterior a la
    1.8.6 corta sin decir nada: se sabrá al entrar)."""
    d = red.analizar_direccion(servidor.get("dir", ""))
    if d is None:
        return None
    host, puerto = d
    if ":" not in servidor.get("dir", "").replace(red.PREFIJO, ""):
        puerto = PUERTO
    cli = ClienteServidor()
    for tls in (True, False):
        s = None
        try:
            s, _ = cli._abrir(host, puerto, timeout, tls)
            s.settimeout(timeout)
            s.sendall(b'{"t": "consulta"}\n')
            r = _Lineas(s).leer()
            if r and r.get("t") == "consulta":
                return r
        except (OSError, ValueError):
            pass
        finally:
            if s is not None:
                try:
                    s.close()
                except OSError:
                    pass
        time.sleep(0.05)
    return None
