"""La carretera entre localidades como un viaje (propuesta del foro): tu vehículo va solo, como el autobús o el taxi.

Es el mismo viaje de carretera_viaje.py, con el piloto automático siempre puesto y sin pedales: suenan el motor, el
camino, el tráfico y el campo, se anuncian los tramos, los puertos y las paradas, se dicen los kilómetros y el tiempo que
queda, y pasan el tiempo y el combustible o la batería del trayecto. Intro llega ya, con lo que cueste: el tiempo y el
combustible del resto del camino, como si se hubiera hecho. Lo que obliga a parar no se salta: una báscula abierta con el
tráiler cargado y un retén con algo escondido paran el viaje antes de llegar, y con la policía buscándote no hay atajo.

Teclas: Intro llega ya; F1 lo explica; el Tabulador te da el volante (sigues conduciendo tú, con el piloto puesto); la N
acelera; la P pide parar en la próxima parada; la F se aparta al arcén para bajarte; Mayúsculas P, las ventanillas; la H,
la bocina; Escape, el menú del viaje; cualquier otra tecla dice cómo vas. Los números y las frases están en
data/datos/carreteras.json (ajuste_carretera, las claves trayecto_* y frases_trayecto_*), con el editor.
"""
import pygame

from . import carretera as C, combustible, menus_contrabando, tiempo_real
from .carretera import AJ
from .i18n import tr

# Las teclas que sigue llevando la pantalla del viaje (carretera_viaje.Viaje.tecla); las demás dicen cómo vas.
TECLAS_VIAJE = (pygame.K_n, pygame.K_p, pygame.K_f, pygame.K_h, pygame.K_ESCAPE)


def ritmo(vj):
    """Cuántas veces más deprisa pasa el camino que conduciendo; con los viajes reales, a escala real, y al pasar un puente,
    un túnel, un paso a nivel o un cruce, igual que conduciendo, para que se oigan."""
    return 1.0 if tiempo_real.viajes_reales(vj.app.cfg, getattr(vj.p, "en_servidor", False)) or vj.entorno.pide_ritmo() else max(1.0, AJ("trayecto_ritmo"))


def velocidad(vj, t):
    """A cuánto lleva el piloto el vehículo por ese tramo: el límite, o lo que dé el vehículo si es menos."""
    return max(5.0, min(float(t["limite"]), vj.vel_max(t)))


def minutos_hasta(vj, hasta=None):
    """Los minutos de juego que faltan hasta el kilómetro `hasta` (el destino si no se dice), a la velocidad del piloto."""
    hasta = vj.total if hasta is None else hasta
    horas = 0.0
    for t in vj.ruta["tramos"]:
        a, b = max(vj.km, t["ini"]), min(hasta, t["fin"])
        if b > a:
            horas += (b - a) / velocidad(vj, t)
    return horas * 60.0


def tiempo_txt(vj):
    return tiempo_real.tiempo_txt(max(1.0, minutos_hasta(vj)))


def frase_empieza(vj):
    return AJ.frase("frases_trayecto_empieza", carretera=vj.ruta["nombre"], destino=vj.mapa.nombre, km=C.km_frase(vj.total), tiempo=tiempo_txt(vj))


def ayuda_txt(vj):
    return tr("Tu vehículo te lleva solo hasta {destino}, como un viaje en autobús o en taxi: se oyen el motor, el camino y el tráfico, y el juego dice "
              "los tramos, las paradas, los kilómetros y el tiempo que queda. Intro llega ya, con el tiempo y el combustible de lo que falta, salvo con la "
              "policía buscándote; una báscula abierta con el tráiler cargado o un retén te paran antes. La N acelera el viaje, la P pide parar en la "
              "próxima parada, la F se aparta al arcén para bajarte a explorar, Mayúsculas P sube y baja las ventanillas y la H es la bocina. "
              "La T dice la hora y el día, la V cómo estás y la R cambia de emisora. "
              "El Tabulador te da el volante para conducir tú. Escape abre el menú del viaje, y cualquier otra tecla dice cómo vas.").format(destino=vj.mapa.nombre)


