"""Conversió de format: catàleg de skins de CSV a JSON."""
import csv
from pathlib import Path

from dragonwish.files.errors import ErrorFitxer, FitxerNoExisteix, ErrorDades
from dragonwish.files.json_store import desar_json, llegir_json
from dragonwish.model.models import Skin

COLUMNES = ["id", "nom", "descripcio", "preu", "sprite"]


def llegir_skins_csv(ruta_csv) -> list:
    """Llegeix skins.csv, valida les columnes i els tipus i retorna una llista de Skin."""
    ruta_csv = Path(ruta_csv)
    try:
        with open(ruta_csv, "r", encoding="utf-8", newline="") as f:
            lector = csv.DictReader(f)
            if lector.fieldnames is None:
                raise ErrorDades(f"El fitxer {ruta_csv} està buit.")
            falten = [c for c in COLUMNES if c not in lector.fieldnames]
            if falten:
                raise ErrorDades(f"Al CSV {ruta_csv} falten les columnes: {', '.join(falten)}.")
            skins, ids = [], set()
            for num, fila in enumerate(lector, start=2):  # la línia 1 és la capçalera
                try:
                    skin = Skin(int(fila["id"]), fila["nom"].strip(), fila["descripcio"].strip(),
                                int(fila["preu"]), fila["sprite"].strip())
                except (ValueError, TypeError, AttributeError):
                    raise ErrorDades(f"Línia {num} de {ruta_csv}: 'id' i 'preu' han de ser nombres i no hi poden faltar camps.") from None
                if not skin.nom or not skin.sprite:
                    raise ErrorDades(f"Línia {num} de {ruta_csv}: el nom i el sprite no poden estar buits.")
                if skin.preu < 0:
                    raise ErrorDades(f"Línia {num} de {ruta_csv}: el preu no pot ser negatiu.")
                if skin.id in ids:
                    raise ErrorDades(f"Línia {num} de {ruta_csv}: l'id {skin.id} està repetit.")
                ids.add(skin.id)
                skins.append(skin)
    except FileNotFoundError:
        raise FitxerNoExisteix(f"El fitxer no existeix: {ruta_csv}") from None
    except PermissionError:
        raise ErrorFitxer(f"No hi ha permisos per llegir: {ruta_csv}") from None
    except UnicodeDecodeError:
        raise ErrorDades(f"El fitxer {ruta_csv} no es pot llegir com a text UTF-8.") from None
    except csv.Error as e:
        raise ErrorDades(f"El fitxer {ruta_csv} no és un CSV vàlid: {e}") from None
    except OSError as e:
        raise ErrorFitxer(f"No s'ha pogut llegir {ruta_csv}: {e.strerror}") from None
    if not skins:
        raise ErrorDades(f"El fitxer {ruta_csv} no conté cap skin.")
    return skins


def convertir_skins_csv_a_json(ruta_csv, ruta_json) -> list:
    """Converteix el catàleg de CSV a JSON i el desa. Retorna les skins convertides."""
    skins = llegir_skins_csv(ruta_csv)
    desar_json(ruta_json, [s.to_dict() for s in skins])
    return skins


def carregar_skins(ruta_json) -> list:
    """Carrega el catàleg ja convertit (skins.json) com a llista de Skin."""
    dades = llegir_json(ruta_json)
    if not isinstance(dades, list):
        raise ErrorDades(f"El fitxer {ruta_json} hauria de contenir una llista de skins.")
    try:
        return [Skin.from_dict(d) for d in dades]
    except (TypeError, AttributeError):
        raise ErrorDades(f"El fitxer {ruta_json} té skins amb camps incorrectes.") from None
