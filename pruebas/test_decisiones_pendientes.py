from types import SimpleNamespace as D
from unittest import TestCase
from unittest.mock import Mock, patch

import pygame

from juego import alcaldia, clientela, decisiones_pendientes as dp, menus_alcaldia, menus_movil
from juego.menus import Menu


class App:
    cfg = {'menu_posicion': False, 'detalle_voz': 'poco'}

    def __init__(self):
        self.pila = []
        self.decir = Mock()
        self.son = Mock()

    def abrir(self, menu):
        self.pila.append(menu)
        menu.al_entrar()

    def cerrar(self, menu):
        self.pila.remove(menu)
        if self.pila:
            self.pila[-1].al_entrar()

    def tecla(self, tecla):
        self.pila[-1].tecla(D(key=tecla, unicode='', mod=0))


class Decisiones(TestCase):
    def setUp(self):
        self.app = App()
        self.app.abrir(Menu(self.app, "Móvil", []))
        self.a = {'id': 'terraza', 'dia': 2, 'plazo': 3}
        self.b = {'id': 'ruido', 'dia': 2, 'plazo': 2}
        self.cfg = {'opciones': [{'texto': 'Sí, concederlo', 'arcas': -800}, {'texto': 'No concederlo'}],
                    'texto': 'Una terraza', 'ignorar': 1, 'movil': True}
        self.cfgb = dict(self.cfg, texto='Una queja', movil=False)
        self.cr = {'id': 'crisis', 'dia': 2, 'plazo': 2}
        self.pleno = {'dia': 4, 'ordenanza': 'tasa_terrazas', 'votos': 0}
        self.l = D(id='tienda', nombre='Tienda', mapa='puerto_bravo')
        self.s = {'local': 'tienda', 'tipo': 'genero', 'hasta': 2*1440+850, 'texto': 'Faltan bebidas', 'sid': 'bebidas'}
        self.viejo = dict(self.s, hasta=2*1440+50)
        self.m = {'arcas': 6850, 'crisis': self.cr}
        self.p = D(app=self.app, dia=2, reloj=800, en_servidor=False, lugares={'tienda': self.l}, decir=Mock(),
                   alc_gobernadas=lambda: ['puerto_bravo'], alc_nombre_loc=lambda _: 'Puerto Bravo',
                   alc_l=lambda _: self.m, alc_pleno=lambda _: self.pleno, alc_titere=lambda _: False, poc=lambda: {},
                   alc_gobiernas=lambda _: True, alc_despacho=lambda _: D(nombre='Ayuntamiento'), gps_a_lugar=Mock(),
                   alc_impacto_arcas=lambda mid, op: op.get('arcas', 0), alc_resolver_asunto=Mock(return_value='Hecho'),
                   j=D(dinero=100, banda=0, clientela=D(avisos=[self.s, self.viejo])),
                   mapas={'puerto_bravo': D(nombre='Puerto Bravo')})
        self.p.alc_asuntos = lambda mid, movil=False: [(0, self.a, self.cfg)] + ([] if movil else [(1, self.b, self.cfgb)])
        self.cl = clientela.Clientela(self.p)
        self.cl.activa = lambda: True
        self.cl._coste_seccion = Mock(return_value=25)
        self.cl._pedir_desde_aviso = Mock(return_value='Pedido')
        self.p.sis = D(clientela=self.cl)
        for nombre, valor in [('gobierno', True), ('es_pb', True), ('crisis_def', self.cfg),
                              ('ordenanza_def', {'nombre': 'Tasa de terrazas', 'id': 'tasa_terrazas'})]:
            m = patch.object(alcaldia, nombre, return_value=valor)
            m.start()
            self.addCleanup(m.stop)
    def test_orden_plazo_y_deduplicacion(self):
        self.p.j.clientela.avisos.append(self.s.copy())
        filas = dp.reunir(self.p)
        self.assertEqual([f.clave[0] for f in filas], ['genero', 'asunto', 'crisis', 'asunto', 'pleno'])
        self.assertEqual(sum(dp._hoy(self.p, f) for f in filas), 3)
        self.assertEqual(dp._plazo(self.p, filas[0]), 'Vence hoy a las 2 y 10 de la tarde')
        self.assertIn('No concederlo', filas[1].ayuda)

    def test_teclas_f1_entrar_volver_al_mismo_aviso(self):
        self.p.dia = 2
        dp.abrir(self.p)
        menu = self.app.pila[-1]
        self.assertIn('Vencen hoy: 3', menu.titulo)
        clave = menu.opciones[0].decision
        self.app.tecla(pygame.K_F1)
        self.assertIn('no se hace ningún pedido', self.app.decir.call_args.args[0])
        self.app.tecla(pygame.K_RETURN)
        self.app.tecla(pygame.K_RETURN)
        self.cl._pedir_desde_aviso.assert_not_called()
        self.app.tecla(pygame.K_ESCAPE)
        self.assertIs(self.app.pila[-1], menu)
        self.assertEqual(menu.opciones[menu.i].decision, clave)

    def test_posponer_solo_oculta_y_se_puede_volver_a_ver(self):
        dp.abrir(self.p)
        menu = self.app.pila[-1]
        self.app.tecla(pygame.K_RETURN)
        self.app.tecla(pygame.K_DOWN)
        self.app.tecla(pygame.K_RETURN)
        self.assertIn(self.s, self.p.j.clientela.avisos)
        self.assertEqual(menu.titulo.split('Vencen hoy: ')[1][0], '2')
        next(o for o in menu.opciones if o.texto == 'Mostrar lo pospuesto').accion()
        self.assertIn('Vencen hoy: 3', menu.titulo)

    def test_despacho_solo_marca_gps_si_se_elige(self):
        f = next(f for f in dp.reunir(self.p) if f.clave[0]=='asunto' and f.clave[2]=='ruido')
        f.abrir()
        self.p.gps_a_lugar.assert_not_called()
        self.p.alc_resolver_asunto.assert_not_called()
        self.app.tecla(pygame.K_RETURN)
        self.p.gps_a_lugar.assert_called_once_with(D(nombre='Ayuntamiento'), desvio=True)
        self.p.alc_resolver_asunto.assert_not_called()

    def test_gasto_municipal_cancelar_y_revisar_saldo_cambiado(self):
        menus_alcaldia.abrir_asunto(self.p, 'puerto_bravo', self.a, desde_movil=True)
        self.app.tecla(pygame.K_RETURN)
        self.assertIn('quedarían 6050', self.app.pila[-1].titulo)
        self.app.tecla(pygame.K_RETURN)
        self.p.alc_resolver_asunto.assert_not_called()
        self.app.tecla(pygame.K_RETURN)
        self.m['arcas'] -= 1
        self.app.pila[-1].opciones[1].accion()
        self.p.alc_resolver_asunto.assert_not_called()
        self.app.tecla(pygame.K_RETURN)
        self.app.pila[-1].opciones[1].accion()
        self.p.alc_resolver_asunto.assert_called_once_with('puerto_bravo', 0, 0)

    def test_pacto_lee_tres_mil_y_no_cobra_dos_veces(self):
        def pactar(mid, grupo):
            self.m['arcas'] -= 3000
            return 'Pactado'
        self.p.alc_negociar = Mock(side_effect=pactar)
        self.p.po_favores = lambda: []
        with patch.object(alcaldia, 'loc_def', return_value={'grupos': {'comerciantes': 28}}):
            menus_alcaldia.menu_pleno(self.p, 'puerto_bravo')
            next(o for o in self.app.pila[-1].opciones if o.texto.startswith('Negociar')).accion()
            self.app.tecla(pygame.K_RETURN)
            self.assertIn('3000 euros de las arcas', self.app.pila[-1].titulo)
            self.assertIn('quedarían 3850', self.app.pila[-1].titulo)
            self.p.alc_negociar.assert_not_called()
            confirmar = self.app.pila[-1].opciones[1].accion
            confirmar()
            confirmar()
            self.p.alc_negociar.assert_called_once_with('puerto_bravo', 'comerciantes')

    def test_negociar_refresca_el_pleno_y_suena_error_sin_resultado(self):
        def pactar(mid, grupo):
            self.m['arcas'] -= 3000
            self.pleno['votos'] += 3
            return 'Pactado'
        self.p.alc_negociar = Mock(side_effect=pactar)
        self.p.po_favores = lambda: []
        with patch.object(alcaldia, 'loc_def', return_value={'grupos': {'comerciantes': 28}}):
            menus_alcaldia.menu_pleno(self.p, 'puerto_bravo')
            pleno = self.app.pila[-1]
            next(o for o in pleno.opciones if o.texto.startswith('Negociar')).accion()
            self.app.tecla(pygame.K_RETURN)
            self.app.pila[-1].opciones[1].accion()
            self.assertIs(self.app.pila[-1], pleno)
            self.assertIn('Votos que has movido: 3', pleno.opciones[0].texto)
            self.p.alc_negociar = Mock(return_value='')
            self.app.son.reset_mock()
            next(o for o in pleno.opciones if o.texto.startswith('Negociar')).accion()
            self.app.tecla(pygame.K_RETURN)
            self.app.pila[-1].opciones[1].accion()
            self.app.son.assert_any_call('error')

    def test_abre_el_aviso_original_sin_encargar(self):
        self.assertTrue(self.cl.abrir_aviso(self.s))
        self.assertIn('Sí, pide más', self.app.pila[-1].opciones[0].texto)
        self.cl._pedir_desde_aviso.assert_not_called()
        self.assertFalse(self.cl.abrir_aviso(self.viejo))

    def test_agrupado_en_lo_de_ahora_y_fuera_de_servidores(self):
        o = dp.opciones_movil(self.p)[0]
        self.assertIn(o.texto, menus_movil._prefijos_movil()['ahora'])
        self.p.en_servidor = True
        self.assertEqual(dp.opciones_movil(self.p), [])
        self.assertEqual(dp.reunir(self.p), [])
