"""Armas que piden limpieza, averías de tu coche y de tus locales (1.8.5, del estudio de otros juegos accesibles). Opciones
«desgaste_armas» y «averias_locales» (Opciones, Combate y dificultad; Vida, reputación y consecuencias).

- Cada arma de fuego tuya se ensucia con los disparos. Antes de que dé problemas, se avisa: «tu pistola necesita
  limpieza». Sucia del todo, apunta algo peor; nunca se encasquilla en mitad de un tiroteo. Se limpia en el armario de
  casa o en una armería, y vuelve a estar como nueva.
- Con las averías del vehículo (Opciones, Averías: pinchazos y revisiones), además de pinchar, con los kilómetros puede
  fallar el motor: primero se avisa (un ruido raro), y si no lo llevas al taller, no pasa de tres cuartos de su
  velocidad. Se arregla al pasar la revisión.
- Tus casas y negocios: de tarde en tarde, una gotera o la caldera. Mientras no lo arregles, en casa no descansas igual y
  el negocio da algo menos. Se arregla desde el menú del sitio, pagando.

Subsistema p.sis.desgaste; el estado en j.desgaste (estado_evolucion.py). Los números y las frases, en los datos
(evolucion.json, sección desgaste) y en el editor.
"""
import random

from . import contenido, combustible
from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar
from .menus import Opcion

AJ = Ajustes("desgaste", {
    "por_disparo_suave": 0.15, "por_disparo_realista": 0.4, "aviso": 30, "punteria_sucia": 0.12, "limpiar_precio": 30,
    "motor_km": 400, "motor_pct": 15, "motor_vel": 0.75,
    "averia_local_pct": 2, "averia_local_ingreso": 80, "averia_local_precio": 250, "averia_local_animo": 2,
}, {
    "frases_aviso_arma": [tr("Tu {arma} necesita limpieza: se ha ensuciado de tanto disparar. Se limpia gratis en el armario de casa o pagando en una armería.")],
    "frases_limpia": [tr("Limpias y engrasas {armas}. Como nuevas.")],
    "frases_motor_aviso": [tr("El motor de {coche} hace un ruido raro. Llévalo al taller antes de que vaya a más: se arregla al repararlo o al pasar la revisión.")],
    "frases_motor": [tr("El motor de {coche} falla: no pasa de tres cuartos de su velocidad hasta que lo arreglen en un taller, al repararlo o al pasar la revisión.")],
    "frases_averia_local": [tr("En {lugar} hay {averia}. Se arregla desde el menú del sitio.")],
    "averias_local": [tr("una gotera"), tr("la caldera rota"), tr("un problema con la luz"), tr("una tubería que pierde")],
}, cero=("por_disparo_suave", "por_disparo_realista", "punteria_sucia", "motor_pct", "averia_local_pct", "averia_local_animo"))


def _cfg(p, k, serie):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


