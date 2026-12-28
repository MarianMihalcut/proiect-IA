import queue
import threading
import time
from dataclasses import dataclass

from model.connect4 import ConnectFour
from model.mcts import Node, build_tree
from model.minimax import score_moves

MCTS = "MCTS"
MINIMAX = "Minimax"

DEFAULT_LIMITS = {MCTS: 1000, MINIMAX: 5}  # simulări, respectiv adâncime
MAX_LIMITS = {
    MCTS: 100_000,  # fiecare simulare poate adăuga un nod în memorie
    MINIMAX: 8,  # peste 8, o mutare poate dura multe secunde
}


@dataclass
class SearchResult:
    """Rezultatul unei căutări: mutarea și datele pe care le afișează interfața."""

    algorithm: str
    limit: int  # numărul de simulări sau adâncimea
    move: int
    seconds: float
    root: Node | None = None  # doar pentru MCTS
    scores: dict[int, float] | None = None  # doar pentru minimax: coloană -> scor


def run_search(algorithm: str, state, limit: int) -> SearchResult:
    """Alege mutarea cu algoritmul cerut."""
    start = time.perf_counter()
    if algorithm == MCTS:
        root = build_tree(state, limit)
        move = root.most_visited_child().move
        return SearchResult(algorithm, limit, move, time.perf_counter() - start, root=root)

    scores = score_moves(state, limit)
    move = max(scores, key=scores.get)  # la egalitate, prima: cea mai apropiată de centru
    return SearchResult(algorithm, limit, move, time.perf_counter() - start, scores=scores)


class GameSession:
    """
    O partidă om vs AI și setările ei. Nu știe nimic despre interfața grafică.
    Căutarea rulează într-un fir separat, ca fereastra să nu se blocheze.
    """

    def __init__(self):
        self.algorithm = MCTS
        self.limits = dict(DEFAULT_LIMITS)  # fiecare algoritm își păstrează valoarea
        self.human_starts = True
        self.new_game()

    def new_game(self) -> None:
        """Pregătește o partidă nouă cu setările curente."""
        self.game = ConnectFour()
        self.human = ConnectFour.PLAYER_1 if self.human_starts else ConnectFour.PLAYER_2
        self.last_search = None  # (algoritm, limită, secunde)
        self.ai_thinking = False
        # O coadă nouă la fiecare partidă: rezultatul unei căutări pornite
        # înainte de restart ajunge în coada veche și este ignorat.
        self.ai_results = queue.Queue()

    @property
    def limit(self) -> int:
        """Numărul de simulări sau adâncimea, în funcție de algoritmul ales."""
        return self.limits[self.algorithm]

    def set_limit(self, value: int) -> None:
        self.limits[self.algorithm] = min(max(value, 1), MAX_LIMITS[self.algorithm])

    def is_human_turn(self) -> bool:
        return not self.game.is_terminal() and self.game.current_player() == self.human

    def is_ai_turn(self) -> bool:
        return not self.game.is_terminal() and self.game.current_player() != self.human

    def start_ai(self) -> None:
        """Pornește căutarea mutării AI-ului, fără să aștepte rezultatul."""
        self.ai_thinking = True
        threading.Thread(
            target=self._run_ai,
            args=(self.algorithm, self.game.clone(), self.limit, self.ai_results),
            daemon=True,  # închiderea ferestrei nu așteaptă căutarea
        ).start()

    @staticmethod
    def _run_ai(algorithm, state, limit, results) -> None:
        """Rulează în firul AI-ului; comunică doar prin coadă."""
        results.put(run_search(algorithm, state, limit))

    def take_ai_result(self) -> SearchResult | None:
        """Returnează rezultatul căutării dacă AI-ul a terminat, altfel None."""
        try:
            result = self.ai_results.get_nowait()
        except queue.Empty:
            return None
        self.ai_thinking = False
        # Nu păstrăm și arborele, care ocupă multă memorie
        self.last_search = (result.algorithm, result.limit, result.seconds)
        return result

    def winning_cells(self) -> list[tuple[int, int]]:
        """Returnează celulele liniei câștigătoare sau o listă goală."""
        game = self.game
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
