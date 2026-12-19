"""Tu puesto en el mercado (opción «puesto_mercado»).

En los mercados de los datos (el Mercado Central de Puerto Bravo, el de abastos de San Lucero) se alquila un puesto por
semanas. Trabajas en él unas horas al día y vendes según tu suerte y según quién te ayuda:

- Si echas una mano al pescadero de la lonja (una pescadería), te va teniendo confianza: con algo, te guarda género bueno
  a buen precio (vendes más); con mucha, a veces te cuenta algo que ha oído (un dato de charla_pasajeros.py).
- Si echas una mano en el banco de alimentos (el comedor social, una ONG), los vecinos te aprecian y te mandan clientes.
- Si el puesto va bien (días trabajados, lo vendido y la confianza del banco de alimentos), te presentan a jóvenes del
  barrio, chicos y chicas, que buscan algo honrado. Contratas a uno o dos: cobran cada día, venden más contigo y llevan el
  puesto los días que no vas. Es un equipo de trabajo, no una pandilla: a veces a alguien le tientan con un trabajillo
  turbio, y decides si te sientas a hablar, le das una paga o le dejas decidir. Si nadie le hace caso, se va.

El alquiler se cobra solo cada semana; si no llega el dinero, pierdes el puesto. El estado, en j.puesto_mercado
(estado_vida_honrada.py). Los números, las frases y los mercados, en data/datos/vida_honrada.json (ajuste_puesto_mercado) y
en el editor."""
import random

from . import gente
from . import vida_honrada as VH
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("ajuste_puesto_mercado", {
    "alquiler_semana": 150, "horas": 4, "venta_min": 60, "venta_max": 140, "ayudar_horas": 2, "confianza_ayuda": 8,
    "umbral_mercancia": 25, "mercancia_pct": 25, "umbral_clientes": 30, "clientes_pct": 20, "umbral_info": 50, "info_pct": 20,
    "umbral_jovenes": 40, "dias_para_equipo": 5, "ventas_para_equipo": 600, "equipo_max": 2, "sueldo_joven": 35, "equipo_pct": 20,
    "equipo_solo_pct": 60, "tentacion_pct": 6, "animo_bajo": 40, "animo_dia": 2, "apoyo_animo": 25, "apoyo_horas": 1,
    "paga_joven": 60, "paga_animo": 20, "se_va_pct": 50, "plazo_tentacion": 3, "prestigio_banco": 0.5,
}, {
    "mercados": ["mercado_pb", "sl_mercado"],
    "pescadero": [tr("Tomás, el pescadero de la lonja")],
    "banco": [tr("Rosario, la del banco de alimentos")],
    "historias_jovenes": [tr("Sus amigos andan en malos pasos; busca algo honrado.")],
    "frases_alquilas": [tr("Alquilas un puesto en {lugar} por {euros} a la semana. Ya tienes tu sitio, entre la fruta y los encurtidos.")],
    "frases_ya_tienes": [tr("Ya tienes un puesto en {lugar}.")],
    "frases_pierdes_puesto": [tr("No llega el dinero para el alquiler del puesto de {lugar}: lo pierdes.")],
    "frases_alquiler": [tr("Pagas la semana del puesto de {lugar}: {euros}.")],
    "frases_trabajas": [tr("Echas {horas} horas en tu puesto de {lugar}. Vendes por {euros}.")],
    "frases_ya_trabajado": [tr("Hoy ya has trabajado en tu puesto. Vuelve mañana.")],
    "frases_ayuda_pescadero": [tr("Echas una mano a {quien} durante {horas} horas: descargar cajas, poner hielo y limpiar. Te lo agradece.")],
    "frases_ayuda_banco": [tr("Echas una mano a {quien} durante {horas} horas: ordenar, repartir lotes y escuchar a la gente. Te lo agradece.")],
    "frases_ya_ayudado": [tr("Hoy ya has echado una mano aquí.")],
    "frases_mercancia": [tr("{quien} te ha guardado género bueno a buen precio: se nota en lo que vendes.")],
    "frases_clientes": [tr("Vienen clientes de parte de {quien}: «Nos ha dicho que aquí se trata bien a la gente».")],
    "frases_info": [tr("{quien} baja la voz mientras te pasa una caja: «Te cuento una cosa que he oído».")],
    "frases_jovenes": [tr("{quien} te habla de gente joven del barrio que busca trabajo honrado. Te los presenta en tu puesto, cuando quieras.")],
    "frases_contratas_joven": [tr("{n} empieza en tu puesto. Cobra {euros} al día. Le explicas que esto es un equipo de trabajo: aquí se viene a currar y nada más.")],
    "frases_equipo_lleno": [tr("Tu equipo ya está completo.")],
    "frases_equipo_trabaja": [tr("Tu equipo ha llevado el puesto de {lugar}: {euros} limpios después de sueldos.")],
    "frases_tentacion": [tr("{n} te cuenta que unos del barrio le han ofrecido un trabajillo fácil y dinero rápido. Quiere saber qué piensas. Decide en tu puesto o en el móvil.")],
    "frases_apoyas": [tr("Te sientas con {n} un buen rato. Le cuentas cómo acaban esos trabajillos. Se queda, y con más ganas.")],
    "frases_pagas": [tr("Le das a {n} una paga de {euros}. Se queda: aquí también se gana dinero.")],
    "frases_decide_queda": [tr("{n} lo ha pensado: se queda en el puesto. Prefiere dormir tranquilo.")],
    "frases_decide_va": [tr("{n} lo ha pensado y se va con ellos. Te deja el delantal doblado en el puesto.")],
    "frases_ignorado": [tr("Nadie habló con {n} y se ha ido con los del barrio.")],
}, cero=("mercancia_pct", "clientes_pct", "info_pct", "tentacion_pct", "equipo_pct", "equipo_solo_pct", "animo_dia", "apoyo_horas", "se_va_pct",
         "prestigio_banco", "umbral_mercancia", "umbral_clientes", "umbral_info", "umbral_jovenes", "dias_para_equipo", "ventas_para_equipo", "sueldo_joven"))


