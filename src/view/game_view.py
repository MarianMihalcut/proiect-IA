import pygame

from model.connect4 import ConnectFour
from model.session import MAX_LIMITS, MCTS, MINIMAX
from view.canvas import Canvas
from view.theme import (
    ACCENT, AI_COLOR, BACKGROUND, BOARD, BOARD_WIDTH, BORDER, CELL, FONT, FONT_SMALL,
    FONT_STATUS, HEADER, HEIGHT, HOVER_Y, HUMAN_COLOR, MUTED, PANEL, PANEL_WIDTH, RADIUS,
    TEXT, TREE_WIDTH,
)
from view.minimax_view import MinimaxView
from view.tree_view import TreeView

GRAVITY = 7000  # unități / s^2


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


class GameView:
    """
    Desenează partida din `session` și ține starea care contează doar pe ecran:
    animația piesei, textul din câmp și analiza AI-ului. Nu modifică jocul.
    """

    def __init__(self, screen, session):
        self.screen = screen
        self.session = session
        self.canvas = Canvas(screen)
        self.board_surface = make_board(self.canvas.scale)

        x, width = BOARD_WIDTH + 30, PANEL_WIDTH - 60
        half, right = width // 2 - 8, x + width // 2 + 8
        self.mcts_rect = pygame.Rect(x, 275, half, 60)
        self.minimax_rect = pygame.Rect(right, 275, half, 60)
        self.input_rect = pygame.Rect(x, 415, width, 60)
        self.human_rect = pygame.Rect(x, 585, half, 60)
        self.ai_rect = pygame.Rect(right, 585, half, 60)
        self.new_game_rect = pygame.Rect(x, 700, width, 70)
        self.quit_rect = pygame.Rect(x, 960, width, 60)

        self.input_text = str(session.limit)
        self.input_active = False
        self.reset()

    def reset(self) -> None:
        """Șterge de pe ecran tot ce ține de partida anterioară."""
        self.falling = None  # piesa în cădere: {"row", "col", "y", "speed"}
        self.winning_cells = []
        self.analysis = None  # arborele MCTS sau cel minimax

    def show_analysis(self, result) -> None:
        if result.algorithm == MCTS:
            self.analysis = TreeView(result.root, self.session.human)
        else:
            self.analysis = MinimaxView(result, self.session.human)

    # --- Animația ---

    def start_drop(self) -> None:
        """Pornește animația pentru ultima mutare jucată."""
        row, col = self.session.game.last_move
        self.falling = {"row": row, "col": col, "y": HOVER_Y, "speed": 0.0}

    def advance_drop(self, dt: float) -> bool:
        """Mută piesa în jos; returnează True când a ajuns la locul ei."""
        piece = self.falling
        piece["speed"] += GRAVITY * dt
        piece["y"] += piece["speed"] * dt
        if piece["y"] < self.cell_center(piece["row"], piece["col"])[1]:
            return False
        self.falling = None
        self.winning_cells = self.session.winning_cells()
        return True

    def can_move(self) -> bool:
        """Omul poate muta doar la rândul lui și după ce piesa s-a oprit."""
        return self.falling is None and self.session.is_human_turn()

    # --- Desenare ---

    @staticmethod
    def column_at(pos) -> int:
        return int(pos[0] // CELL)

    @staticmethod
    def cell_center(row: int, col: int) -> tuple[int, int]:
        return col * CELL + CELL // 2, HEADER + row * CELL + CELL // 2

    def status(self) -> str:
        game = self.session.game
        if self.falling is None and game.is_terminal():
            if game.winner() is None:
                return "Remiză!"
            return "Ai câștigat!" if game.winner() == self.session.human else "AI-ul a câștigat!"
        if self.can_move():
            return "Rândul tău"
        return "AI-ul se gândește..." if self.session.ai_thinking else ""

    def draw_button(self, rect, label, selected) -> None:
        self.canvas.rect(rect, ACCENT if selected else PANEL, radius=10)
        self.canvas.rect(rect, ACCENT if selected else BORDER, border=3, radius=10)
        self.canvas.text(label, FONT, PANEL if selected else TEXT, center=rect.center)

    def draw_piece(self, player, center) -> None:
        # Piesa e puțin mai mare decât gaura, ca să nu rămână un contur gol
        color = HUMAN_COLOR if player == self.session.human else AI_COLOR
        self.canvas.disc(center, RADIUS + 3, color)

    def draw_board(self) -> None:
        if self.can_move() and pygame.mouse.get_focused():
            col = self.column_at(self.canvas.from_screen(pygame.mouse.get_pos()))
            if col in self.session.game.get_legal_moves():
                self.draw_piece(self.session.human, ((col + 0.5) * CELL, HOVER_Y))

        for row in range(ConnectFour.ROWS):
            for col in range(ConnectFour.COLS):
                player = self.session.game.board[row][col]
                if player == ConnectFour.EMPTY:
                    continue
                center = self.cell_center(row, col)
                if self.falling and (row, col) == self.session.game.last_move:
                    center = (center[0], self.falling["y"])
                self.draw_piece(player, center)

        # Tabla se desenează peste piese, deci ele par să cadă prin spatele ei
        self.screen.blit(self.board_surface, self.canvas.to_screen((0, HEADER)))
        for row, col in self.winning_cells:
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

        algorithm = self.session.algorithm
        text("Algoritm", FONT, TEXT, bottomleft=(x, 263))
        self.draw_button(self.mcts_rect, MCTS, algorithm == MCTS)
        self.draw_button(self.minimax_rect, MINIMAX, algorithm == MINIMAX)

        label = "Simulări pe mutare" if algorithm == MCTS else "Adâncime (mutări înainte)"
        text(label, FONT, TEXT, bottomleft=(x, 403))
        self.canvas.rect(self.input_rect, ACCENT if self.input_active else BORDER,
                         border=3, radius=10)
        cursor = "|" if self.input_active and pygame.time.get_ticks() % 1000 < 500 else ""
        text(self.input_text + cursor, FONT, TEXT, midleft=(x + 18, self.input_rect.centery))
        text(f"între 1 și {MAX_LIMITS[algorithm]}", FONT_SMALL, MUTED, topleft=(x, 483))

        text("Cine începe jocul nou", FONT, TEXT, bottomleft=(x, 573))
        self.draw_button(self.human_rect, "Tu", self.session.human_starts)
        self.draw_button(self.ai_rect, "AI", not self.session.human_starts)
        self.draw_button(self.new_game_rect, "Joc nou", True)

        if self.session.last_search:
            used, limit, seconds = self.session.last_search
            effort = f"{limit} simulări" if used == MCTS else f"adâncime {limit}"
            text("Ultima mutare a AI-ului", FONT, TEXT, topleft=(x, 815))
            text(f"{effort} în {seconds:.2f} s", FONT_SMALL, MUTED, topleft=(x, 853))
        self.draw_button(self.quit_rect, "Ieșire (Esc)", False)

    def draw_analysis(self) -> None:
        if self.analysis is not None:
            self.analysis.draw(self.canvas)
        else:
            self.canvas.text("Analiza apare după prima mutare a AI-ului", FONT_SMALL, MUTED,
                             center=(BOARD_WIDTH + PANEL_WIDTH + TREE_WIDTH // 2, HEIGHT // 2))

    def draw(self) -> None:
        self.screen.fill(BACKGROUND)
        self.draw_board()
        self.draw_panel()
        self.draw_analysis()
