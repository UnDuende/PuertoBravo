from types import SimpleNamespace as D
from unittest import TestCase
from unittest.mock import Mock, patch

import pygame

from juego import golpes_oficios, menus_capo, menus_lugares, vida_mas


class SegurosBanco(TestCase):
    def setUp(self):
        self.app = Mock(cfg={'menu_posicion': False, 'detalle_voz': 'poco'})
        self.p = D(app=self.app, cfg={'credito': False, 'seguros': True}, en_servidor=False, hon=lambda: {'embargo': 0}, hon_cobro_txt=lambda: 'Sin pagos pendientes',
                   j=D(creditos=[], dinero=250, banco=1000, banda=0, vida_mas=D(seguros=[])))
        self.vida = vida_mas.VidaMas(self.p)
        otros = {k: D(opciones_lugar=lambda _: []) for k in ('bano', 'votar', 'esquiva', 'joyas', 'seguridad', 'negocios', 'desgaste', 'mascotas', 'sedes')}
        self.p.sis = D(vida_mas=self.vida, golpes_red=D(opciones_local=lambda *_: []), **otros)
        banco_intereses = patch.object(menus_lugares.banco_intereses, "ultimo_txt", return_value="Intereses")
        banco_intereses.start()
        self.addCleanup(banco_intereses.stop)
        self.banco = D(id='oc_banco', tipo='banco', nombre='Banco de la Bahía')
        limpiar = patch.object(golpes_oficios, 'con_lugar', side_effect=lambda p, l, ops: ops)
        limpiar.start()
        self.addCleanup(limpiar.stop)

    def abrir_banco(self):
        menus_lugares.banco(self.p, self.banco)
        return self.app.abrir.call_args.args[0]

    def test_sucursal_muestra_tres_seguros_sin_credito(self):
        menu = self.abrir_banco()
        self.assertEqual([o.texto for o in menu.opciones if o.texto.startswith('Seguro')], [
            'Seguro de coche: no, 25 euros a la semana', 'Seguro de vida: no, 20 euros a la semana',
            'Seguro de hogar: no, 15 euros a la semana'])
        self.assertTrue(any(o.texto.startswith('Saldo de tu cuenta:') for o in menu.opciones))
        self.assertTrue(any(o.texto.startswith('Retirar otra cantidad') for o in menu.opciones))
        self.assertTrue(any(o.texto.startswith('Créditos, hipotecas y obligaciones') for o in menu.opciones))

    def test_intro_contrata_y_da_de_baja_con_la_accion_original(self):
        menu = self.abrir_banco()
        menu.i = next(i for i,o in enumerate(menu.opciones) if o.texto.startswith('Seguro de hogar:'))
        accion = D(key=pygame.K_RETURN, unicode='', mod=0)
        menu.tecla(accion)
        self.assertTrue(self.vida.seguro('hogar'))
        self.assertIn('contratado', menu.opciones[menu.i].texto)
        self.assertIn('cuota se cobra cada semana', self.app.decir.call_args.args[0])
        self.assertEqual((self.p.j.dinero, self.p.j.banco), (250, 1000))
        menu.tecla(accion)
        self.assertFalse(self.vida.seguro('hogar'))
        self.assertIn(': no,', menu.opciones[menu.i].texto)

    def test_activar_por_omision_y_respetar_el_no_del_jugador(self):
        self.p.cfg.pop('seguros')
        self.assertEqual(sum(o.texto.startswith('Seguro') for o in self.abrir_banco().opciones), 3)
        self.p.cfg['seguros'] = False
        self.assertFalse(any(o.texto.startswith('Seguro') for o in self.abrir_banco().opciones))

    def test_no_aparecen_en_servidor_ni_cajero(self):
        self.p.en_servidor = True
        self.assertFalse(any(o.texto.startswith('Seguro') for o in self.abrir_banco().opciones))
        self.p.en_servidor = False
        menus_capo.menu_cajero(self.p)
        terminal = self.app.abrir.call_args.args[0]
        self.assertFalse(any(o.texto.startswith('Seguro') for o in terminal.opciones))
