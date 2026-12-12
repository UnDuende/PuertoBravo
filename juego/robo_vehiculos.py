"""Te roban el vehículo (1.8.4, foro). Opciones, Movimiento y conducción: «Te pueden robar el vehículo aparcado en la
calle» (no, riesgo bajo, moderado, que es lo de serie, o alto) y «Recuperar tu vehículo robado» (unas veces a las
buenas y otras a las malas, siempre a las buenas o siempre a las malas).

Un vehículo tuyo aparcado en la calle, fuera de un garaje o de un aparcamiento vigilado, puede desaparecer. El riesgo de
cada hora depende de:
- el barrio (los del puerto y el polígono, más; la colina, menos; en un barrio de una banda, más; en uno tuyo, mucho
  menos; si la policía ha desarticulado a la banda que manda allí, menos), y de la hora (de noche, el doble);
- lo que vale el vehículo, la seguridad que le has montado en el taller y tu fama en la calle (a quien temen, no le
  tocan el coche);
- tus enemigos: las bandas que van a por ti, los rivales que te la tienen jurada y, si eres policía, las bandas a las
  que aprietas. Entonces el robo puede ser intencionado, una represalia, y el escondite está lleno de los suyos.

La seguridad se monta en el taller, como las demás mejoras: la alarma (el ladrón suele salir corriendo; con el segundo
nivel, además, te avisa al móvil esté donde esté), el inmovilizador (casi nunca consiguen arrancarlo, salvo los que van
a por ti, que saben lo que hacen) y el localizador (si se lo llevan, sabes dónde está). Los aparcamientos vigilados son
los de los hoteles, el aeropuerto, los hospitales, la estación, el casino, los concesionarios y las comisarías: un coche
a unos metros de ellos no se lo lleva nadie, a cambio de una cuota cada medianoche.

Cuando te lo roban, te enteras al momento si oyes la alarma, si te avisa la alarma o el localizador por el móvil, o al
volver adonde lo dejaste (o al mirar Mis vehículos, o al día siguiente). Entonces eliges, en Mis vehículos, en la parte de
arriba del móvil o en cualquier comisaría:
- denunciarlo: la policía lo busca unos días y, si lo encuentra, te lo deja en un garaje tuyo o a la puerta de la
  comisaría; si no, y lo tenías asegurado, el seguro te paga una parte de lo que vale;
- buscarlo por tu cuenta: una misión generada. Con localizador vas derecho al escondite; sin él, primero preguntas por
  el barrio. Allí te espera el ladrón (con navaja o con pistola), su banda o, si era una represalia, los que van a por
  ti. Otras veces lo han dejado tirado y basta con ir a por él.
Si no haces nada, a los pocos días lo despiezan o lo venden: se pierde (con seguro, te pagan una parte).

Nada de esto en un servidor en línea ni en una localidad de otra época (New Calder, 1929), donde tampoco se montan
alarmas, inmovilizadores ni localizadores. Los números, las frases, el riesgo de cada barrio y los aparcamientos
vigilados están en data/datos/foro_banda.json (robo_vehiculos, barrios_robo y aparcamientos_vigilados). El estado, en
Jugador.foro_banda["robos"].
"""
from . import contenido
from .i18n import tr
import math
import random

from . import gente as G
from . import registro
from .ajustes import Ajustes

NIVELES = ("moderado", "bajo", "alto", "no")
RECUPERAR = ("mixto", "pacifico", "duro")
SEGURIDAD = ("alarma", "inmovilizador", "localizador")          # los efectos de las mejoras del taller que protegen del robo

