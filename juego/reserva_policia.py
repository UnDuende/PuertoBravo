"""La reserva de la policía y los avisos que suben (1.8.3, lo que pidieron en el foro). Dos opciones de Opciones, La
calle: «Agente especial de la reserva», con su subopción (cada cuánto llegan los encargos), y «De servicio, los avisos
suben de dificultad y de paga».

- Agente especial (reserva). Si llevas un rango en la policía (agente.py: oficial o más, en los datos) o eres una
  persona honrada con buena fama entre los vecinos y sin antecedentes, en cualquier comisaría puedes pedir el pase a la
  reserva. Sigues con tu vida y tu oficio (mecánico, taxista, lo que sea), y de vez en cuando la comisaría te llama al
  móvil con un encargo especial: seguir a alguien sin que te vea, vigilar un sitio, parar el coche de un sospechoso o
  llevar a un testigo protegido hasta la comisaría. Lo aceptas en el móvil (arriba del todo) o en la comisaría, y se
  juega como una misión corta. Cada encargo cumplido se paga, y con ellos ganas tu placa especial, que sube de
  categoría y hace que te paguen más. Si delinques, te dan de baja.
- Los avisos que suben. De servicio, como con los contratos de la taberna, cada pocos avisos resueltos la central te
  confía avisos más duros: más gente a la que reducir, menos tiempo para llegar y más paga. Antes solo subía la paga
  con el rango.

Nada de esto en un servidor. Igual para protagonistas hombres y mujeres. Los números, las frases, las placas y los
encargos están en data/datos/foro_banda.json (reserva_policia, encargos_especiales y avisos_progreso).
"""
from .i18n import tr
import random

from .ajustes import Ajustes

AJ = Ajustes("reserva_policia", {
    "rango_minimo": 2, "ciudadania_minima": 55, "prob_pocos": 15, "prob_normal": 35, "prob_muchos": 70, "hora_min": 9, "hora_max": 20,
    "caduca_horas": 4, "placa_bono": 10, "placa_bono_max": 60, "ciudadania_cumplido": 1.5, "fallos_baja": 3,
}, {
    "placas": [tr("1=la placa de agente especial"), tr("5=la placa especial de plata"), tr("12=la placa especial de oro")],
    "personas": [tr("Ramiro el Sastre"), tr("una mujer con gabardina gris"), tr("el contable de la naviera"), tr("Nieves Arroyo"), tr("un hombre con muletas"),
                 tr("la abogada Prados"), tr("el Rubio"), tr("Encarna la del quiosco")],
    "frases_pase": [tr("El comisario firma tu pase a la reserva: «No dejes tu trabajo. Cuando te necesitemos, te llamaremos»."),
                    tr("Te dan un número de teléfono que no sale en ninguna guía. Ya eres agente especial de la reserva.")],
    "frases_llamada": [tr("Te llama la comisaría, desde un número oculto: tienen un encargo especial para ti. {encargo}. Pagan {euros} euros. Lo tienes en el móvil, arriba del todo."),
                       tr("Mensaje cifrado de la comisaría: «{encargo}». {euros} euros. Contesta desde el móvil antes de unas horas.")],
    "frases_caduca": [tr("La comisaría ha pasado el encargo a otro agente: no contestaste a tiempo."), tr("El encargo especial ya no está: se lo han dado a otro.")],
    "frases_cumplido": [tr("Encargo especial cumplido. La comisaría te ingresa {euros} euros: «Buen trabajo»."), tr("La central confirma: encargo cumplido. {euros} euros para ti.")],
    "frases_placa": [tr("El comisario te entrega {placa}. Desde hoy te pagan más por cada encargo."), tr("Te llega {placa}, con tu nombre grabado. No lo enseñes por ahí.")],
    "frases_baja": [tr("La comisaría te da de baja en la reserva: con antecedentes, no puedes seguir."), tr("Te llaman para decirte que tu pase a la reserva queda anulado.")],
    "frases_cubre": [tr("Mientras dure el encargo, la comisaría responde por ti: ni multas ni denuncias por lo que pase en la persecución. Con la P pones en tu coche la luz con sirena."),
                     tr("La central te da cobertura: en este encargo no te multan por correr ni te denuncian por los golpes de la persecución. La P enciende la luz con sirena en el techo.")],
    "frases_nivel": [tr("Central: con lo que llevas resuelto, desde hoy te pasamos avisos más duros. Y se pagan mejor."),
                     tr("La central sube tu nivel: avisos de más riesgo, menos margen y más paga.")],
}, cero=("ciudadania_cumplido", "fallos_baja", "placa_bono", "prob_pocos", "prob_normal", "prob_muchos"))

