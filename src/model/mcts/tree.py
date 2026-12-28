import math

from model.mcts.backpropagation import backpropagate
from model.mcts.node import Node
from model.mcts.random_playout import random_playout


def build_tree(state, n_simulations: int, c: float = math.sqrt(2)) -> Node:
    """
    Rulează MCTS din `state` și returnează rădăcina arborelui construit.
    Starea primită nu este modificată.
    """
    if n_simulations < 1:
        raise ValueError("Numărul de simulări trebuie să fie cel puțin 1.")
    if state.is_terminal():
        raise ValueError("Jocul s-a încheiat; nu există mutări de căutat.")

    root = Node(state.clone())

    for _ in range(n_simulations):
        node = root

        # 1. Selecție: coborâm cât timp toate mutările nodului au fost încercate
        while node.is_fully_expanded() and node.children:
            node = node.best_child(c)

        # 2. Expansiune (un nod terminal nu are mutări neîncercate)
        if not node.is_fully_expanded():
            node = node.expand()

        # 3. Simulare
        winner = random_playout(node.state)

        # 4. Backpropagation
        backpropagate(node, winner, lambda n: n.player_just_moved)

    return root


def search(state, n_simulations: int, c: float = math.sqrt(2)) -> int:
    """Rulează MCTS din `state` și returnează coloana cu cele mai multe vizite."""
    return build_tree(state, n_simulations, c).most_visited_child().move
