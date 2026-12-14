"""El agua limpia (issue 67, versión 1.8.1): la basura que pescas, el trabajo de limpieza, la basura del fondo, el mar
que se limpia o se ensucia, los ríos y los lagos, y la gente que tira basura.

- Lo que sacas con la caña y no es un pez (una bota vieja, un neumático: los peces con «basura», en armas.json) va a una
  bolsa (j.limpieza["bolsa"]) en vez de desaparecer. Se deja en un contenedor del puerto (los embarcaderos y los muelles) o
  de la lonja (las pescaderías): la cooperativa paga un poco por kilo o, si no cobras, sube tu prestigio con los vecinos.
- Cada zona de agua (aguas_limpieza, en limpieza.json) tiene lo limpia que está, de 0 a 100, guardado en la partida.
  Cuanto más limpia, menos basura y más peces buenos pican en ella, y antes. Si nadie limpia, cada día empeora un poco
  hasta un mínimo. Una localidad o un agua sin zona propia tiene la suya, que se hace sola (la costa, el río o el lago
  de esa localidad).
- El trabajo de limpieza se coge en el puerto, en la lonja, en los muelles del mar y en los puntos de pesca: pagado (por
  kilo, con una prima por la ronda completa) o de voluntario (sube el prestigio). Cada pieza suena desde donde está, más
  a menudo cuanto más cerca, y el GPS lleva a la más cercana. En el mar hay piezas que flotan, que se cogen desde el barco
  o nadando, y piezas en el fondo, que se suben buceando con la X; entre la chatarra del fondo, a veces, algo de valor.
  En un río o un lago, la ronda es a pie por la orilla.
- La Poza del Río Frío va con la misión «Aguas turbias» (f01): después de echar a los que vierten, el balneario tarda
  unos días en abrir los baños, menos si limpias la poza.
- A veces un barco o un camión tira basura cerca del agua donde estás: lo puedes denunciar a la policía, por una
  recompensa, o encargarte tú. Solo jugando sin conexión, con los sucesos callejeros y su opción activados.
- La radio lo cuenta: los pescadores agradecen a quien limpia y se quejan del agua sucia.

Los números, las frases, las zonas y la basura están en los datos (limpieza.json: limpieza, aguas_limpieza y basuras).
"""
from .i18n import tr
import math
import random

from . import gente as G
from .ajustes import Ajustes

AJ = Ajustes("limpieza", {
    "inicial": 45, "minimo": 10, "ensucia_dia": 1.5, "sube_kilo": 1.2, "sube_max_pieza": 8,
    "basura_sucia": 2.2, "basura_limpia": 0.15, "buenos_sucia": 0.7, "buenos_limpia": 1.6, "valor_bueno": 30,
    "espera_sucia": 1.25, "espera_limpia": 0.75, "bolsa_max": 12, "coop_euros_kilo": 3, "coop_prestigio_kilo": 0.4,
    "ronda_flotan": 6, "ronda_fondo": 2, "ronda_orilla": 5, "ronda_min": 25, "ronda_max": 120, "orilla_min": 6, "orilla_max": 30,
    "euros_kilo": 4, "prima_ronda": 150, "voluntario_pieza": 0.3, "voluntario_ronda": 3,
    "recoger_barco": 8, "vel_recoger": 4, "recoger_nado": 3, "recoger_fondo": 4, "recoger_pie": 2.5,
    "deteccion": 300, "ping_min": 0.5, "ping_max": 2.5, "tesoro_pct": 8,
    "vertido_min": 420, "vertido_max": 900, "vertido_cerca": 70, "vertido_dist_min": 40, "vertido_dist_max": 90, "vertido_ensucia": 6,
    "vertido_tiempo": 150, "vertido_llegar": 15, "vertido_piezas": 3, "denuncia_base": 40, "denuncia_prestigio": 0.5, "denuncia_sube": 2,
    "recompensa_min": 150, "recompensa_max": 400, "encargarte_sube": 2, "pelea_pct": 35,
    "umbral_limpia": 70, "umbral_sucia": 25, "reabre_dias": 6, "reabre_limpieza": 60, "bano_horas": 1, "bano_animo": 10,
}, {
    "frases_bolsa": [tr("Sacas {nombre}. No es un pez, pero tampoco vuelve al agua: a la bolsa de basura. Llevas {n} de {max}. Déjala en un contenedor del puerto o de la lonja.")],
    "frases_bolsa_llena": [tr("Sacas {nombre}, pero la bolsa de basura va llena. Vacíala en un contenedor del puerto o de la lonja.")],
    "frases_contenedor_cobras": [tr("Echas {n} piezas al contenedor de la cooperativa, {kilos} en total. Los pescadores te dan {euros} euros por la molestia.")],
    "frases_contenedor_donas": [tr("Echas {n} piezas al contenedor de la cooperativa, {kilos} en total, sin cobrar nada. Los pescadores te lo agradecen y se corre la voz.")],
    "frases_ronda_empieza": [tr("Limpieza de {zona}: hay {n} piezas de basura. Cada una suena desde donde está, más a menudo cuanto más cerca, y el GPS te lleva a la más cercana. La tecla O te dice cuántas quedan.")],
    "frases_ronda_fondo": [tr("{n} de ellas están en el fondo: para subirlas, métete en el agua y bucea con la X.")],
    "frases_ronda_zarpa": [tr("Limpieza de {zona}: la basura flota mar adentro. Zarpa en un barco y, al llegar a {zona}, te digo dónde está cada pieza.")],
    "frases_pieza": [tr("Recoges {nombre}, {kilos}.")],
    "frases_pieza_fondo": [tr("Desde el fondo subes {nombre}, {kilos}.")],
    "frases_fondo_aviso": [tr("{nombre} está en el fondo: métete en el agua y bucea con la X para subirla.")],
    "frases_lento": [tr("Afloja: a esta velocidad no la coges.")],
    "frases_tesoro": [tr("Entre la chatarra aparece {cosa}. A la mochila: en una casa de empeños te la compran.")],
    "frases_ronda_fin": [tr("Ronda completa en {zona}: {kilos} de basura fuera del agua.")],
    "frases_zona_mejora": [tr("El agua de {zona} está ahora {estado}.")],
    "frases_zona_empeora": [tr("El agua de {zona} se ensucia: ahora está {estado}.")],
    "frases_vertido_barco": [tr("Un barco tira por la borda bolsas de basura. {situar}.")],
    "frases_vertido_camion": [tr("Un camión vacía su carga de basura en la orilla. {situar}.")],
    "frases_denuncia_ok": [tr("Llamas a la policía. Interceptan a los que vertían, les ponen una buena multa y les obligan a sacar lo que han tirado. Te dan {euros} euros de recompensa.")],
    "frases_denuncia_mal": [tr("Llamas a la policía, pero la patrulla llega tarde: ni rastro de ellos. Lo tirado se queda en el agua.")],
    "frases_te_encargas": [tr("Vas a por ellos. El GPS te lleva hasta allí.")],
    "frases_huyen": [tr("Te ven llegar y salen pitando. Lo que han tirado se queda en el agua: recógelo.")],
    "frases_pelea": [tr("Los del camión no se van por las buenas: vienen a por ti.")],
    "frases_pelea_gana": [tr("Huyen y dejan la basura en la orilla. Los vecinos te lo agradecen con una colecta.")],
    "frases_vertido_escapa": [tr("Se han ido antes de que llegaras.")],
    "frases_radio_limpia": [tr("Los pescadores de {lugar} agradecen a quien está limpiando {zona}.")],
    "frases_radio_sucia": [tr("Los pescadores de {lugar} se quejan: en {zona} salen más botas viejas que peces.")],
    "frases_balneario_cerrado": [tr("Los baños siguen cerrados: el agua de {zona} aún baja sucia. Abren en {dias} días, o antes si se limpia.")],
    "frases_balneario_reabre": [tr("El agua de {zona} vuelve a bajar limpia: el balneario abre antes de lo previsto.")],
    "frases_mision": [tr("Ya no vierten, pero {zona} ha quedado llena de bolsas y bidones: los baños tardarán unos días en abrir, menos si la limpias. En el balneario puedes ponerte a ello.")],
    "frases_bano": [tr("Una hora en las aguas termales. Sales como nuev[o|a] y de buen humor. Son las {hora}.")],
    "frases_auto_mar": [tr("la costa de {mapa}")], "frases_auto_rio": [tr("el río de {mapa}")], "frases_auto_lago": [tr("el lago de {mapa}")],
}, cero=("ronda_fondo", "tesoro_pct", "pelea_pct", "coop_euros_kilo", "coop_prestigio_kilo", "voluntario_pieza", "voluntario_ronda", "prima_ronda",
         "denuncia_sube", "encargarte_sube", "ensucia_dia", "vertido_ensucia", "minimo"))

