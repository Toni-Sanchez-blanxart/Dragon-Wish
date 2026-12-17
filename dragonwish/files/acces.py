"""Accés seqüencial i aleatori a un fitxer binari amb registres de mida fixa.

Cada partida ocupa exactament MIDA bytes, així el registre número n comença a la posició n * MIDA
i es pot arribar directament amb seek(), sense llegir els anteriors (accés aleatori).
Llegir els registres un darrere l'altre, des de l'inici, és l'accés seqüencial.
"""
import os
import struct
from pathlib import Path

from dragonwish.files.errors import ErrorFitxer, FitxerNoExisteix, ErrorDades
from dragonwish.model.models import Partida

# id (4 bytes) | puntuacio (4) | boles (2) | durada (2) | usuari (16 bytes, UTF-8)
FORMAT = "<IIHH16s"
MIDA = struct.calcsize(FORMAT)  # 28 bytes per registre
MAX_USUARI = 16


def _empaquetar(p: Partida) -> bytes:
    usuari = p.usuari.encode("utf-8")
    if len(usuari) > MAX_USUARI:
        raise ErrorDades(f"El nom d'usuari '{p.usuari}' és massa llarg (màxim {MAX_USUARI} bytes).")
    try:
        return struct.pack(FORMAT, p.id, p.puntuacio, p.boles_menjades, p.durada_segons, usuari)
    except struct.error:
        raise ErrorDades(f"La partida {p.id} té valors fora de rang i no es pot desar.") from None


def _desempaquetar(bytes_registre: bytes) -> Partida:
    id_, punts, boles, durada, usuari = struct.unpack(FORMAT, bytes_registre)
    return Partida(id_, usuari.rstrip(b"\x00").decode("utf-8", errors="replace"), punts, boles, durada, "")


def _comprovar(ruta: Path):
    if not ruta.is_file():
        raise FitxerNoExisteix(f"El fitxer no existeix: {ruta}")
    if ruta.stat().st_size % MIDA != 0:
        raise ErrorDades(f"El fitxer {ruta} està malmès: la mida no és múltiple de {MIDA} bytes.")


def escriure_registres(ruta, partides) -> int:
    """Escriu les partides una darrere l'altra (escriptura seqüencial). Retorna quantes n'ha escrit."""
    ruta = Path(ruta)
    try:
        ruta.parent.mkdir(parents=True, exist_ok=True)
        n = 0
        with open(ruta, "wb") as f:
            for p in partides:
                f.write(_empaquetar(p))
                n += 1
        return n
    except PermissionError:
        raise ErrorFitxer(f"No hi ha permisos per escriure a: {ruta}") from None
    except OSError as e:
        raise ErrorFitxer(f"No s'ha pogut escriure {ruta}: {e.strerror}") from None


def comptar_registres(ruta) -> int:
    ruta = Path(ruta)
    _comprovar(ruta)
    return ruta.stat().st_size // MIDA


def llegir_sequencial(ruta):
    """Generador: retorna les partides en ordre, des del primer registre fins al final."""
    ruta = Path(ruta)
    _comprovar(ruta)
    try:
        with open(ruta, "rb") as f:
            while True:
                bloc = f.read(MIDA)
                if not bloc:
                    break
                yield _desempaquetar(bloc)
    except PermissionError:
        raise ErrorFitxer(f"No hi ha permisos per llegir: {ruta}") from None
    except OSError as e:
        raise ErrorFitxer(f"No s'ha pogut llegir {ruta}: {e.strerror}") from None


def llegir_aleatori(ruta, posicio: int) -> Partida:
    """Retorna el registre número `posicio` (0 és el primer) saltant-hi directament amb seek()."""
    ruta = Path(ruta)
    _comprovar(ruta)
    total = ruta.stat().st_size // MIDA
    if not 0 <= posicio < total:
        raise ErrorDades(f"El registre {posicio} no existeix (hi ha {total} registres).")
    try:
        with open(ruta, "rb") as f:
            f.seek(posicio * MIDA)
            return _desempaquetar(f.read(MIDA))
    except PermissionError:
        raise ErrorFitxer(f"No hi ha permisos per llegir: {ruta}") from None
    except OSError as e:
        raise ErrorFitxer(f"No s'ha pogut llegir {ruta}: {e.strerror}") from None


def modificar_puntuacio(ruta, posicio: int, nova_puntuacio: int):
    """Canvia només la puntuació d'un registre, sense reescriure la resta del fitxer."""
    partida = llegir_aleatori(ruta, posicio)
    partida.puntuacio = nova_puntuacio
    try:
        with open(ruta, "r+b") as f:  # r+b: llegir i escriure sense esborrar el fitxer
            f.seek(posicio * MIDA)
            f.write(_empaquetar(partida))
    except PermissionError:
        raise ErrorFitxer(f"No hi ha permisos per escriure a: {ruta}") from None
    except OSError as e:
        raise ErrorFitxer(f"No s'ha pogut modificar {ruta}: {e.strerror}") from None
