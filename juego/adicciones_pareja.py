"""Las adicciones de algunas personas de tu vida social (propuesta en el foro).

Algunas personas cargan con una adicción: al alcohol, al juego o, con el contenido para adultos, a las drogas. Al
principio no lo sabes. Si os tratáis (hay algo de relación), van llegando señales, una de vez en cuando: le notas la voz
rara, te pide dinero, no se acuerda de lo de anoche. Con unas cuantas, en su ficha de Vida social puedes hablarle de lo
que has notado; si te tiene confianza, te lo cuenta, y si no, lo niega.

Sabiéndolo, eliges qué papel tienes en su historia:
- ayudarle: acompañarle y apoyarle (una vez al día), y proponerle ayuda profesional (un grupo, una asociación, un
  centro), que acepta según la confianza y lo que le hayas apoyado. Si lo lleva adelante, con tu apoyo y sin recaer, sale
  de ello: una historia de redención que os une mucho;
- o fomentarlo: invitarle, darle dinero o pasarle lo suyo. Al momento te lo agradece, pero su salud cae, tus vecinos lo
  ven y, si acaba en el hospital y sabe que eras tú quien le empujaba, se aleja, y si es tu pareja, te deja.

Si no haces nada, la adicción sigue su curso: crisis de vez en cuando que enfrían lo vuestro y una salud que se resiente.
Nada de esto se cuenta como algo bonito: cada frase está en los datos para que se pueda cambiar.

Qué persona tiene una adicción va en su ficha («adiccion», en adultos.json y en los perfiles de Brava Cita); a quien te
dio su número en la calle le puede tocar una, siempre la misma. Los tipos, sus señales y sus frases, y los números, en
data/datos/relaciones.json (secciones adicciones y ajuste_adicciones), editables en el editor de mods. Opción
«Adicciones en tu vida social» (sí, sin drogas o no). Subsistema p.sis.adicciones; lo suyo, en j.adicciones. Solo sin
conexión y con la vida sentimental.
"""
import random
import zlib

from . import relaciones_comun as RC
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("ajuste_adicciones", {
    "senal_pct": 35, "senal_afinidad": 15, "senales_saber": 3, "confesar_afinidad": 25, "nivel_inicial": 45, "nivel_sube_dia": 2,
    "salud_baja_nivel": 60, "salud_baja_dia": 2, "salud_recupera_dia": 2, "crisis_nivel": 75, "crisis_pct": 25, "crisis_afinidad": 5,
    "hospital_salud": 15, "hospital_vuelve": 40, "apoyo_nivel": 6, "apoyo_ayuda": 12, "apoyo_afinidad": 3,
    "terapia_afinidad": 40, "terapia_si_base": 30, "terapia_si_afinidad": 50, "terapia_dias": 14, "terapia_nivel_dia": 5,
    "terapia_ayuda": 40, "terapia_rechazo_afinidad": 3, "recaida_pct": 12, "recaida_nivel": 20,
    "redencion_ayuda": 100, "redencion_nivel": 20, "redencion_afinidad": 15, "redencion_animo": 10,
    "fomento_nivel": 15, "fomento_salud": 6, "fomento_afinidad": 2, "fomento_ciudadania": 2, "culpa_fomentos": 3, "culpa_afinidad": 30,
    "deja_afinidad": 30, "contactos_pct": 10,
}, {
    "frases_niega": [tr("{n} se ríe sin ganas: «¿Yo? Qué cosas tienes. Estoy bien, de verdad.» Y cambia de tema.")],
    "frases_apoyo": [tr("Pasas un buen rato con {n}, sin prisas y sin sermones. Al despedirte te dice: «Gracias por no mirarme raro.»")],
    "frases_apoyo_telefono": [tr("Llamas a {n} solo para preguntar cómo está. Se le nota en la voz que lo agradece.")],
    "frases_terapia_si": [tr("{n} se queda mirando el folleto un buen rato. «Vale. Pero vienes conmigo el primer día.» Empieza {terapia}.")],
    "frases_terapia_no": [tr("«No estoy tan mal como para eso», te dice {n}, y se le cierra la cara. Quizá más adelante, con más confianza.")],
    "frases_terapia_fin": [tr("{n} termina {terapia}. Te enseña el papel que le dieron el último día como quien enseña una medalla.")],
    "frases_recaida": [tr("{n} te llama, con vergüenza: ha recaído. «Lo siento. No quería contártelo, pero te lo tenía que contar.»")],
    "frases_redencion": [tr("{n} te coge de las manos: «Hace meses no me veía capaz de esto. Sigo aquí porque tú seguiste aquí.» Lo peor ha pasado.")],
    "frases_crisis_telefono": [tr("Te llega un mensaje de {n} a deshoras, sin sentido. Al día siguiente no se acuerda de habértelo mandado.")],
    "frases_hospital": [tr("Te llaman del hospital: {n} ha ingresado esta noche. Se recuperará, pero el cuerpo le ha dado un aviso serio.")],
    "frases_culpa": [tr("{n} sabe quién le invitaba, quién le pagaba y quién le animaba a seguir. Desde el hospital no te coge el teléfono.")],
    "frases_deja": [tr("{n} te escribe desde el hospital: «No puedo seguir contigo. Contigo no salgo de esto.» Se acabó.")],
    "frases_fomento_redimido": [tr("{n} te mira muy serio: «Ni se te ocurra. Me ha costado demasiado salir.»")],
}, cero=("senal_afinidad", "confesar_afinidad", "nivel_sube_dia", "salud_baja_dia", "salud_recupera_dia", "crisis_pct", "crisis_afinidad",
         "apoyo_afinidad", "terapia_afinidad", "terapia_si_base", "terapia_si_afinidad", "terapia_rechazo_afinidad", "recaida_pct", "recaida_nivel",
         "redencion_afinidad", "redencion_animo", "fomento_afinidad", "fomento_ciudadania", "culpa_afinidad", "deja_afinidad", "contactos_pct",
         "redencion_nivel", "hospital_salud", "terapia_ayuda"))

