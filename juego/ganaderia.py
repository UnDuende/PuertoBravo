"""La ganadería de tu granja de Villaseca: vacas, ovejas, cabras, cerdos, aves de corral y conejos, con su pienso, sus crías
y su salud.

Se apoya en la granja que se compra en Tiempo libre y ciudad (mundo_vida.py). Lo de cada especie (lo que cuesta, lo que
come, lo que da, cuánto dura la preñez y cuánto tarda una cría en hacerse adulta) está en los datos, en evolucion.json
(«especies_ganaderia»), y se edita en el editor; los números y las frases de todo lo demás, en el ajuste «ganaderia».

- El tiempo de la vida del ganado sigue el calendario del juego: la preñez y la madurez van en días y meses de la vida
  real, y se pasan al año del juego (las estaciones de los datos, de los días que digan). Lo que se da cada día (la leche,
  los huevos, el estiércol, el pienso que se come) va por día, como en la realidad.
- Cada día el ganado come pienso del almacén; sin pienso pasa hambre, enferma y deja de dar. Sacarlo a pastar ahorra
  pienso según la estación, pero en el monte hay lobos: el perro pastor (uno de tus perros, perros_guardia.py) los para.
- Lo que da (leche, huevos, lana) se guarda con su calidad hasta venderlo en la cooperativa, que paga más cuanto más
  prestigio tienes en ella (campo_vida.py). La carne, al sacrificar; el estiércol, para abonar la parcela o venderlo.
- El veterinario, las vacunas, la cuarentena, los brotes, el seguro agrario y la ayuda por cabeza de cada temporada. Lo que
  cura el veterinario lleva medicamento: unos días no se vende la leche de esos animales ni se pueden sacrificar (la
  retirada, con su opción).
- Al sacrificar quedan, además de la carne y los despojos, la piel de cada animal y las plumas de las aves; al despiezar,
  el sebo (ganado_aprovecha.py). Todo va a este mismo almacén, j.ganaderia: es el único de lo que sale del ganado.

Para otras partes del juego: existencias(producto) y quitar(producto, cantidad) dan y sacan del almacén la leche, los
huevos y la lana (por su clave o por su grupo: «leche» es toda la leche), el estiércol y el compost, la carne y los
despojos («carne» toda, «carne_cerdo» la de una especie), y las pieles, el sebo y las plumas («piel» todas las pieles,
«piel_vaca» las de vaca): así el obrador hace queso, chorizo, cuero o jabón con lo tuyo. bajas(especie, n, motivo) quita
animales (los lobos, un robo).
En un servidor, con la capacidad «vida»: el dinero se justifica con contenido.ingreso. Subsistema p.sis.ganaderia; el
estado en j.ganaderia (estado_ganaderia.py); su entrada, en el menú de tu granja (menus_granja.py).
"""
import random

from . import contenido, ocio
from . import perros_guardia as PG
from . import mascotas_hogar as H
from . import trabajos_mundo as TM
from .ajustes import Ajustes
from .clima import dias_estacion
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar
from . import campo_lances as L

AJ = Ajustes("ganaderia", {
    # el pienso y el sitio: la granja tiene sus unidades de ganado (una vaca es una; una oveja, 0,15)
    "precio_saco": 14, "kilos_saco": 40, "capacidad_ugm": 20,
    # la salud del ganado
    "hambre_dia": 25, "salud_hambre": 6, "salud_recupera": 4, "salud_min_prod": 35, "cria_salud": 60,
    "enfermo_pct": 2, "enfermo_dias": 3, "enfermo_salud": 12, "enfermo_prod": 0.5,
    "vet_precio": 90, "vet_salud": 25, "vacuna_precio": 6, "vacuna_meses": 6, "cuarentena_prod": 0.9,
    "remedio_cura_pct": 70, "remedio_salud": 10,
    "brote_min": 4, "brotes_pct": 1.5, "brote_contagio": 25, "brote_muerte": 6,
    # la venta
    "estiercol_lote": 1000, "estiercol_precio": 25, "venta_vivo_pct": 70, "precio_var": 10,
    "despojos_pct": 12, "despojos_precio_pct": 35, "calidad_buena": 10, "calidad_excelente": 25,
    # el pastoreo y los lobos
    "pasto_horas": 3, "pasto_salud": 3, "pasto_primavera": 60, "pasto_verano": 35, "pasto_otono": 45, "pasto_invierno": 10,
    "lobos_pct": 5, "lobos_invierno_pct": 200, "lobos_noche_pct": 1.5, "lobos_bajas_max": 2, "lobos_fuerza": 6,
    "perro_precio": 250,
    # el seguro agrario y la ayuda por cabeza
    "seguro_pct": 0.5, "seguro_cubre": 70, "ayuda_ugm": 25,
    # la retirada del medicamento (días de la vida real) y lo que se paga por el sebo y las plumas sin elaborar
    "retirada_leche_dias": 5, "retirada_carne_dias": 28,
    "retirada_remedio_leche_dias": 2, "retirada_remedio_carne_dias": 7, "sebo_precio": 0.4, "plumas_precio": 2,
}, {
    "frases_sin_pienso": [tr("A tu ganado se le ha acabado el pienso: esta noche pasa hambre.")],
    "frases_compra_animal": [tr("Compras {animales} por {euros}. Ya están en tu granja de Villaseca.")],
    "frases_venta_animal": [tr("Vendes {animal} al tratante por {euros}.")],
    "frases_compra_pienso": [tr("Compras pienso: {kilos} kilos por {euros}. Ya está en el almacén de la granja.")],
    "frases_enfermo": [tr("Hay un animal con fiebre entre tus {animales}. Llama al veterinario desde la granja.")],
    "frases_curado": [tr("El veterinario revisa el ganado, cura lo que hay que curar y cobra {euros}.")],
    "frases_remedio_bien": [tr("Les das el remedio de hierbas de tu obrador a tus {animales} enfermos: se les baja la fiebre y vuelven a comer.")],
    "frases_remedio_mal": [tr("Les das el remedio de hierbas de tu obrador a tus {animales} enfermos, pero no les hace efecto. Habrá que llamar al veterinario.")],
    "frases_sacrificio": [tr("Sacrificas {animal} y guardas {carne} en el almacén.")],
    "frases_venta_productos": [tr("La cooperativa te compra {lista} por {euros}.")],
    "frases_venta_carne": [tr("Vendes {kilos} de carne por {euros}.")],
    "frases_venta_estiercol": [tr("Vendes {kilos} de estiércol a un agricultor por {euros}.")],
    "frases_venta_despojos": [tr("Vendes {kilos} de despojos por {euros}.")],
    "frases_muerte": [tr("Ha muerto un animal de tus {animales}: estaba demasiado débil.")],
    "frases_sin_granja": [tr("Primero necesitas una granja: se compra desde el móvil, en Tiempo libre y ciudad.")],
    "frases_primera_compra": [tr("El ganado ya vive en tu granja. Cada día come pienso y deja lo que da en el almacén: vuelve a la cooperativa para venderlo.")],
    "frases_sin_sitio": [tr("No hay sitio en la granja para lo que ha nacido entre tus {animales}: la cooperativa se queda con las crías por {euros}.")],
    "frases_brote": [tr("Un brote de {enfermedad} entre tus {animales}. Llama al veterinario desde la granja.")],
    "frases_muerte_brote": [tr("Ha muerto un animal de tus {animales} por {enfermedad}.")],
    "frases_vacuna": [tr("Vacunas a todo tu ganado por {euros}: queda protegido {dias} días.")],
    "frases_cuarentena_on": [tr("Pones la granja en cuarentena: no entran enfermedades nuevas, pero el ganado da algo menos.")],
    "frases_cuarentena_off": [tr("Levantas la cuarentena: el ganado vuelve a dar lo de siempre.")],
    "frases_pasto": [tr("Pasas {horas} horas con el ganado en el monte. Hoy comerá un {pct} por ciento menos de pienso.")],
    "frases_lobos_ahuyentados": [tr("¡Lobos! Bajan del monte hacia el rebaño, pero {perro} se planta delante, ladra y los ahuyenta.")],
    "frases_lobos_bajas": [tr("¡Lobos! Entran en el rebaño y matan a {bajas} antes de que puedas espantarlos.")],
    "frases_lobos_noche": [tr("Esta noche los lobos han entrado en el cercado de la granja: has perdido {bajas}.")],
    "frases_perro_comprado": [tr("Un pastor de la comarca te vende un cachorro, {nombre}: desde hoy guarda tu ganado.")],
    "frases_perro_pastor": [tr("{nombre} se queda en la granja guardando el ganado.")],
    "frases_seguro_alta": [tr("Aseguras tu ganado: pagas {euros} cada semana y te cubre el {pct} por ciento de lo que pierdas por enfermedad, lobos o robo.")],
    "frases_seguro_baja": [tr("Das de baja el seguro agrario.")],
    "frases_seguro_paga": [tr("El seguro agrario te ingresa {euros} por {motivo}.")],
    "frases_seguro_impago": [tr("No te llega el dinero del banco para la cuota del seguro agrario: te dan de baja.")],
    "frases_ayuda": [tr("La cooperativa tramita tu ayuda de la temporada por el ganado: {euros} por {ugm} unidades de ganado.")],
    "frases_retirada_leche": [tr("Tiras lo que dan tus {animales}: todavía llevan el medicamento. En {dias} días se podrá vender otra vez.")],
    "frases_retirada_carne": [tr("Todavía no puedes sacrificar a tus {animales}: llevan el medicamento y el matadero no los admite hasta dentro de {dias} días.")],
    "frases_retirada": [tr("Lo que se ha tratado lleva medicamento: lo que dan esos animales no se vende en {leche} días y no se pueden sacrificar en {carne}.")],
    "frases_subproductos": [tr("Guardas también {lista}.")],
    "nombres_perro": [tr("Lucero"), tr("Canela"), tr("Trueno"), tr("Nube"), tr("Moro"), tr("Chispa"), tr("Linda"), tr("Tizón")],
}, cero=("enfermo_pct", "precio_var", "brotes_pct", "brote_contagio", "brote_muerte", "lobos_pct", "lobos_noche_pct", "pasto_invierno",
         "pasto_verano", "pasto_otono", "pasto_primavera", "calidad_buena", "calidad_excelente", "despojos_pct", "ayuda_ugm", "seguro_pct",
         "retirada_leche_dias", "retirada_carne_dias", "retirada_remedio_leche_dias", "retirada_remedio_carne_dias", "sebo_precio",
         "plumas_precio", "remedio_salud"))

