import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")  # sense finestra: les proves no obren res
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

try:
    import pygame
except ImportError:  # pragma: no cover
    pygame = None

from dragonwish.files.errors import ErrorFitxer
from dragonwish.files.repositori import RepositoriFitxers
from dragonwish.model.models import Config, Skin, Usuari

SKINS = [Skin(1, "Shen Long", "El drac per defecte", 0, "shenlong"),
         Skin(2, "Porunga", "Gegant", 20, "porunga"),
         Skin(3, "Super Shen Long", "Daurat", 40, "super")]


@unittest.skipIf(pygame is None, "pygame no està instal·lat")
class TestInterficie(unittest.TestCase):
    def setUp(self):
        from dragonwish.ui import app as ui
        self.ui = ui
        self._tmp = tempfile.TemporaryDirectory()
        self.repo = RepositoriFitxers(Path(self._tmp.name) / "data")
        self.app = ui.App(self.repo, Config(), SKINS, Usuari("toni"))
        self.sup = pygame.Surface(self.app.mida)

    def tearDown(self):
        self._tmp.cleanup()

    def premer(self, *tecles):
        for t in tecles:
            self.app.tecla(t)

    def jugar_fins_al_final(self):
        self.app._comencar_partida()
        for _ in range(500):
            self.app.actualitzar(1000)
            if self.app.pantalla == self.ui.FINAL:
                return
        self.fail("la partida no ha acabat")

    # ---- nom ----
    def test_primer_cop_demana_el_nom_i_el_desa(self):
        app = self.ui.App(self.repo, Config(), SKINS, None)
        self.assertEqual(self.ui.NOM, app.pantalla)
        for c in "Unai":
            app.tecla(ord(c.lower()), c)
        app.tecla(pygame.K_RETURN)
        self.assertEqual(self.ui.MENU, app.pantalla)
        self.assertEqual("Unai", RepositoriFitxers(self.repo.carpeta).carregar_usuari().nom)

    def test_nom_buit_no_es_accepta(self):
        app = self.ui.App(self.repo, Config(), SKINS, None)
        app.tecla(pygame.K_RETURN)
        self.assertEqual(self.ui.NOM, app.pantalla)
        self.assertTrue(app.missatge_es_error)

    def test_nom_maxim_i_caracters_estranys(self):
        app = self.ui.App(self.repo, Config(), SKINS, None)
        for c in "a" * 30 + "@#!":
            app.tecla(ord("a"), c)
        self.assertEqual(self.ui.MAX_NOM, len(app.text_nom))
        app.tecla(pygame.K_BACKSPACE)
        self.assertEqual(self.ui.MAX_NOM - 1, len(app.text_nom))

    def test_si_no_es_pot_desar_el_nom_es_mostra_l_error(self):
        app = self.ui.App(self.repo, Config(), SKINS, None)
        app.tecla(ord("t"), "t")
        with mock.patch.object(self.repo, "desar_usuari", side_effect=ErrorFitxer("sense permisos")):
            app.tecla(pygame.K_RETURN)
        self.assertEqual(self.ui.NOM, app.pantalla)
        self.assertIn("permisos", app.missatge)

    # ---- menú ----
    def test_menu_navega_a_botiga_i_torna(self):
        self.premer(pygame.K_DOWN, pygame.K_RETURN)
        self.assertEqual(self.ui.BOTIGA, self.app.pantalla)
        self.premer(pygame.K_ESCAPE)
        self.assertEqual(self.ui.MENU, self.app.pantalla)

    def test_menu_sortir(self):
        self.premer(pygame.K_UP, pygame.K_RETURN)  # la selecció dóna la volta fins a "Sortir"
        self.assertTrue(self.app.sortir)

    # ---- partida ----
    def test_una_partida_es_desa_amb_monedes(self):
        self.jugar_fins_al_final()
        partides = RepositoriFitxers(self.repo.carpeta).carregar_partides()
        self.assertEqual(1, len(partides))
        self.assertEqual(self.app.joc.puntuacio, partides[0].puntuacio)
        self.assertEqual(self.app.resultat.monedes_guanyades, self.app.usuari.monedes)
        self.assertEqual(self.app.usuari.monedes, RepositoriFitxers(self.repo.carpeta).carregar_usuari().monedes)

    def test_abandonar_amb_esc_no_desa_res(self):
        self.app._comencar_partida()
        self.app.actualitzar(500)
        self.premer(pygame.K_ESCAPE)
        self.assertEqual(self.ui.MENU, self.app.pantalla)
        self.assertEqual([], self.repo.carregar_partides())

    def test_les_tecles_giren_el_drac(self):
        self.app._comencar_partida()
        self.premer(pygame.K_DOWN)
        self.app.actualitzar(self.app.config.velocitat_inicial_ms)
        from dragonwish.game.direccio import Direccio
        self.assertEqual(Direccio.AVALL, self.app.joc.direccio)

    def test_pausa_atura_el_joc(self):
        self.app._comencar_partida()
        self.premer(pygame.K_p)
        self.app.actualitzar(5000)
        self.assertEqual(0, self.app.joc.ticks)
        self.premer(pygame.K_p)
        self.app.actualitzar(self.app.config.velocitat_inicial_ms)
        self.assertEqual(1, self.app.joc.ticks)

    def test_si_falla_desar_la_partida_es_mostra_l_error_i_no_es_penja(self):
        with mock.patch.object(self.repo, "afegir_partida", side_effect=ErrorFitxer("disc ple")):
            self.jugar_fins_al_final()
        self.assertTrue(self.app.missatge_es_error)
        self.assertIsNone(self.app.resultat)
        self.app.dibuixar(self.sup)

    def test_enter_al_final_comenca_una_altra_partida(self):
        self.jugar_fins_al_final()
        self.premer(pygame.K_RETURN)
        self.assertEqual(self.ui.JOC, self.app.pantalla)
        self.assertEqual(0, self.app.joc.puntuacio)

    # ---- botiga ----
    def test_botiga_compra_i_equipa(self):
        self.app.usuari.monedes = 50
        self.app._anar(self.ui.BOTIGA)
        self.premer(pygame.K_DOWN, pygame.K_RETURN)  # compra Porunga
        self.assertEqual(30, self.app.usuari.monedes)
        self.assertFalse(self.app.missatge_es_error)
        self.premer(pygame.K_RETURN)  # ara ja és seva: l'equipa
        self.assertEqual(2, RepositoriFitxers(self.repo.carpeta).carregar_usuari().skin_activa_id)

    def test_botiga_sense_monedes_mostra_error(self):
        self.app._anar(self.ui.BOTIGA)
        self.premer(pygame.K_DOWN, pygame.K_RETURN)
        self.assertTrue(self.app.missatge_es_error)
        self.assertEqual(0, self.app.usuari.monedes)
        self.assertEqual([1], self.app.usuari.skins_comprades)

    # ---- rànquing i dibuix ----
    def test_ranking_mostra_les_partides(self):
        self.repo.afegir_partida("toni", 120, 12, 30)
        self.premer(pygame.K_DOWN, pygame.K_DOWN, pygame.K_RETURN)
        self.assertEqual(self.ui.RANKING, self.app.pantalla)
        self.assertEqual(1, len(self.app.files_ranking))

    def test_totes_les_pantalles_es_dibuixen_sense_errors(self):
        app = self.app
        for pantalla in (self.ui.MENU, self.ui.BOTIGA, self.ui.RANKING):
            app.pantalla = pantalla
            app.dibuixar(self.sup)
        app._comencar_partida()
        app.dibuixar(self.sup)
        app.pausa = True
        app.dibuixar(self.sup)
        self.jugar_fins_al_final()
        app.dibuixar(self.sup)
        self.ui.App(self.repo, Config(), SKINS, None).dibuixar(self.sup)

    def test_la_finestra_te_una_mida_minima(self):
        app = self.ui.App(self.repo, Config(columnes=6, files=6), SKINS, Usuari("toni"))
        self.assertGreaterEqual(app.mida[0], 520)


if __name__ == "__main__":
    unittest.main()
