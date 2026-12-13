from types import SimpleNamespace as D
from unittest import TestCase
from unittest.mock import Mock, patch

from juego import produccion_legal as pl, mundo
from juego.estado_evolucion import EstadoProduccionLegal
from juego.menus import Menu, Opcion


class Produccion(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.datos = mundo.cargar_datos(traducir=False)             # usa el cargador y los mods de serie reales
        cls.lugares = {l['id']: D(**{**l, 'mapa': m['id']}) for m in cls.datos['mapas'] for l in m.get('lugares', [])}

    def setUp(self):
        pl.configurar(self.datos)
        self.gota = self.lugares['oc_embotelladora']
        self.vino = self.lugares['vo_cooperativa']
        self.tienda = D(id='tienda', mapa=self.gota.mapa)
        self.lejos = D(id='lejos', mapa=self.vino.mapa)
        self.local = {'genero': {'bebidas': 5}}
        self.otro = {'genero': {'bebidas': 0}}
        self.estado = EstadoProduccionLegal()
        j = D(propiedades=[self.gota.id, self.vino.id], produccion_legal=self.estado)
        self.app = Mock(cfg={'menu_posicion': False, 'detalle_voz': 'poco'})
        self.cl = D(negocios=lambda: [(self.tienda, self.local), (self.lejos, self.otro)], en_camino=Mock(return_value=[]))
        self.p = D(app=self.app, en_servidor=False, j=j, dia=1, lugares=self.lugares, decir=Mock(), son=Mock(),
                   dar_dinero=Mock(), sis=D(clientela=self.cl))
        m = patch.object(pl.locales, 'mostrador_local', return_value={
            'secciones': [{'id': 'bebidas', 'articulos': [{'id': 'botella', 'nombre': 'Botella', 'precio': 1}]}]})
        m.start()
        self.addCleanup(m.stop)

    def test_las_dos_plantas_en_los_mods_de_serie(self):
        self.assertNotEqual(self.gota.mapa, self.vino.mapa)
        pl.dia(self.p)
        pl.dia(self.p)
        self.assertEqual(self.estado.stock, {self.gota.id: 24, self.vino.id: 12})
        for dia in range(2, 8):
            self.p.dia = dia
            pl.dia(self.p)
        self.assertEqual(self.estado.stock, {self.gota.id: 72, self.vino.id: 48})

    def test_dos_plantas_deposito_surtido_venta_sin_duplicar(self):
        pl.dia(self.p)
        for planta, tienda, estante, producido, destino, precio in (
            (self.gota, self.tienda, self.local, 24, 3, 14), (self.vino, self.lejos, self.otro, 12, 8, 16)
        ):
            antes = estante['genero']['bebidas']
            self.assertEqual(pl.depositar(self.p, planta, 10), 10)
            deposito = self.estado.depositos[tienda.mapa]
            self.assertEqual(pl.surtir(self.p, planta), destino)
            self.assertEqual(pl.surtir(self.p, planta), 0)
            self.assertEqual(estante['genero']['bebidas'] - antes, destino)
            self.assertEqual(deposito['bebidas'], 10 - destino)
            pl._vender(self.p, planta)
            aceptar = self.app.abrir.call_args.args[0].opciones[-1].accion
            self.p.dar_dinero.assert_not_called()
            aceptar()
            aceptar()
            self.p.dar_dinero.assert_called_once()
            vendido = self.p.dar_dinero.call_args.args[0] // precio
            self.assertEqual(vendido + deposito['bebidas'] + destino + self.estado.stock[planta.id], producido)
            self.p.dar_dinero.reset_mock()

    def test_pedido_pendiente_o_seccion_cerrada_no_retira_del_deposito(self):
        pl.dia(self.p)
        pl.depositar(self.p, self.gota, 10)
        self.cl.en_camino.return_value = [{'llenar': {'bebidas': 8}}]
        self.assertEqual(pl.surtir(self.p, self.gota), 0)
        self.cl.en_camino.return_value = [{'llenar': {}, 'sumar': {'bebidas': 3}}]
        self.assertEqual(pl.surtir(self.p, self.gota), 0)
        self.cl.en_camino.return_value = []
        self.local['vendes'] = []
        self.assertEqual(pl.surtir(self.p, self.gota), 0)
        self.assertEqual(self.estado.depositos[self.gota.mapa]['bebidas'], 10)
        self.assertEqual(self.otro['genero']['bebidas'], 0)

    def test_tope_del_deposito_deja_sobrante_en_planta(self):
        pl.dia(self.p)
        self.estado.depositos[self.gota.mapa] = {'bebidas': 95}
        self.assertEqual(pl.depositar(self.p, self.gota, 10), 1)
        self.assertEqual(self.estado.stock[self.gota.id], 23)
        self.assertEqual(pl.depositar(self.p, self.gota, 10), 0)

    def test_confirmacion_obsoleta_no_paga(self):
        pl.dia(self.p)
        pl._vender(self.p, self.gota)
        aceptar = self.app.abrir.call_args.args[0].opciones[-1].accion
        pl.depositar(self.p, self.gota, 1)
        aceptar()
        self.p.dar_dinero.assert_not_called()
        self.assertEqual(self.estado.stock[self.gota.id], 23)

    def test_partida_antigua_y_guardado_en_memoria(self):
        self.estado.de_dict({})
        self.assertEqual(self.estado.stock, {})
        pl.dia(self.p)
        pl.depositar(self.p, self.gota, 10)
        copia = EstadoProduccionLegal()
        copia.de_dict(self.estado.a_dict())
        self.assertEqual(copia.stock[self.gota.id], 14)
        self.assertEqual(copia.depositos[self.gota.mapa]['bebidas'], 10)
        self.assertEqual(copia.dias[self.gota.id], self.p.dia)

    def test_ajena_o_en_red_no_produce_ni_ofrece_menu(self):
        self.p.j.propiedades.remove(self.gota.id)
        pl.dia(self.p)
        self.assertNotIn(self.gota.id, self.estado.stock)
        menu = Menu(self.app, 'Planta', [Opcion('Volver')])
        antes = len(menu.opciones)
        pl.opciones_lugar(self.p, self.gota, menu)
        self.assertEqual(len(menu.opciones), antes)
        pl.opciones_lugar(self.p, self.vino, menu)
        self.assertEqual(len(menu.opciones), antes + 4)
        self.p.en_servidor = True
        self.assertEqual(pl.depositar(self.p, self.vino, 10), 0)

    def test_mods_desactivados_no_dejan_plantas_fantasma(self):
        mundo.cargar_datos(con_mods=False, traducir=False)
        self.addCleanup(pl.configurar, self.datos)
        self.assertNotIn(self.gota.id, pl.PRODUCCION)
        self.assertNotIn(self.vino.id, pl.PRODUCCION)
