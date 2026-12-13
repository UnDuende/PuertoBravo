from unittest import TestCase

from juego import logistica_locales as gestion


class PruebasLogisticaLocales(TestCase):
    def setUp(self):
        self.politica = gestion.Politica(3, 8, 200, 500)

    def test_pide_antes_de_cero_y_descuenta_lo_en_camino(self):
        self.assertEqual(gestion.faltan_para_pedir(4, 4, self.politica), 0)
        previsto = gestion.stock_previsto(3, sumas=[3])
        self.assertEqual(gestion.faltan_para_pedir(3, previsto, self.politica), 2)
        self.assertEqual(gestion.faltan_para_pedir(0, 0, self.politica), 8)

    def test_pedido_antiguo_suficiente_no_se_duplica(self):
        previsto = gestion.stock_previsto(2, llenados=[8, 4])
        self.assertEqual(gestion.faltan_para_pedir(2, previsto, self.politica), 0)

    def test_rebaja_solo_porte(self):
        self.assertEqual(gestion.coste_pedido(4, 15, 20, 25), (60, 15))

    def test_reserva_no_gasta_mas_de_la_ganancia_ni_del_tope(self):
        self.assertEqual(gestion.dividir_ingreso(90, 0, 500), (90, 0))
        self.assertEqual(gestion.dividir_ingreso(90, 450, 500), (50, 40))
        self.assertEqual(gestion.dividir_ingreso(90, 520, 500), (0, 90))

    def test_rechazo_del_tope_y_de_la_caja(self):
        self.assertEqual(gestion.motivo_no_pedir(55, 60, 150, 200), "tope")
        self.assertEqual(gestion.motivo_no_pedir(55, 40, 0, 200), "caja")
        self.assertEqual(gestion.motivo_no_pedir(55, 55, 145, 200), "")

    def test_capacidad_incluye_entradas_y_no_se_extrae_mercancia_ausente(self):
        stock = {"bebidas": 6}
        self.assertFalse(gestion.puede_almacenar(stock, {"comida": 2}, 10, 3))
        self.assertTrue(gestion.puede_almacenar(stock, {"comida": 2}, 10, 2))
        self.assertFalse(gestion.extraer(stock, "bebidas", 7))
        self.assertTrue(gestion.extraer(stock, "bebidas", 4))
        self.assertEqual(stock, {"bebidas": 2})
        self.assertTrue(gestion.extraer(stock, "bebidas", 2))
        self.assertEqual(stock, {})