def activo(p):
    return VH.nivel(p, "puesto_mercado") != "no"


@registrar
class PuestoMercado(Subsistema):
    nombre = "puesto_mercado"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    @property
    def st(self):
        return self.j.puesto_mercado

    def es_mercado(self, l):
        return getattr(l, "id", None) in AJ.lista("mercados")

    def lugar(self):
        return self.p.lugares.get(self.st.puesto) if self.st.puesto else None

    def quien(self, k):
        return (AJ.lista(k) or [""])[0]

    # ------------------------------------------------------------------ el puesto
    def alquilar(self, l):
        p, st = self.p, self.st
        if st.puesto:
            p.app.son("menu_borde")
            return p.app.decir(AJ.frase("frases_ya_tienes", lugar=self.lugar().nombre if self.lugar() else l.nombre), True)
        n = AJ.entero("alquiler_semana")
        if not p.pagar(n):
            return None
        st.puesto, st.pagado_hasta = l.id, p.dia + 7
        p.son("sello_documentos", cat="interfaz")
        p.app.decir(AJ.frase("frases_alquilas", lugar=l.nombre, euros=euros(n)), True)

    def trabajar(self, rng=random):
        p, st = self.p, self.st
        l = self.lugar()
        if l is None:
            return None
        if st.trabajado == p.dia:
            p.app.son("menu_borde")
            return p.app.decir(AJ.frase("frases_ya_trabajado"), True)
        horas = AJ.entero("horas")
        st.trabajado = p.dia
        p.pasar_horas(horas)
        f = 1.0 + AJ("equipo_pct") * len(st.equipo) / 100.0
        partes = []
        if st.pescadero >= AJ("umbral_mercancia"):
            f += AJ("mercancia_pct") / 100.0
            partes.append(AJ.frase("frases_mercancia", quien=self.quien("pescadero")))
        if st.banco >= AJ("umbral_clientes"):
            f += AJ("clientes_pct") / 100.0
            partes.append(AJ.frase("frases_clientes", quien=self.quien("banco")))
        venta = int(AJ.entre("venta_min", "venta_max", rng) * f * p.sis.estilos.factor("venta_puesto"))      # tu estilo de vida honrada (estilos.py)
        st.ventas += venta
        st.dias += 1
        p.dar_dinero(venta)
        texto = " ".join([AJ.frase("frases_trabajas", horas=horas, lugar=l.nombre, euros=euros(venta))] + partes) + p.sis.estilos.nota("venta_puesto")
        if self.puede_equipo() and st.dia_candidatos < 0:
            texto += " " + AJ.frase("frases_jovenes", quien=self.quien("banco"))
            st.dia_candidatos = -2                               # ya avisado; los candidatos salen al pedirlos
        p.app.decir(texto, True)
        if st.pescadero >= AJ("umbral_info") and rng.random() * 100 < AJ("info_pct"):
            ops = [f_ for f_ in VH.tabla("pistas") if not p.sis.charla_pasajeros.tiene(f_["id"])]
            if ops:
                p.decir(AJ.frase("frases_info", quien=self.quien("pescadero")))
                p.sis.charla_pasajeros.dar_pista(rng.choice(ops)["id"])
        return venta

    def ayudar(self, quien):
        """Echar una mano al pescadero o en el banco de alimentos: una vez al día cada uno."""
        p, st = self.p, self.st
        if st.ayudas.get(quien) == p.dia:
            p.app.son("menu_borde")
            return p.app.decir(AJ.frase("frases_ya_ayudado"), True)
        horas = AJ.entero("ayudar_horas")
        st.ayudas[quien] = p.dia
        p.pasar_horas(horas)
        setattr(st, quien, min(100.0, float(getattr(st, quien)) + AJ("confianza_ayuda") * p.sis.estilos.factor("confianza_ayuda")))
        p.sis.estilos.al_ayudar()                                # la comunidad lo ve (estilos.py)
        if quien == "banco":
            p.cambiar_ciudadania(AJ("prestigio_banco"))
        p.son("jornada", cat="interfaz")
        p.app.decir(AJ.frase("frases_ayuda_" + quien, quien=self.quien(quien), horas=horas), True)

    # ------------------------------------------------------------------ el equipo
    def puede_equipo(self):
        st = self.st
        return bool(st.puesto) and st.dias >= AJ("dias_para_equipo") and st.ventas >= AJ("ventas_para_equipo") and st.banco >= AJ("umbral_jovenes")

    def candidatos(self, rng=random):
        """Los jóvenes que te presentan hoy: siempre algún chico y alguna chica."""
        st = self.st
        if st.dia_candidatos != self.p.dia:
            st.dia_candidatos = self.p.dia
            historias = AJ.lista("historias_jovenes") or [""]
            st.candidatos = [{"n": rng.choice(gente.nombres(g) or ["Alex"]), "g": g, "historia": rng.choice(historias)} for g in ("h", "m", rng.choice("hm"))]
        return st.candidatos

    def contratar(self, c):
        p, st = self.p, self.st
        if len(st.equipo) >= AJ.entero("equipo_max"):
            p.app.son("menu_borde")
            return p.app.decir(AJ.frase("frases_equipo_lleno"), True)
        st.equipo.append({"n": c["n"], "g": c["g"], "historia": c.get("historia", ""), "animo": 70, "tentado": -1})
        if c in st.candidatos:
            st.candidatos.remove(c)
        p.son("mision_ok", cat="interfaz")
        p.app.decir(AJ.frase("frases_contratas_joven", n=c["n"], euros=euros(AJ.entero("sueldo_joven"))), True)

    def decidir(self, x, que, rng=random):
        """Con quien está tentado: apoyar (unas horas tuyas), pagar (una paga) o dejar que decida."""
        p, st = self.p, self.st
        if que == "apoyar":
            horas = AJ.entero("apoyo_horas")
            if horas:
                p.pasar_horas(horas)
            x["animo"] = min(100, int(x["animo"]) + AJ.entero("apoyo_animo"))
            texto = AJ.frase("frases_apoyas", n=x["n"])
        elif que == "pagar":
            n = AJ.entero("paga_joven")
            if not p.pagar(n):
                return None
            x["animo"] = min(100, int(x["animo"]) + AJ.entero("paga_animo"))
            texto = AJ.frase("frases_pagas", n=x["n"], euros=euros(n))
        else:
            pct = AJ("se_va_pct") * (1.5 if int(x["animo"]) < AJ("animo_bajo") else 0.6)
            if rng.random() * 100 < pct:
                st.equipo = [y for y in st.equipo if y is not x]
                p.son("puerta_salir", cat="interfaz")
                p.app.decir(AJ.frase("frases_decide_va", n=x["n"]), True)
                return "se_va"
            texto = AJ.frase("frases_decide_queda", n=x["n"])
        x["tentado"] = -1
        p.son("mision_ok", cat="interfaz")
        p.app.decir(texto, True)
        return texto

    def _al_dia(self, dia, rng=random):
        p, st = self.p, self.st
        if not activo(p) or not st.puesto:
            return
        l = self.lugar()
        nombre = l.nombre if l is not None else ""
        if dia >= st.pagado_hasta:
            n = AJ.entero("alquiler_semana")
            if p.j.dinero < n:
                st.puesto, st.equipo = "", []
                p.son("error", cat="interfaz")
                return p.decir(AJ.frase("frases_pierdes_puesto", lugar=nombre))
            p.j.dinero -= n
            st.pagado_hasta += 7
            p.decir(AJ.frase("frases_alquiler", lugar=nombre, euros=euros(n)))
        if not st.equipo:
            return
        bruto = 0
        if st.trabajado != dia - 1:                              # ayer no fuiste: lo llevaron ellos
            bruto = int((AJ("venta_min") + AJ("venta_max")) / 2.0 * AJ("equipo_solo_pct") / 100.0 * len(st.equipo))
        neto = bruto - AJ.entero("sueldo_joven") * len(st.equipo)
        p.j.dinero = max(0, p.j.dinero + neto)
        st.ventas += bruto
        p.decir(AJ.frase("frases_equipo_trabaja", lugar=nombre, euros=euros(neto)))
        for x in list(st.equipo):
            x["animo"] = max(0, int(x["animo"]) - AJ.entero("animo_dia"))
            if int(x.get("tentado", -1)) >= 0:
                if dia - int(x["tentado"]) >= AJ("plazo_tentacion"):
                    st.equipo.remove(x)
                    p.decir(AJ.frase("frases_ignorado", n=x["n"]))
                continue
            pct = AJ("tentacion_pct") * (1.5 if int(x["animo"]) < AJ("animo_bajo") else 1.0)
            if rng.random() * 100 < pct:
                x["tentado"] = dia
                p.son("movil_vibra", cat="interfaz")
                p.decir(AJ.frase("frases_tentacion", n=x["n"]))

    # ------------------------------------------------------------------ los menús
    def estado_txt(self):
        st = self.st
        l = self.lugar()
        if l is None:
            return tr("No tienes puesto en el mercado.")
        return tr("Tu puesto de {l}: {d} días trabajados, {v} vendidos. Pagado hasta el día {h}. Confianza del pescadero {pc} y del banco de alimentos {b}, de 100. Equipo: {e}.").format(
            l=l.nombre, d=st.dias, v=euros(st.ventas), h=st.pagado_hasta, pc=int(st.pescadero), b=int(st.banco),
            e=", ".join(tr("{n}, ánimo {a}").format(n=x["n"], a=int(x["animo"])) for x in st.equipo) or tr("nadie"))

    def menu_tentado(self, x, refrescar):
        app = self.p.app

        def hacer(que):
            def f():
                app.cerrar(m)
                self.decidir(x, que)
                refrescar()
            return f
        ops = [Opcion(tr("Sentarte a hablar con {n}: {h} horas").format(n=x["n"], h=AJ.entero("apoyo_horas")), hacer("apoyar"), callado=True,
                      ayuda=tr("Le cuentas cómo acaban esos trabajillos. Se queda y con más ánimo.")),
               Opcion(tr("Darle una paga: {e}").format(e=euros(AJ.entero("paga_joven"))), hacer("pagar"), callado=True,
                      ayuda=tr("Se queda: aquí también se gana dinero. Sube su ánimo.")),
               Opcion(tr("Dejar que lo decida solo"), hacer("solo"), callado=True,
                      ayuda=tr("Puede quedarse o irse con ellos; con el ánimo bajo, es más fácil que se vaya.")),
               Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Sigue pendiente unos días; si nadie habla con esa persona, se va."))]
        m = Menu(app, tr("{n}: {h}").format(n=x["n"], h=x.get("historia", "")), ops)
        app.abrir(m)

    def menu_jovenes(self):
        app = self.p.app

        def ops():
            out = [Opcion(tr("{n}. {h}").format(n=c["n"], h=c.get("historia", "")), (lambda c=c: (self.contratar(c), m.refrescar(False))), callado=True,
                          ayuda=tr("Intro le contrata para tu puesto. Cobra {e} al día.").format(e=euros(AJ.entero("sueldo_joven")))) for c in self.candidatos()]
            return out + [Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve al puesto."))]
        m = Menu(app, tr("Jóvenes del barrio que buscan trabajo"), ops)
        app.abrir(m)

    def opciones_equipo(self, refrescar):
        out = []
        for x in self.st.equipo:
            if int(x.get("tentado", -1)) >= 0:
                out.append(Opcion(tr("A {n} le han ofrecido un trabajillo turbio: decide").format(n=x["n"]), (lambda x=x: self.menu_tentado(x, refrescar)),
                                  ayuda=tr("Hablar, una paga o dejar que lo decida. Si nadie hace nada en unos días, se va.")))
        if self.puede_equipo() and len(self.st.equipo) < AJ.entero("equipo_max"):
            out.append(Opcion(tr("Conocer a jóvenes del barrio que buscan trabajo"), self.menu_jovenes,
                              ayuda=tr("Te los presenta el banco de alimentos: chicos y chicas que no quieren malos pasos. Contrata a uno o a dos.")))
        return out

    def opciones_lugar(self, l):
        p, st = self.p, self.st
        if not activo(p):
            return []
        if l.tipo == "pescaderia":
            return [Opcion(lambda: tr("Echar una mano a {q}: {h} horas. Confianza {c} de 100").format(q=self.quien("pescadero"), h=AJ.entero("ayudar_horas"), c=int(st.pescadero)),
                           lambda: self.ayudar("pescadero"), callado=True,
                           ayuda=tr("Sin cobrar. Con confianza te guarda género bueno para tu puesto del mercado y, con mucha, te cuenta lo que oye. Una vez al día."))]
        if l.tipo == "ong":
            return [Opcion(lambda: tr("Echar una mano en el banco de alimentos: {h} horas. Confianza {c} de 100").format(h=AJ.entero("ayudar_horas"), c=int(st.banco)),
                           lambda: self.ayudar("banco"), callado=True,
                           ayuda=tr("Sin cobrar. Los vecinos te aprecian, te mandan clientes al puesto y, si va bien, te presentan a jóvenes del barrio que buscan trabajo. Una vez al día."))]
        if not self.es_mercado(l):
            return []
        if not st.puesto:
            return [Opcion(tr("Alquilar un puesto: {e} a la semana").format(e=euros(AJ.entero("alquiler_semana"))), lambda: self.alquilar(l), callado=True,
                           ayuda=tr("Pagas la primera semana; las siguientes se cobran solas. Trabajas en él unas horas al día."))]
        if st.puesto != l.id:
            return [Opcion(self.estado_txt, ayuda=tr("Tu puesto está en otro mercado."))]
        return [Opcion(self.estado_txt, ayuda=tr("Cómo va tu puesto, quién te ayuda y tu equipo.")),
                Opcion(tr("Trabajar en tu puesto: {h} horas").format(h=AJ.entero("horas")), self.trabajar, callado=True,
                       ayuda=tr("Vendes según el día, el género del pescadero, los clientes del banco de alimentos y tu equipo. Una vez al día."))] + self.opciones_equipo(lambda: VH.refrescar_cima(p.app)) + p.sis.agroindustria.opciones_puesto()

    def hay_movil(self):
        return activo(self.p) and bool(self.st.puesto)

    def opciones_movil(self):
        if not self.hay_movil():
            return []
        app = self.p.app

        def menu():
            def ops():
                return [Opcion(self.estado_txt, ayuda=tr("Cómo va tu puesto."))] + self.opciones_equipo(lambda: m.refrescar(False)) + [
                    Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve atrás."))]
            m = Menu(app, tr("Tu puesto en el mercado"), ops)
            app.abrir(m)
        return [Opcion(self.estado_txt, menu, ayuda=tr("Tu puesto, quién te ayuda, tu equipo y lo que tienes que decidir."))]
