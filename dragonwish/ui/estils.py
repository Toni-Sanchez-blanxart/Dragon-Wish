"""Colors i mides de la interfície. Cada skin té el seu color de cap i de cos (camp `sprite` del CSV)."""

CEL = 28            # mida d'una casella en píxels
CAPCALERA = 56      # alçada de la barra de dalt
AMPLADA_MIN = 520
ALCADA_MIN = 480

FONS = (18, 20, 30)
TAULER_A = (26, 29, 42)
TAULER_B = (30, 33, 48)
TEXT = (235, 235, 245)
TEXT_SUAU = (150, 155, 175)
DESTACAT = (255, 200, 60)
ERROR = (255, 110, 110)
CORRECTE = (120, 220, 140)
BOLA = (255, 150, 30)
BOLA_ESTEL = (200, 40, 30)

# sprite -> (color del cap, color del cos)
COLORS_SKIN = {
    "shenlong": ((90, 210, 100), (45, 150, 65)),
    "porunga": ((75, 170, 140), (35, 110, 100)),
    "super": ((255, 220, 70), (220, 170, 30)),
    "toronbo": ((235, 80, 70), (170, 40, 45)),
    "demon": ((175, 95, 225), (110, 55, 160)),
    "ultimate": ((245, 252, 255), (90, 200, 225)),
}
COLORS_PER_DEFECTE = COLORS_SKIN["shenlong"]


def colors_de(sprite: str):
    return COLORS_SKIN.get(sprite, COLORS_PER_DEFECTE)
