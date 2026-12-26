from model.connect4 import ConnectFour
from view.theme import (
    ACCENT, AI_COLOR, BOARD_WIDTH, BORDER, FONT, FONT_SMALL, HEIGHT, HUMAN_COLOR,
    MUTED, NODE_RADIUS, PANEL, PANEL_WIDTH, TEXT, TREE_LEVELS, TREE_WIDTH,
)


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
