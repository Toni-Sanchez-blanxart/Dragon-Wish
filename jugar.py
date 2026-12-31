"""Obre el joc amb finestra. Executa: python jugar.py"""
import logging
import sys

from dragonwish.files.conversio import carregar_skins
from dragonwish.files.errors import ErrorFitxer
from dragonwish.files.preparacio import preparar_dades
from dragonwish.files.repositori import RepositoriFitxers


def main():
    logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
    try:
        import pygame  # noqa: F401
        from dragonwish.ui.app import executar
    except ImportError:
        print("[ERROR] Falta pygame. Instal·la'l amb: pip install -r requirements.txt")
        sys.exit(1)
    try:
        preparar_dades()
        repo = RepositoriFitxers("data")
        config = repo.carregar_config()
        skins = carregar_skins(repo.carpeta / "skins.json")
        usuari = repo.carregar_usuari()
    except ErrorFitxer as e:
        print(f"[ERROR] {e}")
        print("El joc no pot començar amb aquestes dades. Revisa les carpetes data/, import/ i backup/.")
        sys.exit(1)
    executar(repo, config, skins, usuari)


if __name__ == "__main__":
    main()
