from types import SimpleNamespace as D
from unittest import TestCase
from unittest.mock import Mock, patch
from juego import locales


class PruebaVentaEncargado(TestCase):
    def setUp(self):
        self.l = D(id='motos', nombre='Motos')
        self.manual = {'modelo':'gt', 'robado':False}
        self.encargo = {'modelo':'gt', 'robado':False,'venta_encargado': True}
        self.e = {'coches':[self.manual,self.encargo], 'modo':'propio', 'emp':3, 'encargado':True, 'margen':'alto'}
        self.j = D(locales={'motos':self.e}, propiedades=[], empresa={}, dinero=1, banco=2, stats={}, cobro_negocios='banco')
        self.p = D(j=self.j, dia=7, lug=lambda _:self.l, en_servidor=False, modelos={'gt':{'precio':1000, 'nombre':'GT'}}, decir=Mock())
        self.rng = Mock()
        self.rng.choices.return_value = [{'presupuesto_min':900, 'presupuesto_max':1600}]
        self.rng.randint.return_value = 1300
        for parche in (patch.object(locales, 'clase_de', return_value={'concesionario': True}),
                       patch.object(locales, 'compradores', return_value=self.rng.choices.return_value)):
            parche.start()
            self.addCleanup(parche.stop)

    def test_margen_banco_y_una_sola_venta(self):
        locales.vender_coches_encargados(self.p, self.rng)
        locales.vender_coches_encargados(self.p, self.rng)
        self.assertEqual(self.e['coches'], [self.manual])
        self.assertEqual((self.j.banco,self.j.dinero,self.j.stats['coches_vendidos_propios']), (1302,1,1))
        self.assertIn('banco',self.p.decir.call_args.args[0])

    def test_oportunidades_compartidas_y_margen_sin_regateo(self):
        self.e['coches'].append(dict(self.encargo))
        self.rng.randint.return_value = 1299
        locales.vender_coches_encargados(self.p, self.rng)
        locales.vender_coches_encargados(self.p, self.rng)
        self.assertEqual(self.rng.choices.call_count,6)
        self.assertEqual(len(self.e['coches']),3)
        self.assertEqual(self.j.banco,2)

    def test_no_interfiere_con_turno_personal_y_paga_en_mano(self):
        self.p._exposicion_en_persona='motos'
        self.j.cobro_negocios='mano'
        locales.vender_coches_encargados(self.p,self.rng)
        self.assertEqual(len(self.e['coches']),2)
        self.assertEqual(self.rng.choices.call_count,0)
        self.p._exposicion_en_persona=None
        self.p.dia+=1
        locales.vender_coches_encargados(self.p,self.rng)
        self.assertEqual((self.j.dinero,self.j.banco),(1301,2))

    def test_caja_no_recorta_importe_ni_lo_paga_dos_veces(self):
        self.j.cobro_negocios='recoger'
        locales.vender_coches_encargados(self.p,self.rng)
        self.assertEqual((self.e['caja_exposicion'],self.j.dinero),(1300,1))
        locales.retirar_caja_exposicion(self.p,self.e)
        locales.retirar_caja_exposicion(self.p,self.e)
        self.assertEqual((self.e['caja_exposicion'],self.j.dinero),(0,1301))
        self.assertEqual(self.j.stats['dinero_ganado'],1300)

    def test_sin_encargado_o_empleados_no_se_ofrece(self):
        self.e['encargado']=False
        locales.vender_coches_encargados(self.p,self.rng)
        self.e.update(encargado=True,emp=0)
        locales.vender_coches_encargados(self.p,self.rng)
        self.assertEqual(self.rng.choices.call_count,0)
        self.assertEqual(self.e['coches'], [self.manual,self.encargo])


def test_del_taller_al_cierre_del_concesionario_con_teclado(robot):
    from random import Random
    from ayudas.menus import elegir
    from juego import menus_taller

    p = robot.nueva_partida()
    taller, destino = p.lug('taller_chispas'), p.lug('concesionario')
    p.j.propiedades.append(destino.id)
    plantilla = p.hon_emp(destino)
    plantilla.update(encargado=True, emp=1)
    e = locales.estado_comprado(p, destino)
    manual = {'modelo': 'sedan', 'robado': False}
    e['coches'].append(manual)
    p.j.cobro_negocios = 'banco'
    restauraciones = p.tal_mio(taller)['restauraciones']
    restauraciones.append({'modelo': 'utilitario', 'fases': []})
    saldo = p.j.banco
    menus_taller.menu_restaurar(p, taller)
    opciones = [o.texto for o in robot.app.pila[-1].opciones]
    assert any('venderlo por' in t for t in opciones)
    assert any('para venderlo yo' in t for t in opciones)
    elegir(robot, next(t for t in opciones if 'que lo venda el encargado' in t))
    assert not restauraciones and p.j.banco == saldo
    assert e['coches'][1]['venta_encargado'] is True
    precio = locales.precio_coche(p, e['coches'][1], e)
    p.datos['compradores_coches'] = [{'id': 'comprador_de_prueba', 'peso': 1,
                                     'presupuesto_min': precio, 'presupuesto_max': precio}]
    locales.dia(p, Random(1))
    locales.dia(p, Random(2))
    assert e['coches'] == [manual]
    assert p.j.banco == saldo + precio and p.j.stats['coches_vendidos_propios'] == 1
