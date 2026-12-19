"""Las enfermedades crónicas y sus causas: salen por lo que vive tu personaje, y el chequeo solo encuentra lo que hay.

Opción «cronicas_origen» (Opciones, Vida, reputación y consecuencias), con «Chequeos y enfermedades crónicas» encendida:

- «causas», lo de serie. Cada medianoche, si no tienes ninguna, cada crónica de los datos puede empezar según sus
  causas: la edad, el peso y la poca forma (con «Un cuerpo que cambia»), el estrés (con el estrés de la mente), las
  noches de pasarte con el alcohol, las drogas, las heridas graves que te llevan a urgencias y el aire sucio de la
  ciudad (con la contaminación). Cada causa es un nivel de 0 a 1; cada crónica pesa las suyas, y la suma da la
  probabilidad de ese día. Sin causas, nada: un personaje joven y sano no enferma de nada crónico. Al empezar, unos días
  no se nota (latencia_dias); el chequeo ya la encuentra. Después da síntomas de vez en cuando, y sin medicación quita
  salud y ánimo cada día; el médico de cabecera la ve entonces. El médico de cabecera y el chequeo miran lo mismo: si
  hay algo, lo dicen los dos (el de cabecera, si aún no se nota, te manda al chequeo); si no hay nada, los dos te ven
  bien, y si una causa ya pesa, los dos te avisan de lo que tienes que vigilar.
- «azar», como antes: el chequeo, a veces, te encuentra algo al azar (cronica_pct de vida_mas).

Una crónica que encontró un chequeo al azar (de una partida de antes, o de la opción «azar») no tiene causa: con
«causas», a la medianoche siguiente te llaman del hospital para decirte que fue un error, y te la quitan (si antes vas al
médico de cabecera o te haces un chequeo, te lo dicen allí).

Los números y las frases, en los datos (evolucion.json, sección cronicas_causas); las enfermedades y lo que pesa cada
causa, en la sección enfermedades_cronicas; todo, también en el editor. Lo guardado va en j.vida_mas
(estado_evolucion.py). Lo llaman vida_mas (cada medianoche y el chequeo) y salud (el médico de cabecera, las copas y
las heridas). Solo sin conexión, como el resto de vida_mas.
"""
from . import mente
from .i18n import tr
from .ajustes import Ajustes

AJ = Ajustes("cronicas_causas", {
    "riesgo_dia": 0.5, "latencia_dias": 10, "sintoma_cada": 3, "aviso_nivel": 0.4,
    "edad_desde": 45, "edad_hasta": 80, "peso_alto": 70, "forma_baja": 20, "estres_alto": 60,
    "excesos_tope": 10, "excesos_olvido_pct": 3, "heridas_tope": 5, "heridas_olvido_pct": 2, "aire_desde": 50,
}, {
    "frases_sintoma": [tr("{sintoma} Algo no va bien: pásate por el hospital a que te miren, con un chequeo o con el médico de cabecera.")],
    "frases_medico_cronica": [tr("El médico te escucha con calma y lo ve claro: {enf}. Necesitas su medicación cada semana; la tienes en la farmacia.")],
    "frases_medico_sospecha": [tr("El médico no te ve nada urgente, pero algo no le acaba de cuadrar. Te aconseja un chequeo completo en el hospital.")],
    "frases_sigue": [tr("Sigues con {enf}. Con tu medicación de cada semana lo llevas bien; sin ella, se nota.")],
    "frases_aviso": [tr("Estás bien, pero hay algo que vigilar: {consejo}")],
    "frases_error": [tr("Repasan tu historial: lo de {enf} de un chequeo anterior fue un error. No tienes nada crónico y ya no necesitas esa medicación.")],
    "frases_llamada_error": [tr("Te llaman del hospital: repasando tu historial, lo de {enf} de un chequeo anterior fue un error. No tienes nada crónico y ya no necesitas esa medicación.")],
    "consejo_edad": [tr("los años no perdonan; un chequeo de vez en cuando.")],
    "consejo_peso": [tr("te sobran unos kilos, y eso acaba en la tensión o el azúcar.")],
    "consejo_sedentario": [tr("te mueves muy poco: andar, nadar o el gimnasio te vendrían bien.")],
    "consejo_estres": [tr("vas muy estresado; descansa, o acabarás con la tensión alta.")],
    "consejo_alcohol": [tr("te pasas a menudo con el alcohol.")],
    "consejo_drogas": [tr("lo que tomas te está pasando factura.")],
    "consejo_heridas": [tr("tantas heridas graves te van a dejar secuelas.")],
    "consejo_aire": [tr("el aire de la ciudad está muy sucio y te carga los pulmones.")],
}, cero=("riesgo_dia", "latencia_dias", "excesos_olvido_pct", "heridas_olvido_pct"))

