"""La ficha de una partida guardada: la nota que le pone el jugador (j.ficha_partida) y el tiempo jugado que dice su ranura.

La nota es el nombre que el jugador le pone desde Cargar partida o Guardar partida («la buena», «antes del atraco»). Viaja
dentro de la partida guardada, así que sigue al duplicarla, exportarla o importarla, y la ranura la dice al principio
(menus_partidas.texto_ranura). El tiempo jugado es el de siempre de las estadísticas (stats «tiempo», partida.py)."""
from .subsistemas import Estado

NOTA_MAX = 60                  # letras de la nota: lo que se oye cómodo al recorrer las ranuras


class EstadoFichaPartida(Estado):
    """j.ficha_partida: la nota de la partida."""
    CAMPOS = (("nota", "pg_nota", ""),)


def segundos(jugador):
    """Los segundos jugados que dice el diccionario «jugador» de una partida guardada (0 si no lo dice o viene mal)."""
    stats = jugador.get("stats") if isinstance(jugador, dict) else None
    v = stats.get("tiempo", 0) if isinstance(stats, dict) else 0
    return max(0, int(v)) if isinstance(v, (int, float)) and not isinstance(v, bool) else 0


def nota(jugador):
    v = jugador.get("pg_nota", "") if isinstance(jugador, dict) else ""
    return limpiar_nota(v) if isinstance(v, str) else ""


def limpiar_nota(texto):
    """La nota tal como se guarda: sin saltos ni caracteres de control, sin espacios de sobra y con su largo máximo."""
    return " ".join("".join(c for c in str(texto) if c.isprintable()).split())[:NOTA_MAX]
