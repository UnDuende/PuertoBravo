"""Monta un pack de sonidos entero generado con genny (https://github.com/ogomez92/genny): cada sonido del juego
sale de una receta de genny, sin grabaciones ni sonidos del juego.

    python herramientas\\pack_genny.py recetas CARPETA        escribe CARPETA\\genny_lote.json, las recetas de genny
    genny render CARPETA\\genny_lote.json                    (con genny instalado) las convierte en WAV
    .venv\\Scripts\\python.exe herramientas\\pack_genny.py montar CARPETA DESTINO
                                                            pasa los WAV a FLAC en DESTINO, con pack.json y CREDITOS.txt

Las recetas van por familias, con la lógica del juego: lo que orienta son señales cortas y estables; lo bueno sube
y lo malo baja; lo que va en pareja (entrar y salir, sube y baja) es la imagen de su contrario; los objetos suenan a
lo que son; los bucles duran lo que el juego repite. Ningún sonido repite la receta de otro.
"""
import json
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)


# ------------------------------------------------------------------ piezas de las recetas
def sfx(_genny, at=0.0, gain=1.0, fx=None, **params):
    d = {"type": "sfx", "kind": _genny, "at": at, "gain": gain, "params": params}
    if fx:
        d["fx"] = fx
    return d


def drum(kind, at=0.0, gain=1.0, vel=1.0, fx=None, **params):
    d = {"type": "drum", "kind": kind, "at": at, "gain": gain, "vel": vel, "params": params}
    if fx:
        d["fx"] = fx
    return d


def seq(inst, steps, at=0.0, gain=1.0, vel=0.8, fx=None, **params):
    d = {"type": "seq", "inst": inst, "steps": steps, "at": at, "gain": gain, "vel": vel, "params": params}
    if fx:
        d["fx"] = fx
    return d


def nota(inst, notes, dur=0.3, at=0.0, gain=1.0, vel=0.8, fx=None, **params):
    d = {"type": "synth", "inst": inst, "notes": notes, "dur": dur, "at": at, "gain": gain, "vel": vel, "params": params}
    if fx:
        d["fx"] = fx
    return d


def voz(text, at=0.0, gain=1.0, fx=None, **params):
    d = {"type": "speech", "text": text, "at": at, "gain": gain, "params": params}
    if fx:
        d["fx"] = fx
    return d


def rev(mix=0.15, size=0.3):
    return {"type": "reverb", "mix": mix, "size": size}


def lp(cutoff):
    return {"type": "lowpass", "cutoff": cutoff}


def hp(cutoff):
    return {"type": "highpass", "cutoff": cutoff}


def bp(center, q=1.0):
    return {"type": "bandpass", "center": center, "q": q}


def fade(entra=0.0, sale=0.0):
    return {"type": "fade", "in": entra, "out": sale}


def trem(rate=6.0, depth=0.5, shape="sine"):
    return {"type": "tremolo", "rate": rate, "depth": depth, "shape": shape}


def vib(rate=5.0, depth=0.3):
    return {"type": "vibrato", "rate": rate, "depth": depth}


def muf(amount=0.7):
    return {"type": "muffle", "amount": amount}


def vel_(factor):
    return {"type": "speed", "factor": factor}


def eco(time=0.25, feedback=0.4, mix=0.35):
    return {"type": "delay", "time": time, "feedback": feedback, "mix": mix}


TEL = {"type": "telephone"}


def rep(capa, veces, cada):
    """La misma capa repetida: veces copias, una cada «cada» segundos."""
    capa["repeat"] = veces
    capa["every"] = cada
    return capa


def con(capa, **claves):
    """Claves de la capa que no son parámetros del generador (step, legato, strum...)."""
    capa.update(claves)
    return capa


def ritmo(kind, steps, at=0.0, gain=1.0, **extra):
    """Un patrón de batería (con bpm, los pasos son semicorcheas)."""
    d = {"type": "pattern", "kind": kind, "steps": steps, "at": at, "gain": gain}
    d.update(extra)
    return d


LEJOS = [lp(1800), {"type": "reverb", "mix": 0.3, "size": 0.7}]


RECETAS = {}


def r(nombre, capas, fx=None, dur=None, loop=None, mono=True, **extra):
    """Una receta. Con loop, el sonido se repite sin costura: dur es lo que dura la vuelta. En extra van bpm y beats
    de las bases musicales (con loop="fold" la vuelta es exacta en pulsos)."""
    spec = {"out": nombre + ".wav", "layers": capas, "normalize": -1.0}
    spec.update(extra)
    cadena = list(fx or [])
    if mono:
        cadena.append({"type": "mono"})
    spec["fx"] = cadena
    if dur is not None:
        spec["duration"] = dur
    if loop is not None:
        spec["loop"] = loop
    assert nombre not in RECETAS, nombre
    RECETAS[nombre] = spec


# ================================================================== orientación: señales cortas, estables y claras
r("baliza", [nota("marimba", "E6", 0.25, vel=0.7), sfx("blip", freq=2600, dur=0.03, gain=0.25)])
r("baliza_destino", [seq("marimba", "E6:0.09 B6:0.3", vel=0.7), sfx("blip", freq=3000, dur=0.03, gain=0.25)])
r("llegada", [seq("celesta", "C5:0.08 E5:0.08 G5:0.08 C6:0.5", vel=0.7)], fx=[rev(0.2, 0.4)])
r("cruce", [seq("xylophone", "G5:0.06 B5:0.25", vel=0.6)])
r("radar", [sfx("blip", freq=1250, dur=0.05)])
r("tono_pared", [sfx("beep", freq=780, dur=0.13, wave="triangle")])
r("tono_libre", [sfx("beep", freq=1180, dur=0.06, wave="sine")])
r("semaforo_tic", [sfx("click", tone=2800)])
r("semaforo_pio", [sfx("chirp", start=2900, end=1900, dur=0.09, wave="sine")])
r("semaforo_rojo", [seq("marimba", "B4:0.11 F#4:0.35", vel=0.8)])
r("semaforo_verde", [seq("marimba", "A5:0.08 E6:0.28", vel=0.7)])
r("cursor_mapa", [sfx("switch", state="on", seed=3, fx=[hp(800)])])
r("sonar", [sfx("beep", freq=1500, dur=0.045, wave="sine")])
r("bordillo", [sfx("steel_ball", surface="rubber", force=0.8, seed=2), sfx("hit", dur=0.1, tone=90, crunch=0.2, gain=0.5)])
r("loc_mision", [nota("vibraphone", "E5", 0.5, at=0.0, vel=0.6), nota("vibraphone", "B5", 0.5, at=0.75, vel=0.5)], dur=1.5, loop=0.05)
r("loc_objeto", [sfx("magic", dur=1.2, density=6, freq="G6", gain=0.6), sfx("blip", freq=2400, dur=0.03, at=0.0, gain=0.3)], dur=1.2, loop=0.05)
r("loc_casete", [seq("music_box", "C6:0.4 E6:0.4 G6:0.4 E6:0.4", vel=0.6)], dur=1.6, loop=0.05)
r("loc_vehiculo", [sfx("car_engine", rpm=700, cylinders=4, load=0.15, dur=2.1, seed=11, gain=0.6), sfx("blip", freq=2000, dur=0.05, at=0.2), sfx("blip", freq=2000, dur=0.05, at=0.32)], dur=1.8, loop=0.3)
r("loc_lugar", [nota("kalimba", "D5", 0.6, vel=0.6), nota("kalimba", "A5", 0.6, at=1.0, vel=0.5)], dur=2.0, loop=0.05)

# ================================================================== los lugares: cada tipo, su firma (bucles)
r("puerta_entrar", [sfx("door"), drum("triangle", at=0.12, gain=0.5, vel=0.6), drum("finger_cymbals", at=0.2, gain=0.3, vel=0.5)])
r("puerta_salir", [drum("finger_cymbals", gain=0.3, vel=0.5), drum("triangle", at=0.06, gain=0.5, vel=0.6), sfx("door", at=0.35)])
r("lugar_academia", [sfx("phone_ring", dur=1.1, pattern="single", seed=4, gain=0.7)], fx=[rev(0.2, 0.5)], dur=3.5, loop=0.1)
r("lugar_aeropuerto", [seq("vibraphone", "E5:0.45 C5:0.45 A4:0.9", vel=0.6)], fx=[rev(0.35, 0.8)], dur=3.0, loop=0.2)
r("lugar_armeria", [sfx("reload", action="rack", seed=5), sfx("reload", action="rack", seed=9, at=1.4, gain=0.7)], dur=2.6, loop=0.05)
r("lugar_banco", [sfx("beep", freq=1100, dur=0.09, at=0.2), sfx("beep", freq=1100, dur=0.09, at=0.45), sfx("beep", freq=1480, dur=0.15, at=0.7),
                  sfx("receipt_printer", dur=0.5, at=1.1, gain=0.5)], dur=2.4, loop=0.05)
r("lugar_bar", [{"type": "pattern", "kind": "kick", "steps": "x---x---x---x---", "step": 0.125},
                seq("bass", "A1:0.25 A1:0.25 C2:0.25 E2:0.25 A1:0.25 A1:0.25 G1:0.25 E1:0.25", gain=0.7)],
  fx=[{"type": "muffle", "amount": 0.8}], dur=2.0, loop=0.05)
r("lugar_boya", [sfx("waves", dur=4.0, size=0.3, period=3.6, seed=2, gain=0.6), nota("tubular_bell", "D5", 2.0, at=0.4, vel=0.5, gain=0.5)],
  fx=[rev(0.25, 0.7)], dur=3.5, loop=0.3)
r("lugar_casa", [drum("windchimes", gain=0.7), drum("windchimes", at=2.0, gain=0.5, vel=0.7)],
  fx=[rev(0.2, 0.5)], dur=4.0, loop=0.3)
r("lugar_casino", [sfx("slot_machine", dur=1.4, reels=3), seq("board", "C5:0.08 E5:0.08 G5:0.08 C6:0.2", at=1.6, vel=0.5, gain=0.4)], dur=2.4, loop=0.05)
r("lugar_cine", [sfx("projector", dur=2.3)], dur=1.92, loop=0.3)
r("lugar_club", [{"type": "pattern", "kind": "kick909", "steps": "x---x---x---x---", "step": 0.12},
                 {"type": "pattern", "kind": "openhat", "steps": "--x---x---x---x-", "step": 0.12, "gain": 0.25},
                 nota("glass", "E6", 0.3, at=1.2, vel=0.4, gain=0.3)], fx=[{"type": "muffle", "amount": 0.65}], dur=1.96, loop=0.05)
r("lugar_comida", [sfx("sizzle", dur=2.3, heat=0.35, gain=0.6), drum("ride_bell", at=0.5, gain=0.2, vel=0.4), sfx("coins", count=2, surface="metal", seed=8, at=1.2, gain=0.3)], dur=1.94, loop=0.3)
r("lugar_comisaria", [sfx("static", dur=0.25, color="pink", gain=0.5), sfx("beep", freq=1200, dur=0.07, at=0.3), sfx("beep", freq=1500, dur=0.07, at=0.42),
                      sfx("static", dur=0.15, color="pink", at=1.8, gain=0.4)], fx=[{"type": "telephone"}], dur=3.0, loop=0.05)
r("lugar_contacto", [seq("felt_piano", "D4:0.3 F4:0.3 A4:0.6", vel=0.5)], fx=[rev(0.2, 0.4)], dur=1.5, loop=0.05)
r("lugar_embarcadero", [sfx("waves", dur=4.2, size=0.25, period=3.8, seed=5, gain=0.6), sfx("creak", dur=1.0, pitch=0.7, at=1.4, gain=0.5)], dur=3.8, loop=0.3)
r("lugar_empleo", [sfx("keyboard", seed=1, at=0.1), sfx("keyboard", seed=2, at=0.32), sfx("keyboard", seed=3, at=0.5), sfx("keyboard", seed=4, at=0.66),
                   sfx("doorbell", high="G5", low="G5", gap=0.2, at=1.5, gain=0.4)], dur=3.0, loop=0.05)
r("lugar_estacion", [sfx("air_brake", dur=0.9), seq("vibraphone", "C5:0.35 E5:0.35 G5:0.7", at=1.6, vel=0.5, gain=0.6)], fx=[rev(0.25, 0.7)], dur=4.0, loop=0.1)
r("lugar_fuente", [sfx("rain", dur=3.3, intensity=1.0, seed=6, fx=[lp(3500)]), sfx("water_drip", pitch=1.2, seed=2, at=1.0, gain=0.4)], dur=2.94, loop=0.3)
r("lugar_generico", [nota("steel_tongue", "G4", 0.8, vel=0.5), nota("steel_tongue", "D5", 0.8, at=1.0, vel=0.4)], dur=2.0, loop=0.05)
r("lugar_gimnasio", [drum("anvil", gain=0.6), drum("anvil", at=1.2, gain=0.5), sfx("grunt", kind="effort", at=1.05, gain=0.5)], fx=[rev(0.15, 0.5)], dur=3.0, loop=0.05)
r("lugar_helipuerto", [sfx("helicopter", dur=3.3, rate=9.0, gain=0.6), sfx("beep", freq=900, dur=0.12, at=1.5, gain=0.5)], dur=3.0, loop=0.3)
r("lugar_hospital", [sfx("heart_monitor", rate=60, dur=1.0)], dur=1.0, loop=0.02)
r("lugar_iglesia", [nota("tubular_bell", "G4", 3.0, vel=0.6)], fx=[rev(0.3, 0.8)], dur=3.5, loop=0.3)
r("lugar_mina", [sfx("pickaxe", hits=3)], fx=[rev(0.25, 0.6)], dur=3.0, loop=0.05)
r("lugar_ong", [sfx("coins", count=3, surface="metal", seed=4, gain=0.5), drum("ride_bell", at=0.9, gain=0.3, vel=0.4),
                sfx("knife_chop", chops=3, rate=6, at=1.6, gain=0.5)], fx=[rev(0.15, 0.4)], dur=3.0, loop=0.05)
r("lugar_periodico", [sfx("typewriter", at=0.0), sfx("typewriter", at=0.14), sfx("typewriter", at=0.3), sfx("typewriter", at=0.41),
                      sfx("typewriter", at=0.58), sfx("typewriter", at=1.1), sfx("typewriter", at=1.25)], dur=2.0, loop=0.05)
r("lugar_prision", [sfx("cell_door", size=0.8), sfx("siren", low=450, high=700, rate=0.5, dur=1.8, at=1.6, gain=0.25, fx=LEJOS)], dur=4.0, loop=0.1)
r("lugar_protectora", [sfx("bark", size=0.3, barks=2, seed=1), sfx("bark", size=0.8, barks=1, seed=2, at=1.6, gain=0.7)], fx=[rev(0.15, 0.5)], dur=4.0, loop=0.05)
r("lugar_proveedor", [sfx("air_brake", dur=0.35, seed=3, gain=0.5), sfx("air_brake", dur=0.35, seed=4, at=0.5, gain=0.5),
                      sfx("roller_shutter", dur=1.2, direction="up", at=1.2, gain=0.7)], dur=3.5, loop=0.05)
r("lugar_rio", [sfx("stream", dur=4.1, flow=0.4, seed=8)], dur=3.8, loop=0.3)
r("lugar_salida", [sfx("tire_roll", dur=3.3, speed=0.9),
                   sfx("whoosh", dur=0.9, low=150, high=1500, at=0.6, gain=0.6), sfx("whoosh", dur=0.8, low=120, high=1200, direction="down", at=2.0, gain=0.5)],
  dur=3.0, loop=0.3)
r("lugar_taller", [sfx("impact_wrench", dur=0.7, bursts=2)], dur=3.0, loop=0.05)
r("lugar_taxi", [sfx("car_horn", dur=0.15, honks=2, freq=470)], fx=[rev(0.15, 0.5)], dur=2.5, loop=0.05)
r("lugar_tienda", [drum("sleigh", gain=0.6, vel=0.7), nota("glockenspiel", "G6", 0.5, at=0.08, vel=0.4, gain=0.4)], fx=[rev(0.15, 0.4)], dur=3.2, loop=0.05)
r("lugar_tranvia", [sfx("bike_bell", rings=1, seed=3, fx=[{"type": "speed", "factor": 0.6}]), sfx("bike_bell", rings=1, seed=4, at=0.45, fx=[{"type": "speed", "factor": 0.6}])],
  fx=[rev(0.2, 0.5)], dur=2.4, loop=0.05)
r("lugar_tren", [sfx("train", dur=2.7, speed=0.15, seed=1, gain=0.7), sfx("air_brake", dur=0.7, seed=9, at=1.4, gain=0.5)], dur=2.4, loop=0.3)

# ================================================================== a pie
for k in (0, 1):
    r(f"paso_acera{k}", [sfx("footfall", surface="concrete", steps=1, weight=0.45, seed=10 + k)])
    r(f"paso_calzada{k}", [sfx("footfall", surface="concrete", steps=1, weight=0.6, seed=20 + k, fx=[lp(2500)]), sfx("noise", dur=0.06, color="brown", gain=0.2)])
    r(f"paso_hierba{k}", [sfx("footfall", surface="grass", steps=1, weight=0.5, seed=30 + k)])
    r(f"paso_arena{k}", [sfx("footfall", surface="sand", steps=1, weight=0.5, seed=40 + k)])
    r(f"paso_muelle{k}", [sfx("footfall", surface="wood", steps=1, weight=0.55, seed=50 + k)])
    r(f"paso_plaza{k}", [sfx("footfall", surface="concrete", steps=1, weight=0.35, seed=60 + k, fx=[hp(300)]), drum("clave", gain=0.15, vel=0.4)])
    r(f"paso_via{k}", [sfx("footfall", surface="gravel", steps=1, weight=0.5, seed=70 + k), sfx("steel_ball", surface="metal", force=0.8, seed=71 + k, gain=1.0)])
r("choque_pared", [sfx("punch", dur=0.15), sfx("knock", count=1, surface="wood", force=0.9, seed=3, gain=0.5)])
r("agacharse", [sfx("cloth", dur=0.25, weight=0.7, seed=1), sfx("footfall", surface="concrete", weight=0.2, seed=5, at=0.12, gain=0.3)])
r("levantarse", [sfx("footfall", surface="concrete", weight=0.2, seed=6, gain=0.3), sfx("cloth", dur=0.25, weight=0.5, seed=2, at=0.05)])
r("salpicadura", [sfx("splash", size=0.6, seed=1)])
r("brazada", [sfx("splash", size=0.15, seed=4), sfx("whoosh", dur=0.3, low=200, high=1200, gain=0.2)])
r("bajo_agua", [sfx("noise", dur=3.5, color="brown", gain=0.6), sfx("bubble", freq=300, at=0.4), sfx("bubble", freq=420, at=1.3), sfx("bubble", freq=260, at=2.2)],
  fx=[{"type": "underwater", "amount": 0.8}], dur=3.0, loop=0.3)

# ================================================================== conducir: motores (bucles) y lo que pasa al volante
r("motor_coche", [sfx("car_engine", rpm=1000, cylinders=4, load=0.35, dur=1.4, seed=7)], dur=1.0, loop=0.3)
r("motor_deportivo", [sfx("car_engine", rpm=1200, cylinders=8, load=0.5, rough=0.35, pipe=0.006, bright=0.2, dur=1.4, seed=3)], dur=1.0, loop=0.3)
r("motor_moto", [sfx("car_engine", rpm=1300, cylinders=1, load=0.6, rough=0.5, pipe=0.003, bright=0.25, dur=1.4, seed=5)], dur=1.0, loop=0.3)
r("motor_camion", [sfx("car_engine", rpm=470, cylinders=6, load=0.8, rough=0.6, pipe=0.011, dur=1.4, seed=9, fx=[lp(900)]), sfx("tone", freq=1300, dur=1.4, wave="sine", gain=0.03)], dur=1.0, loop=0.3)
r("motor_furgoneta", [sfx("car_engine", rpm=800, cylinders=5, load=0.4, rough=0.3, pipe=0.006, dur=1.4, seed=13, fx=[lp(1500)]), sfx("ball_roll", speed=0.3, dur=1.4, seed=6, gain=0.35)], dur=1.0, loop=0.3)
r("motor_tractor", [sfx("car_engine", rpm=450, cylinders=2, load=0.6, rough=0.6, pipe=0.008, dur=1.4, seed=17)], dur=1.0, loop=0.3)
r("motor_bici", [sfx("bike_chain", dur=1.4, speed=0.5)], dur=1.0, loop=0.3)
r("rodadura", [sfx("tire_roll", dur=1.8, speed=0.5)], dur=1.44, loop=0.3)
r("arranque", [sfx("car_engine", rpm=260, cylinders=4, load=0.3, rough=0.9, dur=0.45, seed=7), sfx("car_engine", rpm=2400, cylinders=4, load=0.6, dur=0.45, seed=7, at=0.45)])
r("puerta_coche", [sfx("door", gain=0.9), sfx("solenoid", size=0.3, metal=0.4, thump=0.6, seed=4, gain=0.4)])
r("claxon", [sfx("car_horn", dur=0.4, honks=1, freq=420)])
r("claxon_camion", [sfx("car_horn", dur=0.65, honks=1, freq=230)], fx=[rev(0.1, 0.4)])
r("claxon_bici", [sfx("bike_bell", rings=2)])
r("claxon_helados", [seq("music_box", "G5:0.18 C6:0.18 E6:0.18 G6:0.18 E6:0.18 C6:0.18 G5:0.35", vel=0.6)], fx=[rev(0.15, 0.4)])
r("frenazo", [sfx("tire_squeal", dur=0.9)])
r("choque", [sfx("hit", dur=0.4, tone=90, crunch=0.9), sfx("glass_break", size=0.3, seed=3, at=0.04, gain=0.4), drum("crash", at=0.0, gain=0.3, vel=0.6)])
r("choque_leve", [sfx("hit", dur=0.25, tone=140, crunch=0.3), sfx("steel_ball", surface="plastic", force=0.6, seed=6, gain=0.5)])
r("intermitente", [sfx("click", tone=1800), sfx("click", tone=1500, at=0.4)], dur=0.8, loop=0.01)
r("radio_cambio", [sfx("static", dur=0.25, color="white", fx=[bp(2000, 0.7)]), sfx("switch", state="on", seed=9, gain=0.5)])

# ================================================================== el taller y los imprevistos
r("pinchazo", [sfx("hit", dur=0.2, tone=120, crunch=0.6), sfx("air_brake", dur=1.1, seed=7, at=0.05, gain=0.8)])
r("reserva", [seq("marimba", "D5:0.12 A4:0.35", vel=0.7), sfx("click", tone=1200, gain=0.3)])
r("motor_seco", [sfx("car_engine", rpm=280, cylinders=4, load=0.2, rough=1.0, dur=0.9, seed=21)], dur=0.69, loop=0.1)
r("repostar", [sfx("pour", dur=1.6, kind="fuel")])
r("reparar", [drum("anvil", gain=0.5), sfx("reload", action="rack", seed=12, at=0.25, gain=0.5), sfx("impact_wrench", dur=0.25, bursts=1, at=0.45, gain=0.6)])
r("pintura", [sfx("spray", dur=1.2, shake=0.4)])
r("alarma", [sfx("alarm", freq=760, freq2=1020, rate=4.0, dur=1.1, wave="square")], dur=1.0, loop=0.02)
r("ganzua", [sfx("keys", dur=0.5, shakes=2, seed=4, gain=0.5), sfx("click", tone=3500, at=0.55), sfx("click", tone=3200, at=0.72), sfx("click", tone=3600, at=0.86)],
  dur=1.0, loop=0.02)
r("cristal", [sfx("glass_break", size=0.6, seed=2)])
r("fuego", [sfx("fire", dur=2.3, crackle=0.7, seed=2)], dur=1.94, loop=0.3)

# ================================================================== transporte
r("motor_lancha", [sfx("car_engine", rpm=1900, cylinders=2, load=0.7, rough=0.35, pipe=0.004, dur=1.4, seed=23), sfx("splash", size=0.2, seed=3, at=0.2, gain=0.5), sfx("splash", size=0.2, seed=4, at=0.8, gain=0.4)],
  dur=1.0, loop=0.3)
r("motor_barco", [sfx("car_engine", rpm=360, cylinders=6, load=0.5, rough=0.3, pipe=0.014, dur=1.4, seed=29, fx=[lp(700)]), sfx("stream", dur=1.4, flow=0.3, seed=5, gain=0.4)], dur=1.0, loop=0.3)
r("sirena_barco", [sfx("foghorn", dur=1.7, freq=110)], fx=[rev(0.3, 0.8)])
r("motor_helicoptero", [sfx("helicopter", dur=1.4, rate=11.0, whine=0.3, seed=1)], dur=1.0, loop=0.3)
r("motor_avioneta", [sfx("car_engine", rpm=2900, cylinders=4, load=0.8, rough=0.1, pipe=0.002, bright=0.3, dur=1.4, seed=31), sfx("wind", dur=1.4, gain=0.3)], dur=1.0, loop=0.3)
r("avion", [sfx("noise", dur=3.4, color="brown", gain=0.8, fx=[lp(500)]), sfx("tone", freq=220, dur=3.4, wave="sine", gain=0.05)], dur=3.0, loop=0.3)
r("avion_despegue", [sfx("airplane", dur=4.0, kind="jet", seed=2)])
r("tren", [sfx("train", dur=2.4, speed=0.6, seed=4)], dur=2.0, loop=0.3)
r("tren_silbato", [nota("flute", "A5 C#6 E6", 1.4, vel=0.8, breath=0.4)], fx=[rev(0.3, 0.7)])
r("tranvia", [sfx("tram", dur=2.4, speed=0.5)], dur=2.0, loop=0.3)
r("tranvia_campana", [sfx("bike_bell", rings=2, seed=7, fx=[{"type": "speed", "factor": 0.55}])], fx=[rev(0.15, 0.4)])
r("tono_altitud", [sfx("beep", freq=660, dur=0.11, wave="triangle")])
r("tono_alineacion", [sfx("click", tone=2200), sfx("click", tone=2200, at=0.06)])
r("turbulencia", [sfx("wind", dur=1.3), drum("vibraslap", at=0.2, gain=0.5)])
r("alarma_cabina", [sfx("beep", freq=1000, dur=0.08, wave="square", at=t) for t in (0.0, 0.15, 0.3, 0.45)])
r("aterrizaje", [sfx("hit", dur=0.25, tone=70, crunch=0.4), sfx("tire_squeal", dur=0.35, pitch=1.2, at=0.05, gain=0.6), sfx("tire_roll", dur=0.9, speed=0.6, at=0.3, gain=0.6)])

# ================================================================== disparos: cada arma, su estampido
r("disparo_pistola", [sfx("gunshot", kind="pistol", seed=1)])
r("disparo_revolver", [sfx("gunshot", kind="pistol", seed=4, fx=[{"type": "speed", "factor": 0.8}]), drum("kick", gain=0.4)])
r("disparo_silenciado", [sfx("noise", dur=0.06, color="pink", gain=0.8, fx=[bp(1200, 0.8)]), sfx("dry_fire", seed=2, at=0.03, gain=0.5)])
r("disparo_rafaga", [sfx("gunshot", kind="rifle", dist=0.2, seed=6, fx=[{"type": "speed", "factor": 1.3}])], dur=0.16)
r("disparo_subfusil", [sfx("gunshot", kind="pistol", dist=0.1, seed=8, fx=[{"type": "speed", "factor": 1.25}])], dur=0.2)
r("disparo_escopeta", [sfx("gunshot", kind="shotgun", seed=10)])
r("disparo_corredera", [sfx("gunshot", kind="shotgun", seed=12), sfx("reload", action="rack", seed=13, at=0.5)])
r("disparo_rifle", [sfx("gunshot", kind="rifle", seed=14, fx=[{"type": "speed", "factor": 0.85}]), sfx("gunshot", kind="rifle", dist=0.9, seed=15, at=0.25, gain=0.35)], fx=[rev(0.25, 0.8)])
r("disparo_palanca", [sfx("gunshot", kind="rifle", seed=16, dist=0.2), sfx("reload", action="rack", seed=17, at=0.5, fx=[{"type": "speed", "factor": 1.3}])])
r("disparo_fusil", [sfx("gunshot", kind="rifle", seed=18, fx=[{"type": "speed", "factor": 1.1}])], dur=0.3)
r("disparo_semiautomatico", [sfx("gunshot", kind="pistol", seed=20, fx=[{"type": "speed", "factor": 0.7}]), drum("taiko", gain=0.5)], fx=[rev(0.15, 0.5)], dur=0.42)
r("cohete", [sfx("whoosh", dur=0.9, low=200, high=3000, direction="up"), sfx("fire", dur=0.9, crackle=0.9, seed=4, gain=0.5), sfx("hit", dur=0.15, tone=150, gain=0.5)])
r("lanzagranadas", [drum("taiko", gain=0.7), sfx("pop", freq=180, gain=0.8), sfx("whoosh", dur=0.4, low=600, high=3000, at=0.08, gain=0.4)])
r("lanzar", [sfx("whoosh", dur=0.3, low=400, high=2500), sfx("cloth", dur=0.15, weight=0.4, seed=8, gain=0.4)])

# ================================================================== combate
r("tono_objetivo", [sfx("blip", freq=1700, dur=0.06)])
r("tono_apuntado", [sfx("blip", freq=620, dur=0.035)])
r("amartillar", [sfx("click", tone=2600), sfx("dry_fire", seed=7, at=0.12, gain=0.8)])
r("bala_silbido", [sfx("bullet_whiz", dur=0.18)])
r("bala_impacto", [sfx("ricochet", dur=0.12, seed=3), sfx("steel_ball", surface="metal", force=1.0, seed=8, gain=0.6)], dur=0.14)
r("recarga", [sfx("reload", action="mag", seed=2)])
r("sin_balas", [sfx("dry_fire", seed=1)])
r("recoger_municion", [sfx("reload", action="mag", seed=9, fx=[{"type": "speed", "factor": 1.4}])], dur=0.5)
r("golpe", [sfx("punch", dur=0.1)])
r("golpe_aire", [sfx("whoosh", dur=0.15, low=500, high=2500)])
r("navaja", [sfx("sword", action="swing", seed=3, fx=[{"type": "speed", "factor": 1.4}])], dur=0.14)
r("hacha", [sfx("sword", action="swing", seed=5, fx=[{"type": "speed", "factor": 0.8}]), sfx("wood_crack", size=0.3, seed=4, at=0.18, gain=0.7)])
r("explosion", [sfx("explosion", dur=1.8, boom=1.0), drum("taiko", gain=0.6)])
r("dolor", [sfx("punch", dur=0.15), sfx("breath", kind="out", dur=0.3, at=0.03, gain=0.7), drum("kick", gain=0.4)])
r("latido", [sfx("heartbeat", rate=1.0, dur=1.2)], dur=1.0, loop=0.02)
r("curar", [sfx("magic", dur=0.6, density=8, freq="C6", gain=0.5), seq("harp", "C5:0.1 E5:0.1 G5:0.4", vel=0.6)], fx=[rev(0.2, 0.4)])
r("dolor_npc", [sfx("grunt", voice="male", kind="pain", seed=7)])
r("dolor_mujer", [sfx("grunt", voice="female", kind="pain", seed=3)])
r("muerte_npc", [sfx("grunt", voice="male", kind="death", seed=2), sfx("footfall", surface="concrete", weight=1.0, seed=99, at=0.5, gain=0.6)])
r("hospital_despertar", [sfx("heart_monitor", rate=70, dur=2.6), nota("warm_pad", "C4 E4 G4", 2.4, vel=0.5, gain=0.5)], fx=[rev(0.2, 0.6)])

# ================================================================== la policía
r("estrella_sube", [sfx("chirp", start=500, end=1300, dur=0.35, wave="square", warble=0.0)], fx=[lp(3500)])
r("estrella_baja", [seq("marimba", "A5:0.12 F5:0.12 D5:0.4", vel=0.6)])
r("buscando", [sfx("beep", freq=180, dur=0.1, wave="triangle")])
r("policia_perdida", [seq("trumpet", "C5:0.15 E5:0.15 G5:0.15 C6:0.6", vel=0.6)], fx=[rev(0.2, 0.5)])
r("sirena", [sfx("siren", low=600, high=1300, rate=0.5, dur=2.4)], dur=2.0, loop=0.2)
r("sirena_ambulancia", [sfx("alarm", freq=660, freq2=880, rate=1.25, dur=1.9, wave="triangle")], dur=1.6, loop=0.05)
r("helicoptero_policia", [sfx("helicopter", dur=2.4, rate=12.0, whine=0.5, seed=4)], dur=2.0, loop=0.3)
r("megafono", [sfx("feedback", dur=0.7, freq=1900), sfx("static", dur=0.3, color="pink", at=0.7, gain=0.4)], fx=[{"type": "telephone"}])
r("esposas", [sfx("handcuffs", clicks=7)])
r("celda", [sfx("cell_door", size=0.9)], fx=[rev(0.25, 0.6)])
r("multa", [sfx("police_whistle", blasts=1, dur=0.6)])
r("emisora", [sfx("static", dur=0.12, color="white", fx=[bp(2200, 0.8)]), sfx("beep", freq=1300, dur=0.08, at=0.2), sfx("beep", freq=1650, dur=0.1, at=0.36)])

# ================================================================== la gente
r("paso_npc", [sfx("footfall", surface="concrete", steps=1, weight=0.3, seed=80)])
r("murmullo", [sfx("crowd", mood="murmur", size=0.05, dur=0.6, lang="es", seed=3)], dur=0.4)
r("grito", [sfx("scream", voice="male", fear=0.2, dur=0.7, vowel="e", seed=5)])
r("grito_hombre", [sfx("scream", voice="male", fear=0.8, dur=0.65, vowel="a", seed=9)])
r("grito_mujer", [sfx("scream", voice="female", fear=0.8, dur=0.7, vowel="a", seed=4)])
r("panico", [sfx("stampede", people=6, dur=2.2)])
r("evento", [seq("pizzicato", "D4:0.12 A4:0.12 D5:0.4", vel=0.7), drum("rim", gain=0.3)])
r("ladrido", [sfx("bark", size=0.5, barks=2, seed=4)])
r("perro_olfatea", [sfx("sniff", count=3)])

# ================================================================== en casa
r("comer", [sfx("paper", action="crumple", dur=0.25, seed=2, gain=0.3), sfx("gulp", seed=1, at=0.3)])
r("beber", [sfx("gulp", seed=5), sfx("gulp", seed=6, at=0.15, gain=0.7)])
r("nevera", [sfx("fridge", dur=1.0, door=1.0)])
r("cocina_cortar", [sfx("knife_chop", chops=6, rate=4.5)])
r("cocina_freir", [sfx("sizzle", dur=2.4, heat=0.9, seed=4)])
r("cocina_hervir", [sfx("boil", dur=2.4, rate=0.8)])
r("plato_servido", [sfx("steel_ball", surface="plastic", force=0.4, seed=2), drum("ride_bell", at=0.15, gain=0.25, vel=0.4), sfx("keys", dur=0.3, shakes=1, seed=8, at=0.4, gain=0.4)])
r("timbre", [sfx("doorbell", high="E5", low="C5", gap=0.55)])

# ================================================================== el dinero
r("dinero", [sfx("coins", count=5, surface="hand", seed=1)])
r("caja", [sfx("cash_register", bell=1.0)])
r("cesta", [sfx("steel_ball", surface="metal", force=0.3, seed=11), sfx("keys", dur=0.25, shakes=1, seed=2, gain=0.3)])
r("bolsa", [sfx("paper", action="turn", seed=4, gain=0.6), seq("marimba", "E5:0.08 B5:0.25", at=0.15, vel=0.6)])
r("recoger", [sfx("cloth", dur=0.12, weight=0.3, seed=7), sfx("pop", freq=700, at=0.05, gain=0.5)])

