import json
import unittest

from dragonwish.model.models import Usuari, Partida, Skin, Config


class TestSerialitzacio(unittest.TestCase):
    def test_usuari_sobreviu_a_json(self):
        original = Usuari(nom="toni", monedes=40, skin_activa_id=2, skins_comprades=[1, 2])
        text = json.dumps(original.to_dict())
        recuperat = Usuari.from_dict(json.loads(text))
        self.assertEqual(original, recuperat)

    def test_partida_sobreviu_a_json(self):
        original = Partida(1, "toni", 120, 12, 45, "2026-12-10T12:00:00")
        recuperat = Partida.from_dict(json.loads(json.dumps(original.to_dict())))
        self.assertEqual(original, recuperat)

    def test_skin_i_config(self):
        skin = Skin(2, "Porunga", "Drac gegant", 20, "porunga")
        self.assertEqual(skin, Skin.from_dict(json.loads(json.dumps(skin.to_dict()))))
        self.assertEqual(Config(), Config.from_dict(Config().to_dict()))


if __name__ == "__main__":
    unittest.main()
