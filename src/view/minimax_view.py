from model.connect4 import ConnectFour
from model.minimax import WIN_SCORE
from view.theme import (
    ACCENT, AI_COLOR, BOARD_WIDTH, BORDER, FONT, FONT_LABEL, FONT_SMALL, HEIGHT, HUMAN_COLOR,
    MUTED, PANEL, PANEL_WIDTH, TEXT, TREE_WIDTH,
)

RADIUS = 24
FIRST_ROW = 190
LAST_ROW = 915
MAX_ROW_HEIGHT = 165
GUTTER = 62  # spațiul din stânga, pentru "max" și "min"


def score_label(score: float) -> str:
    """Scorurile foarte mari înseamnă că rezultatul partidei este deja sigur."""
    if score >= WIN_SCORE:
        return "câștigă"
    if score <= -WIN_SCORE:
        return "pierde"
    return f"{score:+d}" if score else "0"


class MinimaxView:
    """
    Arborele minimax de-a lungul drumului anticipat: câte un rând pentru fiecare
    mutare, până la adâncimea maximă. Scorurile sunt mereu pentru AI.
    """

    def __init__(self, result, human):
        self.depth = result.limit
        self.levels = result.levels
        self.human = human

    def draw(self, canvas) -> None:
        left = BOARD_WIDTH + PANEL_WIDTH
        middle = left + TREE_WIDTH // 2
        slot = (TREE_WIDTH - GUTTER) / ConnectFour.COLS
        rows = len(self.levels)
        row_height = min(MAX_ROW_HEIGHT, (LAST_ROW - FIRST_ROW) / max(rows - 1, 1))

        def column_x(col):
            return left + GUTTER + (col + 0.5) * slot

        path = " → ".join(str(level.best_move) for level in self.levels)
        canvas.text(f"Cum a ales AI-ul: minimax, adâncime {self.depth}", FONT, TEXT,
                    midtop=(middle, 45))
        canvas.text(f"drumul anticipat: {path}", FONT_SMALL, MUTED, midtop=(middle, 84))

        start = (column_x(ConnectFour.COLS // 2), 118)
        for row, level in enumerate(self.levels):
            y = FIRST_ROW + row * row_height
            is_human = level.player == self.human
            canvas.text("min" if is_human else "max", FONT_SMALL, MUTED, midleft=(left + 12, y))

            # Muchia mutării alese se desenează ultima, peste celelalte
            for col in sorted(level.scores, key=lambda col: col == level.best_move):
                best = col == level.best_move
                canvas.line(start, (column_x(col), y - RADIUS), ACCENT if best else BORDER,
                            5 if best else 2)

            for col, score in level.scores.items():
                x, best = column_x(col), col == level.best_move
                canvas.disc((x, y), RADIUS, HUMAN_COLOR if is_human else AI_COLOR)
                if best:
                    canvas.ring((x, y), RADIUS + 5, ACCENT, 4)
                canvas.text(str(col), FONT_SMALL, PANEL if is_human else TEXT, center=(x, y))
                canvas.text(score_label(score), FONT_LABEL, TEXT if best else MUTED,
                            midtop=(x, y + RADIUS + 5))

            start = (column_x(level.best_move), y + RADIUS + 28)

        points = f"{WIN_SCORE:,}".replace(",", ".")
        legend = (
            "Galben: AI-ul alege scorul maxim. Roșu: tu alegi minimul.",
            "Scorul de jos urcă pe drumul încercuit până la prima mutare.",
            f"câștigă ≥ +{points} puncte, pierde ≤ -{points} puncte",
        )
        for i, line in enumerate(legend):
            canvas.text(line, FONT_SMALL, MUTED, midtop=(middle, HEIGHT - 98 + 30 * i))
