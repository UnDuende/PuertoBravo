"""El agua de riego de tu parcela, la sequía, la helada, el granizo y el seguro agrario de las cosechas.

- El agua: la parcela de la cooperativa riega con la concesión de la comunidad de regantes, unos metros cúbicos por
  estación que se gastan en cada riego (trabajos_mundo.parcela_regar pregunta aquí). Si se acaban, se compran turnos de
  agua sueltos. El riego por goteo de la parcela gasta menos en cada riego y la tierra se seca más despacio (el del huerto
  es otro, en huerto.py). Opción «El agua de riego de la parcela».
- La sequía: cuando pasan muchos días sin llover fuera del verano, la comunidad de regantes declara la sequía: la
  concesión de la estación se recorta, los turnos sueltos cuestan el doble y la tierra se seca más. Acaba cuando llueve.
  El calor del tiempo variado (clima.py) también seca más la tierra.
- La helada: en invierno y en los primeros días de la primavera, alguna noche hiela. Hace daño a lo que no la aguanta (lo
  dice cada cultivo, hortaliza y frutal de los datos, en su campo helada): a la parcela, a los bancales al aire libre (el
  invernadero los protege) y a la flor de los frutales, que ese año dan menos. La protección antiheladas de los frutales
  lo frena mucho.
- El granizo: en primavera y en verano, alguna tormenta trae pedrisco. Estropea lo que está al aire libre y la fruta que
  espera en los árboles. La malla antigranizo de los frutales lo frena mucho.
- El seguro agrario de las cosechas: una cuota cada semana, del banco, por lo que tienes sembrado y plantado. Si hiela o
  graniza, te paga su parte de lo perdido. Solo lo que se lleva el tiempo, no lo que se pierde por no regar. Es la otra
  póliza del seguro agrario: la del ganado está en tu granja (ganaderia.py).

Opciones «El agua de riego de la parcela» y «La sequía, las heladas y el granizo» (El campo, la caza y la pesca). En un
servidor, en la capacidad «vida». Los números y las frases, en trabajos_mundo.json (sección agua_campo) y en el editor.
Subsistema p.sis.agua_campo; el estado en j.agua_campo (estado_campo.py). Su menú, en la cooperativa del campo.
"""
import random

from . import contenido, cultivo, huerto, ocio
from . import trabajos_mundo as TM
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("agua_campo", {
    "dotacion_m3": 2800, "riego_m3": 400, "agua_precio_m3": 0.08, "goteo_precio": 900, "goteo_ahorro": 40,
    "sequia_dias": 10, "sequia_pct": 10, "sequia_corte": 50, "sequia_secado": 30, "calor_secado": 20,
    "helada_pct": 20, "helada_primavera_pct": 15, "helada_primavera_dias": 3, "antiheladas_precio": 1200, "antiheladas_pct": 70,
    "granizo_pct": 3, "granizo_dano": 35, "malla_precio": 1500, "malla_pct": 70,
    "seguro_pct": 3, "seguro_cubre": 70, "seguro_min": 15,
}, {
    "sonidos_helada": ["helada_campo"],
    "sonidos_granizo": ["granizo_campo"],
    "sonidos_agua": ["riego"],
    "frases_sin_agua": [tr("La comunidad de regantes ya no te da más agua esta estación: te quedan {m3} metros cúbicos y un riego pide {riego}. Compra un turno de agua en la cooperativa.")],
    "frases_turno": [tr("Compras a la comunidad de regantes un turno de agua de {m3} metros cúbicos por {euros}.")],
    "frases_goteo": [tr("Tiendes las gomas del riego por goteo por toda la parcela: cada riego gastará menos agua y la tierra se secará más despacio.")],
    "frases_antiheladas": [tr("Instalan en tus frutales la protección antiheladas: ventiladores altos y aspersores que se encienden solos las noches de helada.")],
    "frases_malla": [tr("Tienden sobre tus frutales la malla antigranizo, de poste a poste.")],
    "frases_helada": [tr("Esta noche ha helado en el campo. La escarcha ha quemado {lista}.")],
    "frases_granizo": [tr("Ha caído una granizada sobre el campo. El pedrisco ha estropeado {lista}.")],
    "frases_sequia": [tr("La comunidad de regantes declara la sequía: lleva {dias} días sin llover. La concesión de agua se recorta y la tierra se seca antes.")],
    "frases_sequia_fin": [tr("Por fin llueve en el campo: la comunidad de regantes da por acabada la sequía.")],
    "frases_seguro_alta": [tr("Aseguras tus cosechas contra la helada y el granizo: pagas {euros} cada semana, del banco, y te cubre el {pct} por ciento de lo que se lleve el tiempo.")],
    "frases_seguro_baja": [tr("Das de baja el seguro agrario de las cosechas.")],
    "frases_seguro_paga": [tr("El seguro agrario de las cosechas te ingresa {euros} en el banco por los daños.")],
    "frases_seguro_impago": [tr("No te llega el dinero del banco para la cuota del seguro de las cosechas: te dan de baja.")],
}, cero=("goteo_ahorro", "sequia_pct", "sequia_corte", "sequia_secado", "calor_secado", "helada_pct", "helada_primavera_pct", "helada_primavera_dias",
         "antiheladas_pct", "granizo_pct", "granizo_dano", "malla_pct", "seguro_min", "agua_precio_m3"))

