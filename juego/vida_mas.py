"""Más vida (1.8.6, issues 144, 141 y 147): dormir bien, deber dinero, asegurarte, emitir en directo, cuidarte, tu casa y tus aficiones.

- El sueño con calidad: no es lo mismo dormir en tu cama que en un coche, un banco o la cárcel; el ruido del barrio, el
  ánimo y el café también cuentan. Al despertar se dice cómo has dormido, y se nota en el ánimo.
- El crédito y la morosidad: en el banco puedes pedir un crédito, que se devuelve en cuotas cada semana desde tu cuenta. Si
  no hay saldo, entras en mora: recargos, y tras varias cuotas sin pagar, en la lista de morosos (no te dan más) y te
  embargan parte de lo que tengas en el banco.
- Los seguros, en el banco: de coche (si te roban el coche, te pagan), de vida (si caes, el hospital no te cobra) y de
  hogar (las averías de tus casas y negocios, gratis). Cada uno con su cuota semanal.
- Emitir en directo: desde el móvil empiezas a emitir. Lo que te pasa atrae seguidores y donaciones; pero si cometes un
  delito en directo, la policía lo ve.
- Chequeos y enfermedades crónicas: en el hospital te haces un chequeo, que encuentra lo crónico que tengas (tensión alta,
  azúcar, asma, la espalda): con su medicación de la farmacia vas bien; sin ella, se nota cada día. De dónde salen, de lo
  que vive tu personaje o al azar en el chequeo, está en enfermedades_cronicas.py.
- Tu casa: invitar a alguien, dar una fiesta (los vecinos pueden quejarse de noche) y salir a la terraza a despejarte.
- Aficiones: pintar, tocar la guitarra, la fotografía, la jardinería, la cocina... Cada rato que practicas, mejoras; con
  nivel, puedes vender lo que haces. Con la opción «Las aficiones piden su material», las que lo necesitan piden su objeto
  de tienda (la guitarra, la cámara; las pinturas y las semillas se gastan en cada rato): si falta, se dice cuál y en qué
  tiendas se vende. Qué pide cada afición está en los datos (evolucion.json, aficiones_material) y en el editor.

Los números, las enfermedades, las aficiones y las frases están en los datos (evolucion.json, ajuste_vida_mas) y en el
editor. Cada parte con su opción (Opciones, Vida, reputación y consecuencias). Solo sin conexión. Subsistema p.sis.vida_mas;
el estado en j.vida_mas.
"""
import random

from . import contenido
from . import i18n
from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar
from .menus import Menu, Opcion
from .formato import euros
from . import cafeina, cruces, enfermedades_cronicas as EC

