"""Errors de les regles del joc (no tenen a veure amb fitxers): per exemple, comprar sense monedes."""


class ErrorRegla(Exception):
    """Una acció no es pot fer perquè no ho permeten les regles del joc."""
