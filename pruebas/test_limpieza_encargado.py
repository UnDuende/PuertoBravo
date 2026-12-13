from types import SimpleNamespace as D
from unittest import TestCase
from unittest.mock import Mock,patch
from juego.estado_evolucion import EstadoClientela
from juego.negocios_vivos import NegociosVivos

class PruebaLimpieza(TestCase):
    def setUp(self):
        self.l=D(id='L',nombre='Tienda'); self.e=dict(modo='propio',encargado=True,emp=1)
        self.st=EstadoClientela(); self.st.politicas['L']=dict(activa=True,minimo=3,objetivo=8,tope_diario=500,reserva=200)
        self.st.limpieza_umbral['L']=91; self.st.reservas['L']=80;self.st.fondo_comun=100
        self.p=D(en_servidor=False,dia=4,j=D(clientela=self.st,empresa={},banco=200,dinero=150,negocios_vivos=D(limpieza={'L':90}, nota={}, malos={}, resena={})),pagar=Mock(return_value=True),son=Mock(),decir=Mock())
        self.n=NegociosVivos(self.p); self.n._aviso=Mock()
        self.p.sis=D(clientela=D(negocios=lambda:[(self.l,self.e)]))

    def auto(self,d=3): self.n.limpiar_por_encargado(self.l,self.e,d)

    def test_reparto_cajas_una_vez_y_umbral(self):
        self.auto();self.auto()
        self.assertEqual((self.st.reservas['L'],self.st.fondo_comun,self.st.gastos['L']),(0,60,(3,120)))
        self.assertEqual(self.n.limpieza(self.l),100)
        self.p.j.negocios_vivos.limpieza['L']=91;self.auto(4)
        self.assertEqual(self.st.fondo_comun,60)
        self.assertEqual((self.p.j.banco,self.p.j.dinero),(200,150))

    def test_cierre_respeta_gasto_de_genero_y_dia_correcto(self):
        self.st.gastos['L']=(3,400)
        rng=Mock();rng.random.return_value=.99
        with patch.object(self.n,'activo',return_value=True),patch.object(self.n,'_quiebra',create=True),patch.object(self.n,'_premio',create=True):
            self.n.al_cerrar_dia({},rng)
        self.assertEqual((self.st.reservas['L'],self.st.fondo_comun,self.st.gastos['L']),(80,100,(3,400)))
        self.assertEqual(self.st.limpieza_avisos['L'],'limpieza_tope')
        self.auto(4)
        self.assertEqual(self.st.gastos['L'],(4,120))

    def test_saldo_insuficiente_no_hace_cargo_parcial(self):
        self.st.fondo_comun=20;self.auto()
        self.assertEqual((self.st.reservas['L'],self.st.fondo_comun),(80,20))
        self.assertEqual(self.st.limpieza_avisos['L'],'limpieza_caja')
        self.assertNotIn('L',self.st.limpieza_ultima)

    def test_manual_cruzando_medianoche_no_duplica(self):
        self.p.pasar_horas=lambda horas:self.auto()
        self.n.limpiar(self.l)
        self.auto(4)
        self.assertEqual((self.st.reservas['L'],self.st.fondo_comun,self.n.limpieza(self.l)),(80,100,100))
        self.p.pagar.assert_called_once_with(120)

    def test_limpio_o_apagado_no_paga_y_estado_compatible(self):
        self.p.j.negocios_vivos.limpieza['L']=97;self.auto()
        self.assertEqual(self.st.reservas['L'],80)
        viejo=EstadoClientela();viejo.de_dict({'cl_fondo_comun':20})
        self.assertEqual((viejo.limpieza_umbral,viejo.limpieza_ultima,viejo.limpieza_avisos),({},{},{}))
        nuevo=EstadoClientela();nuevo.de_dict(self.st.a_dict());self.assertEqual(nuevo.limpieza_umbral,{'L':91})
