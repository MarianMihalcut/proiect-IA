import queue
import threading
import time

from model.connect4 import ConnectFour
from model.mcts import build_tree

DEFAULT_SIMULATIONS = 1000
MAX_SIMULATIONS = 100_000  # fiecare simulare poate adăuga un nod în memorie


class GameSession:
    """
    O partidă om vs AI și setările ei. Nu știe nimic despre interfața grafică.
    Căutarea MCTS rulează într-un fir separat, ca fereastra să nu se blocheze.
    """

    def __init__(self):
        self.simulations = DEFAULT_SIMULATIONS
        self.human_starts = True
        self.new_game()

    def new_game(self) -> None:
        """Pregătește o partidă nouă cu setările curente."""
        self.game = ConnectFour()
        self.human = ConnectFour.PLAYER_1 if self.human_starts else ConnectFour.PLAYER_2
        self.last_search = None  # (număr de simulări, secunde)
        self.ai_thinking = False
        # O coadă nouă la fiecare partidă: rezultatul unei căutări pornite
        # înainte de restart ajunge în coada veche și este ignorat.
        self.ai_results = queue.Queue()

    def set_simulations(self, value: int) -> None:
        self.simulations = min(max(value, 1), MAX_SIMULATIONS)

    def is_human_turn(self) -> bool:
        return not self.game.is_terminal() and self.game.current_player() == self.human

    def is_ai_turn(self) -> bool:
        return not self.game.is_terminal() and self.game.current_player() != self.human

    def start_ai(self) -> None:
        """Pornește căutarea mutării AI-ului, fără să aștepte rezultatul."""
        self.ai_thinking = True
        threading.Thread(
            target=self._run_ai,
            args=(self.game.clone(), self.simulations, self.ai_results),
            daemon=True,  # închiderea ferestrei nu așteaptă căutarea
        ).start()

    @staticmethod
    def _run_ai(state, n_simulations, results) -> None:
        """Rulează în firul AI-ului; comunică doar prin coadă."""
        start = time.perf_counter()
        root = build_tree(state, n_simulations)
        results.put((root, n_simulations, time.perf_counter() - start))

    def take_ai_result(self):
        """Returnează rădăcina arborelui dacă AI-ul a terminat, altfel None."""
        try:
            root, n_simulations, seconds = self.ai_results.get_nowait()
        except queue.Empty:
            return None
        self.ai_thinking = False
        self.last_search = (n_simulations, seconds)
        return root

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
