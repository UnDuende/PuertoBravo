from types import SimpleNamespace as D
from unittest import TestCase
from unittest.mock import Mock, patch
from juego import almacenes_locales as alm, gestion_locales as g, lotes_almacenes as lote, clientela as cli, menus_gestion_locales as mg
from juego.estado_evolucion import EstadoClientela


class L(dict):
    __getattr__ = dict.get


def con_mensajeria(p, mid):
    lugar = L(id='of_mensajeria', nombre='Mensajería Relámpago', tipo='negocio', vehiculo='of_moto')
    p.mapas[mid].lugares = {'of_mensajeria': lugar}
    p.j.propiedades = ['of_mensajeria']
    p.modelos = {'of_moto': {'trabajo': 'paqueteria'}}
    return lugar


class Mensajeria(TestCase):
    def setUp(self):
        self.local = D(id='local', mapa='puerto', nombre='Tienda')
        self.e = {'genero': {'bebidas': 2}}
        self.st = EstadoClientela()
        self.st.politicas = {'local': {'activa': True, 'minimo': 3, 'objetivo': 8, 'tope_diario': 60, 'reserva': 100}}
        self.st.reservas = {'local': 50}
        self.st.fondo_comun = 100
        self.st.almacenes = {'puerto': {'capacidad': 100, 'stock': {'bebidas': 9}}}
        self.cliente = D(_empresa=lambda l: (None, None, None, True), en_camino=lambda l: [r for r in self.st.repartos if r['local'] == l.id],
                         negocios=lambda: [(self.local, self.e)], con_repartidor=lambda: False, activa=lambda: True, _pedir=Mock())
        self.p = D(app=Mock(), en_servidor=False, j=D(clientela=self.st, banco=1000, dinero=120, stats={}),
                   sis=D(clientela=self.cliente), dia=5, reloj=0, mapas={'puerto': D(nombre='Puerto', lugares={})})
        self.seccion = [({'id': 'bebidas', 'nombre': 'Bebidas'}, [{'precio': 20}])]
        for x in (patch.object(g, 'secciones', return_value=self.seccion), patch.object(g, 'precio_genero', return_value=10),
                  patch.object(alm, 'vehiculos', return_value=[]),
                  patch.dict('sys.modules', {'juego.dependiente': D(AJ=D(entero=lambda _: 8))})):
            self.enterContext(x)

    def test_pedido_con_mensajeria_anota_una_vez_y_cobra_una_vez(self):
        con_mensajeria(self.p, 'puerto')
        g.revisar(self.p, self.local, self.e, 7200)
        r, = self.st.repartos
        self.assertEqual(r['empresa'], 'Mensajería Relámpago')
        self.assertEqual(self.st.mensajeria_fletes, {'puerto': 20})
        self.assertEqual((self.st.reservas['local'], self.st.fondo_comun), (30, 100))   # cobrado una sola vez
        self.assertEqual(self.p.j.banco, 1000)                                          # aún no liquida

    def test_sin_mensajeria_reparto_contratado_sin_anotar(self):
        g.revisar(self.p, self.local, self.e, 7200)
        r, = self.st.repartos
        self.assertEqual(r['empresa'], 'Reparto contratado')
        self.assertEqual(self.st.mensajeria_fletes, {})

    def test_liquidacion_nocturna_al_banco_y_limpiar(self):
        con_mensajeria(self.p, 'puerto')
        g.revisar(self.p, self.local, self.e, 7200)
        yo = D(p=self.p, j=D(clientela=self.st))
        texto = cli.Clientela._fletes_mensajeria_dia(yo)
        self.assertIn('20 euros', texto)
        self.assertEqual(self.p.j.banco, 1020)                                          # el mismo importe, sin plata inventada
        self.assertEqual(self.st.mensajeria_fletes, {})
        self.assertEqual(cli.Clientela._fletes_mensajeria_dia(yo), '')
        self.assertEqual(self.p.j.banco, 1020)

    def test_traslado_manual_tambien_anota(self):
        con_mensajeria(self.p, 'puerto')
        oferta = alm.cotizar_envio(self.p, self.local, self.e, 'bebidas', 3)
        self.assertEqual(alm.enviar(self.p, 'local', 'bebidas', 3, oferta), '')
        self.assertEqual(self.st.mensajeria_fletes, {'puerto': 20})
        r, = self.st.repartos
        self.assertEqual(r['empresa'], 'Mensajería Relámpago')


