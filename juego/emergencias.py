"""Rescates y emergencias graves: bomberos, sanitarios y equipos de rescate (propuesta de un jugador para la vida honrada).

En el Parque de bomberos, en los hospitales y en el consultorio, «Hacer una guardia de emergencias» (una al día) te manda
a un derrumbe, a una fábrica en llamas o a un choque de varios coches en la carretera; en una catástrofe (mundo_vida.py),
«Ayudar en el rescate» te mete en uno de los escenarios de la catástrofe. Dentro se juega de oído (EscenaRescate):

- Te mueves por los escombros en una cuadrícula pequeña: flecha izquierda y derecha, de lado a lado; flecha arriba, hacia
  el fondo; flecha abajo, hacia la salida. Cada persona atrapada suena desde donde está, a tu izquierda, a tu derecha o
  delante, más fuerte cuanto más cerca: quien grita fuerte está leve; quien casi no se oye es quien está peor y aguanta
  menos. Con Espacio o Intro a su lado la sacas: llevarla fuera tarda más cuanto más al fondo estaba.
- Los peligros también suenan: una fuga de gas (el siseo de la tubería) se cierra con Espacio en su sitio; unas chispas de
  un cable (el chisporroteo) se cortan igual. Si el gas sigue abierto cuando saltan las chispas, explota y se lleva a quien
  esté cerca. Pasar por ellos hace daño.
- La estructura cruje cada vez más a menudo, y cuando se acaba el tiempo todo se viene abajo: quien quede dentro se pierde. No
  siempre se salva a todos: hay que elegir entre los dos que gritan cerca o ir al fondo por quien casi no se oye.

Al salir: lo que te pagan (en la guardia), prestigio por cada persona y más por las graves, el ánimo que te quita perder a
alguien, la calle que lo cuenta (crimen_memoria.py, «rescate_heroico») y el periódico de mañana. Y el barrio donde fue te
reconoce: los vecinos te paran por la calle, confían en ti y te avisan de cosas (un regalo, un consejo, o una prueba para
tu contacto de la redacción, informante.py).

Opciones (Vida, reputación y consecuencias): «Rescates y emergencias graves» (normal, fácil, difícil o no) y «El barrio te
reconoce tras un rescate». Solo sin conexión. Subsistema p.sis.emergencias; lo que guarda, en j.emergencias
(estado_vida_civica.py). Los números y las frases (ajuste_emergencias), los escenarios (emergencias) y los avisos de los
vecinos (avisos_vecinos) están en data/datos/vida_civica.json y en el editor de mods.
"""
import random

import pygame

from . import accesibilidad, genero
from .ajustes import Ajustes
from .faenas import ABA, ARR, DER, IZQ, INTRO, Faena
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

GRADOS = ("normal", "facil", "dificil", "no")
CLASES = ("derrumbe", "incendio", "choque", "catastrofe")
PELIGROS = ("gas", "chispas")
EFECTOS_AVISO = ("prueba", "animo", "dinero", "nada")
LADOS = (-1, 0, 1)
FONDOS = (0, 1, 2)

