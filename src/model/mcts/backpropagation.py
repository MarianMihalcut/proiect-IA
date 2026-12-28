def backpropagate(node, winner: int | None, state_player_getter=None) -> None:
    """
    Propagă rezultatul simulării din `node` până la rădăcină.

    Convenție de perspectivă:
    - Dacă `node` a fost atins prin mutarea jucătorului P, `node.wins` primește:
        * 1.0 dacă winner == P
        * 0.5 dacă winner is None (remiză)
        * 0.0 dacă a câștigat adversarul lui P
    """
    current = node

    while current is not None:
        current.visits += 1

        if winner is None:
            current.wins += 0.5
        else:
            # Stabilim cine a facut mutarea care a dus la nodul `current`.
            # Daca Node are `state`, jucatorul care a mutat spre `current`
            # este opusul lui `current.state.current_player()`.
            if state_player_getter is not None:
                mover = state_player_getter(current)
            else:
                #fallback pt. Connect4 daca esueaza verificarea
                next_to_move = current.state.current_player()
                mover = 2 if next_to_move == 1 else 1

            if winner == mover:
                current.wins += 1.0

        current = current.parent
