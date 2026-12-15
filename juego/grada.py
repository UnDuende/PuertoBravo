"""La grada del Estadio Municipal: la ropa del Atlético Bravo, la vuvuzela y las broncas, con sus consecuencias.

- Los sonidos de cada lado. Con la opción «estadio_lados», la grada no suena igual cuando falla el Atlético que cuando
  falla el rival: con el Atlético, un «¡uyyy!» de pena; con el rival, alivio y unos pitos. Igual con el gol del rival (el
  estadio que se queda callado y un puñado de visitantes al fondo) y con las tarjetas (al rival, la grada lo jalea). Si el
  pack no trae el sonido nuevo, suena el de antes (sonido()).
- La ropa del equipo. La camiseta, la bufanda y la gorra del Atlético se compran en las tiendas de ropa que dicen los
  datos (vida.json: prendas y complementos con «aficion» y «tiendas»). Con ellas puestas, la grada te hace sitio, quien va
  contigo lo comenta, tu apoyo cuenta algo más para la temporada siguiente y por la calle alguien te lo dice de vez en
  cuando (el subsistema p.sis.grada, con el evento «tiempo»). Opción «estadio_aficion».
- La vuvuzela. Se compra al vendedor de la puerta del estadio y se toca durante el partido (V, o G y el menú de la grada).
  Cada toque molesta un poco a los de al lado; la molestia se pasa sola con el partido y en un gol del Atlético no molesta
  a nadie. Si te pasas, primero se quejan, luego te avisa el de seguridad y al final te la quita. Opción «estadio_vuvuzela»
  (normal, tolerante, estricta o no).
- Las broncas. Lanzar algo al campo o montar un altercado en la grada, con lo que pase: si nadie te ve, la grada lo
  comenta; si te ve seguridad, te echan, y según la opción «estadio_broncas» además te prohíben volver unos días, te multan
  y te queda un antecedente. Quien va contigo lo pasa mal y se nota.

Los números y las frases están en estadio_universidad.json, sección grada_estadio (editor: «La grada del estadio»). Lo que se
guarda del protagonista, en j.grada (estado_grada.py). Las pantallas, en menus_grada.py. En un servidor en línea no hay multa,
porque el dinero lo arbitra él; lo demás vale igual.
"""
import random

from .i18n import tr
from .formato import euros
from .ajustes import Ajustes, quien_es
from .subsistemas import Subsistema, registrar
from . import estadio

