import queue
import threading
import time

import pygame

from connect4 import ConnectFour
from mcts import search

# Dimensiuni (pixeli)
CELL = 90
RADIUS = 37
HEADER = CELL  # zona de deasupra tablei, unde apare piesa înainte de mutare
PANEL_WIDTH = 290
BOARD_WIDTH = ConnectFour.COLS * CELL
WIDTH = BOARD_WIDTH + PANEL_WIDTH
HEIGHT = HEADER + ConnectFour.ROWS * CELL

FPS = 60
GRAVITY = 5000  # pixeli / s^2

DEFAULT_SIMULATIONS = 1000
MAX_SIMULATIONS = 100_000  # fiecare simulare poate adăuga un nod în memorie

BACKGROUND = (241, 243, 247)
PANEL = (255, 255, 255)
BOARD = (38, 84, 168)
TEXT = (28, 33, 43)
MUTED = (98, 106, 121)
BORDER = (196, 202, 213)
ACCENT = (38, 84, 168)
HUMAN_COLOR = (214, 48, 57)
AI_COLOR = (250, 196, 40)


def winning_cells(game) -> list[tuple[int, int]]:
    """Returnează celulele liniei câștigătoare sau o listă goală."""
    if game.winner() is None:
        return []
    row, col = game.last_move
    player = game.board[row][col]
    cells = set()
    for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
        line = [(row, col)]
        for sign in (1, -1):
            r, c = row + sign * dr, col + sign * dc
            while 0 <= r < game.ROWS and 0 <= c < game.COLS and game.board[r][c] == player:
                line.append((r, c))
                r += sign * dr
                c += sign * dc
        if len(line) >= 4:
            cells.update(line)
    return sorted(cells)


