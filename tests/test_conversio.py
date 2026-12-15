import json
import tempfile
import unittest
from pathlib import Path

from dragonwish.files.conversio import convertir_skins_csv_a_json, carregar_skins, llegir_skins_csv
from dragonwish.files.errors import ErrorDades, FitxerNoExisteix
from dragonwish.files.importador import importar_skins

CSV_OK = "id,nom,descripcio,preu,sprite\n1,Shen Long,Per defecte,0,shenlong\n2,Porunga,Drac gegant,20,porunga\n"


class TestConversio(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def csv(self, text, nom="skins.csv"):
        ruta = self.dir / nom
        ruta.write_text(text, encoding="utf-8")
        return ruta

    def test_csv_a_json(self):
        ruta_json = self.dir / "skins.json"
        skins = convertir_skins_csv_a_json(self.csv(CSV_OK), ruta_json)
        self.assertEqual(2, len(skins))
        dades = json.loads(ruta_json.read_text(encoding="utf-8"))
        self.assertEqual({"id": 2, "nom": "Porunga", "descripcio": "Drac gegant", "preu": 20, "sprite": "porunga"}, dades[1])
        self.assertEqual(skins, carregar_skins(ruta_json))

    def test_csv_inexistent(self):
        with self.assertRaises(FitxerNoExisteix):
            llegir_skins_csv(self.dir / "no.csv")

    def test_falten_columnes(self):
        with self.assertRaises(ErrorDades):
            llegir_skins_csv(self.csv("id,nom\n1,Shen Long\n"))

    def test_preu_no_numeric(self):
        with self.assertRaises(ErrorDades) as cm:
            llegir_skins_csv(self.csv("id,nom,descripcio,preu,sprite\n1,A,B,gratis,a\n"))
        self.assertIn("Línia 2", str(cm.exception))

    def test_id_repetit(self):
        with self.assertRaises(ErrorDades):
            llegir_skins_csv(self.csv("id,nom,descripcio,preu,sprite\n1,A,B,0,a\n1,C,D,5,c\n"))

    def test_csv_buit(self):
        with self.assertRaises(ErrorDades):
            llegir_skins_csv(self.csv(""))
        with self.assertRaises(ErrorDades):
            llegir_skins_csv(self.csv("id,nom,descripcio,preu,sprite\n"))

    def test_fila_incompleta(self):
        with self.assertRaises(ErrorDades):
            llegir_skins_csv(self.csv("id,nom,descripcio,preu,sprite\n1,A,B\n"))

    def test_importar_converteix_i_mou_el_csv(self):
        (self.dir / "import").mkdir()
        self.csv(CSV_OK, "import/skins.csv")
        self.assertEqual(2, importar_skins(self.dir / "import", self.dir / "data"))
        self.assertTrue((self.dir / "data" / "skins.json").exists())
        self.assertFalse((self.dir / "import" / "skins.csv").exists())
        self.assertTrue((self.dir / "import" / "processats" / "skins.csv").exists())

    def test_importar_sense_csv_no_fa_res(self):
        self.assertEqual(0, importar_skins(self.dir / "import", self.dir / "data"))

    def test_csv_amb_errors_no_es_mou(self):
        (self.dir / "import").mkdir()
        self.csv("id,nom\n1,X\n", "import/skins.csv")
        with self.assertRaises(ErrorDades):
            importar_skins(self.dir / "import", self.dir / "data")
        self.assertTrue((self.dir / "import" / "skins.csv").exists())  # es queda per poder corregir-lo
        self.assertFalse((self.dir / "data" / "skins.json").exists())


if __name__ == "__main__":
    unittest.main()
