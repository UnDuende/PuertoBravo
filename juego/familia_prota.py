"""La familia del protagonista (1.8.6, issue 141): madre, hermanos y primos, fuera de Puerto Bravo.

Cada protagonista tiene la suya (Dani, además, a la tía Encarna, en la Gaviota). Viven y trabajan en los pueblos de
alrededor: se les llama por teléfono desde el móvil, en «Tu familia», una vez al día, y se les visita donde están (en el
menú de ese sitio sale «Visitar a...»). Cuentan sus cosas y te piden alguna vez un favor o dinero. Lo que haces se sabe:
si te buscan la policía o sales en el periódico por algo malo, se preocupan, y una madre lo nota la primera. En Navidad
pueden venir a la cena, y en el día de la madre conviene llamar a la tuya.

Cuando la historia sigue con otra persona (la muerte permanente, vida_sigue.py, o pasar el testigo, historia_mas.py), la
familia se vuelve a contar desde quien sigue (al_relevo): la madre de quien murió es tu abuela si eras su hija, los
demás hijos de quien murió son tus hermanos (no tus hijos) y sus hermanos, tus tíos. Los hermanos mayores de edad hacen
su vida y se les llama aquí; los menores se van con su otro padre o su otra madre, con sus abuelos o, si no hay nadie
(cuidan_menores), quedan a tu cargo hasta que se hacen mayores, sin dejar de ser tus hermanos. Con quien sigue también
pueden seguir los hermanos adultos de quien murió (hermanos_adultos), si no deja hijos mayores de edad.

Los miembros de cada familia están en los datos (evolucion.json, sección familia_protagonista) y en el editor. Opción
«Tu familia» (Opciones, Vida, reputación y consecuencias): sí o no. Subsistema p.sis.familia_prota; el cariño con
cada uno y la familia que se trae de quien murió, en j.familia_prota (estado_evolucion.py).
"""
import random

from . import contenido
from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar
from .menus import Menu, Opcion
from .formato import euros
from . import familia as F

AJ = Ajustes("familia_prota_aj", {"llamada_carino": 3, "visita_carino": 8, "visita_animo": 6, "visita_horas": 2, "favor_pct": 6, "favor_min": 100,
                                  "favor_max": 600, "preocupa_carino": 4, "olvido_dias": 14, "olvido_carino": 3},
             {"frases_llamada": [tr("Hablas un rato con {n}. {noticia}")],
              "noticias": [tr("Te cuenta que en el pueblo han arreglado por fin la fuente."), tr("Te pregunta si comes bien."), tr("Te cuenta un chisme de los vecinos que te hace reír."),
                           tr("Te dice que te echa de menos y que a ver cuándo vas."), tr("Te cuenta que ha estado con gripe, pero que ya está bien."),
                           tr("Te cuenta que ha empezado algo nuevo y está ilusionad[o|a]."), tr("Te pregunta por tu vida, y por si hay alguien especial.")],
              "frases_visita": [tr("Pasas un rato con {n}: os ponéis al día, comida casera y alguna risa.")],
              "frases_favor": [tr("Te llama {n}: le hacen falta {euros} para algo urgente. ¿Le ayudas? En el móvil, Tu familia.")],
              "frases_preocupa": [tr("Te llama {n}, preocupad[o|a]: se ha enterado de que andas metido en líos. «Ten cuidado, por favor»."),],
              "frases_olvido": [tr("Hace mucho que no sabes nada de {n}. Una llamada no cuesta nada.")],
              "frases_madre": [tr("Llamas a tu madre por su día. Se le quiebra la voz de la alegría.")],
              # quién es cada uno cuando la historia sigue con otra persona: el nombre del parentesco, de hombre y de mujer
              "parentesco_progenitor": [tr("tu padre"), tr("tu madre")], "parentesco_hermano": [tr("tu hermano"), tr("tu hermana")],
              "parentesco_abuelo": [tr("tu abuelo"), tr("tu abuela")], "parentesco_bisabuelo": [tr("tu bisabuelo"), tr("tu bisabuela")],
              "parentesco_tio": [tr("tu tío"), tr("tu tía")], "parentesco_primo": [tr("tu primo"), tr("tu prima")],
              "parentesco_sobrino": [tr("tu sobrino"), tr("tu sobrina")], "parentesco_cunado": [tr("tu cuñado"), tr("tu cuñada")],
              "parentesco_suegro": [tr("tu suegro"), tr("tu suegra")], "parentesco_pariente": [tr("un pariente tuyo"), tr("una pariente tuya")],
              "parentesco_su_progenitor": [tr("su padre"), tr("su madre")],
              # con quién se quedan los menores de edad de quien murió, por orden: su otro padre o su otra madre, sus abuelos o tú
              "cuidan_menores": ["otro_progenitor", "abuelos", "a_tu_cargo"],
              "frases_relevo_adulto": [tr("{n}, {que}, ya es mayor de edad y hace su vida. Sigue en tu familia: en el móvil, en Tu familia.")],
              "frases_relevo_menor_con": [tr("{n}, {que}, aún es menor de edad: se queda a vivir con {quien}. En el móvil, en Tu familia, le llamas cuando quieras.")],
              "frases_relevo_menor_tu": [tr("{n}, {que}, aún es menor de edad y no tiene a nadie más: se queda a tu cargo hasta que sea mayor. "
                                            "Le cuidas en casa como a un hijo, pero es {que}.")],
              "frases_relevo_menor_acogida": [tr("{n}, {que}, aún es menor de edad y no tiene a nadie más que le cuide: se va con una familia de acogida. "
                                                 "En el móvil, en Tu familia, le llamas cuando quieras.")],
              "frases_se_independiza": [tr("{n}, {que}, ya es mayor de edad y se va a vivir por su cuenta. Sigue en tu familia: en el móvil, en Tu familia.")]},
             cero=("favor_pct", "preocupa_carino", "olvido_carino"))