ZONAS = []        # las zonas de agua de los datos, con sus sitios
BASURAS = []      # lo que se recoge en una ronda: lo que flota, lo del fondo y lo de la orilla
DONDE = ("flota", "fondo", "orilla")
NOMBRE_TRABAJO = tr("limpiador[|a] del agua")
_AZAR = random.Random()       # el reloj de quien tira basura, aparte: no mueve el azar del resto del juego


def _num(v, serie=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return serie


def configurar(datos):
    ZONAS.clear()
    for z in datos.get("aguas_limpieza") or []:
        if not isinstance(z, dict) or not z.get("id"):
            continue
        sitios = []
        for s in z.get("sitios") or []:
            if not isinstance(s, dict) or not s.get("mapa"):
                continue
            sitio = {"mapa": str(s["mapa"]), "agua": str(s.get("agua") or ""), "lugar": str(s.get("lugar") or ""), "xy": None, "radio": max(5.0, _num(s.get("radio"), 200.0))}
            try:
                sitio["xy"] = (float(s["xy"][0]), float(s["xy"][1]))
            except (KeyError, TypeError, ValueError, IndexError):
                pass
            sitios.append(sitio)
        if not sitios:
            continue
        ZONAS.append({"id": str(z["id"]), "nombre": str(z.get("nombre") or z["id"]), "gente": str(z.get("gente") or z.get("nombre") or z["id"]),
                      "inicial": max(0.0, min(100.0, _num(z.get("inicial"), AJ("inicial")))), "mision": str(z.get("mision") or ""),
                      "balneario": str(z.get("balneario") or ""), "sitios": sitios})
    BASURAS.clear()
    for b in datos.get("basuras") or []:
        if not isinstance(b, dict) or not b.get("id"):
            continue
        donde = [d for d in (b.get("donde") or []) if d in DONDE] or ["flota"]
        BASURAS.append({"id": str(b["id"]), "nombre": str(b.get("nombre") or b["id"]), "kg": max(0.05, _num(b.get("kg"), 1.0)), "donde": donde,
                        "aguas": [str(a) for a in (b.get("aguas") or [])], "peso": max(0.01, _num(b.get("peso"), 1.0)),
                        "objetos": [str(o) for o in (b.get("objetos") or [])]})


def es_basura(pez):
    """¿Es basura lo que ha picado? Un «pez» con kilos de basura (armas.json, peces)."""
    return _num(pez.get("basura"), 0.0) > 0


def kilos_txt(kg):
    if kg <= 0.001:
        return tr("0 kilos")
    if kg < 1:
        return tr("{n} gramos").format(n=max(50, int(round(kg * 20)) * 50))
    n = round(kg, 1) if kg < 10 else round(kg)
    if n == 1:
        return tr("1 kilo")
    return tr("{n} kilos").format(n=(str(int(n)) if float(n).is_integer() else str(n).replace(".", ",")))


def estado_txt(v):
    return tr("muy sucia") if v < 15 else tr("sucia") if v < 35 else tr("regular") if v < 60 else tr("limpia") if v < 85 else tr("muy limpia")


def _entre(a, b, f):
    return a + (b - a) * max(0.0, min(1.0, f))


def _agua_abierta(m, x, y):
    """Agua abierta: ni pegada a la costa ni en la boca de un muelle, donde nadando se sale a tierra."""
    if not (3 < x < m.ancho - 3 and 3 < y < m.alto - 3):
        return False
    return all(m.superficie(x + ox, y + oy) == "agua" for ox, oy in ((0, 0), (10, 0), (-10, 0), (0, 10), (0, -10))) and \
        all(math.hypot(q.x - x, q.y - y) > 35 for q in m.lugares.values() if q.tipo == "muelle")


def _al_juego(p):
    while p.app.pila and p.app.pila[-1] is not p:
        p.app.cerrar(p.app.pila[-1])


# ============================================================================ los menús de los lugares
def opciones_contenedor(p, refrescar=None):
    """Dejar la bolsa de basura en el contenedor de la cooperativa: cobrando o como buena acción."""
    from .menus import Opcion
    if not p.cfg["limpieza_agua"]:
        return []
    bolsa = p.limpieza_estado()["bolsa"]
    if not bolsa:
        return [Opcion(tr("Contenedor de la cooperativa: tu bolsa de basura está vacía"),
                       ayuda=tr("Lo que no es un pez y sacas con la caña, como una bota vieja o un neumático, va a tu bolsa de basura. Aquí se deja: la cooperativa paga un poco por kilo o, si no cobras, sube tu prestigio."))]
    kg = sum(_num(x.get("kg"), 0.0) for x in bolsa)

    def hecho():
        if refrescar:
            refrescar()
    out = []
    if p.en_servidor:
        out.append(Opcion(tr("Cobrar la basura: no se puede en un servidor"), ayuda=tr("En un servidor en línea la cooperativa no paga: el dinero lo lleva el servidor. Puedes dejarla sin cobrar y sube tu prestigio.")))
    else:
        out.append(Opcion(lambda: tr("Dejar la basura en el contenedor y cobrar: {euros} euros").format(euros=p.limpieza_euros_bolsa()), lambda: (p.limpieza_vaciar_bolsa(True), hecho()),
                          ayuda=tr("La cooperativa de pescadores paga {e} euros por kilo. Llevas {n} piezas, {kilos}.").format(e=AJ.entero("coop_euros_kilo"), n=len(bolsa), kilos=kilos_txt(kg)), callado=True))
    out.append(Opcion(tr("Dejar la basura en el contenedor sin cobrar"), lambda: (p.limpieza_vaciar_bolsa(False), hecho()),
                      ayuda=tr("Es una buena acción: no cobras, y los vecinos te aprecian más cuanto más pesa lo que dejas."), callado=True))
    return out


def opciones_trabajo(p, l=None, zona=None):
    """Coger el trabajo de limpieza de una zona de agua, pagado o de voluntario, o dejarlo."""
    from .menus import Opcion
    if not p.cfg["limpieza_agua"]:
        return []
    t = p.trabajo
    if t and t.get("tipo") == "limpieza":
        return [Opcion(tr("Dejar la limpieza"), lambda: (_al_juego(p), p.terminar_trabajo(p.limpieza_resumen(t, tr("Dejas la limpieza.")))),
                       ayuda=tr("Se acaba la ronda. Lo que ya has recogido cuenta y está cobrado."))]
    z = zona or p.limpieza_zona_lugar(l)
    estado = Opcion(lambda: tr("{zona}: el agua está {estado}").format(zona=z["nombre"][:1].upper() + z["nombre"][1:], estado=estado_txt(p.limpieza_valor(z))),
                    ayuda=tr("Cuanto más limpia, menos basura sacas pescando y más peces buenos pican. Si nadie limpia, empeora un poco cada día."))
    out = [estado]
    if p.en_servidor:
        out.append(Opcion(tr("Limpieza pagada: no se puede en un servidor"), ayuda=tr("En un servidor en línea la limpieza no se paga: el dinero lo lleva el servidor. Puedes hacerla de voluntario.")))
    else:
        out.append(Opcion(tr("Limpiar el agua, pagado: {e} euros el kilo y {prima} por la ronda completa").format(e=AJ.entero("euros_kilo"), prima=AJ.entero("prima_ronda")),
                          lambda: (_al_juego(p), p.empezar_limpieza(z, True, l)),
                          ayuda=tr("Recoges la basura que flota de oído: cada pieza suena desde donde está y el GPS te lleva a la más cercana. En el mar, desde un barco o nadando, y la del fondo, buceando con la X; "
                                   "en un río o un lago, a pie por la orilla. Se paga por peso, con un extra al acabar la ronda.")))
    out.append(Opcion(tr("Limpiar el agua de voluntario"), lambda: (_al_juego(p), p.empezar_limpieza(z, False, l)),
                      ayuda=tr("La misma ronda, sin cobrar: cada pieza sube tu prestigio con los vecinos, y la ronda completa, más.")))
    return out


def opciones_balneario(p, l):
    """Los baños de un balneario de una zona con misión (la Poza del Río Frío), cuando ya están abiertos: gratis para quien echó a los que vertían."""
    from .menus import Opcion
    z = next((z for z in ZONAS if z["balneario"] == l.id and z["mision"]), None)
    if not p.cfg["limpieza_agua"] or z is None or z["mision"] not in p.completadas or p.limpieza_cerrado(l):
        return []

    def banar():
        p.pasar_horas(AJ("bano_horas"))
        p.j.salud = p.j.salud_max
        p.ha_duchado()
        p.cambiar_animo(AJ("bano_animo"))
        p.son("salpicadura", vol=0.6)
        p.app.decir(AJ.frase("frases_bano", zona=z["nombre"], hora=p.hora_txt()), True)
    return [Opcion(tr("Bañarte en las aguas termales: gratis para ti"), banar,
                   ayuda=tr("Desde que echaste a los que vertían en {zona}, los baños son gratis para ti. Sales con la salud al máximo y de mejor ánimo.").format(zona=z["nombre"]))]


def opciones_lugar(p, l, refrescar=None):
    """Todo lo del agua limpia en un menú de lugar: el contenedor y el trabajo."""
    return opciones_contenedor(p, refrescar) + opciones_trabajo(p, l)


class Limpieza:
    """Mixin de Partida."""

    def limpieza_iniciar(self):
        self._t_vertido = AJ.entre("vertido_min", "vertido_max", _AZAR)
        self._vertido = None

    def limpieza_estado(self):
        d = self.j.limpieza
        d.setdefault("zonas", {})
        d.setdefault("bolsa", [])
        d.setdefault("kilos", {})
        d.setdefault("balneario", {})
        return d

    # ------------------------------------------------------------------ las zonas
    def limpieza_zona(self, mapa=None, agua=None, x=None, y=None):
        """La zona de agua de un sitio: la de los datos que lo abarca (la de más cerca si hay varias) o, si ninguna, la de esa
        localidad y esa agua, que se hace sola."""
        mapa = mapa or self.mundo.id
        agua = agua or "mar"
        mejor, dmejor = None, 1e18
        for z in ZONAS:
            for s in z["sitios"]:
                if s["mapa"] != mapa or (s["agua"] and s["agua"] != agua):
                    continue
                if s["xy"] is not None:
                    if x is None or y is None:
                        continue
                    d = math.hypot(x - s["xy"][0], y - s["xy"][1])
                    if d > s["radio"]:
                        continue
                    d /= s["radio"]
                else:
                    d = 2.0                                   # un sitio sin posición vale para toda la localidad, después de los que la tienen
                if d < dmejor:
                    mejor, dmejor = z, d
        if mejor is not None:
            return mejor
        m = self.mapas.get(mapa)
        nombre_mapa = m.nombre if m is not None else mapa
        clave = {"rio": "frases_auto_rio", "lago": "frases_auto_lago"}.get(agua, "frases_auto_mar")
        return {"id": f"{mapa}:{agua}", "nombre": AJ.frase(clave, mapa=nombre_mapa), "gente": nombre_mapa, "inicial": AJ("inicial"), "mision": "", "balneario": "",
                "sitios": [{"mapa": mapa, "agua": agua, "lugar": "", "xy": None, "radio": 200.0}], "auto": True}

    def limpieza_zona_lugar(self, l):
        """La zona de agua de un lugar: un balneario, la suya; un embarcadero, un punto de pesca o una lonja, la de su agua."""
        if l is None:
            x, y = self.pos()
            return self.limpieza_zona(self.mundo.id, "mar" if self.mundo.tipo == "mar" else None, x, y)
        z = next((z for z in ZONAS if z["balneario"] == l.id), None)
        if z is not None:
            return z
        from .extras import agua_de
        return self.limpieza_zona(l.mapa, agua_de(l, self.mapas[l.mapa]), l.x, l.y)

    def limpieza_zona_id(self, ident):
        return next((z for z in ZONAS if z["id"] == ident), None) or (self.limpieza_zona(*ident.split(":", 1)) if ":" in ident else None)

    def limpieza_valor(self, z):
        return float(self.limpieza_estado()["zonas"].get(z["id"], z["inicial"]))

    def limpieza_cambiar(self, z, n, hablar=True):
        """Sube (o baja) lo limpia que está una zona. Si cambia de grado, se dice."""
        d = self.limpieza_estado()["zonas"]
        antes = self.limpieza_valor(z)
        ahora = max(0.0, min(100.0, antes + n))
        d[z["id"]] = round(ahora, 2)
        if hablar and estado_txt(antes) != estado_txt(ahora):
            self.son("agua_limpia" if ahora > antes else "animo_baja", cat="interfaz")
            self.decir(AJ.frase("frases_zona_mejora" if ahora > antes else "frases_zona_empeora", zona=z["nombre"], estado=estado_txt(ahora)))
        self._limpieza_balnearios(hablar)

    # ------------------------------------------------------------------ la pesca
    def limpieza_pesos(self, peces, ps):
        """Lo que pesa cada pez al elegir lo que pica, según lo limpia que esté el agua donde pescas: con el agua limpia,
        menos basura y más peces buenos."""
        pesos = [max(0.0, _num(p.get("peso", 1), 1.0)) for p in peces]
        if not self.cfg["limpieza_agua"]:
            return pesos
        f = self.limpieza_valor(self.limpieza_zona(ps.get("mapa"), ps.get("agua"), ps.get("x"), ps.get("y"))) / 100.0
        mb = _entre(AJ("basura_sucia"), AJ("basura_limpia"), f)
        mg = _entre(AJ("buenos_sucia"), AJ("buenos_limpia"), f)
        out = [w * (mb if es_basura(p) else mg if _num(p.get("valor"), 0) >= AJ("valor_bueno") else 1.0) for w, p in zip(pesos, peces)]
        return out if sum(out) > 0 else [1.0] * len(peces)

    def limpieza_espera(self, agua, x, y):
        """Con el agua limpia pican antes."""
        if not self.cfg["limpieza_agua"]:
            return 1.0
        f = self.limpieza_valor(self.limpieza_zona(self.mundo.id, agua, x, y)) / 100.0
        return _entre(AJ("espera_sucia"), AJ("espera_limpia"), f)

    def limpieza_pescada(self, pez, ps):
        """Has sacado basura con la caña: a la bolsa. Devuelve True si lo ha llevado esto (y lo ha dicho)."""
        if not self.cfg["limpieza_agua"] or not es_basura(pez):
            return False
        d = self.limpieza_estado()
        if len(d["bolsa"]) >= AJ.entero("bolsa_max"):
            self.son("error", cat="interfaz")
            self.decir(AJ.frase("frases_bolsa_llena", nombre=pez["nombre"]), True)
            return True
        z = self.limpieza_zona(ps.get("mapa"), ps.get("agua"), ps.get("x"), ps.get("y"))
        kg = _num(pez.get("basura"), 1.0)
        d["bolsa"].append({"n": pez["nombre"], "kg": round(kg, 2), "z": z["id"]})
        self.j.stats["basura_pescada"] = self.j.stats.get("basura_pescada", 0) + 1
        self.son("basura_bolsa", cat="interfaz")
        self.decir(AJ.frase("frases_bolsa", nombre=pez["nombre"], n=len(d["bolsa"]), max=AJ.entero("bolsa_max")), True)
        self._limpieza_quitar(z, kg)
        return True

    def _limpieza_quitar(self, z, kg, hablar=True):
        """Lo que sale del agua la deja más limpia y se apunta."""
        d = self.limpieza_estado()
        d["kilos"][z["id"]] = round(_num(d["kilos"].get(z["id"]), 0.0) + kg, 2)
        self.j.stats["basura_kilos"] = round(self.j.stats.get("basura_kilos", 0) + kg, 2)
        self.limpieza_cambiar(z, min(AJ("sube_max_pieza"), kg * AJ("sube_kilo")), hablar)

    # ------------------------------------------------------------------ el contenedor
    def limpieza_euros_bolsa(self):
        kg = sum(_num(x.get("kg"), 0.0) for x in self.limpieza_estado()["bolsa"])
        return int(round(kg * AJ("coop_euros_kilo"))) + (len(self.limpieza_estado()["bolsa"]) if AJ("coop_euros_kilo") > 0 else 0)

    def limpieza_vaciar_bolsa(self, cobrar):
        d = self.limpieza_estado()
        bolsa = d["bolsa"]
        if not bolsa:
            return
        kg = sum(_num(x.get("kg"), 0.0) for x in bolsa)
        n = len(bolsa)
        euros = self.limpieza_euros_bolsa()
        d["bolsa"] = []
        self.son("basura_contenedor", cat="interfaz")
        if cobrar and not self.en_servidor:
            self.dar_dinero(euros)
            self.decir(AJ.frase("frases_contenedor_cobras", n=n, kilos=kilos_txt(kg), euros=euros), True)
        else:
            self.j.stats["buenas_acciones"] = self.j.stats.get("buenas_acciones", 0) + 1
            self.decir(AJ.frase("frases_contenedor_donas", n=n, kilos=kilos_txt(kg)), True)
            self.cambiar_ciudadania(kg * AJ("coop_prestigio_kilo"))

    # ------------------------------------------------------------------ el trabajo de limpieza
    def empezar_limpieza(self, z, pagado, l=None, centro=None, n=None, origen=None):
        """Una ronda de limpieza en una zona. En el mar, si estás en tierra, espera a que zarpes y llegues a la zona."""
        j = self.j
        if self.mision:
            self.decir(tr("No puedes trabajar durante una misión."), True)
            return
        if j.estrellas:
            self.decir(tr("No puedes trabajar mientras te busca la policía."), True)
            return
        if self.trabajo:
            self.terminar_trabajo(None)
        pagado = bool(pagado) and not self.en_servidor
        t = {"tipo": "limpieza", "zona": z["id"], "pagado": pagado, "piezas": [], "n": 0, "total": 0, "kilos": 0.0, "ganado": 0, "limite": None,
             "fase": "zarpar", "t_ping": 0.0, "mapa": None, "avisado": None, "gps_de": None, "cuantas": n, "origen": origen, "lugar_id": l.id if l is not None else None}      # el sitio donde se empezó, por su id: «lugar» es el destino del GPS de los trabajos (foro 1097)
        self.trabajo = t
        mar = next((s for s in z["sitios"] if s["mapa"] in self.mapas and self.mapas[s["mapa"]].tipo == "mar"), None)
        if centro is None and mar is not None and self.mundo.id != mar["mapa"]:
            t["texto"] = AJ.frase("frases_ronda_zarpa", zona=z["nombre"])
            self.son("notificacion", cat="interfaz")
            self.decir(t["texto"])
            return
        self._limpieza_repartir(t, z, centro)

    def _limpieza_sitio_aqui(self, z):
        return next((s for s in z["sitios"] if s["mapa"] == self.mundo.id), None)

    def _limpieza_repartir(self, t, z, centro=None):
        """Pone las piezas de la ronda alrededor: en el agua, si es el mar; en la orilla, si es un río, un lago o un puerto."""
        m = self.mundo
        x, y = self.pos()
        s = self._limpieza_sitio_aqui(z)
        en_mar = m.tipo == "mar"
        agua = "mar"
        if not en_mar:
            ancla = self.lug(s["lugar"]) if s is not None and s["lugar"] else None
            if ancla is None or ancla.mapa != m.id:
                cerca = [q for q in m.lugares.values() if q.tipo in ("pesca", "embarcadero")]
                ref = centro or (x, y)
                ancla = min(cerca, key=lambda q: math.hypot(q.x - ref[0], q.y - ref[1])) if cerca else None
            from .extras import agua_de
            agua = (s["agua"] if s is not None and s["agua"] else None) or (agua_de(ancla, m) if ancla is not None else "rio")
            if centro is None:
                centro = (ancla.x, ancla.y) if ancla is not None else (x, y)
        elif centro is None:
            centro = (x, y)
            if s is not None and s["xy"] is not None and math.hypot(x - s["xy"][0], y - s["xy"][1]) > s["radio"]:
                centro = s["xy"]
        if t.get("cuantas"):
            plan = [("flota" if en_mar else "orilla", int(t["cuantas"]))]
        elif en_mar:
            plan = [("flota", AJ.entero("ronda_flotan")), ("fondo", AJ.entero("ronda_fondo"))]
        else:
            plan = [("orilla", AJ.entero("ronda_orilla"))]
        piezas = []
        for donde, cuantas in plan:
            ops = [b for b in BASURAS if donde in b["donde"] and (not b["aguas"] or agua in b["aguas"])] or [b for b in BASURAS if donde in b["donde"]]
            if not ops:
                continue
            for _ in range(max(0, cuantas)):
                b = random.choices(ops, weights=[b["peso"] for b in ops])[0]
                pos = self._limpieza_punto(centro, en_mar, t.get("origen") == "vertido")
                if pos is None:
                    continue
                piezas.append({"id": b["id"], "nombre": b["nombre"], "kg": round(b["kg"] * random.uniform(0.8, 1.25), 2), "x": pos[0], "y": pos[1],
                               "fondo": donde == "fondo", "objetos": list(b["objetos"])})
        if not piezas:
            self.terminar_trabajo(tr("Aquí no hay sitio donde buscar basura."))
            return
        t.update(piezas=piezas, total=len(piezas), mapa=m.id, fase="ronda", t_ping=0.0)
        texto = AJ.frase("frases_ronda_empieza", zona=z["nombre"], n=len(piezas))
        fondo = sum(1 for q in piezas if q["fondo"])
        if fondo:
            texto += " " + AJ.frase("frases_ronda_fondo", n=fondo)
        self.son("notificacion", cat="interfaz")
        self.decir(texto)
        self._limpieza_siguiente(t)

    def _limpieza_punto(self, centro, en_mar, cerca=False):
        m = self.mundo
        a_min, a_max = (AJ("ronda_min"), AJ("ronda_max")) if en_mar else (AJ("orilla_min"), AJ("orilla_max"))
        if cerca:                                                # lo que acaban de tirar: cerca, pero no encima de ti
            a_min, a_max = (12.0, 30.0) if en_mar else (4.0, 12.0)
        for _ in range(40):
            a = random.uniform(0, 2 * math.pi)
            d = random.uniform(a_min, a_max)
            px, py = centro[0] + math.sin(a) * d, centro[1] + math.cos(a) * d
            if not (3 < px < m.ancho - 3 and 3 < py < m.alto - 3):
                continue
            if en_mar:
                if _agua_abierta(m, px, py):
                    return px, py
            elif m.transitable(px, py) and m.superficie(px, py) not in ("pared", "fuera", "agua", "calzada"):
                return px, py
        if not en_mar and m.transitable(*centro):
            return m.punto_libre(centro[0] + random.uniform(-3, 3), centro[1] + random.uniform(-3, 3))
        return None

    def _limpieza_siguiente(self, t):
        """El GPS a la pieza más cercana, y lo que dice la O."""
        z = self.limpieza_zona_id(t["zona"])
        x, y = self.pos()
        if not t["piezas"]:
            return
        q = min(t["piezas"], key=lambda q: math.hypot(q["x"] - x, q["y"] - y))
        t["gps_de"] = q
        t["avisado"] = None
        self.fijar_gps(q["x"], q["y"], q["nombre"] + (tr(", en el fondo") if q["fondo"] else ""), auto=True, radio=3, callar=True)
        t["texto"] = tr("Limpieza de {zona}: llevas {n} de {total} piezas, {kilos}. Quedan {q}.").format(
            zona=z["nombre"] if z else "", n=t["n"], total=t["total"], kilos=kilos_txt(t["kilos"]), q=len(t["piezas"]))

    def limpieza_volver_gps(self):
        """La G con la limpieza en marcha y el GPS quitado: vuelve a la pieza más cercana o, antes de llegar, a la zona.
        Dice lo que falta. False si no hay a dónde llevarte (foro 1097: antes la G cerraba el juego)."""
        t = self.trabajo
        z = self.limpieza_zona_id(t.get("zona"))
        if z is None:
            return False
        if t.get("piezas"):
            self._limpieza_siguiente(t)
        else:
            s = self._limpieza_sitio_aqui(z) if self.mundo.tipo == "mar" else None
            if s is None or s.get("xy") is None:
                return False
            self.fijar_gps(s["xy"][0], s["xy"][1], z["nombre"], auto=True, radio=s["radio"] * 0.8, callar=True)
        self.decir(t.get("texto", ""))
        return True

    def limpieza_gps_zona(self, z):
        """Intro sobre una zona en el móvil (foro): el GPS al sitio donde se limpia esa agua. En el mar, si la zona tiene su
        punto en el agua, a ese punto; en tierra, al lugar de la zona o al embarcadero o punto de pesca más cercano de su
        localidad, desde donde se empieza la limpieza. Devuelve False si no hay a dónde llevarte."""
        from .extras import agua_de
        x, y = self.pos()
        aqui = self._limpieza_sitio_aqui(z)
        if aqui is not None and aqui["xy"] is not None and self.mundo.tipo == "mar":
            self.fijar_gps(aqui["xy"][0], aqui["xy"][1], z["nombre"], radio=aqui["radio"] * 0.8)
            self.repetir_gps()
            return True

        def marcar(l):
            self.gps_a_lugar(l)                                  # en otra localidad dice ya por dónde se va
            if l.mapa == self.mundo.id:
                self.repetir_gps()
            return True
        sitios = sorted(z["sitios"], key=lambda s: s["mapa"] != self.mundo.id)      # primero lo de esta localidad
        for s in sitios:
            m = self.mapas.get(s["mapa"])
            if m is None or m.tipo == "mar":
                continue
            l = self.lug(s["lugar"]) if s["lugar"] else None
            if l is None:
                cerca = [q for q in m.lugares.values() if q.tipo in ("pesca", "embarcadero") and (not s["agua"] or agua_de(q, m) == s["agua"])]
                ref = (x, y) if m.id == self.mundo.id else (m.ancho / 2.0, m.alto / 2.0)
                l = min(cerca, key=lambda q: math.hypot(q.x - ref[0], q.y - ref[1])) if cerca else None
            if l is not None:
                return marcar(l)
        cerca = [q for q in self.mundo.lugares.values() if q.tipo == "embarcadero"]       # el mar abierto: zarpar desde el embarcadero más cercano
        if cerca and any(s["mapa"] in self.mapas and self.mapas[s["mapa"]].tipo == "mar" for s in z["sitios"]) and self.mundo.tipo != "mar":
            return marcar(min(cerca, key=lambda q: math.hypot(q.x - x, q.y - y)))
        return False

    def limpieza_resumen(self, t, texto):
        extra = tr(" Has recogido {n} piezas, {kilos}.").format(n=t["n"], kilos=kilos_txt(t["kilos"])) if t.get("n") else ""
        if t.get("ganado"):
            extra += tr(" Has ganado {euros} euros.").format(euros=t["ganado"])
        return texto + extra

    def limpieza_paso(self, dt):
        """El trabajo de limpieza en marcha: cada frame, desde actualizar_trabajo."""
        t = self.trabajo
        z = self.limpieza_zona_id(t["zona"])
        if z is None:
            self.terminar_trabajo(tr("Se acaba la limpieza."))
            return
        j = self.j
        x, y = self.pos()
        if t["fase"] == "zarpar":
            s = self._limpieza_sitio_aqui(z)
            if s is None and self.mundo.tipo != "mar":           # te has ido a otra localidad en vez de zarpar
                self.terminar_trabajo(tr("Te has ido de {zona}: se acaba la limpieza.").format(zona=z["nombre"]))
                return
            if s is not None and self.mundo.tipo == "mar" and (s["xy"] is None or math.hypot(x - s["xy"][0], y - s["xy"][1]) <= s["radio"]):
                self._limpieza_repartir(t, z)
            elif s is not None and self.mundo.tipo == "mar" and not t.get("guiado"):
                t["guiado"] = True                               # en el mar, fuera de la zona: el GPS te lleva a ella
                self.fijar_gps(s["xy"][0], s["xy"][1], z["nombre"], auto=True, radio=s["radio"] * 0.8, callar=True)
            return
        if self.mundo.id != t["mapa"]:
            self.terminar_trabajo(self.limpieza_resumen(t, tr("Te has ido de {zona}: se acaba la limpieza.").format(zona=z["nombre"])))
            return
        if not t["piezas"]:
            return
        vel = abs(j.veh.vel) if j.veh else 0.0
        for q in list(t["piezas"]):
            d = math.hypot(q["x"] - x, q["y"] - y)
            if q["fondo"]:
                if d <= AJ("recoger_fondo"):
                    if self.buceando:
                        return self._limpieza_recoger(t, z, q)
                    if t["avisado"] is not q:
                        t["avisado"] = q
                        self.decir(AJ.frase("frases_fondo_aviso", nombre=q["nombre"][:1].upper() + q["nombre"][1:]))
                continue
            if j.veh:
                if d <= AJ("recoger_barco"):
                    if vel <= AJ("vel_recoger"):
                        return self._limpieza_recoger(t, z, q)
                    if t["avisado"] is not q:
                        t["avisado"] = q
                        self.decir(AJ.frase("frases_lento"))
            elif d <= (AJ("recoger_nado") if self.nadando else AJ("recoger_pie")):
                return self._limpieza_recoger(t, z, q)
        q = t["gps_de"] if t["gps_de"] in t["piezas"] else min(t["piezas"], key=lambda q: math.hypot(q["x"] - x, q["y"] - y))
        d = math.hypot(q["x"] - x, q["y"] - y)
        t["t_ping"] -= dt
        if t["t_ping"] <= 0:
            t["t_ping"] = AJ("ping_min") + (AJ("ping_max") - AJ("ping_min")) * min(1.0, d / max(1.0, AJ("deteccion")))
            self.son("basura_flota", xy=(q["x"], q["y"]), ref=8, maxd=AJ("deteccion") + 60, vol=0.8, tono=0.75 if q["fondo"] else 1.0)
        if self.gps is None and t["piezas"]:
            self._limpieza_siguiente(t)

    def _limpieza_recoger(self, t, z, q):
        t["piezas"].remove(q)
        t["n"] += 1
        t["kilos"] = round(t["kilos"] + q["kg"], 2)
        self.son("basura_chatarra" if q["fondo"] else "basura_sacar", xy=(q["x"], q["y"]), vol=0.9)
        self._limpieza_quitar(z, q["kg"], hablar=False)
        texto = AJ.frase("frases_pieza_fondo" if q["fondo"] else "frases_pieza", nombre=q["nombre"], kilos=kilos_txt(q["kg"]))
        if t["pagado"]:
            euros = max(1, int(round(q["kg"] * AJ("euros_kilo") * self.mult_trabajo("limpieza"))))
            t["ganado"] += euros
            self.dar_dinero(euros)
            texto += " " + tr("{euros} euros.").format(euros=euros)
        else:
            self.cambiar_ciudadania(AJ("voluntario_pieza"))
        self.decir(texto)
        if q["fondo"] and random.random() * 100 < AJ("tesoro_pct"):
            from . import mochila
            ident = random.choice(q["objetos"]) if q["objetos"] else (mochila.de("buceo") or {}).get("id")
            o = mochila.CATALOGO.get(ident or "")
            if o is not None and self.moc_meter(o["id"], False):
                self.son("recoger", cat="interfaz")
                self.decir(AJ.frase("frases_tesoro", cosa=o["nombre"]))
        if t["piezas"]:
            self._limpieza_siguiente(t)
            return
        self.limpieza_estado()["rondas"] = int(self.limpieza_estado().get("rondas", 0)) + 1
        self.app.son("mision_ok")
        fin = AJ.frase("frases_ronda_fin", zona=z["nombre"], kilos=kilos_txt(t["kilos"]))
        if t["pagado"]:
            prima = int(round(AJ("prima_ronda") * self.mult_trabajo("limpieza")))
            if prima:
                t["ganado"] += prima
                self.dar_dinero(prima, tr("Prima por la ronda completa"))
            self.servicio_hecho("limpieza", NOMBRE_TRABAJO)
        else:
            self.j.stats["buenas_acciones"] = self.j.stats.get("buenas_acciones", 0) + 1
            self.son("donativo", cat="interfaz")
            self.cambiar_ciudadania(AJ("voluntario_ronda"))
        self.limpieza_cambiar(z, 0.0)                                # que diga cómo queda el agua si ha cambiado de grado
        self.terminar_trabajo(self.limpieza_resumen(t, fin))

    # ------------------------------------------------------------------ el balneario
    def _limpieza_balnearios(self, hablar=True):
        """Después de la misión de la zona (Aguas turbias), su balneario abre a los días, o antes si el agua se limpia."""
        d = self.limpieza_estado()["balneario"]
        for z in ZONAS:
            if not z["balneario"] or not d.get(z["id"]):      # solo los que cerró su misión (limpieza_mision); 0, ya abierto
                continue
            if (self.dia >= d[z["id"]] or self.limpieza_valor(z) >= AJ("reabre_limpieza")):
                temprano = self.dia < d[z["id"]]
                d[z["id"]] = 0
                if temprano:                                     # abre antes porque se ha limpiado: siempre se dice
                    self.son("prestigio", cat="interfaz")
                    self.decir(AJ.frase("frases_balneario_reabre", zona=z["nombre"]))

    def limpieza_mision(self, m):
        """Acabas la misión de una zona con balneario (Aguas turbias): ya no vierten, pero el agua queda por limpiar."""
        if not self.cfg["limpieza_agua"] or m.get("repetible"):
            return
        for z in ZONAS:
            if z["mision"] == m.get("id") and z["balneario"] and z["id"] not in self.limpieza_estado()["balneario"]:
                self.limpieza_estado()["balneario"][z["id"]] = self.dia + AJ.entero("reabre_dias")
                self._limpieza_balnearios(False)                 # si ya estaba limpia, abre enseguida
                if self.limpieza_estado()["balneario"].get(z["id"]):
                    self.decir(AJ.frase("frases_mision", zona=z["nombre"]))

    def limpieza_cerrado(self, l):
        """Los días que le quedan cerrados a los baños de un balneario; 0, abiertos."""
        if not self.cfg["limpieza_agua"]:
            return 0
        self._limpieza_balnearios(False)
        d = self.limpieza_estado()["balneario"]
        for z in ZONAS:
            if z["balneario"] == l.id and d.get(z["id"]):
                return max(1, int(d[z["id"]]) - self.dia)
        return 0

    def limpieza_balneario_txt(self, l):
        z = next((z for z in ZONAS if z["balneario"] == l.id), None)
        return AJ.frase("frases_balneario_cerrado", zona=z["nombre"] if z else "", dias=self.limpieza_cerrado(l))

    # ------------------------------------------------------------------ cada día y la radio
    def dia_limpieza(self):
        """Cada día que pasa, el agua que nadie limpia se ensucia un poco, hasta un mínimo."""
        d = self.limpieza_estado()
        ultimo = int(d.get("dia") or self.dia)
        dias = max(0, self.dia - ultimo)
        d["dia"] = self.dia
        if dias and self.cfg["limpieza_agua"] and AJ("ensucia_dia") > 0:
            for z in ZONAS:
                v = self.limpieza_valor(z)
                if v > AJ("minimo"):
                    d["zonas"][z["id"]] = round(max(AJ("minimo"), v - AJ("ensucia_dia") * dias), 2)
            for ident in list(d["zonas"]):
                if ":" in ident and d["zonas"][ident] > AJ("minimo"):
                    d["zonas"][ident] = round(max(AJ("minimo"), d["zonas"][ident] - AJ("ensucia_dia") * dias), 2)
        self._limpieza_balnearios(False)

    def limpieza_noticias(self):
        """Lo que cuenta la radio del agua: quien limpia y lo que está sucio."""
        if not self.cfg["limpieza_agua"]:
            return []
        kilos = self.limpieza_estado()["kilos"]
        out = []
        for z in ZONAS:
            v = self.limpieza_valor(z)
            if v >= AJ("umbral_limpia") and _num(kilos.get(z["id"]), 0.0) > 0:
                out.append(AJ.frase("frases_radio_limpia", lugar=z["gente"], zona=z["nombre"]))
            elif v <= AJ("umbral_sucia"):
                out.append(AJ.frase("frases_radio_sucia", lugar=z["gente"], zona=z["nombre"]))
        return out

    def limpieza_txt(self):
        d = self.limpieza_estado()
        kg = sum(_num(x.get("kg"), 0.0) for x in d["bolsa"])
        return tr("El agua: {kilos} sacados. Bolsa de basura: {n} de {max}").format(kilos=kilos_txt(_num(self.j.stats.get("basura_kilos"), 0.0)), n=len(d["bolsa"]), max=AJ.entero("bolsa_max")) + \
            (" (" + kilos_txt(kg) + ")" if d["bolsa"] else "")

    # ------------------------------------------------------------------ la gente que tira basura
    def actualizar_limpieza(self, dt):
        v = self._vertido
        if v is not None:
            self._vertido_paso(v, dt)
            return
        if not (self.cfg["limpieza_agua"] and self.cfg["contaminadores"] and self.cfg["sucesos"]) or self.en_servidor or self.online_activo():
            return
        if self.mision or self.trabajo or self.j.estrellas or self.evento or self.transicion or self.app.pila[-1] is not self or self.buceando:
            return
        self._t_vertido -= dt
        if self._t_vertido > 0:
            return
        self._t_vertido = AJ.entre("vertido_min", "vertido_max", _AZAR)
        self.vertido()

    def vertido(self):
        """Alguien tira basura cerca del agua donde estás. Devuelve el vertido, o None si aquí no hay agua cerca."""
        from .menus import Menu, Opcion
        m = self.mundo
        x, y = self.pos()
        if m.tipo == "mar":
            pos = None
            for _ in range(30):
                a, d = random.uniform(0, 2 * math.pi), AJ.entre("vertido_dist_min", "vertido_dist_max")
                px, py = x + math.sin(a) * d, y + math.cos(a) * d
                if _agua_abierta(m, px, py):
                    pos = (px, py)
                    break
            if pos is None:
                return None
            tipo, agua = "barco", "mar"
        else:
            from .extras import agua_de
            sitios = [q for q in m.lugares.values() if q.tipo in ("pesca", "embarcadero") and math.hypot(q.x - x, q.y - y) <= AJ("vertido_cerca")]
            if not sitios:
                return None
            q = min(sitios, key=lambda q: math.hypot(q.x - x, q.y - y))
            pos, tipo, agua = (q.x, q.y), "camion", agua_de(q, m)
        z = self.limpieza_zona(m.id, agua, pos[0], pos[1])
        self.limpieza_cambiar(z, -AJ("vertido_ensucia"), hablar=False)
        v = {"x": pos[0], "y": pos[1], "mapa": m.id, "tipo": tipo, "zona": z["id"], "t": AJ("vertido_tiempo"), "encargado": False}
        self.son("vertido", xy=pos, ref=12, maxd=220, vol=1.0)
        texto = AJ.frase("frases_vertido_" + tipo, situar=self.situar(pos[0], pos[1], tr("Está")))

        def elegir(clave):
            def f():
                self.app.cerrar(menu)
                self.vertido_resolver(v, clave)
            return f
        menu = Menu(self.app, texto, [
            Opcion(tr("Denunciarlo a la policía"), elegir("denunciar"),
                   ayuda=tr("Sale mejor cuanto más te aprecian los vecinos. Si los cogen, te dan una recompensa y los que vertían sacan lo que han tirado.")),
            Opcion(tr("Encargarte tú"), elegir("encargarte"),
                   ayuda=tr("Vas hasta allí con el GPS. Se van al verte llegar, o plantan cara si es un camión, y lo tirado se queda para que lo recojas.")),
            Opcion(tr("Seguir a lo tuyo"), lambda: self.app.cerrar(menu), ayuda=tr("No haces nada: lo tirado se queda en el agua."))],
            intro=tr("Decide qué haces. F1 explica cada opción; Escape, sigues a lo tuyo"))
        self.app.abrir(menu)
        return v

    def vertido_resolver(self, v, clave):
        j = self.j
        z = self.limpieza_zona_id(v["zona"])
        if clave == "denunciar":
            j.stats["denuncias"] = j.stats.get("denuncias", 0) + 1
            if random.random() * 100 < min(95.0, AJ("denuncia_base") + j.ciudadania * AJ("denuncia_prestigio")):
                euros = random.randint(AJ.entero("recompensa_min"), max(AJ.entero("recompensa_min"), AJ.entero("recompensa_max")))
                self.son("emisora", cat="interfaz")
                self.decir(AJ.frase("frases_denuncia_ok", euros=euros), True)
                self.dar_dinero(euros)
                self.cambiar_ciudadania(AJ("denuncia_sube"))
                if z is not None:
                    self.limpieza_cambiar(z, AJ("vertido_ensucia"), hablar=False)
            else:
                self.decir(AJ.frase("frases_denuncia_mal"), True)
                self.cambiar_ciudadania(0.5)
            return
        if clave == "encargarte":
            v["encargado"] = True
            self._vertido = v
            self.fijar_gps(v["x"], v["y"], tr("el vertido"), auto=True, radio=AJ("vertido_llegar"), callar=True)
            self.decir(AJ.frase("frases_te_encargas"), True)

    def _vertido_paso(self, v, dt):
        if self.mundo.id != v["mapa"]:
            self._vertido = None
            self.quitar_gps_auto(fin=True)
            return
        v["t"] -= dt
        x, y = self.pos()
        if math.hypot(v["x"] - x, v["y"] - y) <= AJ("vertido_llegar"):
            self._vertido = None
            self.quitar_gps_auto(fin=True)
            z = self.limpieza_zona_id(v["zona"])
            if v["tipo"] == "camion" and self.evento is None and random.random() * 100 < AJ("pelea_pct"):
                self._vertido_pelea(v)
            else:
                self.decir(AJ.frase("frases_huyen"))
                self.cambiar_ciudadania(AJ("encargarte_sube"))
            if z is not None and not self.trabajo:
                self.empezar_limpieza(z, False, centro=(v["x"], v["y"]), n=AJ.entero("vertido_piezas"), origen="vertido")
            return
        if v["t"] <= 0:
            self._vertido = None
            self.quitar_gps_auto(fin=True)
            self.decir(AJ.frase("frases_vertido_escapa"))

    def _vertido_pelea(self, v):
        """Los del camión plantan cara: un suceso callejero de los de siempre, que acaba bien si los echas."""
        from .entidades import Persona
        personas = []
        for _ in range(random.randint(1, 2)):
            f = G.enemigo(G.grupo("pandillero_calle", tipo=tr("Vertedor ilegal"), arma="bate", salud=55))
            e = G.vestir(Persona("enemigo", *self.mundo.punto_libre(v["x"] + random.uniform(-3, 3), v["y"] + random.uniform(-3, 3)), f["nombre"]), f)
            e.hostil, e.estado, e.activo, e.tag, e.agresor = True, "ataca", True, "evento", True
            personas.append(e)
        self.personas += personas
        premio = random.randint(AJ.entero("recompensa_min"), max(AJ.entero("recompensa_min"), AJ.entero("recompensa_max")))
        self.evento = {"tipo": "vertido", "clase": "banda", "t": 120.0, "personas": personas, "premio": premio,
                       "suceso": {"gracias": AJ.frase("frases_pelea_gana"), "pierdes": AJ.frase("frases_vertido_escapa")}}
        self.son("grito", xy=(v["x"], v["y"]), ref=10, maxd=120)
        self.decir(AJ.frase("frases_pelea"))
