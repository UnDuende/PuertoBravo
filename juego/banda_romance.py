"""El romance dentro de tu banda (1.8.6, issue 139). Solo con el contenido para adultos y la vida sentimental.

Con alguien de tu banda puede empezar algo: lo empiezas tú, coqueteando desde su ficha, o alguna vez lo empieza él o
ella, con una llamada. No es un sistema de pareja aparte: esa persona pasa a tu Vida social, con su ficha de contacto,
y desde ahí os veis como con cualquiera (citas, gestos, pasar la noche juntos, pedirle que sea tu pareja). Todo lo de
siempre cuenta: si tienes pareja fuera, puede enterarse (pareja_se_entera.py).

Y lo de la banda también:
- Mientras dura, gana lealtad; pero los demás lo notan: alguno se pica de celos, y si le ascienden, se quejan de
  favoritismo.
- Si rompéis, se lo toma muy mal: pierde mucha lealtad y puede irse.
- Si cae o le detienen, te duele, y la banda lo sabe.

Opción «Romance en tu banda» (Opciones, Tu banda, tu armero y tu taller de armas): sí o no. Subsistema p.sis.banda_romance;
lo suyo, en j.banda_viva.romance.
"""
import random

from . import contenido
from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar
from .menus import Opcion
from . import laboratorio, noches

AJ = Ajustes("banda_romance", {"coqueteo_pct": 55, "empieza_lealtad": 70, "empieza_pct": 3, "afinidad_inicial": 20, "lealtad_dia_pct": 40,
                               "celos_pct": 15, "favoritismo_lealtad": 4, "ruptura_lealtad": 25, "se_va_lealtad": 20},
             {"frases_coqueteo_si": [tr("A {n} se le escapa una sonrisa. Algo ha cambiado entre vosotros: ahora lo tienes también en tu Vida social.")],
              "frases_coqueteo_no": [tr("{n} se ríe y cambia de tema. Ahí no hay nada, o no todavía.")],
              "frases_empieza": [tr("{n} te llama a deshoras: «No sé cómo decirte esto... me gustas. Mucho». En el móvil, Lo que te piden los tuyos.")],
              "frases_acepta": [tr("Le dices que tú también. {n} está en tu Vida social.")],
              "frases_rechaza": [tr("Le dices que mejor no. {n} dice que lo entiende, pero se le nota.")],
              "frases_celos": [tr("{n} se ha enterado de lo tuyo con {m} y no le ha sentado bien.")],
              "frases_favoritismo": [tr("En la banda se quejan: «Claro, a {n} le ascienden porque se acuesta con el jefe»."),
                                     tr("En la banda se quejan: «Claro, a {n} le ascienden porque se acuesta con la jefa».")],
              "frases_ruptura": [tr("{n} no se toma nada bien lo vuestro: pierde mucha lealtad.")],
              "frases_ruptura_se_va": [tr("{n} no puede seguir viéndote cada día: se va de la banda.")],
              "frases_pierdes": [tr("Has perdido a {n}. Lo vuestro era más que la banda, y todos lo saben.")],
              "frases_detenido": [tr("Han detenido a {n}, y no es solo uno de los tuyos.")]},
             cero=("empieza_pct", "celos_pct", "favoritismo_lealtad"))

PREFIJO = "banda_"


_AZAR = random.Random()                                         # sus tiradas no tocan el azar del resto del juego


def _cfg(p, k, serie):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


