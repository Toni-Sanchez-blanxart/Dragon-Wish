"""Interfície de Dragon Wish amb pygame.

Només dibuixa i llegeix tecles: tot el que passa de veritat (moure el drac, desar la partida, comprar
skins, rànquing) ho fan les capes `game` i `service`. Per això es pot provar sense obrir cap finestra:
els tests criden `tecla()`, `actualitzar()` i `dibuixar()` directament.
"""
import pygame

from dragonwish.files.errors import ErrorFitxer
from dragonwish.game.direccio import Direccio
from dragonwish.game.estat import EstatJoc, interval_ms
from dragonwish.model.models import Usuari
from dragonwish.service.errors import ErrorRegla
from dragonwish.service.partida_service import acabar_partida, ranking
from dragonwish.service.skin_service import comprar_skin, equipar_skin
from dragonwish.ui import estils as E

NOM, MENU, JOC, FINAL, BOTIGA, RANKING = "nom", "menu", "joc", "final", "botiga", "ranking"
OPCIONS_MENU = ["Jugar", "Botiga", "Rànquing", "Sortir"]
MAX_NOM = 16

TECLES_DIRECCIO = {
    pygame.K_UP: Direccio.AMUNT, pygame.K_w: Direccio.AMUNT,
    pygame.K_DOWN: Direccio.AVALL, pygame.K_s: Direccio.AVALL,
    pygame.K_LEFT: Direccio.ESQUERRA, pygame.K_a: Direccio.ESQUERRA,
    pygame.K_RIGHT: Direccio.DRETA, pygame.K_d: Direccio.DRETA,
}
CAUSES = {"paret": "Has xocat contra la paret", "cos": "T'has mossegat la cua", "victoria": "Has omplert el mapa!"}