AZAR = random.Random()                 # sus tiradas no tocan el azar del resto del juego
ESPECIES = []                          # las especies de los datos (y de los mods): se llenan en configurar()
ENFERMEDADES = []                      # los brotes que pueden caer sobre el ganado (evolucion.json)
PUESTO_GRANJA = {"tipo": "granja", "id": "granja"}      # el sitio que guarda el perro pastor (perros_guardia.py)
MOTIVOS = ("enfermedad", "lobos", "robo")               # lo que cubre el seguro agrario


def configurar(datos):
    """Las especies de ganado y sus enfermedades, de los datos (evolucion.json) y de los mods que las traigan."""
    ESPECIES[:] = [dict(e) for e in datos.get("especies_ganaderia", []) if isinstance(e, dict) and e.get("id") and e.get("nombre")]
    ENFERMEDADES[:] = [dict(e) for e in datos.get("enfermedades_ganado", []) if isinstance(e, dict) and e.get("id") and e.get("nombre")]


def especie(ident):
    return next((e for e in ESPECIES if e.get("id") == ident), None)


def enfermedad(ident):
    return next((e for e in ENFERMEDADES if e.get("id") == ident), None)


def num(d, k, serie=0.0):
    """Un número de una ficha de los datos; lo que falte o venga mal vale lo de serie."""
    try:
        v = d.get(k)
        return float(serie if v is None or v == "" else v)
    except (TypeError, ValueError):
        return float(serie)


def cifra(n):
    """Una cantidad para decirla: entera si lo es, con un decimal si no."""
    n = float(n or 0)
    return str(int(round(n))) if abs(n - round(n)) < 0.05 else f"{n:.1f}"


def es_de(sp, producto):
    """¿Lo que da la especie es ese producto o uno de su grupo? «leche_cabra» es del grupo «leche»."""
    suyo = str(sp.get("producto") or "")
    return bool(suyo) and (suyo == producto or suyo.startswith(str(producto) + "_"))


def cuantos(sp, n, uno="uno", varios="varios"):
    """«una vaca» o «3 vacas», con las palabras de la ficha de la especie (cada idioma las ordena a su manera)."""
    n = int(n)
    return str(sp.get(uno) or sp.get("nombre", "")) if n == 1 else str(sp.get(varios) or "{n}").replace("{n}", str(n))


def producto_txt(sp, n):
    """«1 litro de leche» o «12 litros de leche», de la ficha de la especie."""
    if abs(float(n) - 1) < 0.05:
        return str(sp.get("producto_uno") or "")
    return str(sp.get("producto_varios") or "").replace("{n}", cifra(n))


def kilos(n, que=None):
    """«1 kilo de carne de vaca» o «230 kilos de carne de vaca»; sin `que`, solo los kilos."""
    if que is None:
        return tr("1 kilo") if abs(float(n) - 1) < 0.05 else tr("{n} kilos").format(n=cifra(n))
    return (tr("1 kilo de {que}") if abs(float(n) - 1) < 0.05 else tr("{n} kilos de {que}")).format(n=cifra(n), que=que)


def dias_ano():
    """Los días que tiene el año del juego: las estaciones de los datos por los días de cada una (ocio.estacion)."""
    return max(4, len(ocio.AJ.lista("estaciones") or ["otoño"]) * max(1, dias_estacion() or ocio.AJ.entero("caza_dias_estacion")))


def dias_juego(dias_reales):
    """Lo que dura en el juego algo que en la vida real dura esos días, según cuánto dura aquí un año."""
    return max(1, int(round(float(dias_reales) * dias_ano() / 365.0)))


def estacion_clave(p):
    """La estación de ahora, tal como va en los datos y en las claves de pasto (otoño se escribe sin eñe en la clave)."""
    return TM.estacion(p)


