"""El botiquín de casa y lo que trae tomar medicinas: la receta, la caducidad, una dosis al día, los efectos secundarios y
las mezclas que no se deben hacer. Va encima de las enfermedades comunes (salud.py), no las repite.

- En la farmacia, además de comprar el remedio y tomarlo allí mismo (salud.remedio), se puede comprar para el botiquín:
  lo que no pide receta, unas pocas cajas de cada cosa; lo que la pide, solo con la receta del médico de cabecera, que se
  gasta al comprarlo. Cada caja caduca: lo caducado se aparta del botiquín cada día, y se avisa.
- Desde el inventario del móvil se toma lo del botiquín, pero solo si tienes la enfermedad que trata: las medicinas no se
  toman por si acaso. Una dosis al día de cada cosa: tomar más no cura antes.
- Algunos remedios dan sueño ese día (vas algo más despacio). Y hay mezclas que no conviene hacer el mismo día, como dos
  medicinas con el mismo componente: el juego avisa y sienta mal. Son reglas del juego, no consejos médicos: en la vida
  real, manda el prospecto y lo que diga quien te atiende.

Los números, las frases y qué da sueño o no se mezcla están en evolucion.json (ajuste «farmacia_clinica»), con el editor.
Opción «El botiquín y las medicinas» (Vida, reputación y consecuencias; la da salud.opciones, junto a las enfermedades
comunes), con ellas encendidas. Solo sin conexión, como ellas. Subsistema p.sis.farmacia_clinica; el estado en j.farmacia_clinica (estado_farmacia_clinica.py).
"""
from . import salud as S
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("farmacia_clinica", {
    "caduca_dias": 56, "max_cajas": 3, "sueno_velocidad": 0.92, "mezcla_salud": 5, "mezcla_animo": 3,
}, {
    "con_sueno": ["resfriado", "alergia"],                  # las enfermedades cuyo remedio da sueño ese día
    "no_mezclar": ["resfriado+resaca"],                      # parejas de enfermedades cuyos remedios no se toman el mismo día
    "frases_compra": [tr("Compras {remedio} para el botiquín por {euros}. Caduca dentro de {dias} días.")],
    "frases_caducado": [tr("Se te ha caducado {remedio} del botiquín: lo llevas al punto de recogida de la farmacia.")],
    "frases_no_hace_falta": [tr("Ahora no tienes nada que se cure con {remedio}. Las medicinas se toman cuando hacen falta, no por si acaso.")],
    "frases_ya_hoy": [tr("Hoy ya has tomado {remedio}. Tomar más no te va a curar antes.")],
    "frases_sueno": [tr("Te da un poco de sueño: hoy vas algo más despacio. Mejor no ponerse al volante.")],
    "frases_mezcla": [tr("Te sienta mal: {remedio} lleva lo mismo que lo que ya te has tomado hoy. No se deben juntar; mira siempre el prospecto.")],
}, cero=("mezcla_salud", "mezcla_animo"))


