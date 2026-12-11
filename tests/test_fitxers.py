import os
import tempfile
import unittest
from pathlib import Path

from dragonwish.files.errors import ErrorFitxer, FitxerNoExisteix, ErrorDades
from dragonwish.files.json_store import llegir_json, desar_json
from dragonwish.files.repositori import RepositoriFitxers
from dragonwish.model.models import Config, Usuari


class TestFitxers(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.carpeta = Path(self._tmp.name) / "data"
        self.repo = RepositoriFitxers(self.carpeta)

    def tearDown(self):
        self._tmp.cleanup()

    def test_desar_i_llegir_json(self):
        ruta = self.carpeta / "prova.json"
        desar_json(ruta, {"a": 1, "nom": "Shen Long"})
        self.assertEqual({"a": 1, "nom": "Shen Long"}, llegir_json(ruta))

    def test_dades_es_recuperen_en_reobrir(self):
        self.repo.desar_usuari(Usuari("toni", monedes=30, skins_comprades=[1, 2]))
        self.repo.afegir_partida("toni", 100, 10, 30)
        nou_repo = RepositoriFitxers(self.carpeta)  # com tancar i reobrir el joc
        self.assertEqual(30, nou_repo.carregar_usuari().monedes)
        self.assertEqual(1, len(nou_repo.carregar_partides()))

    def test_ids_de_partides_creixen(self):
        self.repo.afegir_partida("toni", 10, 1, 5)
        segona = self.repo.afegir_partida("toni", 20, 2, 6)
        self.assertEqual(2, segona.id)

    def test_fitxer_inexistent(self):
        with self.assertRaises(FitxerNoExisteix):
            llegir_json(self.carpeta / "no_existeix.json")

    def test_sense_usuari_retorna_none(self):
        self.assertIsNone(self.repo.carregar_usuari())
        self.assertEqual([], self.repo.carregar_partides())

    def test_config_inexistent_es_crea_per_defecte(self):
        self.assertEqual(Config(), self.repo.carregar_config())
        self.assertTrue(self.repo.ruta_config.exists())

    def test_json_trencat(self):
        self.carpeta.mkdir(parents=True)
        self.repo.ruta_partides.write_text("{ això no és json", encoding="utf-8")
        with self.assertRaises(ErrorDades):
            self.repo.carregar_partides()

    def test_config_trencada_usa_valors_per_defecte(self):
        self.carpeta.mkdir(parents=True)
        self.repo.ruta_config.write_text("[[[", encoding="utf-8")
        with self.assertLogs("dragonwish", level="WARNING"):
            config = self.repo.carregar_config()
        self.assertEqual(Config(), config)
        self.assertEqual("[[[", self.repo.ruta_config.read_text(encoding="utf-8"))  # no s'ha perdut

    def test_camps_que_falten(self):
        desar_json(self.repo.ruta_usuari, {"monedes": 5})  # falta "nom"
        with self.assertRaises(ErrorDades):
            self.repo.carregar_usuari()

    def test_partides_no_es_una_llista(self):
        desar_json(self.repo.ruta_partides, {"id": 1})
        with self.assertRaises(ErrorDades):
            self.repo.carregar_partides()

    def test_no_es_pot_escriure_a_una_ruta_invalida(self):
        fitxer = Path(self._tmp.name) / "fitxer.txt"
        fitxer.write_text("x", encoding="utf-8")
        with self.assertRaises(ErrorFitxer):  # "fitxer.txt" és un fitxer, no una carpeta
            desar_json(fitxer / "dins.json", {"a": 1})

    @unittest.skipIf(os.name == "nt" or os.geteuid() == 0, "els permisos no es poden provar com a root o a Windows")
    def test_sense_permisos_de_lectura(self):
        desar_json(self.repo.ruta_usuari, {"nom": "toni"})
        os.chmod(self.repo.ruta_usuari, 0)
        try:
            with self.assertRaises(ErrorFitxer):
                llegir_json(self.repo.ruta_usuari)
        finally:
            os.chmod(self.repo.ruta_usuari, 0o600)


if __name__ == "__main__":
    unittest.main()