AJ = Ajustes("robo_vehiculos", {
    # el riesgo: por ciento por hora y lo que lo multiplica (por ciento sobre 100)
    "base_hora": 0.15, "bajo_pct": 45, "alto_pct": 220, "noche_pct": 200, "noche_desde": 22, "noche_hasta": 6,
    "banda_pct": 130, "tuyo_pct": 35, "desarticulada_pct": 60, "caro_precio": 25000, "caro_pct": 140, "barato_precio": 6000, "barato_pct": 70,
    "fama_respeto": 50, "enemigo_pct": 40, "enemigos_max": 150, "alarma_pct": 70,
    "gracia_dias": 2, "calma_horas": 24, "cerca_metros": 60, "horas_max": 48,
    # la seguridad
    "alarma_metros": 260, "alarma_frustra": 50, "inmov_frustra": 80, "inmov_represalia": 35,
    # quién se lo lleva
    "represalia_pct": 45, "banda_robo_pct": 30,
    # los aparcamientos vigilados
    "vigilado_metros": 35, "aviso_riesgo": 6,
    # lo que pasa después
    "plazo_dias": 3, "denuncia_dias_min": 2, "denuncia_dias_max": 4, "policia_base": 45, "policia_localizador": 40,
    "policia_banda": 15, "policia_agente": 15, "seguro_robo_pct": 60, "dano_min": 10, "dano_max": 45,
    "pacifico_pct": 35, "ladron_salud": 60, "banda_n": 3, "banda_salud": 75, "represalia_n": 5, "rep_banda": 5, "descubre_metros": 25,
}, {
    "tipos_escondite": ["desguace", "contrabando", "proveedor", "taller", "bar", "taberna", "club", "empenos", "pesca", "exportacion"],
    "tipos_pista": ["bar", "taberna", "comida", "club", "apuestas", "tienda", "loteria"],
    "armas_ladron": ["navaja", "navaja", "pistola"],
    "frases_alarma_huye": [tr("¡Salta la alarma de {coche}! Quien intentaba llevárselo sale corriendo. Sigue en su sitio."),
                           tr("La alarma de {coche} chilla en mitad de la calle y alguien se aleja a toda prisa. Tu vehículo sigue ahí.")],
    "frases_inmovilizador": [tr("Alguien ha intentado llevarse {coche}, pero el inmovilizador no le ha dejado arrancarlo. Sigue en su sitio."),
                             tr("Han forzado la puerta de {coche}, pero con el inmovilizador no hay manera de arrancarlo. Lo han dejado donde estaba.")],
    "frases_alarma_tarde": [tr("¡Salta la alarma de {coche}! Llegas tarde: se lo están llevando a toda velocidad."),
                            tr("La alarma de {coche} suena y se aleja calle abajo: te lo acaban de robar.")],
    "frases_movil_alarma": [tr("Mensaje de la alarma de {coche}: alguien lo ha arrancado sin la llave. Te lo están robando.")],
    "frases_localizador": [tr("Aviso de tu localizador: {coche} se está moviendo sin ti. Te lo han robado; el localizador sabe dónde está.")],
    "frases_descubres": [tr("{coche} ya no está donde lo dejaste: te lo han robado."), tr("Vuelves adonde dejaste {coche} y no está. Te lo han robado.")],
    "frases_al_dia": [tr("Un vecino de {donde} te llama: anoche vio cómo se llevaban {coche}. Te lo han robado.")],
    "frases_que_hacer": [tr("Puedes denunciarlo a la policía o buscarlo por tu cuenta: en el móvil, arriba del todo o en Mis vehículos, o en cualquier comisaría.")],
    "frases_represalia": [tr("No ha sido un robo cualquiera: es cosa de {quien}. Te lo han quitado para que sepas que van a por ti."),
                          tr("Dejan una nota en el suelo, donde estaba {coche}: «Saludos de {quien}».")],
    "frases_banda": [tr("En la calle se dice que se lo ha llevado gente de {quien}.")],
    "frases_ladron": [tr("Alguien del barrio dice que se lo llevó {quien}, que roba coches para venderlos por piezas.")],
    "frases_sin_localizador": [tr("Sin localizador, toca preguntar. En {lugar} conocen a quien mueve coches robados por {barrio}: ve allí y pregunta."),
                               tr("Nadie sabe nada, pero en {lugar} siempre hay quien se entera de todo. Empieza por ahí.")],
    "frases_pista": [tr("Te cuentan que {coche} está en {lugar}. Ve allí a por él."), tr("Por unas monedas, alguien te susurra que han escondido {coche} en {lugar}.")],
    "frases_con_localizador": [tr("Tu localizador marca {coche} en {lugar}. Ve allí a por él."), tr("El localizador lo tiene claro: {coche} está en {lugar}.")],
    "frases_abandonado": [tr("Parece que lo han dejado tirado: puede que no quede nadie vigilándolo."), tr("Quien se lo llevó no tenía interés en quedárselo: ve a por él.")],
    "frases_ladron_espera": [tr("Quien se lo llevó, {quien}, sigue allí, con {arma} en la mano."), tr("Allí está {quien}, y no lo va a devolver por las buenas: lleva {arma}.")],
    "frases_banda_espera": [tr("Lo guarda gente de {quien}, y no están solos. Ve con cuidado.")],
    "frases_represalia_espera": [tr("Es una trampa de {quien}: te esperan unos cuantos de los suyos, armados.")],
    "frases_recuperado": [tr("Recuperas {coche}: está a la puerta de {lugar}. {estado}"), tr("{coche} vuelve a ser tuyo. Lo tienes a la puerta de {lugar}. {estado}")],
    "frases_policia_ok": [tr("Mensaje de la policía: hemos encontrado {coche}. Te lo dejamos {donde}. {estado}")],
    "frases_policia_no": [tr("Mensaje de la policía: cerramos la investigación del robo de {coche} sin encontrarlo. Lo sentimos.")],
    "frases_perdido": [tr("Ya es tarde para {coche}: lo han despiezado y vendido por partes. Lo has perdido."),
                       tr("De {coche} ya no queda nada: a estas horas está repartido por los desguaces. Lo has perdido.")],
    "frases_seguro_paga": [tr("Mensaje de tu aseguradora: por el robo de {coche} te ingresamos {euros} euros en el banco.")],
    "frases_denuncia": [tr("Denuncias el robo de {coche}. El agente lo apunta todo: «Le diremos algo en unos días». Será el día {dia}."),
                        tr("Pones la denuncia por el robo de {coche}. La policía lo buscará; sabrás algo el día {dia}.")],
    "frases_vigilado": [tr("Dejas {coche} en el aparcamiento vigilado de {lugar}: {cuota} euros cada medianoche, y a salvo de ladrones."),
                        tr("{coche} se queda en el aparcamiento vigilado de {lugar}. Cuesta {cuota} euros al día y aquí no lo toca nadie.")],
    "frases_vigilado_gratis": [tr("Dejas {coche} junto a {lugar}: con los agentes en la puerta, aquí no lo toca nadie.")],
    "frases_riesgo": [tr("Cuidado: en {barrio} roban coches, y más de noche. Un garaje, un aparcamiento vigilado o la seguridad del taller lo protegen."),
                      tr("Esta zona de {barrio} no es buena para dejar el coche en la calle. Piénsalo, o móntale una alarma en el taller.")],
    "frases_impago": [tr("No te llega para el aparcamiento vigilado: {euros} euros. Hoy tus vehículos de allí se quedan sin vigilancia.")],
}, cero=("bajo_pct", "tuyo_pct", "desarticulada_pct", "fama_respeto", "enemigo_pct", "enemigos_max", "alarma_frustra", "inmov_frustra", "inmov_represalia",
         "represalia_pct", "banda_robo_pct", "gracia_dias", "calma_horas", "cerca_metros", "aviso_riesgo", "policia_base", "policia_localizador", "policia_banda",
         "policia_agente", "seguro_robo_pct", "dano_min", "dano_max", "pacifico_pct", "rep_banda", "noche_desde", "noche_hasta", "plazo_dias"))

# El riesgo de cada barrio, en por ciento sobre lo normal (100). Un barrio que no esté aquí vale 100.
_BARRIOS_SERIE = [{"barrio": "puerto", "factor": 170}, {"barrio": "poligono", "factor": 150}, {"barrio": "torres", "factor": 130},
                  {"barrio": "viejo", "factor": 110}, {"barrio": "playa", "factor": 100}, {"barrio": "centro", "factor": 90},
                  {"barrio": "jardines", "factor": 70}, {"barrio": "colina", "factor": 55}, {"barrio": "sl_marina", "factor": 140},
                  {"barrio": "sl_casco", "factor": 90}, {"barrio": "sl_ensanche", "factor": 80}, {"barrio": "sl_campus", "factor": 100},
                  {"barrio": "mf_penal", "factor": 120}, {"barrio": "villaseca", "factor": 50}]
# Los aparcamientos vigilados: junto a un lugar de estos tipos, y lo que cuesta cada medianoche por vehículo.
_VIGILADOS_SERIE = [{"tipo": "hotel", "cuota": 10}, {"tipo": "aeropuerto", "cuota": 12}, {"tipo": "hospital", "cuota": 6}, {"tipo": "estacion", "cuota": 8},
                    {"tipo": "casino", "cuota": 10}, {"tipo": "concesionario", "cuota": 5}, {"tipo": "comisaria", "cuota": 0}]