AJ = Ajustes("ajuste_emergencias", {
    "facil": 1.5, "dificil": 0.7,
    "aguante_1": 150, "aguante_2": 90, "aguante_3": 50,
    "vol_1": 0.9, "vol_2": 0.55, "vol_3": 0.22, "vol_fila": 0.55, "vol_lado": 0.8,
    "cada_1": 2.2, "cada_2": 3.0, "cada_3": 4.2,
    "sacar_seg": 6, "fondo_seg": 4, "cerrar_seg": 5, "cortar_seg": 4,
    "gas_dano": 5, "chispas_dano": 8, "colapso_dano": 25, "explosion_dano": 30,
    "crujido_max": 9, "crujido_min": 2, "poco_pct": 25,
    "prestigio_salvado": 1.5, "prestigio_grave": 1.5, "paga_salvado": 120, "animo_perdido": 5, "horas": 3,
    "confianza_salvado": 12, "confianza_saludo": 10, "confianza_aviso": 20, "confianza_max": 100, "olvido_dia": 0.5,
    "saludo_pct": 20, "aviso_pct": 25, "recuerdos_max": 12,
}, {
    "frases_intro": [tr("Aviso grave en {barrio}: {nombre}. Te pones el casco y entras.")],
    "frases_hoy": [tr("Hoy ya has hecho una guardia de emergencias. Descansa: mañana habrá otra.")],
    "frases_sin_escenarios": [tr("Esta noche la guardia está tranquila: no hay ningún aviso grave.")],
    "frases_nadie": [tr("Aquí no hay nadie. Escucha: las voces suenan desde donde están.")],
    "frases_ocupado": [tr("Sigue, que ya casi estás.")],
    "frases_empiezas_sacar": [tr("Llegas hasta {quien} y te lo echas encima. Hacia la salida.")],
    "frases_salvado": [tr("Sacas a {quien}. Fuera esperan los sanitarios.")],
    "frases_perdido": [tr("Ya no se oye a {quien}.")],
    "frases_empiezas_gas": [tr("Buscas la llave del gas a tientas.")],
    "frases_gas_cerrado": [tr("Cierras la llave del gas. El siseo se apaga.")],
    "frases_empiezas_chispas": [tr("Buscas el cable con la manta ignífuga.")],
    "frases_chispas_cortadas": [tr("Arrancas el cable de la caja. Se acabaron las chispas.")],
    "frases_gas_dano": [tr("Aquí huele a gas. Toses y te lloran los ojos.")],
    "frases_chispas_dano": [tr("Una chispa te salta al brazo. Quema.")],
    "frases_explosion": [tr("¡El gas explota! Una llamarada barre ese lado.")],
    "frases_poco": [tr("¡El techo cruje cada vez más! Queda muy poco.")],
    "frases_colapso": [tr("Todo se viene abajo. Te arrastran fuera a tiempo, pero quien seguía dentro se queda allí.")],
    "frases_salida": [tr("Estás en la salida. Escape, si quieres salir ya del todo.")],
    "frases_borde": [tr("Por ahí no se puede pasar.")],
    "frases_fin": [tr("Fuera, en la calle. Has sacado a {salvados} de {total}.")],
    "frases_fin_todos": [tr("No queda nadie dentro. Los compañeros te dan una palmada en la espalda.")],
    "frases_fin_perdidos": [tr("No pudiste sacar a {lista}. Eso te lo llevas a casa.")],
    "frases_paga": [tr("La guardia te deja {euros}.")],
    "frases_saludo": [tr("Alguien de {barrio} te para por la calle: «Tú eres quien sacó a mi madre de los escombros. Lo que necesites, aquí estamos.»"),
                      tr("En {barrio} te reconocen: «¡Eh, es [el bombero|la bombera] del derrumbe!». Te invitan a un café que no aceptan que pagues.")],
    "gravedad_1": [tr("grita fuerte")], "gravedad_2": [tr("se queja y pide ayuda")], "gravedad_3": [tr("casi no se oye")],
    "cerca_0": [tr("aquí mismo")], "cerca_1": [tr("cerca")], "cerca_2": [tr("al fondo")],
}, cero=("prestigio_salvado", "prestigio_grave", "paga_salvado", "animo_perdido", "gas_dano", "chispas_dano", "colapso_dano", "explosion_dano",
         "confianza_saludo", "olvido_dia", "saludo_pct", "aviso_pct", "horas", "fondo_seg"))


# ====================================================================== los datos
def lista(p, clave):
    v = (getattr(p, "datos", None) or {}).get(clave)
    return [x for x in v if isinstance(x, dict) and x.get("id")] if isinstance(v, list) else []


def num(x, serie=0.0):
    try:
        return float(x)
    except (TypeError, ValueError):
        return serie


def grado(p):
    v = p.cfg["rescates_graves"]
    return v if v in GRADOS else "normal"


def activo(p):
    """¿Hay rescates graves en esta partida? Con su opción y sin conexión."""
    return grado(p) != "no" and not getattr(p, "en_servidor", False)


def _casilla(x):
    lado = int(max(-1, min(1, num(x.get("lado"), 0))))
    fondo = int(max(0, min(2, num(x.get("fondo"), 0))))
    return lado, fondo


def _lado_txt(d):
    return tr("a tu izquierda") if d < 0 else tr("a tu derecha") if d > 0 else tr("delante")


def _may(t):
    t = genero.resolver(str(t)).strip()
    return t[:1].upper() + t[1:]


