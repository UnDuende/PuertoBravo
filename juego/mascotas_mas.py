"""Más cosas con tu perro, y un gato en casa (1.8.5, del estudio de otros juegos accesibles). Opción «mascotas_mas»
(Opciones, Vida, reputación y consecuencias).

- El perro, en su menú (Mayúsculas Y): «Quédate aquí» (espera en la calle donde está) y «Ven»; «Vigila el coche», junto
  a tu vehículo aparcado: mientras lo vigila, no te lo roban; y llevarlo al veterinario, en la protectora.
- Su salud: de vez en cuando se pone malo (sin vacunar, más a menudo). Enfermo, no busca ni defiende y tiene más
  hambre, hasta que lo lleva el veterinario. La vacuna dura un tiempo.
- Primero su ladrido o su gemido y luego la frase: los avisos del perro no se pisan con su sonido.
- Un gato en casa: se adopta en la protectora y vive en una casa tuya, siempre la misma hasta que lo cambies. No sale
  contigo. Si le das de comer y le haces caso, te sube el ánimo cuando llegas a esa casa; si lo olvidas, se esconde.
- Dónde vive cada animal, el móvil «Tus animales» y el vecino que los cuida: mascotas_hogar.py y menus_animales.py. Los
  perros que guardan tus sitios, varios perros y el rastreo de personas: perros_guardia.py (foro, mensaje 1327).

Subsistema p.sis.mascotas; el estado en j.mascotas_mas (estado_evolucion.py). Los números y las frases, en los datos
(evolucion.json, sección mascotas_mas) y en el editor.
"""
import random

from . import mascotas_hogar as H
from . import menus_animales
from . import perros
from . import perros_guardia as PG
from .i18n import tr
from .mascotas_aj import AJ                                     # noqa: F401  (el editor lee mascotas_mas.AJ)
from .subsistemas import Subsistema, registrar
from .menus import Menu, Opcion


def activo(p):
    try:
        return bool(p.cfg["mascotas_mas"])
    except (KeyError, TypeError, AttributeError):
        return True


