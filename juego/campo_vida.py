"""La vida rural: tu casa rural, el concurso agropecuario, la verbena en la era, rescatar fauna, ayudar tras una catástrofe
y el prestigio que te ganas en la cooperativa.

- La casa rural es una casa tuya de verdad, comprada en un pueblo (Villaseca, Fuentefría, Cala Brava o lo que digan los
  datos): la acondicionas una vez (obras y licencia) y desde entonces alquilas sus habitaciones por noches. Los huéspedes
  vienen según la estación, el tiempo que hace, las fiestas del pueblo y tu prestigio; cada habitación ocupada cuesta su
  limpieza y su desayuno, y la casa tiene su gasto fijo cada día, haya huéspedes o no. Sigues pudiendo dormir en ella.
  Una casa con inquilino (alquiler.py) no puede ser casa rural, ni al revés.
- El concurso agropecuario: presentas lo mejor de tu ganado (ganaderia.py) y gana el más sano y mejor cuidado.
- La verbena en la era: la organizas y la pagas tú (la orquesta, la barra y los permisos); lo que deja depende de la
  gente que va, y si llueve de verdad en el juego, se moja y se va casi todo el mundo.
- Rescatar animales heridos por el campo y donar lo de tu granja cuando golpea una catástrofe (mundo_vida.py): no dan
  dinero, dan prestigio y el aprecio de los vecinos.
- El prestigio en la cooperativa (de 0 a 100) no paga nada por sí solo: hace que la cooperativa te pague mejor lo que
  da tu ganado. Si no haces nada por el pueblo, se olvida poco a poco.

Todo lo que se hace en la granja está en su menú (menus_granja.py, en la cooperativa); la casa rural, en el menú de la casa.
En un servidor, con la capacidad «vida». Números y frases en evolucion.json (ajuste «campo_vida»), con el editor.
Subsistema p.sis.campo_vida; el estado en j.campo_vida (estado_campo_vida.py).
"""
import random

from . import campo_lances as L
from . import contenido
from . import fiestas
from . import ganaderia as G
from . import trabajos_mundo as TM
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("campo_vida", {
    # la casa rural
    "obras_pct": 15, "licencia": 300, "euros_habitacion": 2500, "habitaciones_max": 6, "precio_noche": 35, "gasto_huesped": 8, "gasto_dia": 6,
    "ocupa_primavera": 45, "ocupa_verano": 70, "ocupa_otono": 35, "ocupa_invierno": 20, "ocupa_fiesta": 25, "ocupa_lluvia": 15,
    "ocupa_prestigio": 20, "tranquila_pct": 60, "resena_pct": 4, "desperfecto_pct": 3, "desperfecto_min": 40, "desperfecto_max": 160,
    # el concurso agropecuario
    "concurso_cada": 14, "concurso_horas": 4, "premio_1": 300, "premio_2": 120, "rival_min": 55, "rival_max": 92, "concurso_azar": 25, "concurso_perro": 6,
    # la verbena
    "verbena_cada": 14, "verbena_coste": 600, "verbena_horas": 5, "verbena_gente": 140, "verbena_gasto": 6, "verbena_lluvia_pct": 20, "verbena_fiesta_pct": 150,
    # rescates, catástrofes y prestigio
    "rescate_horas": 2, "rescate_pct": 45, "rescate_perro": 15, "rescate_ciudadania": 1.5, "donar_euros": 150, "donar_ciudadania": 3,
    "prestigio_bono_max": 10, "prestigio_olvido_dias": 7,
}, {
    "tipos_localidad": ["pueblo", "isla"],
    "frases_casa_lista": [tr("Acondicionas {casa} como casa rural: {euros} en obras y licencia. Tiene {n} habitaciones para huéspedes.")],
    "frases_casa_cierra": [tr("Cierras la casa rural de {casa}: vuelve a ser solo tu casa.")],
    "frases_casa_noche": [tr("Tu casa rural de {casa}: {huespedes} habitaciones ocupadas esta noche. Deja {euros} limpios.")],
    "frases_casa_vacia": [tr("Tu casa rural de {casa} no ha tenido huéspedes esta noche. Los gastos de la casa, {euros}, corren de tu cuenta.")],
    "frases_casa_resena": [tr("Un huésped de tu casa rural deja una reseña mala: se queja del ruido del gallo. Tu prestigio baja un poco.")],
    "frases_casa_desperfecto": [tr("En tu casa rural de {casa} se ha roto la caldera. El arreglo, {euros}, corre de tu cuenta.")],
    "frases_concurso_1": [tr("¡Primer premio en el concurso agropecuario! El jurado se queda con {animal}: {euros} y mucho prestigio en la cooperativa.")],
    "frases_concurso_2": [tr("Segundo premio en el concurso agropecuario con {animal}: {euros} y algo de prestigio.")],
    "frases_concurso_3": [tr("El jurado mira con cariño {animal}, pero hay ganado mejor cuidado. Te llevas un diploma y el aplauso del pueblo.")],
    "frases_verbena": [tr("La verbena en la era sale redonda: van unas {gente} personas y la barra deja {euros}. El pueblo no habla de otra cosa.")],
    "frases_verbena_lluvia": [tr("Empieza a llover en mitad de la verbena: la gente se va a casa y la barra solo deja {euros}. Los vecinos te lo agradecen igual.")],
    "frases_rescate": [tr("Encuentras un erizo atropellado en la cuneta y lo llevas al centro de recuperación de fauna. Se pondrá bien."),
                       tr("Hay una cigüeña con el ala rota junto al molino. La llevas con cuidado al centro de recuperación de fauna."),
                       tr("Un búho se ha enredado en una alambrada. Lo sueltas sin que se haga más daño y lo llevas a que lo curen."),
                       tr("Un corzo joven se ha quedado atrapado en una cerca. Lo liberas y se pierde entre los olivos.")],
    "frases_rescate_nada": [tr("Recorres el campo un par de horas, pero hoy no encuentras ningún animal que necesite ayuda.")],
    "frases_donar_granja": [tr("Llevas lo que tenías en la granja a los damnificados: {lista}. En la comarca no lo olvidarán.")],
    "frases_donar_euros": [tr("Donas {euros} para comida y mantas para los damnificados. En la comarca no lo olvidarán.")],
}, cero=("ocupa_fiesta", "ocupa_lluvia", "ocupa_prestigio", "resena_pct", "desperfecto_pct", "concurso_perro", "rescate_perro", "licencia",
         "verbena_lluvia_pct", "ocupa_invierno", "premio_2", "rescate_ciudadania", "donar_ciudadania", "prestigio_bono_max"))

