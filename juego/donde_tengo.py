"""«Dónde tengo cada cosa», en el móvil: un buscador de lo tuyo.

No guarda nada ni es un almacén: mira en los sitios donde ya se guarda cada cosa (lo que llevas encima, los armarios, la
despensa y la nevera de tus casas, el botiquín, el joyero, el vestuario, el armero de la banda, los garajes, los barcos, los
almacenes de tus negocios, la granja...) y dice qué hay, cuánto y dónde. Los vehículos de este juego no tienen maletero
donde dejar cosas: lo que llevas al volante es lo que llevas encima.

Un subsistema con un sitio propio lo suma con donde_tengo(), que devuelve una lista de Sitio.
Subsistema p.sis.donde_tengo."""
from dataclasses import dataclass, field

from . import almacenes_locales, joyeria, misvehiculos, mochila, portatil, salud
from .agronomia import nombre_cultivo
from .catalogo_sonidos import sin_tildes
from .formato import euros
from .huerto import nombre_producto
from .i18n import tr
from .menus import EntradaTexto, Menu, Opcion
from .subsistemas import Subsistema, registrar


@dataclass
class Sitio:
    """Un sitio donde guardas algo: cómo se llama, qué hay (textos ya con su cantidad) y, si se puede ir, el lugar."""
    nombre: str
    cosas: list = field(default_factory=list)
    lugar: object = None


def _may(t):
    return t[:1].upper() + t[1:]


def _cuantos(nombre, n, unidad=""):
    return "%s: %s" % (_may(nombre), ("%d %s" % (n, unidad)).strip())