# ====================================================================== la escena
class EscenaRescate(Faena):
    """Dentro del derrumbe, la fábrica o la carretera: oír, decidir a quién sacar primero y salir antes de que caiga todo."""
    con_descanso = False

    def __init__(self, p, esc, barrio, al_acabar=None, pagado=True, semilla=None):
        super().__init__(p, semilla)
        self.esc, self.barrio, self.al_acabar, self.pagado = esc, barrio, al_acabar, pagado
        self.titulo = str(esc.get("nombre") or tr("Rescate"))
        f = {"facil": AJ("facil"), "dificil": AJ("dificil")}.get(grado(p), 1.0) * accesibilidad.factor_tiempo(p)
        self.total = max(20.0, num(esc.get("segundos"), 80) * f)
        self.queda = self.total
        self.explota = num(esc.get("explota"), 0) * f
        self.lado, self.fondo = 0, 0
        self.victimas = []
        for k, v in enumerate(esc.get("victimas") or []):
            if not isinstance(v, dict):
                continue
            g = int(max(1, min(3, num(v.get("gravedad"), 1))))
            lado, fondo = _casilla(v)
            aguante = max(5.0, num(v.get("aguante"), 0) or AJ(f"aguante_{g}")) * f
            self.victimas.append({"quien": str(v.get("quien") or tr("alguien")), "g": g, "lado": lado, "fondo": fondo, "sonido": str(v.get("sonido") or "grito"),
                                  "al_sacar": str(v.get("al_sacar") or ""), "aguante": aguante, "vida": aguante, "estado": "dentro",
                                  "t_son": 0.4 + 0.7 * k})
        self.peligros = []
        for x in esc.get("peligros") or []:
            if isinstance(x, dict) and x.get("tipo") in PELIGROS:
                lado, fondo = _casilla(x)
                self.peligros.append({"tipo": x["tipo"], "lado": lado, "fondo": fondo, "sonido": str(x.get("sonido") or ("fuga_gas" if x["tipo"] == "gas" else "chispas_cable")),
                                      "texto": str(x.get("texto") or ""), "al_quitar": str(x.get("al_quitar") or ""), "activo": True, "t_son": 1.0})
        self.ocupado = 0.0
        self.tarea = None
        self.t_cruje = 3.0
        self.avisado = False
        self.salvados, self.perdidos = [], []
        self.graves = 0

    # ------------------------------------------------------------- lo que se oye
    def empezar(self):
        if self.esc.get("aviso"):
            self.son(self.esc["aviso"], vol=0.6)
        if self.esc.get("fondo_son"):
            self.bucle("fondo", self.esc["fondo_son"], vol=0.25)
        intro = AJ.frase("frases_intro", barrio=self.barrio.get("nombre", ""), nombre=self.titulo)
        self.decir(intro + " " + str(self.esc.get("intro") or "") + " " + tr("F1, las teclas; Tabulador, lo que oyes."), True)

    def ayuda_txt(self):
        return (tr("Flecha izquierda y derecha te mueven de lado a lado; flecha arriba, hacia el fondo; flecha abajo, hacia la salida. Cada persona atrapada "
                   "suena desde donde está: quien grita fuerte está leve, quien casi no se oye está grave y aguanta menos. Espacio o Intro a su lado la saca, "
                   "y llevarla fuera tarda más cuanto más al fondo estaba. El siseo es una fuga de gas y el chisporroteo, unas chispas: Espacio en su "
                   "sitio cierra el gas o corta el cable; si el gas sigue abierto cuando saltan las chispas, explota. El techo cruje cada vez más: cuando cae, "
                   "quien siga dentro se pierde. ") + tr("Tabulador, cómo vas y qué oyes. N repite lo último. Escape, el menú para seguir o salir."))

    def _vol(self, lado, fondo, base):
        filas = abs(fondo - self.fondo)
        return max(0.03, min(1.0, base * AJ("vol_fila") ** filas * (AJ("vol_lado") if lado != self.lado else 1.0)))

    def _pan(self, lado):
        return max(-1, min(1, lado - self.lado)) * 0.85

    def _donde(self, x):
        d = x["lado"] - self.lado
        filas = abs(x["fondo"] - self.fondo)
        if d == 0 and filas == 0:
            return AJ.frase("cerca_0")
        lejos = AJ.frase("cerca_2") if x["fondo"] > self.fondo and filas >= 2 else AJ.frase("cerca_1") if filas <= 1 else tr("lejos")
        if x["fondo"] < self.fondo:
            lejos = tr("detrás, hacia la salida")
        return tr("{lado}, {lejos}").format(lado=_lado_txt(d), lejos=lejos)

    def dentro(self):
        return [v for v in self.victimas if v["estado"] == "dentro"]

    def estado_txt(self):
        partes = [tr("{nombre}. Estás {donde}.").format(nombre=self.titulo, donde=self._posicion_txt())]
        partes.append(self._techo_txt())
        oidas = [tr("{quien} {como}, {donde}").format(quien=v["quien"], como=AJ.frase(f"gravedad_{v['g']}"), donde=self._donde(v)) for v in self.dentro()]
        partes.append(tr("Oyes: {lista}.").format(lista="; ".join(oidas)) if oidas else tr("Ya no oyes a nadie dentro."))
        for x in self.peligros:
            if x["activo"]:
                partes.append(tr("{que}: {donde}.").format(que=tr("Sisea una fuga de gas") if x["tipo"] == "gas" else tr("Saltan chispas"), donde=self._donde(x)))
        partes.append(tr("Has sacado a {n}.").format(n=len(self.salvados)))
        return " ".join(partes)

    def _posicion_txt(self):
        fila = (tr("en la entrada"), tr("a media altura"), tr("al fondo"))[self.fondo]
        lado = {-1: tr("por la izquierda"), 0: tr("por el centro"), 1: tr("por la derecha")}[self.lado]
        return f"{fila}, {lado}"

    def _techo_txt(self):
        r = self.queda / self.total
        return tr("El techo aguanta.") if r > 0.6 else tr("El techo cruje.") if r > AJ("poco_pct") / 100.0 else tr("El techo está a punto de caer.")

    def dejar_txt(self):
        return tr("Salir ya: quien siga dentro se queda")

    def menu(self):
        """Escape: seguir, cómo vas, las teclas o salir ya. Escape no lo cierra: se sigue con la primera opción."""
        app = self.app

        def seguir():
            app.cerrar(m)

        def salir():
            app.cerrar(m)
            self.terminar("dejar")
        m = Menu(app, tr("Menú: {t}").format(t=self.titulo), [
            Opcion(tr("Seguir en el rescate"), seguir),
            Opcion(lambda: self.estado_txt(), ayuda=tr("Solo informa. Intro lo vuelve a leer.")),
            Opcion(tr("Las teclas del rescate"), lambda: app.decir(self.ayuda_txt(), True), ayuda=tr("Lo que hace cada tecla aquí.")),
            Opcion(self.dejar_txt(), salir, ayuda=tr("Sales a la calle. Cuenta lo que has hecho hasta ahora."))], escapable=False)
        app.abrir(m)

    # ------------------------------------------------------------- las teclas
    def tecla_propia(self, k):
        if self.ocupado > 0:
            if self.p.sis.avisos_voz.toca("ocupado", self.t):
                self.app.decir(AJ.frase("frases_ocupado"), True, guardar=False)      # sale con cada tecla: ni una detrás de otra ni en el historial
            return
        if k in (IZQ, DER, ARR, ABA):
            return self._mover(k)
        if k == pygame.K_SPACE or k in INTRO:
            return self._accion()

    def _mover(self, k):
        lado = self.lado + (-1 if k == IZQ else 1 if k == DER else 0)
        fondo = self.fondo + (1 if k == ARR else -1 if k == ABA else 0)
        if fondo < 0:
            return self.decir(AJ.frase("frases_salida"), True)
        if lado not in LADOS or fondo not in FONDOS:
            self.son("menu_borde", vol=0.4)
            return self.decir(AJ.frase("frases_borde"), True)
        self.lado, self.fondo = lado, fondo
        self.son("go_escombro", vol=0.35, pan=0.0)
        for x in self.peligros:
            if x["activo"] and (x["lado"], x["fondo"]) == (self.lado, self.fondo):
                self._herir(AJ("gas_dano") if x["tipo"] == "gas" else AJ("chispas_dano"))
                self.son("tos" if x["tipo"] == "gas" else x["sonido"], vol=0.7)
                self.decir(x["texto"] or AJ.frase("frases_gas_dano" if x["tipo"] == "gas" else "frases_chispas_dano"), True)
                return
        aqui = [v for v in self.dentro() if (v["lado"], v["fondo"]) == (self.lado, self.fondo)]
        if aqui:
            self.decir(tr("{quien}, aquí mismo.").format(quien=_may(aqui[0]["quien"])), True)

    def _accion(self):
        aqui = [v for v in self.dentro() if (v["lado"], v["fondo"]) == (self.lado, self.fondo)]
        if aqui:
            v = max(aqui, key=lambda v: v["g"])
            v["estado"] = "llevando"
            self.tarea = ("sacar", v)
            self.ocupado = AJ("sacar_seg") + AJ("fondo_seg") * v["fondo"]
            self.son("camilla_desplegar", vol=0.6)
            return self.decir(AJ.frase("frases_empiezas_sacar", quien=v["quien"]), True)
        for x in self.peligros:
            if x["activo"] and (x["lado"], x["fondo"]) == (self.lado, self.fondo):
                self.tarea = ("peligro", x)
                self.ocupado = AJ("cerrar_seg") if x["tipo"] == "gas" else AJ("cortar_seg")
                return self.decir(AJ.frase("frases_empiezas_gas" if x["tipo"] == "gas" else "frases_empiezas_chispas"), True)
        return self.decir(AJ.frase("frases_nadie"), True)

    def _herir(self, n):
        j = self.p.j
        if n > 0:
            j.salud = max(1.0, float(j.salud) - n)
            self.son("dolor", vol=0.6)

    # ------------------------------------------------------------- el tiempo
    def paso(self, dt):
        self.queda -= dt
        if self.ocupado > 0:
            self.ocupado -= dt
            if self.ocupado <= 0:
                self._acabar_tarea()
                if self.hecho:
                    return
        self._victimas(dt)
        if self.hecho:
            return
        self._peligros(dt)
        self._crujir(dt)
        if self.queda <= 0:
            self._colapso()

    def _acabar_tarea(self):
        que, x = self.tarea
        self.tarea = None
        if que == "sacar":
            x["estado"] = "salvada"
            self.salvados.append(x)
            self.graves += 1 if x["g"] >= 3 else 0
            self.lado, self.fondo = 0, 0
            self.son("camilla_recoger", vol=0.6)
            self.decir((x["al_sacar"] or AJ.frase("frases_salvado", quien=x["quien"])) + " " + self._techo_txt(), True)
            if not self.dentro() and not any(v["estado"] == "llevando" for v in self.victimas):
                self.terminar("fin")
            return
        x["activo"] = False
        self.son("menu_mover", vol=0.5)
        self.decir(x["al_quitar"] or AJ.frase("frases_gas_cerrado" if x["tipo"] == "gas" else "frases_chispas_cortadas"), True)

    def _victimas(self, dt):
        for v in self.victimas:
            if v["estado"] != "dentro":
                continue
            v["vida"] -= dt
            if v["vida"] <= 0:
                v["estado"] = "perdida"
                self.perdidos.append(v)
                self.decir(AJ.frase("frases_perdido", quien=v["quien"]), True)
                continue
            v["t_son"] -= dt
            if v["t_son"] <= 0:
                v["t_son"] = AJ(f"cada_{v['g']}") * self.rng.uniform(0.8, 1.2)
                fuerza = 0.5 + 0.5 * v["vida"] / v["aguante"]
                self.son(v["sonido"], vol=self._vol(v["lado"], v["fondo"], AJ(f"vol_{v['g']}") * fuerza), pan=self._pan(v["lado"]))
        if not self.dentro() and not any(v["estado"] == "llevando" for v in self.victimas):
            self.terminar("fin")

    def _peligros(self, dt):
        gas = next((x for x in self.peligros if x["tipo"] == "gas" and x["activo"]), None)
        chispas = next((x for x in self.peligros if x["tipo"] == "chispas" and x["activo"]), None)
        for x in self.peligros:
            if not x["activo"]:
                continue
            x["t_son"] -= dt
            if x["t_son"] <= 0:
                x["t_son"] = 1.6 if x["tipo"] == "gas" else 2.4
                self.son(x["sonido"], vol=self._vol(x["lado"], x["fondo"], 0.6), pan=self._pan(x["lado"]))
        if gas and chispas and self.explota > 0 and self.total - self.queda >= self.explota:
            self._explosion(gas)

    def _explosion(self, gas):
        gas["activo"] = False
        self.son("explosion", vol=0.9, pan=self._pan(gas["lado"]))
        self.decir(str(self.esc.get("frase_explosion") or AJ.frase("frases_explosion")), True)
        for v in self.dentro():
            if abs(v["lado"] - gas["lado"]) <= 1 and v["fondo"] == gas["fondo"] or (v["lado"], v["fondo"]) == (gas["lado"], gas["fondo"]):
                v["estado"] = "perdida"
                self.perdidos.append(v)
        if abs(self.lado - gas["lado"]) <= 1 and self.fondo == gas["fondo"]:
            self._herir(AJ("explosion_dano"))
        self.queda = min(self.queda, max(5.0, self.queda * 0.5))

    def _crujir(self, dt):
        self.t_cruje -= dt
        r = max(0.0, self.queda / self.total)
        if self.t_cruje <= 0:
            self.t_cruje = AJ("crujido_min") + (AJ("crujido_max") - AJ("crujido_min")) * r
            self.son(str(self.esc.get("crujido") or "estructura_cruje"), vol=0.4 + 0.4 * (1 - r), pan=self.rng.uniform(-0.6, 0.6))
        if not self.avisado and r <= AJ("poco_pct") / 100.0:
            self.avisado = True
            self.decir(str(self.esc.get("frase_poco") or AJ.frase("frases_poco")), True)

    def _colapso(self):
        self.son(str(self.esc.get("colapso") or "derrumbe"), vol=1.0)
        for v in self.victimas:
            if v["estado"] in ("dentro", "llevando"):
                v["estado"] = "perdida"
                self.perdidos.append(v)
        if self.fondo > 0 or self.ocupado > 0:
            self._herir(AJ("colapso_dano"))
        self.decir(str(self.esc.get("frase_colapso") or AJ.frase("frases_colapso")), True)
        self.terminar("colapso")

    # ------------------------------------------------------------- el final
    def fin(self, motivo):
        self.p.sis.emergencias.al_acabar(self, motivo)


