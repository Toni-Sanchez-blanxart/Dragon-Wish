"""Demostració: accés seqüencial frente a accés aleatori. Executa: python demo_acces.py"""
import random
import tempfile
import time
from pathlib import Path

from dragonwish.files.acces import (MIDA, escriure_registres, comptar_registres,
                                    llegir_sequencial, llegir_aleatori)
from dragonwish.model.models import Partida

N = 200_000


def cronometrar(funcio):
    inici = time.perf_counter()
    resultat = funcio()
    return resultat, (time.perf_counter() - inici) * 1000  # mil·lisegons


def main():
    with tempfile.TemporaryDirectory() as tmp:
        ruta = Path(tmp) / "partides.dat"
        partides = (Partida(i, f"jugador{i % 50}", random.randint(0, 900), i % 99, 30 + i % 200, "") for i in range(N))
        escriure_registres(ruta, partides)
        print(f"Fitxer creat amb {comptar_registres(ruta):,} registres de {MIDA} bytes ({ruta.stat().st_size / 1e6:.1f} MB)\n")

        objectiu = N - 1  # l'últim registre: el cas pitjor per a l'accés seqüencial

        _, t_tot = cronometrar(lambda: sum(1 for _ in llegir_sequencial(ruta)))
        print(f"1. Seqüencial: llegir els {N:,} registres (p. ex. per fer un rànquing) .. {t_tot:8.1f} ms")

        def cerca_sequencial():
            for p in llegir_sequencial(ruta):
                if p.id == objectiu:
                    return p
        trobat, t_seq = cronometrar(cerca_sequencial)
        print(f"2. Seqüencial: buscar la partida {objectiu:,} llegint tot el fitxer ........ {t_seq:8.1f} ms")

        aleatori, t_ale = cronometrar(lambda: llegir_aleatori(ruta, objectiu))
        print(f"3. Aleatori:   anar directament a la partida {objectiu:,} amb seek() ....... {t_ale:8.3f} ms")
        assert trobat == aleatori, "els dos mètodes han de donar la mateixa partida"

        posicions = [random.randrange(N) for _ in range(1000)]
        _, t_mil = cronometrar(lambda: [llegir_aleatori(ruta, p) for p in posicions])
        print(f"4. Aleatori:   1.000 partides triades a l'atzar ............................ {t_mil:8.1f} ms")

        print(f"\nLa cerca directa és unes {t_seq / max(t_ale, 1e-6):,.0f} vegades més ràpida que la seqüencial.")
        print("\nQuan fer servir cada un:")
        print(" - Seqüencial: quan cal recórrer tot el fitxer (llistar l'historial, calcular el rànquing).")
        print(" - Aleatori:   quan cal un registre concret (partida número N) o canviar-ne un sense reescriure tot.")
        print("   Només funciona si tots els registres fan la mateixa mida.")


if __name__ == "__main__":
    main()
