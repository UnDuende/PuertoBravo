from types import SimpleNamespace as Datos
from unittest import TestCase
from unittest.mock import patch

import pygame
from juego import almacenes_locales as almacen, gestion_locales as gestion, locales
from juego.clientela import Clientela
from juego.menus_almacenes_locales import abrir


class App:
    def __init__(self):
        self.pila = []

    def abrir(self, menu):
        self.pila.append(menu)

    def cerrar(self, menu):
        self.pila.remove(menu)
        if hasattr(menu, 'cerrado'):
            menu.cerrado()

    def son(self, *args, **kwargs):
        pass

    def decir(self, *args):
        pass


class PruebaMenuAlmacen(TestCase):
    def setUp(self):
        self.app = App()
        self.local = Datos(id='local', mapa='puerto', nombre='Tienda')
        self.e = {'modo': 'propio', 'genero': {'bebidas': 2}}
        self.st = Datos(almacenes={}, fondo_comun=100, repartos=[], vehiculos_reparto={}, reservas={"local": 5}, gastos={}, politicas={"local": {"tope_diario": 60}})
        self.p = Datos(app=self.app, en_servidor=False, j=Datos(clientela=self.st, propiedades=['local']),
                       mapas={'puerto': Datos(nombre='Puerto')}, lugares={'local': self.local}, dia=5, reloj=0,
                       decir=self.app.decir, son=self.app.son)
        cliente = Clientela(self.p)
        self.p.sis = Datos(clientela=cliente)
        self.enterContext(patch.object(cliente, 'negocios', return_value=[(self.local, self.e)]))
        self.enterContext(patch.object(gestion, 'secciones', return_value=[({'id': 'bebidas', 'nombre': 'Bebidas'}, [{'precio': 20}])]))
        self.enterContext(patch.object(gestion, 'precio_genero', return_value=3))
        self.enterContext(patch.object(almacen, 'vehiculos', return_value=[(3, 'Furgoneta', 40)]))
        self.enterContext(patch.object(locales, 'estado', return_value=self.e))

    def pulsa(self, inicio):
        m = self.app.pila[-1]
        m.i = next(i for i, o in enumerate(m.opciones) if o.texto.startswith(inicio))
        m.tecla(Datos(key=pygame.K_RETURN, mod=0))

    def escribe(self, n):
        entrada = self.app.pila[-1]
        entrada.texto = str(n)
        entrada.tecla(Datos(key=pygame.K_RETURN, mod=0))

    def entra(self):
        abrir(self.p)
        self.pulsa('Puerto')
        return self.app.pila[-1]

    def test_abrir_sin_configurar_y_configurar(self):
        m = self.entra()
        self.assertEqual(m.opciones[0].texto, 'Configurar capacidad')
        self.pulsa('Configurar capacidad')
        self.escribe(20)
        self.assertEqual(m.opciones[0].texto, 'Ocupación: 0 de 20')

    def test_abastecer_enviar_y_recibir_con_vehiculo(self):
        almacen.configurar(self.p, 'puerto', 20)
        self.assertTrue(almacen.asignar(self.p, 'puerto', 3))
        m = self.entra()
        self.assertTrue(any('disponible, capacidad 40' in o.texto for o in m.opciones))
        self.pulsa('Abastecer el almacén')
        self.pulsa('Bebidas')
        self.escribe(5)
        self.assertIn('15 euros', self.app.pila[-1].titulo)
        self.pulsa('Sí, confirmar')
        self.assertEqual((self.st.almacenes['puerto']['stock']['bebidas'], self.st.fondo_comun), (5, 85))
        self.app.cerrar(self.app.pila[-1])
        self.pulsa('Enviar género a un local')
        self.pulsa('Tienda')
        self.pulsa('Bebidas')
        self.escribe(3)
        self.assertIn('5 de la reserva del local y 10 de la caja común', self.app.pila[-1].titulo)
        self.pulsa('Sí, confirmar')
        self.assertEqual((self.st.reservas["local"], self.st.fondo_comun), (0, 75))
        self.assertEqual(self.st.almacenes['puerto']['stock']['bebidas'], 2)
        self.assertTrue(any('en reparto, quedan 60 minutos' in o.texto for o in m.opciones))
        self.p.sis.clientela._repartos(5 * 1440 + 60)
        self.assertEqual(self.e['genero']['bebidas'], 5)
        self.assertEqual(self.st.repartos, [])
        m.refrescar(False)
        self.assertTrue(any('disponible, capacidad 40' in o.texto for o in m.opciones))
