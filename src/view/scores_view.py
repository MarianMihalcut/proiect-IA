from model.connect4 import ConnectFour
from model.minimax import WIN_SCORE
from view.theme import (
    ACCENT, AI_COLOR, BOARD_WIDTH, BORDER, FONT, FONT_SMALL, HEIGHT, MUTED, NODE_RADIUS,
    PANEL_WIDTH, TEXT, TREE_WIDTH,
)


def score_label(score: float) -> str:
    """Scorurile foarte mari înseamnă că rezultatul partidei este deja sigur."""
    if score >= WIN_SCORE:
        return "câștigă"
    if score <= -WIN_SCORE:
        return "pierde"
    return f"{score:+d}" if score else "0"


class ScoresView:
    """Scorul dat de minimax fiecărei coloane, la ultima mutare a AI-ului."""

    def __init__(self, result):
        self.depth = result.limit
        self.move = result.move
        self.labels = {col: score_label(score) for col, score in result.scores.items()}

    def draw(self, canvas) -> None:
        left = BOARD_WIDTH + PANEL_WIDTH
        middle = left + TREE_WIDTH // 2
        slot = TREE_WIDTH / ConnectFour.COLS
        y = 245

        canvas.text("Scorurile ultimei căutări a AI-ului", FONT, TEXT, midtop=(middle, 45))
        canvas.text(f"minimax, adâncime {self.depth}", FONT_SMALL, MUTED, midtop=(middle, 84))

        # Muchia mutării alese se desenează ultima, peste celelalte
        for col in sorted(self.labels, key=lambda col: col == self.move):
            chosen = col == self.move
            x = left + (col + 0.5) * slot
            canvas.line((middle, 120), (x, y - NODE_RADIUS), ACCENT if chosen else BORDER,
                        5 if chosen else 3)

        for col, label in self.labels.items():
            chosen = col == self.move
            x = left + (col + 0.5) * slot
            canvas.disc((x, y), NODE_RADIUS, AI_COLOR)
            if chosen:
                canvas.ring((x, y), NODE_RADIUS + 6, ACCENT, 4)
            canvas.text(str(col), FONT, TEXT, center=(x, y))
            canvas.text(label, FONT_SMALL, TEXT if chosen else MUTED, midtop=(x, y + 40))

        canvas.text("În cerc: coloana. Sub cerc: scorul ei pentru AI.", FONT_SMALL, MUTED,
                    midtop=(middle, HEIGHT - 90))
        canvas.text("Mai mare = mai bun. Încercuit: mutarea aleasă.", FONT_SMALL, MUTED,
                    midtop=(middle, HEIGHT - 60))