# ================================================================== avisos e interfaz: madera y mecánica, pocas notas
r("menu_mover", [drum("woodblock", vel=0.4)], dur=0.035)
r("menu_ok", [drum("woodblock", vel=0.6), seq("marimba", "C5:0.05 G5:0.18", at=0.02, vel=0.5)])
r("menu_atras", [drum("woodblock", vel=0.5), seq("marimba", "G4:0.05 C4:0.18", at=0.02, vel=0.5)])
r("menu_borde", [drum("log_drum", vel=0.6)], dur=0.1)
r("menu_ajuste", [drum("clave", vel=0.4)], dur=0.035)
r("error", [sfx("error", freq=170, dur=0.2)], fx=[lp(2500)])
r("notificacion", [seq("vibraphone", "A5:0.1 E6:0.4", vel=0.55)], fx=[rev(0.15, 0.3)])
r("movil", [sfx("phone_ring", dur=0.22, pattern="single", seed=6, gain=0.6), sfx("blip", freq=1600, dur=0.04, at=0.05, gain=0.4)])
r("dialogo", [drum("snap", vel=0.4)], dur=0.06)
r("guardado", [sfx("paper", action="turn", seed=9, gain=0.5), sfx("stamp", at=0.3)])
r("logro", [seq("brass", "C5:0.12 E5:0.12 G5:0.12 C6:0.6", vel=0.7), drum("crash", at=0.36, gain=0.25, vel=0.5)], fx=[rev(0.2, 0.5)])
r("nivel", [seq("harp", "C5:0.08 E5:0.08 G5:0.08 B5:0.08 C6:0.4", vel=0.7)], fx=[rev(0.2, 0.4)])
r("reloj", [sfx("clock_tick", rate=1.0, dur=0.05)], dur=0.04)
r("pasan_horas", [sfx("clock_tick", rate=6.0, dur=1.6), sfx("whoosh", dur=1.6, low=200, high=1500, gain=0.3)])
r("gallo", [sfx("rooster")])
r("buho", [sfx("owl", kind="tawny", seed=1)], fx=[rev(0.25, 0.7)])
r("campanadas", [nota("tubular_bell", "E4", 1.0, at=t, vel=0.6) for t in (0.0, 1.0, 2.0, 3.0)], fx=[rev(0.3, 0.8)])

# ================================================================== el trabajo: lo bueno sube, lo malo baja
r("mision_ok", [seq("trumpet", "G4:0.12 C5:0.12 E5:0.12 G5:0.7", vel=0.7), nota("french_horn", "C4 G4", 0.9, at=0.36, vel=0.5, gain=0.5)], fx=[rev(0.25, 0.6)])
r("mision_fallo", [seq("cello", "E3:0.3 C3:0.3 A2:0.9", vel=0.7), drum("taiko", gain=0.4)], fx=[rev(0.25, 0.6)])
r("jornada", [sfx("siren", low=300, high=520, rate=0.4, dur=1.4, gain=0.6), sfx("clock_tick", rate=5.0, dur=1.0, at=1.4, gain=0.6)], fx=[rev(0.2, 0.6)])
r("ascenso", [seq("brass", "D5:0.12 F#5:0.12 A5:0.12 D6:0.6", vel=0.7)], fx=[rev(0.2, 0.5)])
r("despido", [sfx("door", gain=1.0), seq("felt_piano", "A4:0.25 F4:0.25 D4:0.6", at=0.25, vel=0.6)], fx=[rev(0.2, 0.4)])
r("diploma", [sfx("paper", action="turn", seed=12, gain=0.5), nota("strings", "D4 F#4 A4 D5", 1.1, at=0.2, vel=0.6)], fx=[rev(0.25, 0.6)])
r("titulo", [seq("trumpet", "C5:0.1 C5:0.1 G5:0.4", vel=0.7), nota("strings", "C4 E4 G4 C5", 1.0, at=0.5, vel=0.6)], fx=[rev(0.25, 0.6)])
r("inspeccion", [sfx("knock", count=3, surface="wood", force=0.7, seed=4), sfx("paper", action="turn", seed=13, at=0.5, gain=0.6), sfx("stamp", at=0.85)])
r("factura", [sfx("receipt_printer", dur=0.6), nota("tuba", "C2", 0.35, at=0.6, vel=0.6, gain=0.6)])
r("donativo", [sfx("coins", count=7, surface="metal", seed=6)], fx=[rev(0.15, 0.4)])
r("prestigio", [seq("celesta", "G5:0.1 B5:0.1 D6:0.5", vel=0.6)], fx=[rev(0.2, 0.4)])
r("fama", [seq("muted_guitar", "E3:0.1 G3:0.1 B3:0.35", vel=0.8), drum("snap", at=0.2, gain=0.4)])
r("animo_sube", [seq("kalimba", "C5:0.1 G5:0.3", vel=0.6)])
r("animo_baja", [seq("kalimba", "G4:0.12 C4:0.35", vel=0.6)])

# ================================================================== los barrios
r("territorio", [drum("taiko", vel=0.9), seq("french_horn", "C4:0.25 G4:0.25 C5:0.9", at=0.15, vel=0.7)], fx=[rev(0.25, 0.7)])
r("amenaza_barrio", [drum("taiko", at=t, vel=0.7, gain=g) for t, g in ((0.0, 0.6), (0.35, 0.7), (0.6, 0.8), (0.78, 0.9), (0.9, 1.0))]
  + [seq("strings", "C#4:0.3 D4:0.4", at=0.5, vel=0.6, gain=0.6)], fx=[rev(0.2, 0.6)])
r("barrio_defendido", [drum("snare", at=t, vel=0.5, gain=0.5) for t in (0.0, 0.06, 0.12, 0.18, 0.24, 0.3)]
  + [seq("brass", "G4:0.12 B4:0.12 D5:0.6", at=0.36, vel=0.7)], fx=[rev(0.2, 0.5)])
r("barrio_perdido", [drum("gong", vel=0.6, gain=0.7), seq("cello", "D4:0.3 B3:0.3 G3:0.8", at=0.2, vel=0.6)], fx=[rev(0.3, 0.7)])

# ================================================================== jugar en línea: parejas que se reflejan
r("amigo_entra", [seq("glass", "C5:0.12 E5:0.12 G5:0.4", vel=0.6)], fx=[rev(0.15, 0.4)])
r("amigo_sale", [seq("glass", "G5:0.12 E5:0.12 C5:0.4", vel=0.6)], fx=[rev(0.15, 0.4)])
r("chat", [seq("xylophone", "D6:0.06 F6:0.18", vel=0.5)])
r("chat_personaje", [seq("felt_piano", "D4:0.2 A4:0.4", vel=0.6)], fx=[rev(0.15, 0.4)])
r("chat_fuera", [drum("woodblock", vel=0.6), drum("woodblock", at=0.12, vel=0.5)])
r("chat_accion", [sfx("cloth", dur=0.2, weight=0.4, seed=11), nota("kalimba", "A4", 0.25, at=0.18, vel=0.6)])
r("espera_servidor", [nota("warm_pad", "E4", 0.7, vel=0.4), nota("warm_pad", "B3", 0.8, at=0.8, vel=0.35)], fx=[rev(0.2, 0.5)])

# ================================================================== minijuegos
r("pesca_lanzar", [sfx("whoosh", dur=0.6, low=300, high=2500), sfx("bike_chain", dur=0.4, speed=1.0, at=0.05, gain=0.4), sfx("splash", size=0.15, seed=9, at=0.75)])
r("pez_pica", [sfx("splash", size=0.2, seed=12), sfx("bubble", freq=500, at=0.1), sfx("bubble", freq=650, at=0.25)])
r("carrete", [sfx("spinner", spins=14, rate=22, tone=1.4, seed=3)])
r("diana", [sfx("spring", action="release", tension=0.5, seed=4)], dur=0.3)
r("diana_ok", [sfx("steel_ball", surface="wood", force=1.0, seed=5), sfx("coin", freq="E6", gain=0.4)])
r("ruleta", [sfx("ball_roll", speed=0.8, dur=1.8, seed=2), sfx("spinner", spins=12, rate=14, tone=0.8, seed=6, at=1.6)])
r("dados", [sfx("dice", count=2, seed=4)])
r("campana_ring", [nota("bell", "C5", 0.3, at=t, vel=0.7, decay=0.6) for t in (0.0, 0.18, 0.36)], fx=[rev(0.15, 0.5)])
r("simon_0", [nota("steel_drum", "A5", 0.4, vel=0.7)])
r("simon_1", [nota("steel_drum", "F5", 0.4, vel=0.7)])
r("simon_2", [nota("steel_drum", "C5", 0.4, vel=0.7)])
r("simon_3", [nota("steel_drum", "D5", 0.4, vel=0.7)])

# ================================================================== ambientes: camas largas, en bucle y en estéreo
r("amb_ciudad", [sfx("tire_roll", dur=8.0, speed=0.4, gain=0.5, fx=LEJOS), sfx("crowd", mood="murmur", size=0.4, dur=8.0, lang="es", seed=5, gain=0.25, fx=[lp(2500)]),
                 sfx("car_horn", dur=0.25, honks=1, freq=380, at=3.1, gain=0.15, fx=LEJOS)], dur=7.7, loop=0.3, mono=False)
r("amb_residencial", [sfx("birds", dur=8.0, species="chirp", seed=2, gain=0.4), sfx("wind_howl", dur=8.0, gust=0.15, seed=1, gain=0.2),
                      sfx("bark", size=0.3, barks=2, seed=8, at=4.0, gain=0.15, fx=LEJOS)], dur=7.7, loop=0.3, mono=False)
r("amb_industrial", [sfx("forcefield", dur=6.0, seed=2, gain=0.3), sfx("impact_wrench", dur=0.5, bursts=1, at=1.5, gain=0.25, fx=LEJOS),
                     drum("anvil", at=3.5, gain=0.2, fx=LEJOS), sfx("noise", dur=6.0, color="brown", gain=0.4)], dur=5.7, loop=0.3, mono=False)
r("amb_parque", [sfx("birds", dur=10.0, species="song", seed=3, gain=0.6), sfx("birds", dur=10.0, species="chirp", seed=4, gain=0.3),
                 sfx("wind_howl", dur=10.0, gust=0.1, seed=2, gain=0.15)], dur=9.7, loop=0.3, mono=False)
r("amb_playa", [sfx("waves", dur=9.0, size=0.6, period=6.0, seed=1)], dur=8.7, loop=0.3, mono=False)
r("amb_puerto", [sfx("waves", dur=9.0, size=0.15, period=4.0, seed=4, gain=0.6), sfx("creak", dur=1.4, pitch=0.6, at=6.0, gain=0.3), sfx("foghorn", dur=2.0, freq=95, at=4.0, gain=0.3, fx=LEJOS),
                 sfx("seagull", calls=2, seed=3, at=1.5, gain=0.25, fx=LEJOS)], dur=8.7, loop=0.3, mono=False)
r("amb_mar", [sfx("waves", dur=10.0, size=0.9, period=8.0, seed=7, gain=0.8), sfx("wind_howl", dur=10.0, gust=0.5, seed=5, gain=0.4)], dur=9.7, loop=0.3, mono=False)
r("amb_campo", [sfx("birds", dur=10.0, species="trill", seed=6, gain=0.4), drum("agogo", at=2.0, gain=0.15, fx=LEJOS), drum("agogo", at=2.5, gain=0.12, fx=LEJOS),
                sfx("wind_howl", dur=10.0, gust=0.2, seed=8, gain=0.25)], dur=9.7, loop=0.3, mono=False)
r("amb_montana", [sfx("wind_howl", dur=10.0, gust=0.7, seed=9)], dur=9.7, loop=0.3, mono=False)
r("amb_noche", [sfx("crickets", dur=6.1, count=5, seed=2)], dur=5.8, loop=0.3, mono=False)
r("lluvia", [sfx("rain", dur=5.0, intensity=0.6, seed=3)], dur=4.7, loop=0.3, mono=False)
r("trueno", [sfx("thunder", dur=3.5)], mono=False)
r("viento_playa", [sfx("wind_howl", dur=8.7, gust=0.8, seed=11)], mono=False)
r("multitud", [sfx("crowd", mood="murmur", size=0.6, dur=6.0, lang="es", seed=7)], dur=5.7, loop=0.3)
r("gaviota", [sfx("seagull", calls=3, seed=1)], fx=[rev(0.2, 0.6)])
r("pajaro", [sfx("birds", dur=0.9, species="chirp", seed=9)])
r("martillo", [drum("anvil", at=t, gain=0.6) for t in (0.0, 0.4, 0.8)], fx=LEJOS)
r("claxon_lejano", [sfx("car_horn", dur=0.35, honks=1, freq=390, seed=3)], fx=LEJOS)
r("sirena_lejana", [sfx("siren", low=550, high=900, rate=0.6, dur=2.0)], fx=LEJOS)

# ================================================================== la vida social
r("afinidad_sube", [seq("harp", "E5:0.1 G#5:0.1 B5:0.1 E6:0.6", vel=0.6)], fx=[rev(0.2, 0.5)])
r("afinidad_baja", [seq("harp", "E5:0.15 C5:0.15 A4:0.9", vel=0.6)], fx=[rev(0.2, 0.5)])
r("cita", [seq("celesta", "C5:0.12 E5:0.12 A5:0.12 C6:0.8", vel=0.6), nota("warm_pad", "A3 C4 E4", 1.1, vel=0.4, gain=0.4)], fx=[rev(0.25, 0.6)])
r("regalo", [sfx("paper", action="tear", seed=5)])
r("pareja", [sfx("heartbeat", rate=1.6, dur=0.8), seq("harp", "C5:0.1 E5:0.1 G5:0.1 C6:0.6", at=0.7, vel=0.6)], fx=[rev(0.2, 0.5)])
r("noche_juntos", [nota("warm_pad", "F3 A3 C4 E4", 2.9, vel=0.5)], fx=[rev(0.3, 0.8), {"type": "fade", "out": 1.2}])
r("ruptura", [sfx("glass_break", size=0.2, seed=6, gain=0.5), seq("cello", "D4:0.4 C4:0.4 A3:1.5", at=0.3, vel=0.6)], fx=[rev(0.3, 0.7)])

# ================================================================== las sustancias
r("tomar_copa", [sfx("pour", dur=0.6, kind="water", seed=3), nota("glass", "A6", 0.4, at=0.75, vel=0.5, gain=0.5), nota("glass", "C7", 0.4, at=0.8, vel=0.4, gain=0.4)])
r("tomar_hierba", [sfx("lighter"), sfx("breath", kind="in", dur=0.5, at=0.6), sfx("breath", kind="out", dur=0.6, at=1.05)])
r("tomar_pastillas", [sfx("blister", pills=1), sfx("gulp", seed=9, at=0.6)])
r("tomar_polvo", [sfx("card", action="flip", seed=4, gain=0.5), sfx("breath", kind="in", dur=0.4, at=0.45)])
r("tomar_cristal", [sfx("fire", dur=1.5, crackle=1.0, seed=6, fx=[hp(1200)])])
r("bajon", [sfx("powerdown", freq="C5", steps=5, rate=0.12), nota("warm_pad", "C3 Eb3 G3", 1.4, vel=0.4, gain=0.5)], fx=[lp(2500), rev(0.25, 0.6)])
r("abstinencia", [nota("synth", "A2", 1.1, vel=0.6, wave="saw", cutoff=500), sfx("heartbeat", rate=2.0, dur=1.1, gain=0.6)], fx=[{"type": "tremolo", "rate": 9.0, "depth": 0.6}])
r("sobredosis", [sfx("heartbeat", rate=0.7, dur=1.6), sfx("heart_monitor", rate=40, dur=3.2, flatline=1.0, gain=0.8)])
r("trato", [sfx("paper", action="turn", seed=14, gain=0.6), sfx("cloth", dur=0.4, weight=0.6, seed=12, at=0.35)])
r("rechazo", [sfx("error", freq=230, dur=0.16)], fx=[lp(2000)])
r("paisano", [nota("brass", "C3 F#3", 0.9, vel=0.6), drum("taiko", gain=0.5)], fx=[rev(0.2, 0.5)])
r("precio_ganga", [seq("marimba", "C5:0.08 E5:0.08 G5:0.25", vel=0.6)])
r("precio_escasez", [seq("marimba", "G4:0.08 Eb4:0.08 C4:0.25", vel=0.6)])


# ================================================================== orientación: las balizas de cada cosa y los tonos de guía
r("baliza_casa", [seq("epiano", "A5:0.14 F5:0.4", vel=0.6)], fx=[rev(0.12, 0.3)])
r("baliza_companero", [seq("whistle", "D6:0.12 G6:0.3", vel=0.7)])
r("baliza_frente", [sfx("beep", freq=2100, dur=0.18, wave="sine")])
r("baliza_marcador", [nota("guzheng", "A5", 0.3, vel=0.7, vibrato=0.7)])
r("explorado_barrio", [seq("hammered_dulcimer", "G5:0.1 B5:0.1 D6:0.1 G6:0.9", vel=0.6)], fx=[rev(0.2, 0.5)])
r("gps_recalcula", [sfx("beep", freq=f, dur=0.06, wave="triangle", at=t) for f, t in ((900, 0.0), (1100, 0.1), (1300, 0.2))]
  + [nota("glass_pad", "C5 E5 G5", 0.4, at=0.32, vel=0.5, gain=0.6, attack=0.05, release=0.25)])
r("info_tactica", [sfx("switch", state="on", seed=21), sfx("beep", freq=1800, dur=0.05, wave="square", at=0.12, gain=0.5),
                   sfx("beep", freq=2400, dur=0.07, wave="square", at=0.22, gain=0.5)], fx=[lp(4000)])
r("loc_botin_arma", [drum("anvil", tune=300, decay=0.3, fx=[lp(1500)]), sfx("steel_ball", surface="metal", force=0.9, seed=31, at=0.02, gain=0.5)], dur=2.0, loop=0.05)
r("loc_botin_dinero", [sfx("coins", count=3, surface="hand", seed=21, gain=0.8)], dur=1.8, loop=0.05)
r("loc_botin_municion", [sfx("steel_ball", surface="metal", force=0.3, seed=s, at=t, fx=[hp(1500)]) for s, t in ((41, 0.0), (42, 0.09), (43, 0.2))], dur=1.7, loop=0.05)
r("marcador_radar", [drum("frame_drum", stroke="rim", vel=0.8), drum("frame_drum", stroke="rim", at=0.15, vel=0.7)])
r("tono_auriculares", [drum("clave", tune=2500, at=t, vel=0.9) for t in (0.0, 0.18, 0.36)])
r("tono_borde_agua", [sfx("splash", size=0.4, seed=21, gain=0.8), seq("marimba", "A5:0.1 E5:0.35", at=0.3, vel=0.6)])
r("tono_borde_via", [drum("anvil", tune=1800, decay=0.4, vel=0.7), drum("anvil", tune=1800, decay=0.4, at=0.3, vel=0.6)])
r("tono_carril", [sfx("zap", dur=0.09, freq=70)], dur=0.09)
r("tono_cuatro_lados", [nota("marimba", "C4", 0.3, vel=0.8)])
r("tono_cuenta_giro", [nota("glockenspiel", "A6", 0.1, vel=0.6)], dur=0.1)
r("tono_frenada", [sfx("sweep_up", start=700, end=1100, dur=0.07, wave="sine")], dur=0.08)
r("tono_tramo_nuevo", [drum("triangle", open=0.0, tune=3200, vel=0.7)], dur=0.09)

# ================================================================== lugares nuevos
r("lugar_nc_gramofono", [con(seq("clarinet", "E4:1 G4:.5 A4:.5 B4:1 G4:1 | A4:.5 G4:.5 E4:1 D4:2 | E4:1 G4:.5 A4:.5 B4:1 D5:1 | C5:.5 B4:.5 A4:1 G4:2", vel=0.7, gain=0.7), step=1),
                         seq("piano", "C3:.5 [E4,G4]:.5 G2:.5 [E4,G4]:.5 A2:.5 [E4,A4]:.5 E2:.5 [D4,G4]:.5 | C3:.5 [E4,G4]:.5 G2:.5 [E4,G4]:.5 G2:.5 [D4,F4]:.5 D3:.5 [D4,F4]:.5 "
                             "| C3:.5 [E4,G4]:.5 G2:.5 [E4,G4]:.5 A2:.5 [E4,A4]:.5 E2:.5 [D4,G4]:.5 | F2:.5 [C4,F4]:.5 G2:.5 [D4,F4]:.5 C3:.5 [E4,G4]:.5 G2:.5 [E4,G4]:.5", vel=0.6, gain=0.5),
                         sfx("vinyl", dur=8.5, crackle=20.0, hiss=0.4, seed=3, gain=0.6)],
  fx=[{"type": "telephone", "low": 350, "high": 3200, "drive": 1.5}, rev(0.15, 0.4)], loop="fold", bpm=120, beats=16)
r("lugar_obra", [sfx("car_engine", rpm=700, cylinders=1, load=0.3, dur=6.2, seed=51, gain=0.4, fx=[lp(700)]), drum("rainstick", dur=6.2, density=200, seed=3, gain=0.35, fx=[trem(1.2, 0.6)]),
                 drum("stomp", tune=90, at=0.6, gain=0.6), drum("stomp", tune=90, at=1.0, gain=0.6), drum("stomp", tune=90, at=1.4, gain=0.6),
                 sfx("noise", dur=1.1, color="white", at=3.0, gain=0.25, fx=[bp(3500, 1.5)]), sfx("tone", freq=2800, dur=1.1, wave="saw", at=3.0, gain=0.05),
                 sfx("crowd", mood="murmur", size=0.1, dur=6.2, lang="es", seed=31, gain=0.3, fx=[lp(2500)])], dur=5.88, loop=0.3)
r("lugar_rv_presa", [sfx("stream", dur=4.1, flow=1.0, seed=21), sfx("rain", dur=4.1, intensity=1.0, seed=22, gain=0.6, fx=[lp(2500)]),
                     sfx("noise", dur=4.1, color="brown", gain=0.9), sfx("tone", freq=40, dur=4.1, wave="sine", gain=0.3, fx=[trem(0.5, 0.5)])], fx=[rev(0.4, 0.9)], dur=3.8, loop=0.3)

# ================================================================== a pie: más pasos y avisos
r("aviso_coche", [sfx("knock", count=2, surface="metal", force=0.3, seed=21)])
r("golpe_chapa", [sfx("knock", count=1, surface="metal", force=1.0, seed=22), drum("timbale", tune=180, gain=0.6)])
r("pie_arrastra", [sfx("noise", dur=0.3, color="pink", attack=0.08, fx=[bp(1500, 0.7)], gain=0.7), sfx("footfall", surface="gravel", steps=1, weight=0.2, seed=91, gain=0.5)])
r("respiracion_agitada", [sfx("breath", kind="pant", dur=1.5, seed=3)])
r("suela_blanda", [sfx("noise", dur=0.08, color="pink", attack=0.02, fx=[lp(1200)])], dur=0.09)
r("suela_bota", [drum("stomp", tune=60, decay=0.06)], dur=0.08)
r("suela_dura", [drum("castanets", tune=1600)], dur=0.04)

# ================================================================== conducir: lo nuevo del volante
r("caida_moto", [sfx("hit", dur=0.3, tone=100, crunch=0.8), sfx("noise", dur=1.6, color="pink", attack=0.01, at=0.1, gain=0.6, fx=[bp(2500, 0.8), fade(0, 1.0)]),
                 sfx("steel_ball", surface="plastic", force=0.8, seed=51, at=0.5, gain=0.5), sfx("steel_ball", surface="metal", force=0.6, seed=52, at=0.9, gain=0.4)])
r("casco_moto", [sfx("cloth", dur=0.4, weight=0.6, seed=21), sfx("click", tone=2000, at=0.5), sfx("switch", state="off", seed=22, at=0.55, gain=0.6)])
r("cinturon_abrochar", [sfx("cloth", dur=0.3, weight=0.3, seed=23), sfx("solenoid", size=0.15, metal=0.8, thump=0.2, seed=24, at=0.35)])
r("cinturon_quitar", [sfx("click", tone=1600), sfx("solenoid", size=0.15, metal=0.8, thump=0.2, seed=25, at=0.08), sfx("cloth", dur=0.5, weight=0.2, seed=26, at=0.25, gain=0.8)])
r("crucero_fijar", [sfx("switch", state="on", seed=30), sfx("beep", freq=1000, dur=0.08, wave="triangle", at=0.15), sfx("beep", freq=1330, dur=0.1, wave="triangle", at=0.3)])
r("crucero_soltar", [sfx("switch", state="off", seed=30), sfx("beep", freq=1330, dur=0.08, wave="triangle", at=0.15), sfx("beep", freq=1000, dur=0.1, wave="triangle", at=0.3)])
r("marcha", [sfx("solenoid", size=0.6, metal=0.3, thump=0.8, seed=11), sfx("click", tone=900, at=0.05, gain=0.5)])
r("motor_apagar", [sfx("keys", dur=0.2, shakes=1, seed=31, gain=0.4), sfx("car_engine", rpm=900, cylinders=4, load=0.2, dur=0.5, seed=7),
                   sfx("car_engine", rpm=550, cylinders=4, load=0.15, dur=0.45, seed=7, at=0.45, gain=0.8), sfx("car_engine", rpm=300, cylinders=4, load=0.1, rough=0.6, dur=0.4, seed=7, at=0.85, gain=0.6)],
  fx=[fade(0, 0.4)])
r("motor_chopper", [sfx("car_engine", rpm=650, cylinders=2, load=0.7, rough=0.7, pipe=0.01, dur=1.4, seed=41)], dur=1.0, loop=0.3)
r("motor_electrico", [sfx("tone", freq=420, dur=1.4, wave="triangle", gain=0.6), sfx("tone", freq=840, dur=1.4, wave="sine", gain=0.15),
                      sfx("noise", dur=1.4, color="pink", gain=0.08, fx=[lp(1500)])], dur=1.0, loop=0.3)
r("motor_nc_berlina", [sfx("car_engine", rpm=600, cylinders=4, load=0.4, rough=0.8, pipe=0.009, dur=1.4, seed=42), sfx("bike_chain", dur=1.4, speed=0.8, seed=3, gain=0.25)], dur=1.0, loop=0.3)
r("motor_rv_volquete", [sfx("car_engine", rpm=420, cylinders=6, load=0.9, rough=0.8, pipe=0.013, dur=1.4, seed=43, fx=[lp(800)]),
                        sfx("steel_ball", surface="metal", force=0.5, seed=44, at=0.3, gain=0.3), sfx("steel_ball", surface="metal", force=0.4, seed=45, at=0.75, gain=0.25)], dur=1.0, loop=0.3)
r("motor_superdeportivo", [sfx("car_engine", rpm=1700, cylinders=12, load=0.5, rough=0.1, pipe=0.003, bright=0.4, dur=1.4, seed=45)], dur=1.0, loop=0.3)
r("suspension", [drum("kick", tune=50, decay=0.2), sfx("spring", action="release", tension=0.3, seed=8, gain=0.4), sfx("hit", dur=0.15, tone=70, crunch=0.1, gain=0.5)])

# ================================================================== el taller y los imprevistos: más averías
r("averia", [sfx("car_engine", rpm=500, cylinders=4, load=0.4, rough=0.9, dur=1.0, seed=50, gain=0.7, fx=[fade(0, 0.5)])]
  + [sfx("hit", dur=0.08, tone=80, crunch=0.9, at=t, gain=g) for t, g in ((0.0, 0.9), (0.18, 0.7), (0.5, 0.8), (0.62, 0.5), (1.0, 0.6))])
r("cadenas_grua", [sfx("keys", dur=0.8, shakes=4, seed=51, fx=[vel_(0.5)]), drum("anvil", tune=500, decay=0.3, at=1.0, gain=0.6)])
r("coche_calado", [sfx("car_engine", rpm=350, cylinders=4, load=0.3, rough=1.0, dur=1.1, seed=52, fx=[fade(0, 0.6)]), sfx("splash", size=0.3, seed=23, at=1.1, gain=0.7)])
r("ventanilla", [sfx("knock", count=2, surface="wood", force=0.6, seed=53, fx=[hp(1500)]), nota("glass", "E6", 0.3, vel=0.4, gain=0.2), sfx("cloth", dur=0.2, weight=0.3, seed=54, at=0.45, gain=0.6)])
r("ventanilla_baja", [sfx("sweep_down", start=260, end=200, dur=1.6, wave="saw", fx=[lp(800)], gain=0.6), sfx("noise", dur=1.6, color="pink", gain=0.1, fx=[bp(2000, 1.0)]),
                      sfx("click", tone=900, at=1.65)])
r("ventanilla_sube", [sfx("sweep_up", start=190, end=250, dur=1.7, wave="saw", fx=[lp(900)], gain=0.6), sfx("noise", dur=1.7, color="pink", gain=0.1, fx=[bp(2200, 1.0)]),
                      drum("kick", tune=90, decay=0.1, at=1.7, gain=0.6), sfx("click", tone=1100, at=1.72, gain=0.5)])

# ================================================================== transporte: tren, tranvía y vapor
r("aviso_senal", [sfx("beep", freq=1500, dur=0.12, wave="triangle"), sfx("beep", freq=1500, dur=0.12, wave="triangle", at=0.17)])
r("freno_tren", [sfx("tire_squeal", dur=1.2, pitch=1.8, seed=21), sfx("air_brake", dur=1.0, seed=22, at=0.3, gain=0.6)])
r("megafonia_tren", [seq("bell", "G5:0.3 B5:0.3 D6:0.9", vel=0.6)], fx=[rev(0.25, 0.6)])
r("motor_locomotora", [sfx("car_engine", rpm=330, cylinders=8, load=0.9, rough=0.4, pipe=0.02, dur=2.4, seed=61), sfx("tone", freq=60, dur=2.4, wave="sine", gain=0.1)], dur=2.0, loop=0.3)
r("nc_sirena_vapor", [sfx("foghorn", dur=2.6, freq=75, seed=3), sfx("foghorn", dur=2.6, freq=75, seed=4, at=3.4)], fx=[rev(0.4, 0.9)])
r("paso_nivel", [drum("ride_bell", tune=1100 if i % 2 == 0 else 1250, at=i * 0.3, vel=0.8) for i in range(4)])
r("puertas_abrir", [seq("vibraphone", "C5:0.2 G5:0.4", vel=0.6), sfx("air_brake", dur=0.7, seed=23, at=0.5, gain=0.6)])
r("puertas_cerrar", [sfx("beep", freq=1200, dur=0.1, wave="square", at=t, gain=0.5) for t in (0.0, 0.2, 0.4, 0.6)]
  + [sfx("air_brake", dur=0.6, seed=24, at=1.0, gain=0.6), sfx("door", at=1.6)], fx=[lp(5000)])
r("silbato_anden", [sfx("police_whistle", blasts=1, dur=1.1, seed=3)], fx=[rev(0.3, 0.7)])

# ================================================================== tuneo, saltos, paracaídas y buceo
r("astillero_ambiente", [sfx("waves", dur=9.1, size=0.2, period=4.0, seed=31, gain=0.6), sfx("seagull", calls=2, seed=31, at=3.0, gain=0.3, fx=LEJOS),
                         drum("anvil", tune=500, at=1.5, gain=0.25, fx=LEJOS), drum("anvil", tune=500, at=1.9, gain=0.25, fx=LEJOS),
                         sfx("noise", dur=1.5, color="white", at=5.5, gain=0.12, fx=[bp(3500, 1.5)] + LEJOS), sfx("tone", freq=2800, dur=1.5, wave="saw", at=5.5, gain=0.03, fx=LEJOS)],
  dur=8.8, loop=0.3)
r("bodega_cierre", [sfx("dice", count=4, seed=31, fx=[hp(1500)], gain=0.7), nota("glass", "C7", 0.2, at=0.25, vel=0.3, gain=0.3), sfx("door", at=1.3),
                    sfx("solenoid", size=0.5, metal=0.6, thump=0.5, seed=32, at=1.35, gain=0.5)])
r("casco_lijado", [sfx("tone", freq=120, dur=2.6, wave="saw", gain=0.3, fx=[lp(600)]), sfx("noise", dur=2.6, color="pink", gain=0.7, fx=[bp(2000, 0.8), trem(8.0, 0.5)])], fx=[fade(0.1, 0.3)])
r("claxon_doble", [sfx("car_horn", dur=0.6, honks=1, freq=520, seed=9), sfx("car_horn", dur=0.6, honks=1, freq=390, seed=10)])
r("claxon_musical", [seq("trumpet", "C5:0.1 C5:0.1 C5:0.1 F5:0.25 A5:0.25 C5:0.1 C5:0.1 C5:0.1 F5:0.25 A5:0.3", vel=0.8)], fx=[{"type": "telephone", "low": 400, "high": 4000}])
r("claxon_trompeta", [sfx("car_horn", dur=0.9, honks=1, freq=165, seed=11), nota("tuba", "E2", 0.9, vel=0.9, gain=0.5)], fx=[rev(0.15, 0.5)])
r("compartimento", [sfx("click", tone=1400), sfx("noise", dur=0.25, color="pink", at=0.08, gain=0.5, fx=[bp(1800, 1.0)])])
r("detector_radar", [sfx("beep", freq=2400, dur=0.05, wave="square"), sfx("beep", freq=2400, dur=0.05, wave="square", at=0.09)], fx=[lp(4500)])
r("ecosonda", [sfx("sonar", freq=1500, echo=0.6, seed=3), sfx("beep", freq=2000, dur=0.05, at=1.3, gain=0.5), sfx("beep", freq=2000, dur=0.05, at=1.45, gain=0.5)])
r("foco_barco", [sfx("switch", state="on", seed=40), sfx("tone", freq=100, dur=1.3, wave="saw", at=0.1, gain=0.3, fx=[lp(600), fade(0.6, 0.2)])])
r("helice_montar", [sfx("spinner", spins=8, rate=12, tone=0.6, seed=31), drum("anvil", tune=400, decay=0.4, at=0.8),
                    sfx("car_engine", rpm=300, cylinders=2, load=0.4, rough=0.9, dur=0.4, seed=33, at=1.3), sfx("car_engine", rpm=1200, cylinders=2, load=0.5, dur=1.3, seed=33, at=1.7)])
r("medalla", [seq("french_horn", "C4:0.12 G4:0.12 C5:0.6", vel=0.7), nota("timpani", "C2", 0.5, vel=0.8, gain=0.6)], fx=[rev(0.2, 0.5)])
r("motor_escape_deportivo", [sfx("car_engine", rpm=700, cylinders=8, load=0.9, rough=0.9, pipe=0.012, bright=0.6, dur=1.4, seed=71, fx=[bp(500, 0.8), {"type": "distortion", "drive": 8.0}])], dur=1.0, loop=0.3)
r("nitro", [sfx("air_brake", dur=0.5, seed=35), sfx("riser", dur=1.6, start=150, end=900, at=0.3, gain=0.4),
            sfx("car_engine", rpm=2500, cylinders=4, load=0.9, dur=1.5, seed=36, at=0.5, fx=[fade(0.6, 0.2)])])
