import random
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from dragonwish.files.errors import ErrorFitxer
from dragonwish.files.repositori import RepositoriFitxers
from dragonwish.game.estat import EstatJoc
from dragonwish.model.models import Config, Usuari, Skin
from dragonwish.service.errors import ErrorRegla
from dragonwish.service.partida_service import acabar_partida, ranking
from dragonwish.service.skin_service import comprar_skin, equipar_skin

SKINS = [Skin(1, "Shen Long", "", 0, "a"), Skin(2, "Porunga", "", 20, "b"), Skin(3, "Super", "", 40, "c")]


def estat_amb(puntuacio, boles=5):
    e = EstatJoc(rng=random.Random(1))
    e.puntuacio, e.boles_menjades = puntuacio, boles
    return e


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.repo = RepositoriFitxers(Path(self._tmp.name) / "data")
        self.config = Config()
        self.usuari = Usuari("toni")

    def tearDown(self):
        self._tmp.cleanup()


class TestPartida(Base):
    def test_desa_partida_i_suma_monedes(self):
        r = acabar_partida(self.repo, self.config, self.usuari, estat_amb(120), 40)
        self.assertEqual(12, r.monedes_guanyades)
        self.assertEqual(12, self.usuari.monedes)
        nou = RepositoriFitxers(self.repo.carpeta)  # com reobrir el joc
        self.assertEqual(12, nou.carregar_usuari().monedes)
        self.assertEqual(120, nou.carregar_partides()[0].puntuacio)

    def test_monedes_es_divisio_entera(self):
        r = acabar_partida(self.repo, self.config, self.usuari, estat_amb(119), 10)
        self.assertEqual(11, r.monedes_guanyades)

    def test_record(self):
        self.assertTrue(acabar_partida(self.repo, self.config, self.usuari, estat_amb(100), 10).nou_record)
        self.assertFalse(acabar_partida(self.repo, self.config, self.usuari, estat_amb(80), 10).nou_record)
        self.assertFalse(acabar_partida(self.repo, self.config, self.usuari, estat_amb(100), 10).nou_record)  # empat
        self.assertTrue(acabar_partida(self.repo, self.config, self.usuari, estat_amb(150), 10).nou_record)

    def test_zero_punts_no_dona_monedes_ni_record(self):
        r = acabar_partida(self.repo, self.config, self.usuari, estat_amb(0, 0), 3)
        self.assertEqual(0, r.monedes_guanyades)
        self.assertFalse(r.nou_record)
        self.assertEqual(1, len(self.repo.carregar_partides()))

    def test_si_falla_desar_l_usuari_es_restaura_en_memoria(self):
        with mock.patch.object(self.repo, "desar_usuari", side_effect=ErrorFitxer("disc ple")):
            with self.assertRaises(ErrorFitxer) as cm:
                acabar_partida(self.repo, self.config, self.usuari, estat_amb(100), 10)
        self.assertIn("monedes", str(cm.exception))
        self.assertEqual(0, self.usuari.monedes)

    def test_el_record_es_per_jugador(self):
        acabar_partida(self.repo, self.config, Usuari("unai"), estat_amb(500), 10)
        self.assertTrue(acabar_partida(self.repo, self.config, self.usuari, estat_amb(50), 10).nou_record)


class TestRanking(Base):
    def test_millor_puntuacio_per_jugador_ordenada(self):
        for nom, punts in [("toni", 100), ("toni", 300), ("unai", 200), ("marta", 200)]:
            self.repo.afegir_partida(nom, punts, 1, 1)
        files = ranking(self.repo)
        self.assertEqual([("toni", 300, 2), ("marta", 200, 1), ("unai", 200, 1)],
                         [(f.usuari, f.millor_puntuacio, f.partides) for f in files])

    def test_top(self):
        for i in range(15):
            self.repo.afegir_partida(f"j{i:02}", i, 1, 1)
        self.assertEqual(10, len(ranking(self.repo)))
        self.assertEqual(3, len(ranking(self.repo, top=3)))

    def test_sense_partides(self):
        self.assertEqual([], ranking(self.repo))


class TestBotiga(Base):
    def test_comprar_skin(self):
        self.usuari.monedes = 50
        comprar_skin(self.repo, self.usuari, SKINS, 2)
        self.assertEqual(30, self.usuari.monedes)
        self.assertEqual([1, 2], self.usuari.skins_comprades)
        desat = RepositoriFitxers(self.repo.carpeta).carregar_usuari()
        self.assertEqual(30, desat.monedes)
        self.assertEqual([1, 2], desat.skins_comprades)

    def test_sense_prou_monedes(self):
        self.usuari.monedes = 19
        with self.assertRaises(ErrorRegla):
            comprar_skin(self.repo, self.usuari, SKINS, 2)
        self.assertEqual(19, self.usuari.monedes)
        self.assertEqual([1], self.usuari.skins_comprades)

    def test_preu_exacte(self):
        self.usuari.monedes = 20
        comprar_skin(self.repo, self.usuari, SKINS, 2)
        self.assertEqual(0, self.usuari.monedes)

    def test_skin_repetida(self):
        self.usuari.monedes = 100
        comprar_skin(self.repo, self.usuari, SKINS, 2)
        with self.assertRaises(ErrorRegla):
            comprar_skin(self.repo, self.usuari, SKINS, 2)
        self.assertEqual(80, self.usuari.monedes)  # no s'ha cobrat dues vegades

    def test_skin_inexistent(self):
        with self.assertRaises(ErrorRegla):
            comprar_skin(self.repo, self.usuari, SKINS, 99)

    def test_si_falla_desar_no_es_cobra(self):
        self.usuari.monedes = 50
        with mock.patch.object(self.repo, "desar_usuari", side_effect=ErrorFitxer("sense permisos")):
            with self.assertRaises(ErrorFitxer):
                comprar_skin(self.repo, self.usuari, SKINS, 2)
        self.assertEqual(50, self.usuari.monedes)
        self.assertEqual([1], self.usuari.skins_comprades)

    def test_equipar(self):
        self.usuari.monedes = 50
        comprar_skin(self.repo, self.usuari, SKINS, 2)
        equipar_skin(self.repo, self.usuari, 2)
        self.assertEqual(2, RepositoriFitxers(self.repo.carpeta).carregar_usuari().skin_activa_id)

    def test_no_es_pot_equipar_una_skin_que_no_es_te(self):
        with self.assertRaises(ErrorRegla):
            equipar_skin(self.repo, self.usuari, 3)
        self.assertEqual(1, self.usuari.skin_activa_id)


if __name__ == "__main__":
    unittest.main()
