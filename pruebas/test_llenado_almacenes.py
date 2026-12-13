from types import SimpleNamespace as D
from unittest import TestCase
from unittest.mock import Mock,patch
from juego import almacenes_locales as alm,menus_almacenes_locales as menus
from juego.estado_evolucion import EstadoClientela

class Llenado(TestCase):
    def setUp(self):
        self.st=EstadoClientela();self.st.almacenes={'M':{'capacidad':10,'stock':{'a':3}},'N':{'capacidad':5,'stock':{}}};self.st.fondo_comun=100
        self.st.repartos=[{'origen':'M','sumar':{'b':1}}]
        self.app=Mock(); self.p=D(app=self.app,en_servidor=False,j=D(clientela=self.st,banco=50,dinero=22),sis=D(clientela=D(negocios=lambda:[])),dia=1,reloj=0,mapas={'M':D(nombre='Mar'),'N':D(nombre='Norte')})
        self.enterContext(patch.object(alm,'catalogo',return_value={'a':('Arroz',2),'b':('Bebidas',3)}))
        self.enterContext(patch.object(alm,"vehiculos",return_value=[]))
    def hacer(self,texto):
        m=self.app.abrir.call_args.args[0]
        next(o for o in m.opciones if o.texto.startswith(texto)).accion()
    def test_menu_uno_cuenta_stock_en_transito(self):
        menus.menu(self.p,'M');self.hacer('Cotizar llenado de este');m=self.app.abrir.call_args.args[0];self.assertIn('6 unidades',m.titulo)
        self.assertEqual(self.st.fondo_comun,100);self.hacer('Confirmar compra');self.hacer('Sí, confirmar')
        self.assertEqual(self.st.almacenes['M']['stock'],{'a':5,'b':4});self.assertEqual(self.st.almacenes['N']['stock'],{})
        self.assertEqual(self.st.fondo_comun,84)
    def test_menu_todos_gasta_una_vez(self):
        menus.abrir(self.p);self.hacer('Cotizar llenado de todos');self.hacer('Confirmar compra')
        m=self.app.abrir.call_args.args[0];accion=next(o.accion for o in m.opciones if o.texto.startswith('Sí, confirmar'));accion();accion()
        self.assertEqual(self.st.almacenes['N']['stock'],{'a':3,'b':2});self.assertEqual(self.st.fondo_comun,72)
        self.assertEqual((self.p.j.banco,self.p.j.dinero),(50,22))
    def test_sin_saldo_no_hay_compra_parcial(self):
        self.st.fondo_comun=25;oferta=alm.cotizar_llenado(self.p);self.assertIn('No alcanza',alm.comprar_llenado(self.p,None,oferta));self.assertEqual(self.st.fondo_comun,25);self.assertEqual(self.st.almacenes['N']['stock'],{})
    def test_cotizacion_vieja_no_cobra(self):
        oferta=alm.cotizar_llenado(self.p);self.st.repartos.append({'origen':'N','sumar':{'a':2}})
        self.assertIn('Cambió',alm.comprar_llenado(self.p,None,oferta));self.assertEqual(self.st.fondo_comun,100)