AJ = Ajustes("vida_mas", {
    "sueno_casa": 1.0, "sueno_hotel": 0.95, "sueno_coche": 0.5, "sueno_calle": 0.3, "sueno_carcel": 0.55, "sueno_animo": 6,
    "credito_max": 20000, "credito_semanas": 20, "credito_interes": 12, "mora_recargo": 5, "mora_cuotas": 3, "embargo_pct": 30,
    "seguro_coche": 25, "seguro_vida": 20, "seguro_hogar": 15, "seguro_coche_paga": 6000,
    "directo_seguidores": 3, "directo_donacion": 0.05, "directo_delito": 2,
    "chequeo_precio": 80, "cronica_pct": 25, "medicacion_precio": 25, "cronica_animo": 3, "cronica_salud": 4,
    "invitar_animo": 10, "fiesta_animo": 15, "fiesta_precio": 150, "vecinos_pct": 40, "vecinos_multa": 120, "terraza_animo": 4,
    "aficion_nivel": 10, "aficion_venta": 60,
}, {
    "frases_sueno_bien": [tr("Has dormido de un tirón. Te levantas con ganas.")],
    "frases_sueno_regular": [tr("Has dormido a ratos. Podría ser peor.")],
    "frases_sueno_mal": [tr("Apenas has pegado ojo. Te levantas de mal humor y con la espalda hecha polvo.")],
    "frases_credito": [tr("El banco te concede {euros}. Pagarás {cuota} cada semana durante {n} semanas.")],
    "frases_cuota": [tr("Se ha cobrado la cuota de tu crédito: {euros}.")],
    "frases_mora": [tr("No había saldo para la cuota de tu crédito. Te ponen un recargo.")],
    "frases_moroso": [tr("Llevas demasiadas cuotas sin pagar: estás en la lista de morosos y te embargan {euros} del banco.")],
    "frases_seguro_baja": [tr("No había saldo en el banco para la cuota de un seguro: te dan de baja. Se vuelve a contratar en la sucursal del banco.")],
    "frases_seguro_coche": [tr("Tu seguro te paga {euros} por el coche robado.")],
    "frases_seguro_vida": [tr("Tu seguro de vida cubre el hospital.")],
    "frases_directo_empieza": [tr("Empiezas a emitir en directo. Hola a todos.")],
    "frases_directo_acaba": [tr("Cortas la emisión. Hoy: {n} seguidores nuevos y {euros} en donaciones.")],
    "frases_directo_delito": [tr("Lo has hecho en directo: la policía tiene el vídeo.")],
    "frases_chequeo_bien": [tr("El chequeo sale bien: estás como un roble.")],
    "frases_chequeo_cronica": [tr("En el chequeo te encuentran {enf}. Necesitas su medicación, cada semana, en la farmacia.")],
    "frases_sin_medicacion": [tr("Sin tu medicación, hoy te encuentras mal.")],
    "frases_medicacion": [tr("Compras la medicación de la semana.")],
    "frases_invitas": [tr("Viene {quien} a casa. Charláis hasta tarde.")],
    "frases_fiesta": [tr("¡Fiesta en tu casa! Música, risas, y la casa patas arriba.")],
    "frases_vecinos": [tr("Llaman a la puerta: los vecinos se quejan del ruido. Llega una multa de {euros}.")],
    "frases_terraza": [tr("Sales a la terraza. El aire de la noche y la ciudad allá abajo.")],
    "frases_aficion": [tr("Una hora de {aficion}. Cada vez te sale mejor: nivel {n}.")],
    "frases_aficion_vende": [tr("Vendes algo hecho por ti: {euros}.")],
    "cronicas": [tr("la tensión alta"), tr("asma"), tr("el azúcar alto")],
    "aficiones": [tr("pintura"), tr("guitarra"), tr("fotografía"), tr("jardinería"), tr("cocina"), tr("escritura")],
}, cero=("cronica_pct", "vecinos_pct", "directo_delito", "embargo_pct"))
# Lo que pide cada afición, de serie, por si faltan los datos (evolucion.json, aficiones_material). «aficion» es su nombre
# en la lista de aficiones; «objeto», un objeto de tienda (armas.json, objetos), y «gasta», si se gasta uno en cada rato.
MATERIAL_SERIE = [
    {"id": "guitarra", "aficion": tr("guitarra"), "objeto": "guitarra", "gasta": False, "sonido": "flamenco_palmas"},
    {"id": "fotografia", "aficion": tr("fotografía"), "objeto": "camara_fotos", "gasta": False, "sonido": "camara_foto"},
    {"id": "pintura", "aficion": tr("pintura"), "objeto": "pinturas", "gasta": True, "sonido": ""},
    {"id": "jardineria", "aficion": tr("jardinería"), "objeto": "semillas", "gasta": True, "sonido": ""},
]
_AZAR = random.Random()                                         # sus tiradas no tocan el azar del resto del juego
INTERESANTES = {"sube_busqueda": 8, "abates": 5, "mision_acaba": 6, "empieza_fiesta": 4, "gran_ingreso": 4, "cambia_localidad": 3, "entra_lugar": 1}


def _cfg(p, k, serie=True):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