AJP = Ajustes("avisos_progreso", {
    "cada": 5, "nivel_max": 8, "paga_por_nivel": 8, "plazo_por_nivel": 4, "plazo_minimo_pct": 60, "extra_cada": 3, "extra_max": 2, "suave_pct": 50,
}, {}, cero=("paga_por_nivel", "plazo_por_nivel", "extra_cada", "extra_max"))

_ENCARGOS_SERIE = [
    {"id": "seguimiento", "tipo": "seguir", "nombre": tr("Un seguimiento"), "paga": 380,
     "texto": tr("Ve a {lugar} y sigue a {persona} sin que te descubra hasta donde vaya. Guíate por sus pasos; la O te dice a cuánto va.")},
    {"id": "vigilancia", "tipo": "vigilar", "nombre": tr("Una vigilancia"), "paga": 300, "segundos": 45,
     "texto": tr("Vigila {lugar} desde cerca, sin que te vean. Cuando oigas pasos que se acercan, quédate quiet[o|a] o agáchate con la X."),
     "resultado": tr("Lo tienes: has visto quién entra y quién sale. La comisaría ya sabe lo que necesitaba.")},
    {"id": "detencion", "tipo": "perseguir", "nombre": tr("Una detención"), "paga": 450, "modelo": "sedan",
     "texto": tr("{persona} va a huir en coche desde {lugar}. Persíguele y para el coche a golpes. Pulsa Q para fijarlo.")},
    {"id": "testigo", "tipo": "escoltar", "nombre": tr("Proteger a un testigo"), "paga": 420,
     "texto": tr("Recoge en {lugar} a {persona}, testigo protegido, y acompáñale sin perderle hasta {destino}.")},
]
ENCARGOS = []
FRECUENCIAS = ("normal", "pocos", "muchos")
TIPOS = ("seguir", "vigilar", "perseguir", "escoltar")


def configurar(datos):
    ENCARGOS.clear()
    for d in datos.get("encargos_especiales") or []:
        if isinstance(d, dict) and d.get("id") and d.get("tipo") in TIPOS and d.get("texto"):
            ENCARGOS.append(dict(d))
    if not ENCARGOS:
        ENCARGOS.extend(dict(x) for x in _ENCARGOS_SERIE)


configurar({})


def activo(p):
    return bool(p.cfg["agente_especial"]) and not getattr(p, "en_servidor", False)


def placas():
    out = []
    for linea in AJ.lista("placas"):
        k, _, v = str(linea).partition("=")
        try:
            out.append((int(k), (v or k).strip()))
        except ValueError:
            continue
    return sorted(out)