AJ = Ajustes("grada_estadio", {
    # la ropa del equipo
    "aficion_apoyo": 0.25, "aficion_animo": 2, "calle_cada_min": 120, "calle_pct": 30,
    # la vuvuzela
    "vuvuzela_precio": 8, "vuvuzela_molestia": 1, "vuvuzela_baja": 0.5, "vuvuzela_queja": 3, "vuvuzela_aviso": 5, "vuvuzela_quitar": 7,
    "vuvuzela_tolerante": 2.0, "vuvuzela_estricta": 0.5, "vuvuzela_animo": 1, "vuvuzela_afinidad": 2,
    # las broncas
    "lanzar_pillado_pct": 35, "grave_pillado_pct": 25, "altercado_pillado_pct": 55, "altercado_pelea_pct": 50, "altercado_salud": 10,
    "veto_dias": 7, "veto_dias_duras": 21, "multa_lanzar": 250, "multa_altercado": 500, "afinidad_bronca": 5, "animo_bronca": 3,
}, {
    "objetos_lanzar": [tr("1=la almohadilla del asiento"), tr("1=un puñado de cáscaras de pipas"), tr("2=la botella de agua"), tr("2=un mechero")],
    "altercados": [tr("1=Discutir a gritos con el de la fila de atrás"), tr("2=Encararte con los aficionados del {rival}"), tr("2=Saltar a la valla e insultar al árbitro")],
    "frases_aficion_grada": [tr("Con los colores del Atlético encima, la peña te hace sitio y te canta como a uno más."),
                             tr("Un señor de la peña te ve con lo del Atlético y te da una palmada: «¡Así se viene al campo!».")],
    "frases_aficion_comp": [tr("{n} te mira de arriba abajo con los colores del equipo y se ríe: «Hoy vienes de gala»."),
                            tr("{n} te coloca bien lo del Atlético antes de sentaros: «Ahora sí, que se note de quién somos».")],
    "frases_aficion_charla": [tr("Al verte con los colores del equipo, te tratan como si fueras de la peña de toda la vida.")],
    "frases_aficion_calle": [tr("Un vecino te ve con lo del Atlético y levanta el puño: «¡Aúpa Atlético!»."),
                             tr("Una señora con el carro de la compra te mira los colores y sonríe: «Este año subimos, ¿eh?»."),
                             tr("Un chaval te señala desde la otra acera: «¡Atlético, Atlético!».")],
    "frases_aficion_calle_partido": [tr("Hoy hay partido y vas con los colores del Atlético: un grupo de aficionados te saluda camino del Municipal.")],
    "frases_vuvuzela_compra": [tr("El vendedor de la puerta te da una vuvuzela con los colores del Atlético: «Que se oiga desde el puerto»."),],
    "frases_vuvuzela": [tr("Soplas la vuvuzela con todas tus fuerzas: un bocinazo largo que se oye en todo el fondo."),
                        tr("Un trompetazo de vuvuzela. Medio fondo se vuelve a mirarte.")],
    "frases_vuvuzela_gol": [tr("Soplas la vuvuzela celebrando el gol y nadie se queja: hoy todo vale.")],
    "frases_vuvuzela_queja": [tr("La señora de al lado se tapa los oídos: «¿Quieres parar ya con el cacharro ese?»."),
                              tr("Desde la fila de atrás: «¡Que no dejas oír ni el silbato!».")],
    "frases_vuvuzela_aviso": [tr("Un chico de seguridad sube por las escaleras y te avisa: «Para con la vuvuzela, que hay quejas. Otra más y te la quito»."),],
    "frases_vuvuzela_quitada": [tr("El de seguridad vuelve y te quita la vuvuzela sin decir nada. La gente de alrededor aplaude.")],
    "frases_vuvuzela_comp": [tr("{n} te sujeta la mano: «Ya está bien, que nos van a echar»."), tr("{n} se tapa los oídos y se aparta un poco de ti.")],
    "frases_lanzar_libre": [tr("Lanzas {objeto} al campo. Cae cerca del banderín de córner; unos pitan, otros aplauden. Nadie te ha visto."),
                            tr("Tiras {objeto} hacia el césped. Un recogepelotas lo aparta y el partido sigue. Parece que nadie se ha fijado en ti.")],
    "frases_altercado_libre": [tr("{que}. Se monta un buen lío de gritos y empujones, hasta que alguien os separa y todo se calma sin más."),],
    "frases_altercado_pelea": [tr("En el lío te llevas un empujón contra el asiento y un golpe en la cara.")],
    "frases_pillado": [tr("Dos de seguridad suben por la grada, te cogen del brazo y te sacan del estadio entre los pitos de la gente."),
                       tr("Seguridad lo ha visto todo por las cámaras: te acompañan a la salida y te dejan en la calle.")],
    "frases_veto": [tr("En la puerta te toman los datos: tienes prohibida la entrada al Municipal durante {dias} días.")],
    "frases_multa": [tr("Los agentes de la puerta te ponen una multa de {euros} por alterar el orden en el estadio.")],
    "frases_vetado": [tr("En la taquilla miran tu nombre en la lista: tienes prohibida la entrada al Municipal hasta el día {dia}.")],
    "frases_bronca_comp": [tr("{n} se muere de vergüenza y no te dirige la palabra en un buen rato."),
                           tr("{n} te mira muy en serio: «¿Pero tú qué haces? Así no se viene al fútbol»."),],
}, cero=("aficion_apoyo", "aficion_animo", "calle_pct", "vuvuzela_precio", "vuvuzela_baja", "vuvuzela_animo", "vuvuzela_afinidad", "lanzar_pillado_pct",
         "grave_pillado_pct", "altercado_pillado_pct", "altercado_pelea_pct", "altercado_salud", "veto_dias", "veto_dias_duras", "multa_lanzar",
         "multa_altercado", "afinidad_bronca", "animo_bronca"))