r("paracaidas_abrir", [sfx("cloth", dur=0.6, weight=0.9, seed=37), sfx("whoosh", dur=0.5, low=200, high=2000, gain=0.6), drum("slapstick", at=0.6)])
r("paracaidas_planeo", [sfx("wind", dur=2.3, gain=0.6), sfx("cloth", dur=2.3, weight=0.8, seed=38, fx=[trem(7.0, 0.6)])], dur=2.0, loop=0.3)
r("paracaidas_toma", [sfx("footfall", surface="grass", steps=3, pace=0.2, weight=0.7, seed=39), sfx("cloth", dur=0.5, weight=1.0, seed=40, at=0.5)])
r("pecio_cruje", [sfx("creak", dur=1.3, pitch=0.4, seed=41), sfx("bubble", freq=300, at=0.9, gain=0.5)], fx=[{"type": "underwater", "amount": 0.6}])
r("pecio_sonar", [sfx("sonar", freq=700, echo=0.8, seed=5)], fx=[{"type": "underwater", "amount": 0.5}])
r("petardeo", [sfx("hit", dur=0.07, tone=60, crunch=1.0, at=t, gain=g) for t, g in ((0.0, 1.0), (0.11, 0.7), (0.27, 0.85))])
r("propulsor", [sfx("tone", freq=220, dur=1.3, wave="saw", gain=0.6), sfx("bubble", freq=350, at=0.2), sfx("bubble", freq=500, at=0.55), sfx("bubble", freq=280, at=0.85)],
  fx=[{"type": "underwater", "amount": 0.8}], dur=1.0, loop=0.3)
r("puente_eco", [sfx("whoosh", dur=0.6, low=100, high=800, direction="down")], fx=[eco(0.09, 0.5, 0.5)])
r("rampa_aviso", [drum("cowbell", decay=0.1)], dur=0.15)
r("salto", [sfx("hit", dur=0.15, tone=70, crunch=0.3), sfx("car_engine", rpm=3000, cylinders=4, load=0.2, dur=0.6, seed=42, at=0.1, gain=0.6, fx=[fade(0, 0.3)]),
            sfx("wind", dur=0.9, at=0.1, gain=0.6)])
r("salto_aterriza", [drum("kick808", tune=40, decay=0.3), sfx("hit", dur=0.2, tone=90, crunch=0.5, gain=0.7), sfx("tire_squeal", dur=0.4, pitch=0.8, seed=43, at=0.1, gain=0.6)])
r("turbo", [sfx("noise", dur=0.3, color="white", fx=[hp(2000)], gain=0.7), sfx("sweep_down", start=3000, end=900, dur=0.4, wave="sine", gain=0.4)])
r("viento_caida", [sfx("wind_howl", dur=2.3, gust=0.9, seed=44), sfx("noise", dur=2.3, color="pink", gain=0.4, fx=[lp(2000)])], dur=2.0, loop=0.3)

# ================================================================== más armas
r("disparo_nc_tambor", [sfx("gunshot", kind="pistol", dist=0.3, seed=35, fx=[vel_(0.6), lp(2500)]), drum("anvil", tune=900, decay=0.08, at=0.07, gain=0.6), drum("kick", tune=60, gain=0.8)], dur=0.3)
r("espray", [sfx("click", tone=1500), sfx("noise", dur=0.55, color="white", at=0.05, gain=0.7, fx=[hp(3000)])])

# ================================================================== combate: puntería, golpes y heridas
r("a_tiro_entra", [sfx("sweep_up", start=600, end=1200, dur=0.14, wave="triangle")])
r("a_tiro_sale", [sfx("sweep_down", start=1200, end=600, dur=0.14, wave="triangle")])
r("alarma_robo", [sfx("police_whistle", blasts=2, dur=0.4, seed=5), sfx("phone_ring", dur=1.0, pattern="single", seed=21, at=1.2, gain=0.7)])
r("atropello_pesado", [drum("kick808", tune=35), sfx("hit", dur=0.5, tone=60, crunch=1.0), drum("gong", tune=110, decay=1.0, gain=0.4),
                       sfx("glass_break", size=0.5, seed=21, at=0.05, gain=0.5)])
r("desarme", [sfx("cloth", dur=0.4, weight=0.8, seed=45), sfx("punch", dur=0.08, at=0.45), sfx("punch", dur=0.08, at=0.6), sfx("dry_fire", seed=5, at=0.9, gain=0.7),
              sfx("cloth", dur=0.2, weight=0.4, seed=46, at=0.85, gain=0.5)])
r("espray_vacio", [sfx("click", tone=1500), sfx("noise", dur=0.1, color="white", at=0.1, gain=0.2, fx=[hp(3000)]), sfx("click", tone=1400, at=0.3)])
r("esquiva", [sfx("cloth", dur=0.2, weight=0.5, seed=47), sfx("whoosh", dur=0.3, low=300, high=1500, direction="down", gain=0.8)])
r("hueso_roto", [sfx("wood_crack", size=0.15, seed=21), sfx("punch", dur=0.1, gain=0.4)])
r("humo_motor", [sfx("noise", dur=3.2, color="white", gain=0.3, fx=[hp(2500)]), sfx("boil", dur=3.2, rate=0.4, seed=21, gain=0.5),
                 sfx("click", tone=2500, at=0.7, gain=0.4), sfx("click", tone=2300, at=1.9, gain=0.4)], dur=2.92, loop=0.3)
r("salpicon", [sfx("noise", dur=0.3, color="white", gain=0.5, fx=[bp(2500, 0.7)]), sfx("splash", size=0.4, seed=22, at=0.05), sfx("rain", dur=0.6, intensity=1.0, seed=23, at=0.25, gain=0.5)])
r("tono_golpe", [sfx("whoosh", dur=0.28, low=500, high=4000, direction="up"), sfx("sweep_up", start=500, end=1500, dur=0.28, wave="sine", gain=0.3)])
r("tono_mira", [sfx("click", tone=4200)], dur=0.03)
r("tono_mira_blanco", [sfx("click", tone=4000), sfx("click", tone=4000, at=0.04), nota("glass", "E6", 0.12, at=0.06, vel=0.6, gain=0.6)], dur=0.18)
r("tono_te_apuntan", [sfx("click", tone=1200), sfx("chirp", start=900, end=2600, dur=0.25, wave="square", at=0.05, gain=0.5)], fx=[lp(4000)])

# ================================================================== policía, emergencias y la sede
r("camilla_desplegar", [sfx("click", tone=1800), sfx("steel_ball", surface="metal", force=0.6, seed=61, at=0.2), sfx("steel_ball", surface="metal", force=0.5, seed=62, at=0.4),
                        sfx("spring", action="release", tension=0.3, seed=63, at=0.5, gain=0.4), sfx("ball_roll", speed=0.6, dur=0.5, seed=64, at=0.75, gain=0.5)])
r("camilla_recoger", [sfx("ball_roll", speed=0.6, dur=0.4, seed=65, gain=0.5), sfx("steel_ball", surface="metal", force=0.5, seed=66, at=0.45),
                      sfx("steel_ball", surface="metal", force=0.6, seed=67, at=0.65), drum("kick", tune=70, decay=0.2, at=1.0), sfx("solenoid", size=0.4, metal=0.6, seed=68, at=1.02, gain=0.6)])
r("casquillos", [sfx("steel_ball", surface="metal", force=f, seed=s, at=t, fx=[hp(2000)], gain=0.7) for s, t, f in ((71, 0.0, 0.4), (72, 0.12, 0.3), (73, 0.22, 0.25), (74, 0.4, 0.2))]
  + [sfx("noise", dur=0.5, color="pink", attack=0.1, at=0.7, gain=0.4, fx=[bp(3000, 0.8)])])
r("caza_pista", [sfx("paper", action="turn", seed=61, gain=0.6), sfx("noise", dur=0.2, color="white", at=0.3, gain=0.3, fx=[bp(4000, 2.0)]),
                 seq("xylophone", "A5:0.08 D6:0.25", at=0.55, vel=0.6)])
r("coche_quemar", [sfx("pour", dur=1.2, kind="fuel", seed=61), sfx("noise", dur=0.15, color="pink", at=1.4, gain=0.6, fx=[bp(3000, 1.0)]),
                   sfx("whoosh", dur=0.7, low=100, high=1200, at=1.7), sfx("fire", dur=1.4, crackle=0.8, seed=61, at=1.8)])
r("control_policia", [sfx("car_engine", rpm=750, cylinders=4, load=0.15, dur=3.2, seed=81, gain=0.6), sfx("car_engine", rpm=820, cylinders=6, load=0.15, dur=3.2, seed=82, gain=0.4),
                      rep(sfx("click", tone=1300, gain=0.25), 6, 0.48), sfx("static", dur=0.3, color="pink", at=1.6, gain=0.2, fx=[TEL])], dur=2.88, loop=0.3)
r("fuego_apagado", [sfx("noise", dur=1.0, color="white", gain=0.7, fx=[hp(2000), fade(0, 0.6)]), sfx("water_drip", pitch=1.1, seed=61, at=1.0), sfx("water_drip", pitch=0.9, seed=62, at=1.3)])
r("guardacostas", [sfx("car_engine", rpm=1500, cylinders=4, load=0.6, dur=2.6, seed=83, gain=0.7), sfx("siren", low=700, high=1100, rate=0.9, dur=2.6, gain=0.35)], dur=2.32, loop=0.3)
r("manguera", [sfx("noise", dur=3.2, color="white", gain=0.5, fx=[bp(2500, 0.6)]), sfx("stream", dur=3.2, flow=1.0, seed=61), sfx("rain", dur=3.2, intensity=0.8, seed=62, gain=0.5)], dur=2.88, loop=0.3)
r("motor_ralenti", [sfx("car_engine", rpm=650, cylinders=6, load=0.2, dur=2.3, seed=81, fx=[lp(1000)])], dur=1.98, loop=0.3)
r("pd_cerco", [sfx("siren", low=600, high=1300, rate=0.5, dur=0.8, gain=0.5, fx=[fade(0, 0.1)]), sfx("door", at=0.9), sfx("door", at=1.1, gain=0.8),
               sfx("footfall", surface="concrete", steps=4, pace=0.25, weight=0.9, seed=61, at=1.3), sfx("static", dur=0.2, color="white", at=2.4, gain=0.4, fx=[TEL]),
               sfx("beep", freq=1300, dur=0.08, at=2.65, gain=0.4)])
r("pd_pelota_goma", [drum("kick", tune=50), sfx("noise", dur=0.1, color="brown", gain=0.7), sfx("punch", dur=0.15, at=0.3, gain=0.7)])
r("pd_taser", [sfx("click", tone=2000), sfx("zap", dur=1.0, freq=60, at=0.05)])
r("pinchos", [sfx("steel_ball", surface="metal", force=0.9, seed=s, at=t, gain=g) for s, t, g in ((81, 0.0, 1.0), (82, 0.05, 0.8), (83, 0.12, 0.7), (84, 0.2, 0.6), (85, 0.32, 0.5))]
  + [sfx("noise", dur=0.4, color="pink", at=0.05, gain=0.3, fx=[bp(1500, 1.0)])])
r("rastro_objetivo", [sfx("blip", freq=1500, dur=0.05), sfx("blip", freq=2000, dur=0.06, at=0.1)])
r("redada", [drum("taiko", tune=50), sfx("knock", count=1, surface="wood", force=1.0, seed=61), drum("taiko", tune=50, at=0.6), sfx("knock", count=1, surface="wood", force=1.0, seed=62, at=0.6),
             sfx("siren", low=600, high=1200, rate=0.8, dur=1.0, at=0.9, gain=0.4)])
r("reserva_encargo", [sfx("static", dur=0.15, color="white", fx=[bp(2500, 1.0)]), sfx("morse", text="R", wpm=25, freq=1200, at=0.2)], fx=[{"type": "bitcrush", "bits": 6, "rate": 11025}])
r("reserva_placa", [sfx("click", tone=900), seq("vibraphone", "D5:0.15 F#5:0.15 A5:0.6", at=0.2, vel=0.6)], fx=[rev(0.15, 0.4)])
r("restos_ardiendo", [sfx("fire", dur=4.2, crackle=1.0, seed=9, fx=[lp(1500)]), sfx("noise", dur=4.2, color="brown", gain=0.4)], dur=3.85, loop=0.3)
r("sede_puerta", [sfx("knock", count=2, surface="wood", force=1.0, seed=30, fx=[lp(900)]), sfx("solenoid", size=0.7, metal=0.7, seed=31, at=0.7)])
r("sirena_bomberos", [sfx("siren", low=350, high=750, rate=0.35, dur=3.2), sfx("car_horn", dur=0.4, honks=1, freq=250, seed=61, at=2.2, gain=0.4)], dur=2.94, loop=0.3)
r("taller_armas_listo", [drum("triangle", tune=2500, vel=0.7), drum("triangle", tune=3000, at=0.3, vel=0.7)])
r("taller_golpe", [drum("anvil", tune=700, decay=0.5), drum("anvil", tune=700, decay=0.5, at=0.4, vel=0.9)])
r("testigo_alcanzado", [sfx("footfall", surface="concrete", steps=2, pace=0.15, weight=0.8, seed=62), sfx("noise", dur=0.2, color="pink", at=0.2, gain=0.4, fx=[bp(1800, 1.0)]),
                        sfx("breath", kind="pant", dur=0.6, seed=7, at=0.4)])
r("testigo_denuncia", [sfx("static", dur=0.1, color="white", fx=[bp(2200, 0.8)]), sfx("beep", freq=900, dur=0.2, wave="triangle", at=0.2),
                       sfx("beep", freq=650, dur=0.35, wave="triangle", at=0.45)], fx=[TEL])

# ================================================================== la gente y los animales
r("acecho", [sfx("tone", freq=55, dur=1.8, wave="saw", fx=[lp(300), fade(1.4, 0.1)]), sfx("noise", dur=1.8, color="brown", gain=0.5, fx=[fade(1.4, 0.1)])])
r("carterista_tiron", [sfx("punch", dur=0.15, gain=0.5), sfx("cloth", dur=0.2, weight=0.3, seed=71, at=0.1), sfx("coins", count=3, surface="hand", seed=71, at=0.35, gain=0.6)])
r("escozor", [sfx("grunt", voice="male", kind="effort", seed=21), sfx("breath", kind="in", dur=0.3, seed=8, at=0.35, gain=0.7)])
r("mascota_coger", [sfx("cloth", dur=0.4, weight=0.5, seed=72), sfx("growl", dur=1.1, size=0.1, seed=3, at=0.4, gain=0.5)])
r("mascota_entregar", [sfx("meow", pitch=1.3, dur=0.45, seed=4), seq("celesta", "E5:0.12 B5:0.4", at=0.5, vel=0.6)])
r("mascota_gato", [sfx("meow", pitch=1.1, dur=1.2, seed=3)], dur=4.2, loop=0.05)
r("mascota_huye", [sfx("footfall", surface="grass", steps=6, pace=0.12, weight=0.1, seed=73)], fx=[lp(3000), fade(0, 0.6)])
r("mascota_perro", [sfx("bark", size=0.4, barks=2, seed=11), sfx("howl", dur=0.6, pitch=1.6, seed=2, at=0.9, gain=0.5)], dur=4.6, loop=0.05)
r("mordisco", [sfx("growl", dur=0.4, size=0.6, seed=4), sfx("bark", size=0.6, barks=1, seed=12, at=0.35), sfx("punch", dur=0.1, at=0.4, gain=0.5)])
r("risa", [voz("ja ja ja", lang="es", voice="male", rate=1.4)])
r("tos", [sfx("noise", dur=0.12, color="pink", fx=[bp(800, 1.0)]), sfx("hit", dur=0.08, tone=150, crunch=0.2, gain=0.3), sfx("noise", dur=0.15, color="pink", at=0.3, fx=[bp(700, 1.0)]),
          sfx("breath", kind="in", dur=0.3, seed=9, at=0.55, gain=0.5)])
r("vertido", [sfx("car_engine", rpm=900, cylinders=6, load=0.4, dur=2.2, seed=74, gain=0.5, fx=[lp(1200)]), sfx("splash", size=0.3, seed=24, at=0.9),
              sfx("splash", size=0.2, seed=25, at=1.3), sfx("paper", action="crumple", seed=26, at=0.7, gain=0.4)])

# ================================================================== casa, calle y pareja
r("calle_acostarse", [sfx("paper", action="crumple", dur=0.6, seed=81, gain=0.6, fx=[lp(2500)]), sfx("cloth", dur=0.6, weight=0.6, seed=81, at=0.7),
                      sfx("breath", kind="out", dur=1.2, seed=10, at=1.3), sfx("tire_roll", dur=3.0, speed=0.4, seed=81, gain=0.3, fx=LEJOS)])
r("calle_frio", [sfx("wind_howl", dur=2.6, gust=0.6, seed=81, gain=0.6), sfx("rain", dur=2.6, intensity=0.2, seed=81, gain=0.5, fx=[lp(2500)]),
                 sfx("breath", kind="pant", dur=0.6, seed=11, at=1.8, fx=[trem(14.0, 0.7)])])
r("calle_manta", [sfx("cloth", dur=0.9, weight=1.0, seed=82), seq("felt_piano", "E4:0.3 A4:0.6", at=0.8, vel=0.5)])
r("calle_policia", [sfx("knock", count=2, surface="metal", force=0.7, seed=82), sfx("static", dur=0.4, color="pink", at=0.5, gain=0.5, fx=[TEL]),
                    voz("arriba", lang="es", voice="male", at=1.1, fx=[TEL])])
r("calle_robo", [sfx("zipper", direction="up", dur=0.7, seed=82, fx=[vel_(0.7)]), sfx("footfall", surface="concrete", steps=4, pace=0.2, weight=0.6, seed=82, at=0.9, fx=[fade(0, 0.5)]),
                 seq("felt_piano", "D4:0.3 A3:0.5", at=1.7, vel=0.6)])
r("casa_pareja_enfado", [sfx("door", gain=1.0), sfx("breath", kind="out", dur=0.4, seed=12, at=0.35), seq("marimba", "E4:0.15 C4:0.4", at=0.8, vel=0.6)])
r("cisterna", [sfx("click", tone=1200), sfx("stream", dur=1.2, flow=1.0, seed=83, at=0.1, fx=[fade(0, 0.4)]), sfx("pour", dur=1.5, kind="water", seed=83, at=1.4, fx=[lp(2000)])])
r("coche_devuelto", [sfx("beep", freq=2000, dur=0.1, wave="square", gain=0.5), sfx("solenoid", size=0.3, metal=0.5, seed=84, at=0.05, gain=0.5), sfx("keys", dur=0.4, shakes=1, seed=84, at=0.5)])
r("coche_prestado", [sfx("keys", dur=0.4, shakes=2, seed=85), sfx("beep", freq=2200, dur=0.07, wave="square", at=0.45, gain=0.5), sfx("beep", freq=2200, dur=0.07, wave="square", at=0.6, gain=0.5),
                     seq("glass", "A5:0.12 E6:0.4", at=0.85, vel=0.6)])
r("gastos_casa", [sfx("paper", action="turn", seed=86), sfx("coins", count=4, surface="wood", seed=86, at=0.5), sfx("click", tone=1600, at=1.4)])
r("lavadora", [sfx("stream", dur=1.5, flow=0.6, seed=87, gain=0.6), sfx("tone", freq=60, dur=3.0, wave="saw", gain=0.3, fx=[lp(300)]),
               sfx("sweep_up", start=100, end=400, dur=1.4, wave="saw", at=1.5, gain=0.4, fx=[lp(1200)])], fx=[muf(0.4)])
r("llaves_pareja", [sfx("keys", dur=0.7, shakes=2, seed=88), sfx("cloth", dur=0.2, weight=0.4, seed=88, at=0.8)])
r("mudanza_cajas", [drum("cajon", stroke="bass"), drum("cajon", stroke="bass", at=0.4, vel=0.8), sfx("paper", action="tear", seed=89, at=0.9),
                    sfx("noise", dur=0.6, color="pink", at=1.6, gain=0.4, fx=[bp(800, 1.0)]), drum("cajon", stroke="bass", at=2.5, vel=0.9)])
r("mudanza_irse", [sfx("cloth", dur=0.3, weight=0.7, seed=90), sfx("keys", dur=0.3, shakes=1, seed=90, at=0.4), sfx("door", at=1.1, gain=0.6),
                   sfx("ball_roll", speed=0.5, dur=1.6, seed=90, at=1.5, fx=[fade(0, 0.8)])])
r("olisquear", [sfx("breath", kind="in", dur=0.15, seed=s, at=t) for s, t in ((21, 0.0), (22, 0.25), (23, 0.5))])
r("perfume", [sfx("click", tone=2200, gain=0.4), sfx("noise", dur=0.18, color="white", fx=[hp(3000)]), sfx("noise", dur=0.18, color="white", at=0.35, fx=[hp(3000)])])
r("sueno_ayuda", [sfx("paper", action="turn", seed=s, at=t, gain=0.6) for s, t in ((91, 0.0), (92, 0.15), (93, 0.3))] + [seq("epiano", "F4:0.3 C5:0.6", at=0.7, vel=0.6)])
r("sueno_cumplido", [drum("windchimes", dur=1.0, density=6.0, tune=1400, seed=2, gain=0.5), seq("vibraphone", "D5:0.15 F#5:0.15 A5:0.15 D6:1.4", at=0.2, vel=0.6)], fx=[rev(0.2, 0.5)])

# ================================================================== tiendas, dinero y mercancía
r("campanilla_tienda", [nota("bell", "A6", 0.3, vel=0.6, decay=0.4), nota("bell", "A6", 0.3, at=0.18, vel=0.5, decay=0.4)], fx=[hp(800)])
r("carga_cajas", [drum("log_drum", tune=150), drum("stomp", tune=80, at=0.3), drum("log_drum", tune=140, at=0.6), sfx("noise", dur=0.5, color="brown", at=0.8, gain=0.5)])
r("escaner_caja", [sfx("beep", freq=2700, dur=0.07, wave="square")], fx=[lp(5000)], dur=0.08)
r("receptador", [sfx("tone", freq=160, dur=0.25, wave="square", fx=[lp(400)]), sfx("tone", freq=160, dur=0.25, wave="square", at=0.35, fx=[lp(400)]),
                 seq("fm_bass", "G2:0.2 D3:0.3", at=0.7, vel=0.7)])
r("reponer", [drum("cajon", stroke="bass", gain=0.5)] + [sfx("steel_ball", surface="metal", force=0.4, seed=s, at=t, gain=0.6) for s, t in ((94, 0.3), (95, 0.4), (96, 0.5))])
r("sabotaje", [sfx("steel_ball", surface="metal", force=1.0, seed=97), sfx("click", tone=1200), sfx("steel_ball", surface="metal", force=1.0, seed=98, at=0.25), sfx("click", tone=1300, at=0.25),
               sfx("noise", dur=0.8, color="white", at=0.5, gain=0.6, fx=[hp(3000)])])
r("suministro_encargo", [sfx("noise", dur=0.15, color="white", at=t, gain=0.4, fx=[bp(5000, 2.0)]) for t in (0.0, 0.2, 0.35)]
  + [sfx("paper", action="turn", seed=99, at=0.6, gain=0.6), drum("slapstick", at=0.75, gain=0.4)])
r("suministro_entrega", [drum("cajon", stroke="bass"), drum("cajon", stroke="bass", at=0.2, vel=0.8), seq("pizzicato", "D5:0.1 F#5:0.1 A5:0.35", at=0.45, vel=0.7)])
r("suministro_producir", [drum("anvil", tune=400, decay=0.2, at=t) for t in (0.0, 0.4, 0.8, 1.2)]
  + [sfx("noise", dur=0.15, color="white", at=t, gain=0.3, fx=[hp(2500)]) for t in (0.2, 0.6, 1.0)])

# ================================================================== avisos, el portátil y la radio
r("agenda_aviso", [seq("steel_drum", "C5:0.15 E5:0.15 G5:0.5", vel=0.7)])
r("aprender_teclas", [sfx("keyboard", seed=50), seq("felt_piano", "C5:0.12 G5:0.3", at=0.08, vel=0.5)])
r("calma_respiro", [sfx("breath", kind="out", dur=1.0, seed=13), nota("string_machine", "E4 G#4 B4 E5", 1.6, at=0.4, vel=0.5, gain=0.6)], fx=[rev(0.2, 0.5)])
r("cronica_pluma", [sfx("noise", dur=d, color="white", at=t, gain=0.5, fx=[bp(4500, 3.0), {"type": "sweep", "kind": "bandpass", "start": 3000, "end": 6000, "q": 3.0}])
                    for t, d in ((0.0, 0.12), (0.18, 0.08), (0.32, 0.14), (0.55, 0.1))], fx=[rev(0.1, 0.2)])
r("informe_fallo", [sfx("zipper", direction="up", dur=0.4, seed=51), seq("glass", "E5:0.1 A5:0.3", at=0.45, vel=0.6)])
r("marcador_enviar", [sfx("sweep_up", start=600, end=1800, dur=0.3, wave="sine", gain=0.6), sfx("swoosh", dur=0.25, gain=0.4)])
r("narrador_buenos_dias", [seq("ocarina", "G5:0.25 B5:0.25 D6:0.8", vel=0.6)], fx=[rev(0.2, 0.5)])
r("periodico_diario", [drum("kick", tune=60, decay=0.3), sfx("paper", action="turn", seed=52, at=0.3)])
r("portatil_abrir", [sfx("creak", dur=0.4, pitch=2.0, seed=51, gain=0.4), sfx("click", tone=2500, at=0.5)])
r("portatil_arranque", [sfx("noise", dur=1.6, color="pink", gain=0.4, fx=[lp(2500), fade(0.8, 0.3)]), nota("fm_epiano", "C5 E5 G5 B5", 0.8, at=0.8, vel=0.6)])
r("portatil_bateria", [sfx("beep", freq=1500, dur=0.08, wave="sine"), sfx("beep", freq=1000, dur=0.12, wave="sine", at=0.15)])
r("portatil_cargar", [sfx("click", tone=1800), sfx("sweep_up", start=400, end=1200, dur=0.4, wave="sine", at=0.1, gain=0.6)])
r("portatil_cerrar", [sfx("creak", dur=0.25, pitch=1.8, seed=52, gain=0.4), drum("kick", tune=110, decay=0.08, at=0.3, gain=0.6), sfx("click", tone=2000, at=0.4)])
r("portatil_teclear", [sfx("keyboard", seed=60 + i, at=t) for i, t in enumerate((0.0, 0.09, 0.17, 0.28, 0.36))])
r("tertulia_llamada", [sfx("phone_ring", dur=0.4, pattern="double", seed=51), sfx("phone_ring", dur=0.4, pattern="double", seed=52, at=0.55)], fx=[TEL])
r("tertulia_sintonia", [seq("vibraphone", "C5:0.2 G5:0.2 E5:0.2 C6:0.8", vel=0.7)], fx=[{"type": "telephone", "low": 400, "high": 3600}, rev(0.15, 0.4)])

# ================================================================== el trabajo
r("agua_limpia", [sfx("splash", size=0.2, seed=31), seq("glass", "C6:0.08 E6:0.08 G6:0.3", at=0.25, vel=0.6)])
r("ceder_llaves", [sfx("keys", dur=0.5, shakes=2, seed=61), sfx("applause", size=0.2, dur=1.4, seed=3, at=0.6)])
r("cliente_contento", [seq("marimba", "G4:0.1 D5:0.3", vel=0.7)])
r("cliente_enfadado", [sfx("grunt", voice="male", kind="effort", seed=22), sfx("sweep_down", start=300, end=120, dur=0.35, wave="saw", gain=0.3, fx=[lp(800)])])
r("cliente_impaciente", [sfx("knock", count=4, surface="wood", force=0.5, seed=350), sfx("knock", count=4, surface="wood", force=0.6, seed=351, at=0.42),
                         sfx("breath", kind="out", dur=0.35, at=0.85, gain=0.6)], dur=1.25)      # tamborilea en el mostrador y resopla
r("firma_divorcio", [sfx("noise", dur=0.9, color="white", gain=0.4, fx=[bp(4000, 2.0), trem(9.0, 0.7)]), sfx("stamp", seed=21, at=1.1), sfx("stamp", seed=22, at=1.6)])
r("separacion_maleta", [sfx("zipper", direction="down", dur=0.6, seed=61), sfx("footfall", surface="wood", steps=3, pace=0.35, weight=0.6, seed=61, at=0.7),
                        sfx("door", at=2.0), drum("kick", tune=55, at=2.0, gain=0.5)])
r("tarea_cancelada", [seq("marimba", "E5:0.12 B4:0.3", vel=0.6), sfx("noise", dur=0.2, color="white", at=0.5, gain=0.4, fx=[bp(3000, 1.5)])])

# ================================================================== la banda y los territorios
r("banda_ascenso", [sfx("punch", dur=0.08, gain=0.5), sfx("punch", dur=0.08, at=0.15, gain=0.5), seq("trombone", "C4:0.12 E4:0.12 G4:0.5", at=0.35, vel=0.8)], fx=[rev(0.15, 0.4)])
r("banda_caja", [sfx("paper", action="turn", seed=71, gain=0.6), sfx("paper", action="turn", seed=72, at=0.15, gain=0.6), sfx("solenoid", size=0.6, metal=0.8, seed=71, at=0.5),
                 sfx("keys", dur=0.3, shakes=1, seed=71, at=0.65, gain=0.5)])
r("banda_calma", [sfx("tire_roll", dur=1.2, speed=0.4, seed=71, fx=LEJOS + [fade(0, 0.8)]), seq("felt_piano", "B4:0.4 C5:1.0", at=0.8, vel=0.5)])
r("banda_candidato", [sfx("knock", count=3, surface="wood", force=0.7, seed=71), seq("whistle", "G5:0.12 C6:0.2", at=0.7, vel=0.6)])
r("banda_disuelta", [sfx("door", gain=0.9), sfx("solenoid", size=0.8, metal=0.9, seed=72, at=0.02), sfx("footfall", surface="concrete", steps=3, pace=0.4, weight=0.6, seed=72, at=0.6, fx=[fade(0, 0.6)]),
                     seq("double_bass", "D3:0.3 A2:0.3 F2:0.9", at=1.2, vel=0.7)], fx=[rev(0.2, 0.6)])
r("banda_sede", [sfx("keys", dur=0.4, shakes=1, seed=73), sfx("roller_shutter", dur=0.8, direction="up", seed=73, at=0.3, gain=0.7), nota("pad", "C4 G4 D5", 0.8, at=1.0, vel=0.6)])
r("calabozo_puerta", [sfx("noise", dur=0.4, color="pink", gain=0.5, fx=[bp(1200, 1.5)]), sfx("solenoid", size=0.9, metal=0.9, seed=74, at=0.4),
                      sfx("creak", dur=1.2, pitch=0.5, seed=74, at=0.8), drum("anvil", tune=250, decay=0.8, at=2.3)], fx=[rev(0.25, 0.6)])
r("conspiracion_pista", [sfx("heartbeat", rate=1.4, dur=0.8, gain=0.8, fx=[lp(300)]), sfx("noise", dur=0.8, color="pink", at=0.7, gain=0.4, fx=[bp(3000, 1.0), trem(10.0, 0.6)])])
r("dueno_visita", [sfx("knock", count=3, surface="wood", force=0.6, seed=75), drum("triangle", tune=2900, at=0.9, vel=0.6), nota("glockenspiel", "E7", 0.3, at=0.95, vel=0.4, gain=0.4)])
r("furgon_traslado", [sfx("car_engine", rpm=600, cylinders=6, load=0.7, dur=3.8, seed=76, fx=[lp(1200)]), sfx("keys", dur=2.0, shakes=4, seed=76, at=1.0, gain=0.4, fx=[vel_(0.5)])],
  fx=[fade(1.2, 1.5)])
r("llaves_local", [sfx("keys", dur=0.4, shakes=1, seed=77), sfx("click", tone=1400, at=0.5), sfx("solenoid", size=0.4, metal=0.7, seed=77, at=0.6)])
r("orden_acompanantes", [sfx("knock", count=2, surface="metal", force=0.6, seed=78), nota("whistle", "D6", 0.2, at=0.35, vel=0.7)])
r("prestamo_control", [sfx("siren", low=600, high=1300, rate=1.2, dur=0.6, gain=0.6), sfx("police_whistle", blasts=1, dur=0.5, seed=21, at=0.7)])
r("prestamo_sale", [sfx("door"), sfx("door", at=0.3, gain=0.8), sfx("car_engine", rpm=1500, cylinders=4, load=0.6, dur=1.6, seed=79, at=0.6, fx=[fade(0, 1.2), lp(2000)])])
r("prestamo_vuelve", [sfx("car_engine", rpm=1400, cylinders=4, load=0.5, dur=1.5, seed=80, fx=[fade(1.2, 0.2), lp(2000)]), sfx("paper", action="turn", seed=80, at=1.6),
                      sfx("paper", action="turn", seed=81, at=1.75)])
r("prot_cierre", [sfx("roller_shutter", dur=1.4, direction="down", seed=81)])
r("prot_queja", [sfx("crowd", mood="murmur", size=0.3, dur=1.6, lang="es", seed=41, fx=[fade(1.2, 0.2)])])
r("prot_revuelta", [sfx("crowd", mood="boo", size=0.6, dur=2.4, lang="es", seed=42)] + [drum("anvil", tune=450, decay=0.3, at=t, gain=0.5) for t in (0.4, 0.9, 1.5)]
  + [sfx("knock", count=2, surface="metal", force=1.0, seed=82, at=1.1, gain=0.6)])
r("rival_sintonia", [nota("double_bass", "D2", 2.8, vel=0.7, fx=[fade(1.0, 0.5)]), seq("erhu", "D5:0.3 C5:0.3 A4:1.0", at=1.2, vel=0.7)], fx=[trem(5.0, 0.3), rev(0.25, 0.6)])
r("tarea_desmarca", [sfx("switch", state="off", seed=83, fx=[lp(2000)]), nota("glass", "G5", 0.1, at=0.04, vel=0.4)], dur=0.16)
r("tarea_marca", [sfx("switch", state="on", seed=84), nota("glass", "C6", 0.1, at=0.04, vel=0.5)], dur=0.16)
r("tiros_lejanos", [sfx("gunshot", kind="rifle", dist=0.9, seed=s, at=t, gain=g) for s, t, g in ((41, 0.0, 1.0), (42, 0.12, 0.8), (43, 0.24, 0.9), (44, 1.2, 0.7), (45, 1.3, 0.6), (46, 1.45, 0.7))],
  fx=LEJOS + [eco(0.3, 0.3, 0.3)])

# ================================================================== jugar en línea
r("boletin_radio", [seq("bell", "C5:0.2 E5:0.2 G5:0.4", at=1.0, vel=0.6)] + [sfx("typewriter", at=t, gain=0.6) for t in (0.0, 0.08, 0.16, 0.24, 0.32, 0.4, 0.48, 0.56, 0.64, 0.72)],
  fx=[TEL])
r("radio_pirata", [sfx("static", dur=1.1, color="white", gain=0.6, fx=[fade(0, 0.2)]), sfx("sweep_up", start=300, end=2000, dur=1.0, wave="square", gain=0.15),
                   nota("organ", "C4 E4 G4", 0.4, at=1.15, vel=0.6, gain=0.6)], fx=[TEL])
r("social_eco", [drum("taiko", tune=50, fx=[eco(0.35, 0.6, 0.6)]), sfx("wind", dur=2.0, gain=0.3)], fx=[lp(2000)])
r("social_nota", [sfx("paper", action="crumple", dur=0.2, seed=91, gain=0.7), sfx("paper", action="crumple", dur=0.2, seed=92, at=0.3, gain=0.7), sfx("paper", action="turn", seed=93, at=0.5, gain=0.5)])
r("social_trato", [drum("clap", decay=0.15), sfx("coins", count=3, surface="hand", seed=91, at=0.25)])
r("temporada_fin", [sfx("static", dur=0.5, color="pink", gain=0.6), seq("vibraphone", "E5:0.15 B4:0.5", at=0.6, vel=0.6)])

