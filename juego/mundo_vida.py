"""El mundo y tu tiempo libre (1.8.6, issues 144, 141 y 147): viajes, la granja, salidas, la sociedad y las catástrofes.

- Viajes y vacaciones: desde el móvil, unos días fuera (lugares inventados del mundo del juego). Vuelves con el ánimo y la
  salud arriba; tus negocios siguen con su plantilla, y la casa vacía puede tener visita.
- La granja: compras una en el campo de Villaseca. Cada día da lo suyo, y si vas a ordeñar, recoger o dar de comer, más.
- Salidas: el zoo, el acuario, el parque, una ruta de senderismo o una noche de acampada. Cada una se oye y sube el ánimo.
- La sociedad: manifestaciones a las que te puedes unir (prestigio, a veces cargas), el sindicato de tu trabajo (te
  protege, pide cuota), donar sangre en el hospital, y huelgas (de transporte: no hay tren ni taxis ese día).
- Catástrofes en cuatro fases: el aviso, el golpe, el rescate y la reconstrucción. Un temporal, una riada o un incendio
  en el monte: se avisa antes, el día del golpe tus negocios cierran y la calle se vacía, puedes ayudar en el rescate
  (prestigio) y, en la reconstrucción, hay trabajo y los precios suben unos días.

Los números, los destinos, las salidas y las frases están en los datos (evolucion.json, ajuste_mundo_vida) y en el
editor. Cada parte con su opción (Opciones, Vida, reputación y consecuencias). Solo sin conexión. Subsistema
p.sis.mundo_vida; el estado en j.mundo_vida.
"""
import random
import re

from . import contenido
from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar
from .menus import Menu, Opcion
from .formato import euros

AJ = Ajustes("mundo_vida", {
    "viaje_dia": 180, "viaje_animo": 25, "robo_casa_pct": 15, "robo_casa": 800,
    "granja_precio": 40000, "granja_dia": 120, "faena_extra": 80, "faena_horas": 2,
    "salida_precio": 20, "salida_horas": 3, "salida_animo": 12,
    "manifestacion_pct": 6, "manifestacion_prestigio": 1, "carga_pct": 20, "carga_salud": 15,
    "sindicato_cuota": 10, "sangre_animo": 8, "sangre_salud": 10, "sangre_prestigio": 1, "huelga_pct": 3,
    "catastrofe_pct": 2, "rescate_prestigio": 3, "reconstruccion_dias": 5, "reconstruccion_paga": 400,
}, {
    "destinos": [tr("las Islas Coral|4"), tr("la Sierra Alta|3"), tr("Valdeluna, la ciudad de los canales|5"), tr("el desierto de Arenales|4")],
    "salidas": [tr("el zoo|zoo"), tr("el acuario|acuario"), tr("el parque|parque"), tr("una ruta de senderismo|senderismo"), tr("una noche de acampada|acampada")],
    "frases_viaje": [tr("Unos días en {destino}. Vuelves con el ánimo por las nubes.")],
    "frases_robo_casa": [tr("Al volver, tu casa tiene la puerta forzada: se han llevado {euros} en cosas.")],
    "frases_granja": [tr("La granja es tuya. Vacas, gallinas y un huerto que pide trabajo.")],
    "frases_faena": [tr("Ordeñas, recoges los huevos y riegas el huerto. Huele a campo.")],
    "frases_salida": [tr("Pasas la tarde en {sitio}. Te despejas.")],
    "frases_manifestacion": [tr("Hoy hay una manifestación en el centro por {causa}.")],
    "causas": [tr("los alquileres"), tr("el puerto"), tr("los sueldos"), tr("la sanidad")],
    "frases_unirte": [tr("Te unes a la manifestación. Gritos, pancartas y la ciudad mirando.")],
    "frases_carga": [tr("La policía carga contra la cabeza de la manifestación. Te llevas un golpe.")],
    "frases_sindicato": [tr("Te afilias al sindicato. Si te despiden, te defenderán.")],
    "frases_sangre": [tr("Donas sangre. Un zumo, una galleta y la sensación de haber hecho algo bien.")],
    "frases_huelga": [tr("Hoy hay huelga de transporte: ni trenes ni taxis.")],
    "frases_aviso": [tr("Aviso: mañana llega {cat}. Prepárate.")],
    "frases_golpe": [tr("¡{cat} golpea Puerto Bravo! La calle se vacía y los negocios cierran.")],
    "frases_rescate": [tr("Hoy es día de rescate tras {cat}. Puedes ayudar desde el móvil.")],
    "frases_ayudas": [tr("Ayudas a sacar a gente de sus casas y a repartir mantas. La ciudad no lo olvidará.")],
    "frases_reconstruccion": [tr("Empieza la reconstrucción tras {cat}: hay trabajo y los precios suben unos días.")],
    "frases_trabajo_obra": [tr("Una jornada quitando escombros y levantando paredes. Te pagan {euros}.")],
    "catastrofes": [tr("un temporal"), tr("una riada"), tr("un incendio en el monte")],
}, cero=("robo_casa_pct", "manifestacion_pct", "carga_pct", "huelga_pct", "catastrofe_pct"))
FASES = ("aviso", "golpe", "rescate", "reconstruccion")
SONIDO_SALIDA = {"zoo": "multitud", "acuario": "bajo_agua", "parque": "murmullo", "senderismo": "paso_hierba0", "acampada": "olas_casco"}
_AZAR = random.Random()                                         # sus tiradas no tocan el azar del resto del juego


