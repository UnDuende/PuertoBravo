"""El vigía: los eventos públicos del juego, para las reglas de los datos y de los mods (1.8.6, issues 146 y 147).

El bus de eventos (eventos.py) tenía tres eventos por dentro. El vigía mira la partida en cada vuelta del reloj, compara con lo
que había y, si algo ha cambiado, lo avisa con un evento con nombre y sus datos. Así cualquier mecánica, y las reglas de los
datos y de los mods (reglas.py), pueden reaccionar a lo que pasa sin que nadie tenga que llamarlas. No cambia nada del juego:
solo mira y avisa.

Los eventos públicos, con lo que llevan, están en EVENTOS (y en el manual del editor de mods).
"""
from .i18n import tr
from .subsistemas import Subsistema, registrar
from . import ocio

# nombre: (lo que significa, los datos que lleva)
EVENTOS = {
    "dia": (tr("Empieza un día nuevo, a medianoche"), "dia"),
    "hora": (tr("Da una hora en punto"), "hora"),
    "amanece": (tr("Amanece: las siete de la mañana"), ""),
    "anochece": (tr("Anochece: las nueve de la noche"), ""),
    "cambia_estacion": (tr("Empieza una estación"), "estacion"),
    "llueve": (tr("Empieza a llover"), ""),
    "escampa": (tr("Deja de llover"), ""),
    "entra_lugar": (tr("Llegas a un sitio"), "lugar, tipo"),
    "sale_lugar": (tr("Te vas de un sitio"), "lugar, tipo"),
    "cambia_localidad": (tr("Llegas a otra localidad"), "mapa"),
    "sube_vehiculo": (tr("Te subes a un vehículo"), "modelo"),
    "baja_vehiculo": (tr("Te bajas de un vehículo"), "modelo"),
    "sube_busqueda": (tr("Te empieza a buscar la policía, o te busca más"), "estrellas"),
    "pierde_busqueda": (tr("La policía deja de buscarte"), ""),
    "detenido": (tr("Te detienen"), ""),
    "caes": (tr("Caes y despiertas en el hospital"), ""),
    "abates": (tr("Abates a un enemigo"), "total"),
    "mision_empieza": (tr("Empieza una misión"), "mision"),
    "mision_acaba": (tr("Acaba una misión, bien o mal"), "mision"),
    "empieza_fiesta": (tr("Empieza una fiesta del calendario donde estás"), "fiesta"),
    "acaba_fiesta": (tr("Acaba una fiesta"), "fiesta"),
    "salud_baja": (tr("Te quedan menos de treinta puntos de salud"), "salud"),
    "enfermas": (tr("Te pones malo"), "enfermedad"),
    "te_curas": (tr("Se te pasa lo que tenías"), ""),
    "ganas_barrio": (tr("Un barrio pasa a ser tuyo"), "barrio"),
    "pierdes_barrio": (tr("Pierdes un barrio"), "barrio"),
    "compras_propiedad": (tr("Compras una casa o un negocio"), "lugar"),
    "banda_crece": (tr("Entra alguien en tu banda"), "banda"),
    "banda_mengua": (tr("Se va alguien de tu banda, o cae"), "banda"),
    "pareja_nueva": (tr("Empiezas una relación de pareja"), "pareja"),
    "ruptura": (tr("Se acaba tu relación de pareja"), ""),
    "suceso_empieza": (tr("Empieza un suceso que dura varios días"), "suceso"),
    "suceso_fase": (tr("Un suceso que dura varios días entra en una fase"), "suceso, fase"),
    "suceso_acaba": (tr("Acaba un suceso que dura varios días"), "suceso"),
    "accion_lugar": (tr("Haces una de las acciones de los datos en un sitio"), "accion, lugar, tipo"),
    "gran_ingreso": (tr("Te entran de golpe mil euros o más"), "euros"),
}


