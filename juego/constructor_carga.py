"""Lo que se carga de un pedido de materiales de obra cuando no cabe entero en el vehículo (constructor.comprar_material)."""


def parte_que_cabe(ya, pedido, hueco):
    """De un pedido, {material: unidades} de lo que entra en `hueco`: primero lo de `ya`, que es lo que pide la fase de ahora."""
    parte = {}
    for tope in (ya, pedido):
        for m, n in pedido.items():
            k = min(n - parte.get(m, 0), int(tope.get(m, 0)), hueco)
            if k > 0:
                parte[m] = parte.get(m, 0) + k
                hueco -= k
    return parte
