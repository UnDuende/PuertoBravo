"""Aprovechar el ganado de tu granja: todo lo que sale de él además de la leche, los huevos, la lana y la carne.

- Al sacrificar queda la piel de cada animal (la de vaca, la de oveja, la de cabra, la de conejo) y las plumas de las aves,
  y del cerdo se apartan los perniles para curar jamones. Las pieles se curten, los perniles se curan, y la lana se hila y
  se teje en el obrador (agroindustria.py); o se venden sin más.
- Despiezar la carne de la cámara en cortes: lleva horas, la carne vale más y sale el sebo de las vacas, las ovejas y las
  cabras, con el que el obrador hace jabón.
- El estiércol se apila para hacer compost: tarda lo suyo, pierde peso y abona la parcela el doble que el estiércol.
- Segar el prado de la granja da heno para el ganado (más en primavera, algo en verano), y tu trigo del silo se muele con
  un corrector para hacer pienso: las dos cosas van al almacén de pienso, el único que come el ganado.
- El digestor de biogás saca electricidad del estiércol de cada día y la vende a la red; el estiércol queda igual, como
  abono.

Todo se guarda en el mismo almacén que el resto del ganado (j.ganaderia, estado_ganaderia.py): aquí solo está lo que se
hace con ello. Los números y las frases, en evolucion.json (sección «ganado_aprovecha»), y lo de cada especie (su piel, su
sebo, sus plumas) en su ficha de «especies_ganaderia». Opción «Aprovechar todo el ganado» (El campo, la caza y la pesca).
En un servidor, con la vida diaria, como la ganadería. Subsistema p.sis.ganado_aprovecha; su entrada, en el menú de tu
granja (menus_granja.py).
"""
from . import contenido
from . import ganaderia as G
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("ganado_aprovecha", {
    # el despiece: lo que sube el precio de la carne despiezada y los kilos que se despiezan en una hora
    "despiece_pct": 30, "despiece_kg_hora": 40,
    # el compost: lo que se apila de una vez, lo que pierde, lo que tarda (días de la vida real) y lo que abona
    "compost_lote": 1000, "compost_merma": 50, "compost_dias": 75, "compost_horas": 2, "compost_abono": 2, "compost_precio": 0.06,
    # el heno del prado de la granja: kilos de cada siega por estación, lo que vale como pienso, las horas y el alquiler de la empacadora
    "heno_primavera": 1500, "heno_verano": 800, "heno_otono": 0, "heno_invierno": 0, "heno_equivale": 60, "heno_horas": 6, "heno_coste": 90,
    # el pienso de tu trigo: los kilos de trigo y de corrector de cada molienda, lo que cuesta el corrector y las horas
    "pienso_trigo": 300, "pienso_corrector": 100, "corrector_precio": 0.35, "pienso_horas": 2,
    # el digestor de biogás: lo que cuesta, lo que da cada kilo de estiércol y lo que paga la red por cada kilovatio hora
    "digestor_precio": 6000, "digestor_kwh_kg": 0.06, "kwh_precio": 0.12,
}, {
    "frases_despiece": [tr("Pasas {horas} horas despiezando {kilos} de carne en cortes: solomillo, lomo, costillas y lo demás, listos para vender. Apartas {sebo}.")],
    "frases_despiece_sin_sebo": [tr("Pasas {horas} horas despiezando {kilos} de carne en cortes, listos para vender.")],
    "frases_compost": [tr("Apilas {kilos} de estiércol con paja para hacer compost. En {dias} días tendrás unos {compost}.")],
    "frases_compost_listo": [tr("El compost de tu granja ya está hecho: {kilos} listos para abonar.")],
    "frases_venta_compost": [tr("Vendes {kilos} de compost a un vivero de la comarca por {euros}.")],
    "frases_heno": [tr("Pasas {horas} horas segando y empacando el prado con la empacadora alquilada, que te cuesta {euros}: {kilos} de heno, que en el almacén valen por {pienso} de pienso.")],
    "frases_pienso_propio": [tr("Mueles {trigo} de tu trigo con {corrector} de corrector, que te cuesta {euros}: {pienso} de pienso para el almacén.")],
    "frases_digestor": [tr("Montas un digestor de biogás junto al estercolero por {euros}. Desde mañana, el estiércol de cada día da electricidad que se vende a la red.")],
    "frases_venta_subproductos": [tr("Vendes al tratante {lista} por {euros}.")],
    "sonidos_despiece": ["cuchillo_carnicero"], "sonidos_compost": ["compost_horca"], "sonidos_heno": ["empacadora_heno"],
    "sonidos_pienso": ["molino_pienso"], "sonidos_digestor": ["digestor_biogas"],
}, cero=("despiece_pct", "compost_merma", "compost_precio", "heno_primavera", "heno_verano", "heno_otono", "heno_invierno",
         "heno_coste", "corrector_precio", "kwh_precio", "pienso_corrector"))

