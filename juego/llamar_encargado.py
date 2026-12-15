"""Llamar a tus encargados desde el móvil y mandarles cosas sin ir al local.

En el móvil, «Llamar a tus encargados»: tus negocios comprados con encargado o con alguien de tu banda llevándolos
(banda_negocios.py), y los locales tomados que llevas tú con encargado (locales.py), también si el encargado es el antiguo
dueño (antiguo_dueno.py). Los que no tienen a nadie salen con una frase que lo dice. Al llamar suena el móvil, contesta
quien lo lleva, por su nombre, y le mandas:

- Género para una sección, eligiendo cuánto (un cuarto, la mitad, hasta llenar u otra cantidad), normal o urgente, con el
  precio dicho antes, y quién lo paga: tú o la caja del local. Llega con el repartidor (clientela.py) o al momento.
- Los precios y el horario, con las mismas condiciones que en el local (el horario ampliado pide un empleado).
- Cerrar hoy, que no vende ni gasta género hasta mañana y sale en el parte, o volver a abrir.
- Limpiar a fondo y espiar a la competencia (negocios_vivos.py), que hace su plantilla sin que pierdas tus horas.
- Cómo va: el género de cada sección, las ventas de hoy, la nota y lo que tiene pendiente; y atender esos avisos.

Lo que pide estar allí (atender el mostrador, mejorar el local, la tapadera, contratar o despedir) se dice que es en
persona. Quien contesta no es un robot: de madrugada, o si le llamas demasiadas veces en un día, se queja (los de tu banda
pierden algo de lealtad y el antiguo dueño te guarda más rencor), y pasado un tope ya no coge el teléfono. Uno de tu banda
con poca lealtad puede quedarse parte del género que pide, como con la caja de sus turnos (banda_negocios.sisa).

Opción «Llamar a tus encargados desde el móvil» (Vida, reputación y consecuencias). En línea va con la capacidad
«negocios» (contenido.py). Subsistema p.sis.llamar_encargado; el estado en j.llamar_encargado (estado_evolucion.py). Los
números y las frases, en evolucion.json (sección llamar_encargado) y en el editor.
"""
import random

from . import contenido, dependiente, gente, locales, negocios_vivos
from .i18n import tr
from .ajustes import Ajustes
from .subsistemas import Subsistema, registrar
from .menus import Menu, Opcion, pedir_numero
from .formato import euros

AJ = Ajustes("llamar_encargado", {
    "madrugada_desde": 0, "madrugada_hasta": 7, "llamadas_dia": 3, "llamadas_tope": 6, "queja_lealtad": 2, "queja_rencor": 3,
    "cuarto_pct": 25, "mitad_pct": 50,
}, {
    "frases_contesta": [tr("«{local}, dígame.» Es {n}, tu encargado."), tr("«¿Sí? Aquí {n}, en {local}. ¿Qué necesitas?»")],
    "frases_contesta_banda": [tr("«¡Jefe! Aquí {n}, en {local}. Tú dirás.»"), tr("«Dime, jefe», contesta {n} desde {local}.")],
    "frases_contesta_dueno": [tr("«{local}, dígame», contesta {n}, sin muchas ganas: todavía no te lo perdona del todo.")],
    "frases_madrugada": [tr("«¿Sabes la hora que es? Estaba dormid{o}», protesta {n}. «Bueno, dime.»"),
                         tr("«Son las tantas, jefe. Esto podía esperar a mañana», se queja {n}.")],
    "frases_pesado": [tr("«¿Otra vez tú? Así no hay quien atienda a la clientela», se queja {n}."),
                      tr("«Jefe, que me llamas cada rato y tengo la tienda llena», protesta {n}.")],
    "frases_no_contesta": [tr("Suena y suena, pero {n} no coge el teléfono: hoy ya le has llamado demasiadas veces."),
                           tr("Salta el buzón de voz de {n}. Por hoy, ya no te lo coge.")],
    "frases_hecho": [tr("«Hecho.»"), tr("«Entendido, me pongo con ello.»"), tr("«Como digas.»")],
    "frases_cerrar": [tr("«Bajo la persiana y hasta mañana.» {local} cierra por hoy.")],
    "frases_abrir": [tr("«Subo la persiana otra vez.» {local} vuelve a abrir hoy.")],
    "frases_lleno": [tr("«Las estanterías de {seccion} están llenas, o lo que falta ya viene de camino. No cabe más.»")],
    "frases_en_persona": [tr("«Eso tendrás que venir a verlo en persona.»")],
    "frases_como_va": [tr("«Te cuento cómo va», dice {n}."), tr("«Pues mira», empieza {n}.")],
}, cero=("madrugada_desde", "queja_lealtad", "queja_rencor"))

