"""Errors propis de la capa de fitxers. El joc els captura i mostra el missatge al jugador."""


class ErrorFitxer(Exception):
    """Error en llegir o escriure un fitxer (no existeix, sense permisos, disc ple...)."""


class FitxerNoExisteix(ErrorFitxer):
    """El fitxer demanat no existeix."""


class ErrorDades(ErrorFitxer):
    """El fitxer existeix però el contingut no és correcte (JSON trencat o camps que falten)."""
