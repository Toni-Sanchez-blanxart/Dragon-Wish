import os
import tempfile
import unittest
from pathlib import Path

from dragonwish.files.acces import (MIDA, escriure_registres, comptar_registres, llegir_sequencial,
                                    llegir_aleatori, modificar_puntuacio)
from dragonwish.files.errors import ErrorDades, FitxerNoExisteix
from dragonwish.model.models import Partida


def partides(n=10):
    return [Partida(i, f"jug{i}", i * 10, i, 20 + i, "") for i in range(n)]


class TestAcces(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.ruta = Path(self._tmp.name) / "p.dat"
        escriure_registres(self.ruta, partides())

    def tearDown(self):
        self._tmp.cleanup()

    def test_mida_del_fitxer(self):
        self.assertEqual(10, comptar_registres(self.ruta))
        self.assertEqual(10 * MIDA, self.ruta.stat().st_size)

    def test_sequencial_recupera_tot_en_ordre(self):
        self.assertEqual(partides(), list(llegir_sequencial(self.ruta)))

    def test_aleatori_dona_el_mateix_que_el_sequencial(self):
        seq = list(llegir_sequencial(self.ruta))
        for i in (0, 4, 9):
            self.assertEqual(seq[i], llegir_aleatori(self.ruta, i))

    def test_registre_fora_de_rang(self):
        for pos in (-1, 10, 99):
            with self.assertRaises(ErrorDades):
                llegir_aleatori(self.ruta, pos)

    def test_modificar_nomes_canvia_un_registre(self):
        abans = list(llegir_sequencial(self.ruta))
        mida_abans = self.ruta.stat().st_size
        modificar_puntuacio(self.ruta, 3, 777)
        despres = list(llegir_sequencial(self.ruta))
        self.assertEqual(mida_abans, self.ruta.stat().st_size)
        self.assertEqual(777, despres[3].puntuacio)
        for i in range(10):
            if i != 3:
                self.assertEqual(abans[i], despres[i])

    def test_fitxer_inexistent(self):
        with self.assertRaises(FitxerNoExisteix):
            llegir_aleatori(self.ruta.with_name("no.dat"), 0)
        with self.assertRaises(FitxerNoExisteix):
            list(llegir_sequencial(self.ruta.with_name("no.dat")))

    def test_fitxer_malmes(self):
        with open(self.ruta, "ab") as f:
            f.write(b"abc")  # ja no és múltiple de MIDA
        with self.assertRaises(ErrorDades):
            list(llegir_sequencial(self.ruta))
        with self.assertRaises(ErrorDades):
            llegir_aleatori(self.ruta, 0)

    def test_nom_massa_llarg(self):
        with self.assertRaises(ErrorDades):
            escriure_registres(self.ruta, [Partida(1, "x" * 40, 1, 1, 1, "")])

    def test_valor_fora_de_rang(self):
        with self.assertRaises(ErrorDades):
            escriure_registres(self.ruta, [Partida(1, "a", -5, 1, 1, "")])


if __name__ == "__main__":
    unittest.main()
