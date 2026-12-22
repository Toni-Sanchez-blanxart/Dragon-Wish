"""Dibuix del tauler en text (per provar el joc sense interfície gràfica)."""
from dragonwish.game.estat import EstatJoc


def dibuixar_text(estat: EstatJoc) -> str:
    """@ = cap, o = cos, O = bola de drac, . = casella buida."""
    files = [["." for _ in range(estat.columnes)] for _ in range(estat.files)]
    if estat.bola:
        files[estat.bola.y][estat.bola.x] = "O"
    for i, p in enumerate(estat.serp):
        files[p.y][p.x] = "@" if i == 0 else "o"
    return "\n".join("".join(f) for f in files)
