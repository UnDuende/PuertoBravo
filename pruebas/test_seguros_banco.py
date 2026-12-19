from types import SimpleNamespace as D
from unittest import TestCase
from unittest.mock import Mock, patch

import pygame

from juego import golpes_oficios, menus_capo, menus_lugares, oficios_jugados, vida_mas


class SegurosBanco(TestCase):
    def setUp(self):
        self.app = Mock(cfg={'menu_posicion': False, 'detalle_voz': 'poco'})
        self.p = D(app=self.app, cfg={'credito': False, 'seguros': True}, en_servidor=False, hon=lambda: {'embargo': 0}, hon_cobro_txt=lambda: 'Sin pagos pendientes',
                   j=D(creditos=[], dinero=250, banco=1000, banda=0, vida_mas=D(seguros=[], deuda=0, cronica='')))
        self.vida = vida_mas.VidaMas(self.p)
        otros = {k: D(opciones_lugar=lambda _: []) for k in ('bano', 'votar', 'esquiva', 'joyas', 'seguridad', 'negocios', 'desgaste', 'mascotas', 'sedes')}
        self.p.sis = D(vida_mas=self.vida, golpes_red=D(opciones_local=lambda *_: []), plazos_fijos=D(opciones_banco=lambda: []), **otros)
        banco_intereses = patch.object(menus_lugares.banco_intereses, "ultimo_txt", return_value="Intereses")
        banco_intereses.start()
        self.addCleanup(banco_intereses.stop)
        self.banco = D(id='oc_banco', tipo='banco', nombre='Banco de la Bahía')
        for modulo in (golpes_oficios, oficios_jugados):           # lo que añaden los demás sistemas a cualquier sitio, fuera
            limpiar = patch.object(modulo, 'con_lugar', side_effect=lambda p, l, ops: ops)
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
        textos = [o.texto for o in menu.opciones]
        creditos = next(i for i, t in enumerate(textos) if t.startswith('Créditos, hipotecas y obligaciones'))
        self.assertTrue(textos[creditos + 1].startswith('Seguro de coche'))
        self.assertLess(creditos + 3, textos.index('Atracar el banco'))

    def test_con_antecedentes_anuncia_la_cuota_que_se_cobra(self):
        self.p.hon_antecedentes = lambda: ['robo']
        self.p.dia = 7
        menu = self.abrir_banco()
        self.assertIn('Seguro de coche: no, 37 euros a la semana', [o.texto for o in menu.opciones])
        self.p.j.vida_mas.seguros.append('coche')
        self.vida._cobrar_semana()
        self.assertEqual(self.p.j.banco, 1000 - 37)

    def test_intro_contrata_y_da_de_baja_con_la_accion_original(self):
        menu = self.abrir_banco()
        menu.i = next(i for i,o in enumerate(menu.opciones) if o.texto.startswith('Seguro de hogar:'))
        accion = D(key=pygame.K_RETURN, unicode='', mod=0)
        menu.tecla(accion)
        self.assertTrue(self.vida.seguro('hogar'))
        self.assertIn('contratado', menu.opciones[menu.i].texto)
        self.assertIn('cuota se cobra cada semana', self.app.decir.call_args.args[0])
        self.assertEqual(self.app.son.call_args.args[0], 'caja')
        self.assertEqual((self.p.j.dinero, self.p.j.banco), (250, 1000))
        menu.tecla(accion)
        self.assertFalse(self.vida.seguro('hogar'))
        self.assertIn(': no,', menu.opciones[menu.i].texto)
        self.assertEqual(self.app.son.call_args.args[0], 'menu_atras')

    def test_sin_creditos_los_seguros_se_cobran_igual(self):
        self.p.cfg['credito'] = False
        self.p.dia = 14
        self.p.j.vida_mas.seguros.append('vida')
        from juego import enfermedades_cronicas
        with patch.object(enfermedades_cronicas, "al_dia", lambda *a, **k: None):     # aquí solo se prueba el cobro de los seguros
            self.vida._al_dia()
        self.assertEqual(self.p.j.banco, 1000 - 20)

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