def _cfg(p, k, serie=True):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


def _partes(lista):
    out = []
    for t in lista:
        partes = re.split(r"\|(?![^\[]*\])", t)               # sin partir dentro de [o|a]
        a, b = partes[0], (partes[1] if len(partes) > 1 else "")
        out.append((a.strip(), b.strip()))
    return out


@registrar
class MundoVida(Subsistema):
    nombre = "mundo_vida"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    def si(self, k):
        return _cfg(self.p, k) is not False and contenido.permite(self.p, "mundo_vida")

    def st(self):
        return self.j.mundo_vida

    def _aviso(self, t):
        try:
            self.p.sis.movil.notificar(t)
        except AttributeError:
            pass
        self.p.decir(t)

    # ------------------------------------------------------------------ cada día
    def _al_dia(self, dia=None, azar=_AZAR):
        p, st = self.p, self.st()
        st.manifestacion = ""
        st.huelga = False
        if self.si("sociedad"):
            if azar.random() * 100 < AJ("manifestacion_pct"):
                st.manifestacion = azar.choice(AJ.lista("causas"))
                self._aviso(AJ.frase("frases_manifestacion", rng=azar, causa=st.manifestacion))
            if azar.random() * 100 < AJ("huelga_pct"):
                st.huelga = True
                self._aviso(AJ.frase("frases_huelga", rng=azar))
            if st.sindicato:
                p.j.banco -= AJ.entero("sindicato_cuota") if p.dia % 7 == 0 else 0
        if st.granja and self.si("granja"):
            contenido.ingreso(p, "vida", AJ.entero("granja_dia"))      # en un servidor que lo tiene en privado, se justifica (contenido.py)
            p.j.banco += AJ.entero("granja_dia")
        if self.si("catastrofes"):
            self._catastrofe_dia(azar)

    # ------------------------------------------------------------------ catástrofes
    def _catastrofe_dia(self, azar):
        st = self.st()
        c = st.catastrofe
        if not c:
            if azar.random() * 100 < AJ("catastrofe_pct"):
                st.catastrofe = {"cat": azar.choice(AJ.lista("catastrofes")), "fase": "aviso", "dia": self.p.dia}
                self._aviso(AJ.frase("frases_aviso", rng=azar, cat=st.catastrofe["cat"]))
            return
        i = FASES.index(c["fase"]) if c["fase"] in FASES else 0
        if c["fase"] == "reconstruccion" and self.p.dia - int(c["dia"]) < AJ.entero("reconstruccion_dias"):
            return
        if i + 1 >= len(FASES):
            st.catastrofe = {}
            return
        c["fase"], c["dia"] = FASES[i + 1], self.p.dia
        c["ayudado"] = False
        if c["fase"] == "golpe":
            self.p.son("trueno", vol=0.8)
        self._aviso(AJ.frase("frases_" + c["fase"], rng=azar, cat=c["cat"]))

    def fase(self):
        c = self.st().catastrofe
        return c.get("fase", "") if c else ""

    def factor_negocios(self):
        """clientela, vía negocios_vivos: el día del golpe, los negocios cierran."""
        return (0.1 if self.fase() == "golpe" and self.si("catastrofes") else 1.0) * self.p.sis.fases.factor("negocios")      # y los sucesos de varios días

    def ayudar_rescate(self):
        p, c = self.p, self.st().catastrofe
        if not c or c.get("fase") != "rescate" or c.get("ayudado"):
            return tr("Ahora no hay rescate en el que ayudar.")
        c["ayudado"] = True
        if p.sis.emergencias.catastrofe() is not None:          # con los rescates graves, se juega de oído (emergencias.py)
            return ""
        if hasattr(p, "pasar_horas"):
            p.pasar_horas(4)
        if hasattr(p, "cambiar_ciudadania"):
            p.cambiar_ciudadania(AJ("rescate_prestigio"))
        return AJ.frase("frases_ayudas")

    def trabajar_obra(self):
        p, c = self.p, self.st().catastrofe
        if not c or c.get("fase") != "reconstruccion":
            return tr("Ahora no hay obras de reconstrucción.")
        if c.get("obra") == p.dia:
            return tr("Hoy ya has trabajado en la obra.")
        c["obra"] = p.dia
        if hasattr(p, "pasar_horas"):
            p.pasar_horas(6)
        n = AJ.entero("reconstruccion_paga")
        contenido.ingreso(p, "vida", n)      # en un servidor que lo tiene en privado, se justifica (contenido.py)
        p.dar_dinero(n)
        return AJ.frase("frases_trabajo_obra", euros=euros(n))

    # ------------------------------------------------------------------ viajes, granja y salidas
    def viajar(self, destino, dias, azar=_AZAR):
        p, j = self.p, self.j
        coste = AJ.entero("viaje_dia") * dias
        if j.estrellas:
            return tr("Con la policía detrás no te dejan embarcar.")
        if not p.pagar(coste):
            return ""
        if hasattr(p, "pasar_horas"):
            p.pasar_horas(24 * dias)
        if hasattr(p, "cambiar_animo"):
            p.cambiar_animo(AJ("viaje_animo"))
        j.salud = j.salud_max
        t = AJ.frase("frases_viaje", rng=azar, destino=destino)
        casas = [x for x in j.propiedades if p.lugares.get(x) is not None and getattr(p.lugares[x], "tipo", "") != "negocio"]
        if casas and azar.random() * 100 < AJ("robo_casa_pct"):
            n = min(int(j.banco), AJ.entero("robo_casa"))
            j.banco -= n
            t += " " + AJ.frase("frases_robo_casa", rng=azar, euros=euros(n))
        self.st().viajes += 1
        return t

    def comprar_granja(self):
        p, st = self.p, self.st()
        if st.granja:
            return tr("Ya tienes una granja.")
        if not p.pagar(AJ.entero("granja_precio")):
            return ""
        st.granja = True
        return AJ.frase("frases_granja")

    def faena(self):
        p, st = self.p, self.st()
        if not st.granja:
            return ""
        if st.faena == p.dia:
            return tr("Hoy ya has hecho las faenas.")
        st.faena = p.dia
        if hasattr(p, "pasar_horas"):
            p.pasar_horas(AJ("faena_horas"))
        p.son("vaca", vol=0.6)
        contenido.ingreso(p, "vida", AJ.entero("faena_extra"))      # en un servidor que lo tiene en privado, se justifica (contenido.py)
        p.j.banco += AJ.entero("faena_extra")
        return AJ.frase("frases_faena")

    def salir(self, sitio, clave):
        p = self.p
        if not p.pagar(AJ.entero("salida_precio")):
            return ""
        p.son(SONIDO_SALIDA.get(clave, "murmullo"), vol=0.6)
        if hasattr(p, "pasar_horas"):
            p.pasar_horas(AJ("salida_horas"))
        if hasattr(p, "cambiar_animo"):
            p.cambiar_animo(AJ("salida_animo"))
        return AJ.frase("frases_salida", sitio=sitio)

    # ------------------------------------------------------------------ la sociedad
    def unirte(self, azar=_AZAR):
        p, st = self.p, self.st()
        if not st.manifestacion:
            return tr("Hoy no hay manifestación.")
        st.manifestacion = ""
        p.son("multitud", vol=0.7)
        if hasattr(p, "pasar_horas"):
            p.pasar_horas(2)
        if hasattr(p, "cambiar_ciudadania"):
            p.cambiar_ciudadania(AJ("manifestacion_prestigio"))
        t = AJ.frase("frases_unirte", rng=azar)
        if azar.random() * 100 < AJ("carga_pct"):
            p.j.salud = max(1.0, float(p.j.salud) - AJ("carga_salud"))
            t += " " + AJ.frase("frases_carga", rng=azar)
        return t

    def donar_sangre(self):
        p, st = self.p, self.st()
        if p.dia - int(st.sangre) < 60:
            return tr("Hace poco que donaste: vuelve dentro de unas semanas.")
        st.sangre = p.dia
        p.j.salud = max(1.0, float(p.j.salud) - AJ("sangre_salud"))
        if hasattr(p, "cambiar_animo"):
            p.cambiar_animo(AJ("sangre_animo"))
        if hasattr(p, "cambiar_ciudadania"):
            p.cambiar_ciudadania(AJ("sangre_prestigio"))
        return AJ.frase("frases_sangre")

    def huelga_transporte(self):
        return self.si("sociedad") and bool(self.st().huelga)

    # ------------------------------------------------------------------ menús
    def opciones_lugar(self, l):
        p = self.p
        if l is None or not contenido.permite(p, "mundo_vida"):
            return []
        decir = (lambda fn: (lambda: p.app.decir(fn() or "", True)))
        out = []
        if getattr(l, "tipo", "") == "hospital" and self.si("sociedad"):
            out.append(Opcion(tr("Donar sangre"), decir(self.donar_sangre), ayuda=tr("Cada dos meses como mucho. Te deja algo flojo, pero sube el ánimo y el prestigio.")))
        return out

    def opciones_movil(self, Opcion_):
        p, st = self.p, self.st()
        if not contenido.permite(p, "mundo_vida"):
            return []
        partes = [k for k in ("viajes", "granja", "salidas", "sociedad", "catastrofes") if self.si(k)]
        if not partes:
            return []
        return [Opcion_(tr("Tiempo libre y ciudad"), self.menu, ayuda=tr("Viajes, la granja, salidas, manifestaciones, el sindicato y lo que pasa cuando golpea una catástrofe."))]

    def menu(self):
        p, st = self.p, self.st()

        def decir(fn):
            def f():
                t = fn()
                if t:
                    p.app.decir(t, True)
                m.refrescar(False)
            return f

        def submenu(titulo, opciones):
            def f():
                sm = Menu(p.app, titulo, opciones + [Opcion(tr("Volver"), lambda: p.app.cerrar(sm))])
                p.app.abrir(sm)
            return f

        def ops():
            lista = []
            if self.si("viajes"):
                lista.append(Opcion(tr("Irte de viaje"), submenu(tr("¿Adónde?"), [
                    Opcion(tr("{d}: {n} días, {euros}").format(d=d, n=n, euros=euros(AJ.entero("viaje_dia") * int(n or 3))),
                           (lambda d=d, n=n: (p.app.cerrar(p.app.pila[-1]), p.app.decir(self.viajar(d, int(n or 3)) or "", True))),
                           ayuda=tr("Pasan esos días. Vuelves con el ánimo y la salud arriba.")) for d, n in _partes(AJ.lista("destinos"))]),
                                    ayuda=tr("Unos días fuera de Puerto Bravo.")))
            if self.si("granja"):
                if not st.granja:
                    lista.append(Opcion(tr("Comprar una granja en Villaseca: {euros}").format(euros=euros(AJ.entero("granja_precio"))), decir(self.comprar_granja),
                                        ayuda=tr("Da algo cada día, y más si vas a hacer las faenas.")))
                else:
                    lista.append(Opcion(tr("Hacer las faenas de la granja"), decir(self.faena), ayuda=tr("Un par de horas: ordeñar, recoger huevos y regar. Da más.")))
            if self.si("salidas"):
                lista.append(Opcion(tr("Una salida"), submenu(tr("¿Adónde vas?"), [
                    Opcion(tr("{s}: {euros}").format(s=s, euros=euros(AJ.entero("salida_precio"))), (lambda s=s, k=k: (p.app.cerrar(p.app.pila[-1]), p.app.decir(self.salir(s, k) or "", True))),
                           ayuda=tr("Unas horas. Sube el ánimo.")) for s, k in _partes(AJ.lista("salidas"))]),
                                    ayuda=tr("El zoo, el acuario, el parque, senderismo o acampada.")))
            if self.si("sociedad"):
                if st.manifestacion:
                    lista.append(Opcion(tr("Unirte a la manifestación por {c}").format(c=st.manifestacion), decir(self.unirte),
                                        ayuda=tr("Sube tu prestigio. A veces la policía carga.")))
                lista.append(Opcion(lambda: tr("Darte de baja del sindicato") if st.sindicato else tr("Afiliarte al sindicato: {euros} a la semana").format(euros=euros(AJ.entero("sindicato_cuota"))),
                                    decir(lambda: (setattr(st, "sindicato", not st.sindicato), AJ.frase("frases_sindicato") if st.sindicato else tr("Te das de baja."))[1]),
                                    ayuda=tr("Te defiende si te despiden de tu trabajo.")))
            fase = self.fase()
            if fase == "rescate":
                lista.append(Opcion(tr("Ayudar en el rescate"), decir(self.ayudar_rescate), ayuda=tr("Unas horas. Mucho prestigio.")))
            elif fase == "reconstruccion":
                lista.append(Opcion(tr("Trabajar en la reconstrucción"), decir(self.trabajar_obra), ayuda=tr("Una jornada en las obras, pagada.")))
            lista.append(Opcion(tr("Volver"), lambda: p.app.cerrar(m)))
            return lista
        m = Menu(p.app, tr("Tiempo libre y ciudad"), ops)
        p.app.abrir(m)