VUVUZELA = ("normal", "tolerante", "estricta", "no")
BRONCAS = ("normales", "leves", "duras", "no")


def _cfg(p, k, serie):
    try:
        return p.cfg[k]
    except (KeyError, TypeError, AttributeError):
        return serie


def activo(p):
    return estadio.activo(p)


def lados(p):
    """¿Suena distinto la grada con el Atlético y con el rival?"""
    return activo(p) and bool(_cfg(p, "estadio_lados", True))


def sonido(p, nuevo, viejo):
    """El sonido nuevo de cada lado si la opción está puesta y el pack lo trae; si no, el de antes."""
    return nuevo if lados(p) and nuevo in p.app.mez.sonidos else viejo


def aficion(p):
    return activo(p) and bool(_cfg(p, "estadio_aficion", True))


def vuvuzela_grado(p):
    v = _cfg(p, "estadio_vuvuzela", "normal")
    return v if v in VUVUZELA and activo(p) else "no"


def broncas(p):
    v = _cfg(p, "estadio_broncas", "normales")
    return v if v in BRONCAS and activo(p) else "no"


# ====================================================================== la ropa del equipo
def es_de_aficion(d):
    return isinstance(d, dict) and bool(d.get("aficion"))


def en_tienda(d, l):
    """¿Se vende esto en esta tienda? Si los datos no dicen tiendas, en todas."""
    t = d.get("tiendas") if isinstance(d, dict) else None
    return not t or getattr(l, "id", l) in t


def piezas(p):
    """Los nombres de lo del Atlético que llevas puesto: la ropa y los complementos con «aficion» en los datos."""
    j = p.j
    out = []
    ropa = (j.ropa or "").lower()
    pr = next((x for x in p.datos.get("prendas", []) if isinstance(x, dict) and str(x.get("nombre", "")).lower() == ropa), None)
    if es_de_aficion(pr):
        out.append(pr["nombre"])
    puestos = set((j.accesorios or {}).values())
    out += [x["nombre"] for x in p.datos.get("complementos", []) if es_de_aficion(x) and x.get("nombre") in puestos]
    return out


def con_colores(p):
    return aficion(p) and bool(piezas(p))


def al_salir_equipos(p, n_comp=""):
    """Lo que se dice al salir los equipos si llevas los colores del Atlético: la grada y quien va contigo."""
    if not con_colores(p):
        return ""
    t = AJ.frase("frases_aficion_grada")
    if n_comp:
        t += " " + AJ.frase("frases_aficion_comp", n=n_comp)
    return " " + quien_es(t)


def apoyo_extra(p):
    """Lo que cuenta de más tu apoyo en la grada por cada prenda del Atlético que llevas, y el ánimo, una vez al día."""
    if not con_colores(p):
        return 0.0
    if p.est_una_vez("aficion"):
        p.cambiar_animo(AJ.entero("aficion_animo"))
    p.j.stats["partidos_con_colores"] = p.j.stats.get("partidos_con_colores", 0) + 1
    return AJ("aficion_apoyo") * len(piezas(p))


def charla(p):
    return (" " + AJ.frase("frases_aficion_charla")) if con_colores(p) else ""


# ====================================================================== el veto
def estado(p):
    return p.j.grada


def vetado(p):
    """El día hasta el que no puedes entrar al estadio (incluido), o None si puedes."""
    hasta = int(estado(p).vetado_hasta)
    return hasta if hasta >= p.dia else None


def vetado_txt(p):
    hasta = vetado(p)
    return AJ.frase("frases_vetado", dia=hasta) if hasta is not None else ""


# ====================================================================== la vuvuzela
def tiene_vuvuzela(p):
    return vuvuzela_grado(p) != "no" and bool(estado(p).vuvuzela)


def precio_vuvuzela(p):
    return 0 if p.est_gratis() else AJ.entero("vuvuzela_precio")


