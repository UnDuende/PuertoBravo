from types import SimpleNamespace as D
from unittest import TestCase
from unittest.mock import Mock
from juego import menus_gestion_locales as menus
from juego.estado_evolucion import EstadoClientela


class PruebaLimpiezaEnLote(TestCase):
    def setUp(self):
        self.st=EstadoClientela();self.st.limpieza_umbral={'A':85,'B':80};self.st.reservas={'A':100};self.st.fondo_comun=25
        self.politica={'tope_diario':500,'activa':False};self.st.politicas={'A':self.politica}
        self.ls=[(D(id='A',nombre='Alfa'),{}),(D(id='B',nombre='Beta'),{})];self.app=Mock()
        self.p=D(en_servidor=False, app=self.app,sis=D(negocios_vivos=D(activo=lambda:True),clientela=D(negocios=lambda:self.ls)),j=D(clientela=self.st,banco=300,dinero=20))
    def prepara(self,n):
        menus.abrir(self.p)
        m=self.app.abrir.call_args.args[0]
        next(o for o in m.opciones if 'Configurar limpieza' in o.texto).accion()
        entrada=self.app.abrir.call_args.args[0];entrada.al_aceptar(str(n))
        m=self.app.abrir.call_args.args[0]
        return m,next(o for o in m.opciones if 'Sí, confirmar' in o.texto)
    def test_previsualiza_y_solo_cambia_limpieza(self):
        m,si=self.prepara(90);self.assertIn('2 locales',m.titulo);self.assertIn('1 locales falta',m.titulo)
        self.assertEqual(self.st.limpieza_umbral,{'A':85,'B':80});si.accion()
        self.assertEqual(self.st.limpieza_umbral,{'A':90,'B':90});self.assertEqual(self.st.politicas,{'A':self.politica})
        self.assertEqual((self.st.fondo_comun,self.st.reservas,self.p.j.banco,self.p.j.dinero),(25,{'A':100},300,20))
    def test_no_aplica_una_previa_vieja(self):
        _,si=self.prepara(92);self.st.limpieza_umbral['A']=65;si.accion()
        self.assertEqual(self.st.limpieza_umbral,{'A':65,'B':80})
    def test_cero_apaga_todos_sin_cambiar_politicas(self):
        _,si=self.prepara(0);si.accion();self.assertEqual(self.st.limpieza_umbral,{})
        self.assertEqual(self.st.politicas,{'A':self.politica})