# ================================================================== juegos de mesa, karaoke y torneos
r("abucheos", [sfx("crowd", mood="boo", size=0.5, dur=2.0, lang="es", seed=51), nota("whistle", "B6", 0.5, at=1.3, vel=0.8, gain=0.5)], fx=[rev(0.15, 0.4)])
r("ajedrez_captura", [drum("woodblock", tune=700), drum("woodblock", tune=650, at=0.08, vel=0.8), sfx("noise", dur=0.3, color="pink", at=0.2, gain=0.3, fx=[bp(1500, 1.0)])])
r("ajedrez_jaque", [nota("tubular_bell", "C5", 0.4, vel=0.6, decay=1.0), nota("tubular_bell", "G5", 0.6, at=0.35, vel=0.6, decay=1.2)], fx=[rev(0.15, 0.4)])
r("ajedrez_mueve", [drum("woodblock", tune=500)], fx=[lp(2000)])
r("aplausos", [sfx("applause", size=0.45, dur=2.6, seed=31), nota("whistle", "C7", 0.3, at=0.6, vel=0.7, gain=0.3)], fx=[rev(0.1, 0.3)])
r("karaoke_base_1", [con(seq("guitar", " ".join(f"{c}:.75 {c}:.75 {c}:.5" for c in ("[A3,C4,E4,A4]", "[G3,B3,D4,G4]", "[F3,A3,C4,F4]", "[E3,G#3,B3,E4]")), vel=0.8, gain=0.6), strum=0.025),
                     seq("finger_bass", "A2:1 E2:1 G2:1 D2:1 F2:1 C3:1 E2:1 B1:1", vel=0.8, gain=0.8),
                     ritmo("clap", "x--x--x-x--x--x-", bars=2, gain=0.5), ritmo("cajon", "x-------x-x-----", bars=2, gain=0.7)],
  fx=[rev(0.12, 0.4)], loop="fold", bpm=100, beats=8)
r("karaoke_base_2", [seq("epiano", "[C4,E4,G4]:2 [A3,C4,E4]:2 [F3,A3,C4]:2 [G3,B3,D4]:2", vel=0.6, gain=0.5), nota("warm_pad", "C4 G4", 8, vel=0.4, gain=0.3),
                     seq("finger_bass", "C2:2 A1:2 F1:2 G1:2", vel=0.7, gain=0.8), ritmo("snap", "----x-------x---", bars=2, gain=0.5)],
  fx=[rev(0.2, 0.5)], loop="fold", bpm=75.95, beats=8)
r("karaoke_base_3", [ritmo("kick", "x-------x-x-----", bars=2), ritmo("snare", "----x-------x---", bars=2, gain=0.7), ritmo("hihat", "x-x-x-x-x-x-x-x-", bars=2, gain=0.3),
                     seq("electric_guitar", " ".join(["[A2,E3]:.5"] * 8 + ["[D3,A3]:.5"] * 4 + ["[E3,B3]:.5"] * 4), vel=0.9, gain=0.3, fx=[{"type": "distortion", "drive": 8.0}]),
                     seq("finger_bass", " ".join(["A1:.5"] * 8 + ["D2:.5"] * 4 + ["E2:.5"] * 4), vel=0.8, gain=0.8)],
  fx=[rev(0.1, 0.3)], loop="fold", bpm=125.98, beats=8)
r("karaoke_izq", [nota("bell", "A4", 0.3, vel=0.7, decay=0.6)])
r("karaoke_centro", [nota("bell", "E5", 0.3, vel=0.7, decay=0.6)])
r("karaoke_der", [nota("bell", "B5", 0.3, vel=0.7, decay=0.6)])
r("karaoke_fallo", [sfx("sweep_down", start=330, end=180, dur=0.28, wave="saw", gain=0.5), sfx("sweep_down", start=347, end=190, dur=0.28, wave="saw", gain=0.5)], fx=[lp(2500)])
r("mesa_barajar", [sfx("card", action="shuffle", seed=51), drum("woodblock", tune=600, at=1.1, vel=0.5, fx=[lp(2500)])])
r("mesa_cante", [sfx("card", action="flip", seed=52), sfx("card", action="flip", seed=53, at=0.15), seq("guitar", "E4:0.12 B4:0.3", at=0.35, vel=0.8)])
r("mesa_carta", [sfx("card", action="deal", seed=54)], dur=0.3)
r("mesa_dado", [rep(drum("shaker", decay=0.08, gain=0.5), 4, 0.08), sfx("dice", count=1, seed=55, at=0.4)])
r("mesa_repartir", [sfx("card", action="deal", seed=56 + i, at=i * 0.22, gain=0.8) for i in range(5)])
r("mus_ordago", [drum("stomp", tune=60), nota("glass", "A6", 0.4, at=0.05, vel=0.4, gain=0.3), nota("glass", "D6", 0.4, at=0.08, vel=0.4, gain=0.3),
                 nota("piano", "D2 A2 D3 F3", 1.0, at=0.25, vel=0.8)], fx=[rev(0.15, 0.4)])
r("parchis_avanza", [sfx("steel_ball", surface="plastic", force=0.3, seed=60 + i, at=i * 0.12, gain=0.8) for i in range(4)])
r("parchis_casa", [sfx("steel_ball", surface="plastic", force=0.6, seed=65), seq("toy_piano", "C5:0.08 E5:0.08 G5:0.08 C6:0.4", at=0.15, vel=0.6)])
r("parchis_come", [sfx("steel_ball", surface="plastic", force=1.0, seed=66), sfx("bounce", ball="ping", bounces=5, seed=66, at=0.15, gain=0.6, fx=[fade(0, 0.4)])])
r("torneo_anuncio", [drum("tom", tune=140, at=i * 0.06, vel=0.5 + i * 0.07, gain=0.6) for i in range(6)] + [seq("trumpet", "E5:0.12 G5:0.12 B5:0.6", at=0.4, vel=0.8, mute=0.6)],
  fx=[rev(0.2, 0.5)])

# ================================================================== pesca, casino, feria y deportes
r("basura_bolsa", [sfx("paper", action="crumple", dur=0.4, seed=61, fx=[hp(1500)]), drum("kick", tune=90, decay=0.1, at=0.3, gain=0.4)])
r("basura_chatarra", [sfx("noise", dur=0.6, color="pink", gain=0.5, fx=[bp(1200, 1.5)]), sfx("steel_ball", surface="metal", force=0.8, seed=61, at=0.3),
                      sfx("bubble", freq=300, at=0.7), sfx("bubble", freq=420, at=0.9), sfx("bubble", freq=260, at=1.1)], fx=[lp(3000)])
r("basura_contenedor", [sfx("creak", dur=0.3, pitch=1.5, seed=61, gain=0.5), sfx("hit", dur=0.15, tone=150, crunch=0.4, at=0.4), sfx("paper", action="crumple", dur=0.2, seed=62, at=0.45, gain=0.4),
                        sfx("steel_ball", surface="plastic", force=1.0, seed=62, at=1.0), drum("kick", tune=80, decay=0.15, at=1.0, gain=0.5)])
r("basura_flota", [sfx("bubble", freq=350), sfx("water_drip", pitch=0.8, seed=63, at=0.05, gain=0.6)])
r("basura_sacar", [sfx("splash", size=0.3, seed=63)] + [sfx("water_drip", pitch=p, seed=64 + i, at=0.35 + i * 0.12, gain=0.5) for i, p in enumerate((1.3, 1.0, 1.5, 0.9))])
r("billar_tacada", [sfx("steel_ball", surface="wood", force=0.5, seed=65), sfx("steel_ball", surface="plastic", force=0.9, seed=66, at=0.08)], dur=0.3)
r("billar_tronera", [sfx("ball_roll", speed=0.6, dur=0.5, seed=67), sfx("steel_ball", surface="wood", force=0.8, seed=67, at=0.55), drum("kick", tune=100, decay=0.1, at=0.55, gain=0.4)])
r("bolos_pleno", [sfx("steel_ball", surface="wood", force=1.0 - i * 0.1, seed=70 + i, at=t) for i, t in enumerate((0.0, 0.04, 0.09, 0.15, 0.22, 0.3, 0.4, 0.5))]
  + [sfx("hit", dur=0.2, tone=120, crunch=0.3, gain=0.5)])
r("bolos_rodar", [sfx("ball_roll", speed=0.3, dur=1.3, seed=71, fx=[lp(1000)]), sfx("noise", dur=1.3, color="brown", gain=0.5)], fx=[fade(0.2, 0.2)])
r("caballos_galope", [drum("frame_drum", stroke="tap", tune=t, at=a + b, gain=g, fx=[lp(2500)])
                      for a in (0.0, 0.39, 0.78) for b, t, g in ((0.0, 110, 0.9), (0.07, 120, 0.7), (0.14, 100, 1.0))]
  + [drum("frame_drum", stroke="tap", tune=130, at=a + 0.2, gain=0.4, fx=[lp(2000)]) for a in (0.0, 0.39, 0.78)], dur=1.18, loop=0.02)
r("cartas", [sfx("card", action="flip", seed=72), sfx("card", action="flip", seed=73, at=0.12, gain=0.8)])
r("caza_crujido", [drum("rainstick", dur=0.35, density=150, seed=5), sfx("cloth", dur=0.2, weight=0.1, seed=74, gain=0.4)])
r("caza_huye", [sfx("footfall", surface="grass", steps=6, pace=0.15, weight=0.6, seed=75), sfx("cloth", dur=0.6, weight=0.2, seed=75, gain=0.4)], fx=[fade(0, 0.5)])
r("caza_pasos", [sfx("footfall", surface="grass", steps=2, pace=0.45, weight=1.0, seed=76), sfx("cloth", dur=0.8, weight=0.2, seed=76, gain=0.4, fx=[hp(1500)])])
r("caza_reclamo", [sfx("quack", quacks=2, seed=3)])
r("dardo", [sfx("whoosh", dur=0.15, low=1000, high=4000, gain=0.6), sfx("knock", count=1, surface="wood", force=0.8, seed=77, at=0.15)])
r("fichas", [sfx("chips", action="stack", count=4, seed=78)])
r("golf_golpe", [sfx("whoosh", dur=0.2, low=300, high=2500, gain=0.6), sfx("steel_ball", surface="plastic", force=1.0, seed=79, at=0.15), sfx("click", tone=2500, at=0.15, gain=0.5)])
r("golf_hoyo", [sfx("steel_ball", surface="plastic", force=f, seed=80 + i, at=t, gain=f) for i, (t, f) in enumerate(((0.0, 0.6), (0.1, 0.4), (0.17, 0.25)))], fx=[lp(3000)])
r("hipodromo_salida", [nota("bell", "E5", 0.25, at=t, vel=0.8, decay=0.4) for t in (0.0, 0.12, 0.24, 0.36)] + [drum("anvil", tune=300, decay=0.3, at=0.55, gain=0.6)])
r("pulso_mesa", [drum("stomp", tune=70), nota("glass", "D6", 0.5, at=0.05, vel=0.4, gain=0.3), nota("glass", "F6", 0.5, at=0.07, vel=0.4, gain=0.25)])
r("pulso_ritmo", [drum("frame_drum", stroke="bass", tune=90)], dur=0.14)
r("punteria_centro", [drum("rim"), drum("rim", at=0.06, vel=0.8)], dur=0.14)
r("punteria_tono", [sfx("beep", freq=900, dur=0.06, wave="square")], fx=[lp(3000)], dur=0.07)
r("silbato", [sfx("police_whistle", blasts=3, dur=0.15, seed=9)])
r("tenis_bote", [drum("bongo", tune=300)], fx=[lp(2000)], dur=0.12)
r("tenis_golpe", [drum("conga", tune=500, slap=1.0)], dur=0.12)

# ================================================================== iglesias, misa, fiestas y bodas
r("anillos", [drum("finger_cymbals", tune=4000, vel=0.5), drum("finger_cymbals", tune=3800, at=0.15, vel=0.4), seq("music_box", "E6:0.2 G#6:0.2 B6:1.4", at=0.5, vel=0.6)],
  fx=[rev(0.2, 0.5)])
r("boda_arroz", [drum("rainstick", dur=2.5, density=500, seed=6), sfx("applause", size=0.4, dur=2.5, seed=32, at=0.3), voz("vivan", lang="es", voice="female", at=1.8)], fx=[rev(0.15, 0.4)])
r("campanas_misa", [nota("bell", "C5" if i % 2 == 0 else "G4", 1.2, at=i, vel=0.7, decay=2.5) for i in range(10)], fx=[rev(0.3, 0.8)], loop="fold", bpm=96.77, beats=10)
r("campanilla", [drum("windchimes", dur=0.5, density=40.0, tune=2600, seed=s, at=t) for s, t in ((1, 0.0), (2, 0.8), (3, 1.6))], fx=[rev(0.3, 0.7)])
r("canto_asamblea", [seq("choir", "D4:1 E4:1 F#4:1 G4:1 F#4:1 E4:1 D4:2", vel=0.7, vowel="o"), seq("choir", "D4:1 E4:1 F#4:1 G4:1 F#4:1 E4:1 D4:2", at=0.12, vel=0.5, gain=0.6, vowel="a"),
                     seq("choir", "A3:1 B3:1 A3:1 B3:1 A3:1 G3:1 F#3:2", vel=0.5, gain=0.5, vowel="o")], fx=[rev(0.4, 0.85)], loop="fold", bpm=80, beats=8)
r("cepillo_monedas", [sfx("coins", count=5, surface="wood", seed=11)], fx=[rev(0.15, 0.4)])
r("confesionario", [sfx("creak", dur=0.4, pitch=1.2, seed=81), sfx("knock", count=1, surface="wood", force=0.3, seed=81, at=0.4), sfx("noise", dur=0.3, color="pink", at=0.6, gain=0.4, fx=[bp(2000, 1.0)]),
                    sfx("cloth", dur=0.3, weight=0.6, seed=81, at=1.0), sfx("footfall", surface="wood", weight=0.3, seed=81, at=1.1)], fx=[rev(0.25, 0.6)])
r("fiesta_barcos", [sfx("waves", dur=8.0, size=0.2, period=4.0, seed=41, gain=0.5), sfx("foghorn", dur=1.5, freq=140, seed=41, at=0.5, gain=0.6),
                    sfx("foghorn", dur=1.2, freq=180, seed=42, at=2.6, gain=0.5), sfx("foghorn", dur=1.6, freq=120, seed=43, at=4.8, gain=0.6)], fx=LEJOS, dur=7.7, loop=0.3)
r("fiesta_carnaval", [ritmo("kick", "x---x---x---x---", bars=4), ritmo("snare", "--x---x---x-x-x-", bars=4, gain=0.5),
                      seq("trumpet", "C5:.5 E5:.5 G5:1 E5:.5 G5:.5 A5:1 G5:.5 F5:.5 E5:.5 D5:.5 C5:2 E5:.5 G5:.5 C6:1 B5:.5 A5:.5 G5:1 F5:.5 E5:.5 D5:.5 E5:.5 C5:2", vel=0.8, gain=0.6),
                      seq("trombone", "C3:1 G3:1 C3:1 G3:1 F3:1 C3:1 G3:1 C3:1 C3:1 G3:1 F3:1 C3:1 G3:1 G3:1 C3:2", vel=0.7, gain=0.5),
                      sfx("crowd", mood="cheer", size=0.4, dur=8.2, lang="es", seed=43, gain=0.25)], fx=[rev(0.15, 0.5)], loop="fold", bpm=123, beats=16)
r("fiesta_cohetes", [sfx("sweep_up", start=600, end=2500, dur=0.9, wave="sine", gain=0.4), sfx("whoosh", dur=0.9, low=300, high=3000, gain=0.5),
                     sfx("explosion", dur=0.8, boom=0.4, at=1.0), sfx("fire", dur=0.8, crackle=1.0, seed=44, at=1.2, gain=0.6, fx=[hp(1500)])], fx=[rev(0.25, 0.7)])
r("fiesta_feria", [seq("organ", " ".join(["C3:1 [E4,G4]:1 [E4,G4]:1", "G2:1 [D4,F4]:1 [D4,F4]:1", "C3:1 [E4,G4]:1 [E4,G4]:1", "F2:1 [C4,F4]:1 [C4,F4]:1",
                                                    "G2:1 [D4,F4]:1 [D4,F4]:1", "C3:1 [E4,G4]:1 [E4,G4]:1"]), vel=0.6, gain=0.5),
                   seq("glockenspiel", "G5:2 E6:1 D6:2 B5:1 C6:2 G5:1 A5:2 F6:1 D6:2 B5:1 C6:3", vel=0.6, gain=0.5),
                   sfx("crowd", mood="murmur", size=0.5, dur=7.3, lang="es", seed=44, gain=0.35)], fx=[rev(0.15, 0.4)], loop="fold", bpm=154.3, beats=18)
r("fiesta_hogueras", [sfx("fire", dur=8.0, crackle=0.9, seed=45), sfx("crowd", mood="murmur", size=0.5, dur=8.0, lang="es", seed=45, gain=0.3)], dur=7.7, loop=0.3)
r("fiesta_nochevieja", [nota("tubular_bell", "E5" if i % 2 == 0 else "C5", 0.5, at=i * 0.4, vel=0.5) for i in range(4)]
  + [nota("tubular_bell", "G4", 0.8, at=2.6 + i * 0.8, vel=0.8) for i in range(12)]
  + [sfx("crowd", mood="cheer", size=0.8, dur=1.5, lang="es", seed=46, at=11.6)], fx=[rev(0.3, 0.8)])
r("fiesta_verbena", [seq("accordion", "A4:1 B4:.5 C5:.5 D5:1 E5:1 F5:.5 E5:.5 D5:.5 C5:.5 B4:2 G#4:1 A4:.5 B4:.5 C5:1 B4:1 A4:4", vel=0.7, gain=0.6),
                     seq("tuba", "A2:1 E2:1 A2:1 E2:1 D2:1 A2:1 E2:1 B1:1 E2:1 B1:1 E2:1 B1:1 A2:1 E2:1 A2:2", vel=0.7, gain=0.6),
                     ritmo("kick", "x-------x-------", bars=4, gain=0.8), ritmo("snare", "----x-------x---", bars=4, gain=0.4),
                     sfx("crowd", mood="murmur", size=0.5, dur=8.2, lang="es", seed=47, gain=0.3)], fx=[rev(0.15, 0.4)], loop="fold", bpm=123, beats=16)
r("nave_iglesia", [sfx("noise", dur=8.1, color="brown", gain=0.25, fx=[lp(400)]), sfx("noise", dur=0.15, color="pink", at=2.5, gain=0.25, fx=[bp(700, 1.0)]),
                   sfx("creak", dur=0.6, pitch=0.8, seed=82, at=4.5, gain=0.3), sfx("footfall", surface="concrete", steps=2, pace=0.6, weight=0.4, seed=82, at=6.0, gain=0.3)],
  fx=[rev(0.5, 0.9)], dur=7.8, loop=0.3)
r("organo", [seq("church_organ", "[C3,E3,G3,C4]:2 [F3,A3,C4,F4]:2 [G3,B3,D4,G4]:1.5 [C3,E3,G3,C4]:2", vel=0.7)], fx=[rev(0.45, 0.9)])
r("pasos_nave", [sfx("footfall", surface="concrete", steps=5, pace=0.55, weight=0.5, seed=83)], fx=[rev(0.4, 0.9)])
r("procesion_banda", [seq("trumpet", "D5:1 C5:.5 Bb4:.5 A4:2 G4:1 A4:.5 Bb4:.5 A4:2", vel=0.7, gain=0.6), seq("trombone", "F4:1 E4:.5 D4:.5 C#4:2 Bb3:1 C#4:1 D4:2", vel=0.6, gain=0.4),
                      seq("tuba", "D2:2 A1:2 G1:2 D2:2", vel=0.7, gain=0.6), ritmo("taiko", "x---------------", bars=2, gain=0.6),
                      ritmo("snare", "x-x-xxx-----x-x-", bars=2, gain=0.3)], fx=[rev(0.25, 0.7)], loop="fold", bpm=61, beats=8)
r("puerta_iglesia", [sfx("creak", dur=1.6, pitch=0.5, seed=84), drum("taiko", tune=50, at=1.7), sfx("door", at=1.7, gain=0.7)], fx=[rev(0.35, 0.8)])
r("rezo_murmullo", [sfx("crowd", mood="murmur", size=0.9, dur=4.1, lang="es", seed=48, fx=[lp(800)]), nota("choir", "D3", 4.1, vel=0.3, gain=0.15, vowel="u")],
  fx=[rev(0.5, 0.9)], dur=3.8, loop=0.3)
r("toque_difuntos", [nota("bell", "D3", 3.5, vel=0.8, decay=4.0), nota("bell", "D3", 3.5, at=3.7, vel=0.75, decay=4.0)], fx=[rev(0.4, 0.9)])
r("vela_encender", [sfx("noise", dur=0.15, color="pink", fx=[bp(3000, 1.0)]), sfx("whoosh", dur=0.3, low=200, high=1500, at=0.15, gain=0.5),
                    sfx("fire", dur=1.0, crackle=0.1, seed=85, at=0.3, gain=0.5, fx=[lp(1000)])])

# ================================================================== estadio, teatro, universidad, biblioteca y política
r("afinar_orquesta", [nota("oboe", "A4", 1.5, vel=0.7), nota("violin", "A4 A5", 3.0, at=1.3, vel=0.5), nota("cello", "A2 A3", 3.0, at=1.4, vel=0.5),
                      nota("french_horn", "A3", 2.5, at=1.6, vel=0.4), nota("flute", "A5", 2.0, at=1.8, vel=0.4), seq("clarinet", "E4:0.3 A4:0.3 C5:0.3 E5:0.6", at=2.2, vel=0.4)],
  fx=[vib(5.5, 0.2), rev(0.35, 0.8)])
r("aplausos_teatro", [sfx("applause", size=0.85, dur=4.0, seed=33), sfx("crowd", mood="cheer", size=0.3, dur=2.0, lang="es", seed=49, at=1.0, gain=0.2)], fx=[rev(0.3, 0.8)])
r("audiolibro", [sfx("click", tone=1500), seq("glockenspiel", "A6:0.25 E7:0.6", at=0.2, vel=0.5)], fx=[rev(0.15, 0.4)])
r("aula_clase", [sfx("crowd", mood="murmur", size=0.1, dur=8.1, lang="es", seed=50, gain=0.3, fx=[hp(400)]), sfx("creak", dur=0.4, pitch=1.5, seed=86, at=3.0, gain=0.4),
                 sfx("creak", dur=0.3, pitch=1.8, seed=87, at=6.0, gain=0.35), sfx("noise", dur=0.15, color="pink", at=5.5, gain=0.3, fx=[bp(800, 1.0)])]
  + [sfx("click", tone=2500, at=t, gain=0.4) for t in (1.0, 1.1, 4.2, 6.6, 6.7)] + [voz("página diez", lang="es", voice="female", at=2.0, gain=0.4), voz("bien", lang="es", voice="female", at=5.0, gain=0.35)],
  fx=[rev(0.12, 0.3)], dur=7.8, loop=0.3)
r("balon_poste", [sfx("punch", dur=0.1), drum("anvil", tune=350, decay=1.0, gain=0.8)], fx=[rev(0.15, 0.6)])
r("biblioteca_sala", [sfx("noise", dur=9.1, color="brown", gain=0.15, fx=[lp(300)]), sfx("paper", action="turn", seed=87, at=1.5, gain=0.3), sfx("creak", dur=0.4, pitch=1.2, seed=87, at=4.0, gain=0.2),
                      sfx("footfall", surface="wood", steps=3, pace=0.6, weight=0.3, seed=87, at=5.8, gain=0.2, fx=LEJOS), sfx("noise", dur=0.12, color="pink", at=7.6, gain=0.15, fx=[bp(600, 1.0)])],
  fx=[rev(0.2, 0.6)], dur=8.8, loop=0.3)
r("concierto_pop", [ritmo("kick", "x---x---x---x---", bars=2), ritmo("clap", "----x-------x---", bars=2, gain=0.6), ritmo("hihat", "--x---x---x---x-", bars=2, gain=0.3),
                    seq("piano", "[C4,E4,G4]:1 [C4,E4,G4]:1 [A3,C4,E4]:1 [A3,C4,E4]:1 [F3,A3,C4]:1 [F3,A3,C4]:1 [G3,B3,D4]:1 [G3,B3,D4]:1", vel=0.6, gain=0.45),
                    seq("soft_lead", "E5:.5 G5:.5 A5:1 G5:.5 E5:.5 C5:1 D5:.5 E5:.5 F5:.5 E5:.5 D5:2", vel=0.7, gain=0.6),
                    seq("finger_bass", "C2:1 C2:1 A1:1 A1:1 F1:1 F1:1 G1:1 G1:1", vel=0.8, gain=0.8)], fx=[rev(0.2, 0.6)], loop="fold", bpm=120, beats=8)
r("concierto_rock", [ritmo("kick", "x---x-x-x---x-x-", bars=2), ritmo("snare", "----x-------x---", bars=2, gain=0.7), ritmo("ride", "x-x-x-x-x-x-x-x-", bars=2, gain=0.25),
                     seq("dist_guitar", "E4:.5 G4:.5 A4:1 E4:.5 G4:.5 B4:.5 A4:1.5 E4:.5 G4:.5 A4:1 G4:.5 E4:1.5", vel=0.8, gain=0.35),
                     seq("finger_bass", " ".join(["E2:.5"] * 16), vel=0.8, gain=0.7), sfx("crowd", mood="cheer", size=0.8, dur=4.3, lang="es", seed=51, gain=0.15)],
  fx=[rev(0.3, 0.8)], loop="fold", bpm=120, beats=8)
r("estadio_canticos", [voz("a tle ti co", lang="es", voice="male", rate=0.7, at=0.2, gain=0.6), voz("a tle ti co", lang="es", voice="female", rate=0.7, at=0.25, gain=0.4),
                       voz("a tle ti co", lang="es", voice="male", rate=0.7, pitch=100, at=0.22, gain=0.5),
                       voz("a tle ti co", lang="es", voice="male", rate=0.7, at=2.2, gain=0.6), voz("a tle ti co", lang="es", voice="female", rate=0.7, at=2.25, gain=0.4),
                       voz("a tle ti co", lang="es", voice="male", rate=0.7, pitch=100, at=2.22, gain=0.5),
                       sfx("crowd", mood="cheer", size=1.0, dur=4.2, lang="es", seed=52, gain=0.3)]
  + [drum("taiko", tune=60, at=t, gain=0.6) for t in (0.2, 0.5, 0.8, 1.1, 2.2, 2.5, 2.8, 3.1)], fx=[rev(0.35, 0.9)])
r("estadio_gol", [sfx("crowd", mood="cheer", size=1.0, dur=3.4, lang="es", seed=53), drum("taiko", tune=60, gain=0.7), drum("taiko", tune=60, at=0.4, gain=0.7),
                  sfx("car_horn", dur=1.0, honks=1, freq=300, seed=53, at=0.8, gain=0.4)], fx=[rev(0.3, 0.9)])
r("estadio_ocasion", [sfx("crowd", mood="cheer", size=1.0, dur=1.5, lang="es", seed=54, gain=0.6, fx=[fade(0.4, 0.2)]), nota("choir", "C4 E4", 1.3, vel=0.6, vowel="u", fx=[fade(0.3, 0.15)])],
  fx=[rev(0.3, 0.9)], dur=1.8)
r("estadio_pitos", [sfx("crowd", mood="boo", size=0.8, dur=2.5, lang="es", seed=55)]
  + [nota("whistle", n, 0.4, at=t, vel=0.8, gain=0.3) for n, t in (("C7", 0.2), ("B6", 0.5), ("C7", 0.9), ("A6", 1.3), ("C7", 1.7))], fx=[rev(0.3, 0.9)])
r("estadio_publico", [sfx("crowd", mood="cheer", size=1.0, dur=8.1, lang="es", seed=56, gain=0.5), sfx("crowd", mood="murmur", size=1.0, dur=8.1, lang="es", seed=57, gain=0.5, fx=[lp(1500)])]
  + [drum("taiko", tune=60, at=t, gain=0.5) for t in (1.0, 1.5, 2.0, 2.5, 5.0, 5.5, 6.0)], fx=[rev(0.3, 0.9)], dur=7.8, loop=0.3)
r("examen_aprobado", [seq("recorder", "D5:0.1 F#5:0.1 A5:0.1 D6:0.5", vel=0.7)], fx=[rev(0.15, 0.4)])
r("examen_suspenso", [seq("bassoon", "D4:0.25 A3:0.7", vel=0.6)], fx=[rev(0.15, 0.4)])
r("flamenco_palmas", [con(seq("guitar", "[A3,C4,E4,A4]:3 [G3,B3,D4,G4]:3 [F3,A3,C4,F4]:3 [E3,G#3,B3,E4]:3", vel=0.9, gain=0.6), strum=0.04),
                      ritmo("clap", "XxxXxxXxXxXx", step=1, gain=0.6), ritmo("cajon", "x-----x-x---", step=1, gain=0.7)],
  fx=[rev(0.15, 0.4)], loop="fold", bpm=171.43, beats=12)
r("graduacion", [seq("brass", "C4:0.2 G4:0.2 C5:0.2 E5:0.3 G5:0.3 C6:1.0", vel=0.8), nota("french_horn", "C3 G3 C4", 1.6, at=0.6, vel=0.6, gain=0.5),
                 sfx("applause", size=0.7, dur=2.5, seed=34, at=2.3)], fx=[rev(0.3, 0.8)])
r("megafonia_estadio", [seq("vibraphone", "G5:0.4 C5:0.8", vel=0.7)], fx=[TEL, eco(0.3, 0.4, 0.4), rev(0.3, 0.9)])
r("musica_clasica", [seq("violin", "E5:0.5 D5:0.25 C5:0.25 B4:0.5 C5:0.5 D5:1.0 G4:0.5 A4:0.5 B4:0.5 C5:1.0", vel=0.6),
                     seq("strings", "[C4,E4,G4]:1.5 [G3,B3,D4]:1.5 [A3,C4,E4]:1.0 [F3,A3,C4]:1.5", vel=0.5, gain=0.5), seq("cello", "C3:1.5 G2:1.5 A2:1.0 F2:1.5", vel=0.5, gain=0.5)],
  fx=[rev(0.35, 0.8)])
r("opera_aria", [nota("choir", "A5", 4.5, vel=0.8, vowel="a", fx=[vib(5.5, 0.5)]), nota("strings", "D4 F#4 A4 D5", 5.0, vel=0.5, gain=0.5), nota("cello", "D3", 5.0, vel=0.5, gain=0.4)],
  fx=[rev(0.35, 0.85)])
r("pasar_pagina", [sfx("paper", action="turn", seed=30)])
r("po_chantaje", [sfx("paper", action="turn", seed=31, gain=0.6), seq("cello", "[D3,G#3]:0.3 [C3,F#3]:0.5", at=0.3, vel=0.7)])
r("po_favor", [sfx("stamp", seed=31), seq("marimba", "F5:0.08 C6:0.25", at=0.2, vel=0.6)])
r("po_mazo", [drum("woodblock", tune=400), drum("woodblock", tune=400, at=0.35)], fx=[rev(0.4, 0.8)])
r("po_recuento", [sfx("crowd", mood="murmur", size=0.4, dur=0.8, lang="es", seed=58, gain=0.5), sfx("paper", action="crumple", dur=0.3, seed=32, at=0.2, gain=0.4),
                  seq("glockenspiel", "C6:0.1 E6:0.1 G6:0.4", at=0.8, vel=0.5)])
r("po_secreto", [sfx("noise", dur=0.4, color="pink", gain=0.4, fx=[bp(2500, 1.0)]), seq("piano", "E3:0.3 F3:0.5", at=0.35, vel=0.6)])
r("publico_sala", [sfx("crowd", mood="murmur", size=0.3, dur=8.1, lang="es", seed=59, gain=0.5, fx=[muf(0.4)])]
  + [sfx("noise", dur=0.15, color="pink", at=t, gain=0.35, fx=[bp(700, 1.0)]) for t in (1.2, 2.0, 5.1, 6.3)]
  + [sfx("paper", action="turn", seed=33, at=4.5, gain=0.4), sfx("creak", dur=0.5, pitch=0.9, seed=33, at=3.2, gain=0.3)], fx=[rev(0.35, 0.85)], dur=7.8, loop=0.3)
r("risas_publico", [voz("ja ja ja ja", lang="es", voice=v, rate=rt, at=t, gain=g) for v, rt, t, g in (("male", 1.3, 0.0, 0.6), ("female", 1.5, 0.2, 0.5), ("male", 1.1, 0.4, 0.4),
                                                                                                  ("female", 1.2, 0.8, 0.5), ("male", 1.4, 1.2, 0.4))]
  + [sfx("crowd", mood="cheer", size=0.4, dur=3.0, lang="es", seed=60, gain=0.25, fx=[fade(0.3, 1.5)])], fx=[rev(0.3, 0.8)])
r("sello_biblioteca", [sfx("beep", freq=2500, dur=0.1, wave="square", gain=0.5), sfx("stamp", seed=34, at=0.3)])
r("silbato_arbitro", [sfx("police_whistle", blasts=1, dur=0.15, seed=11), sfx("police_whistle", blasts=1, dur=0.15, seed=12, at=0.25), sfx("police_whistle", blasts=1, dur=0.6, seed=13, at=0.5)])
r("telon", [sfx("cloth", dur=2.0, weight=1.0, seed=88), sfx("creak", dur=1.5, pitch=2.0, seed=88, at=0.3, gain=0.3), drum("kick", tune=60, at=2.6)], fx=[rev(0.25, 0.7)])
r("timbre_clase", [sfx("phone_ring", dur=1.3, pattern="single", seed=30, fx=[vel_(0.85)])], fx=[rev(0.2, 0.6)])
r("tiza_pizarra", [sfx("noise", dur=d, color="white", at=t, gain=0.5, fx=[bp(2500, 3.0), trem(40.0, 0.6)]) for t, d in ((0.0, 0.3), (0.4, 0.25), (0.75, 0.35))]
  + [drum("clave", tune=1500, at=1.3, gain=0.6)])
r("urna", [sfx("noise", dur=0.3, color="pink", gain=0.5, fx=[bp(2000, 1.0)]), sfx("knock", count=1, surface="wood", force=0.3, seed=89, at=0.45, fx=[lp(1500)])])

# ================================================================== la mina, el campo, la obra y el ferry
r("aceitunas_manta", [drum("rainstick", dur=1.2, density=400, seed=7, fx=[lp(2000)]), sfx("cloth", dur=0.6, weight=0.6, seed=91, at=0.8, gain=0.5)])
r("alarma_grisu", [sfx("proximity", freq=2800, rate=10.0, dur=1.2, width=0.4)])
r("cabo_amarre", [sfx("whoosh", dur=0.4, low=200, high=1500), drum("frame_drum", stroke="bass", tune=60, at=0.45), sfx("creak", dur=0.6, pitch=0.7, seed=91, at=0.7)])
r("camion_descarga", [sfx("beep", freq=1000, dur=0.25, wave="square", at=t, gain=0.5) for t in (0.0, 0.45, 0.9)]
  + [sfx("air_brake", dur=0.7, seed=91, at=1.3), drum("stomp", tune=70, at=2.1), sfx("knock", count=1, surface="wood", force=1.0, seed=91, at=2.1, gain=0.5), drum("stomp", tune=65, at=2.4)],
  fx=[lp(5000)])
r("crujido_entibado", [sfx("creak", dur=1.8, pitch=0.35, seed=92), sfx("wood_crack", size=0.1, seed=92, at=1.5, gain=0.4)])
r("derrumbe", [sfx("explosion", dur=1.2, boom=0.6), drum("taiko", tune=45), drum("rainstick", dur=1.8, density=250, seed=8, at=0.2, gain=0.8, fx=[lp(2500)]),
               sfx("hit", dur=0.3, tone=80, crunch=0.7, at=0.6, gain=0.5)], fx=[rev(0.25, 0.7)])