CAUSAS = ("edad", "peso", "sedentario", "estres", "alcohol", "drogas", "heridas", "aire")
MODOS = ("causas", "azar")
SIN_CAUSA = ("", "azar")                                       # el id de una crónica que encontró un chequeo al azar


def _e(**kw):
    return kw


CRONICAS_SERIE = [
    _e(id="tension", nombre=tr("la tensión alta"), sintoma=tr("Te late la cabeza y notas el pulso en las sienes."),
       factores={"edad": 1.0, "peso": 0.8, "estres": 1.0, "alcohol": 0.8, "sedentario": 0.5, "drogas": 0.5}),
    _e(id="azucar", nombre=tr("el azúcar alto"), sintoma=tr("Tienes sed a todas horas y te notas sin fuerzas."),
       factores={"edad": 0.8, "peso": 1.2, "sedentario": 0.8, "alcohol": 0.4}),
    _e(id="asma", nombre=tr("asma"), sintoma=tr("Te falta el aire al menor esfuerzo y te silba el pecho al respirar."),
       factores={"aire": 1.2, "drogas": 0.6, "edad": 0.2}),
    _e(id="espalda", nombre=tr("el dolor de espalda crónico"), sintoma=tr("La espalda te da un latigazo al agacharte y no te deja en paz."),
       factores={"heridas": 1.2, "peso": 0.5, "edad": 0.4, "sedentario": 0.3}),
]
_DATOS = {"cronicas": [dict(e) for e in CRONICAS_SERIE]}


def configurar(d):
    v = [x for x in d.get("enfermedades_cronicas", []) if isinstance(x, dict) and x.get("id") and x.get("nombre")]
    _DATOS["cronicas"] = v or [dict(e) for e in CRONICAS_SERIE]


def cronicas():
    return _DATOS["cronicas"]


def cronica(ident):
    return next((e for e in cronicas() if e["id"] == ident), None)


def modo(p):
    try:
        v = p.cfg["cronicas_origen"]
    except (KeyError, TypeError, AttributeError):
        v = "causas"
    return v if v in MODOS else "causas"


def _tramo(x, desde, hasta):
    """De 0 (en «desde» o menos) a 1 (en «hasta» o más)."""
    if hasta <= desde:
        return 1.0 if x >= hasta else 0.0
    return max(0.0, min(1.0, (float(x) - desde) / (hasta - desde)))


def niveles(p):
    """Cada causa, de 0 a 1, según lo que vive el personaje ahora."""
    j, st = p.j, p.j.vida_mas
    n = dict.fromkeys(CAUSAS, 0.0)
    n["edad"] = _tramo(p.vs_edad(), AJ("edad_desde"), AJ("edad_hasta"))
    if p.vp_cuerpo_activo():
        cuerpo = p.vp()
        n["peso"] = _tramo(cuerpo.get("peso", 50), AJ("peso_alto"), 100)
        n["sedentario"] = _tramo(AJ("forma_baja") - float(cuerpo.get("forma", 50)), 0, AJ("forma_baja"))
    if mente.estres_activo(p):
        n["estres"] = _tramo(p.mv().get("estres", 0), AJ("estres_alto"), 100)
    n["alcohol"] = min(1.0, float(st.excesos) / max(1.0, AJ("excesos_tope")))
    n["drogas"] = max([float(v) for v in (j.adiccion or {}).values()] + [0.0]) / 100.0
    n["heridas"] = min(1.0, float(st.heridas) / max(1.0, AJ("heridas_tope")))
    if p.sis.ciudad_mas.si("contaminacion"):
        n["aire"] = _tramo(p.j.ciudad_mas.aire, AJ("aire_desde"), 100)
    return n