@registrar
class BandaRomance(Subsistema):
    nombre = "banda_romance"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    def activo(self):
        p = self.p
        try:
            adultos = p.modo_adulto() and p.vida_sentimental()
        except (AttributeError, TypeError):
            adultos = False
        return adultos and _cfg(p, "banda_romance", True) is not False and contenido.permite(p, "banda_romance") and hasattr(p, "bp_activa") and p.bp_activa() and bool(p.j.banda)

    def pid(self, f):
        return PREFIJO + str(f.get("id"))

    def es_tuyo(self, f):
        """¿Hay algo entre tú y esta persona de tu banda?"""
        return str(f.get("id")) in self.j.banda_viva.romance

    def relacion(self, f):
        return self.p.j.relaciones.get(self.pid(f))

    # ------------------------------------------------------------------ empezar
    def contacto(self, f):
        """Su ficha en tu Vida social, la primera vez."""
        p = self.p
        pid = self.pid(f)
        r = p.relacion(pid)
        if not r.get("contacto"):
            personas = p.dato_adulto("personas") or []
            caracteres = [x.get("caracter") for x in personas if x.get("caracter")] or ["tranquilo"]
            acts = [a["id"] for a in p.dato_adulto("actividades")]
            rng = random.Random(pid + str(getattr(p.j, "semilla", 0)))
            lugar = next((x.get("lugar") for x in p.sis.sedes.lista() if x.get("lugar")), None) or (rng.choice(list(p.mundo.lugares)) if p.mundo.lugares else "")
            pers = {"id": pid, "nombre": f["n"], "edad": rng.randint(21, 40), "genero": "m" if f.get("g") == "m" else "h",
                    "oficio": tr("de tu banda"), "caracter": rng.choice(caracteres), "lugar": lugar, "desc": tr("de tu banda"),
                    "gustos": rng.sample(acts, min(2, len(acts))), "ritmo": rng.choice(laboratorio.RITMOS), "banda": f["id"]}
            pers.update(noches.gustos_contacto(p))
            r.update(contacto=pers, afinidad=AJ.entero("afinidad_inicial"))
        self.j.banda_viva.romance[str(f["id"])] = {"desde": p.dia, "estado": r.get("estado", "conocida")}
        return r

    def opciones_ficha(self, f, hablar):
        if not self.activo():
            return []
        if f.get("pareja_pid"):                                  # tu pareja, que entró en tu banda (pareja_banda.py)
            return [Opcion(tr("{n} es tu pareja: lo vuestro, en tu Vida social").format(n=f["n"]), lambda: hablar(tr("{n} es tu pareja: lo vuestro lo vivís desde tu Vida social.").format(n=f["n"])),
                           ayuda=tr("Entró en tu banda siendo tu pareja. Citas, gestos y todo lo vuestro, desde su ficha de Vida social."))]
        if self.es_tuyo(f):
            return [Opcion(tr("Lo vuestro, en tu Vida social"), lambda: hablar(tr("{n} está en tu Vida social: desde allí quedáis, os veis y pasáis la noche.").format(n=f["n"])),
                           ayuda=tr("Citas, gestos, noches y pedirle que sea tu pareja, como con cualquiera de tu Vida social."))]
        return [Opcion(tr("Coquetear con {n}").format(n=f["n"]), lambda: hablar(self.coquetear(f)),
                       ayuda=tr("Si le gustas, empieza algo entre vosotros y pasa a tu Vida social. Los demás de la banda lo notarán, y si tienes pareja, puede enterarse."))]

    def le_gustas(self, f):
        """Fijo para cada persona: a unos les gustas y a otros no."""
        return random.Random("gusta:{i}:{n}".format(i=f.get("id"), n=f.get("n"))).random() * 100 < AJ("coqueteo_pct")

    def coquetear(self, f):
        p = self.p
        p.sis.banda_viva.charlar(f)
        if not self.le_gustas(f) or int(f.get("lealtad", 50)) < 40:
            return AJ.frase("frases_coqueteo_no", n=f["n"])
        self.contacto(f)
        p.son("afinidad_sube", cat="interfaz")
        try:
            p.celos(self.pid(f), "gesto", f["n"])                # si tienes pareja, coquetear también cuenta (pareja_se_entera.py)
        except (AttributeError, TypeError):
            pass
        return AJ.frase("frases_coqueteo_si", n=f["n"])

    def opciones_aviso(self, x):
        return [(tr("Decirle que tú también"), "si"), (tr("Decirle que mejor no"), "no")]

    def resolver(self, x, como):
        p = self.p
        f = p.sis.banda_viva.ficha(x["id"])
        if f is None:
            return ""
        if como == "si":
            self.contacto(f)
            return AJ.frase("frases_acepta", n=f["n"])
        f["lealtad"] = max(0, int(f.get("lealtad", 50)) - 5)
        self.j.banda_viva.romance.pop("no_" + str(f["id"]), None)
        self.j.banda_viva.romance["no_" + str(f["id"])] = {"dia": p.dia}
        return AJ.frase("frases_rechaza", n=f["n"])

    # ------------------------------------------------------------------ lo que pasa en la banda
    def al_ascender(self, f):
        """Desde banda_propia.bp_ascender: si asciendes a quien está contigo, los demás se quejan."""
        if not self.activo() or not self.es_tuyo(f):
            return ""
        for o in self.p.banda_fichas():
            if o is not f:
                o["lealtad"] = max(0, int(o.get("lealtad", 50)) - AJ.entero("favoritismo_lealtad"))
        jefa = self.p.j.genero == "m"
        lista = [x for x in AJ.lista("frases_favoritismo") if ("jefa" in x) == jefa] or AJ.lista("frases_favoritismo")
        return random.choice(lista).format(n=f["n"]) if lista else ""

    def _al_dia(self, dia, azar=_AZAR):
        p, st = self.p, self.j.banda_viva
        if not contenido.permite(p, "banda_romance") or not hasattr(p, "banda_fichas"):
            return
        avisos = []
        vivos = {str(f.get("id")): f for f in p.banda_fichas()}
        for k in [k for k in st.romance if not k.startswith("no_")]:
            r = p.j.relaciones.get(PREFIJO + k)
            f = vivos.get(k)
            if f is None:                                        # ha caído o se ha ido
                st.romance.pop(k, None)
                if r is not None:
                    p.j.relaciones.pop(PREFIJO + k, None)        # ya no está: sale de tu Vida social
                    if p.j.pareja == PREFIJO + k:
                        p.j.pareja = None
                    if p.j.convive == PREFIJO + k:
                        p.j.convive = None
                avisos.append(AJ.frase("frases_pierdes", n=(r or {}).get("contacto", {}).get("nombre", "")))
                continue
            antes = st.romance[k].get("estado")
            ahora = (r or {}).get("estado", "conocida")
            st.romance[k]["estado"] = ahora
            if ahora == "ex" and antes != "ex":
                f["lealtad"] = max(0, int(f.get("lealtad", 50)) - AJ.entero("ruptura_lealtad"))
                if f["lealtad"] < AJ("se_va_lealtad"):
                    p.banda_echar(f["id"], callar=True)
                    st.romance.pop(k, None)
                    avisos.append(AJ.frase("frases_ruptura_se_va", n=f["n"]))
                else:
                    avisos.append(AJ.frase("frases_ruptura", n=f["n"]))
                continue
            if f.get("detenido") and not st.romance[k].get("aviso_det"):
                st.romance[k]["aviso_det"] = True
                avisos.append(AJ.frase("frases_detenido", n=f["n"]))
            elif not f.get("detenido"):
                st.romance[k].pop("aviso_det", None)
            if ahora != "ex" and azar.random() * 100 < AJ("lealtad_dia_pct"):
                f["lealtad"] = min(100, int(f.get("lealtad", 50)) + 1)
            otros = [o for o in vivos.values() if o is not f and not self.es_tuyo(o)]
            if ahora != "ex" and otros and azar.random() * 100 < AJ("celos_pct"):
                o = azar.choice(otros)
                o["lealtad"] = max(0, int(o.get("lealtad", 50)) - 2)
                avisos.append(AJ.frase("frases_celos", n=o["n"], m=f["n"]))
        if self.activo():
            self._empieza(vivos, azar)
        if avisos:
            try:
                p.sis.avisos.agrupar(lambda: [p.decir(t) for t in avisos])
            except (AttributeError, TypeError):
                for t in avisos:
                    p.decir(t)

    def _empieza(self, vivos, azar):
        """Alguna vez, alguien de tu banda que te quiere mucho se lanza."""
        p, st = self.p, self.j.banda_viva
        if azar.random() * 100 >= AJ("empieza_pct") or any(x["tipo"] == "romance" for x in st.avisos):
            return
        cand = [f for f in vivos.values() if int(f.get("lealtad", 50)) >= AJ("empieza_lealtad") and not self.es_tuyo(f) and self.le_gustas(f)
                and "no_" + str(f["id"]) not in st.romance and p.sis.banda_viva.pareja_de(f) is None]
        if cand:
            f = azar.choice(cand)
            p.sis.banda_viva._nuevo_aviso("romance", f, texto=AJ.frase("frases_empieza", n=f["n"]))


def opciones(si_no):
    return [si_no("banda_romance", tr("Romance en tu banda"),
                  tr("Solo con el contenido para adultos y la vida sentimental. Con sí, que es lo de serie, con alguien de tu banda puede empezar algo: lo empiezas "
                     "tú coqueteando desde su ficha, o alguna vez se lanza él o ella. Pasa a tu Vida social y desde allí os veis como con cualquiera; si tienes "
                     "pareja, puede enterarse. En la banda lo notan: celos, quejas si le asciendes y un drama si rompéis. Con no, nada de esto."))]