@registrar
class Mascotas(Subsistema):
    nombre = "mascotas"

    def __init__(self, p):
        super().__init__(p)
        self._visto = None                                       # tus propiedades y alquileres la última vez que se revisó

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)
        eventos.escuchar("tiempo", self._al_tiempo)

    # ------------------------------------------------------------------ dónde vive cada uno
    def _al_tiempo(self, minutos=0, dt=0):
        """Si cambian tus propiedades (vendes, alquilas, pierdes una casa), cada animal que se queda sin su casa se muda."""
        j = self.j
        if not (j.perro or j.mascotas_mas.gato or j.mascotas_mas.perros):
            return
        firma = (tuple(j.propiedades), tuple(sorted(getattr(j, "alquiladas", None) or {})), tuple(j.territorios), j.perro_en_casa)
        if firma == self._visto:
            return
        self._visto = firma
        self.revisar()

    def revisar(self, decir=True):
        """Muda a los animales cuya casa o sitio ya no es tuyo, y lo dice (al móvil también; con decir=False, solo al móvil).
        Devuelve las frases."""
        p = self.p
        textos = H.revisar(p) + (PG.revisar(p) if H.activo(p) else [])
        if p.j.perro and not p.j.perro_en_casa and p.perro() is None and p.mundo.tipo != "mar" and textos:
            p.crear_perro()                                      # se ha quedado sin casa: vuelve contigo
        for t in textos:
            p.sis.movil.notificar(t)
            if decir:
                p.decir(t)
        self._visto = None
        return textos

    def casa_perro(self):
        """La casa donde te espera tu perro, si está en casa."""
        return H.casa_perro(self.p)

    def perro_vive_en(self, l):
        """¿Espera tu perro en esta casa? (menus_lugar: «te espera en casa» solo en la suya)."""
        return H.perro_vive_en(self.p, l)

    def antes_de_alquilar(self, l, seguir):
        H.antes_de_alquilar(self.p, l, seguir)

    def al_dejar_casa(self, l, otra):
        """venta_casa.vender: los animales de esa casa y los perros que la guardan se van a la otra. Devuelve las frases."""
        return H.al_dejar_casa(self.p, l, otra) + (PG.al_dejar_lugar(self.p, l, otra) if H.activo(self.p) else [])

    def opcion_movil(self):
        return menus_animales.opcion_movil(self.p)

    # ------------------------------------------------------------------ los perros que guardan
    def repele(self, tipo, ident):
        """Alguien intenta entrar en un sitio tuyo (capo, locales, honrado): True si un perro lo impide."""
        return PG.repele(self.p, tipo, ident)

    def defensa(self, tipo, ident, clave):
        """Lo que suman los perros que guardan una sede o un barrio a su defensa (clave: el número de los datos, por punto de protección)."""
        return PG.defensa(self.p, tipo, ident, AJ(clave))

    def aviso(self, tipo, ident):
        return PG.aviso(self.p, tipo, ident)

    def cabe_otro_perro(self):
        return PG.total(self.p) < PG.max_perros(self.p) or not activo(self.p)

    # ------------------------------------------------------------------ el perro
    def perro_quieto(self, d, dt):
        """extras3.actualizar_perro: si le has dicho que espere o que vigile el coche, se queda en su sitio. True si se queda."""
        st = self.j.mascotas_mas
        if not activo(self.p) or not st.espera:
            return False
        x, y = st.espera
        if d.dist(x, y) > 1.5:
            self.p._andar_hacia(d, x, y, 3.2, dt)
        return True

    def vigila(self, v):
        """¿Tu perro vigila ese vehículo aparcado? (robo_vehiculos.py: así no te lo roban)."""
        st = self.j.mascotas_mas
        if not activo(self.p) or not st.espera or not st.vigila or v is None:
            return False
        from math import hypot
        return hypot(v.x - st.espera[0], v.y - st.espera[1]) <= AJ("vigila_metros")

    def _frase(self, clave):
        return AJ.frase(clave, perro=self.p.j.perro or tr("Tu perro"), gato=self.j.mascotas_mas.gato.get("nombre", ""))

    def opciones_perro(self, Opcion, refrescar):
        """En el menú del perro (menus_extra.menu_perro)."""
        p, st = self.p, self.j.mascotas_mas
        if not activo(p) or p.j.perro_en_casa or p.perro() is None:
            return []
        d = p.perro()

        def esperar(vigilar=False):
            def g():
                st.espera, st.vigila = [d.x, d.y], vigilar
                p.sis.avisos.sonar_y_decir("ladrido", self._frase("frases_vigila" if vigilar else "frases_espera"), True)
                refrescar()
            return g

        def venir():
            st.espera, st.vigila = None, False
            p.sis.avisos.sonar_y_decir("ladrido", self._frase("frases_ven"), True)
            refrescar()
        ops = []
        if st.espera:
            ops.append(Opcion(tr("Ven"), venir, ayuda=tr("Deja de esperar y vuelve a tu lado.")))
        else:
            ops.append(Opcion(tr("Quédate aquí"), esperar(), ayuda=tr("Se queda en este sitio mientras tú sigues. Ven lo trae de vuelta.")))
            coche = next((v for v in getattr(p, "vehiculos", []) if getattr(v, "propio", False) and v is not p.j.veh and v.dist(*p.pos()) <= AJ("vigila_metros")), None) \
                if hasattr(p, "vehiculos") else None
            if coche is not None:
                ops.append(Opcion(tr("Vigila el coche"), esperar(True), ayuda=tr("Se tumba junto a tu vehículo aparcado: mientras lo vigila, no te lo roban.")))
        if st.enfermo:
            ops.append(Opcion(tr("Está enfermo: llévalo al veterinario de la protectora"), ayuda=tr("Enfermo no busca ni defiende, y tiene más hambre.")))
        if PG.rastreo_modo(p) != "no":
            ops.append(Opcion(tr("Rastrear a una persona por el olfato"), self.rastrear,
                              ayuda=tr("Busca a los tuyos heridos o que se han quedado atrás, a quien buscas en una misión, al testigo o a la persona que sigues en un caso de "
                                       "detective y a la mascota perdida que buscas. Si hay varios, eliges a quién. Llega más lejos cuanto mejor olfato tiene su raza y más "
                                       "adiestrado está, y te lo marca en el GPS.")))
        return ops

    def rastrear(self):
        p = self.p
        app = p.app
        motivo = PG.rastreo_motivo(p)
        if motivo:
            app.son("error")
            p.decir(motivo, True)
            return
        hay = PG.candidatos(p)
        while app.pila and app.pila[-1] is not p:
            app.cerrar(app.pila[-1])
        if not hay:
            d = p.perro()
            p.son("perro_olfatea", xy=(d.x, d.y), ref=4, maxd=40)
            p.decir(perros.huecos(p, AJ.frase("frases_rastreo_nada")), True)
            return
        if len(hay) == 1:
            PG.rastrear(p, hay[0])
            return

        def f(c):
            def g():
                app.cerrar(m)
                PG.rastrear(p, c)
            return g
        m = Menu(app, tr("¿A quién rastrea {perro}?").format(perro=p.j.perro),
                 [Opcion(tr("{quien}, a {m} metros").format(quien=c[1], m=int(c[0])), f(c), ayuda=tr("Sigue su rastro y te lo marca en el GPS.")) for c in hay] + [Opcion(tr("Volver"), lambda: app.cerrar(m))])
        app.abrir(m)

    def enfermo(self):
        return activo(self.p) and self.j.mascotas_mas.enfermo

    def opciones_protectora(self, Opcion):
        """En la protectora: el veterinario, la vacuna y adoptar un gato."""
        p, st = self.p, self.j.mascotas_mas
        if not activo(p):
            return []
        ops = []
        if p.j.perro:
            precio = AJ.entero("veterinario_precio") if st.enfermo else AJ.entero("vacuna_precio")

            def vet():
                if not p.pagar(precio):
                    return
                st.enfermo, st.vacuna = False, p.dia + AJ.entero("vacuna_dias")
                p.sis.avisos.sonar_y_decir("ladrido", self._frase("frases_cura"), True)
            vacunado = st.vacuna >= p.dia
            ops.append(Opcion(tr("Veterinario para {perro}: {e} euros").format(perro=p.j.perro, e=precio) + (tr(". Vacunado hasta el día {d}").format(d=st.vacuna) if vacunado else ""), vet,
                              ayuda=tr("Cura a tu perro si está enfermo y le pone la vacuna, que le protege unos días.")))
        if not st.gato:
            nombre = random.choice(AJ.lista("nombres_gato") or [tr("Mishi")])
            sexo = random.choice("hm")

            def adoptar():
                casa = H.preferida(p)
                if casa is None:
                    p.app.decir(tr("Para un gato hace falta una casa tuya sin alquilar."), True)
                    return
                if not p.pagar(AJ.entero("gato_precio")):
                    return
                st.gato = {"nombre": nombre, "vinculo": 30, "hambre": 0, "casa": casa.id, "sexo": sexo}
                p.son("mascota_gato", cat="interfaz")
                p.app.decir(tr("{n} se viene a vivir a {c}. Allí le darás de comer y le harás caso, en el menú de la casa. En el móvil, Tus animales, l{o} cambias de casa.")
                            .replace("{o}", "a" if sexo == "m" else "o").format(n=nombre, c=p.nombre_lugar(casa)), True)
            ops.append(Opcion(tr("Adoptar a {n}, un gato para tu casa, {sexo}: {e} euros").format(n=nombre, sexo=H.sexo_txt(sexo), e=AJ.entero("gato_precio")), adoptar,
                              ayuda=tr("Vive en una casa tuya, la de esta localidad o la primera que tengas, y no sale contigo. Si lo cuidas, te sube el ánimo al llegar a esa casa.")))
        return ops + menus_animales.opciones_protectora(p)

    # ------------------------------------------------------------------ el gato
    def opciones_casa(self, Opcion, refrescar=None):
        """En el menú de tu casa: tu gato."""
        p, st = self.p, self.j.mascotas_mas
        g = st.gato
        if not activo(p) or not g:
            return []

        def caricia():
            g["vinculo"] = min(100, int(g.get("vinculo", 0)) + AJ.entero("gato_vinculo_caricia"))
            p.son("mascota_gato", cat="interfaz")
            p.app.decir(tr("{n} ronronea.").format(n=g["nombre"]), True)

        def comida():
            g["hambre"] = 0
            g["vinculo"] = min(100, int(g.get("vinculo", 0)) + AJ.entero("gato_vinculo_comida"))
            p.son("mascota_gato", cat="interfaz")
            p.app.decir(tr("Le pones comida a {n}. Come despacio, mirándote de reojo.").format(n=g["nombre"]), True)
        estado = tr("con hambre") if int(g.get("hambre", 0)) >= 50 else tr("bien")
        return [Opcion(tr("{n}, tu gato: {e}, cariño {v} de 100").format(n=g["nombre"], e=estado, v=g.get("vinculo", 0)),
                       ayuda=tr("Dale de comer cada día y hazle caso: así te recibe al llegar y te sube el ánimo.")),
                Opcion(tr("Acariciar a {n}").format(n=g["nombre"]), caricia, ayuda=tr("Le das cariño a tu mascota: se pone contenta y te hace más caso.")), Opcion(tr("Dar de comer a {n}").format(n=g["nombre"]), comida, ayuda=tr("Le das de comer a tu mascota."))]

    def opciones_lugar(self, l):
        """En la casa donde vive: tu gato, que sale a recibirte una vez al día; y en un sitio tuyo, los perros que lo guardan
        (golpes_oficios.con_lugar)."""
        p = self.p
        guardianes = menus_animales.opciones_lugar(p, l)
        if not activo(p) or not H.gato_vive_en(p, l):
            return guardianes
        if getattr(self, "_recibido", None) != p.dia:
            self._recibido = p.dia
            self.al_llegar_a_casa()
        return self.opciones_casa(Opcion) + guardianes

    def al_llegar_a_casa(self):
        """Al entrar en tu casa: tu gato te recibe (o no)."""
        p, g = self.p, self.j.mascotas_mas.gato
        if not activo(p) or not g:
            return
        if int(g.get("vinculo", 0)) >= 40 and int(g.get("hambre", 0)) < 80:
            p.cambiar_animo(AJ("gato_animo"))
            p.sis.avisos.sonar_y_decir("mascota_gato", self._frase("frases_gato_casa"))
        elif int(g.get("vinculo", 0)) < 20:
            p.decir(self._frase("frases_gato_esconde"))

    # ------------------------------------------------------------------ cada día
    def _al_dia(self, dia):
        p, st = self.p, self.j.mascotas_mas
        if not activo(p):
            return
        if p.j.perro and not st.enfermo:
            prob = AJ("enferma_vacunado_pct") if st.vacuna >= dia else AJ("enferma_pct")
            if random.random() * 100 < prob:
                st.enfermo = True
                p.sis.avisos.sonar_y_decir("mascota_perro", self._frase("frases_enferma"))
        g = st.gato
        if g:
            g["hambre"] = min(100, int(g.get("hambre", 0)) + AJ.entero("gato_hambre_dia"))
            if g["hambre"] >= 80:
                g["vinculo"] = max(0, int(g.get("vinculo", 0)) - 5)
        cuida = H.al_dia(p)                                      # el vecino de confianza les da de comer (mascotas_hogar.py)
        PG.al_dia(p, cuida)