r("ferry_bocina", [sfx("foghorn", dur=1.0, freq=130, seed=91), sfx("foghorn", dur=1.2, freq=98, seed=92, at=1.2)], fx=[rev(0.3, 0.8)])
r("ferry_motor", [sfx("car_engine", rpm=300, cylinders=8, load=0.7, pipe=0.02, dur=4.2, seed=91, fx=[lp(600)]), sfx("tone", freq=45, dur=4.2, wave="sine", gain=0.2, fx=[trem(3.0, 0.4)]),
                  sfx("waves", dur=4.2, size=0.15, period=2.0, seed=91, gain=0.3)], dur=3.88, loop=0.3)
r("galeria_mina", [sfx("noise", dur=8.1, color="pink", gain=0.35, fx=[lp(800)])] + [sfx("water_drip", pitch=p, seed=93 + i, at=t, gain=0.5) for i, (t, p) in enumerate(((1.0, 1.0), (3.5, 1.3), (6.0, 0.8)))]
  + [sfx("pickaxe", hits=2, seed=93, at=4.5, gain=0.3, fx=LEJOS)], fx=[rev(0.35, 0.8)], dur=7.8, loop=0.3)
r("hojas_rama", [sfx("cloth", dur=0.7, weight=0.05, seed=94, fx=[hp(2000)]), sfx("wind", dur=0.7, gain=0.3)])
r("hormigonera", [sfx("car_engine", rpm=900, cylinders=1, load=0.3, dur=2.9, seed=95, gain=0.6, fx=[lp(800)]), drum("rainstick", dur=2.9, density=300, seed=9, fx=[trem(1.2, 0.6)])],
  dur=2.6, loop=0.3)
r("jaula_mina", [sfx("cell_door", size=0.4, seed=91, gain=0.6), sfx("creak", dur=2.0, pitch=1.6, seed=96, at=0.6, gain=0.5), sfx("keys", dur=1.2, shakes=4, seed=96, at=0.8, gain=0.3, fx=[vel_(0.4)]),
                 sfx("wind", dur=4.0, gain=0.4)], fx=[rev(0.25, 0.7)])
r("ladrillo_paleta", [sfx("noise", dur=0.4, color="pink", gain=0.5, fx=[bp(1500, 1.0)]), drum("stomp", tune=110, decay=0.1, at=0.5), drum("clave", tune=1200, at=0.8, gain=0.6),
                      drum("clave", tune=1200, at=0.95, gain=0.6)])
r("linde_aviso", [sfx("footfall", surface="gravel", steps=2, pace=0.15, weight=1.0, seed=97), sfx("noise", dur=0.5, color="brown", gain=0.5)])
r("megafonia_ferry", [seq("bell", "A5:0.25 F5:0.25 D5:0.8", vel=0.6, decay=1.0)], fx=[TEL, rev(0.2, 0.6)])
r("olas_casco", [sfx("waves", dur=6.1, size=0.25, period=2.0, seed=92, fx=[lp(1500)]), drum("kick", tune=45, at=0.3, gain=0.9, fx=[lp(300)]), drum("kick", tune=45, at=2.2, gain=0.8, fx=[lp(300)]),
                 drum("kick", tune=45, at=4.1, gain=0.9, fx=[lp(300)])], dur=5.8, loop=0.3)
r("palada_mineral", [sfx("noise", dur=0.35, color="pink", gain=0.5, fx=[bp(1000, 1.0)])] + [sfx("steel_ball", surface="metal", force=0.6, seed=98 + i, at=0.5 + i * 0.06) for i in range(4)]
  + [drum("anvil", tune=200, decay=0.3, at=0.5, gain=0.4)])
r("perforadora", [sfx("impact_wrench", dur=2.2, bursts=1, seed=91, fx=[lp(1500)]), sfx("noise", dur=2.2, color="brown", gain=0.5, fx=[trem(30.0, 0.8, "square")])], dur=1.92, loop=0.3)
r("pico_roca", [sfx("pickaxe", hits=1, seed=5)])
r("rampa_ferry", [sfx("creak", dur=1.5, pitch=0.45, seed=99), drum("anvil", tune=200, decay=0.8, at=1.6), drum("kick808", tune=40, at=1.6, gain=0.6)], fx=[rev(0.2, 0.6)])
r("riego", [sfx("stream", dur=2.5, flow=0.3, seed=92, gain=0.5), sfx("pour", dur=1.5, kind="water", seed=92), sfx("water_drip", pitch=1.2, seed=93, at=1.8, gain=0.6)], fx=[fade(0.2, 0.4)])
r("saco_cargar", [sfx("cloth", dur=0.4, weight=1.0, seed=100), drum("stomp", tune=55, at=0.45), drum("kick", tune=50, at=0.45, gain=0.5, fx=[lp(400)])])
r("surco_tierra", [sfx("tire_roll", dur=4.2, speed=0.1, seed=93, fx=[lp(800)]), sfx("noise", dur=4.2, color="pink", gain=0.3, fx=[bp(400, 1.0)]),
                   drum("rainstick", dur=4.2, density=120, seed=10, gain=0.5)], dur=3.85, loop=0.3)
r("tijera_vendimia", [sfx("click", tone=2000), sfx("noise", dur=0.04, color="white", gain=0.5, fx=[hp(3000)]), sfx("click", tone=2100, at=0.25),
                      sfx("noise", dur=0.04, color="white", at=0.25, gain=0.5, fx=[hp(3000)]), sfx("steel_ball", surface="plastic", force=0.6, seed=101, at=0.55), sfx("cloth", dur=0.2, weight=0.4, seed=101, at=0.55, gain=0.5)])
r("vagoneta", [sfx("ball_roll", speed=0.7, dur=2.2, seed=94)] + [sfx("steel_ball", surface="metal", force=0.7, seed=102 + i, at=t) for i, t in enumerate((0.5, 1.0, 1.5))], fx=[lp(3000)])
r("varear", [sfx("whoosh", dur=0.3, low=400, high=3000), sfx("cloth", dur=0.3, weight=0.2, seed=103, at=0.25), drum("rainstick", dur=0.9, density=250, seed=11, at=0.4)])

# ================================================================== museos y cementerio
r("alarma_museo", [sfx("alarm", freq=1500, freq2=1600, rate=18.0, dur=1.0, wave="square", fx=[lp(3000)]), sfx("alarm", freq=1500, freq2=1600, rate=18.0, dur=1.0, wave="square", at=1.6, fx=[lp(3000)])],
  fx=[rev(0.25, 0.7)])
r("audioguia", [sfx("click", tone=1600), sfx("beep", freq=700, dur=0.12, at=0.1), sfx("beep", freq=1050, dur=0.15, at=0.25)])
r("ballena_canto", [sfx("howl", dur=2.5, pitch=0.35, seed=3), sfx("howl", dur=2.5, pitch=0.3, seed=4, at=2.8)], fx=[{"type": "underwater", "amount": 0.6}, rev(0.5, 0.95)])
r("cementerio", [sfx("wind_howl", dur=10.0, gust=0.1, seed=95, gain=0.6, fx=[lp(1500)]), sfx("birds", dur=2.0, species="coo", seed=95, at=4.0, gain=0.6, fx=LEJOS),
                 sfx("birds", dur=1.5, species="chirp", seed=96, at=8.0, gain=0.3, fx=LEJOS)], dur=9.7, loop=0.3)
r("coche_funebre", [sfx("car_engine", rpm=600, cylinders=8, load=0.2, dur=3.5, seed=96, fx=[lp(1000)]), sfx("tire_roll", dur=3.0, speed=0.1, seed=96, gain=0.4),
                    drum("rainstick", dur=3.0, density=100, seed=12, gain=0.4), sfx("door", at=4.2), sfx("cloth", dur=0.4, weight=0.5, seed=96, at=4.5, gain=0.5)])
r("flores_tumba", [sfx("paper", action="crumple", dur=0.6, seed=97), drum("udu", tune=200, at=1.0, gain=0.6), sfx("cloth", dur=0.3, weight=0.3, seed=97, at=1.05, gain=0.4)])
r("grava_pasos", [sfx("footfall", surface="gravel", steps=4, pace=0.55, weight=0.5, seed=97)])
r("grupo_visita", [sfx("crowd", mood="murmur", size=0.4, dur=6.1, lang="es", seed=61, gain=0.5, fx=[lp(1200)]), sfx("footfall", surface="concrete", steps=8, pace=0.5, weight=0.3, seed=98, gain=0.7)],
  fx=[rev(0.3, 0.8)], dur=5.8, loop=0.3)
r("higrometro", [sfx("beep", freq=3000, dur=0.05, wave="square", gain=0.5), sfx("beep", freq=3000, dur=0.05, wave="square", at=0.1, gain=0.5), sfx("click", tone=2500, at=0.35)], fx=[lp(5000)])
r("inauguracion", [sfx("click", tone=2200), sfx("noise", dur=0.05, color="white", gain=0.4, fx=[hp(3000)]), sfx("click", tone=2300, at=0.15), sfx("noise", dur=0.05, color="white", at=0.15, gain=0.4, fx=[hp(3000)]),
                   sfx("applause", size=0.3, dur=2.4, seed=35, at=0.5)], fx=[rev(0.2, 0.6)])
r("museo_sala", [sfx("noise", dur=8.1, color="pink", gain=0.3, fx=[lp(600)]), sfx("tone", freq=120, dur=8.1, wave="sine", gain=0.03),
                 sfx("footfall", surface="concrete", steps=3, pace=0.6, weight=0.3, seed=99, at=2.0, gain=0.4), sfx("crowd", mood="murmur", size=0.05, dur=1.5, lang="es", seed=62, at=5.0, gain=0.2)],
  fx=[rev(0.4, 0.85)], dur=7.8, loop=0.3)
r("pendulo", [sfx("whoosh", dur=2.0, low=100, high=600, gain=0.6), sfx("whoosh", dur=1.0, low=100, high=500, direction="down", at=1.8, gain=0.4),
              drum("woodblock", tune=500, at=3.0, gain=0.6), sfx("steel_ball", surface="wood", force=0.5, seed=99, at=3.15, gain=0.5)], fx=[rev(0.3, 0.8)])
r("planetario", [nota("warm_pad", "C3 G3 D4", 10.0, vel=0.5, fx=[trem(0.15, 0.4)]), sfx("magic", dur=9.5, density=1.5, freq="C7", gain=0.3)], fx=[rev(0.4, 0.9)], dur=9.7, loop=0.3)
r("tierra_pala", [drum("cajon", stroke="bass", at=t, gain=g, fx=[lp(c)]) for t, g, c in ((0.0, 1.0, 3000), (1.2, 0.8, 1800), (2.4, 0.6, 1000))]
  + [drum("rainstick", dur=0.4, density=300, seed=13 + i, at=t, gain=g, fx=[lp(c)]) for i, (t, g, c) in enumerate(((0.02, 0.8, 3000), (1.22, 0.6, 1800), (2.42, 0.45, 1000)))])
r("vitrina", [sfx("click", tone=1800), nota("glass", "C6", 1.2, at=0.15, vel=0.5, fx=[trem(12.0, 0.4)])])

# ================================================================== el juicio y la cárcel
r("alarma_fuga", [sfx("siren", low=300, high=600, rate=0.2, dur=4.5)], fx=[eco(0.4, 0.4, 0.3), rev(0.5, 0.95)])
r("cancela_prision", [sfx("ball_roll", speed=0.9, dur=1.6, seed=101, gain=0.7), sfx("creak", dur=1.2, pitch=0.6, seed=101, at=0.2, gain=0.4), drum("anvil", tune=220, decay=0.9, at=1.8),
                      sfx("solenoid", size=0.9, metal=0.9, seed=101, at=2.5)], fx=[rev(0.3, 0.7)])
r("carcel_ambiente", [sfx("noise", dur=9.1, color="brown", gain=0.4), sfx("tone", freq=100, dur=9.1, wave="saw", gain=0.03, fx=[lp(300)]), sfx("cell_door", size=0.6, seed=102, at=3.0, gain=0.3, fx=LEJOS),
                      sfx("crowd", mood="murmur", size=0.2, dur=9.1, lang="es", seed=63, gain=0.2, fx=[lp(1200)])], fx=[rev(0.4, 0.8)], dur=8.75, loop=0.3)
r("comedor_carcel", [sfx("crowd", mood="murmur", size=0.7, dur=4.1, lang="es", seed=64, gain=0.7)] + [sfx("steel_ball", surface="metal", force=0.5, seed=104 + i, at=t, gain=0.4)
                     for i, t in enumerate((0.3, 0.9, 1.4, 2.2, 2.6, 3.3))], fx=[rev(0.25, 0.6)], dur=3.8, loop=0.3)
r("locutorio", [sfx("click", tone=1000), sfx("solenoid", size=0.2, metal=0.3, seed=103, at=0.05, gain=0.5), sfx("beep", freq=425, dur=0.2, at=0.4),
                sfx("noise", dur=0.9, color="white", at=0.7, gain=0.1, fx=[lp(3000)])], fx=[TEL])
r("mazo_juez", [drum("log_drum", tune=180), drum("clave", tune=900, gain=0.6), drum("log_drum", tune=180, at=0.4), drum("clave", tune=900, at=0.4, gain=0.6)], fx=[rev(0.15, 0.4)])
r("patio_carcel", [sfx("bounce", ball="basket", bounces=2, seed=104), drum("anvil", tune=150, decay=0.3, at=1.6, gain=0.6), sfx("crowd", mood="murmur", size=0.3, dur=4.7, lang="es", seed=65, gain=0.4),
                   sfx("bounce", ball="basket", bounces=2, seed=105, at=2.8)], fx=[rev(0.15, 0.6)], dur=4.4, loop=0.3)
r("sala_juicio", [sfx("noise", dur=8.1, color="brown", gain=0.2, fx=[lp(400)]), sfx("crowd", mood="murmur", size=0.1, dur=8.1, lang="es", seed=66, gain=0.25, fx=[lp(1500)]),
                  sfx("paper", action="turn", seed=105, at=3.0, gain=0.4), sfx("noise", dur=0.15, color="pink", at=5.0, gain=0.3, fx=[bp(800, 1.0)]), sfx("creak", dur=0.5, pitch=1.0, seed=105, at=6.5, gain=0.3)],
  fx=[rev(0.3, 0.7)], dur=7.8, loop=0.3)
r("taller_carcel", [sfx("click", tone=2000 + i * 100, at=t, gain=0.5) for i, t in enumerate((0.2, 0.6, 1.0, 2.6, 3.0))]
  + [drum("anvil", tune=600, decay=0.3, at=1.5, gain=0.5), drum("anvil", tune=600, decay=0.3, at=1.9, gain=0.5), sfx("tone", freq=150, dur=4.3, wave="saw", gain=0.1, fx=[lp(500)])],
  fx=[rev(0.2, 0.6)], dur=4.0, loop=0.3)
r("timbre_carcel", [sfx("phone_ring", dur=1.3, pattern="single", seed=31, fx=[vel_(0.7)])], fx=[lp(2500), rev(0.4, 0.85)])
r("tunel_fuga", [sfx("noise", dur=1.8, color="pink", gain=0.6, fx=[bp(1200, 1.0), trem(1.5, 0.7)]), sfx("cloth", dur=1.5, weight=0.7, seed=106, gain=0.5), drum("kick", tune=60, at=2.0),
                 sfx("knock", count=1, surface="metal", force=0.5, seed=106, at=2.0, gain=0.5)], fx=[rev(0.2, 0.3)])

# ================================================================== el taller del mecánico
r("aceite_cae", [sfx("pour", dur=2.6, kind="fuel", seed=107, fx=[lp(1500)]), sfx("bubble", freq=250, at=0.8, gain=0.5), sfx("bubble", freq=200, at=1.7, gain=0.5)])
r("averia_arranque", [drum("kick", tune=80, decay=0.15), sfx("solenoid", size=0.6, metal=0.7, seed=107), sfx("sweep_up", start=300, end=1500, dur=0.4, wave="saw", at=0.1, gain=0.4, fx=[lp(3000)]),
                      sfx("tone", freq=1500, dur=1.0, wave="saw", at=0.5, gain=0.3, fx=[lp(3000), fade(0, 0.4)])])
r("averia_bateria", [rep(sfx("click", tone=1500), 30, 0.05)])
r("averia_bielas", [sfx("car_engine", rpm=1200, cylinders=4, load=0.5, dur=3.0, seed=108), rep(drum("anvil", tune=900, decay=0.1, at=0.6, gain=0.5), 12, 0.2)])
r("averia_caja", [sfx("car_engine", rpm=1800, cylinders=4, load=0.6, dur=3.0, seed=109, gain=0.6), sfx("noise", dur=0.9, color="pink", at=1.5, gain=1.0, fx=[bp(1800, 1.0), trem(60.0, 0.9, "square")]),
                  sfx("hit", dur=0.15, tone=200, crunch=1.0, at=1.5, gain=0.5)])
r("averia_correa", [sfx("car_engine", rpm=900, cylinders=4, load=0.3, dur=3.0, seed=110, gain=0.6), sfx("tire_squeal", dur=2.0, pitch=2.2, seed=110, at=0.2, fx=[fade(0, 1.2)])])
r("averia_encendido", [sfx("car_engine", rpm=450, cylinders=3, load=0.2, rough=1.0, dur=3.0, seed=79, gain=0.6, fx=[trem(2.5, 0.6)])] + [sfx("pop", freq=110, at=t) for t in (0.4, 1.3, 1.9, 2.6)])
r("averia_pastillas", [sfx("tire_roll", dur=3.4, speed=0.4, seed=111), sfx("tone", freq=2900, dur=1.4, wave="saw", at=1.6, gain=0.2, fx=[bp(2900, 3.0), trem(30.0, 0.6), fade(0.1, 0.4)])])
r("averia_rodamiento", [sfx("tire_roll", dur=3.4, speed=0.5, seed=112), sfx("sweep_up", start=120, end=400, dur=3.4, wave="sine", gain=0.4, fx=[trem(8.0, 0.4)])])
r("averia_suspension", [sfx("tire_roll", dur=3.4, speed=0.3, seed=113, gain=0.6)] + [drum("kick", tune=50, at=t) for t in (0.6, 1.6, 2.6)]
  + [sfx("keys", dur=0.2, shakes=1, seed=113 + i, at=t + 0.03, gain=0.5) for i, t in enumerate((0.6, 1.6, 2.6))])
r("averia_turbo", [sfx("car_engine", rpm=1500, cylinders=4, load=0.6, dur=3.0, seed=114, gain=0.6), sfx("sweep_up", start=1500, end=4500, dur=2.0, wave="sine", at=0.4, gain=0.3),
                   sfx("noise", dur=0.5, color="white", at=2.6, gain=0.6, fx=[hp(2500)])])
r("carraca", [rep(sfx("click", tone=3200, gain=0.7), 8, 0.05), rep(sfx("click", tone=3000, at=0.7, gain=0.7), 8, 0.05)])
r("chapa_martillo", [drum("anvil", tune=380, decay=1.0, at=t) for t in (0.0, 0.5, 0.9, 1.5)] + [drum("timbale", tune=250, at=t, gain=0.5) for t in (0.0, 0.5, 0.9, 1.5)],
  fx=[rev(0.15, 0.4)])
r("compresor", [sfx("car_engine", rpm=1400, cylinders=1, load=0.4, dur=2.2, seed=115, fx=[fade(0.1, 0.1)]), sfx("noise", dur=0.6, color="white", at=2.3, gain=0.6, fx=[hp(2500), fade(0, 0.4)])])
r("diagnosis_pitido", [sfx("beep", freq=1800, dur=0.1, wave="triangle"), sfx("beep", freq=1800, dur=0.1, wave="triangle", at=0.2), sfx("beep", freq=1800, dur=0.6, wave="triangle", at=0.4)])
r("elevador_taller", [sfx("sweep_up", start=150, end=260, dur=2.6, wave="saw", gain=0.5, fx=[lp(800)]), sfx("tone", freq=50, dur=2.6, wave="sine", gain=0.3),
                      sfx("solenoid", size=0.7, metal=0.6, seed=116, at=2.7)])
r("gato_hidraulico", [sfx("creak", dur=0.3, pitch=1.2, seed=117 + i, at=t) for i, t in enumerate((0.0, 0.5, 1.0, 1.5))]
  + [sfx("noise", dur=0.6, color="white", at=2.0, gain=0.4, fx=[hp(2500)])])
r("grua_cabrestante", [sfx("tone", freq=200, dur=2.8, wave="saw", gain=0.4, fx=[lp(800), trem(12.0, 0.3)]), sfx("keys", dur=2.0, shakes=4, seed=118, at=0.4, gain=0.5, fx=[vel_(0.45)]),
                       drum("anvil", tune=400, decay=0.4, at=2.6)])
r("herramienta_banco", [drum("stomp", tune=120, decay=0.1), sfx("steel_ball", surface="metal", force=0.4, seed=119, at=0.05)])
r("herramienta_guardar", [sfx("keys", dur=0.3, shakes=1, seed=120), sfx("noise", dur=0.25, color="pink", at=0.3, gain=0.4, fx=[bp(2000, 1.0)])])
r("herramienta_suelta", [sfx("car_engine", rpm=800, cylinders=4, load=0.2, dur=2.9, seed=121)] + [sfx("steel_ball", surface="metal", force=0.5, seed=121 + i, at=t, gain=0.5)
                         for i, t in enumerate((0.2, 0.33, 0.8, 1.25, 1.31, 1.9, 2.2))], dur=2.6, loop=0.3)
r("llave_impacto", [sfx("impact_wrench", dur=1.4, bursts=3, seed=122, fx=[vel_(1.2)]), sfx("noise", dur=0.4, color="white", at=1.3, gain=0.5, fx=[hp(3000)])])
r("pinzas_bateria", [sfx("spring", action="pull", tension=0.4, seed=123), sfx("click", tone=1400, at=0.35), sfx("zap", dur=0.1, freq=150, at=0.45, gain=0.6)])
r("pistola_pintura", [sfx("click", tone=1800, at=t, gain=0.4) for t in (0.0, 0.8, 1.6)] + [sfx("noise", dur=0.6, color="white", at=t + 0.02, gain=0.6, fx=[hp(3000)]) for t in (0.0, 0.8, 1.6)])
r("radio_taller", [ritmo("kick", "x-------x-------", bars=4, gain=0.8), ritmo("snare", "----x-------x---", bars=4, gain=0.6),
                   con(seq("steel_guitar", "[G3,B3,D4,G4]:1 [G3,B3,D4,G4]:1 [C4,E4,G4,C5]:1 [C4,E4,G4,C5]:1 [D4,F#4,A4,D5]:1 [D4,F#4,A4,D5]:1 [G3,B3,D4,G4]:2 "
                                       "[G3,B3,D4,G4]:1 [G3,B3,D4,G4]:1 [C4,E4,G4,C5]:1 [C4,E4,G4,C5]:1 [D4,F#4,A4,D5]:1 [C4,E4,G4,C5]:1 [G3,B3,D4,G4]:2", vel=0.7, gain=0.5), strum=0.02),
                   seq("finger_bass", "G2:1 D2:1 C2:1 G2:1 D2:1 A2:1 G2:2 G2:1 D2:1 C2:1 G2:1 D2:1 C2:1 G2:2", vel=0.7, gain=0.8),
                   seq("whistle", "B5:1 D6:.5 B5:.5 C6:1 E6:1 D6:1 C6:.5 A5:.5 B5:2 B5:1 D6:.5 B5:.5 C6:1 E6:1 D6:.5 C6:.5 A5:1 G5:2", vel=0.7, gain=0.6)],
  fx=[{"type": "telephone", "low": 300, "high": 3500, "drive": 2.5}], loop="fold", bpm=113.61, beats=16)
r("ralenti_sano", [sfx("car_engine", rpm=950, cylinders=4, load=0.1, rough=0.02, bright=0.3, dur=2.9, seed=99), sfx("tone", freq=2200, dur=2.9, wave="sine", gain=0.02)], dur=2.6, loop=0.3)
r("taller_aceptado", [seq("xylophone", "C6:0.08 E6:0.08 G6:0.4", vel=0.6)])
r("taller_ambiente", [sfx("noise", dur=9.1, color="brown", gain=0.3), sfx("impact_wrench", dur=0.7, bursts=2, seed=124, at=1.0, gain=0.4, fx=LEJOS),
                      sfx("steel_ball", surface="metal", force=0.8, seed=124, at=3.5, gain=0.5), sfx("car_engine", rpm=1400, cylinders=1, load=0.4, dur=2.0, seed=124, at=5.0, gain=0.3, fx=LEJOS),
                      sfx("crowd", mood="murmur", size=0.05, dur=9.1, lang="es", seed=67, gain=0.2)], fx=[rev(0.2, 0.6)], dur=8.75, loop=0.3)
r("taller_aviso", [sfx("beep", freq=900 if i % 2 == 0 else 1200, dur=0.1, wave="square", at=i * 0.12, gain=0.5) for i in range(6)]
  + [sfx("steel_ball", surface="metal", force=0.7, seed=125, at=1.0)], fx=[TEL])
r("taller_cliente", [sfx("car_engine", rpm=800, cylinders=4, load=0.2, dur=1.6, seed=126, gain=0.7), sfx("car_horn", dur=0.12, honks=2, freq=440, seed=126, at=0.6)])
r("taller_listo", [sfx("keys", dur=0.5, shakes=2, seed=127), seq("bell", "C6:0.15 G6:0.8", at=0.5, vel=0.6)])
r("telefono_taller", [sfx("phone_ring", dur=0.8, pattern="single", seed=50, fx=[vel_(1.3)]), sfx("phone_ring", dur=0.8, pattern="single", seed=51, at=1.2, fx=[vel_(1.3)])], fx=[hp(800), rev(0.25, 0.6)])

# ================================================================== tu imagen, la tele, la consola y el móvil
r("aguja_tatuaje", [sfx("tone", freq=120, dur=1.3, wave="square", gain=0.4, fx=[lp(2000)]), sfx("noise", dur=1.3, color="pink", gain=0.4, fx=[bp(1500, 1.0), trem(60.0, 0.8, "square")])],
  dur=1.0, loop=0.3)
r("bascula", [drum("stomp", tune=80), sfx("spring", action="release", tension=0.2, seed=131, at=0.1, gain=0.4), sfx("beep", freq=2600, dur=0.07, at=0.8, gain=0.5),
              sfx("beep", freq=2600, dur=0.07, at=1.0, gain=0.5)])
r("cambio_protagonista", [sfx("whoosh", dur=0.9, low=200, high=3000), drum("taiko", tune=55, at=0.9)], fx=[rev(0.2, 0.5)])
r("citas_deslizar", [sfx("noise", dur=0.2, color="pink", attack=0.05, fx=[bp(3000, 1.0)])])
r("citas_match", [sfx("heartbeat", rate=1.3, dur=0.6), seq("music_box", "E6:0.12 G6:0.12 C7:0.5", at=0.5, vel=0.6)], fx=[rev(0.15, 0.4)])
r("concurso_acierto", [seq("bell", "E5:0.1 E6:0.3", vel=0.7, decay=0.8)])
r("concurso_fallo", [sfx("tone", freq=98, dur=0.5, wave="square", gain=0.5), sfx("tone", freq=104, dur=0.5, wave="square", gain=0.5)], fx=[lp(1500), fade(0, 0.05)])
r("consola_choque", [sfx("sweep_down", start=900, end=100, dur=0.4, wave="square"), sfx("noise", dur=0.3, color="white", gain=0.3)], fx=[{"type": "bitcrush", "bits": 4, "rate": 8000}])
r("consola_encender", [sfx("powerup", freq="C4", steps=6, step=4, rate=0.06), seq("chip", "[C5,E5,G5]:0.6", at=0.4, vel=0.6)], fx=[{"type": "bitcrush", "bits": 6, "rate": 11025}])
r("consola_nota", [nota("chip", "A5", 0.12, vel=0.7)], dur=0.14)
r("consola_victoria", [seq("chip", "C5:0.1 E5:0.1 G5:0.1 C6:0.1 G5:0.1 C6:0.6", vel=0.7), seq("chiptri", "C3:0.3 G3:0.3 C4:0.6", vel=0.6, gain=0.6)])
r("depilacion_cera", [sfx("cloth", dur=0.5, weight=0.2, seed=131), sfx("paper", action="tear", dur=0.2, seed=131, at=0.8)])
r("laser_tatuaje", [sfx("click", tone=1500, at=t) for t in (0.0, 0.25, 0.5, 0.75, 1.0)] + [sfx("zap", dur=0.03, freq=400, at=t, gain=0.5) for t in (0.0, 0.25, 0.5, 0.75, 1.0)])
r("lima_unas", [sfx("noise", dur=0.2, color="white", at=t, gain=0.5, fx=[bp(4000, 2.0)]) for t in (0.0, 0.25, 0.5, 0.75, 1.0)] + [sfx("click", tone=2500, at=1.45)])
r("maquillaje_brocha", [drum("brush", swish=1.0, dur=0.35, at=t) for t in (0.0, 0.45, 0.9)] + [sfx("solenoid", size=0.1, metal=0.2, thump=0.3, seed=132, at=1.5, gain=0.6)])
r("maquinilla_pelo", [sfx("tone", freq=100, dur=1.6, wave="saw", gain=0.5, fx=[lp(2500)]), sfx("tone", freq=200, dur=1.6, wave="square", gain=0.15, fx=[lp(2500)]),
                      sfx("noise", dur=1.6, color="pink", gain=0.2, fx=[bp(3000, 1.0)])], fx=[fade(0.05, 0.2)])
r("red_notificacion", [sfx("water_drip", pitch=1.5, seed=132), seq("glass", "C6:0.1 G6:0.3", at=0.15, vel=0.6)])
r("red_publicar", [sfx("whoosh", dur=0.4, low=300, high=3000, direction="up"), drum("snap", at=0.45)])
r("tele_concurso", [seq("brass", "C5:0.12 D5:0.12 E5:0.12 G5:0.12 E5:0.12 G5:0.4", vel=0.7), sfx("applause", size=0.3, dur=1.2, seed=36, at=0.9)], fx=[rev(0.15, 0.4)])
r("tele_encender", [sfx("click", tone=1300), sfx("tone", freq=8000, dur=0.6, wave="sine", at=0.05, gain=0.08), sfx("crowd", mood="murmur", size=0.05, dur=0.7, lang="es", seed=68, at=0.4, gain=0.4, fx=[TEL])])
r("tele_noticias", [nota("timpani", "C2", 0.3, at=t, vel=0.7) for t in (0.0, 0.12, 0.24, 0.36)] + [nota("brass", "C4 G4 C5 E5", 1.4, at=0.6, vel=0.8)], fx=[rev(0.2, 0.5)])
r("tele_pelicula", [nota("strings", "C3 G3 C4", 2.0, vel=0.7, fx=[fade(1.5, 0.1)]), nota("timpani", "C2", 0.8, at=2.0, vel=1.0)], fx=[rev(0.3, 0.7)])
r("tijeras_pelo", [sfx("click", tone=2500, at=t) for t in (0.0, 0.18, 0.36, 0.6, 0.78)] + [sfx("noise", dur=0.03, color="white", at=t, gain=0.4, fx=[hp(4000)]) for t in (0.0, 0.18, 0.36, 0.6, 0.78)])

# ================================================================== los trucos
r("extintor", [sfx("solenoid", size=0.5, metal=0.7, seed=133), sfx("noise", dur=1.0, color="white", at=0.05, gain=0.7, fx=[lp(5000), fade(0.02, 0.3)])])
r("fuego_propaga", [sfx("whoosh", dur=0.4, low=100, high=900), sfx("fire", dur=0.9, crackle=0.8, seed=133, at=0.3)])
r("lanzallamas", [sfx("click", tone=1200), sfx("explosion", dur=0.9, boom=0.2, gain=0.7), sfx("fire", dur=0.9, crackle=0.5, seed=134)])
r("mina_armada", [sfx("beep", freq=3200, dur=0.05, wave="sine", at=t) for t in (0.0, 0.12, 0.24)])
r("mina_colocar", [drum("anvil", tune=300, decay=0.15), sfx("click", tone=2000, at=0.3), sfx("click", tone=2200, at=0.4)])
r("teletransporte", [sfx("teleport", dur=0.8, direction="out", seed=3), drum("kick", tune=70, at=0.8, gain=0.6)])
r("truco_accion", [sfx("magic", dur=0.5, density=20, freq="C6"), nota("pad", "C5 E5 G5", 0.6, at=0.2, vel=0.6)])
r("truco_activar", [seq("glockenspiel", "C6:0.08 E6:0.08 G6:0.08 C7:0.4", vel=0.6)])
r("truco_desactivar", [seq("glockenspiel", "C7:0.08 G6:0.08 E6:0.08 C6:0.4", vel=0.6)])

# ================================================================== familia e hijos
r("bebe_balbuceo", [voz("ba ba", lang="es", voice="child", pitch=380, rate=1.2), voz("ga gu", lang="es", voice="child", pitch=420, rate=1.1, at=0.7),
                    voz("a ta", lang="es", voice="child", pitch=400, rate=1.3, at=1.3)])
r("bebe_llanto", [sfx("scream", voice="child", fear=0.3, dur=0.9, vowel="a", seed=s, at=t) for s, t in ((21, 0.0), (22, 1.1), (23, 2.2))]
  + [sfx("breath", kind="in", dur=0.2, seed=24 + i, at=t, gain=0.5) for i, t in enumerate((0.9, 2.0))])
r("colegio_timbre", [sfx("phone_ring", dur=1.4, pattern="single", seed=32, fx=[vel_(1.15)]), sfx("crowd", mood="murmur", size=0.6, dur=2.2, lang="es", seed=69, at=1.2, gain=0.5, fx=[vel_(1.3), fade(0.6, 0.4)]),
                     sfx("footfall", surface="concrete", steps=6, pace=0.25, weight=0.2, seed=141, at=1.4, gain=0.3)], fx=[rev(0.2, 0.6)])
r("cuento_pagina", [sfx("paper", action="turn", seed=141), nota("celesta", "G6", 0.3, at=0.35, vel=0.4, gain=0.4)])
r("cumple_fiesta", [nota("kazoo", "C5", 0.5, vel=0.8, fx=[vib(6.0, 0.5)]), sfx("breath", kind="out", dur=0.6, seed=26, at=0.8)]
  + [drum("clap", at=t, gain=0.6) for t in (1.6, 1.9, 2.2, 2.5)], fx=[rev(0.15, 0.4)])
r("ecografia_latido", [sfx("heartbeat", rate=2.4, dur=2.8), sfx("noise", dur=2.8, color="pink", gain=0.4, fx=[lp(600), trem(2.4, 0.7)])], dur=2.48, loop=0.3)
r("fp_aviso", [seq("french_horn", "C3:0.5 F#3:0.8", vel=0.6), nota("warm_pad", "C3 F#3", 1.2, vel=0.4, gain=0.4)], fx=[rev(0.2, 0.5)])
r("fp_bolsa", [drum("stomp", tune=80), sfx("cloth", dur=0.3, weight=0.8, seed=142, at=0.05), sfx("zipper", direction="up", dur=0.6, seed=142, at=0.4)])
r("fp_coche_sigue", [sfx("car_engine", rpm=700, cylinders=8, load=0.3, dur=3.0, seed=142, fx=[lp(1200), fade(1.5, 0.2)])])
r("fp_denuncia", [sfx("stamp", seed=142)] + [sfx("typewriter", at=0.4 + i * 0.13) for i in range(6)])
r("fp_fuera", [sfx("ball_roll", speed=0.4, dur=1.4, seed=143, fx=[fade(0, 0.9)]), sfx("door", at=1.6, gain=0.7)])
r("fp_liberar", [sfx("noise", dur=0.08, color="white", fx=[hp(2000)]), sfx("paper", action="tear", dur=0.15, seed=143, gain=0.6), sfx("creak", dur=0.5, pitch=1.0, seed=143, at=0.4),
                 sfx("breath", kind="out", dur=0.6, seed=27, at=1.0)])
