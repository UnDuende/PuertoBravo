"""Extensiones de acuicultura y sotobosque: ostras, carpa, anguila, trufa, avellanas, piñones y mantillo.

- Completa los recursos acuícolas pendientes (ostras, carpa y anguila) con control de calidad del agua.
- Completa los aprovechamientos de sotobosque (trufa, avellanas, piñones y mantillo de serrín/corteza)
  y añade patrulla contra lazos ilegales con ingreso auditado.
- Números y frases en evolucion.json (sección «recursos_rurales_extra») y esquema en
  editor/esquema_recursos_rurales_extra.py. Subsistema p.sis.recursos_rurales_extra.
"""
from . import contenido
from .ajustes import Ajustes
from .i18n import tr
from .menus import Menu, Opcion
from .subsistemas import Subsistema, registrar

AJ = Ajustes("recursos_rurales_extra", {
    "horas_cosecha": 2,
    "horas_patrulla": 2,
    "pago_patrulla_trampas": 55,
    "precio_ostras": 14,
    "precio_carpa": 6,
    "precio_anguila": 16,
    "precio_trufa": 45,
    "precio_avellanas": 9,
    "precio_pinones": 18,
    "precio_mantillo": 4,
}, {
    "frases_cosecha_agua": ["Recoges {n} kg de {recurso} con el agua al {cal}% de calidad."],
    "frases_agua_mala": ["El agua está demasiado turbia ({cal}%). Conviene depurar antes de recoger {recurso}."],
    "frases_depurar": ["Limpias filtros y oxigenas el estanque: calidad del agua recuperada al 100%."],
    "frases_bosque": ["Recolectas {n} kg de {recurso} en el sotobosque."],
    "frases_patrulla": ["Retiras un lazo ilegal en el monte y avisas a los guardas. Cobras {euros}."],
    "frases_venta": ["Vendes {detalle} en la cooperativa por {euros}."],
    "frases_sin_stock": ["No tienes existencias de estos productos para vender."],
})

ESPECIES_AGUA = ("ostras", "carpa", "anguila")
RECURSOS_BOSQUE = ("trufa", "avellanas", "pinones", "mantillo")


def _est(p):
    return p.j.recursos_rurales_extra


def recolectar_agua(p, especie="ostras", kg=3):
    """Recoge ostras, carpa o anguila si la calidad del agua es adecuada."""
    if especie not in ESPECIES_AGUA:
        return False
    kg = max(1, int(kg))
    est = _est(p)
    if int(est.calidad_agua) < 40:
        p.decir(tr(AJ.frase("frases_agua_mala", cal=int(est.calidad_agua), recurso=tr(especie))))
        return False
    inv = dict(est.marisco_extra)
    inv[especie] = int(inv.get(especie, 0)) + kg
    est.marisco_extra = inv
    est.calidad_agua = max(0, int(est.calidad_agua) - 10)
    p.avanzar_horas(AJ("horas_cosecha"))
    p.decir(tr(AJ.frase("frases_cosecha_agua", n=kg, recurso=tr(especie), cal=int(est.calidad_agua))))
    return True


def depurar_agua(p):
    """Oxigena y limpia el agua de las bateas y estanques."""
    _est(p).calidad_agua = 100
    p.decir(tr(AJ.frase("frases_depurar")))
    return True


def recolectar_sotobosque(p, recurso="trufa", kg=2):
    """Recoge trufa, avellanas, piñones o mantillo de corteza/serrín."""
    if recurso not in RECURSOS_BOSQUE:
        return False
    kg = max(1, int(kg))
    est = _est(p)
    inv = dict(est.bosque_extra)
    inv[recurso] = int(inv.get(recurso, 0)) + kg
    est.bosque_extra = inv
    p.avanzar_horas(AJ("horas_cosecha"))
    p.decir(tr(AJ.frase("frases_bosque", n=kg, recurso=tr(recurso))))
    return True