BARRIOS = {}
VIGILADOS = {}


def configurar(datos):
    BARRIOS.clear()
    for d in datos.get("barrios_robo") or _BARRIOS_SERIE:
        if isinstance(d, dict) and d.get("barrio"):
            try:
                BARRIOS[str(d["barrio"])] = max(0.0, float(d.get("factor", 100)))
            except (TypeError, ValueError):
                pass
    VIGILADOS.clear()
    for d in datos.get("aparcamientos_vigilados") or _VIGILADOS_SERIE:
        if isinstance(d, dict) and d.get("tipo"):
            try:
                VIGILADOS[str(d["tipo"])] = max(0, int(d.get("cuota", 0)))
            except (TypeError, ValueError):
                pass


configurar({})


def nivel(p):
    n = p.cfg["robo_vehiculos"]
    return n if n in NIVELES else "moderado"


def activo(p):
    """La opción, sin conexión y en una localidad de hoy."""
    from .mudanza import en_otra_epoca
    return nivel(p) != "no" and contenido.permite(p, "robo_vehiculos") and not en_otra_epoca(p)


def mejoras_de(cosa):
    return dict((cosa.get("mejoras") if isinstance(cosa, dict) else getattr(cosa, "mejoras", None)) or {})


def seguridad(cosa):
    """{alarma, inmovilizador, localizador: nivel} de un vehículo o de su ficha."""
    from . import sistemas
    m = mejoras_de(cosa)
    out = {e: 0 for e in SEGURIDAD}
    for k, n in m.items():
        ef = (sistemas.MEJORAS.get(k) or {}).get("efecto")
        if ef in out:
            try:
                out[ef] += int(n or 0)
            except (TypeError, ValueError):
                pass
    return out


def _nombre(p, cosa):
    if isinstance(cosa, dict):
        return cosa.get("nombre") or (p.modelos.get(cosa.get("modelo")) or {}).get("nombre") or tr("tu vehículo")
    return cosa.nombre


def _barrio(mapa, x, y):
    try:
        return mapa.barrio(x, y) if getattr(mapa, "barrios", None) else None
    except Exception:
        return None