# Lo que es cada uno de la familia de quien murió para quien sigue la historia, según lo que es quien sigue de quien murió
# («hijo», «hermano» o «pareja»). Lo que no está, es un pariente.
RELEVO = {
    "hijo": {"progenitor": "abuelo", "hermano": "tio", "abuelo": "bisabuelo", "tio": "pariente", "primo": "pariente", "sobrino": "primo",
             "hijo": "hermano", "cunado": "tio", "suegro": "abuelo"},
    "hermano": {"progenitor": "progenitor", "hermano": "hermano", "abuelo": "abuelo", "tio": "tio", "primo": "primo", "sobrino": "sobrino",
                "hijo": "sobrino", "cunado": "pariente", "suegro": "pariente"},
    "pareja": {"progenitor": "suegro", "hermano": "cunado", "abuelo": "pariente", "tio": "pariente", "primo": "pariente", "sobrino": "sobrino",
               "hijo": "hijo", "cunado": "hermano", "suegro": "progenitor"},
}
# El parentesco de los miembros de serie que no lo dicen («rol»), por su identificador.
ROL_DE_ID = {"madre": "progenitor", "padre": "progenitor", "hermano": "hermano", "hermana": "hermano", "abuelo": "abuelo", "abuela": "abuelo",
             "tio": "tio", "tia": "tio", "primo": "primo", "prima": "primo", "sobrino": "sobrino", "sobrina": "sobrino"}


def rol_de(x):
    """Lo que es de ti un miembro de tu familia: progenitor, hermano, abuelo, tio, primo..."""
    return str(x.get("rol") or ROL_DE_ID.get(str(x.get("id", "")), "pariente"))


def parentesco_txt(rol, gen):
    nombres = AJ.lista("parentesco_" + rol) if ("parentesco_" + rol) in AJ.l else AJ.lista("parentesco_pariente")
    return nombres[1 if gen == "m" and len(nombres) > 1 else 0]


def _f(**kw):
    return kw


