"""Cálculos de stock y caja del panel de negocios, sin dependencias del juego."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Politica:
    minimo: int
    objetivo: int
    tope_diario: int
    reserva: int

    def __post_init__(self):
        if not 0 <= self.minimo < self.objetivo or min(self.tope_diario, self.reserva) < 0:
            raise ValueError("Política de reposición no válida")


def stock_previsto(stock, llenados=(), sumas=()):
    """Admite pedidos antiguos que fijan un nivel y nuevos que aportan unidades."""
    return max([stock, *llenados]) + sum(sumas)


def faltan_para_pedir(disponible, previsto, politica):
    """El encargado puede actuar antes de cero, sin comprar lo que ya viene."""
    if disponible > politica.minimo:
        return 0
    return max(0, politica.objetivo - previsto)


def coste_pedido(unidades, precio_unitario, porte, rebaja_porte=0):
    if min(unidades, precio_unitario, porte) < 0 or not 0 <= rebaja_porte <= 100:
        raise ValueError("Precio o cantidad no válidos")
    genero = round(unidades * precio_unitario)
    flete = round(porte * (100 - rebaja_porte) / 100)
    return genero, flete


def dividir_ingreso(ingreso_neto, caja, reserva):
    """Devuelve lo retenido y lo que se paga al dueño; no crea dinero."""
    ingreso_neto = max(0, ingreso_neto)
    retenido = min(ingreso_neto, max(0, reserva - caja))
    return retenido, ingreso_neto - retenido


def motivo_no_pedir(coste, caja, gastado, tope_diario):
    """Sin saldo no se usan ni el bolsillo ni la cuenta del jugador."""
    if coste < 0:
        return "coste"
    if gastado + coste > tope_diario:
        return "tope"
    if caja < coste:
        return "caja"
    return ""


def puede_almacenar(stock, entradas, capacidad, cantidad):
    return cantidad > 0 and sum(stock.values()) + sum(entradas.values()) + cantidad <= capacidad


def extraer(stock, seccion, cantidad):
    """Transfiere del stock real, nunca de un pedido pendiente."""
    hay = stock.get(seccion, 0)
    if not 0 < cantidad <= hay:
        return False
    if hay == cantidad:
        stock.pop(seccion)
    else:
        stock[seccion] = hay - cantidad
    return True