def opciones(si_no):
    return [si_no("viajes", tr("Viajes y vacaciones"),
                  tr("Con sí, que es lo de serie, desde el móvil te vas unos días de viaje: vuelves con el ánimo y la salud arriba, y la casa vacía puede tener visita. Con no, no.")),
            si_no("granja", tr("La granja"),
                  tr("Con sí, que es lo de serie, puedes comprar una granja en Villaseca que da cada día, y más si haces las faenas. Con no, no se vende.")),
            si_no("salidas", tr("Salidas: zoo, acuario, parque, senderismo y acampada"),
                  tr("Con sí, que es lo de serie, desde el móvil sales al zoo, al acuario, al parque, de ruta o de acampada, y sube el ánimo. Con no, no salen.")),
            si_no("sociedad", tr("La sociedad: manifestaciones, sindicato, donar sangre y huelgas"),
                  tr("Con sí, que es lo de serie, hay manifestaciones a las que te puedes unir, un sindicato, se dona sangre en el hospital y algunos días hay huelga de "
                     "transporte. Con no, nada de esto.")),
            si_no("catastrofes", tr("Catástrofes"),
                  tr("Con sí, que es lo de serie, de tarde en tarde llega un temporal, una riada o un incendio en el monte, en cuatro fases: el aviso, el golpe (los "
                     "negocios cierran), el rescate (puedes ayudar) y la reconstrucción (hay trabajo). Con no, nunca."))]