DESASTRES = {"no": 0.0, "pocos": 0.5, "normal": 1.0, "muchos": 1.5}


def helada_de(d):
    """Lo que le quita una helada a un cultivo, una hortaliza o un frutal: su campo helada de los datos (de 0 a 100)."""
    return max(0.0, min(100.0, cultivo.num(d, "helada", 0)))


@registrar
class AguaCampo(Subsistema):
    nombre = "agua_campo"

    def __init__(self, p):
        super().__init__(p)
        self._azar = random.Random()                       # sus tiradas no tocan el azar del resto del juego

    def conectar(self, eventos):
        eventos.escuchar("dia_nuevo", self._al_dia)

    @property
    def st(self):
        return self.j.agua_campo

    def permitido(self):
        return TM.activo(self.p) and contenido.permite(self.p, "agua_campo")

    def riego_si(self):
        return bool(self.p.cfg["agua_riego"]) and self.permitido()

    def fuerza(self):
        """Cuánto pasan la sequía, la helada y el granizo: 0 apagados, 1 lo de serie."""
        return DESASTRES.get(self.p.cfg["desastres_campo"], 1.0) if self.permitido() else 0.0

    def _stat(self, k, n=1):
        stats = dict(self.st.stats or {})
        stats[k] = int(stats.get(k, 0) or 0) + int(n)
        self.st.stats = stats

    # ------------------------------------------------------------------ el agua de riego
    def periodo(self):
        est, _, n = ocio.estacion(self.p)
        return f"{(int(self.p.dia) - 1) // max(1, n * 4)}-{est}"

    def dotacion(self):
        """Los metros cúbicos que te quedan esta estación. Cada estación la comunidad de regantes da la concesión entera,
        recortada si hay sequía."""
        st = self.st
        if st.periodo != self.periodo():
            st.periodo = self.periodo()
            corte = AJ("sequia_corte") / 100.0 if st.sequia else 0.0
            st.dotacion = int(AJ.entero("dotacion_m3") * (1.0 - corte))
        return int(st.dotacion or 0)

    def m3_riego(self):
        return max(1, int(round(AJ("riego_m3") * (1.0 - (AJ("goteo_ahorro") / 100.0 if self.st.goteo else 0.0)))))

    def al_regar(self):
        """La parcela va a regar: gasta el agua de un riego. Devuelve por qué no se puede, o nada si se ha podido."""
        if not self.riego_si():
            return ""
        hay, pide = self.dotacion(), self.m3_riego()
        if hay < pide:
            return AJ.frase("frases_sin_agua", m3=hay, riego=pide)
        self.st.dotacion = hay - pide
        self._stat("m3_regados", pide)
        return ""

    def precio_turno(self):
        return max(1, int(round(AJ("riego_m3") * AJ("agua_precio_m3") * (2.0 if self.st.sequia else 1.0))))

    def comprar_turno(self):
        p = self.p
        if not p.pagar(self.precio_turno()):
            return None
        n = AJ.entero("riego_m3")
        self.st.dotacion = self.dotacion() + n
        self._stat("turnos")
        p.son(AJ.sonido("sonidos_agua", self._azar), cat="interfaz", vol=0.5)
        p.decir(AJ.frase("frases_turno", m3=n, euros=euros(self.precio_turno())), True)

    def secado(self):
        """Lo que multiplica lo que se seca cada día la tierra de la parcela: el goteo, la sequía y el calor."""
        f = 1.0 - (AJ("goteo_ahorro") / 100.0 if self.st.goteo else 0.0)
        if self.fuerza():
            if self.st.sequia:
                f *= 1.0 + AJ("sequia_secado") / 100.0
            if self.p.cl_es("calor"):
                f *= 1.0 + AJ("calor_secado") / 100.0
        return f

    def _comprar(self, clave, precio, frase):
        p = self.p
        if getattr(self.st, clave):
            return p.decir(tr("Eso ya lo tienes."), True)
        if not p.pagar(precio):
            return None
        setattr(self.st, clave, True)
        p.son("martillo", cat="interfaz")
        p.decir(AJ.frase(frase), True)

    def comprar_goteo(self):
        return self._comprar("goteo", AJ.entero("goteo_precio"), "frases_goteo")

    def comprar_antiheladas(self):
        return self._comprar("antiheladas", AJ.entero("antiheladas_precio"), "frases_antiheladas")

    def comprar_malla(self):
        return self._comprar("malla", AJ.entero("malla_precio"), "frases_malla")

    # ------------------------------------------------------------------ la sequía, la helada y el granizo
    def _sequia(self, est):
        st, f = self.st, self.fuerza()
        if self.p.lluvia:
            st.sin_lluvia = 0
            if st.sequia and not st.sequia_suceso:
                st.sequia = False
                self.p.decir(AJ.frase("frases_sequia_fin"))
            return
        if est != "verano":
            st.sin_lluvia = int(st.sin_lluvia or 0) + 1
        if not st.sequia and f and int(st.sin_lluvia) >= AJ.entero("sequia_dias") and self._azar.random() * 100 < AJ("sequia_pct") * f:
            self._declarar()
            self.p.son("notificacion", cat="interfaz")
            self.p.decir(AJ.frase("frases_sequia", dias=int(st.sin_lluvia)))

    def _declarar(self):
        st = self.st
        dotacion = self.dotacion()                               # antes de declararla: la concesión de una estación nueva ya viene recortada si la hay
        st.sequia = True
        st.dotacion = int(dotacion * (1.0 - AJ("sequia_corte") / 100.0))
        self._stat("sequias")

    def sequia_del_suceso(self, hay):
        """La sequía de un suceso por fases (sucesos_fases.py) es la misma: si ya la había, pasa a ser la suya, y acaba con él.
        Con los desastres del campo apagados, no llega aquí."""
        st = self.st
        if hay and not st.sequia_suceso and self.fuerza():
            st.sequia_suceso = True
            if not st.sequia:
                self._declarar()
        elif not hay and st.sequia_suceso:
            st.sequia_suceso = st.sequia = False
            st.sin_lluvia = 0

    def _valor_frutal(self, f, x):
        return int(x.get("n", 0) or 0) * cultivo.num(f, "kg", 10) * cultivo.num(f, "precio_kg", 1)

    def _danar(self, que, est):
        """Una helada o una granizada: daña lo que esté al aire libre. Devuelve (nombres de lo dañado, euros perdidos)."""
        p, hu = self.p, self.p.sis.huerto
        nombres, perdido = [], 0.0

        def dano(d):
            return helada_de(d) if que == "helada" else AJ("granizo_dano")
        c = p.parcela_cultivo() if TM.activo(p) and p.parcela_tiene() else None
        if c is not None and dano(c) > 0:
            pa = p.parcela()
            antes = float(pa.get("salud", 100))
            cultivo.danar(pa, dano(c))
            perdido += (antes - float(pa["salud"])) / 100.0 * cultivo.num(c, "kg", 100) * cultivo.num(c, "precio_kg", 1)
            nombres.append(tr("{cultivo} de tu parcela").format(cultivo=c["nombre"]))
        if hu.si():
            for b in hu.bancales():
                h = huerto.hortaliza(b.get("cultivo"))
                if h is None or b.get("invernadero") or dano(h) <= 0:
                    continue
                antes = float(b.get("salud", 100))
                if cultivo.danar(b, dano(h)):
                    b.clear()
                    b.update(cultivo=None, invernadero=False)
                perdido += (antes - float(b.get("salud", 0) or 0)) / 100.0 * cultivo.num(h, "kg", 10) * cultivo.num(h, "precio_kg", 1)
                if h["nombre"] not in nombres:
                    nombres.append(h["nombre"])
        if hu.si_frutales():
            frena = AJ("antiheladas_pct" if que == "helada" else "malla_pct") / 100.0 if (self.st.antiheladas if que == "helada" else self.st.malla) else 0.0
            for f in huerto.FRUTALES:
                x = hu.frutales().get(f["id"])
                if not x or not int(x.get("n", 0) or 0) or (est in (f.get("cosecha") or []) and int(x.get("cosechado", -1)) == hu.anio()):
                    continue                                   # ya cosechados esta estación: lo de este año está a salvo
                if que == "helada" and est != "primavera" and "invierno" not in (f.get("cosecha") or []):
                    continue                                   # en invierno solo sufre lo que tiene la fruta en el árbol
                pct = dano(f) * (1.0 - frena)
                if pct < 1:
                    continue
                x["tiempo"] = min(100.0, float(x.get("tiempo", 0) or 0) + pct)      # lo perdido de su próxima cosecha
                perdido += pct / 100.0 * self._valor_frutal(f, x)
                nombres.append(tr("la flor de tus {arboles}").format(arboles=f["arboles"]) if que == "helada" and est == "primavera" else tr("la fruta de tus {arboles}").format(arboles=f["arboles"]))
        return nombres, int(round(perdido))

    def _tiempo(self, est, dia_est):
        f = self.fuerza()
        if not f:
            return
        helada = AJ("helada_pct") if est == "invierno" else AJ("helada_primavera_pct") if est == "primavera" and dia_est <= AJ.entero("helada_primavera_dias") else 0.0
        if helada and self._azar.random() * 100 < helada * f:
            self._suceso("helada", est)
        elif est in ("primavera", "verano") and self._azar.random() * 100 < AJ("granizo_pct") * f:
            self._suceso("granizo", est)

    def _suceso(self, que, est):
        nombres, perdido = self._danar(que, est)
        self._stat(que + "s")
        if not nombres:
            return
        self.p.son(AJ.sonido("sonidos_" + que, self._azar), cat="interfaz")
        self.p.decir(AJ.frase("frases_" + que, lista=", ".join(nombres)))
        self._indemnizar(perdido)

    def factor_frutal(self, x):
        """Lo que queda de la próxima cosecha de unos frutales después de las heladas y el granizo (huerto.coger_frutales, que
        lo pone a cero al recoger)."""
        return max(0.0, 100.0 - float(x.get("tiempo", 0) or 0)) / 100.0

    # ------------------------------------------------------------------ el seguro agrario de las cosechas
    def valor_asegurado(self):
        """Lo que vale lo que tienes sembrado y plantado, a precio de la cooperativa: sobre esto se calcula la cuota."""
        p, hu = self.p, self.p.sis.huerto
        v = 0.0
        c = p.parcela_cultivo() if TM.activo(p) and p.parcela_tiene() else None
        if c is not None:
            v += cultivo.num(c, "kg", 100) * cultivo.num(c, "precio_kg", 1)
        if hu.si():
            for b in hu.bancales():
                h = huerto.hortaliza(b.get("cultivo"))
                if h is not None and not b.get("invernadero"):
                    v += cultivo.num(h, "kg", 10) * cultivo.num(h, "precio_kg", 1)
        if hu.si_frutales():
            v += sum(self._valor_frutal(f, hu.frutales()[f["id"]]) for f in huerto.FRUTALES if f["id"] in hu.frutales())
        return int(round(v))

    def cuota_seguro(self):
        return max(1, int(round(self.valor_asegurado() * AJ("seguro_pct") / 100.0)))

    def seguro(self):
        """Dar de alta o de baja el seguro de las cosechas. La primera cuota se paga al darse de alta."""
        p, st = self.p, self.st
        if st.seguro:
            st.seguro = False
            return p.decir(AJ.frase("frases_seguro_baja"), True)
        if not self.valor_asegurado():
            return p.decir(tr("No tienes nada sembrado ni plantado que asegurar."), True)
        if not p.pagar(self.cuota_seguro()):
            return None
        st.seguro, st.seguro_dia = True, int(p.dia)
        p.son("sello_documentos", cat="interfaz", vol=0.6)
        p.decir(AJ.frase("frases_seguro_alta", euros=euros(self.cuota_seguro()), pct=AJ.entero("seguro_cubre")), True)

    def _indemnizar(self, perdido):
        if not self.st.seguro:
            return 0
        n = int(round(perdido * AJ("seguro_cubre") / 100.0))
        if n < AJ.entero("seguro_min"):
            return 0
        contenido.ingreso(self.p, "vida", n)
        self.j.banco += n
        self._stat("seguro_cobrado", n)
        self.p.son("dinero", cat="interfaz")
        self.p.decir(AJ.frase("frases_seguro_paga", euros=euros(n)))
        return n

    def _cuota_dia(self, dia):
        st = self.st
        if not st.seguro or dia == int(st.seguro_dia) or (dia - int(st.seguro_dia)) % 7:
            return
        cuota = self.cuota_seguro()
        if self.j.banco >= cuota:
            self.j.banco -= cuota
        else:
            st.seguro = False
            self.p.decir(AJ.frase("frases_seguro_impago"))

    def _al_dia(self, dia=None):
        if not self.permitido():
            return
        est, dia_est, _ = ocio.estacion(self.p)
        self._cuota_dia(int(self.p.dia))
        self._sequia(est)
        self._tiempo(est, dia_est)

    # ------------------------------------------------------------------ textos y menús
    def estado_txt(self):
        partes = []
        if self.riego_si():
            partes.append(tr("Agua de riego de tu parcela: te quedan {m3} metros cúbicos esta estación; un riego gasta {r}").format(m3=self.dotacion(), r=self.m3_riego()))
        if self.st.sequia:
            partes.append(tr("hay sequía declarada"))
        if self.st.seguro:
            partes.append(tr("tus cosechas están aseguradas por {e} a la semana").format(e=euros(self.cuota_seguro())))
        return (". ".join(partes) + ".") if partes else ""

    def opciones_campo(self, Opcion_):
        """En el móvil, en El campo: cuánta agua te queda, la sequía y el seguro."""
        if not self.estado_txt():
            return []
        return [Opcion_(lambda: self.estado_txt(), ayuda=tr("El agua de riego, la sequía y el seguro de las cosechas. Se arregla en la cooperativa del campo."))]

    def opciones_lugar(self, l):
        """En la cooperativa del campo (oficios_jugados.extras)."""
        if not self.permitido() or l is None or TM.campo_de(l) is None or not (self.riego_si() or self.fuerza()):
            return []
        return [Opcion(tr("El agua de riego, el tiempo y el seguro de las cosechas"), self.menu,
                       ayuda=tr("La concesión de agua de tu parcela y los turnos sueltos, el riego por goteo de la parcela, la protección antiheladas y la malla "
                                "antigranizo de tus frutales, y el seguro agrario de las cosechas contra la helada y el granizo."))]

    def menu(self):
        app = self.p.app

        def hacer(fn):
            return lambda: (fn(), m.refrescar(False))

        def ops():
            st = self.st
            lista = []
            if self.estado_txt():
                lista.append(Opcion(lambda: self.estado_txt(), ayuda=tr("Cómo está lo tuyo. Intro lo vuelve a leer.")))
            if self.riego_si():
                lista.append(Opcion(lambda: tr("Comprar un turno de agua de {m3} metros cúbicos: {e}").format(m3=AJ.entero("riego_m3"), e=euros(self.precio_turno())),
                                    hacer(self.comprar_turno), callado=True,
                                    ayuda=tr("Cada estación la comunidad de regantes te da {m3} metros cúbicos para tu parcela. Si se acaban, se compran turnos sueltos; "
                                             "con sequía, cuestan el doble.").format(m3=AJ.entero("dotacion_m3"))))
                if not st.goteo:
                    lista.append(Opcion(tr("Poner riego por goteo en la parcela: {e}").format(e=euros(AJ.entero("goteo_precio"))), hacer(self.comprar_goteo), callado=True,
                                        ayuda=tr("Cada riego gasta un {pct} por ciento menos de agua y la tierra se seca más despacio.").format(pct=AJ.entero("goteo_ahorro"))))
            if self.fuerza() and self.p.sis.huerto.si_frutales():
                if not st.antiheladas:
                    lista.append(Opcion(tr("Poner protección antiheladas en tus frutales: {e}").format(e=euros(AJ.entero("antiheladas_precio"))), hacer(self.comprar_antiheladas), callado=True,
                                        ayuda=tr("Las heladas de invierno y de principios de la primavera queman la flor y la fruta. Esto les quita un {pct} por ciento del daño.").format(pct=AJ.entero("antiheladas_pct"))))
                if not st.malla:
                    lista.append(Opcion(tr("Poner malla antigranizo en tus frutales: {e}").format(e=euros(AJ.entero("malla_precio"))), hacer(self.comprar_malla), callado=True,
                                        ayuda=tr("El granizo de las tormentas de primavera y verano estropea la fruta. La malla le quita un {pct} por ciento del daño.").format(pct=AJ.entero("malla_pct"))))
            if self.fuerza():
                lista.append(Opcion(lambda: tr("Dar de baja el seguro de las cosechas") if st.seguro else tr("Asegurar tus cosechas: {e} a la semana").format(e=euros(self.cuota_seguro())),
                                    hacer(self.seguro), callado=True,
                                    ayuda=tr("Contra la helada y el granizo, para tu parcela, tu huerto y tus frutales. La cuota sale del banco cada semana y depende de lo que tengas "
                                             "sembrado y plantado. Si hiela o graniza, paga el {pct} por ciento de lo perdido. Lo que se pierde por no regar o no escardar no lo cubre. "
                                             "El seguro del ganado se hace en tu granja.").format(pct=AJ.entero("seguro_cubre"))))
            return lista + [Opcion(tr("Volver"), lambda: app.cerrar(m))]
        m = Menu(app, tr("El agua de riego, el tiempo y el seguro de las cosechas"), ops)
        app.abrir(m)
        return m


