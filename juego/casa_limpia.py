"""Limpiar la casa (opción «limpiar_casa», apagada de serie; solo sin conexión).

Tus casas se ensucian con los días: barrer, fregar, el polvo, la cocina, el baño y la basura. En la casa en la que has
estado se ensucia todo; en la que tienes cerrada, solo se posa el polvo. Se limpia desde el menú de la casa, tarea a
tarea o todo seguido, y cada una lleva sus minutos; o se paga a una empresa de limpieza. Una casa hecha un desastre
quita un poco de ánimo al entrar, una vez al día, y con «realista» se nota también con quien vive contigo; tenerla en
orden sube un poco el ánimo, una vez al día.

Las tareas (tiendas_casa.json, tareas_casa), los números y las frases (casa_limpia), en los datos y en el editor. Lo que
se guarda, en j.tiendas_casa (estado_tiendas_casa.py).
"""
from .i18n import tr
from .ajustes import Ajustes, quien_es
from .formato import euros
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("casa_limpia", {
    "suave": 0.5, "realista": 1.0, "se_nota": 25, "sucia": 60, "limpio_hasta": 10, "animo_sucia": 1, "animo_limpia": 2,
    "pareja_sucia": 1, "pareja_limpia": 1, "servicio_minimo": 25, "servicio_por_punto": 0.15, "servicio_horas": 2,
}, {
    "frases_sucia": [tr("La casa está hecha un desastre. Da pereza hasta entrar."), tr("Huele a cerrado y hay cosas por el suelo: la casa pide una limpieza.")],
    "frases_ordenada": [tr("La casa reluce. Da gusto estar aquí.")],
    "frases_servicio": [tr("Vienen dos personas con sus cubos y sus trapos, y en un rato la casa parece otra. Pagas {euros}.")],
    "frases_pareja": [tr("{n} se queja de cómo está la casa: «Esto no puede seguir así».")],
    "frases_pareja_limpia": [tr("{n} se da cuenta de que has limpiado y te lo agradece.")],
}, cero=("animo_sucia", "animo_limpia", "pareja_sucia", "pareja_limpia", "servicio_minimo", "servicio_por_punto", "servicio_horas"))

TAREAS = [
    {"id": "barrer", "nombre": tr("Barrer el suelo"), "por_dia": 14, "minutos": 20, "sonido": "pie_arrastra", "frase": tr("Barres de una punta a otra, también debajo del sofá.")},
    {"id": "fregar", "nombre": tr("Fregar el suelo"), "por_dia": 9, "minutos": 25, "sonido": "salpicadura", "frase": tr("Friegas el suelo y abres las ventanas para que seque.")},
    {"id": "polvo", "nombre": tr("Quitar el polvo"), "por_dia": 7, "minutos": 15, "sonido": "peine_pelo", "cerrada": True, "frase": tr("Pasas el trapo por los muebles y las estanterías.")},
    {"id": "cocina", "nombre": tr("Limpiar la cocina y los platos"), "por_dia": 18, "minutos": 20, "sonido": "plato_servido", "frase": tr("Friegas los platos y dejas la encimera sin una miga.")},
    {"id": "bano", "nombre": tr("Limpiar el baño"), "por_dia": 11, "minutos": 20, "sonido": "cisterna", "frase": tr("Dejas el baño como para una visita.")},
    {"id": "basura", "nombre": tr("Sacar la basura"), "por_dia": 25, "minutos": 5, "sonido": "basura_bolsa", "frase": tr("Cierras la bolsa y la bajas al contenedor.")},
]
# Sonidos propios que un pack puede traer; mientras no estén, suena el que dicen los datos de la tarea.
SONIDOS_PROPIOS = {"barrer": "barrer_casa", "fregar": "fregar_suelo", "polvo": "quitar_polvo", "cocina": "fregar_platos"}


def _num(d, k, serie=0.0):
    try:
        return max(0.0, float(d.get(k, serie)))
    except (TypeError, ValueError):
        return float(serie)


