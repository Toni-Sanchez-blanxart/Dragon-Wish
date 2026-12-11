"""Guarda i recupera config, usuari i partides en fitxers JSON dins d'una carpeta de dades."""
import logging
from datetime import datetime
from pathlib import Path

from dragonwish.files.errors import ErrorFitxer, FitxerNoExisteix, ErrorDades
from dragonwish.files.json_store import llegir_json, desar_json
from dragonwish.model.models import Config, Usuari, Partida

log = logging.getLogger("dragonwish")


def _a_objecte(classe, dades, ruta):
    """Reconstrueix un objecte i converteix els errors de camps en ErrorDades."""
    try:
        return classe.from_dict(dades)
    except (TypeError, AttributeError):
        raise ErrorDades(f"El fitxer {ruta} té camps incorrectes o incomplets.") from None


class RepositoriFitxers:
    def __init__(self, carpeta="data"):
        self.carpeta = Path(carpeta)
        self.ruta_config = self.carpeta / "config.json"
        self.ruta_usuari = self.carpeta / "usuari.json"
        self.ruta_partides = self.carpeta / "partides.json"

    # --- configuració ---
    def carregar_config(self) -> Config:
        """Retorna la configuració. Si el fitxer no existeix el crea amb valors per defecte;
        si està malmès, avisa i fa servir els valors per defecte (sense perdre el fitxer dolent)."""
        try:
            return _a_objecte(Config, llegir_json(self.ruta_config), self.ruta_config)
        except FitxerNoExisteix:
            log.info("No hi ha config.json, es crea amb els valors per defecte.")
            config = Config()
            self.desar_config(config)
            return config
        except ErrorDades as e:
            log.warning("%s Es fan servir els valors per defecte.", e)
            return Config()

    def desar_config(self, config: Config):
        desar_json(self.ruta_config, config.to_dict())

    # --- usuari ---
    def carregar_usuari(self):
        """Retorna l'usuari desat o None si encara no n'hi ha cap."""
        try:
            return _a_objecte(Usuari, llegir_json(self.ruta_usuari), self.ruta_usuari)
        except FitxerNoExisteix:
            return None

    def desar_usuari(self, usuari: Usuari):
        desar_json(self.ruta_usuari, usuari.to_dict())

    # --- partides ---
    def carregar_partides(self) -> list:
        try:
            dades = llegir_json(self.ruta_partides)
        except FitxerNoExisteix:
            return []
        if not isinstance(dades, list):
            raise ErrorDades(f"El fitxer {self.ruta_partides} hauria de contenir una llista de partides.")
        return [_a_objecte(Partida, d, self.ruta_partides) for d in dades]

    def afegir_partida(self, usuari: str, puntuacio: int, boles: int, durada: int) -> Partida:
        """Afegeix una partida nova al final del fitxer i la retorna."""
        partides = self.carregar_partides()
        nou_id = max((p.id for p in partides), default=0) + 1
        partida = Partida(nou_id, usuari, puntuacio, boles, durada, datetime.now().isoformat(timespec="seconds"))
        partides.append(partida)
        desar_json(self.ruta_partides, [p.to_dict() for p in partides])
        return partida
