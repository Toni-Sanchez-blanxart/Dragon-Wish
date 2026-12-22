import random
import unittest

from dragonwish.game.direccio import Direccio, Posicio
from dragonwish.game.estat import (EstatJoc, interval_ms, JUGANT, ACABADA, VICTORIA,
                                   CAUSA_PARET, CAUSA_COS)
from dragonwish.game.text import dibuixar_text


def joc(**kw):
    return EstatJoc(rng=random.Random(1), **kw)


class TestInici(unittest.TestCase):
    def test_estat_inicial(self):
        j = joc()
        self.assertEqual(3, len(j.serp))
        self.assertEqual(Posicio(10, 10), j.serp[0])
        self.assertEqual(Direccio.DRETA, j.direccio)
        self.assertEqual(JUGANT, j.estat)
        self.assertNotIn(j.bola, j.serp)

    def test_mapa_massa_petit(self):
        with self.assertRaises(ValueError):
            EstatJoc(columnes=3, files=3)

    def test_mateixa_llavor_mateixa_bola(self):
        self.assertEqual(joc().bola, joc().bola)


class TestMoviment(unittest.TestCase):
    def test_avancar_mou_el_cap_i_la_cua(self):
        j = joc()
        j.bola = Posicio(0, 0)  # lluny
        j.avancar()
        self.assertEqual([Posicio(11, 10), Posicio(10, 10), Posicio(9, 10)], j.serp)

    def test_no_es_pot_girar_180(self):
        j = joc()
        j.canviar_direccio(Direccio.ESQUERRA)
        j.bola = Posicio(0, 0)
        j.avancar()
        self.assertEqual(Direccio.DRETA, j.direccio)

    def test_girar_canvia_la_direccio(self):
        j = joc()
        j.bola = Posicio(0, 0)
        j.canviar_direccio(Direccio.AMUNT)
        j.avancar()
        self.assertEqual(Posicio(10, 9), j.serp[0])

    def test_dos_girs_rapids_s_apliquen_en_ordre(self):
        j = joc()
        j.bola = Posicio(0, 0)
        j.canviar_direccio(Direccio.AMUNT)
        j.canviar_direccio(Direccio.ESQUERRA)  # vàlid: és 90 graus respecte a AMUNT
        j.avancar()
        j.avancar()
        self.assertEqual(Direccio.ESQUERRA, j.direccio)
        self.assertEqual(Posicio(9, 9), j.serp[0])

    def test_gir_de_180_encadenat_s_ignora(self):
        j = joc()
        j.canviar_direccio(Direccio.ESQUERRA)  # oposada a DRETA: ignorat
        self.assertEqual(0, len(j._girs))


class TestMenjar(unittest.TestCase):
    def test_menjar_suma_punts_i_creix(self):
        j = joc(punts_per_bola=10)
        j.bola = Posicio(11, 10)
        j.avancar()
        self.assertEqual(10, j.puntuacio)
        self.assertEqual(1, j.boles_menjades)
        self.assertEqual(4, len(j.serp))
        self.assertNotIn(j.bola, j.serp)

    def test_sense_menjar_la_longitud_no_canvia(self):
        j = joc()
        j.bola = Posicio(0, 0)
        j.avancar()
        self.assertEqual(3, len(j.serp))
        self.assertEqual(0, j.puntuacio)


class TestXocs(unittest.TestCase):
    def test_xoc_amb_cada_paret(self):
        casos = [(Direccio.DRETA, Posicio(19, 5)), (Direccio.ESQUERRA, Posicio(0, 5)),
                 (Direccio.AMUNT, Posicio(5, 0)), (Direccio.AVALL, Posicio(5, 19))]
        for direccio, cap in casos:
            with self.subTest(direccio=direccio):
                j = joc()
                j.serp = [cap, Posicio(cap.x - direccio.dx, cap.y - direccio.dy)]
                j.direccio = direccio
                j.bola = Posicio(10, 10)
                j.avancar()
                self.assertEqual(ACABADA, j.estat)
                self.assertEqual(CAUSA_PARET, j.causa)

    def test_xoc_amb_el_propi_cos(self):
        j = joc()
        # serp enrotllada: el cap (5,5) va cap avall i (5,6) és el cos
        j.serp = [Posicio(5, 5), Posicio(4, 5), Posicio(4, 6), Posicio(5, 6), Posicio(6, 6), Posicio(6, 5)]
        j.direccio = Direccio.AVALL
        j.bola = Posicio(0, 0)
        j.avancar()
        self.assertEqual(ACABADA, j.estat)
        self.assertEqual(CAUSA_COS, j.causa)

    def test_es_pot_entrar_a_la_casella_que_deixa_la_cua(self):
        j = joc()
        # quadrat 2x2: el cap va cap on era la cua i aquesta s'ha mogut
        j.serp = [Posicio(5, 5), Posicio(5, 6), Posicio(4, 6), Posicio(4, 5)]
        j.direccio = Direccio.ESQUERRA
        j.bola = Posicio(0, 0)
        j.avancar()
        self.assertEqual(JUGANT, j.estat)

    def test_despres_d_acabar_no_es_mou(self):
        j = joc()
        j.serp = [Posicio(19, 5), Posicio(18, 5)]
        j.bola = Posicio(10, 10)
        j.avancar()
        abans = list(j.serp)
        j.avancar()
        j.canviar_direccio(Direccio.AMUNT)
        j.avancar()
        self.assertEqual(abans, j.serp)


class TestVictoria(unittest.TestCase):
    def test_omplir_el_mapa_es_victoria(self):
        j = EstatJoc(columnes=4, files=1, rng=random.Random(1))
        self.assertEqual(Posicio(3, 0), j.bola)  # l'única casella lliure
        j.avancar()
        self.assertEqual(VICTORIA, j.estat)
        self.assertEqual(4, len(j.serp))
        self.assertIsNone(j.bola)


class TestVelocitat(unittest.TestCase):
    def test_interval(self):
        self.assertEqual(150, interval_ms(150, 0))
        self.assertEqual(150, interval_ms(150, 4))
        self.assertEqual(142, interval_ms(150, 5))
        self.assertEqual(134, interval_ms(150, 10))

    def test_interval_minim(self):
        self.assertEqual(70, interval_ms(150, 10_000))


class TestText(unittest.TestCase):
    def test_dibuix(self):
        j = EstatJoc(columnes=5, files=1, rng=random.Random(1))
        self.assertEqual(5, len(dibuixar_text(j)))
        self.assertEqual(1, dibuixar_text(j).count("@"))
        self.assertEqual(2, dibuixar_text(j).count("o"))
        self.assertEqual(1, dibuixar_text(j).count("O"))


if __name__ == "__main__":
    unittest.main()