VALORES = ("si", "sin_sustancias", "no")


def activo(p):
    return p.cfg["adicciones_pareja"] != "no" and not getattr(p, "en_servidor", False) and p.vida_sentimental()


def tipo_de(p, pers):
    """La adicción de esta persona (su ficha de los datos), o None. Las drogas, solo con el contenido para adultos y la
    opción en «sí». A quien no trae nada en sus datos (quien te dio su número en la calle) le puede tocar una, siempre la
    misma."""
    if not activo(p) or not isinstance(pers, dict):
        return None
    tipos = RC.datos(p, "adicciones")
    permitidos = [t for t in tipos if not t.get("sustancias") or (p.modo_adulto() and p.cfg["adicciones_pareja"] == "si")]
    ident = RC.rasgo(p, pers, "adiccion")
    if ident is None and pers.get("id") and not pers.get("perfil") and str(pers["id"]).startswith("contacto"):
        azar = random.Random(zlib.crc32(str(pers["id"]).encode("utf-8")))
        if azar.random() * 100 < AJ("contactos_pct") and permitidos:
            return azar.choice(permitidos)
        return None
    return next((t for t in permitidos if t["id"] == ident), None)


def _salud_txt(s):
    return (tr("muy mala") if s < 25 else tr("tocada") if s < 50 else tr("regular") if s < 75 else tr("buena"))


def _nivel_txt(n):
    return (tr("lo tiene bastante controlado") if n < 25 else tr("le cuesta, pero aguanta") if n < 50 else tr("está enganchad{o}") if n < 75
            else tr("está tocando fondo"))