r("fp_llamada", [sfx("alarm", freq=1400, freq2=1700, rate=16.0, dur=0.7, wave="sine"), sfx("alarm", freq=1400, freq2=1700, rate=16.0, dur=0.7, wave="sine", at=1.1)], fx=[lp(4000)])
r("fp_llamada_muda", [sfx("noise", dur=2.0, color="white", gain=0.15, fx=[lp(3000)]), sfx("breath", kind="in", dur=0.4, seed=28, at=0.4), sfx("breath", kind="out", dur=0.5, seed=29, at=1.0),
                      sfx("click", tone=900, at=1.8)], fx=[TEL])
r("fp_proteger", [sfx("car_engine", rpm=600, cylinders=6, load=0.2, dur=0.7, seed=144, fx=[fade(0, 0.4)]), sfx("door", at=0.8), nota("whistle", "G5", 0.4, at=1.1, vel=0.6)])
r("fp_reencuentro", [seq("strings", "[C4,E4,G4]:0.6 [F4,A4,C5]:0.6 [C4,G4,C5,E5]:0.9", vel=0.6)], fx=[rev(0.25, 0.6)])
r("fp_rehen", [voz("socorro", lang="es", voice="female", fx=[muf(0.85)]), sfx("knock", count=2, surface="wood", force=0.8, seed=144, at=1.2, fx=[muf(0.6)])], dur=3.0, loop=0.05)
r("fp_rondando", [sfx("footfall", surface="gravel", steps=3, pace=0.8, weight=0.6, seed=145), sfx("footfall", surface="gravel", steps=2, pace=0.8, weight=0.6, seed=146, at=2.8)], dur=4.0, loop=0.05)
r("fp_secuestro", [sfx("noise", dur=0.3, color="pink", gain=0.5, fx=[bp(1200, 1.0)]), sfx("door", at=0.3), sfx("car_engine", rpm=2200, cylinders=4, load=0.8, dur=1.8, seed=147, at=0.6, fx=[fade(0, 1.2)]),
                   sfx("tire_squeal", dur=0.3, pitch=1.0, seed=147, at=0.6, gain=0.5)])
r("fp_sobre", [sfx("noise", dur=0.8, color="brown", attack=0.15, gain=0.7, fx=[bp(1200, 0.8)]), sfx("knock", count=1, surface="wood", force=0.2, seed=148, at=0.75, gain=0.4)])
r("fp_soltado", [sfx("tire_squeal", dur=0.3, pitch=0.8, seed=148), sfx("car_engine", rpm=1500, cylinders=4, load=0.5, dur=1.0, seed=148, at=0.4, fx=[fade(0, 0.7)]),
                 sfx("footfall", surface="concrete", steps=3, pace=0.5, weight=0.3, seed=148, at=1.4)])
r("fp_voz", [voz("no llames a nadie", lang="es", voice="male", pitch=70)], fx=[{"type": "ringmod", "freq": 60, "mix": 0.5}, TEL])
r("nana_cajita", [seq("music_box", "E6:0.4 E6:0.4 G6:1.0 E6:0.4 E6:0.4 G6:1.0 E6:0.4 G6:0.4 C7:0.6 B6:0.6 A6:0.8", vel=0.5)], fx=[rev(0.2, 0.5)])
r("nino_risa", [voz("ji ji ji ja ja", lang="es", voice="child", rate=1.5), voz("ja ja ja ji", lang="es", voice="child", rate=1.3, pitch=330, at=0.8)])
r("recien_nacido", [sfx("scream", voice="child", fear=0.9, dur=1.2, vowel="e", seed=31, fx=[vel_(1.3)])], fx=[rev(0.15, 0.4)])
r("sonajero", [drum("maracas", at=t, vel=0.8) for t in (0.0, 0.25, 0.5, 0.8)])

# ================================================================== voces interiores, estrés, gustos y testamento
r("camara_foto", [sfx("camera", advance=0.0, seed=31), sfx("camera", advance=0.0, seed=32, at=0.2)])
r("cumple_aviso", [seq("music_box", "C6:0.2 C6:0.2 D6:0.2 C6:0.6", vel=0.6)])
r("estres_alivio", [sfx("breath", kind="out", dur=1.2, seed=31), nota("warm_pad", "D4 A4 F#5", 1.2, at=0.4, vel=0.5)], fx=[rev(0.2, 0.5)])
r("estres_crisis", [nota("strings", "C4 C#4 F#4 G4", 1.8, vel=0.7, fx=[fade(1.2, 0.2)]), sfx("tone", freq=4000, dur=1.5, wave="sine", at=0.4, gain=0.15, fx=[fade(1.0, 0.1)])])
r("estres_latido", [drum("kick", tune=40, decay=0.15), drum("kick", tune=40, decay=0.15, at=0.22, vel=0.8)], fx=[lp(200)])
r("estres_respira", [sfx("breath", kind="in", dur=0.5, seed=32, fx=[trem(9.0, 0.7, "square")]), sfx("breath", kind="out", dur=0.5, seed=33, at=0.6)], fx=[lp(2500)])
r("gusto_chispa", [seq("celesta", "C7:0.05 E7:0.05 G7:0.35", vel=0.6)], fx=[rev(0.15, 0.4)])
r("gusto_frenazo", [sfx("sweep_down", start=800, end=150, dur=0.25, wave="sine"), sfx("cloth", dur=0.2, weight=0.6, seed=34, at=0.2, fx=[lp(1500)])])
r("nc_baul", [sfx("click", tone=1100), sfx("solenoid", size=0.3, metal=0.9, seed=34, at=0.1), sfx("creak", dur=1.4, pitch=0.8, seed=34, at=0.5)]
  + [sfx("paper", action="turn", seed=35 + i, at=t) for i, t in enumerate((2.2, 2.7, 3.2))], fx=[rev(0.15, 0.4)])
r("pensamiento_madura", [seq("handpan", "D4:0.2 A4:0.2 D5:0.9", vel=0.6)], fx=[rev(0.2, 0.5)])
r("testamento_lectura", [nota("church_organ", "D2 A2 D3 F3", 2.6, vel=0.7)], fx=[rev(0.4, 0.85)])
r("voz_calle", [sfx("noise", dur=0.3, color="brown", gain=0.6), nota("bass808", "E2", 0.5, at=0.05, vel=0.8)])
r("voz_conciencia", [nota("glass", "A6", 0.7, vel=0.6)], fx=[rev(0.25, 0.6)])
r("voz_corazon", [seq("epiano", "Eb4:0.3 Bb4:0.6", vel=0.5)], fx=LEJOS)
r("voz_miedo", [sfx("breath", kind="in", dur=0.25, seed=36), sfx("tone", freq=110, dur=0.5, wave="triangle", at=0.2, fx=[vib(8.0, 0.8), fade(0.05, 0.2)])])
r("voz_pulso", [drum("rim", vel=0.7), drum("rim", at=0.25, vel=0.7)])

# ================================================================== golpes, oficios y encargos
r("go_abandonado", [sfx("wind_howl", dur=4.3, gust=0.8, seed=151), sfx("knock", count=1, surface="metal", force=0.8, seed=151, at=1.5), drum("timbale", tune=160, at=1.5, gain=0.4),
                    sfx("knock", count=1, surface="metal", force=0.6, seed=152, at=3.0)], dur=4.0, loop=0.3)
r("go_abuela", [seq("choir", "G4:0.4 A4:0.4 G4:0.4 E4:0.8", vel=0.5, vowel="u", fx=[vib(6.0, 0.6)]), sfx("noise", dur=0.12, color="pink", at=2.8, gain=0.5, fx=[bp(1000, 1.0)]),
                sfx("noise", dur=0.1, color="pink", at=3.05, gain=0.4, fx=[bp(1000, 1.0)])], dur=4.5, loop=0.05)
r("go_acero", [sfx("sword", action="swing", seed=31, fx=[vel_(1.6)]), sfx("sweep_up", start=2000, end=4000, dur=0.35, wave="sine", gain=0.2)], dur=0.45)
r("go_caida_capo", [sfx("tire_squeal", dur=0.4, pitch=1.0, seed=151), sfx("knock", count=1, surface="metal", force=1.0, seed=153, at=0.4), drum("timbale", tune=150, at=0.4, gain=0.5),
                    sfx("punch", dur=0.15, at=0.45), sfx("cloth", dur=0.6, weight=0.8, seed=153, at=0.7)])
r("go_camara", [sfx("sweep_up", start=300, end=340, dur=1.0, wave="saw", gain=0.4, fx=[lp(1200)]), sfx("click", tone=1500, at=1.0, gain=0.5),
                sfx("sweep_down", start=340, end=300, dur=1.0, wave="saw", at=1.8, gain=0.4, fx=[lp(1200)]), sfx("click", tone=1500, at=2.8, gain=0.5)], dur=3.6, loop=0.05)
r("go_cuadro", [sfx("tone", freq=50, dur=3.3, wave="saw", gain=0.4, fx=[lp(400)]), sfx("tone", freq=100, dur=3.3, wave="saw", gain=0.15, fx=[lp(600)]),
                sfx("zap", dur=0.05, freq=200, at=0.7, gain=0.6), sfx("zap", dur=0.05, freq=200, at=2.1, gain=0.6)], dur=3.0, loop=0.3)
r("go_descubierto", [sfx("police_whistle", blasts=1, dur=0.35, seed=15), voz("eh", lang="es", voice="male", at=0.45)])
r("go_escombro", [sfx("steel_ball", surface="wood", force=0.6, seed=155 + i, at=t, gain=0.6) for i, t in enumerate((0.1, 0.25, 0.5, 1.2, 1.3))]
  + [sfx("knock", count=1, surface="metal", force=0.6, seed=155, at=2.0, gain=0.6), drum("rainstick", dur=0.8, density=200, seed=15, at=0.0, gain=0.5, fx=[lp(2000)])], dur=3.0, loop=0.05)
r("go_grabado", [sfx("camera", advance=0.0, seed=33), nota("sine", "E6", 0.3, at=0.12, vel=0.6)])
r("go_grabar", [sfx("beep", freq=1100, dur=0.06, wave="square", gain=0.5), sfx("beep", freq=1650, dur=0.06, wave="square", at=0.1, gain=0.5), sfx("click", tone=2000, at=0.3)], fx=[lp(4000)])
r("go_hueco", [sfx("breath", kind="out", dur=0.2, seed=37), sfx("click", tone=3000, at=0.25)])
r("go_moneda", [sfx("spinner", spins=12, rate=30, tone=2.5, seed=31), sfx("coins", count=1, surface="wood", seed=31, at=0.75)])
r("go_obras", [drum("stomp", tune=100, at=t, gain=0.7) for t in (0.0, 0.5, 1.0)] + [sfx("noise", dur=1.2, color="white", at=1.6, gain=0.3, fx=[bp(3500, 1.5)]),
                sfx("tone", freq=2800, dur=1.2, wave="saw", at=1.6, gain=0.05, fx=[lp(4000)])], dur=3.2, loop=0.05)
r("go_parada", [sfx("sword", action="clash", seed=4)])
r("go_perro_guardia", [sfx("growl", dur=1.2, size=0.9, seed=31), sfx("bark", size=0.9, barks=2, seed=31, at=1.4)], dur=4.4, loop=0.05)
r("go_pista", [seq("koto", "E5:0.08 A5:0.08 B5:0.3", vel=0.7)])
r("go_puerta_servicio", [sfx("creak", dur=1.0, pitch=1.3, seed=156), sfx("door", at=1.2), sfx("solenoid", size=0.5, metal=0.8, seed=156, at=1.25, gain=0.5)], dur=4.0, loop=0.05)
r("go_rebobinar", [sfx("chirp", start=400, end=3000, dur=0.35, wave="saw", warble=0.5)], fx=[trem(30.0, 0.4)])
r("go_salida_carrera", [sfx("car_engine", rpm=3000, cylinders=4, load=0.9, dur=2.0, seed=157), sfx("car_engine", rpm=3400, cylinders=6, load=0.9, dur=2.0, seed=158, gain=0.7),
                        sfx("crowd", mood="cheer", size=0.4, dur=1.5, lang="es", seed=70, at=0.6, gain=0.6)])
r("go_sospecha", [voz("/M M M/", lang="es", voice="male", pitch=90, rate=0.4)], fx=[lp(2000)])
r("go_tajo", [sfx("sword", action="swing", seed=32, fx=[vel_(1.5)]), sfx("paper", action="tear", dur=0.12, seed=157, at=0.08, gain=0.6)], dur=0.35)
r("go_uniforme", [sfx("cloth", dur=0.4, weight=0.6, seed=158), sfx("zipper", direction="up", dur=0.3, seed=158, at=0.4), drum("brush", at=0.95)])

# ================================================================== ambientes y clima nuevos
r("amb_nc_gull", [sfx("waves", dur=12.3, size=0.4, period=6.0, seed=161), seq("organ", "C5:0.4 E5:0.4 G5:0.8 E5:0.4 G5:0.4 C6:0.8 B5:0.4 A5:0.4 G5:1.2 F5:0.4 E5:0.4 D5:0.4 C5:1.2",
                                                                                at=2.0, vel=0.5, gain=0.25, fx=LEJOS),
                  sfx("crowd", mood="murmur", size=0.3, dur=12.3, lang="en", seed=71, gain=0.3), voz("ja ja ja", lang="es", voice="female", rate=1.4, at=8.0, gain=0.25, fx=LEJOS)],
  dur=12.0, loop=0.3)
r("amb_nc_irpinia", [sfx("crowd", mood="murmur", size=0.2, dur=12.3, lang="es", seed=72, gain=0.3, fx=[rev(0.2, 0.5)]),
                     con(seq("mandolin", "E5:0.3 F5:0.3 E5:0.3 D5:0.3 C5:0.6 D5:0.3 E5:0.3 F5:0.6 E5:1.2", at=1.0, vel=0.5, gain=0.3, tremolo=12.0, fx=LEJOS), legato=1.0),
                     sfx("ball_roll", speed=0.3, dur=3.0, seed=161, at=6.0, gain=0.4, fx=[fade(1.0, 1.0)])]
  + [drum("woodblock", tune=600, at=6.0 + i * 0.25, gain=0.25, fx=[lp(2500)]) for i in range(12)], dur=12.0, loop=0.3)
r("amb_nc_jazz", [seq("piano", " ".join(["C3:.5 [E4,G4,Bb4]:.5", "G2:.5 [E4,G4,Bb4]:.5", "F2:.5 [F4,A4,C5]:.5", "C3:.5 [F4,A4,C5]:.5"] * 3), vel=0.6, gain=0.5),
                  seq("upright_bass", " ".join(["C2:1 E2:1 G2:1 A2:1 F2:1 A2:1 C3:1 A2:1"] * 3), vel=0.7, gain=0.7),
                  drum("brush", swish=1.0, dur=12.0, gain=0.15), ritmo("brush", "x---x---x---x---", bars=6, gain=0.3),
                  sfx("crowd", mood="murmur", size=0.3, dur=12.5, lang="en", seed=73, gain=0.35)]
  + [nota("glass", n, 0.3, at=t, vel=0.3, gain=0.25) for n, t in (("A6", 5), ("C7", 5.1), ("E6", 15), ("G6", 15.1))], fx=[rev(0.2, 0.5)], loop="fold", bpm=120, beats=24)
r("amb_nc_muelles", [sfx("waves", dur=16.3, size=0.2, period=4.0, seed=162, gain=0.6), sfx("keys", dur=2.0, shakes=5, seed=162, at=4.0, gain=0.3, fx=[vel_(0.4)]),
                     sfx("seagull", calls=2, seed=162, at=7.0, gain=0.3, fx=LEJOS), sfx("foghorn", dur=2.0, freq=80, seed=162, at=11.0, gain=0.3, fx=LEJOS)], dur=16.0, loop=0.3)
r("amb_nc_saltmarsh", [drum("kick", tune=45, decay=0.3, at=t, gain=0.5, fx=[lp(300)]) for t in (0.0, 1.5, 3.0, 4.5, 6.0, 7.5, 9.0, 10.5)]
  + [sfx("water_drip", pitch=p, seed=163 + i, at=t, gain=0.4) for i, (t, p) in enumerate(((0.8, 1.0), (2.9, 1.2), (6.7, 0.9), (9.8, 1.1)))]
  + [sfx("noise", dur=1.2, color="white", at=5.0, gain=0.2, fx=[hp(3000), fade(0.1, 0.6)]), sfx("tire_roll", dur=1.5, speed=0.2, seed=163, at=8.5, gain=0.4, fx=[lp(800)]),
     sfx("knock", count=1, surface="wood", force=0.8, seed=163, at=10.0, gain=0.4)], fx=[rev(0.25, 0.7)], dur=12.0, loop=0.3)
r("amb_pabellon", [sfx("crowd", mood="murmur", size=1.0, dur=7.9, lang="es", seed=74, gain=0.6, fx=[hp(500)]), sfx("noise", dur=7.9, color="brown", gain=0.3), drum("taiko", tune=70, at=3.0, gain=0.4), drum("taiko", tune=70, at=3.4, gain=0.4), sfx("crowd", mood="cheer", size=0.7, dur=1.5, lang="es", seed=75, at=1.5, gain=0.7),
                   sfx("crowd", mood="cheer", size=0.7, dur=1.5, lang="es", seed=78, at=5.0, gain=0.6), drum("clap", at=4.6, gain=0.3)], fx=[rev(0.45, 0.95)], dur=7.6, loop=0.3)
r("amb_rv_cantera", [sfx("wind_howl", dur=10.0, gust=0.5, seed=164)] + [sfx("steel_ball", surface="wood", force=0.4, seed=164 + i, at=2.0 + i * 0.15, gain=0.4) for i in range(3)]
  + [drum("anvil", tune=2000, decay=0.2, at=t, gain=0.15, fx=LEJOS) for t in (5.0, 5.6, 6.2)], dur=9.7, loop=0.3)
r("amb_rv_embalse", [sfx("waves", dur=12.0, size=0.1, period=3.0, seed=165), sfx("tone", freq=80, dur=12.0, wave="sine", gain=0.05), sfx("noise", dur=12.0, color="brown", gain=0.25, fx=LEJOS),
                     nota("bell", "G5", 1.5, at=7.0, vel=0.4, gain=0.2, fx=LEJOS)], dur=11.7, loop=0.3)
r("amb_rv_fundicion", [sfx("wind_howl", dur=10.0, gust=0.4, seed=166, gain=0.7), sfx("knock", count=1, surface="metal", force=0.7, seed=166, at=3.0, gain=0.5),
                       sfx("knock", count=1, surface="metal", force=0.5, seed=167, at=7.0, gain=0.4)]
  + [sfx("water_drip", pitch=p, seed=167 + i, at=t, gain=0.4) for i, (t, p) in enumerate(((1.5, 1.0), (5.0, 0.8), (8.0, 1.2)))], fx=[rev(0.45, 0.95)], dur=9.7, loop=0.3)
r("amb_rv_mercado", [sfx("crowd", mood="murmur", size=0.7, dur=10.0, lang="es", seed=76, gain=0.6, fx=[bp(1000, 0.6)]), drum("cajon", stroke="bass", at=2.5, gain=0.7), drum("cajon", stroke="bass", at=2.8, gain=0.6),
                     nota("bell", "E6", 0.4, at=5.0, vel=0.6, gain=0.6), nota("bell", "E6", 0.4, at=8.6, vel=0.5, gain=0.5), voz("tomates", lang="es", voice="male", at=7.0, gain=0.7),
                     voz("a uno", lang="es", voice="male", at=3.6, gain=0.5)], fx=[rev(0.3, 0.8)], dur=9.7, loop=0.3)
r("apagon", [sfx("tone", freq=50, dur=1.2, wave="saw", gain=0.5, fx=[lp(400)]), sfx("sweep_down", start=100, end=30, dur=1.2, wave="saw", gain=0.3, fx=[lp(400)]),
             sfx("zap", dur=0.08, freq=200, at=1.2), sfx("click", tone=1200, at=1.25)])
r("charla", [sfx("crowd", mood="murmur", size=0.3, dur=6.1, lang="es", seed=77, fx=[muf(0.75)])] + [nota("glass", n, 0.3, at=t, vel=0.4, gain=0.4) for n, t in (("B6", 1.0), ("G6", 1.1), ("A6", 3.4), ("C7", 4.8))],
  dur=5.8, loop=0.3)
r("lluvia_cabina", [sfx("rain", dur=4.0, intensity=0.9, seed=167, fx=[muf(0.8), hp(300)])] + [drum("frame_drum", stroke="tap", tune=200, at=t, gain=0.3) for t in (0.3, 0.9, 1.4, 2.2, 2.9, 3.4)],
  dur=3.7, loop=0.3)
r("lluvia_chapa", [sfx("rain", dur=4.0, intensity=0.5, seed=168, fx=[bp(1500, 0.7)])], fx=[rev(0.15, 0.3)], dur=3.7, loop=0.3)
r("lluvia_charco", [sfx("rain", dur=4.0, intensity=0.2, seed=169, gain=0.5, fx=[lp(2000)])]
  + [sfx("water_drip", pitch=p, seed=170 + i, at=t, gain=0.6) for i, (t, p) in enumerate(((0.2, 1.0), (0.6, 1.4), (1.1, 0.8), (1.5, 1.2), (2.0, 0.9), (2.4, 1.3), (2.9, 1.1), (3.4, 0.7)))],
  dur=3.7, loop=0.3)
r("lluvia_suelo", [sfx("rain", dur=4.0, intensity=0.3, seed=170, fx=[hp(1500)])], dur=3.7, loop=0.3)
r("musica_local", [ritmo("kick", "x---x---x---x---", bars=2), ritmo("snare808", "---x--x----x--x-", bars=2, gain=0.6),
                   seq("bass808", "A1:2 F1:2 C2:2 G1:2", vel=0.8, gain=0.8), nota("warm_pad", "A3 C4 E4", 8, vel=0.4, gain=0.35),
                   seq("marimba", "E5:.5 C5:.5 E5:.5 A5:.5 G5:1 E5:1 F5:.5 E5:.5 C5:.5 D5:.5 E5:2", vel=0.6, gain=0.4)],
  fx=[muf(0.6)], loop="fold", bpm=97.17, beats=8)
r("niebla_sirena", [sfx("foghorn", dur=2.4, freq=90, seed=171)], fx=LEJOS)
r("temporal_ola", [drum("kick808", tune=40), sfx("splash", size=1.0, seed=171, at=0.1), sfx("rain", dur=1.0, intensity=1.0, seed=171, at=0.4, gain=0.6)])
r("tiempo_calor", [sfx("crickets", dur=6.0, count=6, freq=4500, seed=172, fx=[trem(0.4, 0.6)])], dur=5.7, loop=0.3)
r("tiempo_gota_fria", [sfx("rain", dur=7.0, intensity=1.0, seed=173, gain=0.5), sfx("stream", dur=7.0, flow=1.0, seed=173), sfx("boil", dur=7.0, rate=0.3, seed=173, gain=0.8)], dur=6.7, loop=0.3)
r("tiempo_levante", [sfx("wind_howl", dur=8.0, gust=1.0, seed=21, fx=[bp(1200, 0.6)]), sfx("wind", dur=8.0, gain=0.5)], dur=7.7, loop=0.3)
r("tiempo_niebla", [sfx("noise", dur=8.0, color="brown", gain=0.3, fx=[lp(400)])] + [sfx("water_drip", pitch=p, seed=174 + i, at=t, gain=0.5)
                    for i, (t, p) in enumerate(((1.0, 1.0), (2.7, 0.8), (4.2, 1.2), (6.0, 0.9)))], fx=[rev(0.2, 0.6)], dur=7.7, loop=0.3)
r("tiempo_temporal", [sfx("waves", dur=8.1, size=1.0, period=3.8, seed=175), drum("kick808", tune=38, at=0.5, gain=0.6), drum("kick808", tune=38, at=4.4, gain=0.6)], dur=7.8, loop=0.3)

# ================================================================== relaciones
r("esquiva_aparece", [sfx("footfall", surface="concrete", steps=2, pace=0.4, weight=0.7, seed=181), seq("music_box", "A5:0.2 C6:0.2 E6:0.2 D6:0.6", at=0.8, vel=0.5)], fx=[rev(0.15, 0.4)])
r("joya_poner", [sfx("click", tone=3500), seq("celesta", "E6:0.05 A6:0.05 E7:0.3", at=0.08, vel=0.5)])
r("joya_quitar", [seq("celesta", "E7:0.05 A6:0.05 E6:0.3", vel=0.5), sfx("click", tone=3200, at=0.4)])
r("noche_para", [seq("felt_piano", "A4:0.2 E4:0.4", vel=0.5), sfx("breath", kind="out", dur=0.5, seed=38, at=0.5)])
r("susurro", [voz("ven", lang="es", voice="female", breath=1.0, gain=0.6), sfx("noise", dur=0.9, color="pink", gain=0.3, fx=[bp(3500, 1.0), trem(6.0, 0.6)])])

# ================================================================== sustancias
r("tomar_caballo", [nota("warm_pad", "C2 G2", 2.0, vel=0.6), sfx("heartbeat", rate=0.8, dur=2.0, fx=[lp(400)])], fx=[rev(0.25, 0.6)])
r("tomar_keta", [sfx("pop", freq=300), sfx("sweep_down", start=600, end=100, dur=1.2, wave="sine", at=0.1, gain=0.6)], fx=[{"type": "flanger"}, eco(0.2, 0.5, 0.4), rev(0.3, 0.8)])
r("tomar_setas", [sfx("paper", action="crumple", dur=0.3, seed=181), sfx("wood_crack", size=0.05, seed=181, at=0.4, gain=0.6), sfx("wood_crack", size=0.05, seed=182, at=0.6, gain=0.6),
                  sfx("tone", freq=440, dur=0.9, wave="sine", at=0.8, gain=0.4, fx=[vib(3.0, 0.8), fade(0.3, 0.3)])])
r("tomar_tranquilizantes", [drum("shaker", decay=0.1), drum("shaker", decay=0.1, at=0.15), sfx("click", tone=1600, at=0.4), sfx("gulp", seed=11, at=0.7)])

# ================================================================== las tragaperras y los negocios nuevos (1.8.6, issue 135)
r("tragaperras_giro", [sfx("spinner", spins=20, rate=22, tone=0.5, seed=191, gain=0.7), sfx("hit", tone=0.3, at=0.95, gain=0.6, fx=[lp(1500)]),
                       sfx("hit", tone=0.35, at=1.18, gain=0.6, fx=[lp(1500)]), sfx("hit", tone=0.4, at=1.42, gain=0.6, fx=[lp(1500)])])
r("tragaperras_premio", [seq("glockenspiel", "C6:0.08 E6:0.08 G6:0.08 C7:0.3", vel=0.6), sfx("coins", count=7, surface="metal", seed=194, at=0.4, gain=0.6)])
r("tragaperras_bote", [seq("bell", "E6:0.12 G6:0.12 E6:0.12 G6:0.12 E6:0.12 G6:0.12 C7:0.5", vel=0.6), sfx("alarm", freq=900, freq2=1300, rate=6.0, dur=1.8, wave="triangle", at=0.3, gain=0.25),
                       sfx("coins", count=24, surface="metal", seed=195, at=0.6, gain=0.6)])
r("rueda_fortuna", [sfx("spinner", spins=16, rate=9, tone=1.2, seed=196), sfx("knock", count=1, surface="wood", force=0.8, seed=196, at=3.0)], dur=3.4)
r("lavado_coches", [sfx("spray", dur=2.6, shake=0.0, gain=0.7), sfx("stream", dur=2.8, flow=1.4, seed=197, gain=0.5), sfx("noise", dur=2.8, color="brown", gain=0.4, fx=[lp(500), trem(3.5, 0.7)])])
r("proyector_cine", [sfx("noise", dur=3.0, color="pink", gain=0.4, fx=[bp(1800, 2.0), trem(24.0, 0.9, "square")]), sfx("tone", freq=120, dur=3.0, wave="saw", gain=0.25, fx=[lp(400)])])
r("imprenta_billetes", [drum("cajon", stroke="bass"), sfx("paper", action="turn", seed=198, at=0.25), drum("cajon", stroke="bass", at=0.7), sfx("paper", action="turn", seed=199, at=0.95),
                        drum("cajon", stroke="bass", at=1.4), sfx("paper", action="turn", seed=200, at=1.65), drum("cajon", stroke="bass", at=2.1), sfx("paper", action="turn", seed=201, at=2.35)])
r("sello_documentos", [sfx("cloth", dur=0.15, weight=0.3, seed=202), sfx("stamp", seed=202, at=0.3)])
r("recreativo_ambiente", [seq("chip", "C5:0.08 E5:0.08 G5:0.08 C6:0.16", vel=0.4), seq("chiptri", "G5:0.1 E5:0.1 C5:0.2", at=0.7, vel=0.4),
                          sfx("sweep_up", start=300, end=1800, dur=0.4, wave="square", at=1.3, gain=0.25), seq("chip", "A5:0.06 A5:0.06 E6:0.2", at=1.9, vel=0.4),
                          sfx("blip", freq=1600, dur=0.05, at=2.5, gain=0.3), sfx("crowd", dur=3.0, size=0.2, seed=203, gain=0.25)])
r("emisora_sintonia", [seq("vibraphone", "C5:0.25 E5:0.25 G5:0.25 C6:0.45 A5:0.8", vel=0.6), nota("vibraphone", "C5 E5 G5", 0.8, at=1.2, vel=0.35)], fx=[TEL])

# ================================================================== la vaca de la granja y el móvil que vibra (1.8.6)
r("vaca", [sfx("moo", dur=1.6, pitch=1.0, seed=211)], dur=2.0)
r("movil_vibra", [rep(sfx("tone", freq=165, dur=0.32, wave="saw", gain=0.6, fx=[lp(900), trem(30.0, 0.5), fade(0.02, 0.03)]), 2, 0.5),
                    rep(sfx("noise", dur=0.32, color="pink", gain=0.2, fx=[bp(1800, 2.0), trem(41.0, 0.9, "square"), fade(0.02, 0.03)]), 2, 0.5)], dur=0.95)

# ================================================================== alguien cae KO (noqueo.py): el cuerpo, un quejido ahogado y la respiración que sigue
r("noqueado", [drum("kick", gain=0.6), sfx("punch", dur=0.25, gain=0.5, fx=[lp(500)]), sfx("cloth", dur=0.3, weight=0.9, seed=219, at=0.05, gain=0.3),
               sfx("grunt", voice="male", kind="pain", seed=217, at=0.3, gain=1.0, fx=[lp(1100)])]
  + [sfx("breath", kind=k, dur=d, seed=220 + i, at=t, gain=g) for i, (k, d, t, g) in enumerate((("in", 0.18, 0.85, 0.45), ("out", 0.26, 1.04, 0.7),
                                                                                                   ("in", 0.18, 1.33, 0.4), ("out", 0.26, 1.52, 0.6),
                                                                                                   ("in", 0.16, 1.78, 0.35)))], dur=2.05)

# ================================================================== las carreteras y el tráiler (issue 156)
r("motor_trailer", [sfx("car_engine", rpm=380, cylinders=6, load=0.9, rough=0.7, pipe=0.014, body=1.2, dur=1.4, seed=231, fx=[lp(750)]),
                    sfx("tone", freq=2900, dur=1.4, wave="sine", gain=0.025)], dur=1.0, loop=0.3)
r("freno_aire", [sfx("air_brake", dur=0.9, seed=232)])
r("marcha_atras", [sfx("beep", freq=1150, dur=0.3, wave="square", fx=[lp(4000)])])
r("bascula_camion", [drum("kick", gain=0.9), drum("kick", at=0.45, gain=0.8), drum("kick", at=0.8, gain=0.7), sfx("creak", dur=0.9, pitch=0.6, seed=233, at=1.1, gain=0.4),
                     sfx("beep", freq=1600, dur=0.1, at=2.05, gain=0.5), sfx("beep", freq=2100, dur=0.1, at=2.2, gain=0.5),
                     sfx("receipt_printer", dur=0.6, seed=234, at=2.45, gain=0.5)], dur=3.2)
r("grava_ruedas", [sfx("tire_roll", dur=1.8, speed=0.3, seed=235, fx=[lp(800)]),
                   rep(sfx("noise", dur=0.04, color="white", gain=0.3, fx=[bp(3000, 1.5)]), 20, 0.075)], dur=1.52, loop=0.3)

# ================================================================== los sueños y la voluntad perdida
# Entrar y salir del sueño son la imagen uno del otro: el acorde baja y se cierra al dormirte, sube y se abre al despertar.
SWEEP_CIERRA = {"type": "sweep", "kind": "lowpass", "start": 7000, "end": 900, "q": 0.8}
SWEEP_ABRE = {"type": "sweep", "kind": "lowpass", "start": 900, "end": 7000, "q": 0.8}
r("sueno_entrar", [seq("celesta", "G6:0.18 E6:0.18 C6:0.18 A5:0.18 G5:1.2", vel=0.5, gain=0.7),
                   drum("windchimes", dur=1.2, density=5.0, tune=1200, seed=241, gain=0.35),
                   nota("warm_pad", "C4 E4 G4", 2.3, vel=0.4, gain=0.45),
                   sfx("breath", kind="out", dur=1.7, seed=242, at=0.6, gain=0.6)], fx=[SWEEP_CIERRA, rev(0.3, 0.75)], dur=2.5)
r("sueno_salir", [seq("celesta", "G5:0.18 A5:0.18 C6:0.18 E6:0.18 G6:1.1", vel=0.5, gain=0.7),
                  drum("windchimes", dur=1.2, density=5.0, tune=1500, seed=243, at=0.4, gain=0.35),
                  nota("warm_pad", "E4 G4 C5", 2.2, vel=0.4, gain=0.45),
                  sfx("breath", kind="in", dur=0.8, seed=244, at=0.9, gain=0.6), sfx("breath", kind="out", dur=0.7, seed=245, at=1.7, gain=0.5)],
  fx=[SWEEP_ABRE, rev(0.25, 0.6)], dur=2.4)
r("sueno_sobresalto", [drum("kick", tune=42, decay=0.6, gain=1.0, fx=[lp(220)]), nota("double_bass", "E1", 0.5, at=0.04, vel=1.0, gain=0.8),
                       sfx("breath", kind="in", dur=0.35, seed=246, at=0.22, gain=1.0)], fx=[rev(0.15, 0.4)], dur=1.3)
r("sueno_giro", [seq("music_box", "C6:0.08 E6:0.08 G#6:0.08 C7:0.08 D6:0.08 F#6:0.08 A#6:0.08 D7:0.3", vel=0.6, fx=[{"type": "reverse"}, vib(7.0, 0.6)]),
                 sfx("whoosh", dur=0.8, low=400, high=3000, direction="down", at=0.4, gain=0.35),
                 sfx("sweep_down", start=900, end=110, dur=0.45, at=0.95, gain=0.3)], fx=[rev(0.25, 0.6)], dur=1.5)
