import math

from model.connect4 import ConnectFour
from model.minimax.evaluation import CENTER, evaluate

WIN_SCORE = 1_000_000  # mult peste orice scor dat de evaluate()

# Coloanele din centru spre margini: mutările bune apar mai repede și se retează mai mult
MOVE_ORDER = sorted(range(ConnectFour.COLS), key=lambda col: abs(col - CENTER))


def minimax(state, depth: int, alpha: float, beta: float, player: int) -> float:
    """
    Returnează scorul poziției pentru `player`, dacă ambii jucători joacă optim
    în următoarele `depth` mutări.

    alpha = cel mai bun scor pe care `player` îl are deja asigurat
    beta  = cel mai bun scor pe care adversarul îl are deja asigurat
    """
    if state.is_terminal():
        # Folosim winner(): după victorie, play() nu mai schimbă jucătorul curent
        if state.winner() is None:
            return 0
        # + depth: o victorie mai rapidă (sau o înfrângere mai târzie) este preferată
        score = WIN_SCORE + depth
        return score if state.winner() == player else -score
    if depth == 0:
        return evaluate(state, player)

    maximizing = state.current_player() == player
    best = -math.inf if maximizing else math.inf

    for next_state in next_states(state):
        score = minimax(next_state, depth - 1, alpha, beta, player)
        if maximizing:
            best = max(best, score)
            alpha = max(alpha, best)
        else:
            best = min(best, score)
            beta = min(beta, best)
        # Retezare: adversarul (sau player) are deja o variantă mai bună în altă parte
        if alpha >= beta:
            break

    return best


def next_states(state):
    """Generează pozițiile de după fiecare mutare legală, din centru spre margini."""
    legal_moves = state.get_legal_moves()
    for move in MOVE_ORDER:
        if move in legal_moves:
            next_state = state.clone()
            next_state.play(move)
            yield next_state


def minimax_search(state, depth: int) -> int:
    """
    Caută cu `depth` mutări înainte și returnează cea mai bună coloană.
    La scoruri egale alege coloana mai apropiată de centru. Nu modifică `state`.
    """
    if depth < 1:
        raise ValueError("Adâncimea trebuie să fie cel puțin 1.")
    if state.is_terminal():
        raise ValueError("Jocul s-a încheiat; nu există mutări de căutat.")

    player = state.current_player()
    best_move, best_score = None, -math.inf

    for next_state in next_states(state):
        score = minimax(next_state, depth - 1, best_score, math.inf, player)
        if score > best_score:
            best_score = score
            best_move = next_state.last_move[1]

    return best_move
