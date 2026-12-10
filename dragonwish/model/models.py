"""Classes de dades del joc. Es converteixen a JSON amb to_dict() i es reconstrueixen amb from_dict()."""
from dataclasses import dataclass, field, asdict


@dataclass
class Config:
    """Configuració del joc (config.json). Els valors per defecte s'usen si el fitxer no existeix."""
    columnes: int = 20
    files: int = 20
    punts_per_bola: int = 10
    punts_per_moneda: int = 10
    velocitat_inicial_ms: int = 150

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Config":
        return cls(**d)


@dataclass
class Usuari:
    """Jugador amb monedes i inventari de skins (usuari.json)."""
    nom: str
    monedes: int = 0
    skin_activa_id: int = 1
    skins_comprades: list = field(default_factory=lambda: [1])

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Usuari":
        return cls(**d)


@dataclass
class Partida:
    """Resultat d'una partida acabada (partides.json)."""
    id: int
    usuari: str
    puntuacio: int
    boles_menjades: int
    durada_segons: int
    data: str

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Partida":
        return cls(**d)


@dataclass
class Skin:
    """Skin del drac. El catàleg s'importa des de skins.csv i es converteix a skins.json."""
    id: int
    nom: str
    descripcio: str
    preu: int
    sprite: str

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Skin":
        return cls(**d)