def make_disc(color, radius) -> pygame.Surface:
    """Desenează un cerc cu margini netede (desenat mare, apoi micșorat)."""
    scale = 4
    size = 2 * radius * scale
    disc = pygame.Surface((size, size), pygame.SRCALPHA)
    disc.fill((*color, 0))
    pygame.draw.circle(disc, color, (size // 2, size // 2), size // 2)
    return pygame.transform.smoothscale(disc, (2 * radius, 2 * radius))


def make_board() -> pygame.Surface:
    """Desenează tabla cu găuri transparente, prin care se văd piesele."""
    scale = 3
    size = (BOARD_WIDTH, ConnectFour.ROWS * CELL)
    board = pygame.Surface((size[0] * scale, size[1] * scale), pygame.SRCALPHA)
    board.fill(BOARD)
    for row in range(ConnectFour.ROWS):
        for col in range(ConnectFour.COLS):
            center = ((col * CELL + CELL // 2) * scale, (row * CELL + CELL // 2) * scale)
            pygame.draw.circle(board, (*BOARD, 0), center, RADIUS * scale)
    return pygame.transform.smoothscale(board, size)


class App:
    """
    Fereastra jocului. Bucla principală apelează handle_event(), update() și draw().
    Căutarea MCTS rulează într-un fir separat, ca fereastra să nu se blocheze.
    """

    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Connect Four: om vs AI")

        fonts = "dejavusans,segoeui,arial"
        self.font = pygame.font.SysFont(fonts, 17)
        self.font_small = pygame.font.SysFont(fonts, 14)
        self.font_status = pygame.font.SysFont(fonts, 22, bold=True)

        # Discul piesei e puțin mai mare decât gaura, ca să nu rămână un contur gol
        self.discs = {
            "human": make_disc(HUMAN_COLOR, RADIUS + 2),
            "ai": make_disc(AI_COLOR, RADIUS + 2),
        }
        self.board_surface = make_board()

        x, width = BOARD_WIDTH + 25, PANEL_WIDTH - 50
        self.input_rect = pygame.Rect(x, 215, width, 42)
        self.human_rect = pygame.Rect(x, 335, width // 2 - 5, 42)
        self.ai_rect = pygame.Rect(x + width // 2 + 5, 335, width // 2 - 5, 42)
        self.new_game_rect = pygame.Rect(x, 425, width, 48)

        self.simulations = DEFAULT_SIMULATIONS
        self.input_text = str(DEFAULT_SIMULATIONS)
        self.input_active = False
        self.human_starts = True
        self.new_game()

    # --- Desfășurarea jocului ---

    def new_game(self) -> None:
        """Pornește o partidă nouă cu setările curente."""
        self.game = ConnectFour()
        self.human = ConnectFour.PLAYER_1 if self.human_starts else ConnectFour.PLAYER_2
        self.falling = None  # piesa în cădere: {"row", "col", "y", "speed"}
        self.winning = []
        self.ai_info = ""
        # O coadă nouă la fiecare partidă: rezultatul unei căutări pornite
        # înainte de restart ajunge în coada veche și este ignorat.
        self.ai_results = queue.Queue()
        self.ai_thinking = False
        self.start_ai_if_needed()

    def human_can_move(self) -> bool:
        return (
            self.falling is None
            and not self.game.is_terminal()
            and self.game.current_player() == self.human
        )

    def play(self, col: int) -> None:
        """Joacă mutarea și pornește animația piesei."""
        self.game.play(col)
        row, col = self.game.last_move
        self.falling = {"row": row, "col": col, "y": CELL / 2, "speed": 0.0}

    def start_ai_if_needed(self) -> None:
        if self.game.is_terminal() or self.game.current_player() == self.human:
            return
        self.ai_thinking = True
        threading.Thread(
            target=self.run_ai,
            args=(self.game.clone(), self.simulations, self.ai_results),
            daemon=True,  # închiderea ferestrei nu așteaptă căutarea
        ).start()

    @staticmethod
    def run_ai(state, n_simulations, results) -> None:
        """Rulează în firul AI-ului; comunică cu fereastra doar prin coadă."""
        start = time.perf_counter()
        move = search(state, n_simulations)
        results.put((move, n_simulations, time.perf_counter() - start))

    def update(self, dt: float) -> None:
        """Avansează animația și preia mutarea AI-ului când este gata."""
        if self.falling is not None:
            piece = self.falling
            piece["speed"] += GRAVITY * dt
            piece["y"] += piece["speed"] * dt
            if piece["y"] >= self.cell_center(piece["row"], piece["col"])[1]:
                self.falling = None
                self.winning = winning_cells(self.game)
                self.start_ai_if_needed()
        elif self.ai_thinking:
            try:
                move, n_simulations, seconds = self.ai_results.get_nowait()
            except queue.Empty:
                return
            self.ai_thinking = False
            self.ai_info = f"{n_simulations} simulări în {seconds:.2f} s"
            self.play(move)

    # --- Evenimente ---

    def handle_event(self, event) -> None:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.handle_click(event.pos)
        elif event.type == pygame.KEYDOWN and self.input_active:
            self.handle_key(event)

    def handle_click(self, pos) -> None:
        if self.input_rect.collidepoint(pos):
            self.input_active = True
            return
        self.finish_input()

        if self.human_rect.collidepoint(pos):
            self.human_starts = True
        elif self.ai_rect.collidepoint(pos):
            self.human_starts = False
        elif self.new_game_rect.collidepoint(pos):
            self.new_game()
        elif pos[0] < BOARD_WIDTH and self.human_can_move():
            col = pos[0] // CELL
            if col in self.game.get_legal_moves():
                self.play(col)

    def handle_key(self, event) -> None:
        if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self.finish_input()
        elif event.key == pygame.K_BACKSPACE:
            self.input_text = self.input_text[:-1]
        elif event.unicode in tuple("0123456789") and len(self.input_text) < 6:
            self.input_text += event.unicode

    def finish_input(self) -> None:
        """Validează numărul de simulări; un câmp gol păstrează valoarea veche."""
        self.input_active = False
        if self.input_text:
            self.simulations = min(max(int(self.input_text), 1), MAX_SIMULATIONS)
        self.input_text = str(self.simulations)

    # --- Desenare ---

    @staticmethod
    def cell_center(row: int, col: int) -> tuple[int, int]:
        return col * CELL + CELL // 2, HEADER + row * CELL + CELL // 2

    def status(self) -> str:
        if self.falling is None and self.game.is_terminal():
            if self.game.winner() is None:
                return "Remiză!"
            return "Ai câștigat!" if self.game.winner() == self.human else "AI-ul a câștigat!"
        if self.human_can_move():
            return "Rândul tău"
        return "AI-ul se gândește..." if self.ai_thinking else ""

    def draw_disc(self, player: int, center) -> None:
        disc = self.discs["human" if player == self.human else "ai"]
        self.screen.blit(disc, disc.get_rect(center=center))

    def draw_text(self, text, font, color, **position) -> None:
        image = font.render(text, True, color)
        self.screen.blit(image, image.get_rect(**position))

    def draw_button(self, rect, label, selected) -> None:
        pygame.draw.rect(self.screen, ACCENT if selected else PANEL, rect, border_radius=8)
        pygame.draw.rect(self.screen, ACCENT if selected else BORDER, rect, 2, border_radius=8)
        self.draw_text(label, self.font, PANEL if selected else TEXT, center=rect.center)

    def draw_board(self) -> None:
        mouse_x, mouse_y = pygame.mouse.get_pos()
        if self.human_can_move() and pygame.mouse.get_focused() and mouse_x < BOARD_WIDTH:
            col = mouse_x // CELL
            if col in self.game.get_legal_moves():
                self.draw_disc(self.human, (col * CELL + CELL // 2, HEADER // 2))

        for row in range(ConnectFour.ROWS):
            for col in range(ConnectFour.COLS):
                player = self.game.board[row][col]
                if player == ConnectFour.EMPTY:
                    continue
                center = self.cell_center(row, col)
                if self.falling and (row, col) == self.game.last_move:
                    center = (center[0], self.falling["y"])
                self.draw_disc(player, center)

        # Tabla se desenează peste piese, deci ele par să cadă prin spatele ei
        self.screen.blit(self.board_surface, (0, HEADER))
        for row, col in self.winning:
            pygame.draw.circle(self.screen, PANEL, self.cell_center(row, col), RADIUS + 3, 6)

    def draw_panel(self) -> None:
        pygame.draw.rect(self.screen, PANEL, (BOARD_WIDTH, 0, PANEL_WIDTH, HEIGHT))
        x = self.input_rect.x

        self.draw_text(self.status(), self.font_status, TEXT, topleft=(x, 30))
        for y, color, label in ((90, HUMAN_COLOR, "Tu"), (120, AI_COLOR, "AI")):
            pygame.draw.circle(self.screen, color, (x + 9, y), 9)
            self.draw_text(label, self.font, TEXT, midleft=(x + 28, y))

        self.draw_text("Simulări pe mutare", self.font, TEXT, bottomleft=(x, 207))
        border = ACCENT if self.input_active else BORDER
        pygame.draw.rect(self.screen, border, self.input_rect, 2, border_radius=8)
        cursor = "|" if self.input_active and pygame.time.get_ticks() % 1000 < 500 else ""
        self.draw_text(self.input_text + cursor, self.font, TEXT,
                       midleft=(x + 12, self.input_rect.centery))
        self.draw_text(f"între 1 și {MAX_SIMULATIONS}", self.font_small, MUTED, topleft=(x, 263))

        self.draw_text("Cine începe jocul nou", self.font, TEXT, bottomleft=(x, 327))
        self.draw_button(self.human_rect, "Tu", self.human_starts)
        self.draw_button(self.ai_rect, "AI", not self.human_starts)
        self.draw_button(self.new_game_rect, "Joc nou", True)

        if self.ai_info:
            self.draw_text("Ultima mutare a AI-ului", self.font, TEXT, topleft=(x, 510))
            self.draw_text(self.ai_info, self.font_small, MUTED, topleft=(x, 536))

    def draw(self) -> None:
        self.screen.fill(BACKGROUND)
        self.draw_board()
        self.draw_panel()


def main() -> None:
    pygame.init()
    app = App()
    clock = pygame.time.Clock()
    running = True
    while running:
        dt = min(clock.tick(FPS) / 1000, 0.05)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            else:
                app.handle_event(event)
        app.update(dt)
        app.draw()
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()