PRADO = {"primavera": "heno_primavera", "verano": "heno_verano", "otoño": "heno_otono", "invierno": "heno_invierno"}


def piel_txt(sp, n, que="piel"):
    """«una piel de vaca» o «3 pieles de vaca» (o los perniles, con que="pieza"), de la ficha de la especie."""
    return str(sp.get(que + "_uno") or "") if int(n) == 1 else str(sp.get(que + "_varios") or "").replace("{n}", str(int(n)))


def de_quien(clave):
    """La especie cuya piel o pieza es esa clave («piel_vaca», «pernil_cerdo»), y si es la piel o la pieza; o (None, "")."""
    for sp in G.ESPECIES:
        for que in ("piel", "pieza"):
            if sp.get(que) and sp.get(que) == clave:
                return sp, que
    return None, ""


@registrar
class GanadoAprovecha(Subsistema):
    nombre = "ganado_aprovecha"

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    def si(self):
        return bool(self.p.cfg["ganado_aprovechar"]) and self.p.sis.ganaderia.activa() and contenido.permite(self.p, "ganado_aprovecha")

    @property
    def g(self):
        return self.p.sis.ganaderia

    def st(self):
        return self.g.st()

    def _stat(self, k, n=1):
        self.g._stat("aprovecha_" + k, n)

    def _sumar(self, clave, n):
        st = self.st()
        st.subproductos = dict(st.subproductos or {}, **{clave: round(float((st.subproductos or {}).get(clave, 0) or 0) + n, 2)})

    # ------------------------------------------------------------------ al sacrificar
    def al_sacrificar(self, sp):
        """La piel y las plumas del animal sacrificado, al almacén. Devuelve cómo se dice lo guardado, o nada."""
        if not self.si():
            return ""
        partes = []
        if sp.get("piel") and sp.get("piel_uno"):
            self._sumar(str(sp["piel"]), 1)
            partes.append(piel_txt(sp, 1))
        n, kg = int(G.num(sp, "pieza_n")), G.num(sp, "pieza_kg")
        st = self.st()
        if sp.get("pieza") and n > 0 and kg > 0 and float(st.carne.get(sp["id"], 0) or 0) >= n * kg:
            st.carne = dict(st.carne, **{sp["id"]: round(float(st.carne[sp["id"]]) - n * kg, 1)})
            self._sumar(str(sp["pieza"]), n)
            partes.append(piel_txt(sp, n, "pieza"))
        plumas = round(G.num(sp, "plumas_kg"), 2)
        if plumas > 0:
            self._sumar("plumas", plumas)
            partes.append(G.kilos(plumas, tr("plumas")))
        return ", ".join(partes)

    # ------------------------------------------------------------------ el despiece y el sebo
    def extra_despiece(self):
        """Lo que se paga de más por la carne despiezada, por ciento (ganaderia.valor_carne)."""
        return AJ("despiece_pct") if self.si() else 0.0

    def sin_despiezar(self):
        st = self.st()
        return sum(max(0.0, float(st.carne.get(sp["id"], 0) or 0) - float((st.despiezada or {}).get(sp["id"], 0) or 0)) for sp in G.ESPECIES)

    def horas_despiece(self, kg=None):
        kg = self.sin_despiezar() if kg is None else kg
        return max(1, int(round(kg / max(1.0, AJ("despiece_kg_hora")))))

    def despiezar(self):
        """Despieza toda la carne de la cámara que aún no lo está. Sale el sebo de las especies que lo dan."""
        st = self.st()
        kg = self.sin_despiezar()
        if kg < 1:
            return tr("No hay carne sin despiezar en la cámara. Primero sacrifica algún animal.")
        horas = self.horas_despiece(kg)
        sebo = 0.0
        carne, cortes = dict(st.carne or {}), dict(st.despiezada or {})
        for sp in G.ESPECIES:
            hay = float(carne.get(sp["id"], 0) or 0)
            nuevo = hay - float(cortes.get(sp["id"], 0) or 0)
            if nuevo <= 0:
                continue
            grasa = round(nuevo * G.num(sp, "sebo_pct") / 100.0, 1)
            sebo += grasa
            carne[sp["id"]] = round(hay - grasa, 1)
            cortes[sp["id"]] = carne[sp["id"]]
        st.carne, st.despiezada = carne, cortes
        if sebo > 0:
            self._sumar("sebo", sebo)
        self.p.pasar_horas(horas)
        self.p.son(AJ.sonido("sonidos_despiece"), cat="interfaz", vol=0.6)
        self._stat("despiezado", int(kg))
        t = (AJ.frase("frases_despiece", horas=horas, kilos=G.kilos(kg), sebo=G.kilos(sebo, tr("sebo"))) if sebo > 0
             else AJ.frase("frases_despiece_sin_sebo", horas=horas, kilos=G.kilos(kg)))
        riesgo = self.p.sis.riesgos_campo.al_trabajar("cuchillo")
        return (t + " " + riesgo).strip()

    # ------------------------------------------------------------------ las pieles, el sebo y las plumas sin elaborar
    def _precio_sub(self, clave):
        """Lo que paga el tratante por una piel, o por un kilo de sebo o de plumas."""
        if clave == "sebo":
            return G.AJ("sebo_precio")
        if clave == "plumas":
            return G.AJ("plumas_precio")
        sp, que = de_quien(clave)
        if sp is None:
            return 0.0
        return G.num(sp, "piel_precio") if que == "piel" else G.num(sp, "pieza_kg") * G.num(sp, "carne_precio")

    def subproductos_txt(self):
        st, partes = self.st(), []
        for k, v in sorted((st.subproductos or {}).items()):
            if float(v or 0) <= 0:
                continue
            if k in ("sebo", "plumas"):
                partes.append(G.kilos(v, tr("sebo") if k == "sebo" else tr("plumas")))
            else:
                sp, que = de_quien(k)
                if sp is not None and int(float(v)) > 0:
                    partes.append(piel_txt(sp, int(float(v)), que))
        return ", ".join(partes)

    def valor_subproductos(self):
        st = self.st()
        return sum(float(v or 0) * self.g.precio_hoy(self._precio_sub(k), "sub_" + k) for k, v in (st.subproductos or {}).items())

    def vender_subproductos(self):
        lista = self.subproductos_txt()
        total = int(round(self.valor_subproductos()))
        if not lista or total <= 0:
            return tr("No tienes pieles, perniles, sebo ni plumas que vender.")
        self.st().subproductos = {}
        n = self.g._cobrar(self.p.sis.registro_productos.al_vender("ganado", lista, total))      # al cuaderno de campo
        self._stat("vendido", n)
        self.p.son("dinero", cat="interfaz")
        return AJ.frase("frases_venta_subproductos", lista=lista, euros=euros(n))

    # ------------------------------------------------------------------ el compost
    def compost_dias(self):
        return G.dias_juego(AJ("compost_dias"))

    def apilar_compost(self):
        st = self.st()
        lote = max(1, AJ.entero("compost_lote"))
        if self.g.existencias("estiercol") < lote:
            return tr("Para una pila de compost hacen falta {kilos} de estiércol.").format(kilos=G.kilos(lote))
        self.g.quitar("estiercol", lote)
        sale = round(lote * (1.0 - AJ("compost_merma") / 100.0), 1)
        dias = self.compost_dias()
        st.pilas = list(st.pilas or []) + [{"kg": sale, "listo": int(self.p.dia) + dias}]
        self.p.pasar_horas(AJ("compost_horas"))
        self.p.son(AJ.sonido("sonidos_compost"), cat="interfaz", vol=0.6)
        self._stat("compost", int(sale))
        return AJ.frase("frases_compost", kilos=G.kilos(lote), dias=dias, compost=G.kilos(sale))

    def abonar_con_compost(self):
        """Echa compost en la parcela. El abono de la parcela es uno solo (sanidad_cultivos.abonar), que dice lo que pasa: cada kilo
        de compost abona lo que varios de estiércol, así que se le pasa lo que equivale y aquí se quitan los kilos de compost usados."""
        factor = max(0.1, AJ("compost_abono"))
        cabe = self.p.sis.sanidad_cultivos.cabe_abono()
        kg = min(self.g.existencias("compost"), cabe / factor)
        usados = self.p.sis.sanidad_cultivos.abonar(int(kg * factor), origen="compost")
        if usados:
            self.g.quitar("compost", usados / factor)
            self._stat("compost_parcela", int(usados / factor))
        return ""

    def compost_para_parcela(self):
        """Kilos de compost que se echarían ahora en la parcela: los que hay, hasta lo que admite el suelo."""
        return int(min(self.g.existencias("compost"), self.p.sis.sanidad_cultivos.cabe_abono() / max(0.1, AJ("compost_abono"))))

    def opciones_parcela(self, hacer):
        """En el menú de la parcela (sanidad_cultivos.opciones_parcela), junto al estiércol: echar el compost de la granja, el
        del estiércol y el de las sobras de tus cocinas y los bancales secos (despensa_campo.py). Es la misma forma de abonar que
        la del menú de Aprovechar el ganado."""
        kilos = self.compost_para_parcela()
        if kilos <= 0:
            return []
        return [Opcion(tr("Echar el compost de la granja: {n} kilos").format(n=kilos), hacer(self.abonar_con_compost), callado=True,
                       ayuda=tr("El compost de tu granja: el del estiércol y el de la comida que se echa a perder en tus cocinas y los bancales secos del huerto. "
                                "Cada kilo abona como {n} de estiércol, sin pagar nada. Se echa lo que admite el suelo hasta la próxima cosecha.").format(
                           n=G.cifra(AJ("compost_abono"))))]

    def vender_compost(self):
        kg = self.g.existencias("compost")
        total = int(round(kg * AJ("compost_precio")))
        if kg < 1 or total <= 0:
            return tr("No tienes compost que vender.")
        self.g.quitar("compost", kg)
        n = self.g._cobrar(self.p.sis.registro_productos.al_vender("ganado", G.kilos(kg, tr("compost")), total))
        self.p.son("dinero", cat="interfaz")
        return AJ.frase("frases_venta_compost", kilos=G.kilos(kg), euros=euros(n))

    # ------------------------------------------------------------------ el heno y el pienso de tu trigo
    def heno_hoy(self):
        """Los kilos de heno que da hoy una siega del prado, según la estación (cero: no hay hierba que segar)."""
        clave = PRADO.get(G.estacion_clave(self.p))
        return max(0.0, AJ(clave)) if clave else 0.0

    def segado(self):
        return self.st().heno == self.g.temporada_id()

    def segar(self):
        if self.segado():
            return tr("El prado ya está segado esta temporada. Vuelve a crecer para la que viene.")
        kg = self.heno_hoy()
        if kg <= 0:
            return tr("En esta estación el prado no tiene hierba que segar: se siega en primavera y algo en verano.")
        coste = AJ.entero("heno_coste")
        if coste and not self.p.pagar(coste):
            return ""
        st = self.st()
        st.heno = self.g.temporada_id()
        pienso = round(kg * AJ("heno_equivale") / 100.0, 1)
        st.pienso = round(float(st.pienso or 0) + pienso, 2)
        self.p.pasar_horas(AJ("heno_horas"))
        self.p.son(AJ.sonido("sonidos_heno"), cat="interfaz", vol=0.6)
        self._stat("heno", int(kg))
        t = AJ.frase("frases_heno", horas=AJ.entero("heno_horas"), euros=euros(coste), kilos=G.kilos(kg), pienso=G.kilos(pienso))
        riesgo = self.p.sis.riesgos_campo.al_trabajar("siega", horas=AJ("heno_horas"))
        return (t + " " + riesgo).strip()

    def trigo(self):
        """Los kilos de trigo de tu silo (agronomia.py), si tienes silo."""
        return int(self.p.sis.agronomia.existencias("trigo") or 0)

    def coste_corrector(self):
        return int(round(AJ("pienso_corrector") * AJ("corrector_precio")))

    def moler_trigo(self):
        lote = AJ.entero("pienso_trigo")
        if self.trigo() < lote:
            return tr("Para una molienda hacen falta {kilos} de trigo en tu silo, y tienes {hay}.").format(kilos=G.kilos(lote), hay=G.kilos(self.trigo()))
        coste = self.coste_corrector()
        if coste and not self.p.pagar(coste):
            return ""
        self.p.sis.agronomia.quitar("trigo", lote)
        pienso = lote + AJ.entero("pienso_corrector")
        st = self.st()
        st.pienso = round(float(st.pienso or 0) + pienso, 2)
        self.p.pasar_horas(AJ("pienso_horas"))
        self.p.son(AJ.sonido("sonidos_pienso"), cat="interfaz", vol=0.6)
        self._stat("pienso_propio", pienso)
        return AJ.frase("frases_pienso_propio", trigo=G.kilos(lote), corrector=G.kilos(AJ.entero("pienso_corrector")), euros=euros(coste), pienso=G.kilos(pienso))

    # ------------------------------------------------------------------ el digestor de biogás
    def estiercol_dia(self):
        """Los kilos de estiércol que deja tu ganado en un día."""
        return sum(G.num(G.especie(i), "estiercol") * (int(r.get("adultos", 0) or 0) + 0.5 * len(r.get("crias") or []))
                   for i, r in self.st().rebano.items() if G.especie(i) and isinstance(r, dict))

    def biogas_dia(self):
        """Los euros que da hoy el digestor por la electricidad del estiércol de tu ganado."""
        return self.estiercol_dia() * AJ("digestor_kwh_kg") * AJ("kwh_precio")

    def montar_digestor(self):
        st = self.st()
        if st.digestor:
            return tr("Ya tienes digestor de biogás.")
        if not self.p.pagar(AJ.entero("digestor_precio")):
            return ""
        st.digestor = True
        self.p.son(AJ.sonido("sonidos_digestor"), cat="interfaz", vol=0.6)
        return AJ.frase("frases_digestor", euros=euros(AJ.entero("digestor_precio")))

    # ------------------------------------------------------------------ cada día
    def _al_dia(self, dia=None):
        if not self.si():
            return
        st = self.st()
        listas = [x for x in (st.pilas or []) if int(x.get("listo", 0)) <= int(self.p.dia)]
        if listas:
            st.pilas = [x for x in st.pilas if x not in listas]
            kg = round(sum(float(x.get("kg", 0) or 0) for x in listas), 1)
            st.compost = round(float(st.compost or 0) + kg, 2)
            self.g._aviso(AJ.frase("frases_compost_listo", kilos=G.kilos(kg)))
        if st.digestor:
            n = int(round(self.biogas_dia()))
            if n > 0:
                self.g._ingresar(n)
                self._stat("biogas", n)

    # ------------------------------------------------------------------ lo que se dice y el menú
    def estado_txt(self):
        st = self.st()
        partes = []
        sin = self.sin_despiezar()
        if float(sum((st.despiezada or {}).values()) or 0) >= 1:
            partes.append(tr("Carne despiezada en la cámara: {kilos}").format(kilos=G.kilos(sum((st.despiezada or {}).values()))))
        if sin >= 1:
            partes.append(tr("Carne sin despiezar: {kilos}").format(kilos=G.kilos(sin)))
        if self.subproductos_txt():
            partes.append(tr("Para el obrador o el tratante: {lista}").format(lista=self.subproductos_txt()))
        if float(st.compost or 0) >= 1:
            partes.append(tr("Compost hecho: {kilos}").format(kilos=G.kilos(st.compost)))
        for x in st.pilas or []:
            partes.append(tr("Una pila de compost, lista en {dias} días").format(dias=max(0, int(x.get("listo", 0)) - int(self.p.dia))))
        partes.append(tr("Prado segado esta temporada") if self.segado() else tr("El prado da hoy {kilos} de heno").format(kilos=G.kilos(self.heno_hoy())))
        if st.digestor:
            partes.append(tr("Digestor de biogás: unos {euros} al día").format(euros=euros(int(round(self.biogas_dia())))))
        return ". ".join(partes) + "."

    def opciones_granja(self, Opcion_, refrescar=None):
        if not self.si():
            return []
        return [Opcion_(tr("Aprovechar el ganado: despiece, pieles, compost, heno y biogás"), self.menu,
                        ayuda=tr("Despiezar la carne y apartar el sebo, vender las pieles y las plumas, hacer compost con el estiércol, segar el prado, "
                                 "moler tu trigo para pienso y montar un digestor de biogás. Las pieles, la lana, el sebo y las plumas se elaboran en el obrador."))]

    def menu(self):
        app = self.p.app

        def decir(fn):
            def f():
                t = fn()
                if t:
                    app.decir(t, True)
                m.refrescar(False)
            return f

        def ops():
            st = self.st()
            lista = [Opcion(lambda: self.estado_txt(), ayuda=tr("Lo que tienes para aprovechar de tu ganado. Intro lo vuelve a leer."))]
            if self.sin_despiezar() >= 1:
                lista.append(Opcion(lambda: tr("Despiezar la carne de la cámara: {kilos}, unas {horas} horas").format(kilos=G.kilos(self.sin_despiezar()), horas=self.horas_despiece()),
                                    decir(self.despiezar),
                                    ayuda=tr("En cortes, la carne se paga un {p} por ciento más. De las vacas, las ovejas y las cabras sale además sebo, para hacer jabón en el obrador.").format(
                                        p=AJ.entero("despiece_pct"))))
            if self.valor_subproductos() >= 1:
                lista.append(Opcion(lambda: tr("Vender al tratante las pieles, los perniles, el sebo y las plumas: {euros}").format(euros=euros(int(round(self.valor_subproductos())))),
                                    decir(self.vender_subproductos),
                                    ayuda=tr("Al tratante, sin elaborar; los perniles, al precio de la carne. En el obrador, curtidas, curados o hechos jabón y almohadas, valen más.")))
            lista.append(Opcion(lambda: tr("Apilar {kilos} de estiércol para compost").format(kilos=G.kilos(AJ.entero("compost_lote"))), decir(self.apilar_compost),
                                ayuda=tr("En {dias} días se hace compost: pesa la mitad y abona la parcela {n} veces más que el estiércol.").format(
                                    dias=self.compost_dias(), n=G.cifra(AJ("compost_abono")))))
            if self.g.existencias("compost") >= 1:
                if self.p.sis.sanidad_cultivos.cabe_abono() > 0:
                    lista.append(Opcion(tr("Abonar la parcela con el compost"), decir(self.abonar_con_compost),
                                        ayuda=tr("Sube la fertilidad del suelo de tu parcela alquilada. Solo se gasta lo que cabe.")))
                if AJ("compost_precio") > 0:
                    lista.append(Opcion(lambda: tr("Vender el compost: {euros}").format(euros=euros(int(round(self.g.existencias("compost") * AJ("compost_precio"))))),
                                        decir(self.vender_compost), ayuda=tr("A un vivero de la comarca, todo de una vez.")))
            if not self.segado() and self.heno_hoy() > 0:
                lista.append(Opcion(lambda: tr("Segar y empacar el prado: {kilos} de heno por {euros}").format(kilos=G.kilos(self.heno_hoy()), euros=euros(AJ.entero("heno_coste"))),
                                    decir(self.segar),
                                    ayuda=tr("Una vez por temporada, en primavera y en verano. El heno va al almacén de pienso: cada kilo vale como {p} por ciento de un kilo de pienso. Lleva {h} horas.").format(
                                        p=AJ.entero("heno_equivale"), h=AJ.entero("heno_horas"))))
            if self.p.cfg["agronomia"]:
                lista.append(Opcion(lambda: tr("Moler tu trigo para pienso: {trigo} y {euros} de corrector").format(trigo=G.kilos(AJ.entero("pienso_trigo")), euros=euros(self.coste_corrector())),
                                    decir(self.moler_trigo),
                                    ayuda=tr("Con el trigo de tu silo y un corrector de la cooperativa sale pienso para el almacén, más barato que comprarlo. Ahora tienes {hay} de trigo.").format(
                                        hay=G.kilos(self.trigo()))))
            if not st.digestor:
                lista.append(Opcion(tr("Montar un digestor de biogás: {euros}").format(euros=euros(AJ.entero("digestor_precio"))), decir(self.montar_digestor),
                                    ayuda=tr("Saca electricidad del estiércol de cada día y la vende a la red: con tu ganado de ahora, unos {euros} al día, que llegan al banco. "
                                             "El estiércol sigue valiendo como abono.").format(euros=euros(int(round(self.biogas_dia()))))))
            lista.append(Opcion(tr("Volver"), lambda: app.cerrar(m), ayuda=tr("Vuelve a tu granja. También sirve Escape.")))
            return lista
        m = Menu(app, tr("Aprovechar el ganado"), ops)
        app.abrir(m)
        return m


def opciones(si_no):
    return [si_no("ganado_aprovechar", tr("Aprovechar todo el ganado"),
                  tr("Con sí, que es lo de serie, al sacrificar guardas la piel de cada animal y las plumas de las aves; en Tu granja, Aprovechar el ganado, puedes despiezar "
                     "la carne en cortes, que se pagan más, y apartar el sebo; vender las pieles, el sebo y las plumas; hacer compost con el estiércol, que abona más la "
                     "parcela; segar el prado para heno; moler tu trigo para pienso y montar un digestor de biogás que vende electricidad. Las pieles se curten, la lana se "
                     "hila y el sebo se hace jabón en el obrador. Con no, nada de esto. En un servidor en línea, con la vida diaria encendida."),
                  depende="ganaderia")]