def opciones(si_no, lista_p, D):
    dep = D("mascotas_mas")
    return [si_no("mascotas_mas", tr("Más cosas con tu perro, y un gato en casa"),
                  tr("Con sí, que es lo de serie, en el menú del perro, con Mayúsculas Y, está Quédate aquí, Ven y Vigila el coche: mientras vigila tu vehículo aparcado, "
                     "no te lo roban. De vez en cuando se pone malo, menos si está vacunado: enfermo no busca ni defiende hasta que lo lleva el veterinario de la "
                     "protectora. Allí también se adopta un gato, que vive en una casa tuya y te sube el ánimo al llegar si lo cuidas. Cada animal se queda en la "
                     "casa donde lo dejas, y en el móvil, Tus animales, ves dónde está cada uno y lo cambias de casa. Con no, nada de esto.")),
            lista_p("animales_traslado", tr("Al alquilar o vender una casa con animales"),
                    {"preguntar": tr("te pregunta adónde van"), "solo": tr("los lleva solo a otra casa tuya")},
                    tr("Si alquilas una casa donde vive tu gato o donde te espera tu perro, con te pregunta adónde van, que es lo de serie, eliges a cuál de tus otras casas "
                       "se mudan antes de firmar; con los lleva solo, van a otra casa tuya, la de la misma localidad si la hay, y se dice. Al vender, se van con tus cosas "
                       "a la casa que elijas. Si una casa deja de ser tuya de otra forma, se mudan solos y se dice; sin otra casa, al gato lo cuidan en la protectora y "
                       "el perro vuelve contigo."), depende=dep),
            lista_p("perros_max", tr("Cuántos perros puedes tener"), {3: tr("tres"), 1: tr("uno, como antes"), 6: tr("seis")},
                    tr("Con más de uno, en la protectora adoptas otros perros además del que va contigo, cada uno con su nombre, su raza, su adiestramiento, su lealtad "
                       "y su salud. Guardan tus sitios, y en el móvil, Tus animales, te llevas a otro contigo: el que iba contigo se queda en su lugar. Con tres, que es "
                       "lo de serie, tres en total; con uno, solo el tuyo; con seis, seis."), depende=dep),
            lista_p("perros_guardan", tr("Tus perros guardan tus sitios"),
                    {"normal": tr("ladran y muerden"), "fiero": tr("fieros: más eficaces y pueden matar"), "ladra": tr("solo ladran"), "no": tr("no guardan")},
                    tr("Un perro guarda la casa donde lo dejas, y desde el móvil, Tus animales, lo dejas guardando una casa, un negocio, la sede de tu banda o un barrio tuyo. "
                       "Si alguien intenta entrar a robar en casa o una banda va a por tu negocio, ladra y, según su raza, su fuerza y su adiestramiento, lo espanta, le "
                       "muerde o, si es un guardián fuerte y bien adiestrado, acaba con él; en un asalto a tu sede o a tu barrio, suma a la defensa y avisa. Te llega al "
                       "móvil. Enfermo, herido o con hambre no guarda, y puede salir herido. Con ladran y muerden, que es lo de serie, así; con fieros, lo impiden más a "
                       "menudo y matan más; con solo ladran, espantan y nunca hieren; con no guardan, nada. En un servidor en línea no guardan: los robos y asaltos de allí "
                       "los arbitra el servidor."), depende=dep),
            lista_p("perro_rastreo", tr("Tu perro rastrea a personas"), {"normal": tr("sí"), "fino": tr("sí, con más alcance"), "no": tr("no")},
                    tr("En el menú de tu perro, Rastrear a una persona por el olfato: encuentra a los tuyos heridos o que se han quedado atrás, a quien buscas en una "
                       "misión, también de policía, al testigo y a la persona que sigues en un caso de detective, también de desaparecidos, y a la mascota perdida que "
                       "buscas, y te lo marca en el GPS. Llega más lejos cuanto mejor olfato tiene su raza, como el beagle, el labrador o el pastor alemán, y más "
                       "adiestrado está. Con sí, con más alcance, llega más lejos; con no, la orden no sale."), depende=dep),
            si_no("vecino_animales", tr("Un vecino puede cuidar de tus animales"),
                  tr("Con sí, que es lo de serie, en el móvil, Tus animales, pagas a un vecino de confianza que cada día da de comer y de beber a tu gato, a tu perro si "
                     "está en casa o tú en prisión, y a los perros que guardan tus sitios, y te avisa si alguno se pone malo. Cobra cada medianoche; si no le llega, "
                     "lo deja. Sin él, los perros que guardan tus sitios pasan hambre si no vas a darles de comer, y tu gato también. Con no, no hay vecino."), depende=dep)]
