"""Las opciones de los juegos de cartas de baraja española que se añadieron al truco, el chinchón, la escoba y la guerra,
del bingo, de las tragaperras con historia y de las apuestas a los caballos en el casino, para la sección «Juegos de mesa,
karaoke y torneos» de Opciones (menus_opciones.py).

Los juegos están cada uno en su módulo: mesa_truco.py, mesa_chinchon.py, mesa_escoba.py y mesa_guerra.py (con los
ayudantes de ocio_mesa.py), bingo.py, tragaperras_historia.py y, para los caballos, lo del hipódromo y la casa de apuestas
(ocio.py)."""
from .i18n import tr

# Las opciones de los juegos de mesa: las demás opciones de la sección dependen de que haya alguno encendido.
MESA = ("mesa_brisca", "mesa_tute", "mesa_mus", "mesa_parchis", "mesa_ajedrez", "mesa_truco", "mesa_chinchon", "mesa_escoba", "mesa_guerra")


def alguna_mesa(c):
    return any(c[k] for k in MESA)


def opciones(lista_p, si_no, D):
    return [
        si_no("mesa_truco", tr("Truco (juego de cartas)"),
              tr("Con sí, que es lo de serie, en los bares, las tabernas, los casinos y en casa se juega al truco a dos, sin flor, a treinta tantos: tres cartas, tres bazas, "
                 "el envido, el real envido y la falta envido, y el truco, el retruco y el vale cuatro. Cada canto y cada baza se dicen en voz alta. Con no, el truco no sale.")),
        si_no("mesa_chinchon", tr("Chinchón"),
              tr("Con sí, que es lo de serie, se juega al chinchón de dos a cuatro en los bares, las tabernas, los casinos y en casa: siete cartas, robar y tirar, "
                 "ligar tríos y escaleras, cerrar con cinco o menos sueltos y eliminado quien pasa de cien. Con no, el chinchón no sale.")),
        si_no("mesa_escoba", tr("Escoba"),
              tr("Con sí, que es lo de serie, se juega a la escoba del quince de dos a cuatro en los bares, las tabernas, los casinos y en casa: sumar quince con la mesa, "
                 "las escobas, las cartas, los oros, el guindis y los sietes, a veintiún tantos. Con no, la escoba no sale.")),
        si_no("mesa_guerra", tr("La guerra"),
              tr("Con sí, que es lo de serie, se juega a la guerra de dos a cuatro en los bares, los casinos y en casa: se reparte el mazo entero, cada uno destapa una carta, "
                 "la más alta se lo lleva todo y, si empatan, hay guerra. Gana quien se queda con todas. Con no, la guerra no sale.")),
        lista_p("bingo", tr("El bingo"),
                {"marca_solo": tr("se marca solo y cantas tú"), "a_mano": tr("lo marcas y lo cantas tú"), "todo_solo": tr("se marca y se canta solo"), "no": tr("no hay bingo")},
                tr("En la sala del bingo de los casinos compras cartones y el locutor canta las bolas. Con se marca solo y cantas tú, que es lo de serie, cada bola se marca "
                   "en tus cartones, un aviso suena cuando tienes línea o bingo y tienes que cantarlo con Intro antes de que lo cante la sala. Con lo marcas tú, "
                   "marcas cada bola con Espacio antes de que salga la siguiente, sin avisos. Con se canta solo, solo escuchas: se marca y se canta por ti. "
                   "Con no hay bingo, no sale. En un servidor en línea no hay bingo.")),
        si_no("tragaperras_historia", tr("Tragaperras con historia"),
              tr("Con sí, que es lo de serie, en los casinos y salones hay tragaperras con su tema y su relato: un símbolo hace avanzar la historia y, al completar cada capítulo, "
                 "se narra y llega su premio, elegir un cofre o unos giros gratis con multiplicador; tras el último, el final y su gran premio. Cada máquina recuerda "
                 "por dónde ibas. Con no, solo están las de siempre. En un servidor en línea no salen."),
              depende=D("tragaperras", cuando=lambda c: c["tragaperras"] == "variadas")),
        si_no("casino_caballos", tr("Apostar a los caballos en el casino"),
              tr("Con sí, que es lo de serie, los casinos tienen su sala de apuestas hípicas: las carreras del día, con sus caballos y "
                 "sus cuotas, vistas en las pantallas de la sala, como en la casa de apuestas. Con no, a los caballos se apuesta solo en la casa de apuestas y se ven en el hipódromo.")),
    ]