# ====================================================================== el subsistema
@registrar
class Emergencias(Subsistema):
    nombre = "emergencias"

    def __init__(self, p):
        super().__init__(p)
        self._min = 0.0

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)
        eventos.escuchar("tiempo", self._al_tiempo)

    @property
    def st(self):
        return self.j.emergencias

    def activo(self):
        return activo(self.p)

    def escenarios(self):
        return lista(self.p, "emergencias")

    def de_lugar(self, l):
        if l is None:
            return []
        return [e for e in self.escenarios() if not e.get("catastrofe")
                and (l.id in (e.get("lugares") or []) or getattr(l, "tipo", "") in (e.get("tipos") or []))]

    # ------------------------------------------------------------------ entrar
    def opciones_lugar(self, l):
        if not self.activo() or not self.de_lugar(l):
            return []
        hecho = self.st.dia == self.p.dia
        texto = tr("Hacer una guardia de emergencias graves: derrumbes, incendios y choques")
        if hecho:
            texto += ". " + tr("Hoy ya la has hecho")
        return [Opcion(texto, lambda l=l: self.guardia(l),
                       ayuda=tr("Te mandan a una emergencia de verdad y se juega de oído: te mueves por los escombros con las flechas, oyes a quién hay atrapado "
                                "y dónde, y decides a quién sacar primero antes de que todo se venga abajo. Cobras por cada persona que sacas, sube tu prestigio, "
                                "y el barrio te reconoce. Una al día."))]

    def guardia(self, l, azar=random):
        p = self.p
        if self.st.dia == p.dia:
            return p.decir(AJ.frase("frases_hoy"), True)
        escs = self.de_lugar(l)
        if not escs:
            return p.decir(AJ.frase("frases_sin_escenarios"), True)
        self.st.dia = p.dia
        esc = azar.choices(escs, weights=[max(0.1, num(e.get("peso"), 10)) for e in escs])[0]
        return self.empezar(esc, pagado=True)

    def empezar(self, esc, pagado=True, al_acabar=None, semilla=None):
        p = self.p
        while p.app.pila and p.app.pila[-1] is not p:           # la escena va sobre la partida, sin los menús del sitio debajo
            p.app.cerrar(p.app.pila[-1])
        barrio = p.pe_barrio()
        e = EscenaRescate(p, esc, barrio, al_acabar=al_acabar, pagado=pagado, semilla=semilla)
        p.app.abrir(e)
        return e

    def catastrofe(self, al_acabar=None, azar=random):
        """El rescate de una catástrofe (mundo_vida.py): uno de sus escenarios. None si no hay ninguno."""
        escs = [e for e in self.escenarios() if e.get("catastrofe")]
        if not self.activo() or not escs:
            return None
        return self.empezar(azar.choice(escs), pagado=False, al_acabar=al_acabar)

    # ------------------------------------------------------------------ salir
    def al_acabar(self, e, motivo):
        p, st = self.p, self.st
        total = len(e.victimas)
        n = len(e.salvados)
        st.rescates += 1
        st.salvados += n
        st.perdidos += len(e.perdidos)
        p.j.stats["rescatados"] = p.j.stats.get("rescatados", 0) + n
        p.pasar_horas(AJ("horas"))
        texto = [AJ.frase("frases_fin", salvados=n, total=total)]
        if n == total:
            texto.append(AJ.frase("frases_fin_todos"))
        if e.perdidos:
            nombres = [v["quien"] for v in e.perdidos]
            texto.append(AJ.frase("frases_fin_perdidos", lista=", ".join(nombres)))
            st.recuerdos = (list(st.recuerdos or []) + nombres)[-AJ.entero("recuerdos_max"):]
        if e.pagado and n and AJ("paga_salvado") > 0:
            paga = int(AJ("paga_salvado") * n)
            p.dar_dinero(paga, tr("La guardia de emergencias"))
            texto.append(AJ.frase("frases_paga", euros=euros(paga)))
        p.decir(_may(" ".join(texto)), True)
        if n:
            p.cambiar_ciudadania(AJ("prestigio_salvado") * n + AJ("prestigio_grave") * e.graves)
            p.cm_suceso("rescate_heroico", n=n)                  # la calle lo cuenta (crimen_memoria.py)
            p.pe_apuntar("rescate_grave", que=e.titulo)          # y el periódico de mañana (periodico.py)
            self._confianza(e.barrio, AJ("confianza_salvado") * n)
            p.sis.estilos.al_ayudar()                            # la comunidad lo ve (estilos.py)
        if e.perdidos and AJ("animo_perdido") > 0:
            p.cambiar_animo(-AJ("animo_perdido") * len(e.perdidos))
        if e.al_acabar:
            e.al_acabar(n, total)

    # ------------------------------------------------------------------ el barrio que te conoce
    def _clave(self, b):
        return f"{b.get('mapa', '')}:{b.get('id', '')}"

    def _confianza(self, b, n):
        if not b or not b.get("id"):
            return
        r = self.st.barrios.setdefault(self._clave(b), {"nombre": b.get("nombre", ""), "confianza": 0.0, "saludo": -1, "aviso": -1})
        r["confianza"] = max(0.0, min(AJ("confianza_max"), num(r.get("confianza"), 0) + n * self.p.sis.estilos.factor("confianza_barrio")))

    def confianza_aqui(self):
        b = self.p.cm_barrio()
        if not b:
            return 0.0, None
        r = self.st.barrios.get(f"{self.p.mundo.id}:{b['id']}")
        return (num(r.get("confianza"), 0), r) if r else (0.0, None)

    def reconocen(self):
        return self.activo() and bool(self.p.cfg["rescates_reconocen"])

    def _al_tiempo(self, minutos, dt):
        p = self.p
        if not self.reconocen() or not self.st.barrios:
            return
        self._min += minutos
        if self._min < 20:
            return
        self._min = 0.0
        if p.j.veh is not None or p.mision or not (p.app.pila and p.app.pila[-1] is p):
            return
        c, r = self.confianza_aqui()
        if r is None or c < AJ("confianza_saludo") or r.get("saludo") == p.dia or random.uniform(0, 100) >= AJ("saludo_pct"):
            return
        r["saludo"] = p.dia
        p.son("murmullo", cat="ambiente", vol=0.5)
        p.decir(_may(AJ.frase("frases_saludo", barrio=r.get("nombre", ""))))

    def _al_dia(self, dia):
        p = self.p
        if not self.reconocen():
            return
        for r in self.st.barrios.values():
            r["confianza"] = max(0.0, num(r.get("confianza"), 0) - AJ("olvido_dia"))
        candidatos = [r for r in self.st.barrios.values() if num(r.get("confianza"), 0) >= AJ("confianza_aviso") and r.get("aviso") != dia]
        if not candidatos or random.uniform(0, 100) >= AJ("aviso_pct") * p.sis.estilos.factor("avisos_vecinos"):
            return
        self.aviso_vecino(random.choice(candidatos))

    def aviso_vecino(self, r, azar=random):
        """Un vecino de un barrio que te debe algo te avisa: un regalo, un consejo o una prueba para la redacción."""
        p = self.p
        avisos = [a for a in lista(p, "avisos_vecinos") if a.get("efecto") in EFECTOS_AVISO
                  and (a.get("efecto") != "prueba" or p.sis.informante.puede_recibir())]
        if not avisos:
            return None
        a = azar.choice(avisos)
        r["aviso"] = p.dia
        texto = _may(str(a.get("texto") or "").replace("{barrio}", r.get("nombre", "")))
        efecto, valor = a.get("efecto"), num(a.get("valor"), 0)
        if efecto == "prueba":
            extra = p.sis.informante.dar_prueba("vecinos", decir=False)
            texto += (" " + extra) if extra else ""
        elif efecto == "animo" and valor:
            p.cambiar_animo(valor)
        elif efecto == "dinero" and valor > 0:
            p.dar_dinero(int(valor), tr("Un regalo de tus vecinos"))
        p.son("movil", cat="interfaz", vol=0.6)
        p.sis.movil.notificar(texto)
        p.decir(texto)
        return a

    def resumen(self):
        st = self.st
        conocen = [r.get("nombre", "") for r in st.barrios.values() if num(r.get("confianza"), 0) >= AJ("confianza_saludo")]
        t = tr("Emergencias: {r} guardias, {s} personas sacadas, {x} que no pudiste sacar.").format(r=st.rescates, s=st.salvados, x=st.perdidos)
        if conocen:
            t += " " + tr("Te conocen en {lista}.").format(lista=", ".join(conocen))
        if st.recuerdos:
            t += " " + tr("Te acuerdas de {q}.").format(q=st.recuerdos[-1])
        return t