@registrar
class FarmaciaClinica(Subsistema):
    nombre = "farmacia_clinica"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    def si(self):
        return bool(self.p.cfg["farmacia_clinica"]) and self.p.sis.salud.activo()

    def st(self):
        return self.j.farmacia_clinica

    def cajas(self, ident):
        return len((self.st().botiquin or {}).get(ident) or [])

    # ------------------------------------------------------------------ comprar para el botiquín
    def comprar(self, e):
        p, salud = self.p, self.p.sis.salud
        if self.cajas(e["id"]) >= AJ.entero("max_cajas"):
            return tr("Ya tienes {n} cajas de eso en el botiquín: no hace falta más.").format(n=self.cajas(e["id"]))
        if e.get("receta") and salud.st().receta != e["id"]:
            p.app.son("error")
            return tr("Para {remedio} hace falta receta. La da el médico de cabecera.").format(remedio=e["remedio"])
        precio = int(e.get("precio", 0))
        if not p.pagar(precio):
            return ""
        if e.get("receta"):
            salud.st().receta = ""                               # la receta se queda en la farmacia
        st = self.st()
        st.botiquin = dict(st.botiquin or {}, **{e["id"]: sorted(list((st.botiquin or {}).get(e["id"]) or []) + [int(p.dia) + AJ.entero("caduca_dias")])})
        p.son("caja", cat="interfaz")
        return AJ.frase("frases_compra", remedio=e["remedio"], euros=euros(precio), dias=AJ.entero("caduca_dias"))

    # ------------------------------------------------------------------ tomar
    def al_tomar(self, e):
        """Lo que pasa al tomar el remedio de una enfermedad, sea del botiquín o en la farmacia (salud.remedio): el sueño y las
        mezclas. Devuelve lo que hay que decir de más (vacío si nada)."""
        if not self.si():
            return ""
        p, st = self.p, self.st()
        hoy = {k for k, d in (st.tomas or {}).items() if int(d) == int(p.dia) and k != e["id"]}
        st.tomas = dict({k: d for k, d in (st.tomas or {}).items() if int(d) == int(p.dia)}, **{e["id"]: int(p.dia)})
        partes = []
        for par in AJ.lista("no_mezclar"):
            a, _, b = str(par).partition("+")
            if (e["id"] == a and b in hoy) or (e["id"] == b and a in hoy):
                p.j.salud = max(1.0, float(p.j.salud) - AJ("mezcla_salud"))
                p.cambiar_animo(-AJ("mezcla_animo"))
                p.son("dolor", cat="interfaz", vol=0.6)
                partes.append(AJ.frase("frases_mezcla", remedio=e["remedio"]))
                break
        if e["id"] in AJ.lista("con_sueno"):
            st.sueno = int(p.dia)
            partes.append(AJ.frase("frases_sueno"))
        return " ".join(partes)

    def tomar(self, e):
        p, salud = self.p, self.p.sis.salud
        if not self.cajas(e["id"]):
            return tr("No tienes {remedio} en el botiquín.").format(remedio=e["remedio"])
        if salud.actual() is None or salud.actual()["id"] != e["id"]:
            return AJ.frase("frases_no_hace_falta", remedio=e["remedio"])
        if int((self.st().tomas or {}).get(e["id"], -1)) == int(p.dia):
            return AJ.frase("frases_ya_hoy", remedio=e["remedio"])
        st = self.st()
        st.botiquin = dict(st.botiquin, **{e["id"]: sorted(st.botiquin[e["id"]])[1:]})       # la que antes caduca
        st.botiquin = {k: v for k, v in st.botiquin.items() if v}
        salud.st().enferma["hasta"] = min(int(salud.st().enferma["hasta"]), int(p.dia) + 1)      # se te pasa mañana, como en la farmacia
        p.son("tomar_pastillas", cat="interfaz")
        return " ".join(x for x in (S.AJ.frase("frases_remedio", remedio=e["remedio"]), self.al_tomar(e)) if x)

    def factor_velocidad(self):
        """Lo que te frena hoy el sueño de un remedio (salud.factor_velocidad)."""
        return AJ("sueno_velocidad") if self.si() and int(self.st().sueno or -1) == int(self.p.dia) else 1.0

    # ------------------------------------------------------------------ cada día
    def _al_dia(self, dia=None):
        st = self.st()
        if not st.botiquin:
            return
        caducado = []
        nuevo = {}
        for ident, lista in st.botiquin.items():
            quedan = [int(d) for d in lista if int(d) > int(self.p.dia)]
            if len(quedan) < len(lista):
                caducado.append(ident)
            if quedan:
                nuevo[ident] = quedan
        st.botiquin = nuevo
        for ident in caducado:
            e = S.enfermedad(ident)
            if e is not None and self.si():
                self.p.decir(AJ.frase("frases_caducado", remedio=e["remedio"]))

    # ------------------------------------------------------------------ dónde sale
    def opciones_farmacia(self):
        """En la farmacia: comprar para el botiquín."""
        if not self.si():
            return []
        out = []
        for e in S.enfermedades():
            if not e.get("remedio"):
                continue
            texto = (tr("Para tu botiquín, {remedio}, con receta: {euros}") if e.get("receta") else tr("Para tu botiquín, {remedio}: {euros}")).format(
                remedio=e["remedio"], euros=euros(int(e.get("precio", 0))))
            out.append(Opcion(texto, lambda e=e: self.p.app.decir(self.comprar(e) or "", True), callado=True,
                              ayuda=tr("Para {enfermedad}. Se guarda en casa y se toma desde el inventario del móvil cuando haga falta. Caduca a los {dias} días; "
                                       "como mucho, {n} cajas.").format(enfermedad=e["nombre"], dias=AJ.entero("caduca_dias"), n=AJ.entero("max_cajas"))))
        return out

    def opciones_inventario(self, Opcion_, refrescar):
        """En el inventario del móvil: lo que tienes en el botiquín, para tomarlo."""
        if not self.si():
            return []
        out = []
        for e in S.enfermedades():
            n = self.cajas(e["id"])
            if not n:
                continue

            def tomar(e=e):
                self.p.app.decir(self.tomar(e), True)
                refrescar()
            caduca = min(self.st().botiquin[e["id"]]) - int(self.p.dia)
            texto = (tr("Del botiquín: {remedio}, una caja, caduca en {dias} días") if n == 1
                     else tr("Del botiquín: {remedio}, {n} cajas, la primera caduca en {dias} días")).format(remedio=e["remedio"], n=n, dias=caduca)
            out.append(Opcion_(texto, tomar,
                               callado=True, ayuda=tr("Intro lo toma, si tienes {enfermedad}. Una dosis al día.").format(enfermedad=e["nombre"])))
        return out