class LoteGlobal(TestCase):
    def preparar(self, mid, x):
        st = self.st
        st.almacenes[mid] = {'capacidad': 100, 'stock': {'a': 25}}
        l = D(id='L' + mid, mapa=mid, nombre='L' + mid, x=x, y=0)
        e = {'genero': {'a': 0}}
        st.politicas['L' + mid] = dict(activa=True, minimo=3, objetivo=8, tope_diario=500, reserva=0)
        self.ls['L' + mid] = l
        self.es['L' + mid] = e
        self.p.mapas[mid] = D(nombre=mid, ruta=lambda *a: [], lugares={})

    def setUp(self):
        self.st = EstadoClientela(); self.st.fondo_comun = 500
        self.ls, self.es = {}, {}
        self.p = D(app=Mock(), en_servidor=False, j=D(clientela=self.st, banco=0, dinero=0, stats={}),
                   sis=D(clientela=None), lugares=self.ls, mapas={}, dia=3, reloj=0, decir=Mock())
        c = D(negocios=lambda: [(self.ls[k], self.es[k]) for k in self.ls],
              en_camino=lambda l: [r for r in self.st.repartos if r['local'] == l.id])
        c._pedir = lambda l, llenar, **kw: self.st.repartos.append(dict(local=l.id, llenar=llenar, sumar=kw['sumar'], llega=kw['ahora'] + 180, empresa='Proveedor'))
        self.p.sis.clientela = c
        self.preparar('M', 0); self.preparar('N', 70)
        for x in (patch.object(g, 'secciones', return_value=[({'id': 'a', 'nombre': 'a'}, [{}])]),
                  patch.object(g, 'precio_genero', return_value=10), patch.object(alm, 'vehiculos', return_value=[])):
            self.enterContext(x)

    def test_global_confirma_todo_o_nada(self):
        ofertas = lote.cotizar_todo(self.p, 3)
        self.assertEqual(sorted(ofertas), ['M', 'N'])
        self.assertTrue(lote.confirmar_todo(self.p, 4320, ofertas))
        self.assertEqual(self.st.fondo_comun, 500 - 40)                                 # dos fletes de 20, nada de género
        self.assertEqual(self.st.almacenes['M']['stock'], {'a': 17})
        self.assertEqual(self.st.almacenes['N']['stock'], {'a': 17})
        self.assertFalse(lote.confirmar_todo(self.p, 4320, ofertas))                    # no se repite

    def test_global_viejo_no_cobra_nada(self):
        ofertas = lote.cotizar_todo(self.p, 3)
        self.st.almacenes['N']['stock']['a'] = 1
        self.assertFalse(lote.confirmar_todo(self.p, 4320, ofertas))
        self.assertEqual((self.st.fondo_comun, self.st.almacenes['M']['stock']), (500, {'a': 25}))
        self.assertFalse(self.st.repartos)


class PersistenciaYAporte(TestCase):
    def setUp(self):
        self.st = EstadoClientela()
        self.ls = {k: D(id=k, mapa='M', nombre=k) for k in ('a', 'b')}
        self.es = {k: {'genero': {}} for k in self.ls}
        self.st.politicas = {'a': {'activa': True, 'minimo': 2, 'objetivo': 6, 'tope_diario': 50, 'reserva': 10},
                             'b': {'activa': False, 'minimo': 1, 'objetivo': 4, 'tope_diario': 30, 'reserva': 5}}
        c = D(negocios=lambda: [(self.ls[k], self.es[k]) for k in self.ls])
        self.p = D(app=Mock(cfg={'menu_posicion': False, 'detalle_voz': 'poco'}), en_servidor=False, j=D(clientela=self.st, banco=1000, dinero=100, stats={}), sis=D(clientela=c), dia=1, reloj=0)

    def entrar_detalle(self):
        mg.detalle(self.p, ['a', 'b'], 'Todos los locales')
        return self.p.app.abrir.call_args.args[0]

    def pulsa(self, m, texto):
        next(o for o in m.opciones if o.texto.startswith(texto)).accion()
        return self.p.app.abrir.call_args.args[0]

    def test_guardar_en_bloque_conserva_activa(self):
        m = self.entrar_detalle()
        self.pulsa(m, 'Guardar ajustes')
        self.assertTrue(self.st.politicas['a']['activa'])
        self.assertFalse(self.st.politicas['b']['activa'])
        self.assertEqual(self.st.politicas['a']['objetivo'], 8)                         # valores nuevos sí se aplican

    def test_guardar_en_bloque_con_conmutador_tocado(self):
        m = self.entrar_detalle()
        m2 = self.pulsa(m, 'Reposición gestionada')
        self.pulsa(m2, 'Guardar ajustes')
        self.assertEqual((self.st.politicas['a']['activa'], self.st.politicas['b']['activa']), (True, True))

    def test_aporte_confirma_es_la_primera(self):
        mg.fondo(self.p)
        m = self.p.app.abrir.call_args.args[0]
        self.pulsa(m, 'Aportar desde el banco')
        entrada = self.p.app.abrir.call_args.args[0]
        entrada.al_aceptar('100')
        confirma = self.p.app.abrir.call_args.args[0]
        self.assertTrue(confirma.opciones[0].texto.startswith('Confirmar aporte'))
        confirma.opciones[0].accion()
        self.assertEqual((self.p.j.banco, self.st.fondo_comun), (900, 100))