def estado_txt(vj):
    t = vj.tramo()
    partes = [AJ.frase("frases_trayecto_km", km=int(vj.km), falta=C.km_frase(vj.total - vj.km), destino=vj.mapa.nombre, tiempo=tiempo_txt(vj))]
    partes.append(tr("{tramo}, a {vel} por hora.").format(tramo=C.mayus(t["nombre"]), vel=int(vj.vel)))
    q = vj.proxima_parada()
    if q is not None:
        partes.append(tr("Próxima parada: {parada}, a {km}.").format(parada=q["nombre"], km=C.km_frase(q["km"] - vj.km))
                      + (" " + tr("El piloto parará en ella.") if vj.parar_en == vj.ruta["paradas"].index(q) else ""))
    if vj.rapido:
        partes.append(tr("Viaje acelerado."))
    if vj.ventanillas_ok():
        partes.append(tr("Ventanillas bajadas: entra el aire de fuera.") if vj.abiertas() else tr("Ventanillas subidas."))
    partes.append(vj.entorno.estado_txt())
    partes.append(vj.p.combustible_txt(vj.v).strip())
    if vj.p.sis.carretera.encargo():
        partes.append(vj.p.sis.carretera.encargo_txt())
    return " ".join(x for x in partes if x)


# ====================================================================== las teclas
def tecla(vj, ev):
    """Las teclas del viaje sin conducir. Devuelve True si la ha llevado; las de TECLAS_VIAJE, las lleva la pantalla."""
    k = ev.key
    if k in (pygame.K_RETURN, pygame.K_KP_ENTER):
        llegar_ya(vj)
    elif k == pygame.K_F1:
        vj.decir(ayuda_txt(vj), True)
    elif k == pygame.K_TAB:
        tomar_volante(vj)
    elif k in TECLAS_VIAJE:
        return False
    elif k not in (pygame.K_LSHIFT, pygame.K_RSHIFT, pygame.K_LCTRL, pygame.K_RCTRL, pygame.K_LALT, pygame.K_RALT):
        vj.decir(estado_txt(vj), True)
    return True


def tomar_volante(vj):
    """Conduces tú desde aquí: el piloto sigue puesto hasta que lo quites o pises un pedal."""
    vj.trayecto = False
    vj.auto = True
    vj.app.son("crucero_fijar", vol=0.6)
    vj.decir(AJ.frase("frases_trayecto_volante"), True)


def soltar_volante(vj):
    """Dejas que el vehículo te lleve solo, como un viaje."""
    vj.trayecto = True
    vj.auto = True
    vj.arcen = False
    vj.fm_mano = None
    vj.app.son("crucero_fijar", vol=0.6)
    vj.decir(AJ.frase("frases_trayecto_suelta", tiempo=tiempo_txt(vj)), True)


