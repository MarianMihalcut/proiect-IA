import math
from dataclasses import dataclass

from model.minimax.search import minimax, next_states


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
