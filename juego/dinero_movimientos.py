"""«Últimos movimientos de tu dinero»: una aplicación del móvil con lo que ha entrado y ha salido, su motivo y su hora.

- Se apunta solo, en el punto por donde pasa todo el dinero (cuentas.py): lo que llevas encima y lo del banco, venga de
  donde venga. Pasar dinero de un lado a otro se apunta como lo que es, sin contarlo como gasto.
- El motivo es el que dice quien lo cobra; si no dice ninguno, la parte del juego de la que viene (la sección
  «conceptos_dinero» de los datos) o el sitio donde estabas. Y, si al momento se dijo una frase con esa cantidad, va detrás.
  Cuando no se sabe, se dice que no se sabe.
- Con la opción «Gastos que no se han dicho», si se te va dinero y nadie ha dicho cuánto, se dice con su motivo.

Subsistema p.sis.dinero; lo apuntado, en j.movimientos (estado_avisos_movil.py). No da ni quita dinero.
"""
import re
from collections import deque

from . import cuentas, formato
from .ajustes import Ajustes
from .formato import euros
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("ajuste_movimientos", {"guardados": 100, "espera": 2.5, "aviso_min": 5, "aviso_repetir": 45, "aviso_juntos": 3, "frase_max": 160}, {
    "frases_sin_decir": [tr("Menos {euros}: {motivo}.")],
    "frases_mas_sin_decir": [tr("Y otros gastos más: están en el móvil, en Últimos movimientos de tu dinero.")],
}, cero=("aviso_min", "aviso_repetir"))

MODOS = ("no_dichos", "todos", "no")
_CONCEPTOS = {"nombre": {}, "modulo": {}, "funcion": {}}
_CIFRAS = re.compile(r"\d{1,3}(?:[.,\u00a0 ]\d{3})+|\d+")


def configurar(d):
    """De qué viene cada cosa: qué partes del juego van bajo cada concepto (sección «conceptos_dinero»)."""
    nombre, modulo, funcion = {}, {}, {}
    for x in d.get("conceptos_dinero") or []:
        if not isinstance(x, dict) or not x.get("id"):
            continue
        nombre[x["id"]] = str(x.get("nombre") or "")
        modulo.update({m: x["id"] for m in x.get("modulos") or []})
        funcion.update({f: x["id"] for f in x.get("funciones") or []})
    _CONCEPTOS.update(nombre=nombre, modulo=modulo, funcion=funcion)


def concepto(modulo, funcion):
    return _CONCEPTOS["funcion"].get(funcion) or _CONCEPTOS["modulo"].get(modulo) or ""


def nombra(texto, cantidades):
    """¿Dice ese texto alguna de esas cantidades?"""
    dichas = {re.sub(r"\D", "", x) for x in _CIFRAS.findall(texto)} | set(re.findall(r"\d+", texto))
    return any(str(abs(int(n))) in dichas or re.sub(r"\D", "", formato.cifra(abs(int(n)))) in dichas for n in cantidades if n)