class RoboVehiculos:
    """Mixin de Partida (por medio de foro_banda.ForoBanda)."""

    def rb(self):
        fb = self.foro_banda_estado()
        d = fb.setdefault("robos", {})
        d.setdefault("lista", [])              # los robos en curso: {"id", "ficha", "mapa", "x", "y", "barrio", "donde", "dia", "sabido", "quien", "escondite", "pista"...}
        d.setdefault("sec", 0)
        d.setdefault("comprobado", None)       # el minuto absoluto de la última vez que se miró el riesgo
        d.setdefault("ultimo", -10 ** 9)       # el minuto absoluto del último robo
        d.setdefault("impago", -1)             # el día en que no pudiste pagar el aparcamiento vigilado
        d.setdefault("avisado", {})            # barrio -> día en que se te avisó de que allí roban coches
        return d

    def rb_ahora(self):
        return self.dia * 1440 + self.reloj

    def rb_robo(self, rid):
        return next((r for r in self.rb()["lista"] if r.get("id") == rid), None)

    def rb_robos(self, sabidos=True):
        return [r for r in self.rb()["lista"] if r.get("sabido") or not sabidos]

    # ------------------------------------------------------------------ dónde está a salvo
    def rb_vigilado(self, mapa, x, y):
        """El lugar del aparcamiento vigilado que hay a unos metros, o None."""
        if self.rb()["impago"] == self.dia:
            return None
        r = AJ("vigilado_metros")
        for l in getattr(mapa, "lugares", {}).values():
            if l.tipo in VIGILADOS and "xy" not in l.d and math.hypot(l.x - x, l.y - y) <= r:
                return l
        return None

    def rb_candidatos(self):
        """Tus vehículos aparcados en la calle que se pueden llevar: [(vehículo o ficha, mapa, x, y)]."""
        out = []
        x0, y0 = self.pos()
        ms = self.mision or {}
        chofer = (getattr(self, "chofer", None) or {}).get("veh")
        for v in self.mis_vivos():
            if (v is self.j.veh or v is chofer or v is ms.get("veh") or v.modelo.get("vuela") or v.modelo.get("barco") or getattr(v, "con_chofer", False)
                    or v.ardiendo >= 0 or v.muerto):
                continue
            if v.dist(x0, y0) < AJ("cerca_metros"):
                continue
            out.append((v, self.mundo, v.x, v.y))
        for d in self.mis_lejos:
            m = self.mapas.get(d.get("mapa"))
            mo = self.modelos.get(d.get("modelo")) or {}
            if m is None or getattr(m, "epoca", None) or mo.get("vuela") or mo.get("barco") or m is self.mundo:
                continue
            try:
                out.append((d, m, float(d.get("x", 0)), float(d.get("y", 0))))
            except (TypeError, ValueError):
                continue
        return out

    # ------------------------------------------------------------------ el riesgo
    def rb_enemigos(self):
        """Quién va a por ti y podría quitarte el coche por represalia: [{"tipo", "banda", "nombre"}]."""
        j = self.j
        ok = self._fp_bandas_ok()                                # partes del juego que siempre están: sin red (issue 123, B9b)
        out = []
        for n, rep in (j.rep_bandas or {}).items():
            if rep <= -30 and n not in ok:
                out.append({"tipo": "banda", "banda": n, "nombre": n})
        for n in self.pb_enemigas():                             # las bandas que aprietas como policía (policia_bandas.py)
            if n not in ok and not any(e["banda"] == n for e in out):
                out.append({"tipo": "banda", "banda": n, "nombre": n})
        for rv in self.rv_lista():
            if rv.get("banda") and rv["banda"] in ok:
                continue
            out.append({"tipo": "rival", "banda": rv.get("banda") or "", "nombre": f"{rv['nombre']}, {rv['apodo']}"})
        return out

    def rb_riesgo(self, cosa, mapa, x, y, hora=None):
        """Por ciento, por hora, de que intenten llevarse ese vehículo aparcado ahí."""
        if self.rb_vigilado(mapa, x, y) is not None or self.sis.mascotas.vigila(cosa if hasattr(cosa, "x") else None):      # o tu perro lo vigila (mascotas_mas.py)
            return 0.0
        n = nivel(self)
        if n == "no":
            return 0.0
        f = AJ("base_hora") * {"bajo": AJ("bajo_pct"), "alto": AJ("alto_pct")}.get(n, 100.0) / 100.0
        b = _barrio(mapa, x, y)
        if b is not None:
            f *= BARRIOS.get(b["id"], 100.0) / 100.0 * self.sis.estilos.robo_barrio(mapa, b)      # un barrio reforzado o el tuyo de policía comunitario (estilos.py)
            if b["id"] in self.j.territorios:
                f *= AJ("tuyo_pct") / 100.0
            else:
                banda = self.banda_de_barrio(b)
                if banda:
                    fuera = self.pb_desarticulada(banda)
                    f *= (AJ("desarticulada_pct") if fuera else AJ("banda_pct")) / 100.0
        h = int(((self.reloj // 60) % 24) if hora is None else hora)
        if h >= AJ.entero("noche_desde") or h < AJ.entero("noche_hasta"):
            f *= AJ("noche_pct") / 100.0
        ident = cosa.get("modelo") if isinstance(cosa, dict) else cosa.modelo.get("id")
        precio = float((self.modelos.get(ident) or {}).get("precio", 0) or 0)
        if precio >= AJ("caro_precio"):
            f *= AJ("caro_pct") / 100.0
        elif 0 < precio <= AJ("barato_precio"):
            f *= AJ("barato_pct") / 100.0
        rep = max(0.0, min(100.0, float(self.j.reputacion or 0)))
        f *= max(0.0, 1.0 - AJ("fama_respeto") / 100.0 * rep / 100.0)
        f *= 1.0 + min(AJ("enemigos_max"), AJ("enemigo_pct") * len(self.rb_enemigos())) / 100.0
        if seguridad(cosa)["alarma"]:
            f *= AJ("alarma_pct") / 100.0                         # la lucecita del salpicadero ya espanta a más de uno
        return f

    def rb_riesgo_dia(self, cosa, mapa, x, y):
        """Por ciento de que lo intenten en un día entero aparcado ahí, para avisar."""
        q = 1.0
        for h in range(24):
            q *= 1.0 - min(1.0, self.rb_riesgo(cosa, mapa, x, y, h) / 100.0)
        return (1.0 - q) * 100.0

    def rb_riesgo_txt(self, cosa, mapa, x, y):
        if self.rb_vigilado(mapa, x, y) is not None:
            return tr("a salvo en un aparcamiento vigilado")
        r = self.rb_riesgo_dia(cosa, mapa, x, y)
        return tr("riesgo de robo bajo") if r < 3 else tr("riesgo de robo medio") if r < 8 else tr("riesgo de robo alto")

    # ------------------------------------------------------------------ cada fotograma
    def actualizar_robos(self, dt):
        if not activo(self):
            return
        d = self.rb()
        ahora = self.rb_ahora()
        self._rb_al_bajarte(d)
        self._rb_descubrir(d)
        if d["comprobado"] is None or ahora < d["comprobado"]:
            d["comprobado"] = ahora
            return
        if ahora - d["comprobado"] < 60:
            return
        horas = min(AJ("horas_max"), (ahora - d["comprobado"]) / 60.0)
        d["comprobado"] = ahora
        if self.dia < AJ.entero("gracia_dias") or ahora - d["ultimo"] < AJ("calma_horas") * 60:
            return
        for cosa, mapa, x, y in self.rb_candidatos():
            p_h = min(1.0, self.rb_riesgo(cosa, mapa, x, y) / 100.0)
            if p_h <= 0:
                continue
            if random.random() < 1.0 - (1.0 - p_h) ** horas:
                self.rb_intento(cosa, mapa, x, y)
                d["ultimo"] = ahora
                break

    def _rb_al_bajarte(self, d):
        """Te bajas de un vehículo tuyo: si queda en un aparcamiento vigilado se dice, y si la zona es mala, se avisa."""
        antes = getattr(self, "_rb_veh_antes", None)
        ahora = self.j.veh
        self._rb_veh_antes = ahora
        if antes is None or ahora is not None or not self.es_mio(antes) or antes.muerto or antes.modelo.get("vuela") or antes.modelo.get("barco"):
            return
        l = self.rb_vigilado(self.mundo, antes.x, antes.y)
        if l is not None:
            cuota = VIGILADOS.get(l.tipo, 0)
            if cuota:
                self.decir(AJ.frase("frases_vigilado", coche=antes.nombre, lugar=l.nombre, cuota=cuota))
            else:
                self.decir(AJ.frase("frases_vigilado_gratis", coche=antes.nombre, lugar=l.nombre))
            return
        b = _barrio(self.mundo, antes.x, antes.y)
        if b is None or d["avisado"].get(b["id"]) == self.dia or AJ("aviso_riesgo") <= 0:
            return
        if self.rb_riesgo_dia(antes, self.mundo, antes.x, antes.y) >= AJ("aviso_riesgo"):
            d["avisado"][b["id"]] = self.dia
            self.decir(AJ.frase("frases_riesgo", barrio=b.get("nombre", "")))

    def _rb_descubrir(self, d):
        """Vuelves adonde lo dejaste y no está."""
        x, y = self.pos()
        for r in d["lista"]:
            if not r.get("sabido") and r.get("mapa") == self.mundo.id and math.hypot(float(r.get("x", 0)) - x, float(r.get("y", 0)) - y) < AJ("descubre_metros"):
                self._rb_saber(r, AJ.frase("frases_descubres", coche=self._rb_nombre(r)))

    def _rb_saber(self, r, frase):
        r["sabido"] = True
        self.son("error", cat="interfaz", vol=0.6)
        partes = [frase]
        q = r.get("quien") or {}
        if q.get("tipo") == "represalia":
            partes.append(AJ.frase("frases_represalia", quien=q.get("nombre", ""), coche=self._rb_nombre(r)))
        partes.append(AJ.frase("frases_que_hacer"))
        self.decir(" ".join(partes))

    def _rb_nombre(self, r):
        return _nombre(self, r.get("ficha") or {})

    # ------------------------------------------------------------------ el intento
    def _rb_quien(self, mapa, x, y, rng=random, forzar=None):
        """Quién se lo lleva: un ladrón cualquiera, gente de una banda o, si tienes enemigos, una represalia."""
        armas = AJ.lista("armas_ladron") or ["navaja"]
        g = rng.choice(("h", "m"))
        if forzar:
            return {"tipo": "represalia", "banda": forzar, "nombre": forzar, "g": g, "arma": rng.choice(armas)}
        enemigos = self.rb_enemigos()
        if enemigos and rng.random() * 100 < AJ("represalia_pct"):
            e = rng.choice(enemigos)
            return {"tipo": "represalia", "banda": e["banda"], "nombre": e["nombre"], "g": g, "arma": rng.choice(armas)}
        b = _barrio(mapa, x, y)
        banda = ""
        if b is not None and b["id"] not in self.j.territorios:
            try:
                banda = self.banda_de_barrio(b) or ""
            except Exception:
                banda = b.get("banda") or ""
        if banda and banda != getattr(self.j, "banda_nombre", "") and rng.random() * 100 < AJ("banda_robo_pct"):
            return {"tipo": "banda", "banda": banda, "nombre": banda, "g": g, "arma": rng.choice(armas)}
        nombres = G.nombres(g) or [tr("Toni")]
        apodos = G.lista("apodos") or [tr("el Gato")]
        return {"tipo": "ladron", "banda": "", "nombre": f"{rng.choice(nombres)}, {rng.choice(apodos)}", "g": g, "arma": rng.choice(armas)}

    def rb_intento(self, cosa, mapa, x, y, forzar=None, rng=random):
        """Alguien intenta llevarse un vehículo tuyo. La alarma y el inmovilizador lo pueden parar. Devuelve el robo, o None."""
        seg = seguridad(cosa)
        nombre = _nombre(self, cosa)
        quien = self._rb_quien(mapa, x, y, rng, forzar)
        px, py = self.pos()
        oye = bool(seg["alarma"]) and mapa is self.mundo and math.hypot(x - px, y - py) <= AJ("alarma_metros")
        movil = seg["alarma"] >= 2
        if oye:
            self.son("alarma", xy=(x, y), ref=8, maxd=AJ("alarma_metros") + 40, vol=0.8)
        frustra = seg["inmovilizador"] and rng.random() * 100 < (AJ("inmov_represalia") if quien["tipo"] == "represalia" else AJ("inmov_frustra"))
        huye = not frustra and seg["alarma"] and rng.random() * 100 < AJ("alarma_frustra")
        st = self.j.stats
        if frustra or huye:
            st["robos_vehiculo_frustrados"] = st.get("robos_vehiculo_frustrados", 0) + 1
            registro.info("robo_vehiculos", "Intento frustrado", inmovilizador=bool(frustra), alarma=bool(huye))
            if oye or movil:
                if not oye:
                    self.son("movil", cat="interfaz", vol=0.6)
                self.decir(AJ.frase("frases_inmovilizador" if frustra else "frases_alarma_huye", coche=nombre))
            return None
        r = self._rb_robar(cosa, mapa, x, y, quien, seg, rng)
        self.sis.vida_mas.al_robo_coche()                        # el seguro de coche (vida_mas.py, 1.8.6)
        if oye:
            self._rb_saber(r, AJ.frase("frases_alarma_tarde", coche=nombre))
        elif movil:
            self.son("movil", cat="interfaz", vol=0.7)
            self._rb_saber(r, AJ.frase("frases_movil_alarma", coche=nombre))
        elif seg["localizador"]:
            self.son("movil", cat="interfaz", vol=0.7)
            self._rb_saber(r, AJ.frase("frases_localizador", coche=nombre))
        return r

    def _rb_robar(self, cosa, mapa, x, y, quien, seg, rng=random):
        d = self.rb()
        if isinstance(cosa, dict):
            if cosa in self.mis_lejos:
                self.mis_lejos.remove(cosa)
            ficha = {k: v for k, v in cosa.items() if k not in ("ultimo", "ardiendo")}
        else:
            ficha = dict(self._veh_fuera_dict(cosa), n=int(getattr(cosa, "mio_n", 0)))
            if getattr(self, "ultimo_veh", None) is cosa:
                self.ultimo_veh = None
            self.quitar_vehiculo(cosa)
        b = _barrio(mapa, x, y)
        d["sec"] += 1
        r = {"id": d["sec"], "ficha": ficha, "mapa": mapa.id, "x": x, "y": y, "barrio": b["id"] if b else "", "barrio_nombre": b.get("nombre", "") if b else "",
             "donde": ficha.get("donde") or "", "dia": self.dia, "sabido": False, "quien": quien, "localizador": bool(seg["localizador"]),
             "asegurado": bool(self.seguro_cubre()), "plazo": self.dia + AJ.entero("plazo_dias"), "denuncia": None}
        r["escondite"] = self._rb_escondite(mapa, quien.get("banda"), rng)
        r["pista"] = self._rb_pista(mapa, r["escondite"], rng)
        d["lista"].append(r)
        st = self.j.stats
        st["vehiculos_robados_a_ti"] = st.get("vehiculos_robados_a_ti", 0) + 1
        registro.info("robo_vehiculos", "Vehículo robado", modelo=ficha.get("modelo"), quien=quien.get("tipo"), localizador=r["localizador"])
        return r

    def _rb_lugares(self, mapa, tipos):
        mias = set(self.j.propiedades)
        return [l for l in getattr(mapa, "lugares", {}).values()
                if l.tipo in tipos and "xy" not in l.d and l.id not in mias and l.tipo not in ("salida", "muelle", "embarcadero", "comisaria")]

    def _rb_escondite(self, mapa, banda, rng=random):
        ls = self._rb_lugares(mapa, set(AJ.lista("tipos_escondite")))
        if banda:
            suyos = []
            for l in ls:
                b = _barrio(mapa, l.x, l.y)
                try:
                    if b is not None and self.banda_de_barrio(b) == banda:
                        suyos.append(l)
                except Exception:
                    pass
            ls = suyos or ls
        if not ls:
            ls = [l for l in getattr(mapa, "lugares", {}).values() if "xy" not in l.d and l.tipo not in ("salida", "muelle", "embarcadero", "comisaria")]
        return rng.choice(ls).id if ls else ""

    def _rb_pista(self, mapa, escondite, rng=random):
        ls = [l for l in self._rb_lugares(mapa, set(AJ.lista("tipos_pista"))) if l.id != escondite]
        return rng.choice(ls).id if ls else ""

    def rb_forzar_robo(self, banda):
        """Una represalia: los de esa banda se llevan uno de tus vehículos de la calle (policia_bandas.py). El robo o None."""
        if not activo(self):
            return None
        cands = self.rb_candidatos()
        if not cands:
            return None
        cosa, mapa, x, y = random.choice(cands)
        self.rb()["ultimo"] = self.rb_ahora()
        return self.rb_intento(cosa, mapa, x, y, forzar=banda)

    # ------------------------------------------------------------------ denunciar
    def rb_denuncia_motivo(self, r):
        if r.get("denuncia"):
            return tr("Ya lo has denunciado: la policía te dirá algo el día {dia}.").format(dia=r["denuncia"]["dia"])
        if self.j.estrellas:
            return tr("Con la policía buscándote, mejor no pisar una comisaría.")
        return ""

    def rb_prob_policia(self, r):
        p = AJ("policia_base") + (AJ("policia_localizador") if r.get("localizador") else 0)
        if (r.get("quien") or {}).get("tipo") in ("banda", "represalia"):
            p -= AJ("policia_banda")
        try:
            if self.es_agente():
                p += AJ("policia_agente")
        except Exception:
            pass
        return max(5.0, min(95.0, p))

    def rb_denunciar(self, rid):
        r = self.rb_robo(rid)
        if r is None:
            return ""
        motivo = self.rb_denuncia_motivo(r)
        if motivo:
            self.app.son("error")
            return motivo
        dia = self.dia + random.randint(*sorted((AJ.entero("denuncia_dias_min"), AJ.entero("denuncia_dias_max"))))
        r["denuncia"] = {"dia": dia}
        r["sabido"] = True
        self.son("menu_ok", cat="interfaz")
        return AJ.frase("frases_denuncia", coche=self._rb_nombre(r), dia=dia)

    # ------------------------------------------------------------------ buscarlo
    def rb_buscar_motivo(self, r):
        if self.mision or self.trabajo:
            return tr("Primero acaba lo que tienes entre manos.")
        if self.lug(r.get("escondite", "")) is None:
            return tr("No hay ni rastro de él.")
        return ""

    def rb_enemigos_mision(self, r, rng=random):
        q = r.get("quien") or {}
        modo = self.cfg["robo_vehiculos_recuperar"]
        mas = 1 if modo == "duro" else 0
        if q.get("tipo") == "ladron":
            sitio = [{"n": 1, "tipo": tr("Ladrón de coches, {quien}").format(quien=q.get("nombre", "")), "arma": q.get("arma") or "navaja", "salud": AJ.entero("ladron_salud")}]
            if mas:
                sitio.append({"n": 1, "tipo": tr("Compinche del ladrón"), "arma": "navaja", "salud": AJ.entero("ladron_salud")})
            return sitio
        banda = q.get("banda") or ""
        tipos, _ref = G.tipos_de_banda(banda) if banda else ([], None)
        base, duro = (tipos[0], tipos[-1]) if tipos else ("pandillero", "pandillero_duro")
        n = AJ.entero("represalia_n") if q.get("tipo") == "represalia" else AJ.entero("banda_n")
        n += mas
        nombre = tr("Uno de {banda}").format(banda=banda) if banda else tr("Matón")
        return [{"n": max(1, n - 1), "clase": base, "tipo": nombre, "arma": q.get("arma") or "pistola", "salud": AJ.entero("banda_salud")},
                {"n": 1, "clase": duro, "tipo": nombre, "arma": rng.choice(["escopeta", "subfusil", "pistola"]), "salud": AJ.entero("banda_salud") + 20}]

    def rb_buscar(self, rid, rng=random):
        """La misión de recuperación: con localizador, derecho al escondite; sin él, antes una pista."""
        r = self.rb_robo(rid)
        if r is None:
            return False
        motivo = self.rb_buscar_motivo(r)
        if motivo:
            self.app.son("error")
            self.decir(motivo, True)
            return False
        r["sabido"] = True
        esc = self.lug(r["escondite"])
        coche = self._rb_nombre(r)
        q = r.get("quien") or {}
        pasos = []
        pista = self.lug(r.get("pista") or "")
        if not r.get("localizador") and pista is not None:
            pasos.append({"tipo": "ir", "lugar": pista.id, "texto": AJ.frase("frases_sin_localizador", lugar=pista.nombre, barrio=r.get("barrio_nombre") or esc.nombre)})
            texto = AJ.frase("frases_pista", coche=coche, lugar=esc.nombre)
        else:
            texto = AJ.frase("frases_con_localizador", coche=coche, lugar=esc.nombre)
        modo = self.cfg["robo_vehiculos_recuperar"]
        if "pacifico" not in r:                                  # se decide una vez: si vuelves a intentarlo, sigue igual
            r["pacifico"] = q.get("tipo") == "ladron" and rng.random() * 100 < AJ("pacifico_pct")
        pacifico = modo == "pacifico" or (modo == "mixto" and r["pacifico"])
        if pacifico:
            pasos.append({"tipo": "ir", "lugar": esc.id, "texto": texto + " " + AJ.frase("frases_abandonado")})
        else:
            if q.get("tipo") == "ladron":
                arma = self._rb_arma_txt(q.get("arma"))
                amenaza = AJ.frase("frases_ladron_espera", quien=q.get("nombre", ""), arma=arma)
            elif q.get("tipo") == "represalia":
                amenaza = AJ.frase("frases_represalia_espera", quien=q.get("nombre", ""))
            else:
                amenaza = AJ.frase("frases_banda_espera", quien=q.get("nombre", ""))
            pasos.append({"tipo": "eliminar", "lugar": esc.id, "texto": texto + " " + amenaza, "enemigos": self.rb_enemigos_mision(r, rng)})

        def hecho():
            self.rb_recuperado(rid, "tu")
        self._empezar_repetible({"id": "recuperar_vehiculo", "titulo": tr("Recuperar {coche}").format(coche=coche), "lugar": esc.id, "contador": "recuperaciones_vehiculo",
                                 "banda": q.get("banda") or None, "pasos": pasos, "recompensa": {}, "al_completar": hecho})
        return True

    def _rb_arma_txt(self, arma):
        serie = {"navaja": tr("una navaja"), "pistola": tr("una pistola"), "escopeta": tr("una escopeta")}
        if arma in serie:
            return serie[arma]
        x = next((w for w in (self.datos.get("armas") or []) if isinstance(w, dict) and w.get("id") == arma), None)
        return str(x["nombre"]).lower() if x and x.get("nombre") else tr("un arma")

    # ------------------------------------------------------------------ cómo acaba
    def _rb_quitar(self, r):
        d = self.rb()
        if r in d["lista"]:
            d["lista"].remove(r)

    def _rb_danar(self, ficha, rng=random):
        from . import misvehiculos
        smax = misvehiculos._salud_max(self, ficha.get("modelo"), ficha.get("mejoras"))
        dano = rng.uniform(*sorted((AJ("dano_min"), AJ("dano_max")))) / 100.0
        ficha["salud"] = max(smax * 0.1, min(float(ficha.get("salud", smax)), smax) - smax * dano)
        pct = int(100 * ficha["salud"] / smax) if smax else 100
        return tr("Le han dado mal trato: está al {pct} por ciento.").format(pct=pct) if pct < 90 else tr("Está casi como lo dejaste.")

    def rb_recuperado(self, rid, como="tu", rng=random):
        """Vuelve a ser tuyo: lo has recuperado tú (a la puerta del escondite) o la policía (a un garaje tuyo o a la puerta
        de la comisaría)."""
        r = self.rb_robo(rid)
        if r is None:
            return False
        self._rb_quitar(r)
        ficha = {k: v for k, v in dict(r["ficha"]).items() if k not in ("x", "y", "mapa", "donde", "ultimo", "ardiendo")}
        estado = self._rb_danar(ficha, rng)
        coche = self._rb_nombre(r)
        st = self.j.stats
        st["vehiculos_recuperados"] = st.get("vehiculos_recuperados", 0) + 1
        q = r.get("quien") or {}
        if como == "tu":
            esc = self.lug(r.get("escondite", ""))
            if q.get("banda") and AJ("rep_banda"):
                self.cambiar_rep_banda(q["banda"], -AJ("rep_banda"), hablar=False)
            if esc is not None and esc.mapa == self.mundo.id:
                x, y, dd = self.mundo.plaza_junto_a(esc)
                v = self._veh_de_dict(dict(ficha, rumbo=dd * 90.0), x, y)
                self.hacer_mio(v, callar=True)
                self.son("puerta_coche")
                self.fijar_gps(x, y, v.nombre, auto=True, radio=4, callar=True)
                self.decir(AJ.frase("frases_recuperado", coche=coche, lugar=esc.nombre, estado=estado))
                registro.info("robo_vehiculos", "Recuperado por ti", modelo=ficha.get("modelo"))
                return True
        casa = self.garaje_con_sitio()
        if casa is not None:
            self.j.garajes.setdefault(casa.id, []).append(ficha)
            donde = tr("en el garaje de {lugar}").format(lugar=self.nombre_lugar(casa))
        else:
            com = self._rb_comisaria(r)
            if com is not None and com.mapa == self.mundo.id:
                x, y, dd = self.mundo.plaza_junto_a(com)
                v = self._veh_de_dict(dict(ficha, rumbo=dd * 90.0), x, y)
                self.hacer_mio(v, callar=True)
            elif com is not None:
                x, y, dd = self.mapas[com.mapa].plaza_junto_a(com)
                self.mio_sec += 1
                self.mis_lejos.append(dict(ficha, mapa=com.mapa, x=x, y=y, rumbo=dd * 90.0, n=self.mio_sec, donde=com.nombre))
            donde = tr("a la puerta de {lugar}").format(lugar=self.nombre_lugar(com)) if com is not None else tr("donde lo encontraron")
        self.son("movil", cat="interfaz", vol=0.7)
        self.decir(AJ.frase("frases_policia_ok", coche=coche, donde=donde, estado=estado))
        registro.info("robo_vehiculos", "Recuperado por la policía", modelo=ficha.get("modelo"))
        return True

    def _rb_comisaria(self, r):
        ls = [l for l in self.lugares.values() if l.tipo == "comisaria" and "xy" not in l.d]
        if not ls:
            return None
        mismo = [l for l in ls if l.mapa == r.get("mapa")] or ls
        return min(mismo, key=lambda l: math.hypot(l.x - float(r.get("x", 0)), l.y - float(r.get("y", 0))))

    def rb_perdido(self, rid, frase):
        """Se pierde: con seguro, te pagan una parte de lo que vale."""
        r = self.rb_robo(rid)
        if r is None:
            return
        self._rb_quitar(r)
        coche = self._rb_nombre(r)
        partes = [frase]
        mo = self.modelos.get((r.get("ficha") or {}).get("modelo")) or {}
        if r.get("asegurado") and int(getattr(self.j, "seguro_desde", 0) or 0) > 0 and AJ("seguro_robo_pct") > 0:
            euros = int(int(mo.get("precio", 0) or 0) * AJ("seguro_robo_pct") / 100.0)
            if euros > 0:
                self.j.banco += euros
                partes.append(AJ.frase("frases_seguro_paga", coche=coche, euros=euros))
        self.son("movil", cat="interfaz", vol=0.6)
        self.decir(" ".join(partes))
        registro.info("robo_vehiculos", "Vehículo perdido", modelo=mo.get("id"))

    # ------------------------------------------------------------------ cada medianoche
    def dia_robos(self):
        if getattr(self, "en_servidor", False):
            return
        d = self.rb()
        if activo(self):
            self._rb_cuotas(d)
        for r in list(d["lista"]):
            if not r.get("sabido") and self.dia > int(r.get("dia", 0)):
                self._rb_saber(r, AJ.frase("frases_al_dia", coche=self._rb_nombre(r), donde=r.get("barrio_nombre") or r.get("donde") or ""))
            den = r.get("denuncia")
            ms = self.mision or {}
            en_mision = (ms.get("def") or {}).get("id") == "recuperar_vehiculo"
            if den and self.dia >= int(den.get("dia", 0)):
                if random.random() * 100 < self.rb_prob_policia(r):
                    self.rb_recuperado(r["id"], "policia")
                else:
                    self.rb_perdido(r["id"], AJ.frase("frases_policia_no", coche=self._rb_nombre(r)))
            elif not den and not en_mision and self.dia > int(r.get("plazo", 0)):
                self.rb_perdido(r["id"], AJ.frase("frases_perdido", coche=self._rb_nombre(r)))

    def _rb_cuotas(self, d):
        """La cuota de los aparcamientos vigilados, por cada vehículo tuyo que duerme en uno."""
        total = 0
        for v in self.mis_vivos():
            if v is self.j.veh:
                continue
            l = self.rb_vigilado(self.mundo, v.x, v.y)
            total += VIGILADOS.get(l.tipo, 0) if l is not None else 0
        for f in self.mis_lejos:
            m = self.mapas.get(f.get("mapa"))
            if m is None:
                continue
            try:
                l = self.rb_vigilado(m, float(f.get("x", 0)), float(f.get("y", 0)))
            except (TypeError, ValueError):
                l = None
            total += VIGILADOS.get(l.tipo, 0) if l is not None else 0
        if total <= 0:
            return
        if self._seguro_cobrar(total):
            self.j.stats["vigilado_pagado"] = self.j.stats.get("vigilado_pagado", 0) + total
        else:
            d["impago"] = self.dia
            self.son("error", cat="interfaz", vol=0.5)
            self.decir(AJ.frase("frases_impago", euros=total))

    # ------------------------------------------------------------------ textos
    def rb_estado_txt(self, r):
        coche = self._rb_nombre(r)
        mapa = self.mapas.get(r.get("mapa"))
        partes = [tr("{coche}: robado el día {dia}, en {donde}").format(coche=coche, dia=r.get("dia"), donde=r.get("donde") or r.get("barrio_nombre") or (mapa.nombre if mapa else ""))]
        q = r.get("quien") or {}
        if q.get("tipo") == "represalia":
            partes.append(tr("ha sido una represalia de {quien}").format(quien=q.get("nombre", "")))
        elif q.get("tipo") == "banda":
            partes.append(tr("se lo ha llevado gente de {quien}").format(quien=q.get("nombre", "")))
        else:
            partes.append(tr("se lo ha llevado {quien}, que roba coches").format(quien=q.get("nombre", "")))
        esc = self.lug(r.get("escondite", ""))
        if r.get("localizador") and esc is not None:
            partes.append(tr("tu localizador lo sitúa en {lugar}").format(lugar=self.nombre_lugar(esc)))
        else:
            partes.append(tr("sin localizador, no sabes dónde está"))
        if r.get("denuncia"):
            partes.append(tr("lo has denunciado: la policía te dirá algo el día {dia}").format(dia=r["denuncia"]["dia"]))
        else:
            partes.append(tr("si no lo recuperas antes del día {dia}, lo despiezarán").format(dia=int(r.get("plazo", self.dia)) + 1))
        if r.get("asegurado"):
            partes.append(tr("estaba asegurado"))
        return ". ".join(x[:1].upper() + x[1:] for x in partes) + "."


# ====================================================================== los menús
def menu_robo(p, rid, padre=None):
    """Lo que puedes hacer con un vehículo robado: denunciarlo, buscarlo o, con localizador, marcarlo en el GPS."""
    from .menus import Menu, Opcion
    app = p.app

    def refrescar():
        menu = padre() if callable(padre) else padre                # Mis vehículos lo pasa sin hacer: aún no existe al montar sus líneas
        if menu is not None and menu in app.pila:
            menu.refrescar(False)

    def denunciar():
        texto = p.rb_denunciar(rid)
        if texto:
            app.decir(texto, True)
        if mm in app.pila:
            mm.refrescar(False)
        refrescar()

    def buscar():
        p.rb_buscar(rid)

    def gps():
        r = p.rb_robo(rid)
        esc = p.lug((r or {}).get("escondite", ""))
        if esc is not None:
            from .misvehiculos import _volver_al_juego
            _volver_al_juego(p)
            p.gps_a_lugar(esc)

    def ops():
        r = p.rb_robo(rid)
        if r is None:
            return [Opcion(tr("Ya no hay nada que hacer con este robo"), ayuda=tr("Lo has recuperado o se ha perdido."))]
        lista = [Opcion(lambda: p.rb_estado_txt(p.rb_robo(rid) or r), ayuda=tr("Cuándo y dónde te lo robaron, quién, si sabes dónde está y cuánto tiempo queda."))]
        if not r.get("denuncia"):
            lista.append(Opcion(tr("Denunciar el robo a la policía"), denunciar, callado=True,
                                ayuda=tr("La policía lo busca unos días: más o menos {n} de cada 100 veces lo encuentra, y entonces te lo deja en un garaje tuyo o a la puerta de la comisaría. "
                                         "Si no lo encuentra y estaba asegurado, el seguro te paga una parte de lo que vale. Con la policía buscándote, no puedes denunciar.").format(n=int(p.rb_prob_policia(r)))))
        lista.append(Opcion(tr("Buscarlo por tu cuenta"), buscar, callado=True,
                            ayuda=tr("Una misión: con localizador vas derecho al escondite; sin él, primero preguntas por el barrio. Allí puede esperarte quien se lo llevó, armado, o su banda; "
                                     "otras veces lo han dejado tirado. Si lo recuperas, lo tienes a la puerta del escondite. Aunque lo hayas denunciado, puedes ir a por él.")))
        if r.get("localizador"):
            lista.append(Opcion(tr("Marcar en el GPS dónde está"), gps, callado=True, ayuda=tr("El localizador lo sitúa: el GPS te lleva allí, sin empezar la misión.")))
        return lista
    mm = Menu(app, lambda: tr("Robo de {coche}").format(coche=p._rb_nombre(p.rb_robo(rid) or {"ficha": {}})), ops)
    app.abrir(mm)
    return mm


def opciones_lista(p, padre=None):
    """Una línea por cada vehículo robado (para Mis vehículos, la comisaría y arriba del móvil). Abrirla los da por sabidos."""
    from .menus import Opcion
    if getattr(p, "en_servidor", False):
        return []
    ops = []
    for r in p.rb()["lista"]:
        if not r.get("sabido"):
            p._rb_saber(r, AJ.frase("frases_descubres", coche=p._rb_nombre(r)))
        ops.append(Opcion(lambda r=r: tr("Robado: {coche}").format(coche=p._rb_nombre(r)) + ("" if r.get("denuncia") else tr(", sin denunciar")),
                          (lambda r=r: menu_robo(p, r["id"], padre)),
                          ayuda=tr("Te lo han robado. Intro para denunciarlo, buscarlo por tu cuenta o, con localizador, saber dónde está.")))
    return ops


def opciones_movil(p, Opcion_, refrescar=None):
    """Arriba del móvil: los robos que aún no has denunciado ni buscado."""
    if getattr(p, "en_servidor", False):
        return []
    out = []
    for r in p.rb()["lista"]:
        if r.get("sabido") and not r.get("denuncia"):
            out.append(Opcion_(lambda r=r: tr("Te han robado {coche}: denunciar o buscarlo").format(coche=p._rb_nombre(r)), (lambda r=r: menu_robo(p, r["id"])),
                               ayuda=tr("Intro para denunciarlo a la policía, buscarlo por tu cuenta o, con localizador, saber dónde está.")))
    return out
