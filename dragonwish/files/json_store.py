"""Lectura i escriptura de fitxers JSON amb gestió d'errors."""
import json
import os
from pathlib import Path

from dragonwish.files.errors import ErrorFitxer, FitxerNoExisteix, ErrorDades


def llegir_json(ruta):
    """Llegeix un fitxer JSON i retorna el seu contingut (dict o llista)."""
    ruta = Path(ruta)
    try:
        with open(ruta, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        raise FitxerNoExisteix(f"El fitxer no existeix: {ruta}") from None
    except PermissionError:
        raise ErrorFitxer(f"No hi ha permisos per llegir: {ruta}") from None
    except json.JSONDecodeError as e:
        raise ErrorDades(f"El fitxer {ruta} no és un JSON vàlid (línia {e.lineno}, columna {e.colno}).") from None
    except UnicodeDecodeError:
        raise ErrorDades(f"El fitxer {ruta} no es pot llegir com a text UTF-8.") from None
    except OSError as e:
        raise ErrorFitxer(f"No s'ha pogut llegir {ruta}: {e.strerror}") from None


def desar_json(ruta, dades):
    """Desa dades en JSON. Escriu primer a un fitxer temporal i després el substitueix,
    així si falla a mitges el fitxer original no queda trencat."""
    ruta = Path(ruta)
    temporal = ruta.with_name(ruta.name + ".tmp")
    try:
        ruta.parent.mkdir(parents=True, exist_ok=True)
        with open(temporal, "w", encoding="utf-8") as f:
            json.dump(dades, f, indent=4, ensure_ascii=False)
        os.replace(temporal, ruta)
    except PermissionError:
        raise ErrorFitxer(f"No hi ha permisos per escriure a: {ruta}") from None
    except (TypeError, ValueError) as e:
        raise ErrorDades(f"Les dades no es poden convertir a JSON: {e}") from None
    except OSError as e:
        raise ErrorFitxer(f"No s'ha pogut desar {ruta}: {e.strerror}") from None
    finally:
        if temporal.exists():
            try:
                temporal.unlink()
            except OSError:
                pass
