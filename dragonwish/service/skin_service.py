"""Botiga de skins: comprar amb monedes i equipar. L'inventari es desa a usuari.json."""
from dragonwish.files.errors import ErrorFitxer
from dragonwish.files.repositori import RepositoriFitxers
from dragonwish.model.models import Skin, Usuari
from dragonwish.service.errors import ErrorRegla


def _buscar(skins, skin_id) -> Skin:
    for s in skins:
        if s.id == skin_id:
            return s
    raise ErrorRegla(f"No existeix cap skin amb id {skin_id}.")


def comprar_skin(repo: RepositoriFitxers, usuari: Usuari, skins: list, skin_id: int) -> Skin:
    """Descompta el preu, afegeix la skin a l'inventari i ho desa. Si no es pot desar, no canvia res."""
    skin = _buscar(skins, skin_id)
    if skin_id in usuari.skins_comprades:
        raise ErrorRegla(f"Ja tens la skin {skin.nom}.")
    if usuari.monedes < skin.preu:
        raise ErrorRegla(f"No tens prou monedes per a {skin.nom}: costa {skin.preu} i en tens {usuari.monedes}.")

    monedes_abans, comprades_abans = usuari.monedes, list(usuari.skins_comprades)
    usuari.monedes -= skin.preu
    usuari.skins_comprades.append(skin_id)
    try:
        repo.desar_usuari(usuari)
    except ErrorFitxer:
        usuari.monedes, usuari.skins_comprades = monedes_abans, comprades_abans
        raise
    return skin


def equipar_skin(repo: RepositoriFitxers, usuari: Usuari, skin_id: int):
    """Canvia la skin activa. Només es poden equipar les skins que l'usuari ja té."""
    if skin_id not in usuari.skins_comprades:
        raise ErrorRegla("Encara no tens aquesta skin.")
    anterior = usuari.skin_activa_id
    usuari.skin_activa_id = skin_id
    try:
        repo.desar_usuari(usuari)
    except ErrorFitxer:
        usuari.skin_activa_id = anterior
        raise