def opciones(si_no, lista_p, D):
    return [si_no("agua_riego", tr("El agua de riego de la parcela"),
                  tr("Con sí, que es lo de serie, tu parcela riega con la concesión de la comunidad de regantes: unos metros cúbicos cada estación, que se gastan en cada riego. "
                     "Si se acaban, se compran turnos sueltos en la cooperativa, y el riego por goteo de la parcela gasta menos. Con no, el agua no se cuenta."),
                  depende=D("trabajos_mundo")),
            lista_p("desastres_campo", tr("La sequía, las heladas y el granizo"),
                    {"normal": tr("normal"), "pocos": tr("pocos, la mitad"), "muchos": tr("muchos, la mitad más"), "no": tr("no")},
                    tr("Con normal, que es lo de serie, el tiempo también cuenta en el campo: si pasan muchos días sin llover fuera del verano se declara la sequía, que recorta "
                       "el agua y seca la tierra; en invierno y al empezar la primavera alguna noche hiela y quema lo que no aguanta el frío, y la flor de los frutales; en primavera "
                       "y en verano, alguna tormenta trae granizo. Se protegen los frutales con antiheladas y malla, y las cosechas se aseguran en la cooperativa. "
                       "Con pocos, pasa la mitad; con muchos, la mitad más; con no, nada de esto."),
                    depende=D("trabajos_mundo"))]