@registrar
class VidaMas(Subsistema):
    nombre = "vida_mas"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)
        eventos.escuchar("evento", self._al_evento)

    def si(self, k):
        return _cfg(self.p, k) is not False and contenido.permite(self.p, "vida_mas")

    def st(self):
        return self.j.vida_mas

    def _aviso(self, t):
        try:
            self.p.sis.movil.notificar(t)
        except AttributeError:
            pass
        self.p.decir(t)

    # ------------------------------------------------------------------ el sueño
    def al_dormir(self, minutos):
        """necesidades.pasar_necesidades, durmiendo: la calidad de lo que has dormido."""
        p, st = self.p, self.st()
        if not self.si("sueno_calidad") or minutos < 120:
            return
        if p.jus_preso() if hasattr(p, "jus_preso") else False:
            q = AJ("sueno_carcel")
        elif p.j.veh is not None:
            q = AJ("sueno_coche")
        elif getattr(p, "_local", None) is not None and getattr(p._local, "tipo", "") == "hotel":
            q = AJ("sueno_hotel")
        elif getattr(p, "_local", None) is not None or getattr(p, "en_casa", lambda: False)():
            q = AJ("sueno_casa")
        else:
            x0, y0 = p.pos()
            cerca = any(p.lugares.get(x) is not None and ((p.lugares[x].x - x0) ** 2 + (p.lugares[x].y - y0) ** 2) ** 0.5 < 20 for x in p.j.propiedades)
            q = AJ("sueno_casa") if cerca else AJ("sueno_calle")
        if p.j.animo < 30:
            q -= 0.15
        caf = getattr(p.j, "cafeina", None)
        if isinstance(caf, dict) and cafeina.unidades(caf) > 2:
            q -= 0.15
        q = max(0.0, min(1.0, q))
        st.sueno = round(q, 2)
        if hasattr(p, "cambiar_animo"):
            p.cambiar_animo((q - 0.6) * AJ("sueno_animo") * 2)
        p.decir(AJ.frase("frases_sueno_bien" if q >= 0.8 else "frases_sueno_regular" if q >= 0.5 else "frases_sueno_mal"))

    # ------------------------------------------------------------------ el crédito
    def pedir_credito(self, n):
        p, st = self.p, self.st()
        if st.moroso:
            return tr("Estás en la lista de morosos: el banco no te da nada.")
        if st.deuda > 0:
            return tr("Aún debes {euros} del crédito anterior.").format(euros=euros(st.deuda))
        no, extra = cruces.credito(p)                            # los antecedentes y el banco (cruces.py)
        if no:
            return no
        n = max(0, min(int(n), AJ.entero("credito_max")))
        semanas = AJ.entero("credito_semanas")
        total = int(n * (1 + (AJ("credito_interes") + extra) / 100))
        st.deuda, st.cuota, st.impagadas = total, max(1, total // semanas), 0
        contenido.ingreso(p, "vida", n)      # en un servidor que lo tiene en privado, se justifica (contenido.py)
        p.j.banco += n
        p.son("dinero", cat="interfaz")
        return AJ.frase("frases_credito", euros=euros(n), cuota=euros(st.cuota), n=semanas)

    def _cobrar_semana(self):
        p, st = self.p, self.st()
        if st.deuda > 0 and self.si("credito"):
            cuota = min(st.cuota, st.deuda)
            if p.j.banco >= cuota:
                p.j.banco -= cuota
                st.deuda -= cuota
                st.impagadas = 0
                self._aviso(AJ.frase("frases_cuota", euros=euros(cuota)))
            else:
                st.impagadas += 1
                st.deuda = int(st.deuda * (1 + AJ("mora_recargo") / 100))
                self._aviso(AJ.frase("frases_mora"))
                if st.impagadas >= AJ.entero("mora_cuotas") and not st.moroso:
                    st.moroso = True
                    n = max(0, int(p.j.banco * AJ("embargo_pct") / 100))
                    p.j.banco -= n
                    st.deuda = max(0, st.deuda - n)
                    self._aviso(AJ.frase("frases_moroso", euros=euros(n)))
            if st.deuda <= 0:
                st.deuda, st.moroso = 0, False
        for k in ("coche", "vida", "hogar"):
            if self.seguro(k):
                if p.j.banco >= self.cuota_seguro(k):
                    p.j.banco -= self.cuota_seguro(k)
                else:                                            # sin saldo no se cobra en negativo: te dan de baja, como el seguro médico
                    st.seguros.remove(k)
                    self._aviso(AJ.frase("frases_seguro_baja"))

    # ------------------------------------------------------------------ los seguros
    def seguro(self, k):
        return self.si("seguros") and k in self.st().seguros

    def al_robo_coche(self):
        if self.seguro("coche"):
            n = AJ.entero("seguro_coche_paga")
            contenido.ingreso(self.p, "vida", n)      # en un servidor que lo tiene en privado, se justifica (contenido.py)
            self.p.j.banco += n
            self._aviso(AJ.frase("frases_seguro_coche", euros=euros(n)))

    def cubre_hospital(self):
        if self.seguro("vida"):
            self.p.decir(AJ.frase("frases_seguro_vida"))
            return True
        return False

    def cuota_seguro(self, k):
        """Lo que cuesta cada semana el seguro k, con lo que suben los antecedentes (cruces.py)."""
        return int(AJ.entero("seguro_" + k) * cruces.factor_seguro(self.p))

    def opciones_seguros(self):
        """Contratar o dar de baja los seguros en la sucursal del banco (menus_lugares.banco); ni en el cajero ni en red."""
        p = self.p
        if getattr(p, "en_servidor", False) or not self.si("seguros"):
            return []
        st = self.st()

        def alternar(k):
            if k in st.seguros:
                st.seguros.remove(k)
                p.app.son("menu_atras")
                return p.app.decir(tr("Das de baja el seguro."), True)
            st.seguros.append(k)
            p.app.son("caja")
            p.app.decir(tr("Contratas el seguro. La cuota se cobra cada semana."), True)

        clases = (("coche", tr("de coche"), tr("Si te roban el coche, te pagan.")),
                  ("vida", tr("de vida"), tr("Si caes, el hospital no te cobra.")),
                  ("hogar", tr("de hogar"), tr("Las averías de tus casas y negocios, gratis.")))
        return [Opcion(lambda k=k, nombre=nombre: tr("Seguro {n}: {e}, {euros} a la semana").format(
                           n=nombre, e=tr("contratado") if k in st.seguros else tr("no"), euros=euros(self.cuota_seguro(k))),
                       lambda k=k: alternar(k), ayuda=ayuda) for k, nombre, ayuda in clases]

    # ------------------------------------------------------------------ emitir en directo
    def alternar_directo(self):
        p, st = self.p, self.st()
        if st.directo:
            st.directo = False
            n, e = st.hoy_seguidores, st.hoy_donado
            st.hoy_seguidores, st.hoy_donado = 0, 0
            return AJ.frase("frases_directo_acaba", n=n, euros=euros(e))
        st.directo = True
        p.son("notificacion", cat="interfaz")
        return AJ.frase("frases_directo_empieza")

    def _al_evento(self, cual="", datos=None, **kw):
        p, st = self.p, self.st()
        if not st.directo or not self.si("directo"):
            return
        peso = INTERESANTES.get(cual, 0)
        if not peso:
            return
        nuevos = int(peso * AJ("directo_seguidores") * _AZAR.uniform(0.5, 1.5))
        st.seguidores += nuevos
        st.hoy_seguidores += nuevos
        don = int(st.seguidores * AJ("directo_donacion") * _AZAR.uniform(0, 1))
        if don > 0:
            contenido.ingreso(p, "vida", don)      # en un servidor que lo tiene en privado, se justifica (contenido.py)
            p.j.banco += don
            st.hoy_donado += don
        if cual == "sube_busqueda" and cruces.activo(p) and hasattr(p, "cambiar_reputacion"):
            p.cambiar_reputacion(0.5)                            # el directo y la fama (cruces.py)
        if cual == "sube_busqueda" and AJ("directo_delito") > 0 and hasattr(p, "jus_apuntar"):
            p.jus_apuntar(tr("el vídeo de tu directo"), AJ("directo_delito"))
            p.decir(AJ.frase("frases_directo_delito"))

    # ------------------------------------------------------------------ chequeos y crónicas
    def chequeo(self, azar=_AZAR):
        p = self.p
        if not p.pagar(AJ.entero("chequeo_precio")):
            return ""
        p.son("curar", cat="interfaz", vol=0.5)
        return EC.chequeo(p, azar, lambda: AJ.frase("frases_chequeo_bien"), lambda enf: AJ.frase("frases_chequeo_cronica", enf=enf),
                          AJ("cronica_pct"), AJ.lista("cronicas"))

    def medicacion(self):
        p, st = self.p, self.st()
        if not p.pagar(AJ.entero("medicacion_precio")):
            return ""
        st.medicada = max(int(st.medicada), p.dia) + 7
        return AJ.frase("frases_medicacion")

    # ------------------------------------------------------------------ cada día
    def _al_dia(self, dia=None, azar=_AZAR):
        p, st = self.p, self.st()
        if p.dia % 7 == 0 and (self.si("credito") or self.si("seguros")):
            self._cobrar_semana()
        if self.si("cronicas") and not getattr(p, "en_servidor", False):
            EC.al_dia(p, azar)                                   # la crónica que empieza por sus causas, y sus síntomas
        if self.si("cronicas") and EC.se_nota(p, st) and int(st.medicada) < p.dia:
            if hasattr(p, "cambiar_animo"):
                p.cambiar_animo(-AJ("cronica_animo"))
            p.j.salud = max(1.0, float(p.j.salud) - AJ("cronica_salud"))
            if st.diagnosticada:
                p.decir(AJ.frase("frases_sin_medicacion", rng=azar))

    # ------------------------------------------------------------------ tu casa y las aficiones
    def invitar(self):
        p = self.p
        quien = getattr(p.j, "pareja", None) or tr("una amistad")
        quien = quien.get("nombre", tr("tu pareja")) if isinstance(quien, dict) else str(quien)
        if hasattr(p, "pasar_horas"):
            p.pasar_horas(3)
        if hasattr(p, "cambiar_animo"):
            p.cambiar_animo(AJ("invitar_animo"))
        return AJ.frase("frases_invitas", quien=quien)

    def fiesta(self, azar=_AZAR):
        p = self.p
        if not p.pagar(AJ.entero("fiesta_precio")):
            return ""
        p.son("musica_local", vol=0.6)
        if hasattr(p, "pasar_horas"):
            p.pasar_horas(4)
        if hasattr(p, "cambiar_animo"):
            p.cambiar_animo(AJ("fiesta_animo"))
        t = AJ.frase("frases_fiesta", rng=azar)
        h = int(p.reloj // 60) % 24
        if (h >= 23 or h < 7) and azar.random() * 100 < AJ("vecinos_pct"):
            p.j.banco -= AJ.entero("vecinos_multa")
            t += " " + AJ.frase("frases_vecinos", rng=azar, euros=euros(AJ.entero("vecinos_multa")))
        return t

    def terraza(self):
        p = self.p
        if hasattr(p, "pasar_horas"):
            p.pasar_horas(0.5)
        if hasattr(p, "cambiar_animo"):
            p.cambiar_animo(AJ("terraza_animo"))
        return AJ.frase("frases_terraza")

    # ------------------------------------------------------------------ el material de las aficiones
    def material(self, a):
        """Lo que pide la afición `a` ({"objeto", "gasta", "sonido"}), o None si no pide nada o la opción está quitada."""
        if not self.si("aficiones_material"):
            return None
        lista = [x for x in ((getattr(self.p, "datos", None) or {}).get("aficiones_material") or []) if isinstance(x, dict) and x.get("objeto")] or MATERIAL_SERIE
        clave = i18n.original(str(a)).strip().lower()             # el nombre se compara en español: los datos y la lista pueden ir traducidos distinto
        return next((x for x in lista if i18n.original(str(x.get("aficion", ""))).strip().lower() == clave), None)

    def _objeto(self, ident):
        return next((o for o in (getattr(self.p, "datos", None) or {}).get("objetos", []) if o.get("id") == ident), {"id": ident, "nombre": ident})

    def donde_se_vende(self, ident):
        """Las tiendas que venden el objeto: las de esta localidad o, si aquí no hay, las de las demás, con su localidad."""
        p = self.p
        tiendas = [l for l in (getattr(p, "lugares", None) or {}).values() if isinstance(l.get("vende"), list) and ident in l.get("vende")]
        aqui = sorted({l.nombre for l in tiendas if l.mapa == p.mundo.id})
        if aqui:
            return tr("Se vende en: {tiendas}.").format(tiendas=", ".join(aqui))
        fuera = sorted({tr("{tienda}, en {localidad}").format(tienda=l.nombre, localidad=p.mapas[l.mapa].nombre if l.mapa in p.mapas else l.mapa) for l in tiendas})
        if fuera:
            return tr("En esta localidad no se vende; sí en: {tiendas}.").format(tiendas="; ".join(fuera))
        return tr("Ahora no lo vende ninguna tienda.")

    def falta(self, a):
        """Qué te falta para practicar la afición `a`, dicho entero, o cadena vacía si tienes lo que pide."""
        m = self.material(a)
        if m is None or int(self.j.objetos.get(m["objeto"], 0) or 0) > 0:
            return ""
        o = self._objeto(m["objeto"])
        return tr("Para practicar {aficion} te hace falta esto: {objeto}. {donde}").format(aficion=a, objeto=o.get("nombre", m["objeto"]), donde=self.donde_se_vende(m["objeto"]))

    def practicar(self, a):
        p, st = self.p, self.st()
        no = self.falta(a)
        if no:
            p.son("error", cat="interfaz")
            return no
        m = self.material(a)
        resto = ""
        if m is not None and m.get("gasta"):
            n = int(p.j.objetos.get(m["objeto"], 0)) - 1
            if n > 0:
                p.j.objetos[m["objeto"]] = n
                resto = " " + tr("Te quedan {n}.").format(n=n)
            else:
                p.j.objetos.pop(m["objeto"], None)
                resto = " " + tr("Se te ha acabado: {objeto}.").format(objeto=self._objeto(m["objeto"]).get("nombre", m["objeto"]))
        if m is not None and m.get("sonido"):
            p.son(str(m["sonido"]), vol=0.6)
        if hasattr(p, "pasar_horas"):
            p.pasar_horas(1)
        n = min(AJ.entero("aficion_nivel"), int(st.aficiones.get(a, 0)) + 1)
        st.aficiones[a] = n
        if hasattr(p, "cambiar_animo"):
            p.cambiar_animo(3)
        return AJ.frase("frases_aficion", aficion=a, n=n) + resto

    def vender_obra(self, a):
        p, st = self.p, self.st()
        n = int(st.aficiones.get(a, 0)) * AJ.entero("aficion_venta")
        st.aficiones[a] = max(1, int(st.aficiones.get(a, 0)) - 1)
        contenido.ingreso(p, "vida", n)      # en un servidor que lo tiene en privado, se justifica (contenido.py)
        p.dar_dinero(n)
        return AJ.frase("frases_aficion_vende", euros=euros(n))

    # ------------------------------------------------------------------ menús
    def opciones_lugar(self, l):
        p, st = self.p, self.st()
        if l is None or getattr(p, "en_servidor", False):
            return []
        decir = (lambda fn: (lambda: p.app.decir(fn() or "", True)))
        tipo = getattr(l, "tipo", "")
        out = []
        # En el banco no se ofrece nada: la sucursal (menus_lugares.banco) ya tiene los créditos de menus_honrado y los seguros.
        if tipo == "hospital" and self.si("cronicas"):
            out.append(Opcion(tr("Hacerte un chequeo: {euros}").format(euros=euros(AJ.entero("chequeo_precio"))), decir(self.chequeo),
                              ayuda=tr("Te miran de arriba abajo y encuentran lo que tengas, aunque todavía no se note; si no tienes nada, sale bien.")))
        if tipo == "farmacia" and st.cronica and st.diagnosticada and self.si("cronicas"):
            out.append(Opcion(tr("Tu medicación de la semana: {euros}").format(euros=euros(AJ.entero("medicacion_precio"))), decir(self.medicacion),
                              ayuda=tr("Para {enf}. Sin ella, te encuentras mal cada día.").format(enf=st.cronica)))
        if l.id in p.j.propiedades and tipo != "negocio" and self.si("tu_casa"):
            out += [Opcion(tr("Invitar a alguien a casa"), decir(self.invitar), ayuda=tr("Unas horas de charla. Sube el ánimo.")),
                    Opcion(tr("Dar una fiesta: {euros}").format(euros=euros(AJ.entero("fiesta_precio"))), decir(self.fiesta),
                           ayuda=tr("Sube mucho el ánimo. De noche, los vecinos pueden quejarse.")),
                    Opcion(tr("Salir a la terraza"), decir(self.terraza), ayuda=tr("Media hora de aire.")),
                    ]
        return out

    def opciones_movil(self, Opcion_):
        p, st = self.p, self.st()
        if getattr(p, "en_servidor", False):
            return []
        out = []
        if self.si("directo"):
            out.append(Opcion_(lambda: tr("Dejar de emitir en directo") if st.directo else tr("Emitir en directo"),
                               lambda: p.app.decir(self.alternar_directo(), True),
                               ayuda=tr("Lo que te pasa atrae seguidores y donaciones. Ojo: si cometes un delito en directo, la policía lo ve.")))
        if self.si("aficiones"):
            def menu():
                def ops():
                    lista = []
                    for a in AJ.lista("aficiones"):
                        n = int(st.aficiones.get(a, 0))
                        mat = self.material(a)
                        txt = (lambda a=a, n=n: tr("Practicar {a}: nivel {n}").format(a=a, n=n) + (tr(". Te falta el material") if self.falta(a) else ""))
                        ayuda = tr("Una hora. Sube el ánimo y mejoras.")
                        if mat is not None:
                            ayuda += " " + (tr("Gasta en cada rato: {objeto}.") if mat.get("gasta") else tr("Hace falta tener: {objeto}.")).format(
                                objeto=self._objeto(mat["objeto"]).get("nombre", mat["objeto"])) + " " + self.donde_se_vende(mat["objeto"])
                        lista.append(Opcion(txt, (lambda a=a: (p.app.decir(self.practicar(a), True), m.refrescar(False))), ayuda=ayuda))
                        if n >= 5:
                            lista.append(Opcion(tr("Vender algo de {a}").format(a=a), (lambda a=a: (p.app.decir(self.vender_obra(a), True), m.refrescar(False))),
                                                ayuda=tr("Con nivel, lo que haces se vende.")))
                    lista.append(Opcion(tr("Volver"), lambda: p.app.cerrar(m)))
                    return lista
                m = Menu(p.app, tr("Tus aficiones"), ops)
                p.app.abrir(m)
            out.append(Opcion_(tr("Tus aficiones"), menu, ayuda=tr("Pintar, la guitarra, la fotografía, la jardinería, la cocina, escribir.")))
        return out


def opciones(si_no, lista_p):
    return [si_no("sueno_calidad", tr("La calidad del sueño"),
                  tr("Con sí, que es lo de serie, no duermes igual en tu cama que en un coche, la calle o la cárcel; el ánimo y el café también cuentan, y se nota al "
                     "despertar. Con no, dormir es dormir.")),
            si_no("credito", tr("Créditos y morosidad"),
                  tr("Con sí, que es lo de serie, en el banco puedes pedir un crédito que se devuelve en cuotas semanales; sin saldo, recargos, lista de morosos y embargo. "
                     "Con no, no hay créditos.")),
            si_no("seguros", tr("Los seguros"),
                  tr("Con sí, que es lo de serie, en el banco contratas seguros de coche, vida y hogar, con su cuota semanal. Con no, no se venden.")),
            si_no("directo", tr("Emitir en directo"),
                  tr("Con sí, que es lo de serie, desde el móvil emites en directo: lo que te pasa atrae seguidores y donaciones, y los delitos en directo los ve la "
                     "policía. Con no, no sale.")),
            si_no("cronicas", tr("Chequeos y enfermedades crónicas"),
                  tr("Con sí, que es lo de serie, en el hospital te haces chequeos; si encuentran algo crónico, con su medicación de la farmacia vas bien y sin ella se "
                     "nota cada día. Con no, nada de esto.")),
            EC.opcion(lista_p),
            si_no("tu_casa", tr("Tu casa: invitados, fiestas y terraza"),
                  tr("Con sí, que es lo de serie, en tus casas puedes invitar a alguien, dar fiestas (de noche los vecinos se quejan) y salir a la terraza. Con no, no.")),
            si_no("aficiones", tr("Aficiones"),
                  tr("Con sí, que es lo de serie, en el móvil practicas aficiones (pintar, la guitarra, la fotografía...): mejoras, sube el ánimo y con nivel vendes lo "
                     "que haces. Con no, no salen.")),
            si_no("aficiones_material", tr("Las aficiones piden su material"),
                  tr("Con sí, que es lo de serie, las aficiones que lo necesitan piden su material: tocar la guitarra, una guitarra; la fotografía, una cámara; "
                     "pintar, pinturas, y la jardinería, semillas, que se gastan en cada rato. Se compran en las tiendas, y si te falta algo, el juego te dice qué "
                     "es y dónde se vende. La cocina y la escritura no piden nada. Con no, como antes: se practica todo sin tener nada."))]