def opciones(lista_p, si_no, D):
    """Las opciones de los rescates, en Vida, reputación y consecuencias (menus_opciones.py, por vida_civica.py)."""
    return [
        lista_p("rescates_graves", tr("Rescates y emergencias graves"),
                {"normal": tr("normales"), "facil": tr("fáciles, con más tiempo"), "dificil": tr("difíciles, con menos tiempo"), "no": tr("no")},
                tr("Con normales, que es lo de serie, en el Parque de bomberos, en los hospitales y en el consultorio puedes hacer una guardia de emergencias "
                   "graves una vez al día, y en una catástrofe ayudar en el rescate: derrumbes, incendios en fábricas y choques de varios coches que se juegan "
                   "de oído. Te mueves con las flechas, oyes a cada persona atrapada desde donde está (quien grita fuerte está leve; quien casi no se oye, grave) "
                   "y decides a quién sacar primero, cerrando el gas o cortando las chispas, antes de que todo se venga abajo. No siempre se salva a todos. "
                   "Con fáciles, el techo y la gente aguantan la mitad más; con difíciles, menos. Con no, no hay guardias y el rescate de una catástrofe es "
                   "como antes. Solo jugando sin conexión.")),
        si_no("rescates_reconocen", tr("El barrio te reconoce tras un rescate"),
              tr("Con sí, que es lo de serie, el barrio donde sacaste a alguien te reconoce: por la calle te paran para darte las gracias, y los vecinos "
                 "confían en ti y te avisan de cosas (un regalo, un consejo o una prueba para tu contacto de la redacción). Se olvida poco a poco. "
                 "Con no, nada de esto."), depende=D("rescates_graves", cuando=lambda c: c["rescates_graves"] != "no")),
    ]