r("amb_sueno", [nota("warm_pad", "F3 A3 C4 E4", 8.6, vel=0.4, fx=[trem(0.25, 0.3)]),
                sfx("magic", dur=8.3, density=3, freq="C6", gain=0.25),
                nota("kalimba", "A5", 0.8, at=1.3, vel=0.35, gain=0.4), nota("kalimba", "E6", 0.8, at=4.1, vel=0.3, gain=0.35),
                nota("kalimba", "C6", 0.8, at=6.2, vel=0.3, gain=0.35)], fx=[lp(3000), rev(0.4, 0.9)], dur=7.9, loop=0.3)
r("amb_pesadilla", [sfx("tone", freq=55, dur=6.6, wave="saw", gain=0.45, fx=[lp(260), trem(1 / 3, 0.6)]),
                    sfx("heartbeat", rate=1.0, dur=6.6, gain=0.4, fx=[lp(200)]),
                    sfx("creak", dur=0.8, pitch=1.6, seed=248, at=3.4, gain=0.22, fx=[{"type": "ringmod", "freq": 330, "mix": 0.6}])],
  fx=[rev(0.35, 0.8)], dur=6.0, loop=0.3)
r("voluntad_pierde", [sfx("sweep_down", start=600, end=90, dur=1.8, wave="sine", fx=[{"type": "underwater", "amount": 0.8}]),
                      sfx("tone", freq=3200, dur=2.0, wave="sine", gain=0.15, fx=[fade(0.05, 1.6), {"type": "sweep", "kind": "lowpass", "start": 8000, "end": 600}]),
                      sfx("bubble", freq=320, at=0.3, gain=0.3), sfx("bubble", freq=260, at=0.7, gain=0.25)], fx=[rev(0.3, 0.7)], dur=2.2)
r("amb_sin_voluntad", [sfx("tone", freq=0, dur=4.6, wave="brown", seed=249, gain=0.5, fx=[{"type": "underwater", "amount": 0.9}]),
                       nota("warm_pad", "A2 E3", 4.6, vel=0.3, fx=[{"type": "underwater", "amount": 0.9}]),
                       sfx("heartbeat", rate=0.5, dur=4.6, gain=0.5, fx=[lp(150)])], dur=4.0, loop=0.3)
r("voluntad_vuelve", [sfx("breath", kind="in", dur=0.6, seed=250, gain=1.0),
                      sfx("sweep_up", start=120, end=700, dur=1.0, at=0.2, gain=0.6, fx=[{"type": "sweep", "kind": "lowpass", "start": 300, "end": 6000}]),
                      nota("glass_pad", "C5 E5 G5", 0.9, at=0.9, vel=0.5, gain=0.5), sfx("breath", kind="out", dur=0.6, seed=251, at=1.2, gain=0.5)],
  fx=[rev(0.2, 0.5)], dur=1.8)

# ================================================================== los rescates graves y la rotativa del informante
# La voz bajo los escombros llega apagada (muffle) y golpea una piedra; el quejido grave es el gemido largo, casi sin aire.
r("rescate_atrapado", [sfx("scream", voice="male", fear=0.3, dur=0.55, vowel="a", seed=261), sfx("scream", voice="male", fear=0.45, dur=0.6, vowel="a", seed=262, at=1.25),
                       sfx("knock", count=2, surface="wood", force=0.5, seed=263, at=0.8, gain=0.6),
                       drum("rainstick", dur=1.0, density=60, seed=264, at=1.3, gain=0.25, fx=[lp(2500)])], fx=[muf(0.85)], dur=2.4)
r("rescate_atrapada", [sfx("scream", voice="female", fear=0.3, dur=0.55, vowel="a", seed=265), sfx("scream", voice="female", fear=0.45, dur=0.6, vowel="a", seed=266, at=1.25),
                       sfx("knock", count=2, surface="wood", force=0.5, seed=267, at=0.8, gain=0.6),
                       drum("rainstick", dur=1.0, density=60, seed=268, at=1.3, gain=0.25, fx=[lp(2500)])], fx=[muf(0.85)], dur=2.4)
r("quejido_debil", [sfx("grunt", voice="male", kind="death", seed=269, fx=[lp(1400), trem(5.0, 0.35)]),
                    sfx("breath", kind="out", dur=0.6, seed=270, at=1.4, gain=0.5, fx=[trem(11.0, 0.5)])], dur=2.3)
r("quejido_debil_mujer", [sfx("grunt", voice="female", kind="death", seed=271, fx=[lp(2600), trem(6.5, 0.3)]),
                          sfx("breath", kind="in", dur=0.5, seed=272, at=1.5, gain=0.45, fx=[trem(9.0, 0.5)])], dur=2.3)
r("fuga_gas", [sfx("noise", dur=1.5, color="white", gain=0.8, fx=[hp(2500), trem(17.0, 0.15), fade(0.08, 0.15)]),
               sfx("tone", freq=5200, dur=1.5, wave="sine", gain=0.06, fx=[fade(0.1, 0.2)]),
               sfx("noise", dur=1.5, color="pink", gain=0.25, fx=[bp(1200, 0.8), fade(0.08, 0.15)])], dur=1.5)
r("chispas_cable", [sfx("forcefield", dur=1.3, seed=273, gain=0.35, fx=[fade(0.02, 0.2)]),
                    sfx("zap", dur=0.18, freq=50, at=0.05), sfx("zap", dur=0.1, freq=60, at=0.5, gain=0.7), sfx("zap", dur=0.22, freq=50, at=0.85),
                    sfx("click", tone=6000, at=0.08, gain=0.5), sfx("click", tone=5000, at=0.55, gain=0.4), sfx("click", tone=7000, at=0.9, gain=0.5)], dur=1.3)
r("estructura_cruje", [sfx("creak", dur=2.2, pitch=0.22, seed=274), sfx("creak", dur=1.4, pitch=0.4, seed=275, at=0.6, gain=0.5),
                       sfx("thunder", dur=2.4, gain=0.4, fx=[lp(200)]), sfx("hit", dur=0.25, tone=70, crunch=0.8, at=1.55, gain=0.4),
                       drum("rainstick", dur=0.8, density=90, seed=276, at=1.6, gain=0.3, fx=[lp(3000)])], dur=2.4)
_rot = [0.0, 0.32, 0.6, 0.84, 1.05, 1.23, 1.39, 1.53, 1.66, 1.78, 1.9, 2.02]          # los rodillos cogen velocidad
r("rotativa", [drum("kick", tune=58, decay=0.12, at=t, gain=0.8) for t in _rot] + [sfx("click", tone=3500, at=t + 0.06, gain=0.35) for t in _rot]
  + [sfx("noise", dur=2.0, color="pink", at=0.2, gain=0.25, fx=[bp(3500, 0.7), fade(1.2, 0.1)]), sfx("paper", action="turn", seed=277, at=2.2)], dur=2.6)

# ================================================================== el casino y los bares: la guerra, la escoba, el truco, el bingo y la tragaperras con historia
r("mesa_guerra", [sfx("card", action="flip", seed=280), sfx("card", action="flip", seed=281, at=0.03),
                  rep(drum("snare", at=0.22, gain=0.35, fx=[hp(800)]), 16, 0.035), drum("rimshot", at=0.8), drum("tom", at=0.8, gain=0.7)], dur=1.0)
r("mesa_escoba", [sfx("whoosh", dur=0.42, low=1800, high=8000, direction="down", gain=0.4), rep(sfx("card", action="deal", seed=282, gain=0.5), 3, 0.12),
                  seq("glockenspiel", "C6:0.09 E6:0.09 G6:0.3", at=0.52, vel=0.7)], dur=1.0)
r("truco_canto", [drum("cajon", stroke="bass"), drum("slapstick", gain=0.5), seq("brass", "[G4,B4,D5]:0.13 [C5,E5,G5]:0.35", at=0.13, vel=0.9, gain=0.7)], dur=0.7)
r("bingo_bola", [sfx("ball_roll", dur=0.62, speed=0.9, seed=283, gain=0.4), rep(drum("shaker", decay=0.06, gain=0.4), 7, 0.08),
                 sfx("bounce", ball="ping", bounces=3, seed=284, at=0.66)], dur=1.0)
r("bingo_tienes", [seq("marimba", "E5:0.17 B5:0.3", vel=0.6)], dur=0.5)
r("bingo_premio", [sfx("applause", size=0.4, dur=1.5, seed=285), seq("glockenspiel", "G6:0.1 B6:0.1 D7:0.1 G7:0.5", at=0.1, vel=0.6, gain=0.5)], dur=1.5)
r("tragaperras_pista", [nota("glockenspiel", "E7", 0.2, vel=0.7), seq("warm_pad", "[A3,C4,D#4,F#4]:0.5", at=0.07, vel=0.6, gain=0.6)], dur=0.6)
r("tragaperras_capitulo", [seq("chip", "G4:0.12 C5:0.12 E5:0.12 G5:0.36 E5:0.12 G5:0.16 [C5,E5,G5,C6]:0.9", vel=0.7),
                           sfx("magic", dur=0.8, density=10, freq="C7", at=1.05, gain=0.4)], dur=2.0)
r("tragaperras_cofre", [sfx("click", tone=2500), sfx("creak", dur=0.4, pitch=1.3, seed=286, at=0.05, gain=0.7),
                        sfx("knock", count=1, surface="wood", force=0.6, seed=287, at=0.47), sfx("coins", count=8, surface="wood", seed=288, at=0.55, gain=0.6)], dur=1.0)

# ================================================================== Tierra Mansa: la espesura, las dunas, los monos aulladores y los cencerros
r("amb_tm_selva", [sfx("birds", dur=14.3, species="song", seed=289, gain=0.35), sfx("birds", dur=14.3, species="trill", seed=290, gain=0.2),
                   sfx("crickets", dur=14.3, count=6, freq=4500, seed=291, gain=0.2),
                   sfx("rain", dur=14.3, intensity=0.25, seed=292, gain=0.35, fx=[trem(0.07, 0.95)]),
                   sfx("growl", dur=2.5, size=1.0, seed=293, at=7.0, gain=0.15, fx=LEJOS),
                   rep(sfx("water_drip", pitch=1.6, seed=294, gain=0.15), 8, 1.7)], dur=14.0, loop=0.3, mono=False)
r("amb_tm_dunas", [sfx("wind_howl", dur=12.3, gust=0.5, seed=295), sfx("noise", dur=12.3, color="white", gain=0.12, fx=[hp(4000), trem(0.25, 0.8)]),
                   sfx("tone", freq=96, dur=4.0, wave="saw", at=5.5, gain=0.2, fx=[lp(400), trem(7.0, 0.3), fade(1.5, 1.5)])], dur=12.0, loop=0.3, mono=False)
r("tm_mono_aullador", [sfx("growl", dur=2.6, size=1.0, seed=296), sfx("growl", dur=2.8, size=0.9, seed=297, at=0.5, gain=0.8),
                       sfx("growl", dur=2.4, size=1.0, seed=298, at=1.1, gain=0.9), sfx("growl", dur=2.0, size=0.8, seed=299, at=1.9, gain=0.6)],
  fx=[lp(1400), rev(0.35, 0.8)], dur=4.0)
r("tm_cencerro", [rep(drum("agogo", bell="low", gain=0.6), 5, 0.52), rep(drum("cowbell", at=0.22, gain=0.35), 4, 0.61),
                  rep(drum("agogo", bell="high", at=0.4, gain=0.3), 4, 0.57), sfx("footfall", surface="grass", steps=4, pace=0.6, weight=0.9, seed=300, gain=0.3)],
  fx=[rev(0.1, 0.5)], dur=2.6)

# ================================================================== los vehículos eléctricos: la puerta del autobús, los motores y la carga
r("puerta_autobus_abrir", [sfx("air_brake", dur=0.6, seed=301), sfx("noise", dur=0.7, color="pink", at=0.12, gain=0.2, fx=[bp(500, 1.0), trem(23.0, 0.3)]),
                           sfx("door", at=0.88), sfx("door", at=0.95, gain=0.5), sfx("noise", dur=0.45, color="white", at=1.0, gain=0.15, fx=[hp(2500), fade(0.02, 0.3)])], dur=1.5)
r("puerta_autobus_cerrar", [sfx("beep", freq=1750, dur=0.16, wave="square", gain=0.5, fx=[lp(5000)]),
                            sfx("noise", dur=0.75, color="white", at=0.25, gain=0.35, fx=[hp(1800), fade(0.03, 0.2)]),
                            drum("stomp", at=1.0, fx=[lp(600)]), sfx("door", at=1.02, gain=0.4)], dur=1.5)
r("motor_coche_electrico", [sfx("tone", freq=560, dur=2.4, wave="sine", gain=0.5), sfx("tone", freq=1120, dur=2.4, wave="sine", gain=0.12),
                            sfx("tone", freq=3150, dur=2.4, wave="sine", gain=0.04), sfx("tire_roll", dur=2.4, speed=0.4, seed=302, gain=0.5)], dur=2.0, loop=0.3)
r("motor_autobus_electrico", [sfx("tram", dur=2.9, speed=0.3, seed=303, gain=0.6), sfx("tone", freq=180, dur=2.9, wave="saw", gain=0.3, fx=[lp(900)]),
                              sfx("tire_roll", dur=2.9, speed=0.3, seed=304, gain=0.5), sfx("noise", dur=2.9, color="pink", gain=0.06, fx=[bp(1500, 1.0), trem(0.4, 0.9)])],
  dur=2.5, loop=0.3)
r("carga_electrica", [sfx("switch", state="on", seed=305), sfx("click", tone=2300, at=0.045), sfx("beep", freq=1320, dur=0.1, at=0.25, gain=0.5),
                      sfx("beep", freq=1760, dur=0.1, at=0.37, gain=0.5), sfx("forcefield", dur=1.0, seed=306, at=0.5, gain=0.4, fx=[lp(2500), fade(0.25, 0.3)])], dur=1.5)

# ================================================================== la grada del estadio: cada lado, la vuvuzela y las broncas
# El fallo del Atlético es un «uuuh» de coro que cae (lo malo baja); el del rival, la grada que suelta el aire y pita; el gol
# del rival, un murmullo apagado con los visitantes lejos (muf); la tarjeta al rival, «fue-ra» con palmas.
r("estadio_ocasion_propia", [sfx("crowd", mood="cheer", size=1.0, dur=1.0, lang="es", seed=281, gain=0.5, fx=[fade(0.3, 0.3)]),
                             seq("choir", "E4:0.5 C4:0.6 A3:1.0", vel=0.6, vowel="u", gain=0.8, fx=[fade(0.2, 0.5)]),
                             drum("clap", at=1.9, gain=0.35), drum("clap", at=2.05, gain=0.35), drum("clap", at=2.2, gain=0.35)], fx=[rev(0.3, 0.9)], dur=2.6)
r("estadio_ocasion_rival", [sfx("crowd", mood="murmur", size=1.0, dur=0.6, lang="es", seed=282, gain=0.6),
                            sfx("noise", dur=1.4, color="pink", at=0.55, gain=0.6, fx=[bp(900, 0.6), fade(0.02, 1.0)]),
                            sfx("applause", size=0.4, dur=1.4, seed=283, at=0.9, gain=0.4)]
  + [nota("whistle", n, 0.35, at=t, vel=0.7, gain=0.25) for n, t in (("C7", 1.0), ("A6", 1.3), ("B6", 1.6))], fx=[rev(0.3, 0.9)], dur=2.3)
r("estadio_gol_rival", [sfx("crowd", mood="murmur", size=1.0, dur=3.0, lang="es", seed=284, gain=0.5, fx=[lp(900), fade(0.0, 0.8)]),
                        sfx("crowd", mood="cheer", size=0.3, dur=2.6, lang="es", seed=285, at=0.4, gain=0.35, fx=[muf(0.8)])]
  + [drum("taiko", tune=60, at=t, gain=0.25, fx=[muf(0.8)]) for t in (0.8, 1.25, 1.7, 2.15)], fx=[rev(0.3, 0.9)], dur=3.2)
r("estadio_tarjeta_rival", [voz("fue ra", lang="es", voice="male", rate=0.8, at=0.15, gain=0.6), voz("fue ra", lang="es", voice="female", rate=0.8, at=0.17, gain=0.4),
                            voz("fue ra", lang="es", voice="male", rate=0.8, at=1.05, gain=0.6), voz("fue ra", lang="es", voice="female", rate=0.8, at=1.07, gain=0.4),
                            sfx("crowd", mood="cheer", size=0.8, dur=2.4, lang="es", seed=286, gain=0.25)]
  + [drum("clap", at=0.15 + 0.3 * k, gain=0.4) for k in range(8)], fx=[rev(0.3, 0.9)], dur=2.6)
r("vuvuzela", [nota("kazoo", "C4", 1.5, vel=1.0, gain=0.7, fx=[vib(5.5, 0.15), trem(3.0, 0.15)]), nota("trumpet", "C4", 1.5, vel=1.0, gain=0.5, mute=0.6)], dur=1.6)
r("estadio_lanzamiento", [sfx("whoosh", dur=0.55, low=500, high=3500, direction="down", gain=0.6), sfx("hit", dur=0.2, tone=90, crunch=0.2, at=0.62, gain=0.7, fx=[lp(800)]),
                          sfx("crowd", mood="boo", size=0.7, dur=1.6, lang="es", seed=287, at=0.75, gain=0.45)]
  + [nota("whistle", n, 0.3, at=t, vel=0.7, gain=0.2) for n, t in (("B6", 1.0), ("C7", 1.4))], fx=[rev(0.25, 0.8)], dur=2.4)
r("estadio_altercado", [sfx("scream", voice="male", fear=0.2, dur=0.5, vowel="e", seed=288, gain=0.6), sfx("scream", voice="male", fear=0.35, dur=0.55, vowel="a", seed=289, at=0.5, gain=0.6),
                        sfx("scream", voice="female", fear=0.3, dur=0.45, vowel="e", seed=290, at=1.4, gain=0.45),
                        sfx("punch", dur=0.2, at=0.55, gain=0.7), sfx("punch", dur=0.2, at=1.15, gain=0.6), sfx("hit", dur=0.25, tone=140, crunch=0.6, at=1.7, gain=0.5),
                        sfx("crowd", mood="murmur", size=0.8, dur=2.6, lang="es", seed=291, gain=0.35)], fx=[rev(0.25, 0.8)], dur=2.8)

# ================================================================== los sucesos del campo y del mar
# Los animales extraviados (genny no tiene oveja, gallina, caballo ni cerdo: se hacen con voces de otros, cambiadas de tono
# y con el temblor de cada uno) y lo que suena en el mar: la radio que pide socorro, el silbato del náufrago, el casco a la
# deriva y los garfios del abordaje.
def tono(semitonos):
    return {"type": "pitch", "semitones": semitonos}


r("oveja", [sfx("moo", dur=0.75, pitch=1.3, seed=310, fx=[tono(14), trem(7.5, 0.5)]),
            sfx("moo", dur=0.85, pitch=1.25, seed=311, at=1.05, fx=[tono(13), trem(7.5, 0.5)])], dur=2.0)
r("gallina", [sfx("quack", quacks=4, seed=312, fx=[tono(6), bp(1500, 0.7)]),
              sfx("quack", quacks=1, seed=313, at=1.0, fx=[tono(9), vib(6.0, 0.6), bp(1700, 0.7)])], dur=1.9)
r("caballo_relincho", [sfx("scream", voice="child", fear=1.0, dur=1.2, vowel="e", seed=314, fx=[vib(18.0, 0.9), lp(5000)]),
                       sfx("sniff", count=2, seed=315, at=1.6, fx=[tono(-5)])], dur=2.3)
r("cerdo", [sfx("grunt", voice="male", kind="effort", seed=316, fx=[tono(-6), trem(35.0, 0.4)]),
            sfx("grunt", voice="male", kind="effort", seed=317, at=0.42, fx=[tono(-4), trem(35.0, 0.4)]),
            sfx("grunt", voice="male", kind="pain", seed=318, at=0.8, fx=[tono(-7), trem(30.0, 0.4)]),
            sfx("sniff", count=2, seed=319, at=1.1, gain=0.5, fx=[tono(-8)])], dur=1.5)
r("mar_socorro", [sfx("static", dur=2.2, color="pink", gain=0.25, fx=[bp(1800, 0.6)]), sfx("click", tone=4000),
                  sfx("alarm", freq=1300, freq2=2200, rate=3.7, dur=1.7, wave="square", at=0.15, gain=0.5, fx=[bp(1800, 0.8)]),
                  sfx("click", tone=3500, at=2.1, gain=0.7)], dur=2.2)
r("naufrago_silbato", [sfx("police_whistle", blasts=3, dur=0.38, seed=320, gain=0.8, fx=[lp(6000)]),
                       sfx("waves", dur=2.2, size=0.2, period=2.0, seed=321, gain=0.35)], dur=2.2)
r("barco_deriva", [sfx("creak", dur=0.9, pitch=0.3, seed=322, at=0.1), sfx("creak", dur=1.0, pitch=0.42, seed=323, at=1.3, gain=0.8),
                   sfx("knock", count=1, surface="wood", force=0.5, seed=324, at=0.7, gain=0.6), sfx("knock", count=2, surface="wood", force=0.4, seed=325, at=1.9, gain=0.5),
                   sfx("waves", dur=2.6, size=0.3, period=2.4, seed=326, gain=0.5)], dur=2.6)
r("abordaje", [sfx("knock", count=1, surface="metal", force=1.0, seed=327), sfx("knock", count=1, surface="metal", force=0.9, seed=328, at=0.38),
               sfx("creak", dur=0.3, pitch=1.6, seed=329, at=0.8, gain=0.5), sfx("creak", dur=0.3, pitch=1.8, seed=330, at=1.05, gain=0.5),
               sfx("hit", dur=0.2, tone=80, crunch=0.6, at=1.45)], dur=2.0)

# ================================================================== el trabajo de periodista y el furgón blindado robado
# La redacción es gente y teclados con un teléfono al fondo; el tecleo de la crónica, largo, con la barra y el punto y aparte;
# la grabadora, su botón, la cinta y una voz. La radial chilla y muerde en bucle; la caja cede con metal y bisagras; la tinta, petardo y spray.
_tec = [0.0, 0.1, 0.19, 0.3, 0.4, 0.72, 0.8, 0.9, 1.0, 1.1, 1.18, 1.5, 1.6, 1.7, 1.78, 1.9]
r("pr_redaccion", [sfx("crowd", mood="murmur", size=0.35, dur=3.2, lang="es", seed=307, gain=0.6)]
  + [sfx("keyboard", seed=308 + i, at=0.2 + t, gain=0.35) for i, t in enumerate(_tec[:10])]
  + [sfx("phone_ring", dur=0.9, pattern="single", seed=320, at=0.9, gain=0.2, fx=LEJOS), sfx("paper", action="turn", seed=321, at=1.6, gain=0.3)], dur=3.2)
r("pr_teclear", [sfx("keyboard", seed=322 + i, at=t, gain=0.8) for i, t in enumerate(_tec)]
  + [sfx("keyboard", key="space", seed=340, at=0.55), sfx("keyboard", key="space", seed=341, at=1.32), sfx("keyboard", key="enter", seed=342, at=2.15)], dur=2.4)
r("pr_entrevista", [sfx("switch", state="on", seed=343), sfx("noise", dur=1.8, color="white", at=0.08, gain=0.05, fx=[hp(3000), fade(0.05, 0.1)]),
                    sfx("crowd", mood="murmur", size=0.02, dur=1.4, lang="es", seed=344, at=0.3, gain=0.8, fx=[bp(1200, 0.7)]),
                    sfx("switch", state="off", seed=345, at=1.9, gain=0.6)], dur=2.0)
r("fb_radial", [sfx("engine", rpm=180, dur=2.4, gain=0.4, fx=[lp(3000)]), sfx("noise", dur=2.4, color="white", gain=0.6, fx=[hp(2500), trem(1.8, 0.4)]),
                sfx("tone", freq=3400, dur=2.4, wave="sine", gain=0.12, fx=[vib(1.8, 0.1)]),
                rep(sfx("click", tone=9000, gain=0.25), 30, 0.07)], dur=2.0, loop=0.2)
r("fb_abrir", [sfx("hit", dur=0.4, tone=140, crunch=0.6), sfx("cell_door", size=0.9, seed=346, at=0.5, gain=0.8),
               sfx("creak", dur=1.1, pitch=0.9, seed=347, at=0.8, gain=0.6), sfx("hit", dur=0.5, tone=95, crunch=0.3, at=1.95, gain=0.9)], dur=2.6)
r("fb_tinta", [sfx("pop", freq=300), sfx("spray", dur=1.2, shake=0.2, seed=348, at=0.03, gain=0.6),
               rep(sfx("water_drip", pitch=1.2, seed=349, gain=0.25), 6, 0.2)], dur=1.8)

# ================================================================== el campo, la caza, la pesca y el ring clandestino (1.8.9)
# Las máquinas del monte son motores pequeños (engine rápido) con su cadena o su hilo; la madera cruje (creak) y salta
# (wood_crack); el agua son gotas y chapoteos; los animales salen de growl, howl, bark y grunt cambiados de tono; la
# caracola es una trompa grave y hueca. Todo con poco agudo, para auriculares.
_hoja = [hp(1200), lp(6000)]
r("arbol_cae", [sfx("engine", rpm=165, dur=1.0, gain=0.55, fx=[lp(3500), fade(0.05, 0.1)]), sfx("noise", dur=1.0, color="white", gain=0.15, fx=[bp(2500, 0.8), fade(0.05, 0.1)]),
                sfx("engine", rpm=50, dur=0.5, at=1.0, gain=0.4, fx=[lp(1500), fade(0.0, 0.4)]),
                sfx("creak", dur=0.85, pitch=0.35, seed=351, at=1.0, gain=0.7), sfx("wood_crack", size=1.0, seed=352, at=1.85),
                sfx("whoosh", dur=0.7, low=200, high=2500, direction="down", at=1.95, gain=0.5), sfx("noise", dur=0.7, color="pink", at=1.95, gain=0.25, fx=_hoja + [fade(0.6, 0.05)]),
                sfx("hit", dur=0.8, tone=48, crunch=0.4, at=2.68), sfx("noise", dur=0.6, color="pink", at=2.7, gain=0.3, fx=_hoja + [fade(0.0, 0.5)])], dur=3.4)
r("sierra_cinta", [sfx("tone", freq=100, dur=3.0, wave="sine", gain=0.35, fx=[fade(0.3, 0.25)]), sfx("tone", freq=200, dur=3.0, wave="sine", gain=0.15, fx=[fade(0.3, 0.25)]),
                   sfx("noise", dur=3.0, color="white", gain=0.08, fx=[bp(3000, 1.0), fade(0.3, 0.25)]),
                   sfx("noise", dur=2.1, color="pink", at=0.45, gain=0.45, fx=[bp(2000, 0.6), trem(140.0, 0.6), fade(0.15, 0.12)]),
                   sfx("noise", dur=2.1, color="brown", at=0.45, gain=0.3, fx=[lp(1200), fade(0.15, 0.12)])], dur=3.0)
r("desbrozadora", [sfx("engine", rpm=210, dur=3.0, gain=0.5, fx=[lp(3500), trem(0.55, 0.35), fade(0.2, 0.3)]),
                   sfx("noise", dur=3.0, color="white", gain=0.2, fx=[bp(2500, 0.8), trem(30.0, 0.5), fade(0.2, 0.3)]),
                   rep(sfx("click", tone=3500, gain=0.12), 40, 0.065)], dur=3.0)
r("estanque_peces", [rep(sfx("water_drip", pitch=1.8, seed=353, gain=0.18), 14, 0.035),
                     sfx("splash", size=0.2, seed=354, at=0.45, gain=0.6), sfx("splash", size=0.15, seed=355, at=0.8, gain=0.5),
                     sfx("splash", size=0.25, seed=356, at=1.1, gain=0.6), sfx("splash", size=0.12, seed=357, at=1.45, gain=0.45),
                     sfx("bubble", freq=500, at=0.95, gain=0.25), sfx("bubble", freq=420, at=1.6, gain=0.2)], dur=2.0)
r("red_cosecha", [sfx("whoosh", dur=0.6, low=300, high=2500, direction="up", gain=0.5), sfx("splash", size=0.7, seed=360, at=0.05, gain=0.6),
                  sfx("stream", dur=1.7, flow=0.8, seed=361, at=0.35, gain=0.5, fx=[fade(0.05, 1.2)]),
                  rep(sfx("water_drip", pitch=1.1, seed=362, gain=0.15), 10, 0.15)]
  + [sfx("punch", dur=0.1, at=t, gain=0.35, fx=[lp(1800)]) for t in (0.6, 0.82, 1.0, 1.25, 1.5, 1.7, 1.9)], dur=2.2)
r("ahumadero", [sfx("fire", dur=3.0, crackle=0.65, seed=363, fx=[lp(5000)]), sfx("noise", dur=3.0, color="pink", gain=0.05, fx=[bp(2500, 0.8), fade(0.2, 0.3)])], dur=3.0)
r("lata_cierre", [sfx("knock", count=1, surface="metal", force=0.5, seed=364, at=0.05, gain=0.6),
                  sfx("engine", rpm=90, dur=1.1, at=0.2, gain=0.4, fx=[bp(800, 0.7), fade(0.1, 0.15)]),
                  sfx("tone", freq=1180, dur=0.65, wave="sine", at=0.5, gain=0.08, fx=[trem(30.0, 0.5), fade(0.1, 0.1)]),
                  sfx("noise", dur=0.65, color="white", at=0.5, gain=0.12, fx=[bp(3000, 1.0), fade(0.1, 0.1)]),
                  sfx("hit", dur=0.15, tone=900, crunch=0.3, at=1.4, gain=0.6), sfx("noise", dur=0.35, color="pink", at=1.5, gain=0.15, fx=[bp(1200, 0.8), fade(0.0, 0.3)])], dur=2.0)
r("ring_clandestino", [sfx("crowd", mood="cheer", size=0.3, dur=7.6, lang="es", seed=365, gain=0.6, fx=[lp(3000)]),
                       sfx("crowd", mood="murmur", size=0.4, dur=7.6, lang="es", seed=366, gain=0.5, fx=[lp(2500)])]
  + [sfx("scream", voice="male", fear=0.15, dur=0.4, vowel="e", seed=367 + i, at=t, gain=0.3, fx=[lp(2800)]) for i, t in enumerate((0.8, 2.6, 4.1, 5.9))],
  fx=[rev(0.35, 0.3)], dur=7.0, loop=0.4)
r("cultivo_fumigar", [sfx("creak", dur=0.35, pitch=0.6, seed=371), sfx("knock", count=1, surface="wood", force=0.4, seed=372, at=0.32, gain=0.5),
                      sfx("creak", dur=0.35, pitch=0.62, seed=373, at=0.45), sfx("knock", count=1, surface="wood", force=0.4, seed=374, at=0.77, gain=0.5),
                      sfx("spray", dur=1.25, shake=0.0, seed=375, at=0.9, gain=0.6, fx=[lp(6500)])], dur=2.2)
r("cultivo_abonar", [sfx("cloth", dur=0.3, weight=0.8, seed=376, gain=0.5), sfx("noise", dur=0.9, color="pink", at=0.12, gain=0.4, fx=[bp(2500, 0.7), fade(0.1, 0.3)]),
                     rep(sfx("click", tone=2500, gain=0.1), 30, 0.025),
                     sfx("footfall", surface="gravel", steps=1, weight=0.9, seed=377, at=1.15, gain=0.6), sfx("hit", dur=0.25, tone=110, crunch=0.7, at=1.42, gain=0.5),
                     sfx("footfall", surface="gravel", steps=1, weight=0.9, seed=378, at=1.7, gain=0.6), sfx("hit", dur=0.25, tone=105, crunch=0.7, at=1.97, gain=0.5)], dur=2.2)
r("frutal_poda", [sfx("click", tone=2100, at=t + 0.04, gain=0.4) for t in (0.05, 0.55, 1.0)]
  + [sfx("wood_crack", size=0.15, seed=379 + i, at=t, gain=0.6) for i, t in enumerate((0.05, 0.55, 1.0))]
  + [sfx("noise", dur=0.55, color="pink", at=1.12, gain=0.25, fx=_hoja + [fade(0.2, 0.2)]), sfx("hit", dur=0.25, tone=140, crunch=0.5, at=1.65, gain=0.5)], dur=2.2)
r("obrador_prensa", [sfx("noise", dur=3.0, color="brown", gain=0.6, fx=[lp(400), trem(0.7, 0.45), fade(0.2, 0.3)]),
                     sfx("noise", dur=3.0, color="pink", gain=0.15, fx=[bp(1500, 0.8), trem(0.7, 0.45), fade(0.2, 0.3)]),
                     sfx("creak", dur=0.9, pitch=0.3, seed=383, at=0.6, gain=0.6), sfx("creak", dur=0.8, pitch=0.28, seed=384, at=1.9, gain=0.55),
                     rep(sfx("water_drip", pitch=0.8, seed=385, gain=0.1), 6, 0.22)], dur=3.0)
r("jabali_grunido", [sfx("grunt", voice="male", kind="effort", seed=386, fx=[tono(-10), trem(30.0, 0.5)]),
                     sfx("grunt", voice="male", kind="effort", seed=387, at=0.3, fx=[tono(-9), trem(30.0, 0.5)]),
                     sfx("grunt", voice="male", kind="pain", seed=388, at=0.55, fx=[tono(-11), trem(28.0, 0.5)]),
                     sfx("sniff", count=2, seed=389, at=0.85, gain=0.5, fx=[tono(-9)]),
                     sfx("grunt", voice="male", kind="effort", seed=390, at=1.05, fx=[tono(-10), trem(30.0, 0.5)]),
                     sfx("noise", dur=1.6, color="brown", gain=0.15, fx=[lp(1500), trem(6.0, 0.6)])], fx=[lp(4500)], dur=1.6)
r("lobo_aullido", [sfx("howl", dur=2.1, pitch=1.0, seed=391, at=0.05)], fx=LEJOS + [lp(2500)], dur=2.8)
r("caza_oso", [sfx("growl", dur=1.45, size=1.0, seed=392, at=0.03)], fx=[lp(3200)], dur=1.6)
r("caza_embestida", [sfx("footfall", surface="grass", steps=7, pace=0.17, weight=1.0, seed=393, gain=0.8),
                     sfx("noise", dur=1.2, color="pink", gain=0.3, fx=_hoja + [trem(6.0, 0.7), fade(0.6, 0.05)]),
                     sfx("noise", dur=0.35, color="pink", at=1.2, gain=0.6, fx=[bp(1200, 0.6), fade(0.0, 0.3)]),
                     sfx("grunt", voice="male", kind="effort", seed=394, at=1.2, gain=0.6, fx=[tono(-9)])], dur=1.6)
r("caza_batida", [sfx("bark", size=0.7, barks=3, seed=395, gain=0.7), sfx("bark", size=0.55, barks=2, seed=396, at=0.9, gain=0.6),
                  sfx("bark", size=0.8, barks=3, seed=397, at=1.7, gain=0.7), sfx("bark", size=0.6, barks=2, seed=398, at=2.6, gain=0.6),
                  sfx("bark", size=0.65, barks=3, seed=399, at=3.2, gain=0.6),
                  sfx("scream", voice="male", fear=0.05, dur=0.6, vowel="e", seed=400, at=0.8, gain=0.4),
                  sfx("scream", voice="male", fear=0.05, dur=0.7, vowel="a", seed=401, at=2.3, gain=0.4),
                  sfx("scream", voice="female", fear=0.05, dur=0.6, vowel="e", seed=402, at=3.3, gain=0.35)], fx=LEJOS, dur=4.2)
r("caza_caracola", [nota("french_horn", "A#3", 1.55, vel=0.9, gain=0.8, fx=[vib(4.5, 0.05)]), nota("tuba", "A#2", 1.55, vel=0.6, gain=0.3),
                    sfx("noise", dur=1.55, color="pink", gain=0.06, fx=[bp(1500, 0.8), fade(0.05, 0.2)])], fx=[lp(3500), rev(0.35, 0.8)], dur=2.2)
