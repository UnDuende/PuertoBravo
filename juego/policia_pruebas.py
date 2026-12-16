"""De agente, lo que sueltan los caídos es una prueba (foro). Opción en Opciones, La calle, con las del oficio de policía:
«De agente, lo que sueltan los caídos»: pruebas para la comisaría (de serie), solo las armas o como antes.

Estando de servicio (tu turno de agente), en una operación contra una banda (policia_bandas.py) o en un encargo especial
de la reserva (reserva_policia.py), lo que sueltan los enemigos caídos (el arma, el dinero, los objetos de valor) y el
arma que le quitas a quien te ataca al desarmarle (desarme.py) no se quedan contigo ni cuentan como robados: van a una
bolsa de pruebas. La munición de un arma que ya llevas sigue siendo munición. En cualquier comisaría, «Entregar las
pruebas» las deja en el depósito: te dan una gratificación por cada una, y cada pocas cuentan en tu expediente para
ascender, como un aviso resuelto. Con «solo las armas», el dinero y los objetos son como antes.

Los números y las frases, con los demás de la policía, en vida.json, sección policia_equipo; la bolsa, en
j.policia_pruebas (estado_policia_pruebas.py). Solo jugando en solitario, como el oficio.
"""
from .formato import euros
from .i18n import tr
from .mochila import CATALOGO
from .policia_equipo import AJ
from .subsistemas import Subsistema, registrar

GRADOS = ("pruebas", "armas", "no")


def grado(p):
    v = p.cfg["policia_pruebas"]
    return v if v in GRADOS else "pruebas"


def cuantas_txt(n):
    return tr("una prueba") if n == 1 else tr("{n} pruebas").format(n=n)


