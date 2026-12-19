"""El ahumadero y las conservas: la pesca fresca se cura en salazón, al humo o en lata, y vale más.

- Se hace en el obrador de la pescadería o de la lonja, que cobra una parte de lo que vale la pesca por la sal, la leña,
  las latas y la mano de obra; o en un local tuyo de los que tienen cocina (bar, taberna, restaurante...), donde solo
  pagas los materiales.
- No es al momento: dejas la pesca y la recoges en el mismo sitio cuando está lista, al cabo de las horas de cada receta
  (la salazón, un par de días; el humo, uno; la lata, unas horas). Mientras, no la tienes.
- Lo curado vuelve a tu pesca con su nombre («una dorada al humo») y su nuevo valor, y se vende en la pescadería como lo
  demás. Lo que está en veda no se cura (sería blanquear una captura ilegal) y lo ya curado no se vuelve a curar. Lo
  cosechado en tu estanque de engorde (acuicultura.py) también se cura.
- Opción «El ahumadero y las conservas»: normal (las horas de los datos), corta (la mitad) o no. En un servidor va con
  la pesca (contenido.py); lo que vendes después se justifica en la pescadería, como el resto de la pesca.

Las recetas, los números y las frases, en evolucion.json (secciones conservera y recetas_conservera), en el editor de mods.
Subsistema p.sis.conservera; las tandas en curso y lo que llevas curado, en j.conservera (estado_conservera.py).
"""
from . import contenido, venta_lugares
from .ajustes import Ajustes
from .carpinteria_ataudes import horas_txt
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

MODOS = ("normal", "corta", "no")

AJ = Ajustes("conservera", {"materiales_pct": 40, "tandas": 3}, {
    "tipos_local": ["bar", "taberna", "comida", "pizzeria", "hotel", "pescaderia"],
    "frases_sin_pesca": [tr("No traes pesca fresca para curar.")],
    "frases_veda": [tr("Lo que traes está en veda: aquí no se cura, sería blanquear una captura ilegal.")],
    "frases_dejar": [tr("Dejas {n} piezas para {receta}. Pagas {euros} y estarán listas dentro de {horas}.")],
    "frases_tandas": [tr("Ya tienes {n} tandas curándose. Recoge alguna antes de dejar más.")],
    "frases_no_lista": [tr("Todavía no está: faltan {horas}.")],
    "frases_recoger": [tr("Ya está tu tanda para {receta}: recoges {n} piezas, que ahora valen {euros}.")],
}, cero=("materiales_pct",))

# La receta de serie, por si faltan en los datos: una, para que el obrador nunca esté vacío.
_RECETA_SERIE = {"id": "salazon", "nombre": tr("la salazón"), "plantilla": tr("{pez} en salazón"), "coste_pct": 15, "horas": 48, "factor": 1.6,
                 "sonido": "saco_cargar"}


def _num(d, k, serie, minimo=0.0):
    try:
        return max(minimo, float(d.get(k, serie)))
    except (TypeError, ValueError):
        return float(serie)


def recetas(datos):
    """Las recetas de los datos de la partida (con los mods); si no hay ninguna, la de serie."""
    out = [r for r in datos.get("recetas_conservera") or [] if isinstance(r, dict) and r.get("id") and r.get("nombre") and "{pez}" in str(r.get("plantilla", ""))]
    return out or [dict(_RECETA_SERIE)]


def modo(p):
    v = p.cfg["conservera"]
    return v if v in MODOS else "normal"


