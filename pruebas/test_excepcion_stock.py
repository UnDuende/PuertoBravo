from types import SimpleNamespace as D
from unittest import TestCase
from unittest.mock import Mock, patch
from juego import gestion_locales as g
from juego import menus_gestion_locales as menus


class PruebaExcepcion(TestCase):
    def setUp(self):
        self.l=D(id='L',nombre='Tienda',mapa='M'); self.e={'genero':{'b':0}}
        self.st=D(politicas={'L':dict(activa=True,minimo=3,objetivo=6,tope_diario=500,reserva=200)},reservas={'L':200},gastos={'L':(3,250)},fondo_comun=110,incidencias={'L':'tope'},repartos=[])
        c=D(activa=lambda:True,con_repartidor=lambda:True,en_camino=lambda l:self.st.repartos,negocios=lambda:[(self.l,self.e)])
        def pedido(l, llenar, **kw): self.st.repartos.append(dict(llenar=llenar,sumar=kw['sumar'],llega=4400,empresa='Proveedor'))
        c._pedir=Mock(side_effect=pedido)
        self.app=Mock()
        self.p=D(en_servidor=False,app=self.app,mapas={'M':D(nombre='Ciudad')},dia=3,reloj=0,j=D(clientela=self.st,banco=1000,dinero=400),sis=D(clientela=c))
        self.enterContext(patch.object(g,'secciones',return_value=[({'id':'b','nombre':'Bebidas'},[{'precio':1}])]))
        self.enterContext(patch.object(g,'precio_genero',return_value=50))

    def quote(self):return g.cotizar_excepcion(self.p,self.l,self.e,'b',4320)
    def buy(self,offer):return g.pedir_excepcion(self.p,self.l,self.e,'b',4320,offer)

    def test_confirma_por_menu_y_cobra_una_vez(self):
        menus.abrir(self.p)
        def pulsa(txt):
            m=self.app.abrir.call_args.args[0]
            next(o for o in m.opciones if o.texto.startswith(txt)).accion()
        pulsa('Necesitan atención'); pulsa('Tienda'); pulsa('Autorizar solo este pedido')
        m=self.app.abrir.call_args.args[0]
        for texto in ('300 euros','200 de la reserva','100 de la caja común','50 euros'):
            self.assertIn(texto,m.titulo)
        self.assertEqual((self.st.reservas['L'],self.st.fondo_comun),(200,110))
        confirmar=next(o.accion for o in m.opciones if o.texto.startswith('Sí, confirmar'))
        confirmar(); confirmar()
        self.assertEqual((self.st.reservas['L'],self.st.fondo_comun,self.st.gastos['L']),(0,10,(3,550)))
        self.assertEqual((self.p.j.banco,self.p.j.dinero,self.st.politicas['L']['tope_diario']),(1000,400,500))
        self.assertEqual(len(self.st.repartos),1)

    def test_reserva_y_fondo_cambiantes_rechazan_confirmacion(self):
        oferta,_=self.quote(); self.st.reservas['L']=190; self.st.fondo_comun=150
        self.assertEqual(self.buy(oferta),'cambio')
        self.assertEqual((self.st.reservas['L'],self.st.fondo_comun),(190,150))
        self.assertFalse(self.st.repartos)

    def test_pendientes_del_mismo_genero_en_ambos_formatos(self):
        oferta,_=self.quote()
        for clave in ('llenar','sumar'):
            self.st.repartos=[{clave:{'b':1}}]
            self.assertEqual(self.buy(oferta),'en_camino')
        self.assertEqual(self.st.gastos['L'],(3,250))

    def test_si_falta_saldo_no_hay_excepcion(self):
        oferta,_=self.quote(); self.st.fondo_comun=99
        self.assertEqual(self.buy(oferta),'caja')
        self.assertEqual(self.st.reservas['L'],200)
        self.assertFalse(self.st.repartos)