@registrar
class PoliciaPruebas(Subsistema):
    nombre = "policia_pruebas"

    def en_acto(self):
        """¿Estás actuando como agente: de servicio, en una operación contra una banda o en un encargo de la reserva?"""
        p = self.p
        if grado(p) == "no" or getattr(p, "en_servidor", False) or not p.policia_activa():
            return False
        if p.es_agente() and p.de_servicio():
            return True
        d = p.mision["def"] if p.mision else {}
        if d.get("operacion_policial") and p.es_agente():
            return True
        return d.get("id") == "encargo_especial" and p.en_reserva()

    def bolsa(self):
        return self.j.policia_pruebas.bolsa

    def _guardar(self, tipo, ident, nombre, valor=0):
        """Mete algo en la bolsa. False si ya no cabe más."""
        b = self.bolsa()
        if len(b) >= AJ.entero("pruebas_max"):
            return False
        b.append({"tipo": tipo, "id": ident, "nombre": nombre, "valor": int(valor)})
        return True

    def recoger(self, o):
        """Recoges algo del suelo (partida.recoger, calle.recoger_botin, mochila.moc_recoger). True si va a la bolsa de
        pruebas (o no cabe y se queda donde estaba); False si sigue como siempre."""
        p = self.p
        if not self.en_acto():
            return False
        todo = grado(p) == "pruebas"
        if o.tipo == "arma":
            a = p.armas_d.get(getattr(o, "arma", "") or "")
            if not a:
                return False
            tipo, ident, nombre, valor = "arma", a["id"], a["nombre"], 0
        elif o.tipo == "valor" and todo and getattr(o, "robado", False):
            c = CATALOGO.get(getattr(o, "item", ""))
            if c is None:
                return False
            tipo, ident, nombre, valor = "objeto", c["id"], c["nombre"], c.get("valor", 0)
        elif o.tipo == "dinero" and todo and getattr(o, "tag", None) == "botin":
            tipo, ident, nombre, valor = "dinero", "", euros(int(o.valor)), int(o.valor)
        else:
            return False
        if not self._guardar(tipo, ident, nombre, valor):
            o.recogido = False
            if o not in p.objetos:
                p.objetos.append(o)
            p.app.son("error")
            p.decir(AJ.frase("frases_pruebas_llena"), True)
            return True
        if tipo != "dinero":
            p.son("recoger", cat="interfaz")
        n = cuantas_txt(len(self.bolsa()))
        if tipo == "arma":
            p.decir(AJ.frase("frases_prueba_arma", arma=nombre.lower(), n=n))
        elif tipo == "objeto":
            p.decir(AJ.frase("frases_prueba_objeto", objeto=nombre, n=n))
        else:
            p.decir(AJ.frase("frases_prueba_dinero", euros=nombre, n=n))
        return True

    def al_desarmar(self, arma):
        """desarme.py: el arma que le has quitado. Devuelve la frase que se añade si va a la bolsa, o cadena vacía si es tuya."""
        p = self.p
        a = p.armas_d.get(arma)
        if a is None or not self.en_acto() or not self._guardar("arma", a["id"], a["nombre"]):
            return ""
        return AJ.frase("frases_prueba_desarme")

    def entregar(self):
        """En la comisaría: dejas todo en el depósito de pruebas, cobras la gratificación y suma en tu expediente."""
        p, j = self.p, self.j
        b = list(self.bolsa())
        if not b:
            return False
        paga = sum(AJ.entero("pruebas_paga_arma") if x["tipo"] == "arma" else AJ.entero("pruebas_paga_objeto") if x["tipo"] == "objeto"
                   else int(x.get("valor", 0) * AJ("pruebas_dinero_pct") / 100.0) for x in b)
        self.bolsa().clear()
        j.policia_pruebas.entregadas = int(j.policia_pruebas.entregadas) + len(b)
        j.stats["pruebas_entregadas"] = j.stats.get("pruebas_entregadas", 0) + len(b)
        p.son("dinero", cat="interfaz")
        texto = AJ.frase("frases_pruebas_entrega", n=cuantas_txt(len(b)), euros=euros(paga))
        cada = AJ.entero("pruebas_por_servicio")
        if cada:
            antes = (j.policia_pruebas.entregadas - len(b)) // cada
            meritos = j.policia_pruebas.entregadas // cada - antes
            if meritos > 0 and p.es_agente():
                j.stats["serv_policia"] = j.stats.get("serv_policia", 0) + meritos
                texto += " " + AJ.frase("frases_pruebas_merito")
        if paga:
            j.dinero += paga
        p.cambiar_ciudadania(0.5)
        p.decir(texto, True)
        return True

    def opciones_comisaria(self, Opcion, refrescar=None):
        """La opción de la comisaría, si llevas pruebas."""
        if not self.bolsa():
            return []

        def texto():
            return tr("Entregar las pruebas que llevas: {n}").format(n=cuantas_txt(len(self.bolsa())))
        return [Opcion(texto, lambda: (self.entregar(), refrescar and refrescar()),
                       ayuda=tr("Lo que soltaron los caídos y lo que quitaste al desarmar, estando de servicio: lo dejas en el depósito de pruebas. "
                                "Te dan {a} por cada arma y {o} por cada objeto, y el {d} por ciento del dinero; cada {c} pruebas entregadas cuentan para ascender.").format(
                           a=euros(AJ.entero("pruebas_paga_arma")), o=euros(AJ.entero("pruebas_paga_objeto")), d=AJ.entero("pruebas_dinero_pct"),
                           c=AJ.entero("pruebas_por_servicio")))]


def opciones(lista_p):
    """La opción, en La calle, con las demás del oficio de policía (menus_opciones.py)."""
    return [lista_p("policia_pruebas", tr("De agente, lo que sueltan los caídos"),
                    {"pruebas": tr("son pruebas para la comisaría"), "armas": tr("solo las armas son pruebas"), "no": tr("te lo quedas, como antes")},
                    tr("Estando de servicio, en una operación contra una banda o en un encargo especial de la reserva, lo que sueltan los enemigos caídos y el arma que "
                       "le quitas a quien te ataca al desarmarle no son para ti ni cuentan como robados: van a una bolsa de pruebas. La munición de un arma que ya llevas "
                       "sigue siendo munición. En cualquier comisaría las entregas en el depósito: te dan una gratificación por cada una, y cada pocas cuentan para "
                       "ascender. Con son pruebas, que es lo de serie, las armas, el dinero y los objetos de valor; con solo las armas, el dinero y los objetos te los "
                       "quedas como antes; con te lo quedas, todo es como antes. Las cifras se cambian en el editor de mods. Solo jugando en solitario."),
                    depende="oficio_policia")]