@registrar
class Dinero(Subsistema):
    nombre = "dinero"

    def __init__(self, p):
        super().__init__(p)
        self._abiertos = []                                  # los de ahora mismo: {"m": movimiento, "t": segundos, "dicho": bool, "o": origen}
        self._dicho = deque(maxlen=12)                       # [(segundos, texto)]: lo último que se ha oído
        self._avisado = {}                                   # {motivo: segundos}: para no repetir el aviso de un gasto que va a poquitos

    def conectar(self, eventos):
        eventos.escuchar("tiempo", self._al_tiempo)
        eventos.escuchar("dicho", self._al_decir)

    def st(self):
        return self.j.movimientos

    def modo(self):
        v = self.p.cfg["dinero_sin_decir"]
        return v if v in MODOS else MODOS[0]

    # ------------------------------------------------------------------ apuntar
    def vigilar(self):
        """Se pone a escuchar las cuentas del protagonista de ahora, que puede cambiar."""
        if cuentas.oyente(self.j) != self._cambia:
            cuentas.escuchar(self.j, self._cambia)

    def _cambia(self, cuenta, cuanto, de):
        modulo, funcion, motivo = de
        cuanto = int(cuanto)
        if not modulo or modulo == "entidades" or not cuanto:
            return                                           # se está leyendo una partida, no gastando
        p, st, t = self.p, self.st(), self.p.t
        clave = "mano" if cuenta == "dinero" else "banco"
        origen = (modulo, funcion, motivo)
        a = self._abiertos[-1] if self._abiertos else None
        if a is not None and not a["dicho"] and t - a["t"] <= AJ("espera") and a["o"][0] == modulo and (a["o"] == origen or not a["m"][clave]):
            m = a["m"]                                       # lo mismo otra vez, o la otra mitad: una parte en mano y otra del banco
            m["veces"] += 1 if m[clave] else 0
            m[clave] += cuanto
        else:
            m = {"dia": p.dia, "hora": p.hora_txt(), "mano": 0, "banco": 0, "veces": 1}
            m[clave] = cuanto
            c, local = concepto(modulo, funcion), getattr(p, "_local", None)
            if c:
                m["c"] = c
            if local is not None:
                m["l"] = str(local.nombre)
            if motivo:
                m["m"] = motivo
            st.lista.append(m)
            del st.lista[:-AJ.entero("guardados")]
            a = {"m": m, "t": t, "dicho": False, "o": origen}
            self._abiertos.append(a)
        a["t"] = t
        antes = next((x for cuando, x in reversed(self._dicho) if t - cuando <= 1.0 and nombra(x, self._cantidades(m))), None)
        if antes is not None:
            self._casa(a, antes)                             # el precio ya se había dicho, al elegirlo en el menú

    @staticmethod
    def _cantidades(m):
        return {m["mano"], m["banco"], m["mano"] + m["banco"]}

    def _casa(self, a, texto):
        """Si ese texto dice la cantidad del movimiento, ya está dicho, y la frase se guarda con él."""
        if not nombra(texto, self._cantidades(a["m"])):
            return False
        a["dicho"] = True
        tope = AJ.entero("frase_max")
        a["m"]["f"] = texto if len(texto) <= tope else texto[:tope].rsplit(" ", 1)[0] + "..."
        return True

    def _al_decir(self, texto):
        t = self.p.t
        self._dicho.append((t, texto))
        recientes = [a for a in self._abiertos if not a.get("oido") and t - a["t"] <= AJ("espera")]
        for a in recientes:
            a["oido"] = self._casa(a, texto)                 # lo que se dice al cobrar vale más que el precio que se leyó antes
        sueltos = [a for a in recientes if not a["dicho"]]
        if len(sueltos) > 1 and nombra(texto, {sum(a["m"]["mano"] + a["m"]["banco"] for a in sueltos)}):
            for a in sueltos:                                # se ha dicho el total de varios seguidos
                a["dicho"] = True

    # ------------------------------------------------------------------ lo que nadie ha dicho
    def _al_tiempo(self, minutos, dt=0.0):
        self.vigilar()
        if not self._abiertos:
            return
        t, espera = self.p.t, AJ("espera")
        pasados = [a for a in self._abiertos if t - a["t"] > espera]
        if not pasados:
            return
        self._abiertos = [a for a in self._abiertos if t - a["t"] <= espera]
        modo = self.modo()
        if modo == "no" or self.p.cfg["detalle_voz"] == "poco":      # con poca voz no se añade nada: queda en el móvil
            return
        callados = []
        for a in pasados:
            total = a["m"]["mano"] + a["m"]["banco"]
            if a["dicho"] or not total or abs(total) < AJ("aviso_min") or total > 0 and modo != "todos":
                continue
            motivo = self.motivo(a["m"])
            if t - self._avisado.get(motivo, -1e9) < AJ("aviso_repetir"):
                continue
            self._avisado[motivo] = t
            callados.append(AJ.frase("frases_sin_decir", euros=euros(-total), motivo=motivo) if total < 0
                            else tr("Más {euros}: {motivo}.").format(euros=euros(total), motivo=motivo))
        if callados:
            n = AJ.entero("aviso_juntos")
            self.p.decir(" ".join(callados[:n] + ([AJ.frase("frases_mas_sin_decir")] if len(callados) > n else [])))

    # ------------------------------------------------------------------ cómo se dice
    def motivo(self, m):
        """De qué fue: lo que dijo quien lo cobró, la parte del juego o el sitio. Si no se sabe, se dice así."""
        if m["mano"] and m["banco"] == -m["mano"]:
            return tr("lo ingresas en el banco") if m["banco"] > 0 else tr("lo sacas del banco")
        if m.get("m"):
            return m["m"]
        que = _CONCEPTOS["nombre"].get(m.get("c"), "")
        if que and m.get("l"):
            return tr("{que}, en {lugar}").format(que=que, lugar=m["l"])
        return que or m.get("l") or tr("sin motivo apuntado")

    def linea(self, m):
        total = m["mano"] + m["banco"]
        if m["mano"] and not total:
            cuanto = euros(abs(m["banco"]))
        else:
            cuanto = (tr("más {euros}") if total > 0 else tr("menos {euros}")).format(euros=euros(abs(total)))
            if m["banco"] and m["mano"]:
                cuanto += " " + tr("(entre lo que llevas y el banco)")
            elif m["banco"]:
                cuanto += " " + tr("en el banco")
        t = tr("{cuanto}: {motivo}").format(cuanto=cuanto[:1].upper() + cuanto[1:], motivo=self.motivo(m))
        if m["veces"] > 1:
            t += ". " + tr("En {n} veces").format(n=m["veces"])
        hoy = self.p.dia
        dia = tr("hoy") if m["dia"] == hoy else tr("ayer") if m["dia"] == hoy - 1 else tr("día {d}").format(d=m["dia"])
        return tr("{que}. {dia}, {hora}.").format(que=t.rstrip("."), dia=dia[:1].upper() + dia[1:], hora=m["hora"])

    def resumen(self, dia):
        """(lo que entró, lo que salió) ese día, sin contar lo que solo cambia de sitio."""
        netos = [m["mano"] + m["banco"] for m in self.st().lista if m["dia"] == dia]
        return sum(n for n in netos if n > 0), -sum(n for n in netos if n < 0)

    # ------------------------------------------------------------------ la aplicación
    def aplicacion_movil(self, Opcion_):
        self.vigilar()
        o = Opcion_(tr("Últimos movimientos de tu dinero"), self.menu,
                    ayuda=tr("Lo que ha entrado y ha salido, en mano y en el banco, con su motivo y su hora, lo último primero. Sirve para saber en qué se te ha ido el dinero."))
        o.grupo_movil = "tu"
        return [o]

    def menu(self):
        app, st, filtro = self.p.app, self.st(), {"que": "todo"}
        nombres = {"todo": tr("todo"), "gastos": tr("solo lo que sale"), "ingresos": tr("solo lo que entra"), "banco": tr("solo el banco")}

        def cambiar(d=1):
            ids = list(nombres)
            filtro["que"] = ids[(ids.index(filtro["que"]) + d) % len(ids)]
            m.refrescar(True)

        def vale(x):
            total = x["mano"] + x["banco"]
            return {"todo": True, "gastos": total < 0, "ingresos": total > 0, "banco": bool(x["banco"])}[filtro["que"]]

        def oir(x):
            return lambda: app.decir(self.linea(x) + (" " + tr("Entonces oíste: {frase}").format(frase=x["f"]) if x.get("f") else ""), True)

        def ops():
            entra, sale = self.resumen(self.p.dia)
            lista = [Opcion(tr("Hoy han entrado {entra} y han salido {sale}. Llevas {mano} y en el banco tienes {banco}").format(
                entra=euros(entra), sale=euros(sale), mano=euros(int(self.j.dinero)), banco=euros(int(self.j.banco))),
                ayuda=tr("Cuenta lo apuntado de hoy. Meter dinero en el banco o sacarlo no cuenta como gasto."))]
            if st.lista:
                lista.append(Opcion(tr("Se ve: {que}").format(que=nombres[filtro["que"]]), cambiar, cambiar, callado=True,
                                    ayuda=tr("Intro o las flechas a los lados: todo, solo lo que sale, solo lo que entra o solo el banco.")))
            vistos = [x for x in reversed(st.lista) if vale(x)]
            lista += [Opcion(self.linea(x), oir(x), callado=True, ayuda=tr("Intro lo repite con la frase que se dijo entonces, si se dijo alguna.")) for x in vistos]
            if not vistos:
                lista.append(Opcion(tr("Aún no hay nada apuntado"), ayuda=tr("En cuanto entre o salga dinero, aparecerá aquí con su motivo y su hora.")))
            return lista
        m = Menu(app, tr("Últimos movimientos de tu dinero"), ops)
        app.abrir(m)


def opciones(si_no, lista_p, D):
    return [lista_p("dinero_sin_decir", tr("Gastos que no se han dicho"), {"no_dichos": tr("decirlos"), "todos": tr("decir también los ingresos"), "no": tr("no decirlos")},
                    tr("Si se te va dinero y en ese momento nadie ha dicho cuánto, se dice con su motivo: menos 20 euros, tus vehículos. Con decirlos, que es lo de serie, "
                       "solo los gastos; con decir también los ingresos, lo mismo con el dinero que entra callado; con no decirlos, nada. Todo queda siempre apuntado en el "
                       "móvil, en Últimos movimientos de tu dinero."))]