class ReservaPolicia:
    """Mixin de Partida (por medio de foro_banda.ForoBanda)."""

    def res(self):
        fb = self.foro_banda_estado()
        r = fb.setdefault("reserva", {})
        r.setdefault("alta", 0)                # el día en que entraste en la reserva, o 0
        r.setdefault("hechos", 0)              # encargos especiales cumplidos
        r.setdefault("llamada", None)          # la llamada que va a llegar: {"cuando": minuto absoluto}
        r.setdefault("pendiente", None)        # el encargo que te han ofrecido: {"id", "hasta", "paga", "texto"...}
        r.setdefault("fallos", 0)
        r.setdefault("nivel_avisos", 0)        # el nivel de los avisos de servicio que ya se te ha dicho
        return r

    def res_ahora(self):
        return self.dia * 1440 + self.reloj

    def en_reserva(self):
        return activo(self) and bool(self.res()["alta"])

    def res_motivo(self):
        """Por qué no puedes pasar a la reserva, o vacío."""
        j = self.j
        if not activo(self):
            return tr("La reserva de la policía está desactivada. Se activa en Opciones, La calle.")
        if self.en_reserva():
            return tr("Ya eres agente especial de la reserva.")
        if j.estrellas:
            return tr("Con la policía buscándote, ni lo sueñes.")
        if self.hon_antecedentes():
            return tr("Con antecedentes en vigor no te admiten en la reserva.")
        agente = self.es_agente() and self.rango_policia() >= AJ.entero("rango_minimo")
        honrado = float(j.ciudadania) >= AJ("ciudadania_minima")
        if not (agente or honrado):
            from .agente import AJ as AG
            rangos = AG.lista("rangos")
            r = rangos[min(len(rangos) - 1, AJ.entero("rango_minimo"))]
            from . import genero
            return tr("Hace falta ser al menos {rango} en la policía, o que los vecinos te tengan en muy buena consideración (prestigio {n} o más).").format(
                rango=genero.resolver(r), n=AJ.entero("ciudadania_minima"))
        return ""

    def res_pasar(self):
        motivo = self.res_motivo()
        if motivo:
            self.app.son("error")
            return False, motivo
        r = self.res()
        r["alta"] = max(1, self.dia)
        r["fallos"] = 0
        self.son("reserva_placa", cat="interfaz")
        return True, AJ.frase("frases_pase")

    def res_dejar(self):
        r = self.res()
        r.update(alta=0, llamada=None, pendiente=None)
        return tr("Entregas el número de la reserva. Ya no te llamarán.")

    def res_placa(self):
        hechos = int(self.res()["hechos"])
        actual = None
        for n, nombre in placas():
            if hechos >= n:
                actual = nombre
        return actual

    def res_paga(self, base):
        bono = min(AJ("placa_bono_max"), AJ("placa_bono") * sum(1 for n, _ in placas() if int(self.res()["hechos"]) >= n))
        return int(round(float(base) * (1.0 + bono / 100.0) * (1.1 if float(self.j.ciudadania) >= 60 else 1.0)))

    # ------------------------------------------------------------------ cada medianoche y cada rato
    def dia_reserva(self, azar=random):
        if not self.en_reserva():
            return
        r = self.res()
        if self.hon_antecedentes() and not self.es_agente():
            r.update(alta=0, llamada=None, pendiente=None)
            self.decir(AJ.frase("frases_baja", azar))
            return
        if r["llamada"] or r["pendiente"] or not ENCARGOS:
            return
        prob = AJ("prob_" + (self.cfg["encargos_especiales"] if self.cfg["encargos_especiales"] in FRECUENCIAS else "normal"))
        if azar.random() * 100 < prob:
            a, b = sorted((AJ("hora_min"), AJ("hora_max")))
            r["llamada"] = {"cuando": self.dia * 1440 + azar.uniform(a, b) * 60}

    def actualizar_reserva(self, dt):
        self._res_t = getattr(self, "_res_t", 0.0) - dt
        if self._res_t > 0:
            return
        self._res_t = 1.0
        v = self.j.veh
        if self.sirena_propia and v is not None and not v.modelo.get("sirena") and not self.res_cubierto():
            self.sirena_propia.parar()                           # acabado el encargo, la luz del techo vuelve a la guantera
            self.sirena_propia = None
            self.decir(tr("Encargo acabado: quitas la luz con sirena del techo."), True)
        if not self.en_reserva():
            return
        r = self.res()
        ahora = self.res_ahora()
        p = r["pendiente"]
        if p and ahora > float(p.get("hasta", 0)):
            r["pendiente"] = None
            self.decir(AJ.frase("frases_caduca"))
        ll = r["llamada"]
        if not ll or ahora < float(ll.get("cuando", 0)) or self.mision or self.trabajo or self.j.estrellas or len(self.app.pila) > 1:
            return
        r["llamada"] = None
        d = random.choice(ENCARGOS)
        persona = random.choice(AJ.lista("personas") or [tr("el sospechoso")])
        paga = self.res_paga(d.get("paga", 350))
        r["pendiente"] = {"id": d["id"], "paga": paga, "persona": persona, "hasta": ahora + AJ("caduca_horas") * 60}
        self.son("reserva_encargo", cat="interfaz")
        self.decir(AJ.frase("frases_llamada", encargo=self.txt(d.get("nombre", "")), euros=paga))

    # ------------------------------------------------------------------ el encargo
    def res_encargo_txt(self):
        p = self.res()["pendiente"]
        if not p:
            return ""
        d = next((x for x in ENCARGOS if x["id"] == p["id"]), None)
        if d is None:
            return ""
        quedan = max(0, int((float(p["hasta"]) - self.res_ahora()) // 60))
        return tr("Encargo especial de la comisaría: {nombre}, {euros} euros. Te quedan unas {h} horas para aceptarlo").format(
            nombre=self.txt(d.get("nombre", "")), euros=p["paga"], h=quedan)

    def res_cubierto(self):
        """¿Estás en un encargo especial con la cobertura de la comisaría? (opción «reserva_cubre», foro 1145)."""
        return bool(self.mision and self.mision["def"].get("id") == "encargo_especial" and self.cfg["reserva_cubre"]
                    and not getattr(self, "en_servidor", False))

    def res_aceptar_motivo(self):
        m = self.mundo
        if self.mision or self.trabajo:
            return tr("Termina antes lo que tienes entre manos.")
        if self.j.estrellas:
            return tr("Con la policía buscándote no puedes hacer un encargo para ella.")
        if m.tipo in ("mar", "isla", "recinto") or not getattr(m, "policia", True) or getattr(m, "epoca", None):
            return tr("Aquí no hay encargos especiales: tienes que estar en una ciudad o un pueblo con comisaría.")
        return ""

    def res_aceptar(self):
        r = self.res()
        p = r["pendiente"]
        d = next((x for x in ENCARGOS if p and x["id"] == p["id"]), None)
        motivo = self.res_aceptar_motivo() if d else tr("Ya no hay ningún encargo esperándote.")
        if motivo:
            self.app.son("error")
            self.decir(motivo, True)
            return False
        m = self.mundo
        lugares = [l for l in m.lugares.values() if l.tipo not in ("salida", "muelle", "embarcadero", "comisaria") and "xy" not in l.d and l.id not in self.j.propiedades]
        if len(lugares) < 2:
            self.app.son("error")
            self.decir(tr("Aquí no hay sitio para un encargo especial."), True)
            return False
        lugar = random.choice(lugares)
        destino = random.choice([l for l in lugares if l is not lugar])
        comisarias = [l for l in m.lugares.values() if l.tipo == "comisaria"]
        if d["tipo"] == "escoltar" and comisarias:
            destino = random.choice(comisarias)
        kw = {"lugar": lugar.nombre, "destino": destino.nombre, "persona": p["persona"]}
        texto = self.txt(d.get("texto", ""))
        for k, v in kw.items():
            texto = texto.replace("{" + k + "}", v)
        paso = {"tipo": d["tipo"], "lugar": lugar.id, "texto": texto}
        if d["tipo"] in ("seguir", "escoltar"):
            paso.update(destino=destino.id, persona=p["persona"])
        elif d["tipo"] == "vigilar":
            paso.update(segundos=int(d.get("segundos", 45) or 45), radio=int(d.get("radio", 25) or 25), resultado=self.txt(d.get("resultado", "")))
        else:
            modelo = d.get("modelo") if d.get("modelo") in self.modelos else "sedan"
            paso.update(modelo=modelo, nombre=tr("Coche de {persona}").format(persona=p["persona"]), salud=int(d.get("salud", 110) or 110))
        paga = int(p["paga"])
        r["pendiente"] = None

        def hecho():
            rr = self.res()
            antes = self.res_placa()
            rr["hechos"] = int(rr["hechos"]) + 1
            self.j.stats["encargos_especiales"] = self.j.stats.get("encargos_especiales", 0) + 1
            self.dar_dinero(paga)
            self.cambiar_ciudadania(AJ("ciudadania_cumplido"))
            self.decir(AJ.frase("frases_cumplido", euros=paga))
            nueva = self.res_placa()
            if nueva and nueva != antes:
                self.son("reserva_placa", cat="interfaz")
                self.decir(AJ.frase("frases_placa", placa=nueva))
        self._empezar_repetible({"id": "encargo_especial", "titulo": tr("Encargo especial: {nombre}").format(nombre=self.txt(d.get("nombre", ""))), "lugar": lugar.id,
                                 "contador": "encargos_especiales_mis", "al_completar": hecho, "pasos": [paso], "recompensa": {"dinero": 0}})
        if self.res_cubierto():
            self.decir(AJ.frase("frases_cubre"))
        return True

    def res_rechazar(self):
        self.res()["pendiente"] = None
        return tr("Le dices a la comisaría que esta vez no puedes. Lo entienden.")

    # ------------------------------------------------------------------ los avisos de servicio que suben
    def pol_nivel(self):
        if self.cfg["avisos_suben"] == "no" or getattr(self, "en_servidor", False):
            return 0
        hechos = int((self.j.policia or {}).get("avisos", 0) or 0)
        return max(0, min(AJP.entero("nivel_max"), hechos // max(1, AJP.entero("cada"))))

    def pol_progreso(self, a):
        """Ajusta un aviso recién creado (agente._aviso_nuevo) a tu nivel: más paga, menos tiempo y más gente."""
        n = self.pol_nivel()
        k = AJP("suave_pct") / 100.0 if self.cfg["avisos_suben"] == "suave" else 1.0
        a["nivel"] = n
        a["paga_mult"] = 1.0 + AJP("paga_por_nivel") / 100.0 * n * k
        if n:
            f = max(AJP("plazo_minimo_pct") / 100.0, 1.0 - AJP("plazo_por_nivel") / 100.0 * n * k)
            a["limite"] *= f
            a["plazo"] *= f
            cada = AJP.entero("extra_cada")
            a["n_mas"] = min(AJP.entero("extra_max"), int(n * k) // cada) if cada else 0
        r = self.res()
        if n > int(r.get("nivel_avisos", 0) or 0):
            r["nivel_avisos"] = n
            self.decir(AJ.frase("frases_nivel"))
        return a


def opciones(si_no):
    """La opción de la cobertura, en La calle: gente, policía y bandas, con las demás de la reserva (menus_opciones.py)."""
    return [si_no("reserva_cubre", tr("En un encargo especial, la comisaría te cubre"),
                  tr("Con sí, que es lo de serie, mientras haces un encargo especial de la reserva vas como agente: no te multan por correr, por saltarte un semáforo "
                     "ni por los radares, y los golpes a otros coches durante la persecución no son delito ni te los reclama la aseguradora, porque la comisaría se hace "
                     "cargo. Con la P pones en tu coche la luz con sirena, para que el tráfico se aparte; en un seguimiento, ojo, que te delata. Atropellar a alguien o "
                     "disparar sin motivo sí cuenta. Con no, en los encargos vas como cualquiera, con multas y denuncias. Solo jugando en solitario."),
                  depende="agente_especial")]


# ====================================================================== los menús
def opciones_comisaria(p, l, Menu, Opcion, refrescar=None):
    """Lo que añade la reserva al menú de una comisaría."""
    if not activo(p):
        return []
    app = p.app
    if not p.en_reserva():
        motivo = p.res_motivo()

        def pasar():
            ok, texto = p.res_pasar()
            app.decir(texto, True)
            if refrescar:
                refrescar()
        return [Opcion(tr("Pedir el pase a agente especial de la reserva") + (". " + motivo if motivo else ""), pasar,
                       ayuda=tr("Sigues con tu vida y tu oficio, y de vez en cuando la comisaría te llama con un encargo especial: un seguimiento, una vigilancia, "
                                "una detención o proteger a un testigo, con su paga y tu placa especial. Hace falta un rango en la policía o muy buena fama entre los vecinos, "
                                "y no tener antecedentes."))]
    ops = [Opcion(lambda: tr("Agente especial de la reserva: {n} encargos cumplidos. {placa}").format(n=p.res()["hechos"], placa=(p.res_placa() or tr("aún sin placa especial")).capitalize()),
                  ayuda=tr("Cada encargo cumplido cuenta para tu placa especial, y cada placa sube lo que te pagan por encargo."))]
    if p.res()["pendiente"]:
        ops += opciones_encargo(p, Opcion, refrescar)
    if not p.es_agente():
        ops += p.sis.policia_pruebas.opciones_comisaria(Opcion, refrescar)      # entregar lo de los caídos del encargo (policia_pruebas.py)
    ops.append(Opcion(tr("Dejar la reserva"), lambda: (app.decir(p.res_dejar(), True), refrescar and refrescar()),
                      ayuda=tr("Ya no te llamarán. Puedes volver a pedir el pase cuando quieras.")))
    return ops


def opciones_encargo(p, Opcion, refrescar=None):
    """Aceptar o rechazar el encargo especial pendiente (en el móvil, arriba del todo, y en la comisaría)."""
    if not activo(p) or not p.res()["pendiente"]:
        return []
    app = p.app

    def aceptar():
        if p.res_aceptar():
            while len(app.pila) > 1 and app.pila[-1] is not p:      # vuelves al juego: la misión ya está en marcha
                app.cerrar(app.pila[-1])

    def rechazar():
        app.decir(p.res_rechazar(), True)
        if refrescar:
            refrescar()
    return [Opcion(lambda: p.res_encargo_txt() + tr(". Intro para aceptarlo"), aceptar, callado=True,
                   ayuda=tr("Empieza al momento como una misión corta: el GPS te lleva. Si lo dejas a medias, no se paga.")),
            Opcion(tr("Rechazar el encargo especial"), rechazar, ayuda=tr("No pasa nada: ya te llamarán otro día."))]
