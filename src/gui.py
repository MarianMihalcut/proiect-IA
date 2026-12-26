import queue
import threading
import time

import pygame

from connect4 import ConnectFour
from mcts import build_tree

# Dimensiunile sunt gândite pentru un ecran de 1920x1080.
# Clasa Canvas le transformă în pixeli reali, pentru orice rezoluție.
WIDTH = 1920
HEIGHT = 1080
CELL = 130
RADIUS = 54
BOARD_WIDTH = ConnectFour.COLS * CELL
PANEL_WIDTH = 380
TREE_WIDTH = WIDTH - BOARD_WIDTH - PANEL_WIDTH
HEADER = 220  # zona de deasupra tablei, unde apare piesa înainte de mutare
HOVER_Y = HEADER - CELL // 2 - 5

FONT_SMALL = 21
FONT = 26
FONT_STATUS = 31

FPS = 60
TREE_LEVELS = 3  # câte mutări în adâncime se desenează
NODE_RADIUS = 30

GRAVITY = 7000  # unități / s^2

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


class Canvas:
    """Desenează pe ecran folosind coordonatele de proiectare (1920x1080)."""

    def __init__(self, surface):
        self.surface = surface
        width, height = surface.get_size()
        self.scale = min(width / WIDTH, height / HEIGHT)
        # Centrăm conținutul dacă ecranul are alte proporții
        self.offset = ((width - WIDTH * self.scale) / 2, (height - HEIGHT * self.scale) / 2)
        self.fonts = {}
        self.discs = {}

    def size(self, value) -> int:
        return max(1, round(value * self.scale))

    def to_screen(self, pos) -> tuple[int, int]:
        return tuple(round(p * self.scale + o) for p, o in zip(pos, self.offset))

    def from_screen(self, pos) -> tuple[float, float]:
        return tuple((p - o) / self.scale for p, o in zip(pos, self.offset))

    def rect(self, rect, color, border=0, radius=0) -> None:
        x, y = self.to_screen(rect[:2])
        right, bottom = self.to_screen((rect[0] + rect[2], rect[1] + rect[3]))
        pygame.draw.rect(self.surface, color, (x, y, right - x, bottom - y),
                         self.size(border) if border else 0,
                         border_radius=self.size(radius) if radius else -1)

    def ring(self, center, radius, color, width) -> None:
        pygame.draw.circle(self.surface, color, self.to_screen(center),
                           self.size(radius), self.size(width))

    def line(self, start, end, color, width) -> None:
        pygame.draw.line(self.surface, color, self.to_screen(start), self.to_screen(end),
                         self.size(width))

    def disc(self, center, radius, color) -> None:
        """Desenează un cerc cu margini netede; fiecare variantă se creează o singură dată."""
        key = (radius, color)
        if key not in self.discs:
            self.discs[key] = make_disc(color, self.size(radius))
        image = self.discs[key]
        self.surface.blit(image, image.get_rect(center=self.to_screen(center)))

    def text(self, content, size, color, bold=False, **position) -> None:
        """`position` este un singur ancoraj pygame, de exemplu center=(x, y)."""
        key = (size, bold)
        if key not in self.fonts:
            self.fonts[key] = pygame.font.SysFont(
                "dejavusans,segoeui,arial", self.size(size), bold=bold)
        image = self.fonts[key].render(content, True, color)
        ((anchor, pos),) = position.items()
        self.surface.blit(image, image.get_rect(**{anchor: self.to_screen(pos)}))