def riesgo(p, e, n=None):
    """La probabilidad, por ciento, de que esta crónica empiece hoy."""
    n = niveles(p) if n is None else n
    f = e.get("factores") if isinstance(e.get("factores"), dict) else {}
    suma = 0.0
    for causa, peso in f.items():
        try:
            suma += n.get(causa, 0.0) * float(peso)
        except (TypeError, ValueError):
            continue
    return AJ("riesgo_dia") * suma


def _causa(e, n):
    f = e.get("factores") if isinstance(e.get("factores"), dict) else {}
    pesos = {}
    for causa, peso in f.items():
        try:
            pesos[causa] = n.get(causa, 0.0) * float(peso)
        except (TypeError, ValueError):
            continue
    return max(pesos, key=pesos.get) if pesos and max(pesos.values()) > 0 else ""


def latente(p, st):
    """Ya está, pero aún no se nota: solo la encuentra un chequeo."""
    return (st.cronica and st.cronica_id not in SIN_CAUSA and not st.diagnosticada
            and int(p.dia) - int(st.cronica_dia) < AJ.entero("latencia_dias"))


def se_nota(p, st):
    return bool(st.cronica) and not latente(p, st)


# ---------------------------------------------------------------------- lo que la provoca
def al_exceso(p):
    """Una noche de pasarte con el alcohol (salud.al_beber)."""
    p.j.vida_mas.excesos = float(p.j.vida_mas.excesos) + 1.0


def al_herida(p):
    """Una herida grave que te lleva a urgencias (salud.al_caer)."""
    p.j.vida_mas.heridas = float(p.j.vida_mas.heridas) + 1.0


def al_dia(p, azar):
    """Cada medianoche (vida_mas): lo vivido se va olvidando, una crónica puede empezar y la que hay da síntomas."""
    st = p.j.vida_mas
    st.excesos = max(0.0, float(st.excesos) * (1.0 - AJ("excesos_olvido_pct") / 100.0))
    st.heridas = max(0.0, float(st.heridas) * (1.0 - AJ("heridas_olvido_pct") / 100.0))
    if modo(p) != "causas":
        return
    if st.cronica and st.cronica_id in SIN_CAUSA:                 # la de un chequeo al azar: el hospital avisa de que fue un error
        enf = st.cronica
        quitar(p)
        p.son("movil", cat="interfaz", vol=0.6)
        p.decir(AJ.frase("frases_llamada_error", rng=azar, enf=enf))
        return
    if st.cronica:
        dias = int(p.dia) - int(st.cronica_dia)
        if (st.cronica_id not in SIN_CAUSA and not st.diagnosticada and dias >= AJ.entero("latencia_dias")
                and (dias - AJ.entero("latencia_dias")) % max(1, AJ.entero("sintoma_cada")) == 0):
            e = cronica(st.cronica_id)
            if e is not None:
                p.son("prot_queja", cat="interfaz", vol=0.5)
                p.decir(AJ.frase("frases_sintoma", rng=azar, sintoma=e.get("sintoma", "")))
        return
    n = niveles(p)
    for e in cronicas():
        r = riesgo(p, e, n)
        if r > 0 and azar.random() * 100 < r:
            empezar(p, e, _causa(e, n))
            return


def empezar(p, e, causa=""):
    """Empieza una crónica, sin que se note todavía."""
    st = p.j.vida_mas
    st.cronica, st.cronica_id, st.cronica_causa = e["nombre"], e["id"], causa
    st.cronica_dia, st.diagnosticada, st.medicada = int(p.dia), False, -1


def quitar(p):
    st = p.j.vida_mas
    st.cronica, st.cronica_id, st.cronica_causa, st.cronica_dia, st.diagnosticada, st.medicada = "", "", "", -1, False, -1


