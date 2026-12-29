"""Quan acaba una partida: es desa, se sumen les monedes i es comprova el rècord. També el rànquing."""
from dataclasses import dataclass

from dragonwish.files.errors import ErrorFitxer
from dragonwish.files.repositori import RepositoriFitxers
from dragonwish.game.estat import EstatJoc
from dragonwish.model.models import Config, Usuari, Partida


@dataclass
class ResultatPartida:
    partida: Partida
    monedes_guanyades: int
    nou_record: bool


@dataclass
class FilaRanking:
    usuari: str
    millor_puntuacio: int
    partides: int


def acabar_partida(repo: RepositoriFitxers, config: Config, usuari: Usuari,
                   estat: EstatJoc, durada_segons: int) -> ResultatPartida:
    """Desa la partida a partides.json i suma les monedes (1 cada `punts_per_moneda` punts) a usuari.json."""
    record_anterior = max((p.puntuacio for p in repo.carregar_partides() if p.usuari == usuari.nom), default=0)
    monedes = estat.puntuacio // config.punts_per_moneda
    nou_record = estat.puntuacio > 0 and estat.puntuacio > record_anterior

    partida = repo.afegir_partida(usuari.nom, estat.puntuacio, estat.boles_menjades, int(durada_segons))
    usuari.monedes += monedes
    try:
        repo.desar_usuari(usuari)
    except ErrorFitxer as e:
        usuari.monedes -= monedes  # l'usuari en memòria torna a coincidir amb el fitxer
        raise ErrorFitxer(f"La partida s'ha desat però no s'han pogut desar les monedes: {e}") from None
    return ResultatPartida(partida, monedes, nou_record)


def ranking(repo: RepositoriFitxers, top: int = 10) -> list:
    """Millor puntuació de cada jugador, de més a menys."""
    millors = {}
    for p in repo.carregar_partides():
        fila = millors.setdefault(p.usuari, FilaRanking(p.usuari, 0, 0))
        fila.millor_puntuacio = max(fila.millor_puntuacio, p.puntuacio)
        fila.partides += 1
    ordenat = sorted(millors.values(), key=lambda f: (-f.millor_puntuacio, f.usuari))
    return ordenat[:top]