def make_disc(color, radius) -> pygame.Surface:
    """Creează un cerc cu margini netede (desenat mare, apoi micșorat)."""
    factor = 4
    size = 2 * radius * factor
    disc = pygame.Surface((size, size), pygame.SRCALPHA)
    disc.fill((*color, 0))
    pygame.draw.circle(disc, color, (size // 2, size // 2), size // 2)
    return pygame.transform.smoothscale(disc, (2 * radius, 2 * radius)).convert_alpha()


def make_board(scale) -> pygame.Surface:
    """Creează tabla cu găuri transparente, prin care se văd piesele."""
    factor = 2 * scale
    size = (BOARD_WIDTH, ConnectFour.ROWS * CELL)
    board = pygame.Surface([round(side * factor) for side in size], pygame.SRCALPHA)
    board.fill(BOARD)
    for row in range(ConnectFour.ROWS):
        for col in range(ConnectFour.COLS):
            center = (round((col + 0.5) * CELL * factor), round((row + 0.5) * CELL * factor))
            pygame.draw.circle(board, (*BOARD, 0), center, round(RADIUS * factor))
    return pygame.transform.smoothscale(
        board, [round(side * scale) for side in size]).convert_alpha()


class TreeView:
    """
    Partea utilă a arborelui MCTS: toate mutările din rădăcină, apoi, la fiecare
    nivel, continuările celei mai vizitate mutări. Reține doar cifrele afișate,
    nu și nodurile, care ocupă multă memorie.
    """

    def __init__(self, root, human):
        self.simulations = root.visits
        self.levels = []
        parent = root
        while parent.children and len(self.levels) < TREE_LEVELS:
            best = parent.most_visited_child()
            self.levels.append([
                {
                    "move": child.move,
                    "visits": child.visits,
                    "win_rate": child.wins / child.visits,
                    "share": child.visits / parent.visits,
                    "human": child.player_just_moved == human,
                    "best": child is best,
                }
                for child in parent.children
            ])
            parent = best

    def draw(self, canvas) -> None:
        left = BOARD_WIDTH + PANEL_WIDTH
        middle = left + TREE_WIDTH // 2
        slot = TREE_WIDTH / ConnectFour.COLS

        canvas.text("Arborele ultimei căutări a AI-ului", FONT, TEXT, midtop=(middle, 45))
        canvas.text(f"rădăcina: {self.simulations} simulări", FONT_SMALL, MUTED,
                    midtop=(middle, 84))

        start = (middle, 120)
        for level, nodes in enumerate(self.levels):
            y = 245 + level * 260

            # Muchiile: mai groase pentru mutările vizitate mai des, cea aleasă la final
            for node in sorted(nodes, key=lambda node: node["best"]):
                x = left + (node["move"] + 0.5) * slot
                canvas.line(start, (x, y - NODE_RADIUS), ACCENT if node["best"] else BORDER,
                            2 + 8 * node["share"])

            for node in nodes:
                x = left + (node["move"] + 0.5) * slot
                canvas.disc((x, y), NODE_RADIUS, HUMAN_COLOR if node["human"] else AI_COLOR)
                if node["best"]:
                    canvas.ring((x, y), NODE_RADIUS + 6, ACCENT, 4)
                canvas.text(str(node["move"]), FONT, PANEL if node["human"] else TEXT,
                            center=(x, y))
                color = TEXT if node["best"] else MUTED
                canvas.text(f"{node['win_rate']:.0%}", FONT_SMALL, color, midtop=(x, y + 40))
                canvas.text(str(node["visits"]), FONT_SMALL, color, midtop=(x, y + 66))

            best = next(node for node in nodes if node["best"])
            start = (left + (best["move"] + 0.5) * slot, y + 98)

        canvas.text("În cerc: coloana. Sub cerc: rata de victorie și vizitele.", FONT_SMALL,
                    MUTED, midtop=(middle, HEIGHT - 90))
        canvas.text("Valorile sunt pentru cel care mută. Încercuit: cea mai vizitată.", FONT_SMALL,
                    MUTED, midtop=(middle, HEIGHT - 60))


class App:
    """
    Fereastra jocului. Bucla principală apelează handle_event(), update() și draw().
    Căutarea MCTS rulează într-un fir separat, ca fereastra să nu se blocheze.
    """

    def __init__(self, screen):
        self.screen = screen
        self.canvas = Canvas(screen)
        self.board_surface = make_board(self.canvas.scale)

        x, width = BOARD_WIDTH + 30, PANEL_WIDTH - 60
        self.input_rect = pygame.Rect(x, 330, width, 60)
        self.human_rect = pygame.Rect(x, 505, width // 2 - 8, 60)
        self.ai_rect = pygame.Rect(x + width // 2 + 8, 505, width // 2 - 8, 60)
        self.new_game_rect = pygame.Rect(x, 630, width, 70)
        self.quit_rect = pygame.Rect(x, 960, width, 60)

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
        self.tree_view = None  # arborele ultimei căutări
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
        self.falling = {"row": row, "col": col, "y": HOVER_Y, "speed": 0.0}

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
        root = build_tree(state, n_simulations)
        results.put((root, n_simulations, time.perf_counter() - start))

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
                root, n_simulations, seconds = self.ai_results.get_nowait()
            except queue.Empty:
                return
            self.ai_thinking = False
            self.ai_info = f"{n_simulations} simulări în {seconds:.2f} s"
            self.tree_view = TreeView(root, self.human)
            self.play(root.most_visited_child().move)

    # --- Evenimente ---

    def handle_event(self, event) -> None:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.handle_click(self.canvas.from_screen(event.pos))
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
        elif self.quit_rect.collidepoint(pos):
            pygame.event.post(pygame.event.Event(pygame.QUIT))
        elif self.human_can_move():
            col = int(pos[0] // CELL)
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

    def draw_button(self, rect, label, selected) -> None:
        self.canvas.rect(rect, ACCENT if selected else PANEL, radius=10)
        self.canvas.rect(rect, ACCENT if selected else BORDER, border=3, radius=10)
        self.canvas.text(label, FONT, PANEL if selected else TEXT, center=rect.center)

    def draw_piece(self, player, center) -> None:
        # Piesa e puțin mai mare decât gaura, ca să nu rămână un contur gol
        self.canvas.disc(center, RADIUS + 3, HUMAN_COLOR if player == self.human else AI_COLOR)

    def draw_board(self) -> None:
        if self.human_can_move() and pygame.mouse.get_focused():
            col = int(self.canvas.from_screen(pygame.mouse.get_pos())[0] // CELL)
            if col in self.game.get_legal_moves():
                self.draw_piece(self.human, ((col + 0.5) * CELL, HOVER_Y))

        for row in range(ConnectFour.ROWS):
            for col in range(ConnectFour.COLS):
                player = self.game.board[row][col]
                if player == ConnectFour.EMPTY:
                    continue
                center = self.cell_center(row, col)
                if self.falling and (row, col) == self.game.last_move:
                    center = (center[0], self.falling["y"])
                self.draw_piece(player, center)

        # Tabla se desenează peste piese, deci ele par să cadă prin spatele ei
        self.screen.blit(self.board_surface, self.canvas.to_screen((0, HEADER)))
        for row, col in self.winning:
            self.canvas.ring(self.cell_center(row, col), RADIUS + 5, PANEL, 9)

    def draw_panel(self) -> None:
        # Fundalul acoperă toată înălțimea, indiferent de proporțiile ecranului
        self.canvas.rect((BOARD_WIDTH, -HEIGHT, PANEL_WIDTH, 3 * HEIGHT), PANEL)
        x = self.input_rect.x
        text = self.canvas.text

        text(self.status(), FONT_STATUS, TEXT, bold=True, topleft=(x, 45))
        for y, color, label in ((130, HUMAN_COLOR, "Tu"), (178, AI_COLOR, "AI")):
            self.canvas.disc((x + 15, y), 15, color)
            text(label, FONT, TEXT, midleft=(x + 45, y))

        text("Simulări pe mutare", FONT, TEXT, bottomleft=(x, 318))
        self.canvas.rect(self.input_rect, ACCENT if self.input_active else BORDER,
                         border=3, radius=10)
        cursor = "|" if self.input_active and pygame.time.get_ticks() % 1000 < 500 else ""
        text(self.input_text + cursor, FONT, TEXT, midleft=(x + 18, self.input_rect.centery))
        text(f"între 1 și {MAX_SIMULATIONS}", FONT_SMALL, MUTED, topleft=(x, 400))

        text("Cine începe jocul nou", FONT, TEXT, bottomleft=(x, 493))
        self.draw_button(self.human_rect, "Tu", self.human_starts)
        self.draw_button(self.ai_rect, "AI", not self.human_starts)
        self.draw_button(self.new_game_rect, "Joc nou", True)

        if self.ai_info:
            text("Ultima mutare a AI-ului", FONT, TEXT, topleft=(x, 755))
            text(self.ai_info, FONT_SMALL, MUTED, topleft=(x, 793))
        self.draw_button(self.quit_rect, "Ieșire (Esc)", False)

    def draw_tree(self) -> None:
        if self.tree_view is not None:
            self.tree_view.draw(self.canvas)
        else:
            self.canvas.text("Arborele apare după prima mutare a AI-ului", FONT_SMALL, MUTED,
                             center=(BOARD_WIDTH + PANEL_WIDTH + TREE_WIDTH // 2, HEIGHT // 2))

    def draw(self) -> None:
        self.screen.fill(BACKGROUND)
        self.draw_board()
        self.draw_panel()
        self.draw_tree()


def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    pygame.display.set_caption("Connect Four: om vs AI")
    app = App(screen)
    clock = pygame.time.Clock()
    running = True
    while running:
        dt = min(clock.tick(FPS) / 1000, 0.05)
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (
                event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
            ):
                running = False
            else:
                app.handle_event(event)
        app.update(dt)
        app.draw()
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()