# ====================================================================== mientras se viaja
def al_avanzar(vj):
    """Cada momento del viaje: los kilómetros y el tiempo cada tanto, el aviso de que ya llegas y las paradas que tocan."""
    cada = AJ("trayecto_aviso_km")
    if cada > 0 and vj.km >= vj.km_aviso + cada and vj.total - vj.km > AJ("trayecto_cerca_km"):
        vj.km_aviso = int(vj.km // cada) * cada
        vj.decir(AJ.frase("frases_trayecto_km", km=int(vj.km), falta=C.km_frase(vj.total - vj.km), destino=vj.mapa.nombre, tiempo=tiempo_txt(vj)))
    if not vj.cerca_dicho and vj.total - vj.km <= AJ("trayecto_cerca_km"):
        vj.cerca_dicho = True
        vj.app.son("notificacion", vol=0.4)
        vj.decir(AJ.frase("frases_trayecto_cerca", destino=vj.mapa.nombre, falta=C.km_frase(vj.total - vj.km)))
    _paradas_obligadas(vj)


def bascula_obligada(vj, q):
    """¿Hay que pasar por esta parada? Una báscula abierta, con el tráiler cargado y las básculas puestas."""
    car = vj.p.sis.carretera
    return q["tipo"] == "bascula" and q["abierta"] and C.es_trailer(vj.v) and bool(car.encargo()) and car.basculas()


def _reserva(vj):
    p, v = vj.p, vj.v
    pct = AJ("trayecto_reserva_pct")
    return pct > 0 and p.gasta(v) and p.litros(v) <= combustible.capacidad(v) * pct / 100.0


def _paradas_obligadas(vj):
    """El piloto para solo en la báscula abierta con el tráiler cargado, y en la gasolinera si queda poco combustible."""
    q = vj.proxima_parada()
    if q is None or vj.parar_en is not None:
        return
    i = vj.ruta["paradas"].index(q)
    if i in vj.obligadas or q["km"] - vj.km > AJ("aviso_lejos"):
        return
    if bascula_obligada(vj, q):
        vj.obligadas.add(i)
        vj.parar_en = i
        vj.decir(AJ.frase("frases_trayecto_bascula", parada=q["nombre"]))
    elif q["tipo"] == "gasolinera" and _reserva(vj):
        vj.obligadas.add(i)
        vj.parar_en = i
        vj.decir(AJ.frase("frases_trayecto_gasolina", parada=q["nombre"]))


def parada_cerca(vj, i, q):
    """El segundo aviso de una parada: sin conducir no hay que ponerse en el carril derecho; la P la pide."""
    if vj.parar_en == i:
        return AJ.frase("frases_trayecto_entra", parada=C.mayus(q["nombre"]))
    return AJ.frase("frases_trayecto_parada", parada=C.mayus(q["nombre"]))


# ====================================================================== llegar ya
def _avanzar(vj, hasta):
    """Hace de golpe el camino hasta el kilómetro `hasta`: pasa su tiempo y gasta su combustible, como si se condujera."""
    carga = vj.carga()
    for t in vj.ruta["tramos"]:
        a, b = max(vj.km, t["ini"]), min(hasta, t["fin"])
        if b <= a:
            continue
        vj.t_mundo += (b - a) / velocidad(vj, t) * 3600.0
        vj._gastar(b - a, carga)
    vj.km = max(vj.km, hasta)
    vj.vel = velocidad(vj, vj.tramo())
    lista = vj.ruta["paradas"]
    while vj.parada_sig < len(lista) and lista[vj.parada_sig]["km"] < vj.km - 1e-6:
        vj.parada_sig += 1


def llegar_ya(vj):
    """Intro: se llega ya, con el tiempo y el combustible del camino que falta. Si antes hay que parar (una báscula abierta
    con el tráiler cargado, un retén), el viaje se adelanta hasta allí y para. Con la policía buscándote, no se puede."""
    p = vj.p
    if vj.hecho or vj.en_parada is not None:
        return False
    if p.j.estrellas:
        vj.app.son("error", vol=0.5)
        vj.decir(AJ.frase("frases_trayecto_buscado"), True)
        return False
    lista = vj.ruta["paradas"]
    reten = vj.km_reten if vj.km_reten is not None and vj.km_reten >= vj.km else None
    for i in range(vj.parada_sig, len(lista)):
        q = lista[i]
        if reten is not None and q["km"] > reten:
            break
        if bascula_obligada(vj, q):
            _avanzar(vj, q["km"])
            vj.parada_sig = i + 1
            vj._entrar(i, antes=AJ.frase("frases_trayecto_hasta", parada=q["nombre"]))
            return True
    if reten is not None:
        _avanzar(vj, reten)
        vj.km_reten = None
        menus_contrabando.reten(p, vj, vj.azar)
        return True
    _avanzar(vj, vj.total)
    vj._llegar()
    return True