@registrar
class Ganaderia(Subsistema):
    nombre = "ganaderia"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    # ------------------------------------------------------------------ cuándo vale
    def si(self):
        return bool(self.p.cfg["ganaderia"]) and bool(self.p.cfg["granja"]) and contenido.permite(self.p, "ganaderia")

    def st(self):
        return self.j.ganaderia

    def tiene_granja(self):
        return bool(self.j.mundo_vida.granja)

    def activa(self):
        """¿Hay ganadería ahora? La opción encendida, la granja comprada y, en un servidor, la capacidad «vida»."""
        return self.si() and self.tiene_granja()

    def _aviso(self, t, sonido=None):
        if not t:
            return
        if sonido:
            self.p.son(sonido, vol=0.6)
        self.p.sis.movil.notificar(t)
        self.p.decir(t)

    def _cobrar(self, n):
        """Dinero que entra por la ganadería: se justifica en un servidor y se cobra en mano."""
        n = int(round(n))
        if n > 0:
            contenido.ingreso(self.p, "vida", n)
            self.p.dar_dinero(n)
        return n

    def _ingresar(self, n):
        """Lo que llega al banco (el seguro, las ayudas, las crías que se queda la cooperativa)."""
        n = int(round(n))
        if n > 0:
            contenido.ingreso(self.p, "vida", n)
            self.j.banco += n
        return n

    def _stat(self, k, n=1):
        st = self.st()
        st.stats = dict(st.stats or {})
        st.stats[k] = round(float(st.stats.get(k, 0) or 0) + n, 2)

    # ------------------------------------------------------------------ rebaño y existencias
    def _entrada(self, ident):
        st = self.st()
        r = st.rebano.get(ident)
        if not isinstance(r, dict):
            r = {}
            st.rebano[ident] = r
        for k, v in (("adultos", 0), ("crias", []), ("gestantes", []), ("salud", 100.0), ("hambre", 0.0), ("enfermo", 0)):
            r.setdefault(k, list(v) if isinstance(v, list) else v)
        return r

    def adultos(self, ident):
        return int((self.st().rebano.get(ident) or {}).get("adultos", 0) or 0)

    def total_animales(self):
        return sum(int(r.get("adultos", 0) or 0) + len(r.get("crias") or []) for r in self.st().rebano.values() if isinstance(r, dict))

    def ugm(self, rebano=None):
        """Las unidades de ganado que ocupa el rebaño: cada adulto lo que diga su especie, y una cría la mitad."""
        rebano = self.st().rebano if rebano is None else rebano
        total = 0.0
        for ident, r in rebano.items():
            sp = especie(ident)
            if sp and isinstance(r, dict):
                total += num(sp, "ugm", 1.0) * (int(r.get("adultos", 0) or 0) + 0.5 * len(r.get("crias") or []))
        return total

    def caben(self, ident, n=1):
        sp = especie(ident)
        return sp is not None and self.ugm() + num(sp, "ugm", 1.0) * n <= AJ("capacidad_ugm") + 1e-6

    def precio_hoy(self, base, clave):
        """Un poco arriba o abajo cada día (el mismo todo el día), y más con el prestigio que tienes en la cooperativa."""
        var = AJ("precio_var") / 100.0
        r = random.Random(int(self.p.dia) * 7919 + sum(ord(c) for c in str(clave)))
        return float(base) * (1.0 + r.uniform(-var, var)) * (1.0 + self.p.sis.campo_vida.bono_precio() / 100.0)

    def valor_productos(self):
        """Lo que pagarían hoy por la leche, los huevos y la lana, con su grado de calidad."""
        st, total = self.st(), 0.0
        for sp in ESPECIES:
            n = float(st.productos.get(sp["id"], 0) or 0)
            if n > 0 and sp.get("producto"):
                base = self.precio_hoy(num(sp, "producto_precio"), "prod_" + sp["id"])
                c = (st.calidad or {}).get(sp["id"]) or {}
                ex = min(n, max(0.0, float(c.get("excelente", 0) or 0)))
                buena = min(max(0.0, n - ex), max(0.0, float(c.get("buena", 0) or 0)))
                total += base * (n + buena * AJ("calidad_buena") / 100.0 + ex * AJ("calidad_excelente") / 100.0)
        return total

    def valor_carne(self):
        """Lo que pagan hoy por la carne de la cámara; la que ya está despiezada en cortes, más (ganado_aprovecha.py)."""
        st, extra = self.st(), self.p.sis.ganado_aprovecha.extra_despiece() / 100.0
        total = 0.0
        for sp in ESPECIES:
            kg = float(st.carne.get(sp["id"], 0) or 0)
            cortes = min(kg, float((st.despiezada or {}).get(sp["id"], 0) or 0))
            total += (kg + cortes * extra) * self.precio_hoy(num(sp, "carne_precio"), "carne_" + sp["id"])
        return total

    def valor_despojos(self):
        return sum(float((self.st().despojos or {}).get(sp["id"], 0) or 0) * self.precio_hoy(num(sp, "carne_precio"), "carne_" + sp["id"])
                   * AJ("despojos_precio_pct") / 100.0 for sp in ESPECIES)

    def valor_rebano(self):
        """Lo que vale tu ganado a precio de compra: sobre esto se calcula el seguro."""
        return sum(num(especie(i), "precio") * (int(r.get("adultos", 0) or 0) + 0.5 * len(r.get("crias") or []))
                   for i, r in self.st().rebano.items() if especie(i) and isinstance(r, dict))

    def existencias(self, producto, exacto=False):
        """Cuánto tienes en el almacén de un producto: lo que da el ganado («leche», «leche_cabra», «huevos», «lana»...),
        «estiercol» y «compost» (kilos), la carne y los despojos de la cámara («carne», «carne_cerdo», «despojos»...) y lo
        que queda al sacrificar y despiezar («piel», «piel_vaca», «sebo», «plumas»). Un grupo suma los suyos: «leche» es toda
        la leche (la de vaca y la de cabra, «leche_cabra»), y el obrador hace queso y mantequilla con las dos.
        Con exacto=True, «leche» es solo la de vaca y «leche_cabra» solo la de cabra (para la cesta de la granja)."""
        st = self.st()
        if producto in ("estiercol", "compost"):      # el montón de la granja: el compost también lo hacen las sobras de tus cocinas (despensa_campo.py)
            return float(getattr(st, producto) or 0) if self.tiene_granja() else 0.0
        if not self.activa():
            return 0.0
        if any(es_de(sp, producto) for sp in ESPECIES):
            return sum(float(st.productos.get(sp["id"], 0) or 0) for sp in ESPECIES
                       if (str(sp.get("producto") or "") == producto if exacto else es_de(sp, producto)))
        mapa = self._mapa(producto)
        if mapa is not None:
            return sum(float(v or 0) for k, v in mapa.items() if self._de_mapa(producto, k))
        return sum(float(v or 0) for k, v in (st.subproductos or {}).items() if k == producto or str(k).startswith(producto + "_"))

    def _mapa(self, producto):
        """La carne o los despojos de la cámara, si el producto es de ellos («carne», «carne_cerdo»...); si no, None."""
        grupo = str(producto).split("_", 1)[0]
        return {"carne": self.st().carne, "despojos": self.st().despojos}.get(grupo) if grupo in ("carne", "despojos") else None

    @staticmethod
    def _de_mapa(producto, especie_id):
        """¿Entra la carne (o los despojos) de esa especie en lo que se pide? «carne» toda; «carne_cerdo», la del cerdo."""
        _, _, ident = str(producto).partition("_")
        return not ident or ident == especie_id

    def _quitar_de(self, mapa, producto, cantidad):
        """Saca de un {clave: cantidad} lo que entra en el producto, hasta la cantidad. Devuelve (mapa nuevo, lo sacado)."""
        mapa, sale = dict(mapa or {}), 0.0
        for k in list(mapa):
            if sale >= cantidad - 1e-9:
                break
            toma = min(float(mapa[k] or 0), cantidad - sale)
            if toma <= 0:
                continue
            mapa[k] = round(float(mapa[k]) - toma, 2)
            if mapa[k] <= 0:
                mapa.pop(k)
            sale += toma
        return mapa, round(sale, 2)

    def quitar(self, producto, cantidad, exacto=False):
        """Saca del almacén hasta esa cantidad de un producto, lo mejor primero, y devuelve cuánto ha sacado de verdad."""
        st = self.st()
        cantidad = max(0.0, float(cantidad))
        if producto in ("estiercol", "compost"):
            sale = min(cantidad, float(getattr(st, producto) or 0))
            setattr(st, producto, round(float(getattr(st, producto) or 0) - sale, 2))
            return sale
        if not any(es_de(sp, producto) for sp in ESPECIES):
            mapa = self._mapa(producto)
            if mapa is not None:
                suyo = {k: v for k, v in mapa.items() if self._de_mapa(producto, k)}
                resto, sale = self._quitar_de(suyo, producto, cantidad)
                nuevo = dict({k: v for k, v in mapa.items() if k not in suyo}, **resto)
                if mapa is st.carne:
                    st.carne = nuevo
                    st.despiezada = {k: min(float(v or 0), float(nuevo.get(k, 0) or 0)) for k, v in (st.despiezada or {}).items() if nuevo.get(k)}
                else:
                    st.despojos = nuevo
                return sale
            subs = dict(st.subproductos or {})
            suyo = {k: v for k, v in subs.items() if k == producto or str(k).startswith(producto + "_")}
            resto, sale = self._quitar_de(suyo, producto, cantidad)
            st.subproductos = dict({k: v for k, v in subs.items() if k not in suyo}, **resto)
            return sale
        sale = 0.0
        productos, calidades = dict(st.productos or {}), dict(st.calidad or {})
        for sp in ESPECIES:
            vale = (str(sp.get("producto") or "") == producto) if exacto else es_de(sp, producto)
            if not vale or sale >= cantidad:
                continue
            hay = float(productos.get(sp["id"], 0) or 0)
            toma = min(hay, cantidad - sale)
            if toma <= 0:
                continue
            productos[sp["id"]] = round(hay - toma, 2)
            c = dict(calidades.get(sp["id"]) or {})
            resto = toma
            for g in ("excelente", "buena"):
                q = min(resto, float(c.get(g, 0) or 0))
                c[g] = round(float(c.get(g, 0) or 0) - q, 2)
                resto -= q
            calidades[sp["id"]] = c
            sale += toma
        st.productos, st.calidad = productos, calidades
        return round(sale, 2)

    def carne_kg(self, ident):
        """Kilos de carne de una especie que hay en la cámara, de lo sacrificado (para la cesta de la granja)."""
        return self.existencias("carne_" + str(ident))

    def quitar_carne(self, ident, kg):
        """Saca de la cámara hasta esos kilos de carne de una especie (y de lo despiezado) y devuelve los que ha sacado."""
        return round(self.quitar("carne_" + str(ident), kg), 1)

    def calidad_media(self, ident):
        """De 0 a 100: lo sano y bien comido que está el ganado de esa especie (para el concurso agropecuario)."""
        r = self.st().rebano.get(ident) or {}
        if not int(r.get("adultos", 0) or 0):
            return 0.0
        return max(0.0, min(100.0, float(r.get("salud", 100)) - float(r.get("hambre", 0)) / 2.0 - (20.0 if r.get("enfermo") else 0.0)))

    # ------------------------------------------------------------------ el perro pastor
    def perros_pastores(self):
        """Tus perros que guardan la granja y pueden trabajar hoy (ni enfermos, ni heridos, ni con hambre)."""
        if not H.activo(self.p):
            return []
        return [f for f in PG.lista(self.p) if (f.get("puesto") or {}).get("tipo") == "granja" and PG.puede_guardar(f)]

    def perro_pastor_txt(self):
        perros = self.perros_pastores()
        return H.nombres_y([f["nombre"] for f in perros]) if perros else ""

    def fuerza_perros(self):
        """Lo que pesan tus perros pastores contra los lobos o los cuatreros: la fuerza de su raza y lo adiestrados que están."""
        return sum(float(PG.raza_de(f).get("fuerza", 5) or 5) / 5.0 + float(f.get("adiestra", 0) or 0) / 100.0 for f in self.perros_pastores())

    def comprar_perro(self, azar=AZAR):
        """Un cachorro de pastor de la comarca, que se queda en la granja guardando el ganado. Cuenta como uno de tus perros."""
        if not H.activo(self.p):
            return tr("Con la opción Más cosas con tu perro apagada no puedes tener perros en la granja.")
        if not PG.cabe_otro(self.p):
            return tr("Ya tienes todos los perros que permite la opción Cuántos perros puedes tener. Puedes mandar a la granja uno de los tuyos.")
        if not self.p.pagar(AJ.entero("perro_precio")):
            return ""
        razas = [r for r in ("border_collie", "mastin", "pastor_aleman") if any(x["id"] == r for x in PG.perros.RAZAS)] or [PG.perros.RAZAS[0]["id"]]
        nombre = azar.choice(AJ.lista("nombres_perro") or [tr("Lucero")])
        PG.lista(self.p).append(PG.nuevo(nombre, azar.choice(razas), azar.choice(("h", "m")), PUESTO_GRANJA))
        self.p.son("ladrido", vol=0.6)
        return AJ.frase("frases_perro_comprado", rng=azar, nombre=nombre)

    def mandar_perro(self, f):
        """Uno de tus perros pasa a guardar el ganado de la granja."""
        f["puesto"] = dict(PUESTO_GRANJA)
        self.p.son("ladrido", vol=0.5)
        return AJ.frase("frases_perro_pastor", nombre=f["nombre"])

    # ------------------------------------------------------------------ el pastoreo y los lobos
    def pasto_pct(self):
        """Lo que ahorra en pienso sacar hoy el ganado a pastar, según la estación."""
        clave = {"primavera": "pasto_primavera", "verano": "pasto_verano", "otoño": "pasto_otono", "invierno": "pasto_invierno"}.get(estacion_clave(self.p))
        return max(0.0, min(100.0, AJ(clave))) if clave else 0.0

    def pastorea(self, ident):
        sp = especie(ident)
        return bool(sp and sp.get("pasta")) and self.adultos(ident) > 0

    def pastar(self, azar=AZAR):
        """Sacar a pastar al ganado que pasta: unas horas, sube la salud y ahorra pienso hoy. En el monte puede haber lobos."""
        st = self.st()
        if not any(self.pastorea(sp["id"]) for sp in ESPECIES):
            return tr("No tienes ganado que salga a pastar: las vacas, las ovejas y las cabras pastan; los cerdos y las gallinas, no.")
        if int(st.pasto) == int(self.p.dia):
            return tr("Hoy ya has sacado el ganado al monte.")
        st.pasto = int(self.p.dia)
        L.horas(self.p, AJ("pasto_horas"))
        self.p.son("tm_cencerro", vol=0.6)
        for sp in ESPECIES:
            if self.pastorea(sp["id"]):
                r = self._entrada(sp["id"])
                r["salud"] = round(min(100.0, float(r.get("salud", 100)) + AJ("pasto_salud")), 2)
        self._stat("pastoreos")
        t = AJ.frase("frases_pasto", rng=azar, horas=cifra(AJ("pasto_horas")), pct=int(self.pasto_pct()))
        lobos = self._lobos(azar, AJ("lobos_pct") * (AJ("lobos_invierno_pct") / 100.0 if estacion_clave(self.p) == "invierno" else 1.0))
        riesgo = self.p.sis.riesgos_campo.al_trabajar("pastar", horas=AJ("pasto_horas"))      # el sol y las garrapatas del monte (riesgos_campo.py)
        return " ".join(x for x in (t, lobos, riesgo) if x)

    def _lobos(self, azar, pct, noche=False):
        """¿Bajan los lobos? Si bajan y hay perro pastor, lo intenta; si no puede, se llevan algún animal de los que pastan."""
        if azar.random() * 100 >= pct:
            return ""
        presas = [sp for sp in ESPECIES if self.pastorea(sp["id"])]
        if not presas:
            return ""
        perros = self.perros_pastores()
        if perros and azar.random() * 100 < max(10.0, min(95.0, 40.0 + (self.fuerza_perros() - AJ("lobos_fuerza") / 3.0) * 25.0)):
            self.p.son("lobo_aullido", vol=0.6)
            self.p.son("ladrido", vol=0.8)
            self._stat("lobos_ahuyentados")
            return AJ.frase("frases_lobos_ahuyentados", rng=azar, perro=self.perro_pastor_txt())
        sp = min(presas, key=lambda s: num(s, "ugm", 1.0))           # van a por lo más pequeño
        n = min(self.adultos(sp["id"]), 1 + int(azar.random() * max(1, AJ.entero("lobos_bajas_max"))))
        self.bajas(sp["id"], n, "lobos")
        self.p.son("lobo_aullido", vol=0.7)
        self.p.son("mordisco", vol=0.7)
        return AJ.frase("frases_lobos_noche" if noche else "frases_lobos_bajas", rng=azar, bajas=cuantos(sp, n))

    def bajas(self, ident, n, motivo):
        """Quita `n` adultos de una especie (lobos, enfermedad, robo) y, si tienes el seguro, te paga su parte."""
        r = self.st().rebano.get(ident)
        sp = especie(ident)
        if not isinstance(r, dict) or sp is None:
            return 0
        n = max(0, min(int(n), int(r.get("adultos", 0) or 0)))
        if not n:
            return 0
        r["adultos"] = int(r["adultos"]) - n
        if r["adultos"] <= 0 and not r.get("crias"):
            self.st().rebano.pop(ident, None)
            self._limpia_especie(ident)
        self._stat("bajas_" + motivo, n)
        self.indemnizar(num(sp, "precio") * n, motivo)
        return n

    # ------------------------------------------------------------------ la retirada del medicamento
    def con_retirada(self):
        return bool(self.p.cfg["retirada_veterinaria"])

    def retirada(self, ident, cual):
        """Días que les quedan a los animales de esa especie sin poder vender la leche (cual 0) o sin poder sacrificarlos (1)."""
        r = (self.st().retirada or {}).get(ident)
        if not self.con_retirada() or not isinstance(r, list) or len(r) < 2:
            return 0
        return max(0, int(r[cual] or 0) - int(self.p.dia) + 1)

    def _medicar(self, idents, remedio=False):
        """El veterinario (o el remedio de hierbas, con remedio=True) ha medicado a esas especies: empieza su retirada, la de
        cada uno con sus días de la vida real en los datos. Devuelve la frase que lo dice, o nada."""
        if not self.con_retirada() or not idents:
            return ""
        pre = "retirada_remedio_" if remedio else "retirada_"
        leche, carne = (dias_juego(AJ(pre + k + "_dias")) if AJ(pre + k + "_dias") > 0 else 0 for k in ("leche", "carne"))
        if not leche and not carne:
            return ""
        hoy = int(self.p.dia)
        viejo = self.st().retirada or {}
        def fin(i, k, d):          # una retirada nueva no acorta la que ya había
            antes = viejo.get(i) if isinstance(viejo.get(i), list) and len(viejo.get(i)) >= 2 else [-1, -1]
            return max(int(antes[k] or -1), hoy + d - 1 if d else -1)
        self.st().retirada = dict(viejo, **{i: [fin(i, 0, leche), fin(i, 1, carne)] for i in idents})
        return AJ.frase("frases_retirada", leche=leche, carne=carne)

    # ------------------------------------------------------------------ el seguro agrario y la ayuda por cabeza
    def asegurado(self):
        return bool(self.st().seguro)

    def cuota_seguro(self):
        return max(1, int(round(self.valor_rebano() * AJ("seguro_pct") / 100.0)))

    def seguro(self):
        """Dar de alta o de baja el seguro agrario del ganado."""
        st = self.st()
        if st.seguro:
            st.seguro = False
            return AJ.frase("frases_seguro_baja")
        if not self.total_animales():
            return tr("No tienes ganado que asegurar.")
        if not self.p.pagar(self.cuota_seguro()):
            return ""
        st.seguro = True
        st.seguro_dia = int(self.p.dia)
        self.p.son("sello_documentos", cat="interfaz")
        return AJ.frase("frases_seguro_alta", euros=euros(self.cuota_seguro()), pct=AJ.entero("seguro_cubre"))

    def indemnizar(self, valor, motivo):
        """Si tienes el seguro, te paga su parte de una pérdida de verdad. Devuelve lo pagado."""
        if not self.asegurado() or motivo not in MOTIVOS:
            return 0
        n = self._ingresar(valor * AJ("seguro_cubre") / 100.0)
        if n:
            self._stat("seguro_cobrado", n)
            self._aviso(AJ.frase("frases_seguro_paga", euros=euros(n), motivo=self.motivo_txt(motivo)))
        return n

    def motivo_txt(self, motivo):
        return {"enfermedad": tr("los animales muertos por enfermedad"), "lobos": tr("lo que han matado los lobos"),
                "robo": tr("el ganado robado")}.get(motivo, motivo)

    def temporada_id(self):
        """La temporada de ahora, para la ayuda: el año del juego y la estación."""
        return "%d-%s" % ((int(self.p.dia) - 1) // dias_ano(), estacion_clave(self.p))

    def ayuda_pedida(self):
        return self.st().ayuda == self.temporada_id()

    def ayuda_ugm(self, ugm=None):
        return int(round((self.ugm() if ugm is None else ugm) * AJ("ayuda_ugm")))

    def pedir_ayuda(self, ugm=None):
        """La ayuda de la temporada por las unidades de ganado que tienes. `ugm` es lo que declaras: lo de verdad, si no se dice."""
        if self.ayuda_pedida():
            return tr("La ayuda de esta temporada ya la has pedido. Vuelve la temporada que viene.")
        ugm = self.ugm() if ugm is None else float(ugm)
        if ugm <= 0 or self.ayuda_ugm(ugm) <= 0:
            return tr("No tienes ganado por el que pedir la ayuda.")
        self.st().ayuda = self.temporada_id()
        n = self._ingresar(self.ayuda_ugm(ugm))
        self._stat("ayudas", n)
        self.p.son("sello_documentos", cat="interfaz")
        return AJ.frase("frases_ayuda", euros=euros(n), ugm=cifra(ugm))

    # ------------------------------------------------------------------ cada día
    def _al_dia(self, dia=None, azar=AZAR):
        p, st = self.p, self.st()
        if not self.activa():
            return
        dia = int(p.dia if dia is None else dia)
        if st.ultimo == dia:
            return
        st.ultimo = dia
        if not isinstance(st.rebano, dict) or self.total_animales() <= 0:
            return
        self._seguro_dia(dia)
        self._vacunas_al_dia()
        pasto = int(st.pasto) >= dia - 1
        need = 0.0
        for sp in ESPECIES:
            r = st.rebano.get(sp["id"])
            if isinstance(r, dict):
                n = int(r.get("adultos", 0) or 0) + 0.5 * len(r.get("crias") or [])
                ahorro = self.pasto_pct() / 100.0 if pasto and sp.get("pasta") else 0.0
                need += n * num(sp, "pienso") * (1.0 - ahorro)
        frac = 1.0 if need <= 0 else min(1.0, max(0.0, float(st.pienso or 0) / need))
        if need > 0:
            st.pienso = round(max(0.0, float(st.pienso or 0) - need * frac), 2)
            if frac < 0.5 and dia - int((st.aviso or {}).get("pienso", -999)) >= 3:
                st.aviso = dict(st.aviso or {}, pienso=dia)
                self._aviso(AJ.frase("frases_sin_pienso", rng=azar))
        for sp in list(ESPECIES):
            if isinstance(st.rebano.get(sp["id"]), dict):
                self._dia_especie(sp, frac, dia, azar)
        if not pasto and not self.perros_pastores():
            t = self._lobos(azar, AJ("lobos_noche_pct"), noche=True)
            if t:
                self._aviso(t)

    def _seguro_dia(self, dia):
        """La cuota semanal del seguro agrario, del banco."""
        st = self.st()
        if not st.seguro or (dia - int(st.seguro_dia or dia)) % 7 or dia == int(st.seguro_dia or dia):
            return
        cuota = self.cuota_seguro()
        if self.j.banco >= cuota:
            self.j.banco -= cuota
        else:
            st.seguro = False
            self._aviso(AJ.frase("frases_seguro_impago"))

    def _dia_especie(self, sp, frac, dia, azar):
        st = self.st()
        r = self._entrada(sp["id"])
        adultos = max(0, int(r.get("adultos", 0) or 0))
        crias = [int(x or 0) for x in (r.get("crias") or [])]
        gestantes = [int(x or 0) for x in (r.get("gestantes") or [])]
        salud, hambre = float(r.get("salud", 100.0)), float(r.get("hambre", 0.0))
        if frac >= 0.99:
            hambre = max(0.0, hambre - AJ("hambre_dia"))
            if not r.get("enfermo"):
                salud = min(100.0, salud + AJ("salud_recupera"))
        else:
            hambre = min(100.0, hambre + AJ("hambre_dia") * (1.0 - frac))
            salud -= AJ("salud_hambre") * (1.0 - frac)
        factor_brote, muere, nombre_brote = self._brote_dia(sp, adultos, dia)
        if muere and adultos > 0:
            adultos -= 1
            self._stat("bajas_enfermedad")
            self._aviso(AJ.frase("frases_muerte_brote", rng=azar, animales=sp["nombre"], enfermedad=nombre_brote))
            self.indemnizar(num(sp, "precio"), "enfermedad")
        en_brote = sp["id"] in (st.brotes or {})
        if adultos > 0 and not en_brote and int(r.get("enfermo", 0) or 0) <= 0 and azar.random() * 100 < AJ("enfermo_pct"):
            r["enfermo"] = AJ.entero("enfermo_dias")
            salud -= AJ("enfermo_salud")
            self._aviso(AJ.frase("frases_enfermo", rng=azar, animales=sp["nombre"]))
        if adultos >= AJ.entero("brote_min") and not en_brote and not st.cuarentena and int((st.vacuna or {}).get(sp["id"], 0) or 0) <= 0:
            en = self._brote_nuevo(sp["id"], dia)
            if en is not None:
                st.brotes = dict(st.brotes or {}, **{sp["id"]: {"id": en["id"], "dias": max(1, int(num(en, "dias", 4))), "enfermos": 1}})
                r["enfermo"] = max(1, int(r.get("enfermo", 0) or 0))
                salud -= AJ("enfermo_salud")
                self._aviso(AJ.frase("frases_brote", rng=azar, enfermedad=en.get("nombre", ""), animales=sp["nombre"]))
                en_brote, factor_brote = True, max(0.0, min(1.0, num(en, "prod", 0.5)))
        # las crías crecen; las preñadas paren
        crecidas = sum(1 for x in crias if x - 1 <= 0)
        crias = [x - 1 for x in crias if x - 1 > 0]
        adultos += crecidas
        paren = sum(1 for x in gestantes if x - 1 <= 0)
        gestantes = [x - 1 for x in gestantes if x - 1 > 0]
        for _ in range(paren):
            crias += self._parto(sp, adultos, crias, azar)
        # alguna se queda preñada, si está sana, bien comida y es su época
        temporada = sp.get("cria_temporada") or []
        hembras = max(1, adultos // 2)
        if (adultos >= max(1, int(num(sp, "cria_min", 2))) and len(gestantes) < hembras and int(r.get("enfermo", 0) or 0) <= 0
                and salud >= AJ("cria_salud") and frac >= 0.99 and (not temporada or estacion_clave(self.p) in temporada)
                and azar.random() * 100 < num(sp, "cria_pct", 5)):
            dias = dias_juego(num(sp, "gestacion_dias", 150))
            gestantes.append(dias)
            if sp.get("prenada"):
                self._aviso(str(sp["prenada"]).replace("{dias}", str(dias)))
        # lo que da
        prod_temp = sp.get("producto_temporada") or []
        if (sp.get("producto") and adultos > 0 and salud >= AJ("salud_min_prod") and hambre < 80
                and (not prod_temp or estacion_clave(self.p) in prod_temp) and dia % max(1, int(num(sp, "producto_cada", 1))) == 0):
            factor = 0.5 + 0.5 * max(0.0, min(100.0, salud)) / 100.0
            if r.get("enfermo") or en_brote:
                factor *= AJ("enfermo_prod")
            if en_brote:
                factor *= factor_brote
            if st.cuarentena:
                factor *= AJ("cuarentena_prod")
            cant = adultos * num(sp, "producto_cantidad") * factor
            if cant > 0 and self.retirada(sp["id"], 0):
                self._stat("tirado_retirada", round(cant, 2))
                if dia - int((st.aviso or {}).get("retirada_" + sp["id"], -999)) >= 2:
                    st.aviso = dict(st.aviso or {}, **{"retirada_" + sp["id"]: dia})
                    self._aviso(AJ.frase("frases_retirada_leche", rng=azar, animales=sp["nombre"], dias=self.retirada(sp["id"], 0)))
                cant = 0
            if cant > 0:
                st.productos = dict(st.productos or {}, **{sp["id"]: round(float((st.productos or {}).get(sp["id"], 0) or 0) + cant, 2)})
                grado = self._grado(salud, hambre)
                if grado:
                    c = dict((st.calidad or {}).get(sp["id"]) or {})
                    c[grado] = round(float(c.get(grado, 0) or 0) + cant, 2)
                    st.calidad = dict(st.calidad or {}, **{sp["id"]: c})
        st.estiercol = round(float(st.estiercol or 0) + (adultos + 0.5 * len(crias)) * num(sp, "estiercol"), 2)
        if r.get("enfermo"):
            r["enfermo"] = max(0, int(r["enfermo"]) - 1)
        if salud <= 0:
            if adultos > 0:
                adultos -= 1
            elif crias:
                crias.pop()
            salud = 50.0
            self._aviso(AJ.frase("frases_muerte", rng=azar, animales=sp["nombre"]))
        if adultos <= 0 and not crias:
            st.rebano.pop(sp["id"], None)
            self._limpia_especie(sp["id"])
        else:
            st.rebano[sp["id"]] = {"adultos": adultos, "crias": crias, "gestantes": gestantes[:max(1, adultos // 2)],
                                   "salud": round(max(0.0, min(100.0, salud)), 2), "hambre": round(max(0.0, min(100.0, hambre)), 2),
                                   "enfermo": int(r.get("enfermo", 0) or 0)}

    def _parto(self, sp, adultos, crias, azar):
        """Nace lo que toque (una camada si es de camada), si cabe en la granja. Devuelve los días que les faltan a las crías."""
        base = max(1, int(num(sp, "crias_parto", 1)))
        nace = max(1, int(round(base * azar.uniform(0.7, 1.3)))) if base > 1 else 1
        libres = int(max(0.0, AJ("capacidad_ugm") - self.ugm()) / max(0.01, 0.5 * num(sp, "ugm", 1.0)))
        if nace > libres:
            sobran = nace - libres
            precio = int(round(num(sp, "precio") * 0.2 * sobran))
            self._ingresar(precio)
            self._aviso(AJ.frase("frases_sin_sitio", rng=azar, animales=sp["nombre"], euros=euros(precio)))
            nace = libres
        if nace <= 0:
            return []
        self._stat("nacidos", nace)
        self.p.son(str(sp.get("sonido") or "vaca"), vol=0.5)
        texto = sp.get("parto_uno") if nace == 1 else str(sp.get("parto_varios") or "").replace("{n}", str(nace))
        if texto:
            self._aviso(texto)
        return [dias_juego(num(sp, "madurez_meses", 12) * 30.4)] * nace

    def _limpia_especie(self, ident):
        """Si se queda sin animales, se van también su brote y su vacuna."""
        st = self.st()
        st.brotes = {k: v for k, v in (st.brotes or {}).items() if k != ident}
        st.vacuna = {k: v for k, v in (st.vacuna or {}).items() if k != ident}
        st.retirada = {k: v for k, v in (st.retirada or {}).items() if k != ident}

    def _vacunas_al_dia(self):
        st = self.st()
        st.vacuna = {k: int(v) - 1 for k, v in (st.vacuna or {}).items() if k in st.rebano and int(v or 0) - 1 > 0}

    def _brote_dia(self, sp, adultos, dia):
        """Avanza el brote de una especie: contagio, alguna muerte y su fin. (factor de lo que da, si muere uno, nombre)."""
        st = self.st()
        brotes = dict(st.brotes or {})
        b = brotes.get(sp["id"])
        if not isinstance(b, dict):
            return 1.0, False, ""
        en = enfermedad(b.get("id")) or {}
        r = random.Random(int(dia) * 6151 + sum(ord(c) for c in "brote" + str(sp["id"])))
        enfermos = max(1, int(b.get("enfermos", 1) or 1))
        if not st.cuarentena and enfermos < adultos and r.random() * 100 < num(en, "contagio", AJ("brote_contagio")):
            enfermos += 1
        muere = r.random() * 100 < num(en, "muerte", AJ("brote_muerte"))
        b = dict(b, enfermos=enfermos, dias=int(b.get("dias", 0) or 0) - 1)
        if b["dias"] <= 0:
            brotes.pop(sp["id"], None)
        else:
            brotes[sp["id"]] = b
        st.brotes = brotes
        return max(0.0, min(1.0, num(en, "prod", 0.5))), muere, str(en.get("nombre", ""))

    def _brote_nuevo(self, ident, dia):
        """¿Cae hoy un brote sobre esta especie? El mismo para todo el día, como los precios."""
        posibles = [e for e in ENFERMEDADES if ident in (e.get("especies") or [])]
        if not posibles:
            return None
        r = random.Random(int(dia) * 3571 + sum(ord(c) for c in "nuevo" + str(ident)))
        if r.random() * 100 >= AJ("brotes_pct"):
            return None
        return posibles[r.randrange(len(posibles))]

    def _grado(self, salud, hambre):
        """El grado de lo que da según lo sano y bien comido que está el ganado."""
        if salud >= 85 and hambre < 25:
            return "excelente"
        if salud >= 65 and hambre < 40:
            return "buena"
        return ""

    # ------------------------------------------------------------------ comprar y vender
    def comprar_animal(self, ident, n=1):
        sp = especie(ident)
        if sp is None:
            return ""
        if not self.tiene_granja():
            return AJ.frase("frases_sin_granja")
        n = max(1, int(n))
        if not self.caben(ident, n):
            return tr("No cabe tanto ganado: tu granja admite {n} unidades de ganado y ya ocupas {hay}.").format(n=cifra(AJ("capacidad_ugm")), hay=cifra(self.ugm()))
        coste = int(round(num(sp, "precio"))) * n
        if not self.p.pagar(coste):
            return ""
        r = self._entrada(ident)
        r["adultos"] = int(r.get("adultos", 0) or 0) + n
        primera = not float((self.st().stats or {}).get("comprados", 0) or 0)
        self._stat("comprados", n)
        self.p.son(str(sp.get("sonido") or "vaca"), vol=0.5)
        t = AJ.frase("frases_compra_animal", rng=AZAR, animales=cuantos(sp, n), euros=euros(coste))
        return t + (" " + AJ.frase("frases_primera_compra", rng=AZAR) if primera else "")

    def precio_vivo(self, sp):
        return int(round(num(sp, "precio") * AJ("venta_vivo_pct") / 100.0))

    def vender_animal(self, ident):
        sp = especie(ident)
        if sp is None or self.adultos(ident) < 1:
            return tr("No tienes animales de esos para vender.")
        r = self._entrada(ident)
        r["adultos"] -= 1
        if r["adultos"] <= 0 and not r.get("crias"):
            self.st().rebano.pop(ident, None)
            self._limpia_especie(ident)
        n = self._cobrar(self.precio_vivo(sp))
        self._stat("vendidos")
        return AJ.frase("frases_venta_animal", rng=AZAR, animal=cuantos(sp, 1), euros=euros(n))

    def kilos_para(self, dias):
        """El pienso que come tu ganado en esos días, sin contar el pasto."""
        return sum(num(especie(i), "pienso") * (int(r.get("adultos", 0) or 0) + 0.5 * len(r.get("crias") or [])) * dias
                   for i, r in self.st().rebano.items() if especie(i) and isinstance(r, dict))

    def comprar_pienso(self, sacos=1):
        if not self.tiene_granja():
            return AJ.frase("frases_sin_granja")
        sacos = max(1, int(sacos))
        coste = AJ.entero("precio_saco") * sacos
        if not self.p.pagar(coste):
            return ""
        kg = AJ.entero("kilos_saco") * sacos
        self.st().pienso = round(float(self.st().pienso or 0) + kg, 2)
        self.p.son("saco_cargar", cat="interfaz")
        return AJ.frase("frases_compra_pienso", rng=AZAR, kilos=kg, euros=euros(coste))

    def vender_productos(self):
        st = self.st()
        piezas = [producto_txt(sp, float(st.productos.get(sp["id"], 0) or 0)) for sp in ESPECIES
                  if float(st.productos.get(sp["id"], 0) or 0) > 0 and sp.get("producto")]
        if not piezas:
            return tr("No hay nada de tu ganado para vender.")
        total = self.p.sis.registro_productos.al_vender("ganado", ", ".join(piezas), int(round(self.valor_productos())))
        st.productos, st.calidad = {}, {}
        n = self._cobrar(total)
        self._stat("productos_vendidos", n)
        return AJ.frase("frases_venta_productos", rng=AZAR, lista=", ".join(piezas), euros=euros(n))

    def sacrificar(self, ident):
        sp = especie(ident)
        if sp is None or self.adultos(ident) < 1:
            return tr("No tienes animales de esos para sacrificar.")
        if self.retirada(ident, 1):
            return AJ.frase("frases_retirada_carne", animales=sp["nombre"], dias=self.retirada(ident, 1))
        r = self._entrada(ident)
        r["adultos"] -= 1
        salud = max(0.0, min(100.0, float(r.get("salud", 100))))
        if r["adultos"] <= 0 and not r.get("crias"):
            self.st().rebano.pop(ident, None)
            self._limpia_especie(ident)
        factor = self.p.sis.campo_crimen.engorde(ident)      # los anabolizantes dan más carne, o el matadero la decomisa (campo_crimen.py)
        self._stat("sacrificados")
        if factor <= 0:
            self.p.son("inspeccion", vol=0.6)
            return self.p.sis.campo_crimen.decomiso(cuantos(sp, 1))
        kg = round(num(sp, "carne_kg") * (0.6 + 0.4 * salud / 100.0) * factor, 1)
        st = self.st()
        st.carne = dict(st.carne or {}, **{ident: round(float((st.carne or {}).get(ident, 0) or 0) + kg, 1)})
        desp = round(kg * AJ("despojos_pct") / 100.0, 1)
        if desp > 0:
            st.despojos = dict(st.despojos or {}, **{ident: round(float((st.despojos or {}).get(ident, 0) or 0) + desp, 1)})
        self.p.son(str(sp.get("sonido") or "vaca"), vol=0.4)
        t = AJ.frase("frases_sacrificio", rng=AZAR, animal=cuantos(sp, 1), carne=kilos(kg, sp.get("carne") or tr("carne")))
        resto = self.p.sis.ganado_aprovecha.al_sacrificar(sp)          # la piel y las plumas (ganado_aprovecha.py)
        if resto:
            t += " " + AJ.frase("frases_subproductos", lista=resto)
        riesgo = self.p.sis.riesgos_campo.al_trabajar("sacrificar", especie=ident)      # un corte, o lo que se pega del ganado (riesgos_campo.py)
        return (t + " " + riesgo).strip()

    def vender_carne(self):
        st = self.st()
        kg = sum(float(st.carne.get(sp["id"], 0) or 0) for sp in ESPECIES)
        if kg <= 0:
            return tr("No hay carne en el almacén para vender.")
        total = self.p.sis.registro_productos.al_vender("ganado", kilos(kg, tr("carne")), int(round(self.valor_carne())))
        st.carne, st.despiezada = {}, {}
        n = self._cobrar(total)
        self._stat("carne_vendida", n)
        return AJ.frase("frases_venta_carne", rng=AZAR, kilos=kilos(kg), euros=euros(n))

    def vender_despojos(self):
        st = self.st()
        kg = sum(float((st.despojos or {}).get(sp["id"], 0) or 0) for sp in ESPECIES)
        if kg <= 0:
            return tr("No hay despojos en el almacén para vender.")
        total = int(round(self.valor_despojos()))
        st.despojos = {}
        n = self._cobrar(self.p.sis.registro_productos.al_vender("ganado", kilos(kg, tr("despojos")), total))
        self._stat("despojos_vendidos", n)
        return AJ.frase("frases_venta_despojos", rng=AZAR, kilos=kilos(kg), euros=euros(n))

    def lotes_estiercol(self):
        return int(float(self.st().estiercol or 0) // max(1, AJ.entero("estiercol_lote")))

    def vender_estiercol(self):
        lotes = self.lotes_estiercol()
        if lotes <= 0:
            return tr("No tienes bastante estiércol: se vende por remolques de {kilos}.").format(kilos=kilos(AJ.entero("estiercol_lote")))
        kg = lotes * AJ.entero("estiercol_lote")
        self.quitar("estiercol", kg)
        n = self._cobrar(self.p.sis.registro_productos.al_vender("ganado", kilos(kg, tr("estiércol")), lotes * AJ.entero("estiercol_precio")))
        return AJ.frase("frases_venta_estiercol", rng=AZAR, kilos=kilos(kg), euros=euros(n))

    # ------------------------------------------------------------------ la salud
    def vacunar(self):
        """Vacuna a todo el ganado: unos meses sin brotes nuevos."""
        st = self.st()
        total = self.total_animales()
        if total <= 0:
            return tr("No hay animales que vacunar.")
        coste = AJ.entero("vacuna_precio") * total
        if not self.p.pagar(coste):
            return ""
        dias = dias_juego(AJ("vacuna_meses") * 30.4)
        st.vacuna = dict(st.vacuna or {}, **{i: dias for i in st.rebano})
        self.p.son("curar", vol=0.5)
        return AJ.frase("frases_vacuna", rng=AZAR, euros=euros(coste), dias=dias)

    def cuarentena(self):
        st = self.st()
        st.cuarentena = not bool(st.cuarentena)
        return AJ.frase("frases_cuarentena_on" if st.cuarentena else "frases_cuarentena_off", rng=AZAR)

    def hay_enfermos(self):
        return any(int(r.get("enfermo", 0) or 0) > 0 or float(r.get("salud", 100)) < 55 for r in self.st().rebano.values() if isinstance(r, dict))

    def curar(self):
        st = self.st()
        if not self.total_animales():
            return tr("No hay animales que curar.")
        if not self.hay_enfermos() and not st.brotes:
            return tr("Todos los animales están sanos.")
        coste = AJ.entero("vet_precio")
        if not self.p.pagar(coste):
            return ""
        medicados = self.enfermos()
        for r in st.rebano.values():
            if isinstance(r, dict):
                r["enfermo"] = 0
                r["salud"] = round(min(100.0, float(r.get("salud", 100)) + AJ("vet_salud")), 2)
        st.brotes = {}
        self.p.son("curar", vol=0.5)
        riesgo = self.p.sis.riesgos_campo.al_trabajar("manejo")         # sujetar al animal: una coz o una cornada
        return " ".join(x for x in (AJ.frase("frases_curado", rng=AZAR, euros=euros(coste)), self._medicar(medicados), riesgo) if x)

    # ------------------------------------------------------------------ el remedio de hierbas de tu obrador
    def enfermos(self):
        """Las especies con algún animal enfermo, flojo o en un brote."""
        st = self.st()
        return [i for i, r in st.rebano.items() if isinstance(r, dict) and (int(r.get("enfermo", 0) or 0) > 0 or float(r.get("salud", 100)) < 55 or i in (st.brotes or {}))]

    def remedios(self):
        """Dosis del remedio de hierbas para el ganado que tienes en tu obrador (agroindustria.py)."""
        return self.p.sis.agroindustria.remedios_ganado()

    def remedio(self, azar=AZAR):
        """Trata con el remedio de hierbas de tu obrador a los animales enfermos, sin pagar al veterinario: una dosis por
        especie, no siempre funciona y no corta un brote (eso es cosa del veterinario). Los tratados también llevan su retirada, más corta."""
        st = self.st()
        enfermos = [i for i in self.enfermos() if i not in (st.brotes or {})]
        if not enfermos:
            return tr("Un brote no se cura con hierbas: llama al veterinario.") if st.brotes else tr("Todos los animales están sanos.")
        if self.remedios() < len(enfermos):
            return tr("Te hacen falta {n} dosis del remedio de hierbas y tienes {hay}. Se preparan en el obrador.").format(n=len(enfermos), hay=self.remedios())
        self.p.sis.agroindustria.gastar_remedio_ganado(len(enfermos))
        self._stat("remedios", len(enfermos))
        nombres = ", ".join(especie(i)["nombre"] for i in enfermos if especie(i))
        self.p.son("curar", vol=0.4)
        if azar.random() * 100 >= AJ("remedio_cura_pct"):
            return AJ.frase("frases_remedio_mal", rng=azar, animales=nombres)
        for i in enfermos:
            r = st.rebano[i]
            r["enfermo"] = 0
            r["salud"] = round(min(100.0, float(r.get("salud", 100)) + AJ("remedio_salud")), 2)
        return " ".join(x for x in (AJ.frase("frases_remedio_bien", rng=azar, animales=nombres), self._medicar(enfermos, remedio=True)) if x)

    # ------------------------------------------------------------------ el estiércol en la parcela
    def kilos_para_parcela(self):
        """Kilos de estiércol que puedes echar ahora en la parcela: los que tienes, hasta lo que admite el suelo (sanidad_cultivos.py)."""
        if not self.activa():
            return 0
        return int(min(self.existencias("estiercol"), self.p.sis.sanidad_cultivos.cabe_abono()))

    def abonar_parcela(self):
        """Lleva el estiércol del ganado a la parcela alquilada. El abono de la parcela es uno solo, el del suelo
        (sanidad_cultivos.abonar), que dice lo que pasa; aquí solo se quitan del almacén los kilos que se han usado."""
        usados = self.p.sis.sanidad_cultivos.abonar(self.kilos_para_parcela(), origen="estiercol")
        if usados:
            self.quitar("estiercol", usados)
            self._stat("estiercol_parcela", int(usados))
        return ""

    # ------------------------------------------------------------------ lo que se dice
    def resumen_txt(self):
        """Lo que tienes, en corto, para la entrada del menú de la granja: «2 vacas, 10 gallinas» o «todavía ninguno»."""
        hay = [cuantos(sp, self.adultos(sp["id"])) for sp in ESPECIES if self.adultos(sp["id"])]
        return ", ".join(hay) if hay else tr("todavía ninguno")

    def estado_txt(self):
        st = self.st()
        partes = [tr("Tu granja ocupa {hay} de {max} unidades de ganado").format(hay=cifra(self.ugm()), max=cifra(AJ("capacidad_ugm")))]
        hay = []
        for sp in ESPECIES:
            r = st.rebano.get(sp["id"]) or {}
            adultos, crias, gest = int(r.get("adultos", 0) or 0), len(r.get("crias") or []), len(r.get("gestantes") or [])
            if not adultos and not crias:
                continue
            t = tr("{animales}, con salud {s}").format(animales=cuantos(sp, adultos) if adultos else sp["nombre"], s=int(round(float(r.get("salud", 100)))))
            if crias:
                t += ", " + cuantos(sp, crias, "cria_uno", "crias_varias")
            if gest:
                t += ", " + tr("crías en camino: {n}").format(n=gest)
            if r.get("enfermo"):
                t += ", " + tr("con algún animal enfermo")
            if self.retirada(sp["id"], 1):
                t += ", " + tr("con medicamento: {dias} días sin sacrificarlos").format(dias=self.retirada(sp["id"], 1))
            hay.append(t)
        partes.append(tr("Tu ganado: {lista}").format(lista="; ".join(hay)) if hay else tr("No tienes ganado todavía"))
        dias = float(st.pienso or 0) / max(0.01, self.kilos_para(1)) if self.total_animales() else 0
        partes.append(tr("Pienso en el almacén: {kilos}, para unos {dias} días").format(kilos=kilos(st.pienso), dias=int(dias)) if self.total_animales()
                      else tr("Pienso en el almacén: {kilos}").format(kilos=kilos(st.pienso)))
        prods = [producto_txt(sp, float(st.productos.get(sp["id"], 0) or 0)) for sp in ESPECIES if float(st.productos.get(sp["id"], 0) or 0) > 0 and sp.get("producto")]
        if prods:
            partes.append(tr("Para vender: {lista}").format(lista=", ".join(prods)))
        carne = [kilos(st.carne.get(sp["id"], 0), sp.get("carne") or tr("carne")) for sp in ESPECIES if float(st.carne.get(sp["id"], 0) or 0) > 0]
        if carne:
            partes.append(tr("En la cámara: {lista}").format(lista=", ".join(carne)))
        if float(st.estiercol or 0) >= 1:
            partes.append(tr("Estiércol: {kilos}").format(kilos=kilos(st.estiercol)))
        brotes = [tr("{enfermedad} entre tus {animales}").format(enfermedad=(enfermedad((b or {}).get("id")) or {}).get("nombre", ""), animales=especie(i)["nombre"])
                  for i, b in (st.brotes or {}).items() if especie(i) and isinstance(b, dict)]
        if brotes:
            partes.append(tr("Brotes: {lista}").format(lista=", ".join(brotes)))
        if st.vacuna:
            partes.append(tr("Vacunado: {dias} días más").format(dias=min(int(v or 0) for v in st.vacuna.values())))
        if st.cuarentena:
            partes.append(tr("En cuarentena: no entran enfermedades nuevas y el ganado da menos"))
        perro = self.perro_pastor_txt()
        partes.append(tr("Perro pastor: {perro}").format(perro=perro) if perro else tr("Sin perro pastor"))
        if st.seguro:
            partes.append(tr("Asegurado: {euros} a la semana").format(euros=euros(self.cuota_seguro())))
        return ". ".join(partes) + "."

    # ------------------------------------------------------------------ menús
    def opciones_granja(self, Opcion_, refrescar=None):
        """En el menú de tu granja (menus_granja.py): la entrada a tu ganado, con todo lo que se hace con él."""
        if not self.activa():
            return []
        return [Opcion_(lambda: tr("El ganado: {lista}").format(lista=self.resumen_txt()), self.menu,
                        ayuda=tr("Comprar y vender ganado, el pienso, sacarlo a pastar, el perro pastor, el veterinario, el seguro y la ayuda de la temporada, "
                                 "y vender lo que da."))]

    def opciones_campo(self, Opcion_):
        """En el móvil, El campo: cómo está tu ganado. Lo que se hace con él, en la cooperativa."""
        if not self.activa():
            return []
        return [Opcion_(tr("Tu ganado"), lambda: self.p.app.decir(self.estado_txt(), True),
                        ayuda=tr("Cómo está tu ganado, el pienso, lo que tienes para vender y tu perro pastor. Lo que se hace con él, en la cooperativa de Villaseca."))]

    def menu(self):
        p = self.p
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
                sm = Menu(app, titulo, crear(hacer) + [Opcion(tr("Volver"), volver, ayuda=tr("Vuelve a tu ganado. También sirve Escape."))])
                app.abrir(sm)
            return abrir

        def comprar_ops(hacer):
            return [Opcion(tr("{animal}: {euros}").format(animal=cuantos(sp, 1), euros=euros(int(round(num(sp, "precio"))))),
                           hacer(lambda s=sp["id"]: self.comprar_animal(s)),
                           ayuda=tr("Come {kilos} de pienso al día y ocupa {ugm} unidades de ganado. Su preñez dura {gest} días y una cría tarda {mad} días en hacerse adulta.").format(
                               kilos=kilos(num(sp, "pienso")), ugm=cifra(num(sp, "ugm", 1.0)), gest=dias_juego(num(sp, "gestacion_dias", 150)),
                               mad=dias_juego(num(sp, "madurez_meses", 12) * 30.4)))
                    for sp in ESPECIES]

        def vender_ops(hacer):
            return [Opcion(tr("{animales}: el tratante paga {euros} por cada uno").format(animales=cuantos(sp, self.adultos(sp["id"])), euros=euros(self.precio_vivo(sp))),
                           hacer(lambda s=sp["id"]: self.vender_animal(s)),
                           ayuda=tr("Vendes un adulto vivo por el {p} por ciento de lo que cuesta.").format(p=AJ.entero("venta_vivo_pct")))
                    for sp in ESPECIES if self.adultos(sp["id"]) > 0]

        def sacrificar_ops(hacer):
            return [Opcion(tr("{animales}: unos {carne}").format(animales=cuantos(sp, self.adultos(sp["id"])), carne=kilos(num(sp, "carne_kg"), sp.get("carne") or tr("carne"))),
                           hacer(lambda s=sp["id"]: self.sacrificar(s)),
                           ayuda=tr("Sacrificas un adulto. La carne va a la cámara de la granja para venderla después; si estaba sano, da más kilos."))
                    for sp in ESPECIES if self.adultos(sp["id"]) > 0]

        def pienso_ops(hacer):
            semana = max(1, -(-int(self.kilos_para(7)) // max(1, AJ.entero("kilos_saco"))))
            ops = [Opcion(tr("Un saco de {kilos}: {euros}").format(kilos=kilos(AJ.entero("kilos_saco")), euros=euros(AJ.entero("precio_saco"))),
                          hacer(lambda: self.comprar_pienso(1)), ayuda=tr("Sin pienso, el ganado pasa hambre, enferma y deja de dar."))]
            for n in sorted({10, semana} - {1}):
                ops.append(Opcion(tr("{n} sacos, {kilos}: {euros}").format(n=n, kilos=kilos(n * AJ.entero("kilos_saco")), euros=euros(n * AJ.entero("precio_saco"))),
                                  hacer(lambda n=n: self.comprar_pienso(n)),
                                  ayuda=tr("Lo que come tu ganado en una semana sin salir a pastar.") if n == semana else tr("Diez sacos de una vez.")))
            return ops

        def perro_ops(hacer):
            ops = []
            if H.activo(p):
                for f in PG.lista(p):
                    if (f.get("puesto") or {}).get("tipo") != "granja":
                        ops.append(Opcion(tr("Mandar a {nombre} a la granja. Ahora guarda {sitio}").format(nombre=f["nombre"], sitio=PG.puesto_txt(p, f.get("puesto"))),
                                          hacer(lambda f=f: self.mandar_perro(f)),
                                          ayuda=tr("Deja de guardar su sitio y pasa a guardar tu ganado de los lobos y de los cuatreros. Lo cambias de nuevo en el móvil, Tus animales. "
                                                   "El perro que guarda el ganado no va contigo: si te lo llevas, de caza o a pasear, deja la granja sin guardar.")))
                ops.append(Opcion(tr("Comprar un cachorro de pastor: {euros}").format(euros=euros(AJ.entero("perro_precio"))), hacer(self.comprar_perro),
                                  ayuda=tr("Un perro de pastor de la comarca, que vive en la granja y cuenta como uno de tus perros. Se le da de comer como a los demás.")))
            return ops

        def ops():
            st = self.st()
            lista = [Opcion(lambda: self.estado_txt(), ayuda=tr("Cómo está tu ganado, el pienso, lo que tienes para vender y tu perro pastor."))]
            if self.valor_productos() > 0:
                lista.append(Opcion(lambda: tr("Vender a la cooperativa lo que da el ganado: {euros}").format(euros=euros(int(round(self.valor_productos())))),
                                    decir(self.vender_productos), ayuda=tr("La leche, los huevos y la lana de estos días. Lo de mejor calidad se paga más, y más aún con prestigio en la cooperativa.")))
            if self.valor_carne() > 0:
                lista.append(Opcion(lambda: tr("Vender la carne: {euros}").format(euros=euros(int(round(self.valor_carne())))),
                                    decir(self.vender_carne), ayuda=tr("La de los animales que has sacrificado. La que has despiezado en cortes se paga más.")))
            if self.valor_despojos() > 0:
                lista.append(Opcion(lambda: tr("Vender los despojos: {euros}").format(euros=euros(int(round(self.valor_despojos())))),
                                    decir(self.vender_despojos), ayuda=tr("El hígado, los riñones y lo demás que queda al sacrificar: se paga por kilo, menos que la carne.")))
            if self.lotes_estiercol():
                lista.append(Opcion(lambda: tr("Vender el estiércol: {kilos} por {euros}").format(kilos=kilos(self.lotes_estiercol() * AJ.entero("estiercol_lote")),
                                                                                                   euros=euros(self.lotes_estiercol() * AJ.entero("estiercol_precio"))),
                                    decir(self.vender_estiercol), ayuda=tr("Por remolques enteros. El estiércol también abona tu parcela: eso se hace en el menú de la parcela.")))
            if any(self.pastorea(sp["id"]) for sp in ESPECIES):
                lista.append(Opcion(lambda: tr("Sacar el ganado a pastar: hoy ahorra un {pct} por ciento de pienso").format(pct=int(self.pasto_pct())),
                                    decir(self.pastar), ayuda=tr("Unas horas en el monte con las vacas, las ovejas y las cabras: les sube la salud y comen menos pienso, más en primavera "
                                                                "y casi nada en invierno. En el monte puede haber lobos; tu perro pastor los para.")))
            lista.append(Opcion(tr("Comprar animales"), submenu(tr("¿Qué compras?"), comprar_ops),
                                ayuda=tr("El mercado de ganado. Los adultos ya dan lo suyo y crían si hay al menos dos sanos y es su época.")))
            if any(self.adultos(sp["id"]) for sp in ESPECIES):
                lista.append(Opcion(tr("Vender un animal vivo"), submenu(tr("¿Qué vendes?"), vender_ops), ayuda=tr("Al tratante de ganado, sin sacrificarlo.")))
                lista.append(Opcion(tr("Sacrificar un animal"), submenu(tr("¿Qué sacrificas?"), sacrificar_ops),
                                    ayuda=tr("La carne va a la cámara de la granja. Después se vende desde este menú.")))
            lista.append(Opcion(tr("Comprar pienso"), submenu(tr("¿Cuánto pienso?"), pienso_ops), ayuda=tr("Por sacos, para el almacén de la granja.")))
            if H.activo(p):
                lista.append(Opcion(lambda: tr("Tu perro pastor: {perro}").format(perro=self.perro_pastor_txt() or tr("ninguno")), submenu(tr("El perro pastor"), perro_ops),
                                    ayuda=tr("Uno de tus perros guarda el ganado: para a los lobos en el monte y de noche, y ayuda contra los cuatreros. Cuanto más fuerte es su "
                                             "raza y más adiestrado está, mejor. Un mismo perro no puede guardar el ganado y venir contigo a la vez: el de caza "
                                             "es el que llevas al lado.")))
            if self.total_animales():
                lista.append(Opcion(tr("Llamar al veterinario: {euros}").format(euros=euros(AJ.entero("vet_precio"))), decir(self.curar),
                                    ayuda=tr("Cura a los animales enfermos, corta los brotes y les sube la salud. Con la retirada de los medicamentos encendida, "
                                             "lo que dan los tratados se tira {leche} días y no se pueden llevar al matadero en {carne}.").format(
                                        leche=dias_juego(AJ("retirada_leche_dias")), carne=dias_juego(AJ("retirada_carne_dias")))))
                if self.remedios() and self.enfermos():
                    lista.append(Opcion(lambda: tr("Tratar a los enfermos con el remedio de hierbas de tu obrador: tienes {n} dosis").format(n=self.remedios()), decir(self.remedio),
                                        ayuda=tr("Una dosis por cada clase de animal enfermo, sin pagar al veterinario. No siempre funciona y no corta un brote. Con la "
                                                 "retirada encendida, lo que dan los tratados se tira {leche} días y no van al matadero en {carne}.").format(
                                            leche=dias_juego(AJ("retirada_remedio_leche_dias")), carne=dias_juego(AJ("retirada_remedio_carne_dias")))))
                for sp in ESPECIES:
                    if max(self.retirada(sp["id"], 0), self.retirada(sp["id"], 1)) and self.adultos(sp["id"]):
                        lista.append(Opcion(lambda sp=sp: tr("Tus {animales}, con medicamento: {leche} días sin vender lo que dan y {carne} sin sacrificarlos").format(
                            animales=sp["nombre"], leche=self.retirada(sp["id"], 0), carne=self.retirada(sp["id"], 1)),
                                            ayuda=tr("Tras un tratamiento, lo que dan se tira y no se pueden llevar al matadero hasta que pase la retirada.")))
                lista.append(Opcion(lambda: tr("Vacunar al ganado: {euros}").format(euros=euros(AJ.entero("vacuna_precio") * self.total_animales())),
                                    decir(self.vacunar), ayuda=tr("Todo tu ganado queda protegido de brotes nuevos {dias} días.").format(dias=dias_juego(AJ("vacuna_meses") * 30.4))))
                lista.append(Opcion(lambda: tr("Levantar la cuarentena") if st.cuarentena else tr("Poner la granja en cuarentena"), decir(self.cuarentena),
                                    ayuda=tr("En cuarentena no entran enfermedades nuevas ni se contagian, pero el ganado da un {p} por ciento menos.").format(
                                        p=int(round((1.0 - AJ("cuarentena_prod")) * 100)))))
                lista.append(Opcion(lambda: tr("Dar de baja el seguro agrario") if st.seguro else tr("Asegurar el ganado: {euros} a la semana").format(euros=euros(self.cuota_seguro())),
                                    decir(self.seguro), ayuda=tr("El seguro agrario te paga el {p} por ciento de lo que valen los animales que pierdas por enfermedad, por los lobos o "
                                                                "por un robo. La cuota sale del banco cada semana.").format(p=AJ.entero("seguro_cubre"))))
                if not self.ayuda_pedida():
                    lista.append(Opcion(lambda: tr("Pedir la ayuda de la temporada por tu ganado: {euros}").format(euros=euros(self.ayuda_ugm())), decir(self.pedir_ayuda),
                                        ayuda=tr("Una vez por temporada, la cooperativa tramita una ayuda por cada unidad de ganado que tienes. Llega al banco.")))
            lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve a tu granja. También sirve Escape.")))
            return lista
        m = Menu(app, tr("Tu ganado"), ops)
        app.abrir(m)
        return m

def opciones(si_no):
    return [si_no("ganaderia", tr("Ganadería en la granja"),
                  tr("Con sí, que es lo de serie, cuando tienes la granja de Villaseca, en la cooperativa del campo, Tu granja, El ganado, puedes comprar vacas, ovejas, cabras, cerdos, "
                     "gallinas, patos, gansos, pavos, codornices y conejos, darles pienso, sacarlos a pastar con tu perro pastor, venderle a la cooperativa la leche, los huevos y la lana según su calidad, "
                     "criar, llamar al veterinario, vacunar, poner la granja en cuarentena, sacrificar y vender la carne, abonar la parcela con el estiércol (en el menú de la parcela), "
                     "asegurar el ganado y pedir la ayuda de cada temporada. La preñez y lo que tarda una cría en hacerse adulta siguen el calendario del juego. "
                     "El ganado come cada día, puede enfermar y en el monte hay lobos. En el móvil, El campo dice cómo está. Con no, la granja solo da su renta "
                     "y sus faenas. En un servidor en línea, con la vida diaria encendida."),
                  depende="granja"),
            si_no("retirada_veterinaria", tr("La retirada de los medicamentos del ganado"),
                  tr("Con sí, que es lo de serie, lo que cura el veterinario o el remedio de hierbas de tu obrador lleva medicamento, como en la vida real: unos días "
                     "no se vende la leche ni los huevos de esos animales, que se tiran, y no se pueden sacrificar hasta que pasa la retirada; la del remedio de "
                     "hierbas es más corta. El menú del ganado dice cuántos días quedan. Con no, se vende y se sacrifica en cuanto se curan."),
                  depende="ganaderia")]