@registrar
class Conservera(Subsistema):
    nombre = "conservera"

    def si(self):
        return modo(self.p) != "no" and contenido.permite(self.p, "conservera")

    def st(self):
        return self.j.conservera

    def recetas(self):
        return recetas(self.p.datos)

    def receta(self, ident):
        return next((r for r in self.recetas() if r.get("id") == ident), None)

    def sitio(self, l):
        """¿Se cura aquí? "obrador" en una pescadería o una lonja, "propio" en un local tuyo con cocina, None si no."""
        if l is None:
            return None
        if l.tipo == "pescaderia":
            return "obrador"
        if l.tipo in AJ.lista("tipos_local") and venta_lugares.es_tuyo(self.p, l):
            return "propio"
        return None

    def crudas(self):
        """Lo que se puede curar: la pesca fresca, sin veda y sin curar."""
        return [x for x in self.j.pescado if isinstance(x, dict) and float(x.get("valor", 0) or 0) > 0 and not x.get("conservera") and not x.get("veda")]

    def ahora(self):
        return int(self.p.dia) * 1440 + int(self.p.reloj)

    def horas(self, r):
        return _num(r, "horas", 24, 0.25) * (0.5 if modo(self.p) == "corta" else 1.0)

    def coste(self, r, sitio, piezas=None):
        base = sum(float(x.get("valor", 0) or 0) for x in (self.crudas() if piezas is None else piezas))
        pct = _num(r, "coste_pct", 15) * (AJ("materiales_pct") / 100.0 if sitio == "propio" else 1.0)
        return max(1, int(round(base * pct / 100.0)))

    def dejar(self, l, ident):
        """Deja toda la pesca fresca para curarla con esta receta en este sitio."""
        p, st = self.p, self.st()
        sitio, r = self.sitio(l), self.receta(ident)
        if not self.si() or sitio is None or r is None:
            return ""
        crudas = self.crudas()
        if not crudas:
            return AJ.frase("frases_veda" if any(x.get("veda") for x in self.j.pescado) else "frases_sin_pesca")
        if len(st.tandas) >= AJ.entero("tandas"):
            return AJ.frase("frases_tandas", n=len(st.tandas))
        coste = self.coste(r, sitio, crudas)
        if not p.pagar(coste):
            return ""
        horas = self.horas(r)
        self.j.pescado = [x for x in self.j.pescado if x not in crudas]
        st.tandas.append({"lugar": l.id, "receta": r["id"], "piezas": crudas, "listo": self.ahora() + int(round(horas * 60))})
        p.pasar_horas(0.5)
        p.son(str(r.get("sonido") or "saco_cargar"), vol=0.6)
        return AJ.frase("frases_dejar", n=len(crudas), receta=r["nombre"], euros=euros(coste), horas=horas_txt(horas * 60))

    def recoger(self, l):
        """Recoge lo que está listo en este sitio. Devuelve lo que se dice."""
        p, st = self.p, self.st()
        aqui = [t for t in st.tandas if t.get("lugar") == getattr(l, "id", None)]
        listas = [t for t in aqui if int(t.get("listo", 0)) <= self.ahora()]
        if not listas:
            falta = min((int(t.get("listo", 0)) - self.ahora() for t in aqui), default=0)
            return AJ.frase("frases_no_lista", horas=horas_txt(max(1, falta))) if aqui else ""
        partes = []
        for t in listas:
            r = self.receta(t.get("receta")) or _RECETA_SERIE
            factor = _num(r, "factor", 1.5, 1.0)
            valor = 0
            for x in t.get("piezas") or []:
                nueva = dict(x)
                nueva["valor"] = max(1, int(round(float(x.get("valor", 0) or 0) * factor)))
                nueva["nombre"] = str(r["plantilla"]).replace("{pez}", str(x.get("nombre", "")))
                nueva["conservera"] = r["id"]
                self.j.pescado.append(nueva)
                valor += nueva["valor"]
            st.tandas.remove(t)
            st.stats["procesados"] = int(st.stats.get("procesados", 0)) + len(t.get("piezas") or [])
            st.stats["valor"] = int(st.stats.get("valor", 0)) + valor
            partes.append(AJ.frase("frases_recoger", n=len(t.get("piezas") or []), receta=r["nombre"], euros=euros(valor)))
        p.son("carga_cajas", vol=0.6)
        return " ".join(partes)

    def pendientes_txt(self):
        """Lo que tienes curándose, en una frase."""
        partes = []
        for t in self.st().tandas:
            r = self.receta(t.get("receta")) or _RECETA_SERIE
            l = self.p.lugares.get(t.get("lugar"))
            falta = int(t.get("listo", 0)) - self.ahora()
            sitio = l.nombre if l is not None else tr("el obrador")
            partes.append(tr("{n} piezas para {receta} en {sitio}, listas").format(n=len(t.get("piezas") or []), receta=r["nombre"], sitio=sitio)
                          if falta <= 0 else
                          tr("{n} piezas para {receta} en {sitio}, faltan {horas}").format(n=len(t.get("piezas") or []), receta=r["nombre"], sitio=sitio, horas=horas_txt(falta)))
        return ". ".join(partes) + "." if partes else tr("No tienes nada curándose.")

    # ------------------------------------------------------------------ menús
    def opciones_lugar(self, l):
        """En la pescadería o la lonja, y en un local tuyo con cocina (oficios_jugados.extras)."""
        sitio = self.sitio(l)
        if not self.si() or sitio is None:
            return []
        return [Opcion(lambda: tr("El ahumadero y las conservas: {n} piezas frescas").format(n=len(self.crudas())), lambda: self.menu(l),
                       ayuda=tr("Curar la pesca fresca en salazón, al humo o en lata para que valga más. Se deja aquí y se recoge aquí cuando está lista.")
                       + (" " + tr("En tu local solo pagas los materiales.") if sitio == "propio" else ""))]

    def opciones_campo(self, Opcion_):
        """En el móvil, en El campo: lo que tienes curándose."""
        if not self.si() or not self.st().tandas:
            return []
        return [Opcion_(lambda: self.pendientes_txt(), ayuda=tr("Tu pesca en el ahumadero. Se recoge donde la dejaste."))]

    def menu(self, l):
        p, app = self.p, self.p.app
        sitio = self.sitio(l)

        def hacer(fn):
            def f():
                t = fn()
                if t:
                    app.decir(t, True)
                m.refrescar(False)
            return f

        def ops():
            lista = [Opcion(lambda: tr("Pesca fresca que puedes curar: {n} piezas. ").format(n=len(self.crudas())) + self.pendientes_txt(),
                            ayuda=tr("Lo que está en veda no se cura, y lo ya curado tampoco."))]
            if any(t.get("lugar") == l.id for t in self.st().tandas):
                lista.append(Opcion(tr("Recoger lo que está listo"), hacer(lambda: self.recoger(l)), ayuda=tr("Vuelve a tu pesca, con su nuevo valor.")))
            if self.crudas():
                for r in self.recetas():
                    lista.append(Opcion(
                        (lambda r=r: tr("{receta}: cuesta {euros}, está en {horas} y vale un {sube} por ciento más").format(
                            receta=str(r["nombre"])[:1].upper() + str(r["nombre"])[1:], euros=euros(self.coste(r, sitio)), horas=horas_txt(self.horas(r) * 60),
                            sube=int(round((_num(r, "factor", 1.5, 1.0) - 1.0) * 100)))),
                        hacer(lambda r=r: self.dejar(l, r["id"])), ayuda=tr("Se cura toda la pesca fresca que traes.")))
            lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
            return lista
        m = Menu(app, tr("El ahumadero y las conservas"), ops)
        app.abrir(m)
        return m


def opciones(si_no, lista_p, D):
    return [lista_p("conservera", tr("El ahumadero y las conservas"),
                    {"normal": tr("normal"), "corta": tr("con menos espera"), "no": tr("no")},
                    tr("En la pescadería, en la lonja o en un local tuyo con cocina puedes curar tu pesca fresca en salazón, al humo o en lata: cuesta una parte de "
                       "lo que vale, la dejas allí y la recoges cuando está lista, y después vale más. En tu local solo pagas los materiales. Lo que está en veda no se "
                       "cura. Con normal, que es lo de serie, cada receta tarda lo suyo: la salazón un par de días, el humo uno y la lata unas horas. Con menos espera, "
                       "la mitad. Con no, no hay ahumadero. En un servidor en línea, si tiene la pesca."))]
