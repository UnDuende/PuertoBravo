"""Lo que guardan del protagonista las relaciones que se tuercen o se estrechan: las adicciones de las personas de tu vida
social (adicciones_pareja.py, en j.adicciones), lo que habéis hecho al margen de la ley (pareja_complice.py, en
j.complices) y los padrinos y madrinas de tus ceremonias (padrinos.py, en j.padrinos).

Las claves van sueltas dentro de «jugador», como las de los demás estados: una partida de antes las lee como una partida
nueva, sin nada de esto."""
from .subsistemas import Estado


class EstadoAdicciones(Estado):
    CAMPOS = (("casos", "adic_casos", {}),)              # {pid: {"tipo", "nivel", "salud", "senales", "sabida", "ayuda", "terapia", "redimida", "fomentos"...}}


class EstadoComplices(Estado):
    CAMPOS = (("fichas", "comp_fichas", {}),             # {pid: {"veces", "negativas", "dia", "denuncio"}}
              ("acompana", "comp_acompana", {}),         # quien va contigo en tu próxima misión: {"pid", "dia", "mision", "hechas"}
              ("trabajos", "comp_trabajos", 0))          # los trabajos al margen de la ley hechos con alguien de tu vida social


class EstadoPadrinos(Estado):
    CAMPOS = (("elegidos", "pad_elegidos", {}),          # {"boda:<pid>" o "hijo:<id>": [{"tipo", "ref", "nombre", "genero"}]}
              ("celebradas", "pad_celebradas", []))      # las ceremonias ya celebradas: ["boda:<pid>", "hijo:<id>:bautizo"...]
