"""La ganadería de tu granja (1.8.8): comprar ganado, darle pienso, cuidar la salud, recoger lo que produce,
sacrificar y vender carne, productos y estiércol. Se apoya en la granja de Villaseca de mundo_vida.py.

- Las especies y sus precios, raciones, producciones y kilos de carne están en data/datos/evolucion.json
  («especies_ganaderia», editable con el editor). Los números y las frases están en el ajuste «ganaderia».
- Cada día come pienso del almacén; si falta, pasa hambre y enferma. Las crías crecen y los adultos sanos pueden
  tener crías si hay sitio en la granja. A veces enferma un animal: el veterinario lo cura.
- La leche, los huevos y la lana se guardan hasta venderlos en la cooperativa; los animales se pueden vender vivos
  o sacrificar para guardar y vender la carne. El estiércol se junta y se vende por sacos.
- Solo con la granja comprada y con la opción «Ganadería en la granja». El dinero que entra se justifica en los
  servidores que llevan la cuenta (contenido.py, fuente «vida»), igual que la granja.

Subsistema p.sis.ganaderia; el estado en j.ganaderia (estado_ganaderia.py).
"""
import random

from . import contenido
from . import trabajos_mundo as TM
from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar
from .menus import Menu, Opcion
from .formato import euros

AJ = Ajustes("ganaderia", {
    "precio_pienso": 18, "raciones_saco": 40, "capacidad": 30,
    "hambre_dia": 25.0, "salud_hambre": 6.0, "salud_recupera": 4.0, "salud_min_prod": 35.0,
    "cria_pct": 8.0, "dias_cria": 10, "cria_salud": 60.0,
    "enfermo_pct": 3.0, "enfermo_dias": 3, "enfermo_salud": 12.0, "enfermo_prod": 0.5,
    "vet_precio": 120, "vet_salud": 25.0,
    "estiercol_saco": 20, "estiercol_precio": 9, "venta_vivo_pct": 65, "precio_var": 12,
    "despojos_pct": 12.0, "despojos_precio_pct": 35, "calidad_buena": 15, "calidad_excelente": 35,
    "brote_min": 4, "brotes_pct": 2.5, "brote_contagio": 25, "brote_muerte": 6,
    "vacuna_precio": 25, "vacuna_dias": 30, "cuarentena_prod": 0.9,
}, {
    "frases_sin_pienso": [tr("A los animales de la granja se les ha acabado el pienso: esta noche pasan hambre.")],
    "frases_compra_animal": [tr("Compras {n} {especie} por {euros}. Ya están en la granja de Villaseca.")],
    "frases_venta_animal": [tr("Vendes {especie} por {euros}.")],
    "frases_compra_pienso": [tr("Compras un saco de pienso: {n} raciones por {euros}.")],
    "frases_cria": [tr("Ha nacido una cría de {especie} en la granja. En {dias} días se sumará al rebaño.")],
    "frases_enfermo": [tr("Uno de tus animales tiene fiebre: {especie}. Llama al veterinario desde la granja.")],
    "frases_curado": [tr("El veterinario revisa el ganado, pone las vacunas y cobra {euros}. Los animales vuelven a estar sanos.")],
    "frases_sacrificio": [tr("Sacrificas {especie} y obtienes {kg} kilos de carne.")],
    "frases_venta_productos": [tr("La cooperativa te compra {lista} por {euros}.")],
    "frases_venta_carne": [tr("Vendes {kg} kilos de carne por {euros}.")],
    "frases_venta_estiercol": [tr("Vendes {n} sacos de estiércol por {euros}.")],
    "frases_muerte": [tr("Un animal de {especie} no ha superado la debilidad y ha muerto.")],
    "frases_sin_granja": [tr("Primero necesitas una granja: se compra en Tiempo libre y ciudad, desde el móvil.")],
    "frases_primera_compra": [tr("El ganado ya vive en tu granja. Cada día come pienso y deja su producción en el almacén: vuelve por aquí para venderla.")],
    "frases_parto": [tr("Han nacido {n} crías de {especie} en la granja. En {dias} días se sumarán al rebaño.")],
    "frases_sin_sitio": [tr("No hay sitio para las crías de {especie}: la cooperativa se las queda por {euros}.")],
    "frases_brote": [tr("Un brote de {enfermedad} afecta a tus {especie}. Llama al veterinario desde la granja.")],
    "frases_muerte_brote": [tr("Un animal de {especie} no ha superado la {enfermedad} y ha muerto.")],
    "frases_vacuna": [tr("Vacunas a {n} animales por {euros}: quedan protegidos {dias} días.")],
    "frases_cuarentena_on": [tr("Pones la granja en cuarentena: no entran enfermedades nuevas, pero el ganado produce algo menos.")],
    "frases_cuarentena_off": [tr("Levantas la cuarentena: el ganado vuelve a producir como antes.")],
    "frases_venta_despojos": [tr("Vendes {kg} kilos de despojos por {euros}.")],
}, cero=("cria_pct", "enfermo_pct", "precio_var", "brotes_pct", "brote_contagio", "brote_muerte"))

AZAR = random.Random()                 # sus tiradas no tocan el azar del resto del juego
ESPECIES = []                          # las especies de los datos (y de los mods): se llenan en configurar()
ENFERMEDADES = []                      # los brotes que pueden caer sobre el ganado (evolucion.json)