def patrulla_trampas(p):
    """Retira trampas ilegales del monte con recompensa auditada."""
    pago = AJ.entero("pago_patrulla_trampas")
    est = _est(p)
    est.trampas_retiradas = int(est.trampas_retiradas) + 1
    p.avanzar_horas(AJ("horas_patrulla"))
    if hasattr(p, "ingresar"):
        p.ingresar(pago, tr("Retirada de trampas ilegales en el bosque"), "recursos_rurales_extra")
    else:
        p.j.dinero = int(getattr(p.j, "dinero", 0)) + pago
    p.decir(tr(AJ.frase("frases_patrulla", euros=f"{pago} €")))
    return pago


def vender_todo(p):
    """Vende legalmente los productos de agua y sotobosque."""
    est = _est(p)
    total = 0
    partes = []
    for esp in ESPECIES_AGUA:
        cant = int(est.marisco_extra.get(esp, 0))
        if cant > 0:
            total += int(round(cant * AJ(f"precio_{esp}")))
            partes.append(f"{cant}×{esp}")
    for rec in RECURSOS_BOSQUE:
        cant = int(est.bosque_extra.get(rec, 0))
        if cant > 0:
            total += int(round(cant * AJ(f"precio_{rec}")))
            partes.append(f"{cant}×{rec}")
    est.marisco_extra = {}
    est.bosque_extra = {}
    if total <= 0:
        p.decir(tr(AJ.frase("frases_sin_stock")))
        return 0
    if hasattr(p, "ingresar"):
        p.ingresar(total, tr("Venta de acuicultura y sotobosque"), "recursos_rurales_extra")
    else:
        p.j.dinero = int(getattr(p.j, "dinero", 0)) + total
    p.decir(tr(AJ.frase("frases_venta", detalle=", ".join(partes), euros=f"{total} €")))
    return total


def menu_recursos_extra(p):
    """Menú accesible compatible con teclado, lector de pantalla y CLI."""
    while True:
        est = _est(p)
        m = Menu(tr("Acuicultura y sotobosque extra"), [
            Opcion("1", tr("Recoger ostras (agua {c}%)").format(c=int(est.calidad_agua))),
            Opcion("2", tr("Recoger carpa o anguila")),
            Opcion("3", tr("Depurar y oxigenar agua")),
            Opcion("4", tr("Buscar trufa, avellanas, piñones o mantillo")),
            Opcion("5", tr("Patrulla contra lazos ilegales")),
            Opcion("6", tr("Vender existencias en la cooperativa")),
            Opcion("0", tr("Volver")),
        ])
        el = p.elegir(m)
        if el == "1":
            recolectar_agua(p, "ostras", 3)
        elif el == "2":
            recolectar_agua(p, "carpa", 4)
            recolectar_agua(p, "anguila", 2)
        elif el == "3":
            depurar_agua(p)
        elif el == "4":
            recolectar_sotobosque(p, "trufa", 1)
            recolectar_sotobosque(p, "avellanas", 2)
            recolectar_sotobosque(p, "pinones", 1)
            recolectar_sotobosque(p, "mantillo", 4)
        elif el == "5":
            patrulla_trampas(p)
        elif el == "6":
            vender_todo(p)
        else:
            break


@registrar
class RecursosRuralesExtra(Subsistema):
    nombre = "recursos_rurales_extra"

    def activo(self, p):
        return bool(contenido.disponible(p, "recursos_rurales_extra")) and bool(getattr(p.cfg, "recursos_rurales_extra", True))

    def opciones_lugar(self, l):
        p = getattr(self, "p", None)
        if p is None or not self.activo(p) or l is None or not getattr(l, "id", None):
            return []
        try:
            from . import trabajos_mundo as TM
            if TM.campo_de(l) is None:
                return []
        except (ImportError, AttributeError):
            return []
        return [Opcion(tr("Acuicultura y sotobosque extra"), lambda: menu_recursos_extra(p),
                       ayuda=tr("Ostras, carpa, anguila, trufa, avellanas, piñones, mantillo y patrulla contra lazos ilegales."))]