@registrar
class Desgaste(Subsistema):
    nombre = "desgaste"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)
        eventos.escuchar("tiempo", self._al_tiempo)

    def _al_tiempo(self, minutos, dt=0.0):
        if self.j.desgaste.avisar:
            self.aviso_pendiente()

    # ------------------------------------------------------------------ las armas
    def modo_armas(self):
        v = _cfg(self.p, "desgaste_armas", "suave")
        return v if v in ("suave", "realista", "no") else "suave"

    def disparo(self, ident):
        """Al disparar (combate.py): se ensucia y devuelve lo que resta a la puntería (cero o negativo)."""
        p = self.p
        m = self.modo_armas()
        d = p.armas_d.get(ident) or {}
        if m == "no" or not contenido.permite(p, "desgaste") or d.get("tipo") != "fuego":
            return 0.0
        st = self.j.desgaste
        antes = float(st.armas.get(ident, 100.0))
        ahora = max(0.0, antes - AJ("por_disparo_" + m))
        st.armas[ident] = round(ahora, 2)
        if antes > AJ("aviso") >= ahora:
            st.avisar = ident                                     # se dice al acabar la pelea, no en medio
        return -AJ("punteria_sucia") if ahora <= 0 else 0.0

    def estado_arma(self, ident):
        return float(self.j.desgaste.armas.get(ident, 100.0))

    def sucias(self):
        return [i for i, v in self.j.desgaste.armas.items() if float(v) < 100 and i in self.p.j.armas]

    def limpiar(self, cobrar=False):
        p = self.p
        sucias = self.sucias()
        if not sucias:
            return tr("Tus armas están limpias.")
        if cobrar and not p.pagar(AJ.entero("limpiar_precio") * len(sucias)):
            return ""
        for i in sucias:
            self.j.desgaste.armas[i] = 100.0
        p.son("recarga", cat="interfaz")
        nombres = [(p.armas_d.get(i) or {}).get("nombre", i).lower() for i in sucias]
        return AJ.frase("frases_limpia", armas=", ".join(nombres))

    def aviso_pendiente(self):
        """Lo que se dice tras la pelea (cuando no hay nadie que vaya a por ti cerca)."""
        st = self.j.desgaste
        p = self.p
        if st.avisar and not any(getattr(q, "hostil", False) and not q.muerto for q in p.personas):
            nombre = (p.armas_d.get(st.avisar) or {}).get("nombre", st.avisar).lower()
            st.avisar = ""
            p.decir(AJ.frase("frases_aviso_arma", arma=nombre))

    def opciones_limpiar(self, Opcion, cobrar, refrescar=None):
        """En el armario de casa (gratis) y en una armería (pagando)."""
        if self.modo_armas() == "no" or not self.sucias():
            return []
        n = len(self.sucias())
        texto = tr("Limpiar tus armas: {n}").format(n=n) + (tr(", {e} euros").format(e=AJ.entero("limpiar_precio") * n) if cobrar else "")
        return [Opcion(texto, lambda: (self.p.app.decir(self.limpiar(cobrar), True), refrescar() if refrescar else None),
                       ayuda=tr("Quedan como nuevas: las armas de fuego se ensucian con los disparos y, sucias del todo, apuntan algo peor."))]

    # ------------------------------------------------------------------ el motor
    def rodar(self, v, metros):
        """realismo.rodar, con las averías: con los kilómetros, el motor puede avisar y fallar."""
        if getattr(v, "motor_roto", False) or combustible.deposito(v.modelo) <= 0:      # la bici no tiene motor que falle
            return
        km = float(getattr(v, "km", 0.0))
        tramo = AJ("motor_km")
        if int((km - metros / 1000.0) // tramo) < int(km // tramo):
            if getattr(v, "motor_aviso", False):
                if random.random() * 100 < AJ("motor_pct") * 3:
                    v.motor_roto = True
                    self.p.son("averia", xy=(v.x, v.y))
                    self.p.decir(AJ.frase("frases_motor", coche=v.nombre))
            elif random.random() * 100 < AJ("motor_pct"):
                v.motor_aviso = True
                self.p.son("reserva", cat="interfaz")
                self.p.decir(AJ.frase("frases_motor_aviso", coche=v.nombre))

    def factor_vel(self, v):
        return AJ("motor_vel") if getattr(v, "motor_roto", False) else 1.0

    def reparar_motor(self, v):
        v.motor_roto = False
        v.motor_aviso = False

    # ------------------------------------------------------------------ casas y negocios
    def averia_de(self, lid):
        return self.j.desgaste.locales.get(str(lid), "")

    def factor_negocio(self, l):
        return AJ("averia_local_ingreso") / 100.0 if self.averia_de(getattr(l, "id", "")) else 1.0

    def _al_dia(self, dia):
        p, st = self.p, self.j.desgaste
        if not _cfg(p, "averias_locales", True) or not contenido.permite(p, "desgaste"):
            return
        for lid in [k for k in st.locales if k not in p.j.propiedades]:
            st.locales.pop(lid)
        for lid in p.j.propiedades:
            l = p.lugares.get(lid)
            if l is None or l.tipo not in ("casa", "negocio") or lid in st.locales:
                continue
            if random.random() * 100 < AJ("averia_local_pct"):
                st.locales[lid] = random.choice(AJ.lista("averias_local") or [tr("una avería")])
                p.decir(AJ.frase("frases_averia_local", lugar=l.nombre, averia=st.locales[lid]))
        if any(p.lugares.get(k) is not None and p.lugares[k].tipo == "casa" for k in st.locales) and AJ("averia_local_animo"):
            p.cambiar_animo(-AJ("averia_local_animo"))

    def opciones_lugar(self, l):
        p = self.p
        if getattr(l, "tipo", "") == "armeria":
            return self.opciones_limpiar(Opcion, True)            # en una armería, pagando
        av = self.averia_de(getattr(l, "id", ""))
        if not av or getattr(l, "id", None) not in p.j.propiedades:
            return []

        def arreglar():
            if not self.averia_de(l.id):                          # ya arreglado: no se cobra otra vez (foro 1066)
                p.app.son("menu_borde")
                return p.app.decir(tr("Ya está arreglado."), True)
            if not p.sis.vida_mas.seguro("hogar") and not p.pagar(AJ.entero("averia_local_precio")):      # con el seguro de hogar, gratis (vida_mas.py)
                return
            self.j.desgaste.locales.pop(l.id, None)
            p.son("taller_golpe", cat="interfaz")
            p.app.decir(tr("Arreglado: {a}.").format(a=av), True)
        seguro = p.sis.vida_mas.seguro("hogar")
        return [Opcion(tr("Arreglar {a}: gratis, con tu seguro de hogar").format(a=av) if seguro else tr("Arreglar {a}: {e} euros").format(a=av, e=AJ.entero("averia_local_precio")), arreglar,
                       ayuda=tr("Mientras no se arregle, en casa no descansas igual y un negocio da algo menos."))]


def opciones(lista_p, si_no):
    return [
        lista_p("desgaste_armas", tr("Las armas se ensucian"),
                {"suave": tr("suave"), "realista": tr("realista"), "no": tr("no")},
                tr("Las armas de fuego se ensucian con los disparos. Antes de que dé problemas se avisa, siempre al acabar la pelea; sucias del todo apuntan algo peor, pero "
                   "nunca se encasquillan en mitad de un tiroteo. Se limpian gratis en el armario de casa o pagando en una armería. Con suave, que es lo de serie, se "
                   "ensucian despacio; con realista, mucho antes; con no, nunca.")),
        si_no("averias_locales", tr("Averías en tus casas y negocios"),
              tr("Con sí, que es lo de serie, de tarde en tarde hay una gotera, la caldera rota o un problema con la luz en una casa o un negocio tuyo. Mientras no lo "
                 "arregles desde el menú del sitio, en casa no descansas igual y el negocio da algo menos. Con no, nunca. En un servidor en línea no hay.")),
    ]