@registrar
class Adicciones(Subsistema):
    nombre = "adicciones"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)
        self.azar = random.Random()

    @property
    def st(self):
        return self.j.adicciones

    def caso(self, pid, t):
        c = self.st.casos.get(pid)
        if not isinstance(c, dict) or c.get("tipo") != t["id"]:
            c = {"tipo": t["id"], "nivel": AJ("nivel_inicial"), "salud": 100.0, "senales": 0, "sabida": False, "ayuda": 0.0,
                 "terapia": 0, "en_terapia": False, "redimida": False, "fomentos": 0, "recaidas": 0}
            self.st.casos[pid] = c
        return c

    # ------------------------------------------------------------------ cada día
    def _al_dia(self, dia):
        p = self.p
        if not activo(p):
            return
        for pid, r in list(p.j.relaciones.items()):
            if not isinstance(r, dict) or r.get("estado") == "ex" or int(r.get("afinidad", 0)) < AJ("senal_afinidad"):
                continue
            pers = p.persona_social(pid)
            t = tipo_de(p, pers)
            if t is None:
                continue
            self._dia_de(pid, pers, t, self.caso(pid, t))

    def _dia_de(self, pid, pers, t, c):
        p, azar = self.p, self.azar
        if c["redimida"]:
            c["salud"] = min(100.0, c["salud"] + AJ("salud_recupera_dia"))
            return
        if c["en_terapia"]:
            c["nivel"] = max(0.0, c["nivel"] - AJ("terapia_nivel_dia"))
            if azar.random() * 100 < AJ("recaida_pct") * (1.0 - min(100.0, c["ayuda"]) / 200.0):
                c["nivel"] = min(100.0, c["nivel"] + AJ("recaida_nivel"))
                c["en_terapia"] = False
                c["recaidas"] += 1
                p.son("animo_baja", cat="interfaz")
                p.decir(RC.frase(AJ.lista("frases_recaida"), pers))
            elif int(c["terapia"]) <= p.dia:
                c["en_terapia"] = False
                c["ayuda"] += AJ("terapia_ayuda")
                p.son("logro", cat="interfaz")
                p.decir(RC.frase(AJ.lista("frases_terapia_fin"), pers, terapia=t.get("terapia_nombre", "")))
        else:
            c["nivel"] = min(100.0, c["nivel"] + AJ("nivel_sube_dia"))
        if c["nivel"] >= AJ("salud_baja_nivel"):
            c["salud"] = max(0.0, c["salud"] - AJ("salud_baja_dia"))
        else:
            c["salud"] = min(100.0, c["salud"] + AJ("salud_recupera_dia"))
        if not c["sabida"] and azar.random() * 100 < AJ("senal_pct"):
            c["senales"] += 1
            p.son("pensamiento_madura", cat="interfaz")
            p.decir(RC.frase(t.get("senales"), pers))
        elif c["nivel"] >= AJ("crisis_nivel") and azar.random() * 100 < AJ("crisis_pct"):
            p.son("movil_vibra", cat="interfaz")
            p.decir(RC.frase(t.get("crisis") if c["sabida"] else AJ.lista("frases_crisis_telefono"), pers))
            p.sumar_afinidad(pid, -AJ.entero("crisis_afinidad"))
        if c["salud"] <= AJ("hospital_salud"):
            self._hospital(pid, pers, c)
            return
        self._quizas_redencion(pid, pers, c)

    def _hospital(self, pid, pers, c):
        p = self.p
        c["salud"] = AJ("hospital_vuelve")
        c["sabida"] = True
        p.son("hospital_despertar", cat="interfaz")
        p.decir(RC.frase(AJ.lista("frases_hospital"), pers))
        if c["fomentos"] >= AJ("culpa_fomentos"):
            c["fomentos"] = 0
            p.decir(RC.frase(AJ.lista("frases_culpa"), pers))
            r = p.sumar_afinidad(pid, -AJ.entero("culpa_afinidad"))
            if p.j.pareja == pid and r["afinidad"] < AJ("deja_afinidad"):
                RC.te_deja(p, pid, RC.frase(AJ.lista("frases_deja"), pers))

    def _quizas_redencion(self, pid, pers, c):
        p = self.p
        if c["redimida"] or not c["sabida"] or c["en_terapia"] or c["ayuda"] < AJ("redencion_ayuda") or c["nivel"] > AJ("redencion_nivel"):
            return
        c["redimida"] = True
        p.j.stats["redenciones"] = p.j.stats.get("redenciones", 0) + 1
        p.son("logro", cat="interfaz")
        p.decir(RC.frase(AJ.lista("frases_redencion"), pers))
        p.sumar_afinidad(pid, AJ.entero("redencion_afinidad"))
        p.cambiar_animo(AJ("redencion_animo"))

    # ------------------------------------------------------------------ lo que haces tú
    def hablar(self, pid, pers, t):
        p = self.p
        c = self.caso(pid, t)
        r = p.relacion(pid)
        if p._hecho_hoy(r, "adic_hablar"):
            return tr("Hoy ya le has sacado el tema. Mejor dejarlo para otro día.")
        if c["senales"] >= AJ("senales_saber") and r["afinidad"] >= AJ("confesar_afinidad"):
            c["sabida"] = True
            p.son("dialogo", cat="interfaz")
            p.sumar_afinidad(pid, 2)
            return RC.frase(t.get("confiesa"), pers)
        p.sumar_afinidad(pid, -1)
        return RC.frase(AJ.lista("frases_niega"), pers)

    def apoyar(self, pid, pers, t, en_persona):
        p = self.p
        c = self.caso(pid, t)
        if p._hecho_hoy(p.relacion(pid), "adic_apoyo"):
            return tr("Hoy ya habéis estado a solas con eso. Mañana, otra vez.")
        k = 1.0 if en_persona else 0.5
        c["nivel"] = max(0.0, c["nivel"] - AJ("apoyo_nivel") * k)
        c["ayuda"] += AJ("apoyo_ayuda") * k
        p.sumar_afinidad(pid, max(1, int(round(AJ("apoyo_afinidad") * k))))
        p.son("calma_respiro", cat="interfaz")
        texto = RC.frase(AJ.lista("frases_apoyo" if en_persona else "frases_apoyo_telefono"), pers)
        self._quizas_redencion(pid, pers, c)
        return texto

    def terapia(self, pid, pers, t):
        p = self.p
        c = self.caso(pid, t)
        r = p.relacion(pid)
        if p._hecho_hoy(r, "adic_terapia"):
            return None, tr("Hoy ya se lo has propuesto. Dale tiempo.")
        prob = AJ("terapia_si_base") + AJ("terapia_si_afinidad") * r["afinidad"] / 100.0 + min(100.0, c["ayuda"]) / 4.0
        if r["afinidad"] < AJ("terapia_afinidad") or self.azar.random() * 100 >= prob:
            p.sumar_afinidad(pid, -AJ.entero("terapia_rechazo_afinidad"))
            return False, RC.frase(AJ.lista("frases_terapia_no"), pers)
        precio = int(t.get("terapia_precio", 0) or 0)
        if precio and not p.pagar_sin_fiar(precio):
            r["hoy"].pop("adic_terapia", None)
            return None, ""
        c["en_terapia"] = True
        c["terapia"] = p.dia + AJ.entero("terapia_dias")
        p.sumar_afinidad(pid, 2)
        p.son("estres_alivio", cat="interfaz")
        return True, RC.frase(AJ.lista("frases_terapia_si"), pers, terapia=t.get("terapia_nombre", ""))

    def fomentar(self, pid, pers, t):
        p = self.p
        c = self.caso(pid, t)
        if c["redimida"]:
            return RC.frase(AJ.lista("frases_fomento_redimido"), pers)
        precio = int(t.get("fomentar_precio", 0) or 0)
        if precio and not p.pagar_sin_fiar(precio):
            return ""
        c["nivel"] = min(100.0, c["nivel"] + AJ("fomento_nivel"))
        c["salud"] = max(0.0, c["salud"] - AJ("fomento_salud"))
        c["ayuda"] = max(0.0, c["ayuda"] - AJ("apoyo_ayuda") * 2)
        c["en_terapia"] = False
        c["fomentos"] += 1
        p.son(t.get("sonido") or "dinero", cat="interfaz")
        p.sumar_afinidad(pid, AJ.entero("fomento_afinidad"))
        p.cambiar_ciudadania(-AJ("fomento_ciudadania"))
        texto = RC.frase(t.get("fomentar_frases"), pers)
        if c["salud"] <= AJ("hospital_salud"):
            p.decir(texto)
            self._hospital(pid, pers, c)
            return ""
        return texto

    # ------------------------------------------------------------------ en su ficha
    def opciones_ficha(self, pid, pers, cara, refrescar):
        p = self.p
        t = tipo_de(p, pers)
        if t is None or pid not in p.j.relaciones:
            return []
        c = self.st.casos.get(pid)
        if not isinstance(c, dict) or c.get("tipo") != t["id"]:
            return []
        app = p.app

        def decir(texto):
            if texto:
                app.decir(texto, True)
            refrescar()

        if c["redimida"]:
            return [Opcion(RC.frase([tr("{n} dejó atrás {tipo}. Lo vuestro salió más fuerte")], pers, tipo=t.get("nombre", "")),
                           ayuda=tr("Le acompañaste mientras salía. Si alguna vez le ofreces volver a lo de antes, se negará."))]
        if not c["sabida"]:
            if not c["senales"]:
                return []
            return [Opcion(tr("Hablarle de lo que has notado"), lambda: decir(self.hablar(pid, pers, t)),
                           ayuda=tr("Le cuentas, con tacto, las cosas raras que le has notado. Si ya has visto bastantes señales y te tiene confianza, "
                                    "te cuenta lo que le pasa; si no, lo niega y se molesta un poco. Una vez al día."))]
        ops = [Opcion(lambda: RC.frase([tr("Lo que sabes: {n} tiene problemas con {tipo}, y ahora {nivel}. Su salud es {salud}")], pers, tipo=t.get("nombre", ""),
                                       nivel=RC.frase([_nivel_txt(c["nivel"])], pers), salud=_salud_txt(c["salud"]))
                      + (tr(". Está en tratamiento hasta el día {d}").format(d=c["terapia"]) if c["en_terapia"] else ""),
                      ayuda=tr("Cómo va su adicción y su salud. Apoyarle y la ayuda profesional le sacan de ahí; fomentarlo le hunde. Si no haces nada, sigue su curso."))]
        ops.append(Opcion(tr("Acompañarle y apoyarle") if cara else tr("Llamarle para apoyarle"), lambda: decir(self.apoyar(pid, pers, t, cara)),
                          ayuda=tr("Un rato juntos, sin sermones: le cuesta menos aguantar y os une. En persona ayuda el doble que por teléfono. Una vez al día.")))
        if not c["en_terapia"]:
            precio = int(t.get("terapia_precio", 0) or 0)
            ops.append(Opcion(RC.frase([tr("Proponerle {terapia}: {precio}, lo pagas tú")], pers, terapia=t.get("terapia_nombre", ""), precio=euros(precio)),
                              lambda: decir(self.terapia(pid, pers, t)[1]),
                              ayuda=tr("Ayuda profesional. Acepta según la confianza que te tiene y lo que le hayas apoyado; si dice que no, se molesta un poco. "
                                       "Mientras dura, mejora cada día, aunque puede recaer; apoyarle hace menos probable la recaída. Pagas al aceptar.")))
        ops.append(Opcion(RC.frase([tr("{accion}: {precio}")], pers, accion=t.get("fomentar_nombre", ""), precio=euros(int(t.get("fomentar_precio", 0) or 0))),
                          lambda: decir(self.fomentar(pid, pers, t)),
                          ayuda=tr("Le das lo que le hunde. Al momento te lo agradece, pero su salud cae, tus vecinos lo ven y, si acaba en el hospital "
                                   "y sabe que eras tú quien le empujaba, se aleja de ti; si es tu pareja, te deja.")))
        return ops


def opciones(lista_p, depende):
    """La opción, en Vida, reputación y consecuencias (menus_opciones.py)."""
    return [lista_p("adicciones_pareja", tr("Adicciones en tu vida social"),
                    {"si": tr("sí"), "sin_sustancias": tr("sí, pero sin drogas"), "no": tr("no")},
                    tr("Con sí, que es lo de serie, algunas personas de tu vida social cargan con una adicción: al alcohol, al juego o, con el contenido "
                       "para adultos, a las drogas. Al principio no lo sabes: van llegando señales y, con unas cuantas, en su ficha puedes hablarle de lo "
                       "que has notado. Luego eliges: acompañarle y apoyarle, y proponerle ayuda profesional, en una historia en la que puede salir de "
                       "ello; o fomentarlo, con consecuencias para vuestra relación, su salud y lo que piensan de ti tus vecinos. Con sí, pero sin "
                       "drogas, solo el alcohol y el juego. Con no, nadie tiene una adicción. Qué persona la tiene se cambia en el editor de mods."),
                    depende=depende)]