@registrar
class Vigia(Subsistema):
    nombre = "vigia"

    def conectar(self, eventos):
        eventos.escuchar("tiempo", self._al_tiempo)
        eventos.escuchar("dia_nuevo", lambda dia: self._emitir("dia", dia=dia))
        self._antes = None
        self._t = 0.0

    def _emitir(self, nombre, **datos):
        self.p.eventos.emitir(nombre, **datos)
        self.p.eventos.emitir("evento", cual=nombre, datos=datos)      # para las reglas, que escuchan todos

    def foto(self):
        p, j = self.p, self.p.j
        lugar = p.lugar_cercano(12) if hasattr(p, "lugar_cercano") else None
        try:
            fiestas = {f["id"] for f in p.fi_ahora()} if hasattr(p, "fi_ahora") else set()
        except (AttributeError, TypeError, KeyError):
            fiestas = set()
        sv = getattr(j, "salud_vida", None)
        return {"hora": int(p.reloj // 60) % 24, "horas": int(p.dia) * 24 + int(p.reloj // 60) % 24, "lluvia": bool(getattr(p, "lluvia", False)), "lugar": getattr(lugar, "id", None),
                "tipo": getattr(lugar, "tipo", None), "mapa": getattr(p.mundo, "id", None), "veh": (j.veh.modelo or {}).get("id") if j.veh else None,
                "estrellas": int(j.estrellas or 0), "detenciones": int(j.stats.get("detenciones", 0)), "muertes": int(j.stats.get("muertes", 0)),
                "enemigos": int(j.stats.get("enemigos", 0)), "mision": (p.mision or {}).get("def", {}).get("id") if p.mision else None,
                "fiestas": fiestas, "salud_baja": float(j.salud) < 30, "enferma": (sv.enferma or {}).get("id") if sv is not None else None,
                "barrios": set(j.territorios or []), "propiedades": set(j.propiedades or []), "banda": int(j.banda or 0),
                "pareja": j.pareja, "dinero": int(j.dinero + j.banco), "estacion": self._estacion()}

    def _estacion(self):
        try:
            return ocio.estacion(self.p)[0]
        except (AttributeError, TypeError, ValueError, IndexError):
            return ""

    def _al_tiempo(self, minutos, dt=0.0):
        p = self.p
        self._t -= dt or 0.0
        if dt and self._t > 0:
            return
        self._t = 0.5
        ahora = self.foto()
        a = self._antes
        self._antes = ahora
        if a is None:
            return
        e = self._emitir
        for h in range(a["horas"] + 1, min(ahora["horas"], a["horas"] + 24) + 1):      # cada hora que ha pasado, también durmiendo
            e("hora", hora=h % 24)
            if h % 24 == 7:
                e("amanece")
            elif h % 24 == 21:
                e("anochece")
        if ahora["estacion"] != a["estacion"] and ahora["estacion"]:
            e("cambia_estacion", estacion=ahora["estacion"])
        if ahora["lluvia"] != a["lluvia"]:
            e("llueve" if ahora["lluvia"] else "escampa")
        if ahora["lugar"] != a["lugar"]:
            if a["lugar"]:
                e("sale_lugar", lugar=a["lugar"], tipo=a["tipo"])
            if ahora["lugar"]:
                e("entra_lugar", lugar=ahora["lugar"], tipo=ahora["tipo"])
        if ahora["mapa"] != a["mapa"]:
            e("cambia_localidad", mapa=ahora["mapa"])
        if ahora["veh"] != a["veh"]:
            if a["veh"]:
                e("baja_vehiculo", modelo=a["veh"])
            if ahora["veh"]:
                e("sube_vehiculo", modelo=ahora["veh"])
        if ahora["estrellas"] > a["estrellas"]:
            e("sube_busqueda", estrellas=ahora["estrellas"])
        elif a["estrellas"] and not ahora["estrellas"]:
            e("pierde_busqueda")
        if ahora["detenciones"] > a["detenciones"]:
            e("detenido")
        if ahora["muertes"] > a["muertes"]:
            e("caes")
        if ahora["enemigos"] > a["enemigos"]:
            e("abates", total=ahora["enemigos"])
        if ahora["mision"] != a["mision"]:
            if a["mision"]:
                e("mision_acaba", mision=a["mision"])
            if ahora["mision"]:
                e("mision_empieza", mision=ahora["mision"])
        for f in ahora["fiestas"] - a["fiestas"]:
            e("empieza_fiesta", fiesta=f)
        for f in a["fiestas"] - ahora["fiestas"]:
            e("acaba_fiesta", fiesta=f)
        if ahora["salud_baja"] and not a["salud_baja"]:
            e("salud_baja", salud=int(p.j.salud))
        if ahora["enferma"] != a["enferma"]:
            if ahora["enferma"]:
                e("enfermas", enfermedad=ahora["enferma"])
            else:
                e("te_curas")
        for b in ahora["barrios"] - a["barrios"]:
            e("ganas_barrio", barrio=b)
        for b in a["barrios"] - ahora["barrios"]:
            e("pierdes_barrio", barrio=b)
        for l in ahora["propiedades"] - a["propiedades"]:
            e("compras_propiedad", lugar=l)
        if ahora["banda"] > a["banda"]:
            e("banda_crece", banda=ahora["banda"])
        elif ahora["banda"] < a["banda"]:
            e("banda_mengua", banda=ahora["banda"])
        if ahora["pareja"] != a["pareja"]:
            if ahora["pareja"]:
                e("pareja_nueva", pareja=ahora["pareja"])
            else:
                e("ruptura")
        if ahora["dinero"] - a["dinero"] >= 1000:
            e("gran_ingreso", euros=ahora["dinero"] - a["dinero"])