AZAR = random.Random()                 # sus tiradas no tocan el azar del resto del juego
GRADOS_CASA = ("normal", "tranquila", "no")


@registrar
class CampoVida(Subsistema):
    nombre = "campo_vida"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    def si(self):
        return bool(self.p.cfg["campo_vida"]) and contenido.permite(self.p, "campo_vida")

    def st(self):
        return self.j.campo_vida

    def _listo(self, clave, dias):
        return int(self.p.dia) - int((self.st().ultima or {}).get(clave, -9999)) >= int(dias)

    def _marcar(self, clave):
        self.st().ultima = dict(self.st().ultima or {}, **{clave: int(self.p.dia)})

    def prestigio(self, n):
        st = self.st()
        st.coop = max(0, min(100, int(st.coop or 0) + int(n)))
        st.coop_dia = int(self.p.dia)

    def bono_precio(self):
        """Lo que sube por ciento lo que te paga la cooperativa por tu prestigio en ella (ganaderia.precio_hoy)."""
        if not self.si():
            return 0.0
        return float(self.st().coop or 0) * AJ("prestigio_bono_max") / 100.0

    def _ingresar(self, n):
        n = int(round(n))
        if n > 0:
            contenido.ingreso(self.p, "vida", n)
            self.j.banco += n
        return n

    # ------------------------------------------------------------------ la casa rural
    def grado_casa(self):
        g = self.p.cfg["casa_rural"]
        return g if g in GRADOS_CASA else "normal"

    def es_casa_rural(self, lid):
        return bool(lid) and self.st().casa == lid

    def casa(self):
        """El lugar de tu casa rural, o None (si la has vendido o ya no existe, se cierra sola cada medianoche)."""
        lid = self.st().casa
        return self.p.lug(lid) if lid else None

    def motivo_casa(self, l):
        """Por qué esa casa no puede ser casa rural; cadena vacía si puede."""
        p = self.p
        if self.grado_casa() == "no" or not self.si():
            return tr("Las casas rurales están apagadas en Opciones, El campo, la caza y la pesca.")
        if l is None or l.tipo != "casa" or l.id not in p.j.propiedades:
            return tr("Solo puede ser casa rural una casa tuya.")
        m = p.mapas.get(l.mapa)
        if m is None or m.tipo not in AJ.lista("tipos_localidad"):
            return tr("Una casa rural tiene que estar en un pueblo, no en la ciudad.")
        if p.alquilada(l.id):
            return tr("Esa casa la tiene alquilada un inquilino. Recupérala antes.")
        if self.st().casa and self.st().casa != l.id:
            return tr("Ya tienes una casa rural. Ciérrala antes de abrir otra.")
        return ""

    def habitaciones(self, l):
        return max(1, min(AJ.entero("habitaciones_max"), int(int(l.get("precio", 0) or 0) // max(1, AJ.entero("euros_habitacion")))))

    def coste_obras(self, l):
        return int(round(int(l.get("precio", 0) or 0) * AJ("obras_pct") / 100.0)) + AJ.entero("licencia")

    def abrir_casa(self, l):
        motivo = self.motivo_casa(l)
        if motivo:
            self.p.app.son("error")
            return motivo
        coste = self.coste_obras(l)
        if not self.p.pagar(coste):
            return ""
        self.st().casa = l.id
        self.p.son("llaves_local", cat="interfaz")
        return AJ.frase("frases_casa_lista", casa=self.p.nombre_lugar(l), euros=euros(coste), n=self.habitaciones(l))

    def cerrar_casa(self):
        l = self.casa()
        self.st().casa = ""
        return AJ.frase("frases_casa_cierra", casa=self.p.nombre_lugar(l) if l else tr("tu casa"))

    def ocupacion(self, l, azar=None):
        """El tanto por ciento de habitaciones que se llenan esta noche, según la estación, el tiempo, las fiestas y tu prestigio."""
        p = self.p
        est = TM.estacion(p)
        pct = AJ({"primavera": "ocupa_primavera", "verano": "ocupa_verano", "otoño": "ocupa_otono", "invierno": "ocupa_invierno"}.get(est, "ocupa_otono"))
        if p.fi_activo() and any(f.get("mapa") == l.mapa and p.fi_es_dia(f, p.dia) for f in fiestas.FIESTAS):
            pct += AJ("ocupa_fiesta")
        if p.lluvia:
            pct -= AJ("ocupa_lluvia")
        pct += AJ("ocupa_prestigio") * float(self.st().coop or 0) / 100.0
        if self.grado_casa() == "tranquila":
            pct *= AJ("tranquila_pct") / 100.0
        return max(0.0, min(100.0, pct))

    def _casa_noche(self, azar):
        st, p = self.st(), self.p
        l = self.casa()
        if l is None or l.id not in p.j.propiedades or p.alquilada(l.id) or self.grado_casa() == "no":
            if st.casa:
                st.casa = ""
            return
        pct = self.ocupacion(l)
        llenas = sum(1 for _ in range(self.habitaciones(l)) if azar.random() * 100 < pct)
        neto = llenas * (AJ.entero("precio_noche") - AJ.entero("gasto_huesped")) - AJ.entero("gasto_dia")
        neto += p.sis.despensa_campo.desayunos(llenas)          # los desayunos que salen de tu granja (despensa_campo.py)
        nombre = p.nombre_lugar(l)
        st.stats = dict(st.stats or {})
        st.stats["noches"] = int(st.stats.get("noches", 0) or 0) + llenas
        if neto > 0:
            self._ingresar(neto)
            st.stats["casa_ganado"] = int(st.stats.get("casa_ganado", 0) or 0) + neto
            p.decir(AJ.frase("frases_casa_noche", rng=azar, casa=nombre, huespedes=llenas, euros=euros(neto)))
        else:
            p.j.banco -= -neto
            p.decir(AJ.frase("frases_casa_vacia", rng=azar, casa=nombre, euros=euros(-neto)))
        if self.grado_casa() == "tranquila" or not llenas:
            return
        if azar.random() * 100 < AJ("resena_pct"):
            self.prestigio(-2)
            p.decir(AJ.frase("frases_casa_resena", rng=azar))
        if azar.random() * 100 < AJ("desperfecto_pct"):
            n = int(azar.uniform(AJ("desperfecto_min"), AJ("desperfecto_max")))
            p.j.banco -= n
            p.decir(AJ.frase("frases_casa_desperfecto", rng=azar, casa=nombre, euros=euros(n)))

    def opciones_casa(self, l, refrescar):
        """En el menú de una casa tuya de un pueblo: abrirla como casa rural, o cómo va y cerrarla."""
        if not self.si() or self.grado_casa() == "no" or l is None or l.tipo != "casa" or l.id not in self.p.j.propiedades:
            return []
        m = self.p.mapas.get(l.mapa)
        if m is None or m.tipo not in AJ.lista("tipos_localidad"):
            return []

        def hacer(fn):
            def f():
                t = fn()
                if t:
                    self.p.app.decir(t, True)
                refrescar()
            return f
        if self.es_casa_rural(l.id):
            cata = self.p.sis.despensa_campo.opciones_cata(l, hacer)      # una cata de lo que elaboras en el obrador (despensa_campo.py)
            return [Opcion(lambda: tr("Tu casa rural: {n} habitaciones a {euros} la noche. Esta temporada se llena alrededor de un {pct} por ciento").format(
                               n=self.habitaciones(l), euros=euros(AJ.entero("precio_noche")), pct=int(self.ocupacion(l))),
                           hacer(self.cerrar_casa),
                           ayuda=tr("Cada medianoche cobras las habitaciones ocupadas, menos su limpieza y su desayuno y el gasto fijo de la casa. Intro la cierra "
                                    "como casa rural: vuelve a ser solo tu casa."))] + cata
        if self.st().casa or self.p.alquilada(l.id):
            return []
        return [Opcion(tr("Abrir esta casa como casa rural: {euros} de obras y licencia").format(euros=euros(self.coste_obras(l))), hacer(lambda: self.abrir_casa(l)),
                       ayuda=tr("Alquilas sus {n} habitaciones por noches a quien viene al campo. Vienen más en verano y en las fiestas del pueblo, menos con lluvia "
                                "y en invierno, y más cuanto más prestigio tienes en la cooperativa. Sigues pudiendo dormir en ella.").format(n=self.habitaciones(l)))]

    # ------------------------------------------------------------------ el concurso, la verbena, los rescates y las catástrofes
    def concurso(self, ident, azar=AZAR):
        g = self.p.sis.ganaderia
        sp = G.especie(ident)
        if sp is None or not g.adultos(ident):
            return tr("No tienes animales de esos que presentar.")
        if not self._listo("concurso", AJ("concurso_cada")):
            return tr("El próximo concurso agropecuario es dentro de {n} días.").format(n=AJ.entero("concurso_cada") - (int(self.p.dia) - int(self.st().ultima.get("concurso", 0))))
        self._marcar("concurso")
        L.horas(self.p, AJ("concurso_horas"))
        nota = g.calidad_media(ident) + azar.uniform(0, AJ("concurso_azar")) + (AJ("concurso_perro") if g.perros_pastores() else 0.0)
        rivales = sorted((azar.uniform(AJ("rival_min"), AJ("rival_max")) for _ in range(3)), reverse=True)
        puesto = 1 + sum(1 for r in rivales if r > nota)
        animal = G.cuantos(sp, 1)
        self.st().stats = dict(self.st().stats or {}, concursos=int((self.st().stats or {}).get("concursos", 0) or 0) + 1)
        if puesto == 1:
            self.prestigio(6)
            self.p.son("aplausos", vol=0.7)
            return AJ.frase("frases_concurso_1", rng=azar, animal=animal, euros=euros(self._ingresar(AJ.entero("premio_1"))))
        if puesto == 2:
            self.prestigio(3)
            self.p.son("aplausos", vol=0.5)
            return AJ.frase("frases_concurso_2", rng=azar, animal=animal, euros=euros(self._ingresar(AJ.entero("premio_2"))))
        self.prestigio(1)
        return AJ.frase("frases_concurso_3", rng=azar, animal=animal)

    def verbena(self, azar=AZAR):
        if not self._listo("verbena", AJ("verbena_cada")):
            return tr("La última verbena está muy reciente: el pueblo no da para otra hasta dentro de {n} días.").format(
                n=AJ.entero("verbena_cada") - (int(self.p.dia) - int(self.st().ultima.get("verbena", 0))))
        if not self.p.pagar(AJ.entero("verbena_coste")):
            return ""
        self._marcar("verbena")
        L.horas(self.p, AJ("verbena_horas"))
        p = self.p
        gente = AJ("verbena_gente") * azar.uniform(0.7, 1.3) * (1.0 + float(self.st().coop or 0) / 200.0)
        if p.fi_activo() and any(f.get("mapa") == p.mundo.id for f in p.fi_ahora()):
            gente *= AJ("verbena_fiesta_pct") / 100.0
        self.prestigio(3)
        p.cambiar_ciudadania(1)
        if p.lluvia:
            caja = self._ingresar(gente * AJ("verbena_lluvia_pct") / 100.0 * AJ("verbena_gasto"))
            p.son("lluvia", vol=0.6)
            return AJ.frase("frases_verbena_lluvia", rng=azar, euros=euros(caja))
        caja = self._ingresar(gente * AJ("verbena_gasto"))
        p.son("fiesta_verbena", vol=0.7)
        return AJ.frase("frases_verbena", rng=azar, gente=int(gente), euros=euros(caja))

    def rescatar(self, azar=AZAR):
        if not self._listo("rescate", 1):
            return tr("Hoy ya has recorrido el campo buscando animales heridos. Mañana vuelve a mirar.")
        self._marcar("rescate")
        L.horas(self.p, AJ("rescate_horas"))
        pct = AJ("rescate_pct") + (AJ("rescate_perro") if self.p.sis.ganaderia.perros_pastores() else 0.0)
        if azar.random() * 100 >= pct:
            return AJ.frase("frases_rescate_nada", rng=azar)
        self.prestigio(2)
        self.p.cambiar_ciudadania(AJ("rescate_ciudadania"))
        self.st().stats = dict(self.st().stats or {}, rescates=int((self.st().stats or {}).get("rescates", 0) or 0) + 1)
        self.p.son("pajaro", vol=0.6)
        return AJ.frase("frases_rescate", rng=azar)

    def catastrofe_id(self):
        c = self.j.mundo_vida.catastrofe
        return int(c.get("dia", 0)) if c and c.get("fase") in ("golpe", "rescate", "reconstruccion") else 0

    def donar(self, de_granja):
        """Lo de tu granja (lo que da el ganado y la carne de la cámara) o dinero, para los damnificados de la catástrofe."""
        cid = self.catastrofe_id()
        if not cid:
            return tr("Ahora no hay ninguna catástrofe en la comarca.")
        if int(self.st().donado) == cid:
            return tr("Ya has ayudado en esta catástrofe.")
        p, g = self.p, self.p.sis.ganaderia
        if de_granja:
            valor = g.valor_productos() + g.valor_carne()
            if valor <= 0:
                return tr("No tienes nada en la granja que llevar.")
            lista = [x for x in (tr("lo que ha dado el ganado") if g.valor_productos() > 0 else "", tr("la carne de la cámara") if g.valor_carne() > 0 else "") if x]
            g.st().productos, g.st().calidad, g.st().carne = {}, {}, {}
            texto = AJ.frase("frases_donar_granja", lista=tr("{a} y {b}").format(a=lista[0], b=lista[1]) if len(lista) == 2 else lista[0])
        else:
            if not p.pagar(AJ.entero("donar_euros")):
                return ""
            valor = AJ.entero("donar_euros")
            texto = AJ.frase("frases_donar_euros", euros=euros(valor))
        self.st().donado = cid
        self.prestigio(min(10, 2 + int(valor // 100)))
        p.cambiar_ciudadania(AJ("donar_ciudadania"))
        p.son("donativo", vol=0.6)
        return texto

    # ------------------------------------------------------------------ cada día
    def _al_dia(self, dia=None, azar=AZAR):
        if not self.si():
            return
        st = self.st()
        if st.casa:
            self._casa_noche(azar)
        if int(st.coop or 0) > 0 and int(self.p.dia) - int(st.coop_dia or 0) >= AJ.entero("prestigio_olvido_dias"):
            st.coop = max(0, int(st.coop) - 1)
            st.coop_dia = int(self.p.dia)

    # ------------------------------------------------------------------ el menú de la granja
    def opciones_granja(self, Opcion_, refrescar=lambda: None):
        """Lo de la vida rural en el menú de tu granja (menus_granja.py)."""
        if not self.si():
            return []
        p, g = self.p, self.p.sis.ganaderia

        def hacer(fn):
            def f():
                t = fn()
                if t:
                    p.app.decir(t, True)
                refrescar()
            return f

        def concurso_menu():
            def volver():
                p.app.cerrar(sm)
                refrescar()
            ops = [Opcion(G.cuantos(sp, 1), (lambda s=sp["id"]: (p.app.decir(self.concurso(s) or "", True), volver())),
                          ayuda=tr("Gana el ganado más sano, mejor comido y sin enfermos. Tu perro pastor ayuda en la prueba de manejo."))
                   for sp in G.ESPECIES if g.adultos(sp["id"])]
            sm = Menu(p.app, tr("¿Qué presentas al concurso?"), ops + [Opcion(tr("Volver"), volver, ayuda=tr("Vuelve a tu granja. También sirve Escape."))])
            p.app.abrir(sm)
        lista = [Opcion(lambda: tr("Tu prestigio en la cooperativa: {n} de 100. Te pagan un {pct} por ciento más por lo que da tu ganado").format(
                            n=int(self.st().coop or 0), pct=int(self.bono_precio())),
                        ayuda=tr("Sube con los concursos, las verbenas, los rescates de fauna y la ayuda en las catástrofes; se olvida poco a poco si no haces nada."))]
        if any(g.adultos(sp["id"]) for sp in G.ESPECIES):
            lista.append(Opcion(tr("Presentarte al concurso agropecuario"), concurso_menu,
                                ayuda=tr("Cada {n} días. Primer premio, {e1}; segundo, {e2}; y prestigio en la cooperativa.").format(
                                    n=AJ.entero("concurso_cada"), e1=euros(AJ.entero("premio_1")), e2=euros(AJ.entero("premio_2")))))
        lista.append(Opcion(lambda: (tr("Organizar una verbena en la era: {euros}. Ahora está lloviendo") if p.lluvia
                                     else tr("Organizar una verbena en la era: {euros}")).format(euros=euros(AJ.entero("verbena_coste"))),
                            hacer(self.verbena),
                            ayuda=tr("Pagas la orquesta, la barra y los permisos; la barra deja según la gente que va, más en las fiestas del pueblo y con prestigio. "
                                     "Si llueve, la gente se va. Cada {n} días como mucho.").format(n=AJ.entero("verbena_cada"))))
        lista.append(Opcion(tr("Recorrer el campo buscando animales heridos"), hacer(self.rescatar),
                            ayuda=tr("Un par de horas, una vez al día. Si encuentras alguno, lo llevas al centro de recuperación de fauna: no da dinero, da prestigio y "
                                     "el aprecio de los vecinos. Tu perro pastor ayuda a encontrarlos.")))
        if self.catastrofe_id() and int(self.st().donado) != self.catastrofe_id():
            if g.valor_productos() + g.valor_carne() > 0:
                lista.append(Opcion(tr("Llevar lo de tu granja a los damnificados"), hacer(lambda: self.donar(True)),
                                    ayuda=tr("Lo que ha dado el ganado y la carne de la cámara, para quien lo ha perdido todo. Mucho prestigio.")))
            lista.append(Opcion(tr("Donar {euros} para los damnificados").format(euros=euros(AJ.entero("donar_euros"))), hacer(lambda: self.donar(False)),
                                ayuda=tr("Para comida y mantas. Sube tu prestigio en la cooperativa.")))
        return lista


def opciones(si_no, lista_p):
    return [si_no("campo_vida", tr("Vida rural"),
                  tr("Con sí, que es lo de serie, en el menú de tu granja te presentas al concurso agropecuario con tu ganado, organizas verbenas en la era (si "
                     "llueve de verdad, la gente se va), buscas animales heridos para el centro de recuperación de fauna y ayudas en las catástrofes. Todo eso sube "
                     "tu prestigio en la cooperativa, que te paga mejor lo que da tu ganado. Con no, nada de esto. En un servidor en línea, con la vida diaria encendida.")),
            lista_p("casa_rural", tr("Casas rurales"), {"normal": tr("normal"), "tranquila": tr("tranquila"), "no": tr("no")},
                    tr("Una casa tuya en un pueblo se puede abrir como casa rural desde su menú: pagas las obras y la licencia, y alquilas sus habitaciones por noches. "
                       "Con normal, que es lo de serie, los huéspedes vienen según la estación, el tiempo, las fiestas y tu prestigio, y a veces hay reseñas malas o "
                       "algo se rompe. Con tranquila, vienen menos y nunca hay problemas. Con no, no hay casas rurales. Cada habitación ocupada tiene su gasto, y la "
                       "casa el suyo cada día."),
                    depende="campo_vida")]
