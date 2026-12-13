from types import SimpleNamespace as D
from unittest import TestCase
from unittest.mock import Mock,patch
from juego import lotes_almacenes as lote, gestion_locales as g, almacenes_locales as alm, menus_almacenes_locales as menus
from juego.estado_evolucion import EstadoClientela

class Lotes(TestCase):
    def setUp(self):
        self.st=EstadoClientela(); self.st.almacenes['M']={'capacidad':100,'stock':{'a':25,'b':10}};self.st.fondo_comun=500;self.st.vehiculos_reparto['M']=[3]
        self.ls={k:D(id=k,mapa='M',nombre=k,x=x,y=0) for k,x in [('A',0),('B',70),('C',100),('D',650)]}
        self.es={k:dict(genero={'a':n,'b':n}) for k,n in [('A',0),('B',0),('C',4),('D',4)]}
        self.st.politicas={k:dict(activa=True,minimo=3,objetivo=8,tope_diario=500,reserva=0) for k in self.ls}
        c=D(negocios=lambda:[(l,self.es[k]) for k,l in self.ls.items()],en_camino=lambda l:[r for r in self.st.repartos if r['local']==l.id]); self.c=c
        c._pedir=lambda l,llenar,**kw:self.st.repartos.append(dict(local=l.id,llenar=llenar,sumar=kw['sumar'],llega=kw['ahora']+180,empresa='Proveedor'))
        self.p=D(app=Mock(),en_servidor=False,j=D(clientela=self.st,banco=300,dinero=400),sis=D(clientela=c),lugares=self.ls,mapas={'M':D(nombre='M',ruta=lambda *a:[])},dia=3,reloj=0,decir=Mock())
        self.enterContext(patch.object(g,'secciones',return_value=[({'id':x,'nombre':x},[{}]) for x in ('a','b')]))
        self.enterContext(patch.object(g,'precio_genero',return_value=10))
        self.enterContext(patch.object(alm,'vehiculos',return_value=[(3,'Furgoneta',30)]))
    def quote(self):return lote.cotizar(self.p,'M',3)
    def test_mixto_solo_mismas_calles_y_no_duplica(self):
        q=self.quote(); veh,_,porte,paradas=q['viajes'][0]
        self.assertEqual((veh,porte), (3,15))
        self.assertEqual([k for k,_,g in paradas],['A','B','C'])
        self.assertEqual(q['extras'], [('C','a')]); self.assertEqual(q['faltan'],{'B':{'b':6}})
        self.assertEqual(sum(sum(g.values()) for _,_,g in paradas),30)
        self.assertEqual(sum(x[0] for x in q['pagos'].values()),15)  # solo el porte: lo que el almacen no cubre no se pide a proveedor
        self.assertTrue(lote.confirmar(self.p,'M',4320,q))
        self.assertFalse(lote.confirmar(self.p,'M',4320,q))
        self.assertEqual((self.st.fondo_comun,self.p.j.banco,self.p.j.dinero),(485,300,400))
        self.assertFalse(any(r['empresa']=='Proveedor' for r in self.st.repartos))  # regla: sin compras proveedor->local en el circuito gestionado
    def test_cotizacion_cambia_y_conserva_dinero(self):
        q=self.quote(); self.st.fondo_comun-=1
        self.assertFalse(lote.confirmar(self.p,'M',4320,q));self.assertEqual(self.st.fondo_comun,499);self.assertFalse(self.st.repartos)
    def test_sin_ruta_necesaria_no_sale_ni_compra_afuera(self):
        self.es['A']['genero']=dict(a=4,b=4);self.es['B']['genero']=dict(a=4,b=4)
        q=self.quote();self.assertFalse(q['viajes'] or q['faltan'] or q['pagos'])
    def test_tope_sin_politica_y_pendientes(self):
        self.st.politicas['A']['tope_diario']=0;del self.st.politicas['B']; self.st.repartos.append(dict(local='A',sumar={'a':1}))
        q=self.quote();self.assertEqual(q['excluidos'],{'A':'tope','B':'politica'});self.assertFalse(q['viajes'])
    def test_menu_revision_y_capacidad_mayor_sin_regalar(self):
        self.assertEqual(g.CAPACIDAD_MOSTRADOR,20); self.assertEqual(self.st.politicas['A']['objetivo'],8)
        menus.menu(self.p,'M'); m=self.p.app.abrir.call_args.args[0]
        next(o for o in m.opciones if o.texto.startswith('Reponer lo que falta')).accion()
        revision=self.p.app.abrir.call_args.args[0]; self.assertIn('total 15 euros',revision.titulo);self.assertTrue(any('aprovecha la ruta' in o.texto for o in revision.opciones));self.assertEqual(self.st.fondo_comun,500)
    def test_avisa_una_vez_sin_comprar_y_rearma(self):
        d=self.st.almacenes['M'];d['minimos']={'b':12};lote.avisar_minimos(self.p);lote.avisar_minimos(self.p)
        self.assertEqual(self.p.decir.call_count,1);self.assertEqual(self.st.fondo_comun,500)
        d['stock']['b']=12;lote.avisar_minimos(self.p);d['stock']['b']=11;lote.avisar_minimos(self.p)
        self.assertEqual(self.p.decir.call_count,2)

    def test_entregas_multiparada_y_reanudacion_desde_guardado(self):
        from juego import locales
        from juego.clientela import Clientela
        q=self.quote();self.assertTrue(lote.confirmar(self.p,'M',4320,q))
        st=EstadoClientela();st.de_dict(self.st.a_dict());self.p.j.clientela=st
        self.p.j.propiedades=[];self.p.decir=Mock();cliente=Clientela(self.p)
        for e in self.es.values():e['modo']='propio'
        with patch.object(locales,'estado', side_effect=lambda _,l:self.es[l.id] if l else None):
            cliente._repartos(4335)
            self.assertEqual(self.es['A']['genero'],{'a':8,'b':8})
            self.assertTrue(any(r.get('vehiculo')==3 for r in st.repartos))
            cliente._repartos(4341)
            self.assertFalse(any(r.get('vehiculo')==3 for r in st.repartos))
            self.assertEqual(self.es['B']['genero'],{'a':8,'b':2})
            cliente._repartos(4500);cliente._repartos(4500)
            self.assertEqual(self.es['B']['genero'],{'a':8,'b':2})  # sin compra a proveedor: b queda sin cubrir
            self.assertEqual(self.es['C']['genero'],{'a':8,'b':4})
        self.assertEqual(st.repartos,[])
        self.assertEqual(st.fondo_comun,485)

    def test_solo_pickup_y_furgoneta_en_reparto_local(self):
        self.p.mundo=D(id='M'); self.p.j.veh=None
        self.p.mis_vivos=lambda:[D(modelo={'id':tipo},mio_n=n,nombre=tipo,ocupado=False,ardiendo=-1) for n,tipo in [(1,'camion'),(2,'pickup'),(3,'furgoneta'),(4,'bici')]]
        self.p.mis_lejos=[]
        self.doCleanups()
        self.assertEqual(list(alm.vehiculos(self.p,'M')),[(2,'pickup',25),(3,'furgoneta',40)])

    def test_elije_el_vehiculo_mas_pequeno_que_cabe(self):
        self.es['B']['genero']={'a':8,'b':8}
        self.st.vehiculos_reparto['M']=[2,3]
        with patch.object(alm,'vehiculos',return_value=[(2,'Pickup',25),(3,'Furgoneta',40)]):
            q=self.quote()
        self.assertEqual(q['viajes'][0][0],2)
        self.assertEqual(len(q['viajes']),1)