def configurar(datos):
    """Las especies de ganado de los datos (evolucion.json) y de los mods que las traigan."""
    ESPECIES[:] = [dict(e) for e in datos.get("especies_ganaderia", [])
                   if isinstance(e, dict) and e.get("id") and e.get("nombre")]
    ENFERMEDADES[:] = [dict(e) for e in datos.get("enfermedades_ganado", [])
                       if isinstance(e, dict) and e.get("id") and e.get("nombre")]


def especie(ident):
    return next((e for e in ESPECIES if e.get("id") == ident), None)


def enfermedad(ident):
    return next((e for e in ENFERMEDADES if e.get("id") == ident), None)


def _num(d, k, por=0.0):
    try:
        return float(d.get(k, por) if d.get(k) is not None else por)
    except (TypeError, ValueError):
        return float(por)


def _cfg(p, k, serie=True):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


def _cant(n):
    n = float(n or 0)
    return str(int(round(n))) if abs(n - round(n)) < 0.05 else f"{n:.1f}"


@registrar
class Ganaderia(Subsistema):
    nombre = "ganaderia"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    def si(self):
        return _cfg(self.p, "ganaderia") is not False and contenido.permite(self.p, "mundo_vida")

    def st(self):
        return self.j.ganaderia

    def tiene_granja(self):
        mv = getattr(getattr(self.p, "sis", None), "mundo_vida", None)
        try:
            return bool(mv and mv.si("granja") and mv.st().granja)
        except AttributeError:
            return False

    def _aviso(self, t):
        try:
            self.p.sis.movil.notificar(t)
        except AttributeError:
            pass
        self.p.decir(t)

    # ------------------------------------------------------------------ rebaño y existencias
    def total_animales(self, rebano=None):
        rebano = self.st().rebano if rebano is None else rebano
        total = 0
        for r in (rebano or {}).values():
            if isinstance(r, dict):
                total += int(r.get("adultos", 0) or 0) + len(r.get("crias") or [])
        return total

    def _entrada(self, ident):
        st = self.st()
        r = st.rebano.get(ident)
        if not isinstance(r, dict):
            r = {"adultos": 0, "crias": [], "salud": 100.0, "hambre": 0.0, "enfermo": 0}
            st.rebano[ident] = r
        r.setdefault("adultos", 0)
        r.setdefault("crias", [])
        r.setdefault("salud", 100.0)
        r.setdefault("hambre", 0.0)
        r.setdefault("enfermo", 0)
        return r

    def precio_hoy(self, base, clave):
        """Un poco arriba o abajo cada día, con la misma semilla para todos los días del mismo día."""
        var = AJ("precio_var") / 100.0
        dia = int(getattr(self.p, "dia", 0) or 0)
        r = random.Random(dia * 7919 + sum(ord(c) for c in str(clave)))
        return float(base) * (1.0 + r.uniform(-var, var))

    def valor_productos(self):
        """Lo que pagarían hoy por la leche, los huevos y la lana, con su grado de calidad."""
        st, total = self.st(), 0.0
        for sp in ESPECIES:
            n = float(st.productos.get(sp["id"], 0) or 0)
            if n > 0 and sp.get("producto"):
                base = self.precio_hoy(_num(sp, "producto_precio"), "prod_" + sp["id"])
                c = (st.calidad or {}).get(sp["id"]) or {}
                ex = min(n, max(0.0, float(c.get("excelente", 0) or 0)))
                buena = min(max(0.0, n - ex), max(0.0, float(c.get("buena", 0) or 0)))
                total += base * (n + buena * AJ("calidad_buena") / 100.0 + ex * AJ("calidad_excelente") / 100.0)
        return total

    def valor_despojos(self):
        st, total = self.st(), 0.0
        for sp in ESPECIES:
            kg = float((st.despojos or {}).get(sp["id"], 0) or 0)
            if kg > 0:
                total += kg * self.precio_hoy(_num(sp, "carne_precio"), "carne_" + sp["id"]) * AJ("despojos_precio_pct") / 100.0
        return total

    def valor_carne(self):
        st, total = self.st(), 0.0
        for sp in ESPECIES:
            kg = float(st.carne.get(sp["id"], 0) or 0)
            if kg > 0:
                total += kg * self.precio_hoy(_num(sp, "carne_precio"), "carne_" + sp["id"])
        return total

    def estado_txt(self):
        st = self.st()
        partes = [tr("Capacidad de la granja: {n} de {total} animales").format(n=self.total_animales(), total=AJ.entero("capacidad"))]
        hay = []
        for sp in ESPECIES:
            r = st.rebano.get(sp["id"]) or {}
            adultos = int(r.get("adultos", 0) or 0)
            crias = len(r.get("crias") or [])
            if adultos or crias:
                t = tr("{n} {especie}").format(n=adultos + crias, especie=sp["nombre"])
                t += tr(" (salud {s})").format(s=int(round(float(r.get("salud", 100)))))
                if crias:
                    t += tr(", {n} crías").format(n=crias)
                if r.get("enfermo"):
                    t += tr(", enfermo")
                hay.append(t)
        partes.append(tr("Rebaño: {lista}").format(lista=", ".join(hay)) if hay else tr("No tienes ganado todavía"))
        partes.append(tr("Pienso: {n} raciones").format(n=_cant(st.pienso)))
        prods = [tr("{n} {p}").format(n=_cant(st.productos.get(sp["id"], 0)), p=sp["producto_nombre"])
                 for sp in ESPECIES if float(st.productos.get(sp["id"], 0) or 0) > 0 and sp.get("producto")]
        if prods:
            partes.append(tr("Para vender: {lista}").format(lista=", ".join(prods)))
        carne = [tr("{kg} kilos de {especie}").format(kg=_cant(st.carne.get(sp["id"], 0)), especie=sp["singular"])
                 for sp in ESPECIES if float(st.carne.get(sp["id"], 0) or 0) > 0]
        if carne:
            partes.append(tr("Carne en el almacén: {lista}").format(lista=", ".join(carne)))
        if float(st.estiercol or 0) >= 1:
            partes.append(tr("Estiércol: {n} unidades").format(n=_cant(st.estiercol)))
        despojos = [tr("{kg} kilos de {especie}").format(kg=_cant((st.despojos or {}).get(sp["id"], 0)), especie=sp["singular"])
                    for sp in ESPECIES if float((st.despojos or {}).get(sp["id"], 0) or 0) > 0]
        if despojos:
            partes.append(tr("Despojos en el almacén: {lista}").format(lista=", ".join(despojos)))
        brotes = st.brotes or {}
        if brotes:
            lista = []
            for ident, b in brotes.items():
                sp, en = especie(ident), enfermedad((b or {}).get("id") if isinstance(b, dict) else None)
                if sp:
                    lista.append(tr("{especie}: {enfermedad}").format(
                        especie=sp["nombre"], enfermedad=(en or {}).get("nombre", "?")))
            if lista:
                partes.append(tr("Brotes: {lista}").format(lista=", ".join(lista)))
        vacuna = st.vacuna or {}
        if vacuna:
            partes.append(tr("Vacunado contra nuevas enfermedades: {dias} días").format(dias=min(int(v or 0) for v in vacuna.values())))
        if st.cuarentena:
            partes.append(tr("Cuarentena activa: no entran enfermedades nuevas y el ganado produce menos"))
        return ". ".join(partes) + "."

    # ------------------------------------------------------------------ cada día
    def _al_dia(self, dia=None, azar=AZAR):
        p, st = self.p, self.st()
        if not self.si():
            return
        dia = int(getattr(p, "dia", 0) if dia is None else dia)
        if st.ultimo == dia:
            return
        st.ultimo = dia
        if not self.tiene_granja() or not isinstance(st.rebano, dict):
            return
        rebano = st.rebano
        total = self.total_animales(rebano)
        if total <= 0:
            return
        estacion = TM.estacion(p)[0]
        self._vacunas_al_dia(st, rebano)
        need = 0.0
        for sp in ESPECIES:
            r = rebano.get(sp["id"])
            if not isinstance(r, dict):
                continue
            need += int(r.get("adultos", 0) or 0) * _num(sp, "pienso")
            need += len(r.get("crias") or []) * _num(sp, "pienso") * 0.5
        frac = 1.0 if need <= 0 else min(1.0, max(0.0, float(st.pienso or 0) / need))
        if need > 0:
            st.pienso = max(0.0, float(st.pienso or 0) - need * frac)
            if frac < 0.5:
                aviso = dict(st.aviso or {})
                if dia - int(aviso.get("pienso", -999)) >= 3:
                    aviso["pienso"] = dia
                    st.aviso = aviso
                    self._aviso(AJ.frase("frases_sin_pienso", rng=azar))
        total_actual = total
        for sp in ESPECIES:
            r = rebano.get(sp["id"])
            if not isinstance(r, dict):
                continue
            r = self._normaliza(sp["id"], r)
            adultos = max(0, int(r.get("adultos", 0) or 0))
            crias = list(r.get("crias") or [])
            if adultos + len(crias) <= 0:
                rebano.pop(sp["id"], None)
                self._limpia_especie(st, sp["id"])
                continue
            salud, hambre = float(r.get("salud", 100.0)), float(r.get("hambre", 0.0))
            if frac >= 0.99:
                hambre = max(0.0, hambre - AJ("hambre_dia"))
                if not r.get("enfermo"):
                    salud = min(100.0, salud + AJ("salud_recupera"))
            else:
                hambre = min(100.0, hambre + AJ("hambre_dia") * (1.0 - frac))
                salud -= AJ("salud_hambre") * (1.0 - frac)
            factor_brote, muertes, nombre_brote = self._brote_dia(st, sp, adultos, dia)
            if muertes and adultos > 0:
                adultos -= 1
                total_actual = max(0, total_actual - 1)
                self._aviso(AJ.frase("frases_muerte_brote", rng=azar, especie=sp["singular"],
                                     enfermedad=nombre_brote or "?"))
            en_brote = sp["id"] in (st.brotes or {})
            if (adultos > 0 and not en_brote and int(r.get("enfermo", 0) or 0) <= 0
                    and azar.random() * 100 < AJ("enfermo_pct")):
                r["enfermo"] = AJ.entero("enfermo_dias")
                salud -= AJ("enfermo_salud")
                self._aviso(AJ.frase("frases_enfermo", rng=azar, especie=sp["singular"]))
            if (adultos >= AJ.entero("brote_min") and not en_brote and not st.cuarentena
                    and int((st.vacuna or {}).get(sp["id"], 0) or 0) <= 0):
                en = self._brote_nuevo(sp["id"], dia)
                if en is not None:
                    brotes = dict(st.brotes or {})
                    brotes[sp["id"]] = {"id": en["id"], "dias": max(1, int(_num(en, "dias", 4))), "enfermos": 1}
                    st.brotes = brotes
                    r["enfermo"] = max(1, int(r.get("enfermo", 0) or 0))
                    salud -= AJ("enfermo_salud")
                    self._aviso(AJ.frase("frases_brote", rng=azar, enfermedad=en.get("nombre", "?"),
                                         especie=sp["singular"]))
                    en_brote, factor_brote = True, max(0.0, min(1.0, _num(en, "prod", 0.5)))
            crecidas, quedan = 0, []
            for faltan in crias:
                faltan = int(faltan or 0) - 1
                if faltan <= 0:
                    crecidas += 1
                else:
                    quedan.append(faltan)
            adultos += crecidas
            temporada = sp.get("cria_temporada") or []
            if (adultos >= max(1, int(_num(sp, "cria_min", 2))) and int(r.get("enfermo", 0) or 0) <= 0
                    and salud >= AJ("cria_salud") and frac >= 0.99
                    and (not temporada or estacion in temporada)
                    and azar.random() * 100 < _num(sp, "cria_pct", AJ("cria_pct"))):
                nace = max(1, int(_num(sp, "crias_parto", 1)))
                libres = max(0, AJ.entero("capacidad") - total_actual)
                if nace > libres:
                    if libres > 0:
                        nace = libres
                    else:
                        precio = int(round(_num(sp, "precio") * 20 / 100.0))
                        if precio > 0:
                            contenido.ingreso(p, "vida", precio)
                            p.dar_dinero(precio)
                        self._aviso(AJ.frase("frases_sin_sitio", rng=azar, especie=sp["singular"],
                                             euros=euros(precio)))
                        nace = 0
                if nace > 0:
                    quedan.extend([AJ.entero("dias_cria")] * nace)
                    total_actual += nace
                    if nace == 1:
                        self._aviso(AJ.frase("frases_cria", rng=azar, especie=sp["singular"],
                                             dias=AJ.entero("dias_cria")))
                    else:
                        self._aviso(AJ.frase("frases_parto", rng=azar, n=nace, especie=sp["singular"],
                                             dias=AJ.entero("dias_cria")))
            producto_temporada = sp.get("producto_temporada") or []
            if (sp.get("producto") and adultos > 0 and salud >= AJ("salud_min_prod") and hambre < 80
                    and (not producto_temporada or estacion in producto_temporada)):
                cada = max(1, int(_num(sp, "producto_cada", 1)))
                if dia % cada == 0:
                    factor = 0.5 + 0.5 * max(0.0, min(100.0, salud)) / 100.0
                    if r.get("enfermo") or en_brote:
                        factor *= AJ("enfermo_prod")
                    if en_brote:
                        factor *= factor_brote
                    if st.cuarentena:
                        factor *= AJ("cuarentena_prod")
                    cant = adultos * _num(sp, "producto_cantidad") * factor
                    if cant > 0:
                        productos = dict(st.productos or {})
                        productos[sp["id"]] = round(float(productos.get(sp["id"], 0) or 0) + cant, 2)
                        st.productos = productos
                        grado = self._grado(salud, hambre)
                        if grado:
                            calidades = dict(st.calidad or {})
                            c = dict(calidades.get(sp["id"]) or {})
                            c[grado] = round(float(c.get(grado, 0) or 0) + cant, 2)
                            calidades[sp["id"]] = c
                            st.calidad = calidades
            st.estiercol = round(float(st.estiercol or 0) + adultos * _num(sp, "estiercol")
                                 + len(quedan) * _num(sp, "estiercol") * 0.5, 2)
            if r.get("enfermo"):
                r["enfermo"] = max(0, int(r["enfermo"]) - 1)
            if salud <= 0:
                if adultos > 0:
                    adultos -= 1
                elif quedan:
                    quedan.pop()
                salud = 50.0
                self._aviso(AJ.frase("frases_muerte", rng=azar, especie=sp["singular"]))
            if adultos <= 0 and not quedan:
                rebano.pop(sp["id"], None)
                self._limpia_especie(st, sp["id"])
            else:
                rebano[sp["id"]] = {"adultos": adultos, "crias": quedan,
                                    "salud": round(max(0.0, min(100.0, salud)), 2),
                                    "hambre": round(max(0.0, min(100.0, hambre)), 2),
                                    "enfermo": int(r.get("enfermo", 0) or 0)}

    def _limpia_especie(self, st, ident):
        """Si se queda sin animales, se van también su brote y su vacuna."""
        brotes = dict(st.brotes or {})
        if brotes.pop(ident, None) is not None:
            st.brotes = brotes
        vacuna = dict(st.vacuna or {})
        if vacuna.pop(ident, None) is not None:
            st.vacuna = vacuna

    def _vacunas_al_dia(self, st, rebano):
        vacuna = dict(st.vacuna or {})
        for ident in list(vacuna):
            dias = int(vacuna.get(ident, 0) or 0) - 1
            if ident not in rebano or dias <= 0:
                vacuna.pop(ident, None)
            else:
                vacuna[ident] = dias
        st.vacuna = vacuna

    def _brote_dia(self, st, sp, adultos, dia):
        """Avanza el brote de una especie: contagio, posible muerte y fin. (factor de producción, muertes, nombre)."""
        brotes = dict(st.brotes or {})
        b = brotes.get(sp["id"])
        if not isinstance(b, dict):
            return 1.0, 0, ""
        en = enfermedad(b.get("id")) or {}
        r = random.Random(int(dia) * 6151 + sum(ord(c) for c in "brote" + str(sp["id"])))
        enfermos = max(1, int(b.get("enfermos", 1) or 1))
        if (not st.cuarentena and enfermos < adultos
                and r.random() * 100 < _num(en, "contagio", AJ("brote_contagio"))):
            enfermos += 1
        muertes = 1 if r.random() * 100 < _num(en, "muerte", AJ("brote_muerte")) else 0
        b["enfermos"] = enfermos
        b["dias"] = int(b.get("dias", 0) or 0) - 1
        if b["dias"] <= 0:
            brotes.pop(sp["id"], None)
        else:
            brotes[sp["id"]] = b
        st.brotes = brotes
        return max(0.0, min(1.0, _num(en, "prod", 0.5))), muertes, str(en.get("nombre", ""))

    def _brote_nuevo(self, ident, dia):
        """¿Cae hoy un brote sobre esta especie? Determinista por día, como los precios."""
        posibles = [e for e in ENFERMEDADES if ident in (e.get("especies") or [])]
        if not posibles:
            return None
        r = random.Random(int(dia) * 3571 + sum(ord(c) for c in "nuevo" + str(ident)))
        if r.random() * 100 >= AJ("brotes_pct"):
            return None
        return posibles[r.randrange(len(posibles))]

    def _grado(self, salud, hambre):
        """El grado de la leche, los huevos o la lana según lo sano y bien comido que esté el rebaño."""
        if salud >= 85 and hambre < 25:
            return "excelente"
        if salud >= 65 and hambre < 40:
            return "buena"
        return ""

    def _normaliza(self, ident, r):
        r = dict(r) if isinstance(r, dict) else {}
        r.setdefault("adultos", 0)
        r.setdefault("crias", [])
        r.setdefault("salud", 100.0)
        r.setdefault("hambre", 0.0)
        r.setdefault("enfermo", 0)
        return r

    # ------------------------------------------------------------------ acciones
    def comprar_animal(self, ident, n=1):
        sp = especie(ident)
        if sp is None:
            return ""
        if not self.tiene_granja():
            return AJ.frase("frases_sin_granja")
        n = max(1, int(n))
        if self.total_animales() + n > AJ.entero("capacidad"):
            return tr("No cabe más ganado: la granja admite {n} animales.").format(n=AJ.entero("capacidad"))
        coste = int(round(_num(sp, "precio"))) * n
        if not self.p.pagar(coste):
            return ""
        st = self.st()
        r = self._entrada(ident)
        r["adultos"] = int(r.get("adultos", 0) or 0) + n
        st.stats = dict(st.stats or {})
        st.stats["comprados"] = int(st.stats.get("comprados", 0)) + n
        self.p.son(str(sp.get("sonido") or "vaca"), vol=0.5)
        t = AJ.frase("frases_compra_animal", rng=AZAR, n=n, especie=sp["nombre"], euros=euros(coste))
        if st.stats["comprados"] == n:
            t += " " + AJ.frase("frases_primera_compra", rng=AZAR)
        return t

    def vender_animal(self, ident):
        sp = especie(ident)
        r = self.st().rebano.get(ident) if sp else None
        if sp is None or not r or int(r.get("adultos", 0) or 0) < 1:
            return tr("No tienes {especie} para vender.").format(especie=sp["nombre"] if sp else "")
        precio = int(round(_num(sp, "precio") * AJ("venta_vivo_pct") / 100.0))
        r["adultos"] = int(r.get("adultos", 0) or 0) - 1
        if r["adultos"] <= 0 and not r.get("crias"):
            self.st().rebano.pop(ident, None)
        contenido.ingreso(self.p, "vida", precio)
        self.p.dar_dinero(precio)
        self.st().stats = dict(self.st().stats or {})
        self.st().stats["vendidos"] = int(self.st().stats.get("vendidos", 0)) + 1
        return AJ.frase("frases_venta_animal", rng=AZAR, especie=sp["singular"], euros=euros(precio))

    def comprar_pienso(self, sacos=1):
        if not self.tiene_granja():
            return AJ.frase("frases_sin_granja")
        sacos = max(1, int(sacos))
        coste = AJ.entero("precio_pienso") * sacos
        if not self.p.pagar(coste):
            return ""
        st = self.st()
        st.pienso = round(float(st.pienso or 0) + AJ.entero("raciones_saco") * sacos, 2)
        return AJ.frase("frases_compra_pienso", rng=AZAR, n=AJ.entero("raciones_saco") * sacos, euros=euros(coste))

    def vender_productos(self):
        st = self.st()
        piezas = []
        for sp in ESPECIES:
            n = float(st.productos.get(sp["id"], 0) or 0)
            if n > 0 and sp.get("producto"):
                piezas.append(tr("{n} {p}").format(n=_cant(n), p=sp.get("producto_nombre") or sp["producto"]))
        if not piezas:
            return tr("No hay productos del ganado para vender.")
        total = int(round(self.valor_productos()))
        st.productos = {}
        st.calidad = {}
        contenido.ingreso(self.p, "vida", total)
        self.p.dar_dinero(total)
        st.stats = dict(st.stats or {})
        st.stats["productos_vendidos"] = float(st.stats.get("productos_vendidos", 0) or 0) + total
        return AJ.frase("frases_venta_productos", rng=AZAR, lista=", ".join(piezas), euros=euros(total))

    def sacrificar(self, ident):
        sp = especie(ident)
        r = self.st().rebano.get(ident) if sp else None
        if sp is None or not r or int(r.get("adultos", 0) or 0) < 1:
            return tr("No tienes {especie} para sacrificar.").format(especie=sp["nombre"] if sp else "")
        adultos = int(r.get("adultos", 0) or 0) - 1
        r["adultos"] = adultos
        if adultos <= 0 and not r.get("crias"):
            self.st().rebano.pop(ident, None)
        salud = max(0.0, min(100.0, float(r.get("salud", 100))))
        kg = round(_num(sp, "carne_kg") * (0.6 + 0.4 * salud / 100.0), 1)
        st = self.st()
        st.carne = dict(st.carne or {})
        st.carne[ident] = round(float(st.carne.get(ident, 0) or 0) + kg, 1)
        despojos = round(kg * AJ("despojos_pct") / 100.0, 1)
        if despojos > 0:
            st.despojos = dict(st.despojos or {})
            st.despojos[ident] = round(float(st.despojos.get(ident, 0) or 0) + despojos, 1)
        st.stats = dict(st.stats or {})
        st.stats["sacrificados"] = int(st.stats.get("sacrificados", 0)) + 1
        self.p.son(str(sp.get("sonido") or "vaca"), vol=0.4)
        return AJ.frase("frases_sacrificio", rng=AZAR, especie=sp["singular"], kg=_cant(kg))

    def vender_carne(self):
        st = self.st()
        piezas = [tr("{kg} kilos de {especie}").format(kg=_cant(st.carne.get(sp["id"], 0)), especie=sp["singular"])
                  for sp in ESPECIES if float(st.carne.get(sp["id"], 0) or 0) > 0]
        if not piezas:
            return tr("No hay carne en el almacén para vender.")
        kg = sum(float(st.carne.get(sp["id"], 0) or 0) for sp in ESPECIES)
        total = int(round(self.valor_carne()))
        st.carne = {}
        contenido.ingreso(self.p, "vida", total)
        self.p.dar_dinero(total)
        st.stats = dict(st.stats or {})
        st.stats["carne_vendida"] = float(st.stats.get("carne_vendida", 0) or 0) + total
        return AJ.frase("frases_venta_carne", rng=AZAR, kg=_cant(kg), euros=euros(total))

    def vender_estiercol(self):
        st = self.st()
        sacos = int(float(st.estiercol or 0) // AJ.entero("estiercol_saco"))
        if sacos <= 0:
            return tr("No tienes bastante estiércol para llenar un saco.")
        st.estiercol = round(float(st.estiercol or 0) - sacos * AJ.entero("estiercol_saco"), 2)
        total = sacos * AJ.entero("estiercol_precio")
        contenido.ingreso(self.p, "vida", total)
        self.p.dar_dinero(total)
        return AJ.frase("frases_venta_estiercol", rng=AZAR, n=sacos, euros=euros(total))

    def vender_despojos(self):
        st = self.st()
        piezas = [tr("{kg} kilos de {especie}").format(kg=_cant((st.despojos or {}).get(sp["id"], 0)),
                                                       especie=sp["singular"])
                  for sp in ESPECIES if float((st.despojos or {}).get(sp["id"], 0) or 0) > 0]
        if not piezas:
            return tr("No hay despojos en el almacén para vender.")
        kg = sum(float((st.despojos or {}).get(sp["id"], 0) or 0) for sp in ESPECIES)
        total = int(round(self.valor_despojos()))
        st.despojos = {}
        contenido.ingreso(self.p, "vida", total)
        self.p.dar_dinero(total)
        st.stats = dict(st.stats or {})
        st.stats["despojos_vendidos"] = float(st.stats.get("despojos_vendidos", 0) or 0) + total
        return AJ.frase("frases_venta_despojos", rng=AZAR, kg=_cant(kg), euros=euros(total))

    def vacunar(self):
        """Vacuna a todo el rebaño: unos días sin brotes nuevos."""
        st = self.st()
        total = self.total_animales()
        if total <= 0:
            return tr("No hay animales que vacunar.")
        coste = AJ.entero("vacuna_precio") * total
        if not self.p.pagar(coste):
            return ""
        vacuna = dict(st.vacuna or {})
        for ident, r in st.rebano.items():
            if isinstance(r, dict) and (int(r.get("adultos", 0) or 0) > 0 or r.get("crias")):
                vacuna[ident] = AJ.entero("vacuna_dias")
        st.vacuna = vacuna
        return AJ.frase("frases_vacuna", rng=AZAR, n=total, euros=euros(coste), dias=AJ.entero("vacuna_dias"))

    def cuarentena(self):
        """Pone o levanta la cuarentena: sin brotes nuevos, pero se produce algo menos."""
        st = self.st()
        st.cuarentena = not bool(st.cuarentena)
        return AJ.frase("frases_cuarentena_on" if st.cuarentena else "frases_cuarentena_off", rng=AZAR)

    def curar(self):
        st = self.st()
        enfermos = [r for r in st.rebano.values() if isinstance(r, dict)
                    and (int(r.get("enfermo", 0) or 0) > 0 or float(r.get("salud", 100)) < 55)]
        if not self.total_animales():
            return tr("No hay animales que curar.")
        if not enfermos:
            return tr("Todos los animales están sanos.")
        coste = AJ.entero("vet_precio")
        if not self.p.pagar(coste):
            return ""
        for r in st.rebano.values():
            if not isinstance(r, dict):
                continue
            r["enfermo"] = 0
            r["salud"] = round(min(100.0, float(r.get("salud", 100)) + AJ("vet_salud")), 2)
            r["hambre"] = min(float(r.get("hambre", 0)), 50.0)
        st.brotes = {}
        return AJ.frase("frases_curado", rng=AZAR, euros=euros(coste))

    def parcela_abonable(self):
        """¿Hay parcela alquilada, sitio para más abono y estiércol bastante?"""
        if not self.si() or not self.tiene_granja():
            return False
        try:
            if not self.p.parcela_tiene():
                return False
            pa = self.p.parcela()
        except (AttributeError, TypeError):
            return False
        return (int(pa.get("abono", 0) or 0) < TM.AJ.entero("parcela_abono_max")
                and float(self.st().estiercol or 0) >= TM.AJ.entero("parcela_abono_estiercol"))

    def abonar_parcela(self):
        """Lleva estiércol del ganado a la parcela alquilada: la próxima cosecha da más kilos."""
        if not self.parcela_abonable():
            if self.tiene_granja() and getattr(self.p, "parcela_tiene", lambda: False)():
                if float(self.st().estiercol or 0) < TM.AJ.entero("parcela_abono_estiercol"):
                    return tr("No tienes estiércol bastante: hacen falta {n} unidades.").format(n=TM.AJ.entero("parcela_abono_estiercol"))
                return tr("La parcela ya tiene el abono máximo.")
            return tr("No tienes parcela alquilada que abonar.")
        pa = self.p.parcela()
        coste = TM.AJ.entero("parcela_abono_estiercol")
        self.st().estiercol = round(float(self.st().estiercol or 0) - coste, 2)
        pa["abono"] = int(pa.get("abono", 0) or 0) + 1
        if hasattr(self.p, "pasar_horas"):
            self.p.pasar_horas(TM.AJ("parcela_abono_horas"))
        self.p.son("saco_cargar", cat="interfaz")
        return tr("Esparces el estiércol por la parcela. Abono {n} de {max}: la cosecha dará un {p} por ciento más.").format(
            n=pa["abono"], max=TM.AJ.entero("parcela_abono_max"), p=int(TM.AJ("parcela_abono_rendimiento") * pa["abono"]))

    # ------------------------------------------------------------------ menús
    def opciones_movil(self, Opcion_):
        if not self.si() or not self.tiene_granja():
            return []
        return [Opcion_(tr("La granja: ganado y existencias"), self.menu,
                        ayuda=tr("Comprar animales y pienso, ver cómo está el rebaño, sacrificar y vender productos, carne y estiércol."))]

    def opciones_lugar(self, l):
        if not self.si() or not self.tiene_granja() or l is None:
            return []
        if TM.campo_de(l) is None:
            return []
        return [Opcion(tr("Ganado y pienso de la cooperativa"), self.menu,
                       ayuda=tr("Comprar animales y pienso, y vender lo que produce la granja."))]

    def menu(self):
        p, st = self.p, self.st()
        app = p.app

        def decir(fn):
            def f():
                t = fn()
                if t:
                    app.decir(t, True)
                m.refrescar(False)
            return f

        def submenu(titulo, crear):
            def abrir():
                def volver():
                    app.cerrar(sm)
                    m.refrescar(False)

                def hacer(fn):
                    def f():
                        t = fn()
                        if t:
                            app.decir(t, True)
                        volver()
                    return f
                sm = Menu(app, titulo, crear(volver, hacer) + [Opcion(tr("Volver"), volver)])
                app.abrir(sm)
            return abrir

        def comprar_ops(volver, hacer):
            return [Opcion(tr("{nombre}: {euros}").format(nombre=sp["nombre"], euros=euros(int(round(_num(sp, "precio"))))),
                           hacer((lambda s=sp["id"]: self.comprar_animal(s))),
                           ayuda=tr("Compra un adulto. Necesita {n} raciones de pienso al día y deja {p} cuando está sano.").format(
                               n=_cant(_num(sp, "pienso")), p=sp.get("producto_nombre") or tr("carne al sacrificarlo")))
                    for sp in ESPECIES]

        def vender_ops(volver, hacer):
            return [Opcion(tr("{nombre}: {n} disponibles, {euros}").format(
                               nombre=sp["nombre"], n=int((st.rebano.get(sp["id"]) or {}).get("adultos", 0) or 0),
                               euros=euros(int(round(_num(sp, "precio") * AJ("venta_vivo_pct") / 100.0)))),
                           hacer((lambda s=sp["id"]: self.vender_animal(s))),
                           ayuda=tr("Vende un adulto por el {p} por ciento de lo que cuesta.").format(p=int(AJ("venta_vivo_pct"))))
                    for sp in ESPECIES if int((st.rebano.get(sp["id"]) or {}).get("adultos", 0) or 0) > 0]

        def sacrificar_ops(volver, hacer):
            return [Opcion(tr("{nombre}: {kg} kilos de carne").format(
                               nombre=sp["nombre"], kg=_cant(_num(sp, "carne_kg"))),
                           hacer((lambda s=sp["id"]: self.sacrificar(s))),
                           ayuda=tr("Sacrifica un adulto. La carne se guarda en el almacén para venderla después; si está sano da más kilos."))
                    for sp in ESPECIES if int((st.rebano.get(sp["id"]) or {}).get("adultos", 0) or 0) > 0]

        def ops():
            lista = [Opcion(lambda: self.estado_txt(), ayuda=tr("Cómo está tu rebaño, el pienso, los productos y la carne."))]
            if self.valor_productos() > 0:
                lista.append(Opcion(lambda: tr("Vender los productos: {euros}").format(euros=euros(int(round(self.valor_productos())))),
                                    decir(self.vender_productos), ayuda=tr("Leche, huevos, lana y lo demás que ha dado el ganado estos días.")))
            if self.valor_carne() > 0:
                lista.append(Opcion(lambda: tr("Vender la carne: {euros}").format(euros=euros(int(round(self.valor_carne())))),
                                    decir(self.vender_carne), ayuda=tr("Lo que has guardado al sacrificar animales.")))
            if float(st.estiercol or 0) >= AJ.entero("estiercol_saco"):
                lista.append(Opcion(lambda: tr("Vender estiércol: {n} sacos").format(n=int(float(st.estiercol or 0) // AJ.entero("estiercol_saco"))),
                                    decir(self.vender_estiercol), ayuda=tr("Cada saco paga {euros}. El estiércol también sirve para abonar la parcela.").format(
                                        euros=euros(AJ.entero("estiercol_precio")))))
            if self.valor_despojos() > 0:
                lista.append(Opcion(lambda: tr("Vender los despojos: {euros}").format(euros=euros(int(round(self.valor_despojos())))),
                                    decir(self.vender_despojos), ayuda=tr("Hígado, riñones y lo demás que queda al sacrificar: se paga por kilo, menos que la carne.")))
            lista.append(Opcion(tr("Comprar animales"), submenu(tr("¿Qué compras?"), comprar_ops),
                                ayuda=tr("El mercado de ganado. Los adultos ya producen y se reproducen si hay al menos dos.")))
            if any(int((st.rebano.get(sp["id"]) or {}).get("adultos", 0) or 0) > 0 for sp in ESPECIES):
                lista.append(Opcion(tr("Vender un animal"), submenu(tr("¿Qué vendes?"), vender_ops),
                                    ayuda=tr("Vender un adulto vivo, sin sacrificarlo.")))
                lista.append(Opcion(tr("Sacrificar un animal"), submenu(tr("¿Qué sacrificas?"), sacrificar_ops),
                                    ayuda=tr("La carne va al almacén de la granja. Después se vende desde este menú.")))
            lista.append(Opcion(tr("Comprar un saco de pienso: {n} raciones por {euros}").format(
                                    n=AJ.entero("raciones_saco"), euros=euros(AJ.entero("precio_pienso"))),
                                decir(lambda: self.comprar_pienso(1)),
                                ayuda=tr("Sin pienso, el ganado pasa hambre, enferma y deja de producir.")))
            if self.total_animales():
                lista.append(Opcion(tr("Llamar al veterinario: {euros}").format(euros=euros(AJ.entero("vet_precio"))),
                                    decir(self.curar), ayuda=tr("Cura a los animales enfermos y recupera su salud.")))
                lista.append(Opcion(lambda: tr("Vacunar al ganado: {euros}").format(
                                        euros=euros(AJ.entero("vacuna_precio") * self.total_animales())),
                                    decir(self.vacunar), ayuda=tr("Vacuna a todo el rebaño: {dias} días sin brotes nuevos.").format(
                                        dias=AJ.entero("vacuna_dias"))))
                lista.append(Opcion(lambda: tr("Levantar la cuarentena") if st.cuarentena
                                    else tr("Poner la granja en cuarentena"),
                                    decir(self.cuarentena), ayuda=tr("En cuarentena no entran enfermedades nuevas, pero se produce un {p} por ciento menos.").format(
                                        p=int(round((1.0 - AJ("cuarentena_prod")) * 100)))))
            lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m)))
            return lista
        m = Menu(app, tr("La granja: ganado y existencias"), ops)
        app.abrir(m)
        return m


def opciones(si_no):
    return [si_no("ganaderia", tr("Ganadería en la granja"),
                  tr("Con sí, que es lo de serie, cuando tienes la granja de Villaseca puedes comprar ganado, darle pienso, "
                     "recoger leche, huevos y lana, criar, llamar al veterinario, sacrificar y vender productos, carne y estiércol. "
                     "El ganado come cada día y puede enfermar. Con no, la granja solo da su renta y sus faenas, como antes."),
                  depende="granja")]