@registrar
class CasaLimpia(Subsistema):
    nombre = "casa_limpia"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    # ------------------------------------------------------------------ el estado
    def modo(self):
        v = self.p.cfg["limpiar_casa"]
        return v if v in ("suave", "realista") and not self.p.en_servidor else "no"

    def activa(self):
        return self.modo() != "no"

    def tareas(self):
        return [t for t in self.p.datos.get("tareas_casa", []) if isinstance(t, dict) and t.get("id") and t.get("nombre")] or TAREAS

    def _casa(self, cid):
        return self.j.tiendas_casa.casas.setdefault(cid, {})

    def suciedad(self, cid, tarea):
        return min(100.0, _num(self._casa(cid), tarea["id"]))

    def media(self, cid):
        tareas = self.tareas()
        return sum(self.suciedad(cid, t) for t in tareas) / len(tareas)

    def mias(self):
        return [cid for cid in self.j.propiedades if (l := self.p.lug(cid)) is not None and l.tipo == "casa"]

    def estado_txt(self, n):
        return tr("reluciente") if n < AJ("limpio_hasta") else tr("pasable") if n < AJ("se_nota") else tr("algo de suciedad") if n < AJ("sucia") else tr("hecho un desastre")

    # ------------------------------------------------------------------ se ensucia
    def _al_dia(self, dia=0):
        if not self.activa():
            return
        e, f = self.j.tiendas_casa, AJ(self.modo())
        vivida = self.j.convive_casa if self.j.convive else ""
        for cid in self.mias():
            usada = cid == vivida or int(e.casa_usada.get(cid, -99)) >= self.p.dia - 1
            casa = self._casa(cid)
            for t in self.tareas():
                if usada or t.get("cerrada"):
                    casa[t["id"]] = round(min(100.0, self.suciedad(cid, t) + _num(t, "por_dia", 10) * f), 2)
        if self.modo() == "realista" and vivida in self.mias() and self.media(vivida) >= AJ("sucia") and AJ("pareja_sucia"):
            pers = self.p.conviviente()
            if pers is not None:
                self.p.sumar_afinidad(self.j.convive, -AJ.entero("pareja_sucia"))
                self.p.decir(quien_es(AJ.frase("frases_pareja", n=pers["nombre"])))

    def _una_vez(self, clave):
        """¿Es la primera vez hoy? Lo del ánimo y lo de la pareja solo cuentan una vez al día."""
        d = self.j.tiendas_casa.casa_dias
        if d.get(clave) == self.p.dia:
            return False
        d[clave] = self.p.dia
        return True

    def al_llegar(self, l):
        """Al abrir el menú de una casa tuya: queda apuntado que la usas. Devuelve la frase si está hecha un desastre."""
        if not self.activa() or l.id not in self.mias():
            return ""
        self.j.tiendas_casa.casa_usada[l.id] = self.p.dia
        if self.media(l.id) < AJ("sucia"):
            return ""
        if self._una_vez("sucia") and AJ("animo_sucia"):
            self.p.cambiar_animo(-AJ.entero("animo_sucia"))
        return quien_es(AJ.frase("frases_sucia"))

    # ------------------------------------------------------------------ limpiar
    def _suena(self, tarea):
        propio = SONIDOS_PROPIOS.get(tarea["id"])
        nombre = propio if propio in self.p.app.mez.sonidos else tarea.get("sonido")
        if nombre:
            self.p.son(nombre, cat="interfaz", vol=0.6)

    def _en_orden(self, cid):
        """Lo que gana quien deja la casa en orden: ánimo y, si vive con alguien, que se lo agradezcan. Una vez al día."""
        if self.media(cid) >= AJ("limpio_hasta"):
            return []
        partes = []
        if self._una_vez("limpia"):
            partes.append(quien_es(AJ.frase("frases_ordenada")))
            self.p.cambiar_animo(AJ.entero("animo_limpia"))
        pers = self.p.conviviente() if cid == self.j.convive_casa else None
        if pers is not None and AJ("pareja_limpia") and self._una_vez("pareja"):
            self.p.sumar_afinidad(self.j.convive, AJ.entero("pareja_limpia"))
            partes.append(quien_es(AJ.frase("frases_pareja_limpia", n=pers["nombre"])))
        return partes

    def limpiar(self, l, tareas):
        """Haces esas tareas tú: pasan sus minutos. Devuelve la frase."""
        hechas = [t for t in tareas if self.suciedad(l.id, t) >= AJ("limpio_hasta")]
        if not hechas:
            self.p.app.son("menu_borde")
            return tr("Está limpio: no hace falta.")
        self._suena(hechas[0])
        for t in hechas:
            self._casa(l.id)[t["id"]] = 0.0
        minutos = sum(_num(t, "minutos", 15) for t in hechas)
        self.p.pasar_horas(minutos / 60.0)
        partes = [quien_es(str(hechas[0].get("frase") or hechas[0]["nombre"] + "."))] if len(hechas) == 1 else [tr("Limpias la casa entera, sin dejarte nada.")]
        partes.append(tr("{n} minutos. Son las {hora}.").format(n=int(minutos), hora=self.p.hora_txt()))
        return " ".join(partes + self._en_orden(l.id))

    def precio_servicio(self, cid):
        return int(round(AJ("servicio_minimo") + sum(self.suciedad(cid, t) for t in self.tareas()) * AJ("servicio_por_punto")))

    def servicio(self, l):
        """Una empresa de limpieza lo deja todo como nuevo. Devuelve la frase, o "" si no se paga."""
        precio = self.precio_servicio(l.id)
        if not self.p.pagar(precio):
            return ""
        for t in self.tareas():
            self._casa(l.id)[t["id"]] = 0.0
        self._suena(self.tareas()[0])
        if AJ("servicio_horas"):
            self.p.pasar_horas(AJ("servicio_horas"))
        return quien_es(AJ.frase("frases_servicio", euros=euros(precio)))      # sin el ánimo de haberlo hecho tú

    # ------------------------------------------------------------------ el menú
    def opciones_casa(self, l):
        if not self.activa() or l.id not in self.mias():
            return []
        return [Opcion(lambda: tr("Limpiar la casa: {e}").format(e=self.estado_txt(self.media(l.id))), lambda: self.menu(l),
                       ayuda=tr("Barrer, fregar, el polvo, la cocina, el baño y la basura. Se ensucia con los días; cada tarea lleva sus minutos, y también puedes pagar a "
                                "una empresa de limpieza."))]

    def menu(self, l):
        app = self.p.app

        def hacer(tareas):
            def f():
                txt = self.limpiar(l, tareas)
                m.refrescar(False)
                app.decir(txt, True)
            return f

        def servicio():
            txt = self.servicio(l)
            if txt:
                m.refrescar(False)
                app.decir(txt, True)

        def ops():
            tareas = self.tareas()
            faltan = [t for t in tareas if self.suciedad(l.id, t) >= AJ("limpio_hasta")]
            lista = [Opcion(tr("{t}: {e}, {n} por ciento de suciedad. {m} minutos").format(t=t["nombre"], e=self.estado_txt(self.suciedad(l.id, t)), n=int(self.suciedad(l.id, t)),
                                                                                          m=int(_num(t, "minutos", 15))), hacer([t]), callado=True,
                            ayuda=tr("Intro lo hace. Pasan sus minutos.")) for t in tareas]
            if faltan:
                lista.append(Opcion(tr("Limpiarlo todo: {m} minutos").format(m=int(sum(_num(t, "minutos", 15) for t in faltan))), hacer(tareas), callado=True,
                                    ayuda=tr("Haces seguidas las tareas que hacen falta.")))
                lista.append(Opcion(tr("Llamar a una empresa de limpieza: {e}").format(e=euros(self.precio_servicio(l.id))), servicio, callado=True,
                                    ayuda=tr("Lo dejan todo limpio sin que muevas un dedo. Cuanto más haya que limpiar, más cuesta.")))
            return lista
        m = Menu(app, lambda: tr("Limpiar la casa. En general, {e}").format(e=self.estado_txt(self.media(l.id))), ops)
        app.abrir(m)


def opciones(si_no, lista_p, D):
    return [lista_p("limpiar_casa", tr("Limpiar la casa"),
                    {"no": tr("no"), "suave": tr("suave"), "realista": tr("realista")},
                    tr("Con no, que es lo de serie, tus casas están siempre limpias. Con suave o realista se ensucian con los días, y en el menú de la casa sale Limpiar la casa: "
                       "barrer, fregar, el polvo, la cocina, el baño y la basura, cada cosa con sus minutos, o pagar a una empresa. Una casa hecha un desastre quita algo de ánimo "
                       "al entrar, y dejarla en orden lo sube. Con realista se ensucia el doble de deprisa, y quien vive contigo se queja. Solo sin conexión: en un servidor "
                       "en línea las casas no se ensucian."))]