@registrar
class DondeTengo(Subsistema):
    nombre = "donde_tengo"

    # ------------------------------------------------------------------ los sitios
    def sitios(self):
        """Los sitios donde ahora tienes algo."""
        lista = self._encima() + self._casas() + self._vestuario() + self._botiquin() + self._joyero() + self._vehiculos() + self._barcos()
        lista += self._armero() + self._almacenes() + self._granja() + self._baul() + self._portatil()
        for s in self.p.sis:
            f = getattr(s, "donde_tengo", None)
            if f is not None:
                lista += list(f() or [])
        return [s for s in lista if s.cosas]

    def _objetos(self, lista):
        """Los objetos de valor de la mochila o de un armario, los iguales juntos."""
        cuenta = {}
        for x in lista:
            o = mochila.CATALOGO.get(x["id"])
            if o is not None:
                t = o["nombre"] + (tr(", robado") if x.get("robado") else "")
                cuenta[t] = cuenta.get(t, 0) + 1
        return [_may(t) if n == 1 else _cuantos(t, n) for t, n in cuenta.items()]

    def _sustancias(self, d):
        return [_cuantos((self.p.sustancia(i) or {}).get("nombre", i), int(n), tr("unidades")) for i, n in d.items() if int(n) > 0] if self.p.modo_adulto() else []

    def _armas(self, idents):
        return [_may(self.p.armas_d[i]["nombre"]) for i in idents if i in self.p.armas_d and i != "punos"]

    def _comida(self, lotes, sitio=None):
        out = []
        for x in lotes:
            info = self.p.lote_info(x)
            if info is not None and (sitio is None or info["sitio"] == sitio):
                out.append("%s, %s" % (_cuantos(info["nombre"], int(x.get("n", 1))), self.p.cad_txt(x)) if x.get("cad") else _cuantos(info["nombre"], int(x.get("n", 1))))
        return out

    def _encima(self):
        p, j = self.p, self.j
        nombres = {o["id"]: o["nombre"] for o in p.datos["objetos"]}
        cosas = self._armas(j.armas) + [_cuantos(nombres.get(i, i), int(n)) for i, n in j.objetos.items() if int(n) > 0]
        cosas += self._objetos(j.mochila) + self._sustancias(j.sustancias) + self._comida(p.encima())
        if j.paracaidas:
            cosas.append(_cuantos(tr("paracaídas"), int(j.paracaidas)))
        if j.equipo_buceo:
            cosas.append(tr("El equipo de buceo con propulsor"))
        cosas += [_may(x["nombre"]) for x in j.pescado]
        if int(j.dinero):
            cosas.append(tr("Dinero en mano: {euros}").format(euros=euros(j.dinero)))
        return [Sitio(tr("Lo que llevas encima y en la mochila"), cosas)]

    def _casas(self):
        p, out = self.p, []
        for cid in dict.fromkeys(list(self.j.almacen) + list(self.j.despensa)):
            l = p.lug(cid)
            if l is None:
                continue
            casa = p.nombre_lugar(l)
            a = self.j.almacen.get(cid) or {}
            cosas = self._objetos(a.get("objetos") or []) + self._sustancias(a.get("sust") or {}) + self._armas(a.get("armas") or {})
            if int(a.get("dinero", 0) or 0):
                cosas.append(tr("Dinero: {euros}").format(euros=euros(a["dinero"])))
            out.append(Sitio(tr("El armario de {casa}").format(casa=casa), cosas, l))
            lotes = self.j.despensa.get(cid) or []
            nevera = self._comida(lotes, "nevera")
            out.append(Sitio(tr("La nevera de {casa}").format(casa=casa), nevera, l))
            out.append(Sitio(tr("La despensa de {casa}").format(casa=casa), [t for t in self._comida(lotes) if t not in nevera], l))
        return out

    def _vestuario(self):
        v = self.j.vestuario if isinstance(self.j.vestuario, dict) else {}
        puesto = {str(self.j.ropa).lower(), str(self.j.calzado).lower()} | {str(x).lower() for x in self.j.accesorios.values()}
        return [Sitio(tr("Tu vestuario, en cualquiera de tus casas"),
                      [_may(x) + (tr(", lo llevas puesto") if x.lower() in puesto else "") for k in ("prendas", "calzado", "complementos") for x in v.get(k) or []])]

    def _botiquin(self):
        s = self.p.sis.farmacia_clinica
        return [Sitio(tr("El botiquín de casa"), [_cuantos(e["remedio"], s.cajas(e["id"]), tr("cajas")) for e in salud.enfermedades() if s.cajas(e["id"])] if s.si() else [])]

    def _joyero(self):
        d = joyeria.estado(self.p)
        cosas = [_may(joyeria.pieza_txt(x)) for x in d["piezas"]] + [_may(joyeria.piedra_txt(x)) for x in d["piedras"]]
        return [Sitio(tr("Tu joyero"), cosas + [_may(joyeria.metal_txt(m, g)) for m, g in d["metales"].items() if g])]

    def _vehiculos(self):
        """Los de los garajes y hangares, cada uno en su sitio; los de la calle, juntos."""
        sitios, calle = {}, Sitio(tr("Tus vehículos en la calle"))
        for f in misvehiculos.lista_mis_vehiculos(self.p):
            if f["tipo"] == "trabajo":
                continue
            l = self.p.lug(f["garaje"]) if f.get("garaje") else None
            if l is None:
                calle.cosas.append(f["texto"])
            else:
                sitios.setdefault(l.id, Sitio(tr("El garaje de {casa}").format(casa=self.p.nombre_lugar(l)), [], l)).cosas.append(f["nombre"])
        return list(sitios.values()) + [calle]

    def _barcos(self):
        sitios = {}
        for b in self.j.barcos:
            l = self.p.lug(b.get("en"))
            nombre = tr("Barcos amarrados en {lugar}").format(lugar=self.p.nombre_lugar(l)) if l is not None else tr("Tus barcos")
            sitios.setdefault(nombre, Sitio(nombre, [], l)).cosas.append(_may(b.get("nombre") or b["modelo"]))
        return list(sitios.values())

    def _armero(self):
        st = self.j.arsenal
        armas = [_cuantos(self.p.armas_d[i]["nombre"], int(n)) for i, n in st.armas.items() if i in self.p.armas_d and int(n) > 0]
        balas = [_cuantos(tr("munición de {arma}").format(arma=self.p.armas_d[i]["nombre"]), int(n)) for i, n in st.municion.items() if i in self.p.armas_d and int(n) > 0]
        return [Sitio(tr("El armero de tu banda"), armas + balas)]

    def _almacenes(self):
        p, out = self.p, []
        for mid, a in self.j.almacenes.almacenes.items():
            out.append(Sitio(tr("El almacén de tus negocios en {localidad}").format(localidad=almacenes_locales.nombre_localidad(p, mid)),
                             [_cuantos(almacenes_locales.nombre_en(p, mid, s), int(n), tr("unidades")) for s, n in (a.get("stock") or {}).items() if int(n) > 0]))
        return out

    def _granja(self):
        kilos = tr("kilos")
        cosas = [_cuantos(nombre_cultivo(c), int(sum(q.values())), kilos) for c, q in self.j.agronomia.silo.items() if sum(q.values()) >= 1]
        cosas += [_cuantos(nombre_producto(x), int(n), kilos) for x, n in self.j.huerto.cosecha.items() if n >= 1]
        return [Sitio(tr("El silo y el almacén de tu granja"), cosas)]

    def _baul(self):
        b = self.j.baul_epoca if isinstance(self.j.baul_epoca, dict) else {}
        nombres = {o["id"]: o["nombre"] for o in self.p.datos["objetos"]}
        return [Sitio(tr("El baúl de tu otra época"), self._armas(b.get("armas") or {}) + [_cuantos(nombres.get(i, i), int(n)) for i, n in (b.get("objetos") or {}).items() if int(n) > 0])]

    def _portatil(self):
        d = portatil.estado(self.p)
        l = self.p.lug(d["donde"]) if d["donde"] else None
        if not d["modelo"]:
            return []
        return [Sitio(tr("El portátil, enchufado en {casa}").format(casa=self.p.nombre_lugar(l)) if l is not None else tr("El portátil, contigo"), [tr("Tu ordenador portátil")], l)]

    # ------------------------------------------------------------------ buscar
    def buscar(self, texto):
        """[(cosa, sitio)] de lo que tiene todas las palabras, sin mirar tildes ni mayúsculas. También vale el nombre del sitio."""
        palabras = sin_tildes(texto).split()
        return [(c, s) for s in self.sitios() for c in s.cosas if palabras and all(w in sin_tildes(c + " " + s.nombre) for w in palabras)]

    # ------------------------------------------------------------------ el móvil
    def aplicacion_movil(self, Opcion_):
        if self.p.en_servidor:
            return []
        o = Opcion_(tr("Dónde tengo cada cosa"), self.menu,
                    ayuda=tr("Busca algo tuyo por su nombre, o recorre los sitios donde guardas cosas: lo que llevas encima, los armarios, la nevera, los garajes, el joyero y lo demás."))
        o.grupo_movil = "tu"
        return [o]

    def _opcion(self, texto, s, ayuda=None):
        """Una cosa: Intro marca en el GPS el sitio donde está, si es un lugar."""
        app = self.p.app

        def ir():
            while app.pila and app.pila[-1] is not self.p:
                app.cerrar(app.pila[-1])
            self.p.gps_a_lugar(s.lugar, desvio=True)
        if s.lugar is None:
            return Opcion(texto, lambda: app.decir(tr("Está aquí: {sitio}.").format(sitio=s.nombre), True), callado=True, ayuda=ayuda or tr("Intro dice dónde está."))
        return Opcion(texto, ir, ayuda=ayuda or tr("Intro marca en el GPS el sitio donde está."))

    def menu(self):
        app = self.p.app

        def abrir(s):
            return lambda: app.abrir(Menu(app, s.nombre, [self._opcion(c, s) for c in s.cosas]))

        def buscar():
            app.abrir(EntradaTexto(app, tr("Qué buscas"), self.resultados, maximo=40, ayuda=tr("Un trozo del nombre vale: reloj, leche, pistola. Da igual con tildes o sin ellas.")))
        ops = [Opcion(tr("Buscar por su nombre"), buscar, ayuda=tr("Escribe qué buscas y te dice cuánto tienes y dónde."))]
        for s in self.sitios():
            n = len(s.cosas)
            ops.append(Opcion((tr("{sitio}: 1 cosa") if n == 1 else tr("{sitio}: {n} cosas")).format(sitio=s.nombre, n=n), abrir(s), ayuda=tr("Intro dice lo que hay.")))
        app.abrir(Menu(app, tr("Dónde tengo cada cosa"), ops))

    def resultados(self, texto):
        app = self.p.app
        hallado = self.buscar(texto)
        if not hallado:
            app.son("error")
            app.decir(tr("No tienes nada con «{texto}» en ningún sitio.").format(texto=texto.strip()), True)
            return
        titulo = tr("{texto}: en 1 sitio") if len(hallado) == 1 else tr("{texto}: {n} resultados")
        app.abrir(Menu(app, titulo.format(texto=texto.strip(), n=len(hallado)), [self._opcion(tr("{cosa}. En: {sitio}").format(cosa=c, sitio=s.nombre), s) for c, s in hallado]))