def comprar_vuvuzela(p):
    """Compra la vuvuzela al vendedor de la puerta. Devuelve si la tienes."""
    if vuvuzela_grado(p) == "no":
        return False
    precio = precio_vuvuzela(p)
    if precio and not p.pagar(precio):
        return False
    estado(p).vuvuzela = True
    p.j.stats["vuvuzelas"] = p.j.stats.get("vuvuzelas", 0) + 1
    p.son("caja", cat="interfaz", vol=0.6)
    p.son("vuvuzela", cat="interfaz", vol=0.5)
    p.decir(quien_es(AJ.frase("frases_vuvuzela_compra")), True)
    return True


def _umbral(p, k):
    f = {"tolerante": AJ("vuvuzela_tolerante"), "estricta": AJ("vuvuzela_estricta")}.get(vuvuzela_grado(p), 1.0)
    return AJ(k) * max(0.05, f)


def tocar(p, grada):
    """Un toque de vuvuzela en la grada. `grada` es la escena del partido (menus_grada.Grada): lleva la molestia de este
    partido, lo que acaba de pasar y quién va contigo. Devuelve lo que se dice."""
    if not tiene_vuvuzela(p):
        return ""
    p.j.stats["toques_vuvuzela"] = p.j.stats.get("toques_vuvuzela", 0) + 1
    if grada.ultimo_momento == ("gol", "p"):
        if p.est_una_vez("vuvuzela_gol"):
            p.cambiar_animo(AJ.entero("vuvuzela_animo"))
        return AJ.frase("frases_vuvuzela_gol")
    antes = grada.molestia
    grada.molestia += AJ("vuvuzela_molestia")
    t = AJ.frase("frases_vuvuzela")
    if grada.molestia >= _umbral(p, "vuvuzela_quitar"):
        estado(p).vuvuzela = False
        p.j.stats["vuvuzelas_quitadas"] = p.j.stats.get("vuvuzelas_quitadas", 0) + 1
        return t + " " + AJ.frase("frases_vuvuzela_quitada")
    if antes < _umbral(p, "vuvuzela_aviso") <= grada.molestia:
        return t + " " + AJ.frase("frases_vuvuzela_aviso")
    if antes < _umbral(p, "vuvuzela_queja") <= grada.molestia:
        t += " " + AJ.frase("frases_vuvuzela_queja")
        if grada.n_comp and not grada.comp_molesto:
            grada.comp_molesto = True
            afecto(p, grada.compania, -AJ.entero("vuvuzela_afinidad"))
            t += " " + AJ.frase("frases_vuvuzela_comp", n=grada.n_comp)
    return t


def pasa_momento(grada):
    """La molestia de la vuvuzela se va pasando con el partido."""
    grada.molestia = max(0.0, grada.molestia - AJ("vuvuzela_baja"))


# ====================================================================== las broncas
def _pares(clave, **kw):
    """[(gravedad, texto)] de una lista de los datos con líneas «gravedad=texto»."""
    out = []
    for linea in AJ.lista(clave):
        g, sep, texto = str(linea).partition("=")
        if not sep:
            g, texto = "1", str(linea)
        try:
            g = max(1, min(3, int(g.strip())))
        except ValueError:
            g = 1
        for k, v in kw.items():
            texto = texto.replace("{" + k + "}", str(v))
        if texto.strip():
            out.append((g, texto.strip()))
    return out


def objetos(p):
    return _pares("objetos_lanzar")


def altercados(p, rival):
    return _pares("altercados", rival=rival)


def afecto(p, compania, delta):
    """Lo que gana o pierde con quien va contigo: afinidad con la pareja y con quien te acompaña, amistad con un amigo."""
    for cp in compania or []:
        if cp["tipo"] == "pareja" and cp.get("pid"):
            p.sumar_afinidad(cp["pid"], int(delta))
        elif cp["tipo"] == "acompanante" and p.acompanante:
            p.acompanante["puntos"] = int(p.acompanante.get("puntos", 0)) + int(delta)
        elif cp["tipo"] == "amigo" and cp.get("ficha") is not None:
            cp["ficha"]["amistad"] = max(0, min(100, int(cp["ficha"].get("amistad", 0) or 0) + int(delta)))