r("pastor_electrico", [sfx("zap", dur=0.05, freq=120, at=0.02), sfx("click", tone=2500, at=0.02, gain=0.5),
                       sfx("tone", freq=100, dur=0.45, wave="square", at=0.035, gain=0.15, fx=[lp(1200), fade(0.01, 0.4)])], dur=1.0)

# ================================================================== el pelo y la ropa: peinarse, el secador, zurcir y donar (1.8.9)
# El peine son pasadas de ruido fino con las púas a tics muy seguidos (la cremallera, lenta y apagada); el secador, un
# motor pequeño (tono) con su aire (ruido) que sube de potencia tras un clic; el zurcido, la aguja que pincha, el hilo que
# roza a tirones y la tijera; la bolsa de tela, un roce de ropa y un golpe blando en el contenedor de chapa. Sin agudos.
r("peine_pelo", [sfx("noise", dur=dd, color="pink", at=t, gain=0.45, fx=[bp(2600, 0.8), lp(5500), fade(dd * 0.4, dd * 0.5)])
                 for t, dd in ((0.04, 0.4), (0.5, 0.36), (0.93, 0.44), (1.42, 0.34))]
  + [sfx("zipper", direction="down", dur=dd, seed=403 + i, at=t, gain=0.3, fx=[lp(5000)]) for i, (t, dd) in enumerate(((0.04, 0.4), (0.5, 0.36), (0.93, 0.44), (1.42, 0.34)))]
  + [sfx("knock", count=1, surface="wood", force=0.25, seed=407, at=1.84, gain=0.35, fx=[lp(4000)])], dur=2.0)
r("secador_pelo", [sfx("tone", freq=210, dur=1.8, wave="saw", gain=0.25, fx=[lp(1800), fade(0.35, 0.0)]),
                   sfx("tone", freq=280, dur=1.85, wave="saw", at=1.75, gain=0.28, fx=[lp(2000), fade(0.25, 0.4)]),
                   sfx("noise", dur=1.8, color="pink", gain=0.45, fx=[bp(1400, 0.6), lp(4000), fade(0.35, 0.0)]),
                   sfx("noise", dur=1.85, color="pink", at=1.75, gain=0.6, fx=[bp(1600, 0.6), lp(4200), fade(0.2, 0.4)])]
  + [sfx("click", tone=1800, at=t, gain=0.4) for t in (0.02, 1.75, 3.55)], fx=[trem(0.8, 0.08)], dur=4.0)
r("zurcir_ropa", [sfx("click", tone=2200, at=t, gain=0.35) for t in (0.05, 0.75, 1.45)]
  + [sfx("cloth", dur=0.12, weight=0.3, seed=408 + i, at=t + 0.01, gain=0.3) for i, t in enumerate((0.05, 0.75, 1.45))]
  + [sfx("noise", dur=0.45, color="pink", at=t + 0.1, gain=0.35, fx=[bp(2200, 1.0), trem(40.0, 0.5), fade(0.05, 0.08)]) for t in (0.05, 0.75, 1.45)]
  + [sfx("click", tone=2900, at=t, gain=0.45) for t in (2.3, 2.55)]
  + [sfx("noise", dur=0.04, color="white", at=t, gain=0.2, fx=[bp(3500, 1.5)]) for t in (2.3, 2.55)], fx=[lp(6000)], dur=3.0)
r("ropa_donar", [sfx("cloth", dur=0.5, weight=0.8, seed=411, gain=0.5), sfx("hit", dur=0.4, tone=120, crunch=0.2, at=0.62, gain=0.6, fx=[lp(900)]),
                 sfx("knock", count=1, surface="metal", force=0.3, seed=412, at=0.63, gain=0.25, fx=[lp(1500)]),
                 sfx("cloth", dur=0.4, weight=0.6, seed=413, at=0.72, gain=0.3),
                 sfx("knock", count=1, surface="metal", force=0.2, seed=414, at=1.38, gain=0.3, fx=[lp(2500)])], dur=2.0)

# ================================================================== la granja, el monte y el litoral (1.8.9)
# El tiempo del campo: la escarcha son clics finos a ráfagas y un soplo de viento; el granizo, gotas de lluvia duras,
# golpes sobre chapa y un trueno lejano. El corcho, la sal, la arena y la paja salen de golpes de madera, roces y pisadas
# en grava; las abejas, del insecto «bee» repetido; los animales del corral, del pato (quack), el ganso y el pavo (quack
# y scream cambiados de tono) y el conejo (clics y un golpe). Los motores, del motor de combustión de genny. Sin agudos.
r("helada_campo", [sfx("wind", dur=3.0, gain=0.25, fx=[lp(1500), fade(0.6, 0.8)])]
  + [rep(sfx("click", tone=3000, at=t, gain=0.12, fx=[lp(4500)]), 14, 0.025) for t in (0.15, 0.9, 1.7, 2.35)]
  + [sfx("noise", dur=1.4, color="pink", at=0.9, gain=0.3, fx=[bp(900, 0.6), fade(0.6, 0.7)])], fx=[rev(0.15, 0.6)], dur=3.0)
r("granizo_campo", [sfx("rain", dur=4.0, intensity=1.0, seed=415, gain=0.7, fx=[lp(5000), fade(1.0, 0.3)]),
                    rep(sfx("knock", count=1, surface="metal", force=0.25, seed=416, gain=0.18, fx=[lp(3500)]), 30, 0.12),
                    rep(sfx("footfall", surface="gravel", steps=1, weight=0.3, seed=417, gain=0.2), 25, 0.15),
                    sfx("thunder", dur=2.6, at=0.9, gain=0.7, fx=LEJOS)], dur=4.0)
r("corcho_descorche", [sfx("hit", dur=0.25, tone=180, crunch=0.5, at=0.05), sfx("knock", count=1, surface="wood", force=0.9, seed=418, at=0.05, gain=0.6),
                       sfx("hit", dur=0.25, tone=170, crunch=0.5, at=0.5), sfx("knock", count=1, surface="wood", force=0.9, seed=419, at=0.5, gain=0.6),
                       sfx("creak", dur=0.55, pitch=0.5, seed=420, at=0.85, gain=0.5),
                       sfx("knock", count=1, surface="wood", force=0.5, seed=421, at=1.48, gain=0.6, fx=[lp(2500)]),
                       sfx("knock", count=1, surface="wood", force=0.25, seed=422, at=1.62, gain=0.35, fx=[lp(2500)])], fx=[lp(6000)], dur=2.0)
r("sal_rastrillo", [sfx("knock", count=1, surface="wood", force=0.4, seed=423, gain=0.4),
                    sfx("footfall", surface="gravel", steps=6, pace=0.16, weight=0.4, seed=424, at=0.05, gain=0.6),
                    sfx("noise", dur=1.0, color="pink", at=0.05, gain=0.35, fx=[bp(1800, 0.7), fade(0.2, 0.3)]),
                    sfx("knock", count=1, surface="wood", force=0.4, seed=425, at=1.3, gain=0.4),
                    sfx("footfall", surface="gravel", steps=6, pace=0.16, weight=0.4, seed=426, at=1.34, gain=0.6),
                    sfx("noise", dur=1.05, color="pink", at=1.34, gain=0.35, fx=[bp(1800, 0.7), fade(0.2, 0.3)])], fx=[lp(5500)], dur=2.5)
r("marisqueo_rastro", [sfx("footfall", surface="gravel", steps=5, pace=0.17, weight=0.6, seed=427, at=0.05, gain=0.5, fx=[lp(2500)]),
                       sfx("stream", dur=0.8, flow=0.5, seed=428, at=0.6, gain=0.4, fx=[fade(0.1, 0.4)]),
                       sfx("footfall", surface="gravel", steps=5, pace=0.18, weight=0.6, seed=429, at=1.2, gain=0.5, fx=[lp(2500)]),
                       sfx("stream", dur=0.8, flow=0.5, seed=430, at=1.75, gain=0.4, fx=[fade(0.1, 0.4)])]
  + [sfx("click", tone=2200, at=t, gain=0.25) for t in (1.0, 1.07, 2.25, 2.3, 2.36)], fx=[lp(5500)], dur=2.5)
r("abejas_colmena", [sfx("knock", count=1, surface="wood", force=0.5, seed=431, at=0.3, gain=0.5),
                     sfx("insect", dur=3.0, kind="bee", seed=432, gain=0.35, fx=[fade(1.0, 0.4)]),
                     sfx("insect", dur=2.6, kind="bee", seed=433, at=0.4, gain=0.35, fx=[fade(1.0, 0.4)]),
                     sfx("insect", dur=2.2, kind="bee", seed=434, at=0.8, gain=0.35, fx=[fade(0.8, 0.4)]),
                     sfx("insect", dur=2.0, kind="bee", seed=435, at=1.0, gain=0.3, fx=[fade(0.6, 0.4)])], fx=[lp(4500)], dur=3.0)
r("ahumador_colmena", [sfx("insect", dur=3.0, kind="bee", seed=436, gain=0.15, fx=[fade(0.3, 0.3)])]
  + [sfx("breath", kind="out", dur=0.3, seed=437 + i, at=t, gain=0.5, fx=[bp(1000, 0.6)]) for i, t in enumerate((0.08, 0.55, 1.02))]
  + [sfx("creak", dur=0.5, pitch=1.4, seed=440 + i, at=t, gain=0.35) for i, t in enumerate((1.6, 2.3))]
  + [sfx("knock", count=1, surface="wood", force=0.3, seed=442 + i, at=t + 0.5, gain=0.35) for i, t in enumerate((1.6, 2.3))], fx=[lp(5500)], dur=3.0)
r("envasar_miel", [nota("glass", "D#6", 0.3, at=0.03, vel=0.5, gain=0.3), sfx("knock", count=1, surface="wood", force=0.2, seed=444, at=0.03, gain=0.3),
                   sfx("pour", dur=1.2, kind="honey", seed=445, at=0.3, gain=0.6, fx=[lp(2500)]),
                   sfx("zipper", direction="up", dur=0.3, seed=446, at=1.6, gain=0.3, fx=[lp(3500)])], dur=2.0)
r("pato", [sfx("quack", quacks=3, seed=447), sfx("quack", quacks=1, seed=448, at=0.86, fx=[tono(-1)])], fx=[lp(5000)], dur=1.5)
r("ganso", [sfx("quack", quacks=1, seed=449, fx=[tono(5), trem(30.0, 0.2)]), sfx("quack", quacks=1, seed=450, at=0.55, fx=[tono(6), trem(30.0, 0.2)]),
            sfx("caw", caws=1, seed=451, at=0.56, gain=0.35, fx=[tono(2)])], fx=[lp(5500), rev(0.12, 0.3)], dur=1.5)
r("pavo", [sfx("scream", voice="child", fear=0.3, dur=0.95, vowel="o", seed=452, at=0.08, gain=0.8, fx=[trem(18.0, 0.9), tono(3), lp(4500)])], dur=1.5)
r("conejo", [rep(sfx("click", tone=2600, gain=0.3, fx=[lp(4500)]), 8, 0.075),
             sfx("hit", dur=0.2, tone=90, crunch=0.3, at=0.72, gain=0.8), sfx("knock", count=1, surface="metal", force=0.2, seed=453, at=0.73, gain=0.2, fx=[lp(3000)])], dur=1.0)
r("cuchillo_carnicero", [sfx("knife_chop", chops=3, rate=3.6, seed=454),
                         sfx("hit", dur=0.35, tone=110, crunch=0.6, at=1.05), sfx("knock", count=1, surface="wood", force=1.0, seed=455, at=1.05, gain=0.6),
                         sfx("hit", dur=0.35, tone=105, crunch=0.6, at=1.55), sfx("knock", count=1, surface="wood", force=1.0, seed=456, at=1.55, gain=0.6)],
  fx=[lp(5500), rev(0.1, 0.3)], dur=2.0)
r("empacadora_heno", [sfx("car_engine", rpm=1150, cylinders=4, load=0.6, rough=0.4, pipe=0.006, dur=3.5, seed=457, gain=0.7),
                      sfx("noise", dur=1.9, color="pink", gain=0.25, fx=[bp(2000, 0.8), trem(8.5, 0.8), fade(0.1, 0.3)]),
                      sfx("cloth", dur=3.0, weight=0.6, seed=458, at=0.4, gain=0.3)]
  + [sfx("hit", dur=0.25, tone=70, crunch=0.3, at=t, gain=0.5) for t in (0.5, 1.12, 1.74, 2.36, 2.98)]
  + [sfx("knock", count=1, surface="metal", force=0.4, seed=459, at=2.9, gain=0.35)], fx=[lp(5000)], dur=3.5)
r("digestor_biogas", [sfx("boil", dur=3.0, rate=0.25, seed=460, gain=0.6, fx=[tono(-12), lp(1500)]),
                      sfx("noise", dur=3.0, color="pink", gain=0.12, fx=[bp(3000, 1.0), fade(0.2, 0.3)]),
                      sfx("tone", freq=50, dur=3.0, wave="saw", gain=0.2, fx=[lp(300), trem(1.1, 0.4), fade(0.2, 0.3)])], fx=[lp(5000)], dur=3.0)
r("curtir_piel", [sfx("noise", dur=0.62, color="pink", at=t, gain=0.45, fx=[bp(1300, 0.7), trem(17.0, 0.5), fade(0.2, 0.25)]) for t in (0.05, 0.85, 1.65)]
  + [sfx("creak", dur=0.2, pitch=0.6, seed=461 + i, at=t + 0.05, gain=0.3) for i, t in enumerate((0.05, 0.85, 1.65))], fx=[lp(5000)], dur=2.5)
r("compost_horca", [sfx("cloth", dur=0.25, weight=1.0, seed=464, at=0.05, gain=0.5), sfx("hit", dur=0.2, tone=100, crunch=0.2, at=0.08, gain=0.4, fx=[lp(800)]),
                    sfx("noise", dur=0.35, color="pink", at=0.35, gain=0.3, fx=[bp(2200, 0.7), fade(0.15, 0.15)]),
                    sfx("hit", dur=0.3, tone=80, crunch=0.4, at=0.75, gain=0.5, fx=[lp(1200)]),
                    sfx("cloth", dur=0.25, weight=1.0, seed=465, at=1.0, gain=0.5), sfx("hit", dur=0.2, tone=95, crunch=0.2, at=1.03, gain=0.4, fx=[lp(800)]),
                    sfx("noise", dur=0.35, color="pink", at=1.3, gain=0.3, fx=[bp(2200, 0.7), fade(0.15, 0.15)]),
                    sfx("hit", dur=0.3, tone=78, crunch=0.4, at=1.7, gain=0.5, fx=[lp(1200)])], fx=[lp(5500)], dur=2.0)
r("molino_pienso", [sfx("engine", rpm=1500, dur=3.0, gain=0.5, fx=[lp(1500), fade(0.4, 0.5)]),
                    sfx("noise", dur=2.0, color="brown", at=0.45, gain=0.5, fx=[lp(900), fade(0.2, 0.3)]),
                    sfx("geiger", dur=2.0, rate=600, seed=466, at=0.45, gain=0.3, fx=[bp(1500, 0.6), fade(0.2, 0.3)])], fx=[lp(5000), rev(0.12, 0.3)], dur=3.0)
r("hilar_rueca", [sfx("noise", dur=3.0, color="pink", gain=0.3, fx=[bp(800, 0.7), trem(1.25, 0.5), fade(0.3, 0.3)])]
  + [sfx("knock", count=1, surface="wood", force=0.5, seed=467 + i, at=0.1 + 0.8 * i, gain=0.45) for i in range(4)]
  + [sfx("creak", dur=0.12, pitch=1.2, seed=471 + i, at=0.5 + 0.8 * i, gain=0.2) for i in range(3)], fx=[lp(5000)], dur=3.0)
r("sifonar_gasoil", [sfx("breath", kind="in", dur=0.25, seed=474, at=0.05, gain=0.6), sfx("breath", kind="in", dur=0.22, seed=475, at=0.38, gain=0.6),
                     sfx("noise", dur=0.06, color="pink", at=0.68, gain=0.4, fx=[bp(1200, 0.8)]),
                     sfx("pour", dur=1.15, kind="water", seed=476, at=0.8, gain=0.6, fx=[tono(-7), lp(2500)])], fx=[lp(5500)], dur=2.0)
r("aviso_emergencia_campo", [nota("tubular_bell", "A#4", 0.9, at=t, vel=0.9 if i % 2 == 0 else 0.75) for i, t in enumerate((0.02, 0.3, 0.58, 0.86, 1.14))],
  fx=LEJOS, dur=2.0)
r("motor_cosechadora", [sfx("car_engine", rpm=1500, cylinders=6, load=0.7, rough=0.35, pipe=0.009, dur=3.6, seed=477),
                        sfx("tone", freq=60, dur=3.6, wave="sine", gain=0.25), sfx("tone", freq=120, dur=3.6, wave="sine", gain=0.12),
                        sfx("noise", dur=3.6, color="pink", gain=0.15, fx=[bp(1800, 0.8), trem(9.0, 0.8)])], fx=[lp(4500)], dur=3.0, loop=0.3)

# ================================================================== la carretera, la casa y las criptas
# El agua del puente, el túnel y el tren salen de sus generadores (stream, tire_roll, train) sin agudos; las barreras, de una
# rampa de sierra apagada; la escoba y los paños, de ruido rosa y tela; los hermanos, de la voz infantil sin palabras; los dos
# avisos del móvil, de notas cortas que no se parecen a los demás; la losa y el pincel, con un tono claro, porque el juego se
# lo sube y se lo baja.
r("intermitente_rapido", [sfx("click", tone=1800, at=t) for t in (0.0, 0.4)] + [sfx("click", tone=1500, at=t) for t in (0.2, 0.6)], dur=0.81, loop=0.01)
r("suceso_sequia", [sfx("wind", dur=3.0, gain=0.5, fx=[lp(1200), fade(0.7, 0.9)]), sfx("noise", dur=2.6, color="pink", at=0.2, gain=0.3, fx=[bp(1500, 0.6), trem(1.3, 0.7), fade(0.5, 0.8)])]
  + [sfx("wood_crack", size=0.08, seed=478 + i, at=t, gain=0.3, fx=[tono(-5), lp(2500)]) for i, t in enumerate((0.9, 1.35, 2.0))], fx=[lp(4000)], dur=3.0)
r("suceso_marea_roja", [sfx("waves", dur=3.0, size=0.35, period=1.5, seed=481, gain=0.8, fx=[lp(1500), fade(0.25, 0.6)])]
  + [sfx("bubble", freq=f, at=t, gain=0.5) for t, f in ((0.9, 220), (1.25, 170), (1.6, 260), (2.3, 190))]
  + [sfx("insect", dur=1.1, kind="bee", seed=482, at=0.7, gain=0.14, fx=[lp(2500), fade(0.4, 0.5)])], fx=[hp(110)], dur=3.0)
r("vacuna", [sfx("bubble", freq=420, at=0.03, gain=0.8), sfx("cloth", dur=0.22, weight=0.3, seed=483, at=0.35, gain=0.6), sfx("cloth", dur=0.22, weight=0.3, seed=484, at=0.62, gain=0.5),
             sfx("click", tone=1500, at=1.08, gain=0.4), sfx("noise", dur=0.18, color="pink", at=1.1, gain=0.3, fx=[bp(1800, 0.8), fade(0.02, 0.12)])], fx=[lp(4500)], dur=1.5)
r("aviso_urgente", [nota("marimba", "D4", 0.2, at=t, vel=0.95) for t in (0.0, 0.2, 0.4)] + [nota("marimba", "D3", 0.2, at=t, vel=0.9, gain=0.8) for t in (0.0, 0.2, 0.4)], dur=0.8)
r("aviso_contestar", [seq("vibraphone", "D5:0.17 A5:0.35", vel=0.55)], dur=0.6)
r("barrer_casa", [sfx("noise", dur=0.38, color="pink", at=t, gain=0.6, fx=[bp(1500, 0.6), trem(28.0, 0.4), fade(0.08, 0.2)]) for t in (0.05, 0.55, 1.05, 1.53)]
  + [sfx("knock", count=1, surface="wood", force=0.2, seed=485 + i, at=t, gain=0.25, fx=[lp(1500)]) for i, t in enumerate((0.04, 0.54, 1.04, 1.52))], fx=[lp(4500)], dur=2.0)
r("fregar_suelo", [sfx("stream", dur=0.8, flow=0.6, seed=489, gain=0.5, fx=[fade(0.05, 0.4)]), sfx("water_drip", pitch=0.8, seed=490, at=0.65, gain=0.5), sfx("water_drip", pitch=1.0, seed=491, at=0.85, gain=0.4),
                   sfx("noise", dur=0.62, color="pink", at=1.05, gain=0.45, fx=[bp(800, 0.7), fade(0.15, 0.3)]), sfx("noise", dur=0.65, color="pink", at=1.75, gain=0.45, fx=[bp(700, 0.7), fade(0.15, 0.3)]),
                   sfx("splash", size=0.08, seed=492, at=1.05, gain=0.25)], fx=[lp(4000)], dur=2.5)
r("quitar_polvo", [sfx("cloth", dur=0.2, weight=0.4, seed=493 + i, at=0.05 + 0.24 * i, gain=0.6) for i in range(4)]
  + [sfx("hit", dur=0.1, tone=160, crunch=0.1, at=t, gain=0.3, fx=[lp(900)]) for t in (1.05, 1.25)] + [sfx("cloth", dur=0.12, weight=0.7, seed=497, at=t, gain=0.6) for t in (1.04, 1.24)], fx=[lp(4500)], dur=1.5)
r("fregar_platos", [sfx("stream", dur=2.5, flow=0.7, seed=498, gain=0.4, fx=[lp(3000), fade(0.15, 0.4)]), sfx("noise", dur=1.2, color="pink", at=0.35, gain=0.25, fx=[bp(1600, 0.8), trem(4.5, 0.9), fade(0.1, 0.2)])]
  + [nota("glass", n, 0.35, at=t, vel=0.5, gain=0.3) for t, n in ((0.25, "D5"), (1.65, "F#5"), (2.0, "C#5"))]
  + [sfx("knock", count=1, surface="metal", force=0.15, seed=499, at=t, gain=0.25, fx=[lp(2500)]) for t in (1.65, 2.0)], fx=[lp(4500)], dur=2.5)
r("echar_sal", [rep(sfx("click", tone=1700, gain=0.3, fx=[lp(3000)]), 9, 0.024), sfx("noise", dur=0.25, color="pink", gain=0.45, fx=[bp(1800, 0.7), fade(0.02, 0.18)])], fx=[lp(3800)], dur=0.3)
r("altavoz_ventanilla", [sfx("click", tone=1000), sfx("hit", dur=0.12, tone=110, crunch=0.1, at=0.02, gain=0.5), sfx("noise", dur=0.85, color="pink", at=0.08, gain=0.35, fx=[bp(1100, 0.8), fade(0.05, 0.4)]),
                         sfx("tone", freq=100, dur=0.85, wave="saw", at=0.08, gain=0.15, fx=[lp(600), fade(0.05, 0.4)])], fx=[lp(3500)], dur=1.0)
r("hermanos_pelea", [sfx("scream", voice="child", fear=0.2, dur=0.35, vowel="e", seed=500, at=0.05, gain=0.6), sfx("scream", voice="child", fear=0.2, dur=0.35, vowel="a", seed=501, at=0.45, gain=0.55, fx=[tono(-3)]),
                     sfx("scream", voice="child", fear=0.25, dur=0.4, vowel="e", seed=502, at=0.85, gain=0.6), sfx("scream", voice="child", fear=0.2, dur=0.4, vowel="o", seed=503, at=1.05, gain=0.5, fx=[tono(-3)]),
                     sfx("cloth", dur=0.5, weight=0.6, seed=504, at=0.3, gain=0.5), sfx("knock", count=1, surface="wood", force=0.5, seed=505, at=1.6, gain=0.5), sfx("knock", count=1, surface="wood", force=0.25, seed=506, at=1.74, gain=0.3)],
  fx=[lp(3500), rev(0.1, 0.3)], dur=2.0)
r("hermanos_juegan", [sfx("footfall", surface="wood", steps=6, pace=0.15, weight=0.3, seed=507, gain=0.5, fx=[lp(2500)]), voz("ja ja ja ji", lang="es", voice="child", rate=1.4, at=0.55, gain=0.7),
                      sfx("footfall", surface="wood", steps=6, pace=0.14, weight=0.3, seed=508, at=1.1, gain=0.4, fx=[lp(2500)]), voz("ji ji ji ji", lang="es", voice="child", rate=1.5, pitch=340, at=1.4, gain=0.7)],
  fx=[lp(4000), rev(0.1, 0.3)], dur=2.5)
r("bano_nino", [sfx("splash", size=0.25, seed=509, gain=0.6), sfx("splash", size=0.2, seed=510, at=0.55, gain=0.5), sfx("splash", size=0.25, seed=511, at=1.35, gain=0.5), voz("ja ja ji", lang="es", voice="child", rate=1.4, at=0.85, gain=0.6)]
  + [sfx("water_drip", pitch=x, seed=512 + i, at=t, gain=0.4) for i, (t, x) in enumerate(((1.75, 0.9), (2.0, 1.1), (2.2, 0.8)))], fx=[lp(4000), rev(0.2, 0.4)], dur=2.5)
r("puente_agua", [sfx("stream", dur=8.3, flow=0.8, seed=515, fx=[lp(1500)]), sfx("noise", dur=8.3, color="brown", gain=0.3, fx=[lp(500)])], fx=[hp(80)], dur=8.0, loop=0.3)
r("puente_junta", [sfx("hit", dur=0.12, tone=85, crunch=0.3, at=t, gain=g) for t, g in ((0.0, 1.0), (0.16, 0.8))]
  + [sfx("knock", count=1, surface="metal", force=0.4, seed=516 + i, at=t, gain=0.35, fx=[lp(1500)]) for i, t in enumerate((0.0, 0.16))], fx=[lp(3000)], dur=0.4)
r("tunel_dentro", [sfx("tire_roll", dur=7.3, speed=0.5, gain=0.6, fx=[lp(900)]), sfx("noise", dur=7.3, color="brown", gain=0.3, fx=[lp(350)]), sfx("noise", dur=7.3, color="pink", gain=0.6, fx=[bp(230, 2.0)])],
  fx=[rev(0.25, 0.8), hp(70)], dur=7.0, loop=0.3)
r("avion_cielo", [sfx("tire_roll", dur=8.3, speed=0.4, gain=0.9, fx=[lp(380)]), sfx("tire_roll", dur=8.3, speed=0.8, gain=0.9, fx=[bp(480, 0.6)])], fx=[rev(0.3, 0.9), hp(150), lp(1300)],
  dur=8.0, loop=0.3)
r("tunel_boca", [sfx("whoosh", dur=0.6, low=90, high=700, direction="down"), sfx("hit", dur=0.3, tone=55, crunch=0.1, at=0.05, gain=0.7, fx=[lp(400)])], fx=[lp(2000)], dur=0.8)
r("barrera_baja", [sfx("sweep_down", start=230, end=150, dur=1.5, wave="saw", gain=0.45, fx=[lp(800), trem(11.0, 0.25), fade(0.05, 0.05)]), sfx("noise", dur=1.5, color="pink", gain=0.12, fx=[bp(900, 0.8)]),
                   sfx("knock", count=1, surface="metal", force=0.6, seed=518, at=1.55, gain=0.6, fx=[lp(2000)]), sfx("hit", dur=0.2, tone=95, crunch=0.2, at=1.55, gain=0.7)], fx=[lp(3500)], dur=2.0)
r("barrera_sube", [sfx("sweep_up", start=150, end=230, dur=1.6, wave="saw", gain=0.45, fx=[lp(800), trem(11.0, 0.25), fade(0.05, 0.05)]), sfx("noise", dur=1.6, color="pink", gain=0.12, fx=[bp(900, 0.8)]),
                   sfx("hit", dur=0.15, tone=120, crunch=0.1, at=1.65, gain=0.45)], fx=[lp(3500)], dur=2.0)
r("barrera_rota", [sfx("wood_crack", size=0.5, seed=519), sfx("hit", dur=0.3, tone=85, crunch=0.7, gain=0.9), sfx("knock", count=1, surface="metal", force=0.6, seed=520, at=0.03, gain=0.35, fx=[lp(2200)]),
                   sfx("knock", count=2, surface="wood", force=0.5, seed=521, at=0.42, gain=0.45), sfx("knock", count=1, surface="wood", force=0.3, seed=522, at=0.76, gain=0.35)], fx=[lp(4000)], dur=1.0)
r("tren_cruza", [sfx("train", dur=7.3, speed=0.7, seed=523, fx=[lp(2200)]), sfx("noise", dur=7.3, color="brown", gain=0.3, fx=[lp(300)])], fx=[hp(60)], dur=7.0, loop=0.3)
r("coche_pasa", [sfx("whoosh", dur=0.75, low=150, high=1400, gain=0.7), sfx("tire_roll", dur=0.8, speed=0.7, gain=0.6, fx=[lp(1800), fade(0.3, 0.4)])], fx=[hp(90), lp(3000)], dur=0.8)
r("limpiaparabrisas", [sfx("noise", dur=0.62, color="pink", at=t, gain=0.5, fx=[bp(c, 0.8), fade(0.15, 0.25)]) for t, c in ((0.12, 900), (1.12, 750))]
  + [sfx("hit", dur=0.09, tone=t, crunch=0.0, at=a, gain=0.45, fx=[lp(700)]) for a, t in ((0.04, 130), (1.04, 115))]
  + [sfx("tone", freq=90, dur=2.1, wave="saw", gain=0.05, fx=[lp(350)])], fx=[lp(3000)], dur=2.05, loop=0.05)
r("cripta_losa", [nota("marimba", "E4", 0.3, vel=0.9), sfx("knock", count=1, surface="wood", force=0.6, seed=524, gain=0.4, fx=[lp(2500)])], fx=[rev(0.12, 0.4)], dur=0.4)
r("cripta_losa_cae", [sfx("noise", dur=0.3, color="pink", gain=0.4, fx=[bp(500, 0.8), fade(0.05, 0.1)]), sfx("hit", dur=0.4, tone=60, crunch=0.6, at=0.25), sfx("knock", count=1, surface="wood", force=0.9, seed=525, at=0.25, gain=0.6, fx=[lp(1500)])]
  + [sfx("knock", count=1, surface="wood", force=0.3, seed=526 + i, at=t, gain=0.35, fx=[tono(-4), lp(1800)]) for i, t in enumerate((0.55, 0.68, 0.84))], fx=[lp(3500), rev(0.2, 0.6)], dur=1.0)
r("restaurar_frotar", [sfx("noise", dur=0.2, color="pink", at=t, gain=0.5, fx=[bp(c, 1.6), fade(0.05, 0.1)]) for t, c in ((0.02, 1000), (0.27, 900), (0.52, 1000), (0.77, 900))]
  + [sfx("tone", freq=f, dur=0.2, wave="triangle", at=t, gain=0.12, fx=[trem(35.0, 0.6), fade(0.05, 0.1)]) for t, f in ((0.02, 440), (0.27, 415), (0.52, 440), (0.77, 415))], fx=[lp(3500)], dur=1.0)
r("restaurar_rompe", [sfx("noise", dur=0.12, color="pink", gain=0.4, fx=[bp(1400, 1.0)]), sfx("wood_crack", size=0.1, seed=529, at=0.1, fx=[lp(4000)]), nota("glass", "A5", 0.2, at=0.34, vel=0.5, gain=0.3), nota("glass", "E5", 0.2, at=0.45, vel=0.4, gain=0.25)],
  fx=[lp(4200)], dur=0.6)

# ================================================================== colas recortadas
# El eco y la reverberación alargan algunos sonidos mucho más que el original del juego: se cortan donde la cola baja
# de este nivel (dB), para que duren lo que deben y no se pisen al repetirse.
COLAS = {"baliza_marcador": -30, "gps_recalcula": -35, "paso_nivel": -35, "ecosonda": -35, "pecio_sonar": -25, "tiros_lejanos": -35,
         "boletin_radio": -35, "social_eco": -35, "ajedrez_jaque": -30, "pasos_nave": -35, "estadio_gol": -35, "estadio_pitos": -35,
         "megafonia_estadio": -35, "po_mazo": -35, "timbre_clase": -35, "ferry_bocina": -35, "jaula_mina": -35, "alarma_fuga": -35,
         "timbre_carcel": -35, "estres_alivio": -35, "testamento_lectura": -35, "voz_corazon": -35, "tomar_keta": -35}
for _n, _c in COLAS.items():
    RECETAS[_n]["fx"].append({"type": "trim", "threshold": _c})


# ------------------------------------------------------------------ las dos órdenes
def recetas(carpeta):
    from juego import sintesis
    nombres = set(sintesis.generar())
    falta = sorted(nombres - set(RECETAS))
    sobra = sorted(set(RECETAS) - nombres)
    if falta or sobra:
        raise SystemExit(f"Recetas que faltan: {falta}. Que sobran: {sobra}")
    os.makedirs(carpeta, exist_ok=True)
    lote = {"out_dir": os.path.join(carpeta, "wav"), "sounds": [RECETAS[n] for n in sorted(RECETAS)]}
    ruta = os.path.join(carpeta, "genny_lote.json")
    with open(ruta, "w", encoding="utf-8", newline="\n") as f:
        json.dump(lote, f, ensure_ascii=False, indent=1)
    print(f"{len(RECETAS)} recetas en {ruta}")


def montar(carpeta, destino):
    """Los WAV de genny pasan a FLAC con el nombre de cada sonido del juego, más pack.json y CREDITOS.txt."""
    from juego import sintesis
    wav = os.path.join(carpeta, "wav")
    os.makedirs(destino, exist_ok=True)
    hechos = []
    for n in sorted(RECETAS):
        d = sintesis.leer_audio(os.path.join(wav, n + ".wav"), mono=False)
        sintesis.escribir_audio(os.path.join(destino, n), d)
        hechos.append(n)
    with open(os.path.join(destino, "pack.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"nombre": "Genny", "descripcion": "Todos los sonidos del juego hechos con genny, un generador de sonidos por síntesis: nada grabado, todo original.",
                   "licencia": "Sonidos generados para Puerto Bravo con genny", "grabaciones": 0, "originales_del_juego": 0, "sintetizados_con_genny": len(hechos),
                   "autor": "Generado para Puerto Bravo con genny (github.com/ogomez92/genny)", "igualar": True}, f, ensure_ascii=False, indent=2)
    lineas = ["PACK DE SONIDOS «GENNY» PARA PUERTO BRAVO", "",
              f"Los {len(hechos)} sonidos del juego, todos generados con genny, un generador de sonidos por síntesis.",
              "No hay grabaciones ni sonidos del juego: cada uno sale de una receta de genny (herramientas\\pack_genny.py).", "",
              "INSTALAR PARA PROBARLO", "  Copia esta carpeta entera dentro de data\\sonidos del juego y elígela en",
              "  Opciones, Sonido y música, Pack de sonidos.", "", "DE DÓNDE SALE", "  https://github.com/ogomez92/genny"]
    with open(os.path.join(destino, "CREDITOS.txt"), "w", encoding="utf-8-sig", newline="\r\n") as f:
        f.write("\n".join(lineas) + "\n")
    print(f"{len(hechos)} sonidos en {destino}")


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "recetas":
        recetas(sys.argv[2])
    elif len(sys.argv) >= 4 and sys.argv[1] == "montar":
        montar(sys.argv[2], sys.argv[3])
    else:
        print(__doc__)