_AZAR = random.Random()                                         # sus frases no tocan el azar del resto del juego


def _cfg(p, k, serie):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


def _hora(p):
    return int(p.reloj // 60) % 24


def _genero_de_nombre(n):
    """El antiguo dueño se llama como dicen los datos, con su artículo («doña Pilar», «el señor Ortega»)."""
    return "m" if str(n).lower().startswith(("la ", "doña ")) else "h"


@registrar
class LlamarEncargado(Subsistema):
    nombre = "llamar_encargado"

    # ------------------------------------------------------------------ qué cuenta
    def activo(self):
        return bool(_cfg(self.p, "llamar_encargados", True))

    def permitido(self):
        return contenido.permite(self.p, "llamar_encargado")

    def _tomado(self, l):
        """El estado de un local tomado que llevas tú, o None."""
        e = (self.j.locales or {}).get(l.id)
        return e if isinstance(e, dict) and e.get("modo") == "propio" else None

    def negocios(self):
        """Tus negocios a los que se puede llamar: los comprados y los tomados que llevas tú."""
        p = self.p
        out = list(p.negocios_tuyos())
        out += [l for l, e in locales.tomados(p) if e.get("modo") == "propio" and all(l is not x for x in out)]
        return out

    def _contratado(self, l):
        """El encargado que contrataste para ese negocio: siempre el mismo, con su nombre."""
        st = self.j.llamar_encargado
        x = st.nombres.get(l.id)
        if not isinstance(x, dict) or not x.get("n"):
            rng = random.Random(f"encargado:{getattr(self.j, 'semilla', 0)}:{l.id}")
            g = rng.choice("hm")
            x = st.nombres[l.id] = {"n": rng.choice(gente.nombres(g) or (["Lola"] if g == "m" else ["Paco"])), "g": g}
        return {"n": x["n"], "g": "m" if x.get("g") == "m" else "h"}

    def encargado(self, l):
        """Quién contesta en ese negocio: {"n", "g", "de": "banda" | "dueno" | "encargado", "f": su ficha si es de tu banda},
        o None si no hay a quién llamar."""
        p = self.p
        e = self._tomado(l)
        if e is not None:
            if not e.get("encargado"):
                return None
            if e.get("dueno_encargado"):
                n = e.get("dueno") or tr("el dueño")
                return {"n": n, "g": _genero_de_nombre(n), "de": "dueno"}
            return dict(self._contratado(l), de="encargado")
        if l.id not in p.j.propiedades:
            return None
        bn = p.sis.banda_negocios
        f = bn.ahora(l) or bn.quien(l, "dia") or bn.quien(l, "noche")
        if f is not None:
            return {"n": f["n"], "g": "m" if f.get("g") == "m" else "h", "de": "banda", "f": f}
        if p.hon_emp(l).get("encargado"):
            return dict(self._contratado(l), de="encargado")
        return None

    def _empresa(self, l):
        """Donde se guardan los precios, el horario y la gente de ese negocio."""
        return self._tomado(l) or self.p.hon_emp(l)

    def _estado_genero(self, l):
        return locales.estado(self.p, l) if self._tomado(l) else locales.estado_comprado(self.p, l)

    def _ingreso(self, l):
        return locales.ingreso(self.p, l) if self._tomado(l) else self.p.ingreso_negocio(l)

    # ------------------------------------------------------------------ la llamada
    def _madrugada(self, hora):
        a, b = AJ.entero("madrugada_desde") % 24, AJ.entero("madrugada_hasta") % 24
        return a <= hora < b if a <= b else (hora >= a or hora < b)

    def llamadas_hoy(self, l):
        st = self.j.llamar_encargado
        return int(st.llamadas.get(l.id, 0)) if st.dia == self.p.dia else 0

    def _contar(self, l):
        st = self.j.llamar_encargado
        if st.dia != self.p.dia:
            st.dia, st.llamadas = self.p.dia, {}
        st.llamadas[l.id] = int(st.llamadas.get(l.id, 0)) + 1
        return st.llamadas[l.id]

    def _queja(self, l, enc):
        """Le has molestado: a los tuyos les baja la lealtad y al antiguo dueño le sube el rencor."""
        if enc.get("f") is not None:
            enc["f"]["lealtad"] = max(0, int(enc["f"].get("lealtad", 50)) - AJ.entero("queja_lealtad"))
        elif enc["de"] == "dueno":
            e = self._tomado(l)
            if e is not None:
                e["rencor"] = min(100.0, float(e.get("rencor", 0)) + AJ("queja_rencor"))

    def contestar(self, l, enc, hora=None):
        """Lo que pasa al llamar: (si lo coge, la frase con la que contesta o la que dice que no lo coge)."""
        hora = _hora(self.p) if hora is None else hora
        n = self._contar(l)
        kw = {"n": enc["n"], "local": l.nombre, "o": "a" if enc["g"] == "m" else "o"}
        if n > AJ.entero("llamadas_tope"):
            return False, AJ.frase("frases_no_contesta", _AZAR, **kw)
        clave = {"banda": "frases_contesta_banda", "dueno": "frases_contesta_dueno"}.get(enc["de"], "frases_contesta")
        madrugada = self._madrugada(hora)
        if madrugada or n > AJ.entero("llamadas_dia"):
            self._queja(l, enc)
            clave = "frases_madrugada" if madrugada else "frases_pesado"
        return True, AJ.frase(clave, _AZAR, **kw)

    def sin_encargado_txt(self, l):
        return tr("En {local} no hay encargado a quien llamar. Pónselo en el propio local, o que lo lleve alguien de tu banda.").format(local=l.nombre)

    def llamar(self, l):
        """Llamas al encargado de un negocio: suena, contesta y se abre lo que le puedes mandar. Devuelve el menú, o None."""
        p, app = self.p, self.p.app
        enc = self.encargado(l)
        if enc is None:
            app.son("error")
            app.decir(self.sin_encargado_txt(l), True)
            return None
        p.son("movil", cat="interfaz", vol=0.6)
        coge, frase = self.contestar(l, enc)
        if not coge:
            app.decir(frase, True)
            return None

        def ops():
            return self._opciones_llamada(l, enc, lambda: m)
        m = Menu(app, lambda: tr("Hablas con {n}, de {local}").format(n=enc["n"], local=l.nombre), ops,
                 intro=tr("F1 explica cada cosa. Colgar, o Escape, termina la llamada"))
        m.antes = frase
        app.abrir(m)
        return m

    def _volver_a(self, m):
        """Cierra lo abierto encima de la llamada y vuelve a ella."""
        app = self.p.app
        while m in app.pila and app.pila[-1] is not m:
            app.cerrar(app.pila[-1])

    def _hecho(self, enc, l):
        self.p.decir(AJ.frase("frases_hecho", _AZAR, n=enc["n"], local=l.nombre))

    def _opciones_llamada(self, l, enc, menu):
        p = self.p
        cl = p.sis.clientela
        lista = []
        if locales.mostrador_local(p, l) and locales.secciones_genero(p, l, self._estado_genero(l)):
            lista.append(Opcion(tr("Pedir género"), lambda: self.menu_genero(l, enc, menu()),
                                ayuda=tr("Eliges la sección, cuánto, si es normal o urgente y quién lo paga, con el precio dicho antes de pedirlo. "
                                         "Lo trae el repartidor, o llega al momento si así lo tienes en Opciones.")))
        lista += [Opcion(lambda: tr("Precios: {pre}").format(pre=self._empresa(l).get("precios", "normales")), lambda: self.menu_precios(l, enc, menu()),
                         ayuda=tr("Bajos, normales o altos. Con precios altos se gana más en cada venta, pero entra menos gente; con bajos, al revés.")),
                  Opcion(lambda: tr("Horario: {h}").format(h=self._empresa(l).get("horario", "normal")), lambda: self.menu_horario(l, enc, menu()),
                         ayuda=tr("Normal o ampliado. El ampliado abre más horas y da más, pero necesita al menos un empleado.")),
                  Opcion(lambda: tr("Abrir hoy: lo mandaste cerrar") if cl.cerrado_hoy(l) else tr("Cerrar hoy"), lambda: self.cerrar_abrir(l, enc, menu()), callado=True,
                         ayuda=tr("Cerrado no entra nadie ni se gasta género, y lo de hoy se queda en lo vendido hasta que cerró; sale en el parte. "
                                  "Mañana vuelve a abrir solo. Si lo cerraste, aquí lo vuelves a abrir hoy."))]
        nv = p.sis.negocios_vivos
        if nv.activo() and nv._mio(l):
            lista += [Opcion(tr("Que limpien a fondo: {euros}").format(euros=euros(negocios_vivos.AJ.entero("limpiar_precio"))), lambda: self.limpiar(l, enc, menu()), callado=True,
                             ayuda=tr("Lo hace la plantilla y tú no pierdes tus horas. Un local limpio pasa las inspecciones y gusta más.")),
                      Opcion(tr("Que espíen a la competencia: {euros}").format(euros=euros(negocios_vivos.AJ.entero("espiar_precio"))), lambda: self.espiar(l, enc, menu()), callado=True,
                             ayuda=tr("Unos días de ventaja: viene algo más de gente."))]
        lista += p.sis.afluencia.opciones_lugar(l)                 # organizar un evento: un concierto, unas rebajas... (afluencia.py)
        lista.append(Opcion(tr("Preguntar cómo va"), lambda: self.p.app.decir(self.como_va(l, enc), True),
                            ayuda=tr("El género que queda en cada sección, las ventas de hoy, la nota y lo que tiene pendiente.")))
        if cl.avisos_de(l):
            lista.append(Opcion(lambda: tr("Lo que tiene pendiente: {n}").format(n=len(cl.avisos_de(l))), lambda: cl.menu_avisos(local=l),
                                ayuda=tr("Los avisos de este negocio que esperan tu respuesta: los decides aquí mismo, como en Avisos de tus negocios.")))
        lista += [Opcion(tr("Lo que hay que hacer en persona"), lambda: self.p.app.decir(self.en_persona_txt(l, enc), True),
                         ayuda=tr("Atender el mostrador, mejorar el local, la tapadera, contratar o despedir: eso se hace yendo al local.")),
                  Opcion(tr("Colgar"), lambda: self.colgar(menu()), callado=True, ayuda=tr("Termina la llamada. También sirve Escape."))]
        return lista

    def colgar(self, m):
        self.p.son("menu_atras", cat="interfaz")
        self.p.app.cerrar(m)

    def en_persona_txt(self, l, enc):
        return AJ.frase("frases_en_persona", _AZAR, n=enc["n"], local=l.nombre) + " " + tr(
            "Atender detrás del mostrador, mejorar {local}, la tapadera, contratar o despedir: eso, yendo tú al local.").format(local=l.nombre)

    # ------------------------------------------------------------------ precios, horario y cerrar
    def poner_precios(self, l, valor):
        """Cambia los precios con las reglas del local. Devuelve si han quedado así."""
        if self._tomado(l):
            locales.precios(self.p, l, valor)
        else:
            self.p.hon_precios(l, valor)
        return self._empresa(l).get("precios") == valor

    def poner_horario(self, l, valor):
        if self._tomado(l):
            locales.horario(self.p, l, valor)
        else:
            self.p.hon_horario(l, valor)
        return self._empresa(l).get("horario") == valor

    def menu_precios(self, l, enc, llamada):
        app = self.p.app

        def poner(valor):
            def f():
                self._volver_a(llamada)
                if self.poner_precios(l, valor):
                    self._hecho(enc, l)
            return f
        textos = {"bajos": (tr("Bajos"), tr("Se gana menos en cada venta, pero entra más gente y el negocio gana nombre.")),
                  "normales": (tr("Normales"), tr("Lo de siempre.")),
                  "altos": (tr("Altos"), tr("Se gana más en cada venta, pero entra menos gente y hay quien se queja."))}
        app.abrir(Menu(app, tr("Precios de {local}").format(local=l.nombre),
                       [Opcion(t, poner(k), callado=True, ayuda=a) for k, (t, a) in textos.items()]))

    def menu_horario(self, l, enc, llamada):
        app = self.p.app

        def poner(valor):
            def f():
                self._volver_a(llamada)
                if self.poner_horario(l, valor):
                    self._hecho(enc, l)
            return f
        app.abrir(Menu(app, tr("Horario de {local}").format(local=l.nombre), [
            Opcion(tr("Normal"), poner("normal"), callado=True, ayuda=tr("Abre las horas de siempre.")),
            Opcion(tr("Ampliado"), poner("ampliado"), callado=True, ayuda=tr("Abre más horas y da más, pero necesita al menos un empleado."))]))

    def cerrar_abrir(self, l, enc, llamada):
        p, cl = self.p, self.p.sis.clientela
        if cl.cerrado_hoy(l):
            cl.abrir_hoy(l)
            p.son("menu_ok", cat="interfaz")
            p.app.decir(AJ.frase("frases_abrir", _AZAR, n=enc["n"], local=l.nombre), True)
        else:
            cl.cerrar_hoy(l)
            p.son("puerta_salir", cat="interfaz")
            p.app.decir(AJ.frase("frases_cerrar", _AZAR, n=enc["n"], local=l.nombre), True)
        if llamada in p.app.pila:
            llamada.refrescar(False)

    # ------------------------------------------------------------------ limpiar y espiar
    def limpiar(self, l, enc, llamada):
        texto = self.p.sis.negocios_vivos.limpiar(l, a_distancia=True)
        if texto:
            self.p.app.decir(texto, True)

    def espiar(self, l, enc, llamada):
        texto = self.p.sis.negocios_vivos.espiar(l)
        if texto:
            self.p.app.decir(texto, True)

    # ------------------------------------------------------------------ cómo va
    def como_va(self, l, enc):
        p, cl = self.p, self.p.sis.clientela
        partes = []
        if cl.cerrado_hoy(l):
            partes.append(tr("Hoy está cerrado por orden tuya"))
        g = locales.genero_txt(p, l, self._estado_genero(l)) if locales.mostrador_local(p, l) else ""
        if g:
            partes.append(tr("Género: {g}").format(g=g))
        if cl.en_camino(l):
            partes.append(tr("Viene género de camino"))
        d = p.j.clientela.hoy.get(l.id)
        if cl.activa() and d and d.get("c"):
            t = tr("Hoy llevamos {c} clientes y {v} ventas").format(c=d["c"], v=d["v"])
            if d.get("p"):
                t += tr(", y {n} se han ido sin lo suyo").format(n=d["p"])
            if d.get("r"):
                t += tr(", y {n} se han ido sin que nadie les atendiera").format(n=d["r"])
            partes.append(t)
        elif cl.activa():
            partes.append(tr("Hoy todavía no ha entrado nadie"))
        nv = p.sis.negocios_vivos
        if nv.activo() and nv._mio(l):
            partes.append(tr("Las reseñas le dan {e}, y la limpieza está en {n} de 100").format(e=negocios_vivos.estrellas_txt(nv.nota(l)), n=int(nv.limpieza(l))))
        partes.append(tr("Da unos {euros} al día").format(euros=euros(self._ingreso(l))))
        n = len(cl.avisos_de(l))
        if n:
            partes.append(tr("Tiene {n} avisos esperando tu respuesta").format(n=n) if n > 1 else tr("Tiene un aviso esperando tu respuesta"))
        return AJ.frase("frases_como_va", _AZAR, n=enc["n"], local=l.nombre) + " " + ". ".join(partes) + "."

    # ------------------------------------------------------------------ el género
    def hueco(self, l, e, sid):
        """Las unidades que caben en una sección: hasta el tope, contando lo que ya viene de camino."""
        tope = dependiente.AJ.entero("genero_tope")
        return max(0, tope - int((e.get("genero") or {}).get(sid, 0)) - self.p.sis.clientela.en_camino_de(l, sid))

    def menu_genero(self, l, enc, llamada):
        p, app = self.p, self.p.app
        e = self._estado_genero(l)
        secs = locales.secciones_genero(p, l, e)
        if len(secs) == 1:
            return self.menu_cantidad(l, enc, e, secs[0][0], llamada)
        tope = dependiente.AJ.entero("genero_tope")
        app.abrir(Menu(app, tr("¿De qué sección?"), lambda: [
            Opcion(tr("{seccion}: quedan {n} de {tope}").format(seccion=s["nombre"].capitalize(), n=int((e.get("genero") or {}).get(s["id"], 0)), tope=tope),
                   (lambda s=s: self.menu_cantidad(l, enc, e, s, llamada)), ayuda=tr("Intro para elegir cuánto pides de esta sección."))
            for s, _ in secs]))

    def cantidades(self, l, e, sid):
        """Las cantidades rápidas: [(texto, unidades)], sin repetir ni pasar de lo que cabe."""
        tope = dependiente.AJ.entero("genero_tope")
        hueco = self.hueco(l, e, sid)
        out = []
        for texto, n in ((tr("Un cuarto"), int(round(tope * AJ("cuarto_pct") / 100.0))), (tr("La mitad"), int(round(tope * AJ("mitad_pct") / 100.0))),
                         (tr("Hasta llenar"), hueco)):
            n = min(hueco, max(1, n))
            if n > 0 and all(n != x for _, x in out):
                out.append((texto, n))
        return out

    def menu_cantidad(self, l, enc, e, s, llamada):
        p, app = self.p, self.p.app
        hueco = self.hueco(l, e, s["id"])
        if hueco <= 0:
            app.son("menu_borde")
            return app.decir(AJ.frase("frases_lleno", _AZAR, n=enc["n"], local=l.nombre, seccion=s["nombre"].lower()), True)
        ops = [Opcion(tr("{que}: {n} unidades, {euros}").format(que=t, n=n, euros=euros(locales.coste_unidades(p, l, s["id"], n))),
                      (lambda n=n: self.menu_pago(l, enc, e, s, n, llamada)), ayuda=tr("Luego eliges si es normal o urgente y quién lo paga."))
               for t, n in self.cantidades(l, e, s["id"])]
        ops.append(Opcion(tr("Otra cantidad, hasta {n}").format(n=hueco),
                          lambda: pedir_numero(app, tr("¿Cuántas unidades de {seccion}? Hasta {n}").format(seccion=s["nombre"].lower(), n=hueco),
                                               lambda n: self.menu_pago(l, enc, e, s, n, llamada), tope=hueco),
                          ayuda=tr("Escribes cuántas unidades quieres y pulsas Intro.")))
        app.abrir(Menu(app, tr("¿Cuánto {seccion}? Hay {hay} y caben {n} más").format(seccion=s["nombre"].lower(), hay=int((e.get("genero") or {}).get(s["id"], 0)), n=hueco), ops))

    def formas_de_pago(self, l, coste):
        """[(urgente o None, de la caja, total)]: normal y urgente con repartidor, o solo al momento; y la caja si llega."""
        p, cl = self.p, self.p.sis.clientela
        caja = int((getattr(p.j, "cajas", None) or {}).get(l.id, 0) or 0)
        out = []
        for urgente in ((False, True) if cl.con_repartidor() else (None,)):
            total = cl.precio_urgente(coste) if urgente else coste
            out.append((urgente, False, total))
            if caja >= total > 0:
                out.append((urgente, True, total))
        return out

    def menu_pago(self, l, enc, e, s, n, llamada):
        p, app = self.p, self.p.app
        coste = locales.coste_unidades(p, l, s["id"], n)
        textos = {(False, False): tr("Normal, lo pagas tú: {euros}. Llega en unas horas"), (False, True): tr("Normal, de la caja del local: {euros}. Llega en unas horas"),
                  (True, False): tr("Urgente, lo pagas tú: {euros}. Llega en menos de una hora"), (True, True): tr("Urgente, de la caja del local: {euros}. Llega en menos de una hora"),
                  (None, False): tr("Lo pagas tú: {euros}. Llega al momento"), (None, True): tr("De la caja del local: {euros}. Llega al momento")}
        ayudas = {False: tr("Lo trae una empresa de reparto en unas horas. Mientras, lo que se acabe no se vende."), True: tr("Cuesta más, pero lo traen enseguida."),
                  None: tr("El género llega al momento, como tienes en Opciones.")}

        def pedir(urgente, de_caja):
            def f():
                self._volver_a(llamada)
                self.pedir(l, enc, e, s, n, urgente, de_caja)
            return f
        app.abrir(Menu(app, tr("{n} unidades de {seccion}. ¿Cómo lo pides?").format(n=n, seccion=s["nombre"].lower()), [
            Opcion(textos[(u, c)].format(euros=euros(total)), pedir(u, c), callado=True, ayuda=ayudas[u] + (" " + tr("Sale del dinero que espera en la caja del local.") if c else ""))
            for u, c, total in self.formas_de_pago(l, coste)]))

    def pedir(self, l, enc, e, s, n, urgente=False, de_caja=False):
        """Pide n unidades de una sección: cobra, y el género viene con el repartidor o llega al momento. Uno de tu banda con
        poca lealtad puede quedarse parte. Devuelve las unidades que llegarán, o None si no se ha pedido."""
        p, cl = self.p, self.p.sis.clientela
        n = min(int(n), self.hueco(l, e, s["id"]))
        if n <= 0:
            p.app.decir(AJ.frase("frases_lleno", _AZAR, n=enc["n"], local=l.nombre, seccion=s["nombre"].lower()), True)
            return None
        coste = locales.coste_unidades(p, l, s["id"], n)
        total = cl.precio_urgente(coste) if urgente else coste
        if de_caja:
            caja = int(p.j.cajas.get(l.id, 0) or 0)
            if caja < total:
                p.app.son("error")
                p.app.decir(tr("En la caja de {local} no hay tanto.").format(local=l.nombre), True)
                return None
            p.j.cajas[l.id] = caja - total
            p.son("caja", cat="interfaz", vol=0.6)
        elif not p.pagar_sin_fiar(total):
            return None
        llegan = n
        if enc.get("f") is not None and total > 0:
            sisa = p.sis.banda_negocios.sisa(enc["f"], l, total)
            llegan = max(0, n - int(round(n * sisa / float(total))))
        if cl.con_repartidor():
            cl.encargar_unidades(l, s["id"], llegan, urgente=bool(urgente), coste=total)
        else:
            g = e.setdefault("genero", {})
            g[s["id"]] = min(dependiente.AJ.entero("genero_tope"), int(g.get(s["id"], 0)) + llegan)
            p.son("reponer", cat="interfaz", vol=0.5)
            p.app.decir(tr("Pides {n} unidades de {seccion} por {euros}: ya están en los estantes de {local}.").format(
                n=n, seccion=s["nombre"].lower(), euros=euros(total), local=l.nombre), True)
        return llegan

    # ------------------------------------------------------------------ el móvil
    def opciones_movil(self, Opcion_):
        p = self.p
        if not self.activo() or not self.negocios():
            return []
        if not self.permitido():
            motivo = contenido.motivo(p, "llamar_encargado")
            return [Opcion_(tr("Llamar a tus encargados: aquí no se puede"), lambda: p.app.decir(motivo, True), ayuda=motivo)]
        if p.en_servidor:
            # En línea, la dirección de negocios la bloquea el servidor: en el local tampoco salen esas opciones.
            motivo = p.hon_bloqueo()
            return [Opcion_(tr("Llamar a tus encargados: aquí no se puede"), lambda: p.app.decir(motivo, True), ayuda=motivo)]
        return [Opcion_(tr("Llamar a tus encargados"), self.menu,
                        ayuda=tr("Tus negocios con encargado o con alguien de tu banda llevándolos. Al llamar, le mandas género eligiendo cuánto, "
                                 "cambias precios y horario, cierras o abres hoy, mandas limpiar y preguntas cómo va, sin ir al local."))]

    def menu(self):
        app = self.p.app

        def ops():
            lista = []
            for l in self.negocios():
                enc = self.encargado(l)
                if enc is None:
                    lista.append(Opcion(tr("{local}: no hay encargado a quien llamar").format(local=l.nombre), (lambda l=l: app.decir(self.sin_encargado_txt(l), True)),
                                        ayuda=tr("Sin encargado ni nadie de tu banda llevándolo, no hay a quién llamar. Se pone en el propio local.")))
                else:
                    lista.append(Opcion(tr("{local}: llamar a {n}").format(local=l.nombre, n=enc["n"]), (lambda l=l: self.llamar(l)), callado=True,
                                        ayuda=tr("Suena el teléfono y contesta. De madrugada o si llamas mucho, se queja.")))
            return lista
        app.abrir(Menu(app, tr("Llamar a tus encargados"), ops))


def opciones(si_no):
    """La opción, para Opciones, Vida, reputación y consecuencias."""
    return [si_no("llamar_encargados", tr("Llamar a tus encargados desde el móvil"),
                  tr("Con sí, que es lo de serie, en el móvil sale Llamar a tus encargados: llamas al encargado de un negocio tuyo, o a quien de tu banda lo lleve, "
                     "y le mandas cosas sin ir al local: pedir género eligiendo la sección y cuánto, normal o urgente, pagado por ti o por la caja; cambiar precios y "
                     "horario; cerrar hoy o volver a abrir; mandar limpiar o espiar a la competencia; preguntar cómo va y atender sus avisos. De madrugada o si "
                     "llamas demasiado se queja, y alguien poco leal puede quedarse parte del género. Con no, todo eso se hace yendo al local."))]