# Las familias de serie: por protagonista, cada uno con su sitio (donde está de día).
FAMILIA_SERIE = [
    _f(personaje="dani", id="madre", nombre="Carmen", parentesco=tr("tu madre"), genero="m", lugar="vs_cooperativa",
       desc=tr("Trabaja en la cooperativa de Villaseca desde que se fue de la ciudad. Fuerte, cariñosa y con mucho genio.")),
    _f(personaje="dani", id="hermano", nombre="Nico", parentesco=tr("tu hermano pequeño"), genero="h", lugar="sl_universidad", edad=21,
       desc=tr("Estudia en la universidad de San Lucero. El listo de la familia, y lo sabe.")),
    _f(personaje="dani", id="prima", nombre="Lola", parentesco=tr("tu prima"), genero="m", lugar="mf_meson",
       desc=tr("Lleva el mesón de Monteferro. Siempre tiene un plato caliente para ti.")),
    _f(personaje="alex", id="madre", nombre="Rosa", parentesco=tr("tu madre"), genero="m", lugar="vs_tienda", desc=tr("Tiene la tienda de Villaseca. Nunca le gustaron las carreras.")),
    _f(personaje="alex", id="hermana", nombre="Irene", parentesco=tr("tu hermana"), genero="m", lugar="sl_mercado", edad=36, desc=tr("Vende fruta en el mercado de San Lucero.")),
    _f(personaje="sam", id="padre", nombre="Julián", parentesco=tr("tu padre"), genero="h", lugar="cb_taberna", desc=tr("Pescador retirado en Cala Brava. De pocas palabras.")),
    _f(personaje="sam", id="primo", nombre="Toni", parentesco=tr("tu primo"), genero="h", lugar="mf_taberna", desc=tr("Minero en Monteferro. Cuenta chistes malísimos.")),
    _f(personaje="cris", id="madre", nombre="Pilar", parentesco=tr("tu madre"), genero="m", lugar="ff_meson", desc=tr("Lleva el mesón de Fuentefría con mano de hierro.")),
    _f(personaje="cris", id="hermano", nombre="Rubén", parentesco=tr("tu hermano"), genero="h", lugar="sl_bocateria", edad=23, desc=tr("Trabaja en la bocatería de San Lucero mientras termina sus estudios.")),
]
_DATOS = {"familia": [dict(x) for x in FAMILIA_SERIE]}
_AZAR = random.Random()                                         # sus tiradas no tocan el azar del resto del juego


def configurar(d):
    v = [x for x in d.get("familia_protagonista", []) if isinstance(x, dict) and x.get("id") and x.get("personaje")]
    _DATOS["familia"] = v or [dict(x) for x in FAMILIA_SERIE]


def _cfg(p, k, serie):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