# ---------------------------------------------------------------------- lo que dicen el médico y el chequeo
def _error(p, st):
    """Con «causas», una crónica sin causa (de un chequeo al azar) se repasa y se quita. Devuelve lo que se dice, o ""."""
    if modo(p) != "causas" or not st.cronica or st.cronica_id not in SIN_CAUSA:
        return ""
    enf = st.cronica
    quitar(p)
    return AJ.frase("frases_error", enf=enf)


def consejo(p):
    """Lo que hay que vigilar, si alguna causa ya pesa (la que más), o ""."""
    if modo(p) != "causas":
        return ""
    n = niveles(p)
    causa = max(n, key=n.get)
    if n[causa] < AJ("aviso_nivel"):
        return ""
    return AJ.frase("frases_aviso", consejo=AJ.frase("consejo_" + causa))


def diagnosticar(p, st):
    st.diagnosticada = True
    st.medicada = max(int(st.medicada), int(p.dia) + 3)            # unos días para ir a la farmacia


def consulta(p):
    """El médico de cabecera, sin nada agudo: lo crónico y lo que hay que vigilar. "" si te ve como un roble."""
    st = p.j.vida_mas
    partes = [_error(p, st)]
    if st.cronica and st.diagnosticada:
        partes.append(AJ.frase("frases_sigue", enf=st.cronica))
    elif st.cronica and latente(p, st):
        partes.append(AJ.frase("frases_medico_sospecha"))
    elif st.cronica:
        diagnosticar(p, st)
        partes.append(AJ.frase("frases_medico_cronica", enf=st.cronica))
    else:
        partes.append(consejo(p))
    return " ".join(x for x in partes if x)


def chequeo(p, azar, bien, encontrada, pct, lista):
    """El chequeo, ya pagado. bien(), encontrada(enf): las frases de vida_mas; pct y lista, la probabilidad y las crónicas
    del modo «azar»."""
    st = p.j.vida_mas
    if modo(p) == "azar":
        if st.cronica:
            st.diagnosticada = True
            return encontrada(st.cronica)
        if azar.random() * 100 < pct:
            st.cronica, st.cronica_id, st.cronica_causa, st.cronica_dia = azar.choice(lista or [e["nombre"] for e in cronicas()]), "azar", "", int(p.dia)
            st.diagnosticada, st.medicada = True, int(p.dia) + 3
            return encontrada(st.cronica)
        return bien()
    partes = [_error(p, st)]
    if st.cronica and st.diagnosticada:
        partes.append(AJ.frase("frases_sigue", enf=st.cronica))
    elif st.cronica:
        diagnosticar(p, st)
        partes.append(encontrada(st.cronica))
    else:
        partes.append(consejo(p) or bien())
    return " ".join(x for x in partes if x)


def opcion(lista_p):
    return lista_p("cronicas_origen", tr("De dónde salen las enfermedades crónicas"),
                   {"causas": tr("de lo que vive tu personaje"), "azar": tr("al azar en el chequeo, como antes")},
                   tr("Con de lo que vive tu personaje, que es lo de serie, una enfermedad crónica (la tensión alta, el azúcar alto, el asma o el dolor de espalda) "
                      "solo empieza por una causa: la edad, el peso y la poca forma, el estrés, pasarte a menudo con el alcohol, las drogas, las heridas graves o el "
                      "aire sucio de la ciudad. Un personaje joven y sano no enferma de nada crónico. Los primeros {d} días no se nota y solo la encuentra un chequeo; "
                      "luego da síntomas y el médico de cabecera también la ve. El médico de cabecera y el chequeo dicen lo mismo: si no tienes nada, los dos te ven "
                      "bien, y si algo empieza a pesar, los dos te dicen qué vigilar. Si un chequeo de antes te encontró algo al azar, te llaman del hospital "
                      "para decirte que fue un error y te lo quitan. Con al azar en el chequeo, como antes: el chequeo a veces te encuentra algo crónico sin "
                      "más.").format(d=AJ.entero("latencia_dias")), depende="cronicas")
