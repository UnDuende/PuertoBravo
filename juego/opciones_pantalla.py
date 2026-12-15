"""Las opciones de la ventana para baja visión (1.8.3, baja_vision.py), aparte del menú de Opciones para que no crezca."""
from .i18n import tr


def opciones_pantalla(app, lista_p, si_no):
    """La ventana para baja visión (1.8.3, baja_vision.py): se aplica al momento."""
    from . import baja_vision

    def aplicar():
        baja_vision.aplicar_ventana(app)
        app._dibujar()
    return [
        lista_p("vista_letra", tr("Tamaño de la letra"), {"normal": tr("normal"), "grande": tr("grande"), "muy_grande": tr("muy grande"), "enorme": tr("enorme")},
                tr("El tamaño del texto de la ventana, que es lo último que ha dicho el juego. Enorme es más de tres veces el normal. Se aplica al momento. Cámbialo con las flechas izquierda y derecha."),
                muestra=aplicar),
        lista_p("vista_colores", tr("Colores"), {"clasico": tr("los de siempre, blanco sobre negro"), "amarillo_negro": tr("amarillo sobre negro"),
                                                 "blanco_azul": tr("blanco sobre azul"), "negro_blanco": tr("negro sobre blanco, claro"), "blanco_negro": tr("blanco sobre negro, de alto contraste")},
                tr("La combinación de colores del texto y del fondo. Se aplica al momento. Cámbialo con las flechas izquierda y derecha."), muestra=aplicar),
        lista_p("vista_ventana", tr("Tamaño de la ventana"), {"normal": tr("normal"), "grande": tr("grande, y se puede agrandar o maximizar"), "completa": tr("pantalla completa")},
                tr("Normal es la ventana de siempre. Grande se puede agrandar arrastrando el borde o maximizar. Pantalla completa ocupa toda la pantalla. Se aplica al momento. Cámbialo con las flechas izquierda y derecha."),
                muestra=aplicar),
        si_no("vista_estado", tr("Línea de estado en la ventana"),
              tr("Con sí, abajo en la ventana se ve siempre tu salud, tu dinero, la búsqueda de la policía, la hora y adónde va el GPS. Solo se ve: no se lee."), al_cambiar=aplicar),
    ]