def _multa(p, importe):
    """Cobra la multa: lo que llevas y, si no llega, del banco. Devuelve lo que queda a deber."""
    j = p.j
    pagado = min(j.dinero, importe)
    j.dinero -= pagado
    resto = importe - pagado
    if resto and j.banco:
        b = min(j.banco, resto)
        j.banco -= b
        resto -= b
    if resto:
        p.cambiar_ciudadania(-1.0)
    j.stats["multas_estadio"] = j.stats.get("multas_estadio", 0) + 1
    return resto


def castigo(p, gravedad, que, rng=random):
    """Seguridad te ha visto: te echan y, según la opción, el veto, la multa y el antecedente. Devuelve lo que se dice."""
    grado = broncas(p)
    st = estado(p)
    st.expulsiones = int(st.expulsiones) + 1
    p.j.stats["expulsiones_estadio"] = p.j.stats.get("expulsiones_estadio", 0) + 1
    partes = [AJ.frase("frases_pillado", rng=rng)]
    if grado in ("normales", "duras"):
        dias = AJ.entero("veto_dias_duras" if grado == "duras" else "veto_dias")
        if dias > 0:
            st.vetado_hasta = max(int(st.vetado_hasta), int(p.dia) + dias)
            partes.append(AJ.frase("frases_veto", rng=rng, dias=dias))
        if (grado == "duras" or gravedad >= 2) and not p.en_servidor:
            importe = AJ.entero("multa_altercado" if que == "altercado" else "multa_lanzar")
            if importe > 0:
                p.son("multa", cat="interfaz")
                resto = _multa(p, importe)
                partes.append(AJ.frase("frases_multa", rng=rng, euros=euros(importe)))
                if resto:
                    partes.append(tr("No te llega: quedan {v} a deber.").format(v=euros(resto)))
        if grado == "duras":
            p.hon_antecedente(min(2, gravedad), tr("Altercado en el estadio") if que == "altercado" else tr("Lanzar objetos al campo"))
    return quien_es(" ".join(x for x in partes if x))


def bronca(p, grada, gravedad, que, texto, rng=random):
    """Lanzas algo al campo (que «lanzar») o montas un altercado («altercado»). Devuelve (lo que se dice, si te echan)."""
    p.j.stats["objetos_lanzados" if que == "lanzar" else "altercados_estadio"] = p.j.stats.get("objetos_lanzados" if que == "lanzar" else "altercados_estadio", 0) + 1
    partes = []
    if que == "lanzar":
        pct = AJ("lanzar_pillado_pct") + (gravedad - 1) * AJ("grave_pillado_pct")
    else:
        pct = AJ("altercado_pillado_pct") + (gravedad - 1) * AJ("grave_pillado_pct")
        if rng.random() * 100 < AJ("altercado_pelea_pct"):
            p.j.salud = max(1.0, p.j.salud - AJ("altercado_salud"))
            partes.append(AJ.frase("frases_altercado_pelea", rng=rng))
    p.cambiar_animo(-AJ.entero("animo_bronca"))
    if grada.n_comp:
        afecto(p, grada.compania, -AJ.entero("afinidad_bronca"))
        partes.append(AJ.frase("frases_bronca_comp", rng=rng, n=grada.n_comp))
    pillado = rng.random() * 100 < pct
    if pillado:
        partes.append(castigo(p, gravedad, que, rng))
    else:
        partes.insert(0, AJ.frase("frases_lanzar_libre", rng=rng, objeto=texto) if que == "lanzar" else AJ.frase("frases_altercado_libre", rng=rng, que=texto))
    return quien_es(" ".join(x for x in partes if x)), pillado


# ====================================================================== por la calle con los colores
@registrar
class GradaCalle(Subsistema):
    """Por la calle con la ropa del Atlético: de vez en cuando alguien te lo dice."""
    nombre = "grada"

    def conectar(self, eventos):
        eventos.escuchar("tiempo", self._al_tiempo)

    def _al_tiempo(self, minutos=0, dt=0.0, **_):
        p = self.p
        if not aficion(p) or p.j.veh or getattr(p.mundo, "tipo", "") in ("mar", "recinto"):
            return
        if not (p.app.pila and p.app.pila[-1] is p) or not piezas(p):
            return
        st = estado(p)
        ahora = int(p.dia) * 1440 + int(p.reloj)
        if 0 <= ahora - int(st.calle_t) < AJ("calle_cada_min"):
            return
        st.calle_t = ahora
        if random.random() * 100 >= AJ("calle_pct"):
            return
        hoy = p.est_hoy() if estadio.activo(p) else None
        clave = "frases_aficion_calle_partido" if hoy and hoy[1] == 0 and p.reloj < p.est_minuto() else "frases_aficion_calle"
        p.decir(quien_es(AJ.frase(clave)))


