"""Lo que guardan del protagonista las relaciones que se tuercen o se estrechan: las adicciones de las personas de tu vida
social (adicciones_pareja.py, en j.adicciones), lo que habéis hecho al margen de la ley (pareja_complice.py, en
j.complices) y los padrinos y madrinas de tus ceremonias (padrinos.py, en j.padrinos). Y lo de tu pareja que cambia día a día: los
altibajos y si te es infiel (pareja_altibajos.py), si está en tu banda y cómo vive tu oficio (pareja_banda.py), en
j.pareja_viva.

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


class EstadoParejaViva(Estado):
    CAMPOS = (("climas", "pav_climas", {}),             # {pid: {"chispa", "clima", "desde", "rutina", "afin", "arrepentido"}}
              ("aventuras", "pav_aventuras", {}),       # lo que tu pareja hace a tus espaldas: {pid: {"dia", "ultimo", "otro", "veces", "pistas", "sigue", "sabida", "decidir", "como"}}
              ("detective", "pav_detective", {}),       # el detective que le sigue: {"pid", "hasta"}
              ("banda", "pav_banda", {}),               # tu pareja en tu banda: {pid: id de su ficha en la banda}
              ("banda_herida", "pav_banda_herida", {}),  # la última herida suya en la banda que ya ha pesado: {pid: día}
              ("oficio", "pav_oficio", {}))             # lo que te ha pedido por tu oficio arriesgado: {"exige": día}
