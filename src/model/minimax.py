import math
from dataclasses import dataclass

from model.connect4 import ConnectFour

WIN_SCORE = 1_000_000  # mult peste orice scor dat de evaluate()
THREE_SCORE = 5
TWO_SCORE = 2
CENTER_SCORE = 3

CENTER = ConnectFour.COLS // 2
# Coloanele din centru spre margini: mutările bune apar mai repede și se retează mai mult
MOVE_ORDER = sorted(range(ConnectFour.COLS), key=lambda col: abs(col - CENTER))

# Toate cele 69 de grupuri de 4 celule în care se poate câștiga
LINES = [
    [(row + i * dr, col + i * dc) for i in range(4)]
    for row in range(ConnectFour.ROWS)
    for col in range(ConnectFour.COLS)
    for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1))
    if row + 3 * dr < ConnectFour.ROWS and 0 <= col + 3 * dc < ConnectFour.COLS
]


def opponent_of(player: int) -> int:
    return ConnectFour.PLAYER_2 if player == ConnectFour.PLAYER_1 else ConnectFour.PLAYER_1


def evaluate(state, player: int) -> int:
    """
    Estimează cât de bună este o poziție neterminată pentru `player`.
    Un scor pozitiv înseamnă avantaj pentru `player`, unul negativ pentru adversar.
    """
    board = state.board
    opponent = opponent_of(player)
    score = 0

    for row in board:
        if row[CENTER] == player:
            score += CENTER_SCORE
        elif row[CENTER] == opponent:
            score -= CENTER_SCORE

    for line in LINES:
        cells = [board[row][col] for row, col in line]
        own = cells.count(player)
        other = cells.count(opponent)
        # Un grup cu piese de la ambii jucători nu mai poate fi câștigat de nimeni
        if other == 0:
            score += THREE_SCORE if own == 3 else TWO_SCORE if own == 2 else 0
        elif own == 0:
            score -= THREE_SCORE if other == 3 else TWO_SCORE if other == 2 else 0

    return score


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


def score_moves(state, depth: int, player: int) -> dict[int, float]:
    """
    Returnează scorul exact pentru `player` al fiecărei coloane legale, din centru
    spre margini. Mai lentă decât minimax_search(), pentru că nu retează între coloane.
    """
    return {
        next_state.last_move[1]: minimax(next_state, depth - 1, -math.inf, math.inf, player)
        for next_state in next_states(state)
    }


@dataclass
class Level:
    """Un nivel din arbore: cine mută, scorul fiecărei coloane și cea aleasă."""

    player: int
    scores: dict[int, float]
    best_move: int


def best_path(state, depth: int) -> list[Level]:
    """
    Returnează drumul pe care îl anticipează minimax, câte un nivel pentru fiecare
    mutare: prima este mutarea AI-ului, a doua răspunsul adversarului și așa mai departe.

    Toate scorurile sunt din perspectiva jucătorului care mută primul, deci mutarea
    aleasă are același scor pe fiecare nivel: scorul de la capătul drumului.
    """
    player = state.current_player()
    levels = []
    while depth > 0 and not state.is_terminal():
        mover = state.current_player()
        scores = score_moves(state, depth, player)
        choose = max if mover == player else min
        # La egalitate, max și min aleg prima coloană: cea mai apropiată de centru
        best_move = choose(scores, key=scores.get)
        levels.append(Level(mover, scores, best_move))
        state = state.clone()
        state.play(best_move)
        depth -= 1
    return levels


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