def opciones(si_no, lista_p, D):
    """Las opciones de la grada, junto a la del estadio (menus_opciones.py)."""
    dep = D("vida_estadio")
    return [
        si_no("estadio_lados", tr("Estadio: la grada suena distinto con el Atlético y con el rival"),
              tr("Con sí, que es lo de serie, el público del Estadio Municipal no suena igual cuando falla una ocasión el Atlético Bravo que cuando la falla el rival: "
                 "con el Atlético, un «¡uyyy!» de pena; con el rival, alivio y unos pitos. También el gol del rival, con el estadio callado y un puñado de visitantes "
                 "celebrándolo al fondo, y las tarjetas: si es al rival, la grada lo jalea; si es al Atlético, pita al árbitro. Si tu pack de sonidos no trae los "
                 "sonidos nuevos, suenan los de antes. Con no, todo suena como antes."), depende=dep),
        si_no("estadio_aficion", tr("Estadio: la ropa del Atlético Bravo"),
              tr("Con sí, que es lo de serie, en Modas Carmela y en la Boutique Las Torres se venden la camiseta, la bufanda y la gorra del Atlético Bravo, en su "
                 "apartado de la tienda. Puestas, en el estadio la grada te hace sitio y quien va contigo lo comenta, tu apoyo cuenta algo más para que el equipo "
                 "sea más fuerte la temporada siguiente y sube un poco el ánimo; por la calle, alguien te lo dice de vez en cuando, y más el día de partido. Con no, "
                 "no se venden y lo que ya tengas es ropa como otra cualquiera."), depende=dep),
        lista_p("estadio_vuvuzela", tr("Estadio: la vuvuzela"),
                {"normal": tr("normal"), "tolerante": tr("la gente aguanta más"), "estricta": tr("la gente se queja enseguida"), "no": tr("no se vende")},
                tr("En la puerta del Estadio Municipal el vendedor tiene vuvuzelas. Durante un partido en la grada, la V la toca, y la G abre el menú de la grada, "
                   "donde también está. Cada toque molesta un poco a los de al lado, y se les pasa con el partido; en un gol del Atlético no molesta a nadie. Si te "
                   "pasas, primero se quejan, luego te avisa el de seguridad y al final te la quita; si vas con tu pareja o un amigo, también se cansa. Con normal, "
                   "que es lo de serie, como se ha dicho; con la gente aguanta más, hace falta el doble; con se queja enseguida, la mitad; con no, no se vende y la "
                   "que tengas se queda en casa. Cámbialo con las flechas izquierda y derecha."), depende=dep),
        lista_p("estadio_broncas", tr("Estadio: lanzar cosas al campo y las broncas en la grada"),
                {"normales": tr("consecuencias normales"), "leves": tr("solo te echan"), "duras": tr("consecuencias duras"), "no": tr("no se puede")},
                tr("Durante un partido en la grada, la G abre el menú de la grada: puedes lanzar algo al campo o montar un altercado. Si nadie te ve, queda en un "
                   "susto; si te ve seguridad, te echan del estadio. Con consecuencias normales, que es lo de serie, además te prohíben volver una semana y, si lo "
                   "que has hecho es grave, te multan; con solo te echan, nada más; con consecuencias duras, la prohibición es de tres semanas, siempre hay multa y "
                   "te queda un antecedente. En un altercado te puedes llevar un golpe, y quien va contigo lo pasa mal. Con no, no aparece. En un servidor en línea "
                   "no hay multa, porque el dinero lo arbitra el servidor. Cámbialo con las flechas izquierda y derecha."), depende=dep),
    ]