class App:
    def __init__(self, repo, config, skins, usuari=None):
        pygame.font.init()
        self.repo, self.config, self.skins, self.usuari = repo, config, skins, usuari
        self.pantalla = MENU if usuari else NOM
        self.sortir = False
        self.seleccio = 0
        self.missatge, self.missatge_es_error = "", False
        self.text_nom = ""
        self.joc = None
        self.pausa = False
        self.resultat = None
        self.files_ranking = []
        self._acumulat = 0
        self._temps_joc = 0
        self._font_gran = pygame.font.Font(None, 64)
        self._font = pygame.font.Font(None, 34)
        self._font_petita = pygame.font.Font(None, 24)

    # ---------- mides ----------
    @property
    def mida(self):
        return (max(self.config.columnes * E.CEL, E.AMPLADA_MIN),
                E.CAPCALERA + max(self.config.files * E.CEL, E.ALCADA_MIN))

    # ---------- entrada ----------
    def tecla(self, tecla, caracter=""):
        {NOM: self._tecla_nom, MENU: self._tecla_menu, JOC: self._tecla_joc,
         FINAL: self._tecla_final, BOTIGA: self._tecla_botiga, RANKING: self._tecla_ranking}[self.pantalla](tecla, caracter)

    def _anar(self, pantalla):
        self.pantalla = pantalla
        self.seleccio = 0
        self.missatge = ""

    def _avis(self, text, error=False):
        self.missatge, self.missatge_es_error = text, error

    def _tecla_nom(self, tecla, caracter):
        if tecla == pygame.K_RETURN:
            nom = self.text_nom.strip()
            if not nom:
                return self._avis("Escriu un nom per començar.", True)
            usuari = Usuari(nom=nom)
            try:
                self.repo.desar_usuari(usuari)
            except ErrorFitxer as e:
                return self._avis(str(e), True)
            self.usuari = usuari
            self._anar(MENU)
        elif tecla == pygame.K_BACKSPACE:
            self.text_nom = self.text_nom[:-1]
        elif caracter and caracter.isprintable() and (caracter.isalnum() or caracter in "_- ") \
                and len(self.text_nom) < MAX_NOM:
            self.text_nom += caracter

    def _moure_seleccio(self, tecla, total):
        if tecla in (pygame.K_UP, pygame.K_w):
            self.seleccio = (self.seleccio - 1) % total
        elif tecla in (pygame.K_DOWN, pygame.K_s):
            self.seleccio = (self.seleccio + 1) % total

    def _tecla_menu(self, tecla, caracter):
        self._moure_seleccio(tecla, len(OPCIONS_MENU))
        if tecla in (pygame.K_RETURN, pygame.K_SPACE):
            opcio = OPCIONS_MENU[self.seleccio]
            if opcio == "Jugar":
                self._comencar_partida()
            elif opcio == "Botiga":
                self._anar(BOTIGA)
            elif opcio == "Rànquing":
                self._obrir_ranking()
            else:
                self.sortir = True

    def _tecla_joc(self, tecla, caracter):
        if tecla == pygame.K_ESCAPE:
            self._anar(MENU)  # abandonar: la partida no es desa
        elif tecla == pygame.K_p:
            self.pausa = not self.pausa
        elif tecla in TECLES_DIRECCIO and not self.pausa:
            self.joc.canviar_direccio(TECLES_DIRECCIO[tecla])

    def _tecla_final(self, tecla, caracter):
        if tecla == pygame.K_RETURN:
            self._comencar_partida()
        elif tecla == pygame.K_ESCAPE:
            self._anar(MENU)

    def _tecla_botiga(self, tecla, caracter):
        if tecla == pygame.K_ESCAPE:
            return self._anar(MENU)
        self._moure_seleccio(tecla, len(self.skins))
        if tecla == pygame.K_RETURN:
            skin = self.skins[self.seleccio]
            try:
                if skin.id in self.usuari.skins_comprades:
                    equipar_skin(self.repo, self.usuari, skin.id)
                    self._avis(f"Skin equipada: {skin.nom}")
                else:
                    comprar_skin(self.repo, self.usuari, self.skins, skin.id)
                    self._avis(f"Has comprat {skin.nom}!")
            except (ErrorRegla, ErrorFitxer) as e:
                self._avis(str(e), True)

    def _tecla_ranking(self, tecla, caracter):
        if tecla in (pygame.K_ESCAPE, pygame.K_RETURN):
            self._anar(MENU)

    # ---------- partida ----------
    def _comencar_partida(self):
        c = self.config
        self.joc = EstatJoc(c.columnes, c.files, c.punts_per_bola)
        self.pausa, self.resultat = False, None
        self._acumulat = self._temps_joc = 0
        self._anar(JOC)

    def actualitzar(self, ms):
        """Fa avançar el joc segons el temps passat (en mil·lisegons)."""
        if self.pantalla != JOC or self.pausa:
            return
        self._acumulat += ms
        self._temps_joc += ms
        while not self.joc.acabada and self._acumulat >= interval_ms(self.config.velocitat_inicial_ms,
                                                                    self.joc.boles_menjades):
            self._acumulat -= interval_ms(self.config.velocitat_inicial_ms, self.joc.boles_menjades)
            self.joc.avancar()
        if self.joc.acabada:
            self._acabar_partida()

    def _acabar_partida(self):
        self.missatge = ""
        try:
            self.resultat = acabar_partida(self.repo, self.config, self.usuari, self.joc, self._temps_joc // 1000)
        except ErrorFitxer as e:
            self.resultat = None
            self._avis(str(e), True)
        self.pantalla = FINAL

    def _obrir_ranking(self):
        try:
            self.files_ranking = ranking(self.repo)
            self._anar(RANKING)
        except ErrorFitxer as e:
            self._avis(str(e), True)

    # ---------- dibuix ----------
    def dibuixar(self, sup):
        sup.fill(E.FONS)
        {NOM: self._dib_nom, MENU: self._dib_menu, JOC: self._dib_joc,
         FINAL: self._dib_final, BOTIGA: self._dib_botiga, RANKING: self._dib_ranking}[self.pantalla](sup)

    def _text(self, sup, text, font, color, x, y, centrat=False, dreta=False):
        img = font.render(text, True, color)
        rect = img.get_rect()
        if centrat:
            rect.midtop = (x, y)
        elif dreta:
            rect.topright = (x, y)
        else:
            rect.topleft = (x, y)
        sup.blit(img, rect)

    def _avis_dib(self, sup, y):
        if self.missatge:
            self._text(sup, self.missatge, self._font_petita, E.ERROR if self.missatge_es_error else E.CORRECTE,
                       sup.get_width() // 2, y, centrat=True)

    def _titol(self, sup, text):
        self._text(sup, text, self._font_gran, E.DESTACAT, sup.get_width() // 2, 30, centrat=True)

    def _dib_nom(self, sup):
        cx = sup.get_width() // 2
        self._titol(sup, "Dragon Wish")
        self._text(sup, "Com et dius?", self._font, E.TEXT, cx, 150, centrat=True)
        self._text(sup, self.text_nom + "_", self._font_gran, E.DESTACAT, cx, 200, centrat=True)
        self._text(sup, "Escriu el teu nom i prem Enter", self._font_petita, E.TEXT_SUAU, cx, 280, centrat=True)
        self._avis_dib(sup, 320)

    def _dib_menu(self, sup):
        cx = sup.get_width() // 2
        self._titol(sup, "Dragon Wish")
        skin = next((s for s in self.skins if s.id == self.usuari.skin_activa_id), None)
        self._text(sup, f"{self.usuari.nom}  -  {self.usuari.monedes} monedes  -  {skin.nom if skin else '?'}",
                   self._font_petita, E.TEXT_SUAU, cx, 100, centrat=True)
        for i, opcio in enumerate(OPCIONS_MENU):
            actiu = i == self.seleccio
            self._text(sup, ("> " if actiu else "") + opcio, self._font, E.DESTACAT if actiu else E.TEXT,
                       cx, 170 + i * 50, centrat=True)
        self._text(sup, "Fletxes per moure's, Enter per triar", self._font_petita, E.TEXT_SUAU, cx,
                   sup.get_height() - 40, centrat=True)
        self._avis_dib(sup, sup.get_height() - 70)

    def _origen(self, sup):
        c = self.config
        return ((sup.get_width() - c.columnes * E.CEL) // 2,
                E.CAPCALERA + (sup.get_height() - E.CAPCALERA - c.files * E.CEL) // 2)

    def _dib_joc(self, sup):
        j, c = self.joc, self.config
        sprite = next((s.sprite for s in self.skins if s.id == self.usuari.skin_activa_id), "")
        color_cap, color_cos = E.colors_de(sprite)
        ox, oy = self._origen(sup)
        for x in range(c.columnes):
            for y in range(c.files):
                color = E.TAULER_A if (x + y) % 2 == 0 else E.TAULER_B
                pygame.draw.rect(sup, color, (ox + x * E.CEL, oy + y * E.CEL, E.CEL, E.CEL))
        # bola del drac
        b = j.bola
        if b is not None:
            centre = (ox + b.x * E.CEL + E.CEL // 2, oy + b.y * E.CEL + E.CEL // 2)
            pygame.draw.circle(sup, E.BOLA, centre, E.CEL // 2 - 3)
            pygame.draw.circle(sup, E.BOLA_ESTEL, centre, 4)
        # drac
        for i, p in enumerate(reversed(j.serp)):
            es_cap = i == len(j.serp) - 1
            rect = pygame.Rect(ox + p.x * E.CEL + 1, oy + p.y * E.CEL + 1, E.CEL - 2, E.CEL - 2)
            pygame.draw.rect(sup, color_cap if es_cap else color_cos, rect, border_radius=8 if es_cap else 6)
            if es_cap:
                self._dib_ulls(sup, rect, j.direccio)
        self._text(sup, f"Punts: {j.puntuacio}", self._font, E.TEXT, 16, 14)
        self._text(sup, f"Boles: {j.boles_menjades}", self._font, E.TEXT, 190, 14)
        self._text(sup, f"{self.usuari.nom} - {self.usuari.monedes} monedes", self._font_petita, E.TEXT_SUAU,
                   sup.get_width() - 16 - 220, 20)
        if self.pausa:
            self._text(sup, "PAUSA (P per continuar)", self._font, E.DESTACAT, sup.get_width() // 2,
                       sup.get_height() // 2 - 15, centrat=True)

    def _dib_ulls(self, sup, rect, direccio):
        dx, dy = direccio.dx, direccio.dy
        cx, cy = rect.center
        # dos ulls a banda i banda de la direcció del moviment
        for lateral in (-1, 1):
            ex = cx + dx * 5 + (-dy) * lateral * 5
            ey = cy + dy * 5 + dx * lateral * 5
            pygame.draw.circle(sup, (255, 255, 255), (ex, ey), 3)
            pygame.draw.circle(sup, (20, 20, 20), (ex + dx, ey + dy), 1)

    def _dib_final(self, sup):
        cx = sup.get_width() // 2
        self._titol(sup, "Fi de la partida")
        self._text(sup, CAUSES.get(self.joc.causa, ""), self._font, E.TEXT_SUAU, cx, 110, centrat=True)
        self._text(sup, f"{self.joc.puntuacio} punts", self._font_gran, E.DESTACAT, cx, 170, centrat=True)
        self._text(sup, f"{self.joc.boles_menjades} boles", self._font, E.TEXT, cx, 235, centrat=True)
        if self.resultat:
            self._text(sup, f"+{self.resultat.monedes_guanyades} monedes (ara en tens {self.usuari.monedes})",
                       self._font, E.CORRECTE, cx, 280, centrat=True)
            if self.resultat.nou_record:
                self._text(sup, "Nou rècord!", self._font_gran, E.DESTACAT, cx, 330, centrat=True)
        self._avis_dib(sup, 410)
        self._text(sup, "Enter: jugar un altre cop    Esc: menú", self._font_petita, E.TEXT_SUAU, cx,
                   sup.get_height() - 40, centrat=True)

    def _dib_botiga(self, sup):
        cx = sup.get_width() // 2
        self._titol(sup, "Botiga")
        self._text(sup, f"Monedes: {self.usuari.monedes}", self._font, E.DESTACAT, cx, 95, centrat=True)
        for i, s in enumerate(self.skins):
            y = 140 + i * 42
            actiu = i == self.seleccio
            if s.id == self.usuari.skin_activa_id:
                estat, color_estat = "EQUIPADA", E.CORRECTE
            elif s.id in self.usuari.skins_comprades:
                estat, color_estat = "teva", E.TEXT_SUAU
            else:
                estat, color_estat = f"{s.preu} monedes", E.DESTACAT if self.usuari.monedes >= s.preu else E.ERROR
            color_cap, color_cos = E.colors_de(s.sprite)
            pygame.draw.rect(sup, color_cos, (40, y + 4, 22, 22), border_radius=5)
            pygame.draw.rect(sup, color_cap, (50, y + 4, 22, 22), border_radius=5)
            self._text(sup, ("> " if actiu else "") + s.nom, self._font, E.DESTACAT if actiu else E.TEXT, 90, y)
            self._text(sup, estat, self._font_petita, color_estat, sup.get_width() - 24, y + 6, dreta=True)
        if self.skins:
            self._text(sup, self.skins[self.seleccio].descripcio, self._font_petita, E.TEXT_SUAU, cx,
                       sup.get_height() - 100, centrat=True)
        self._avis_dib(sup, sup.get_height() - 70)
        self._text(sup, "Enter: comprar / equipar    Esc: menú", self._font_petita, E.TEXT_SUAU, cx,
                   sup.get_height() - 40, centrat=True)

    def _dib_ranking(self, sup):
        cx = sup.get_width() // 2
        self._titol(sup, "Rànquing")
        if not self.files_ranking:
            self._text(sup, "Encara no hi ha cap partida.", self._font, E.TEXT_SUAU, cx, 160, centrat=True)
        for i, f in enumerate(self.files_ranking, start=1):
            y = 110 + (i - 1) * 36
            color = E.DESTACAT if f.usuari == self.usuari.nom else E.TEXT
            self._text(sup, f"{i}.", self._font, color, 80, y)
            self._text(sup, f.usuari, self._font, color, 130, y)
            self._text(sup, f"{f.millor_puntuacio} punts", self._font, color, 320, y)
            self._text(sup, f"{f.partides} part.", self._font_petita, E.TEXT_SUAU, 450, y + 6)
        self._text(sup, "Esc: menú", self._font_petita, E.TEXT_SUAU, cx, sup.get_height() - 40, centrat=True)


def executar(repo, config, skins, usuari=None):
    """Obre la finestra i fa funcionar el joc fins que el jugador surt."""
    pygame.init()
    app = App(repo, config, skins, usuari)
    pantalla = pygame.display.set_mode(app.mida)
    pygame.display.set_caption("Dragon Wish")
    rellotge = pygame.time.Clock()
    while not app.sortir:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                app.sortir = True
            elif e.type == pygame.KEYDOWN:
                app.tecla(e.key, e.unicode)
        app.actualitzar(rellotge.tick(60))
        app.dibuixar(pantalla)
        pygame.display.flip()
    pygame.quit()
