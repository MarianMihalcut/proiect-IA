import random


def random_playout(state) -> int | None:
    """
    Rulează o simulare aleatoare (playout) pornind de la o copie a lui `state`
    până când jocul ajunge într-o stare terminală.
    Returnează: câștigătorul (1 sau 2) sau None în caz de remiză.
    """
    sim_state = state.clone()

    while not sim_state.is_terminal():
        legal_moves = sim_state.get_legal_moves()
        move = random.choice(legal_moves)
        sim_state.play(move)

    return sim_state.winner()
