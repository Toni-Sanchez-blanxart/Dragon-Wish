import tempfile
import unittest
from pathlib import Path

from dragonwish.files.carpetes import (crear_carpetes, copiar_fitxer, copiar_seguretat,
                                       moure_fitxer, esborrar_copies_antigues)
from dragonwish.files.errors import ErrorFitxer, FitxerNoExisteix


class TestCarpetes(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_crear_carpetes_i_repetir(self):
        crear_carpetes(self.dir / "a" / "b", self.dir / "c")
        crear_carpetes(self.dir / "a" / "b")  # ja existeix: no ha de fallar
        self.assertTrue((self.dir / "a" / "b").is_dir())
        self.assertTrue((self.dir / "c").is_dir())

    def test_crear_carpeta_on_hi_ha_un_fitxer(self):
        (self.dir / "fitxer").write_text("x")
        with self.assertRaises(ErrorFitxer):
            crear_carpetes(self.dir / "fitxer" / "dins")

    def test_copiar_fitxer(self):
        origen = self.dir / "o.txt"
        origen.write_text("hola", encoding="utf-8")
        copiar_fitxer(origen, self.dir / "nova" / "c.txt")
        self.assertEqual("hola", (self.dir / "nova" / "c.txt").read_text(encoding="utf-8"))
        self.assertTrue(origen.exists())

    def test_copiar_fitxer_inexistent(self):
        with self.assertRaises(FitxerNoExisteix):
            copiar_fitxer(self.dir / "no.txt", self.dir / "x.txt")

    def test_copia_de_seguretat(self):
        dades = self.dir / "data"
        dades.mkdir()
        (dades / "usuari.json").write_text("{}", encoding="utf-8")
        (dades / "notes.txt").write_text("no es copia", encoding="utf-8")
        copia = copiar_seguretat(dades, self.dir / "backup")
        self.assertTrue((copia / "usuari.json").exists())
        self.assertFalse((copia / "notes.txt").exists())

    def test_copia_de_seguretat_sense_res_per_copiar(self):
        self.assertIsNone(copiar_seguretat(self.dir / "data", self.dir / "backup"))

    def test_moure_no_sobreescriu(self):
        desti = self.dir / "processats"
        for contingut in ("primer", "segon"):
            f = self.dir / "skins.csv"
            f.write_text(contingut, encoding="utf-8")
            moure_fitxer(f, desti)
            self.assertFalse(f.exists())
        self.assertEqual(2, len(list(desti.iterdir())))

    def test_moure_fitxer_inexistent(self):
        with self.assertRaises(FitxerNoExisteix):
            moure_fitxer(self.dir / "no.csv", self.dir / "x")

    def test_esborrar_copies_antigues_deixa_les_ultimes(self):
        backup = self.dir / "backup"
        for nom in ("20260101-100000", "20260102-100000", "20260103-100000", "20260104-100000", "20260105-100000"):
            (backup / nom).mkdir(parents=True)
            (backup / nom / "usuari.json").write_text("{}")
        esborrades = esborrar_copies_antigues(backup, mantenir=3)
        self.assertEqual(2, len(esborrades))
        self.assertEqual(["20260103-100000", "20260104-100000", "20260105-100000"],
                         sorted(c.name for c in backup.iterdir()))

    def test_esborrar_copies_si_no_hi_ha_carpeta(self):
        self.assertEqual([], esborrar_copies_antigues(self.dir / "backup"))


if __name__ == "__main__":
    unittest.main()