@registrar
class FamiliaProta(Subsistema):
    nombre = "familia_prota"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    def activo(self):
        return _cfg(self.p, "familia_prota", True) is not False and contenido.permite(self.p, "familia_prota")

    def st(self):
        return self.j.familia_prota

    def miembros(self):
        if not self.activo():
            return []
        return self._todos()

    def _todos(self):
        """Toda tu familia, con la opción encendida o no: la de tu protagonista en los datos y la que viene de quien murió."""
        pj = getattr(self.p.j, "personaje", "dani")
        extra = [x for x in self.st().extra if isinstance(x, dict) and x.get("id")] if isinstance(self.st().extra, list) else []
        return [x for x in _DATOS["familia"] if x.get("personaje") == pj] + extra

    def es_madre(self, x):
        return rol_de(x) == "progenitor" and x.get("genero") == "m"

    def reg(self, x):
        return self.st().gente.setdefault(x["id"], {"carino": 60, "llamada": -1, "visita": -1, "ultimo": self.p.dia})

    def quien(self, x):
        return tr("{n}, {p}").format(n=x["nombre"], p=x["parentesco"])

    # ------------------------------------------------------------------ llamar y visitar
    def llamar(self, x):
        p = self.p
        r = self.reg(x)
        if r["llamada"] == p.dia:
            return tr("Hoy ya has hablado con {n}.").format(n=x["nombre"])
        r["llamada"] = r["ultimo"] = p.dia
        madre = self.es_madre(x) and hasattr(p.sis, "fiestas_mas") and p.sis.fiestas_mas.es_hoy("dia_madre")
        r["carino"] = min(100, int(r["carino"]) + AJ.entero("llamada_carino") * (3 if madre else 1))
        p.son("movil", cat="interfaz", vol=0.5)
        if madre:
            p.cambiar_animo(5)
            return AJ.frase("frases_madre")
        noticia = _AZAR.choice(AJ.lista("noticias")) if AJ.lista("noticias") else ""
        return AJ.frase("frases_llamada", n=x["nombre"], noticia=noticia)

    def visitar(self, x):
        p = self.p
        r = self.reg(x)
        if r["visita"] == p.dia:
            return tr("Hoy ya has estado con {n}.").format(n=x["nombre"])
        r["visita"] = r["ultimo"] = p.dia
        r["carino"] = min(100, int(r["carino"]) + AJ.entero("visita_carino"))
        p.cambiar_animo(AJ.entero("visita_animo"))
        p.pasar_horas(AJ.entero("visita_horas"))
        p.son("comer", cat="interfaz")
        return AJ.frase("frases_visita", n=x["nombre"])

    def opciones_lugar(self, l):
        if l is None or not self.activo():
            return []
        return [Opcion(tr("Visitar a {q}").format(q=self.quien(x)), (lambda x=x: self.p.app.decir(self.visitar(x), True)),
                       ayuda=x.get("desc", "")) for x in self.miembros() if x.get("lugar") == l.id]

    def opciones_movil(self, Opcion_):
        if not self.miembros():
            return []
        return [Opcion_(tr("Tu familia"), self.menu, ayuda=tr("Tu madre, tus hermanos o tus primos: llamarles, saber cómo están y lo que te piden."))]

    def abrir_peticion(self, ref, al_resolver=None):
        """Desde la notificación del móvil: el favor que te pide tu familia, en Tu familia. False si ya no espera respuesta."""
        if not self.st().favor or str(self.st().favor.get("uid", "")) != str(ref):
            return False
        self.menu()
        return True

    def menu(self):
        p, st = self.p, self.st()

        def llamar(x):
            def f():
                p.app.decir(self.llamar(x), True)
                m.refrescar(False)
            return f

        def favor(dar):
            def f():
                x = next((y for y in self.miembros() if y["id"] == st.favor.get("id")), None)
                n = int(st.favor.get("euros", 0))
                ref = str(st.favor.get("uid", ""))
                if x is None:
                    st.favor = {}
                    p.sis.movil.resuelta(self.nombre, ref, tr("Ya no espera respuesta."))
                    return
                if dar and p.j.dinero < n:                       # sin dinero encima no se manda: el favor sigue esperando
                    p.app.son("error")
                    p.app.decir(tr("No llevas {e} encima para mandárselo. Sácalo del banco y vuelve a intentarlo, o dile que ahora no puedes.").format(e=euros(n)), True)
                    return
                st.favor = {}
                r = self.reg(x)
                if dar and p.pagar(n):
                    r["carino"] = min(100, int(r["carino"]) + 10)
                    texto = tr("Le mandas {e} a {n}. Te lo agradece de corazón.").format(e=euros(n), n=x["nombre"])
                else:
                    r["carino"] = max(0, int(r["carino"]) - 5)
                    texto = tr("Le dices a {n} que ahora no puedes.").format(n=x["nombre"])
                p.app.decir(texto, True)
                p.sis.movil.resuelta(self.nombre, ref, texto)
                m.refrescar(False)
            return f

        def ops():
            lista = []
            if st.favor:
                x = next((y for y in self.miembros() if y["id"] == st.favor.get("id")), None)
                if x is not None:
                    lista.append(Opcion(tr("Ayudar a {n} con {e}").format(n=x["nombre"], e=euros(int(st.favor.get("euros", 0)))), favor(True), ayuda=tr("Te lo agradece.")))
                    lista.append(Opcion(tr("Decirle que ahora no puedes"), favor(False), ayuda=tr("Lo entiende, pero le duele.")))
            for x in self.miembros():
                r = self.reg(x)
                como = tr("muy unidos") if r["carino"] >= 75 else tr("bien") if r["carino"] >= 45 else tr("algo distanciados")
                ayuda = x.get("desc", "")
                if x.get("vive_con") and not self.es_adulto(x):
                    ayuda = tr("Vive con {q}.").format(q=x["vive_con"])
                elif isinstance(x.get("hijo"), dict):
                    ayuda = tr("Ya es mayor de edad y hace su vida.")
                lista.append(Opcion(tr("Llamar a {q}. Estáis {c}").format(q=self.quien(x), c=como), llamar(x), ayuda=ayuda))
            lista.append(Opcion(tr("Volver"), lambda: p.app.cerrar(m)))
            return lista
        m = Menu(p.app, tr("Tu familia"), ops)
        p.app.abrir(m)

    # ------------------------------------------------------------------ cada día
    def _al_dia(self, dia, azar=_AZAR):
        p, st = self.p, self.st()
        self._mayores_a_cargo()
        gente = self.miembros()
        if not gente:
            return
        malo = bool(p.j.estrellas) or (p.hon_antecedentes() if hasattr(p, "hon_antecedentes") else False)
        if malo and int(st.preocupada) < dia - 7:
            st.preocupada = dia
            x = next((y for y in gente if self.es_madre(y)), gente[0])
            self.reg(x)["carino"] = max(0, int(self.reg(x)["carino"]) - AJ.entero("preocupa_carino"))
            p.son("movil", cat="interfaz", vol=0.5)
            p.decir(AJ.frase("frases_preocupa", n=x["nombre"]))
            return
        if not st.favor and azar.random() * 100 < AJ("favor_pct"):
            x = azar.choice(gente)
            st.favor = {"id": x["id"], "euros": azar.randint(*sorted((AJ.entero("favor_min"), AJ.entero("favor_max")))), "uid": "{d}.{i}".format(d=dia, i=x["id"])}
            p.son("movil", cat="interfaz", vol=0.5)
            texto = AJ.frase("frases_favor", n=x["nombre"], euros=euros(st.favor["euros"]))
            p.decir(texto)
            p.sis.movil.peticion(texto, self.nombre, st.favor["uid"])      # Intro en Notificaciones abre Tu familia
            return
        for x in gente:
            r = self.reg(x)
            if dia - int(r["ultimo"]) == AJ.entero("olvido_dias"):
                r["carino"] = max(0, int(r["carino"]) - AJ.entero("olvido_carino"))
                p.decir(AJ.frase("frases_olvido", n=self.quien(x)))
                break

    # ------------------------------------------------------------------ cuando la historia sigue con otra persona
    def edad(self, x):
        """Los años de un miembro: los de su ficha de hijo si lo fue de quien murió, o los de los datos y los que han pasado
        para los adultos (None si no los dicen)."""
        if isinstance(x.get("hijo"), dict):
            return self.p.fam_anios(x["hijo"])
        try:
            return int(x["edad"]) + int(self.p.vs_anios_pasados()) if x.get("edad") not in (None, "") else None
        except (TypeError, ValueError):
            return None

    def es_adulto(self, x):
        if isinstance(x.get("hijo"), dict):
            return self.p.fam_es_adulto(x["hijo"])
        e = self.edad(x)
        return e is not None and e >= F.ETAPAS[-1]["edad_desde"]

    def miembro(self, ident):
        return next((x for x in self._todos() if x.get("id") == ident), None)

    def hermanos_adultos(self):
        """Tus hermanos mayores de edad, los que pueden seguir tu historia si no dejas hijos mayores: del mayor al menor."""
        out = [x for x in self.miembros() if rol_de(x) == "hermano" and self.es_adulto(x)]
        return sorted(out, key=lambda x: -(self.edad(x) or 0))

    def _nuevo_id(self, base):
        ids = {x.get("id") for x in self._todos()}
        n = 1
        while f"{base}_{n}" in ids:
            n += 1
        return f"{base}_{n}"

    def al_relevo(self, tipo, quita=""):
        """La historia sigue con otra persona, que es «hijo», «hermano» o «pareja» de quien murió (`quita`: el miembro de la
        familia que pasa a ser tú). Cada uno de la familia pasa a ser lo que es de quien sigue (RELEVO), y los demás hijos
        de quien murió dejan de ser tus hijos: los mayores de edad hacen su vida y los menores se quedan con quien les
        cuida (cuidan_menores). Con la pareja, sus hijos siguen siendo sus hijos. Devuelve las frases de lo que pasa con
        cada uno. Hay que llamarlo antes de cambiar de protagonista."""
        p, st = self.p, self.st()
        tabla = RELEVO.get(tipo, {})
        antes = [x for x in self._todos() if x.get("id") != quita]
        abuelos = []                                             # los padres de quien murió: los abuelos de sus hijos
        nuevos = []
        for x in antes:
            rol = tabla.get(rol_de(x), "pariente")
            y = {k: v for k, v in x.items() if k != "personaje"}
            y.update(rol=rol, parentesco=parentesco_txt(rol, x.get("genero")))
            nuevos.append(y)
            if rol_de(x) == "progenitor":
                abuelos.append(y)
        lineas = []
        if tipo != "pareja":
            for h in list(p.fam_hijos()):
                rol = tabla.get(h.get("tutela") or "hijo", "pariente")
                que = parentesco_txt(rol, h.get("genero"))
                nombre = h.get("nombre") or que
                if p.fam_es_adulto(h):
                    nuevos.append(self._de_hijo(h, rol, que))
                    lineas.append(AJ.frase("frases_relevo_adulto", n=nombre, que=que))
                    p.fam()["hijos"].remove(h)
                    continue
                quien = self._quien_cuida(h, abuelos)
                if quien == "a_tu_cargo":
                    h.update(tutela=rol, custodia="tuya", pareja="")
                    lineas.append(AJ.frase("frases_relevo_menor_tu", n=nombre, que=que))
                    continue
                nuevos.append(dict(self._de_hijo(h, rol, que), vive_con=quien or ""))
                lineas.append(AJ.frase("frases_relevo_menor_con", n=nombre, que=que, quien=quien) if quien else
                              AJ.frase("frases_relevo_menor_acogida", n=nombre, que=que))
                p.fam()["hijos"].remove(h)
        st.extra = nuevos
        if st.favor and not any(x.get("id") == st.favor.get("id") for x in nuevos):
            st.favor = {}
        return lineas

    def _de_hijo(self, h, rol, que):
        """Un hijo de quien murió, como miembro de tu familia: su nombre y su ficha de hijo, para saber su edad."""
        ident = self._nuevo_id("hijo%s" % h.get("id", ""))
        self.st().gente[ident] = {"carino": int(max(0, min(100, float(h.get("carino", 60) or 60)))), "llamada": -1, "visita": -1, "ultimo": self.p.dia}
        return {"id": ident, "nombre": h.get("nombre") or que, "genero": h.get("genero", "h"), "rol": rol, "parentesco": que, "lugar": "", "desc": "",
                "hijo": {k: v for k, v in h.items() if k in ("id", "nombre", "genero", "nacio", "edad", "edad_dia", "aspecto", "pareja", "via")}}

    def _quien_cuida(self, h, abuelos):
        """Con quién se queda un menor de edad de quien murió: "a_tu_cargo", el texto de quién le cuida, o "" si nadie (acogida)."""
        p = self.p
        for quien in AJ.lista("cuidan_menores"):
            if quien == "otro_progenitor" and h.get("pareja"):
                pers = p.persona_social(h["pareja"]) if hasattr(p, "persona_social") else None
                if pers:
                    return tr("{n}, {que}").format(n=pers["nombre"], que=parentesco_txt("su_progenitor", pers.get("genero")))
            elif quien == "abuelos" and abuelos:
                x = abuelos[0]
                return tr("{n}, {que}").format(n=x["nombre"], que=x["parentesco"])
            elif quien == "a_tu_cargo":
                return "a_tu_cargo"
        return ""

    def _mayores_a_cargo(self):
        """Los hermanos o sobrinos que quedaron a tu cargo, al hacerse mayores de edad, se van a vivir por su cuenta."""
        p = self.p
        for h in list(p.fam_hijos()):
            if h.get("tutela") and p.fam_es_adulto(h):
                que = parentesco_txt(h["tutela"], h.get("genero"))
                self.st().extra = list(self.st().extra or []) + [self._de_hijo(h, h["tutela"], que)]
                p.fam()["hijos"].remove(h)
                p.decir(AJ.frase("frases_se_independiza", n=h.get("nombre") or que, que=que))

    def para_la_cena(self):
        """fiestas_mas.cena: los de la familia con quien estás bien vienen a la cena de Nochebuena."""
        return [x["nombre"] for x in self.miembros() if int(self.reg(x)["carino"]) >= 60]


def opciones(si_no):
    return [si_no("familia_prota", tr("Tu familia"),
                  tr("Con sí, que es lo de serie, tu protagonista tiene madre, hermanos o primos en los pueblos de alrededor: les llamas desde el móvil, en Tu familia, "
                     "les visitas donde están, te cuentan sus cosas, te piden algún favor y se preocupan si andas en líos. En Navidad vienen a la cena. Con no, no salen."))]
