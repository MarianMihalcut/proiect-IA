import math
import random

from model.mcts_helpers import rollout, backpropagate


class Node:
    """O poziție din arborele de căutare, împreună cu statisticile ei."""

    def __init__(self, state, parent=None, move=None):
        self.state = state
        self.parent = parent
        self.move = move  # coloana jucată pentru a ajunge aici (None la rădăcină)
        self.children = []
        self.visits = 0
        self.wins = 0.0  # din perspectiva lui `player_just_moved`
        self.untried_moves = state.get_legal_moves()
        random.shuffle(self.untried_moves)

        # Citim jucătorul din părinte: după o mutare câștigătoare,
        # play() nu mai schimbă jucătorul curent.
        if parent is not None:
            self.player_just_moved = parent.state.current_player()
        else:
            self.player_just_moved = 2 if state.current_player() == 1 else 1

    def is_fully_expanded(self) -> bool:
        """Returnează True dacă fiecare mutare legală are deja un copil."""
        return not self.untried_moves

    def uct_score(self, c: float) -> float:
        """Rata de victorie (exploatare) + bonus pentru noduri puțin vizitate (explorare)."""
        exploitation = self.wins / self.visits
        exploration = c * math.sqrt(math.log(self.parent.visits) / self.visits)
        return exploitation + exploration

    def best_child(self, c: float) -> "Node":
        """Returnează copilul cu cel mai mare scor UCT."""
        return max(self.children, key=lambda child: child.uct_score(c))

    def most_visited_child(self) -> "Node":
        """Returnează copilul explorat cel mai mult, adică mutarea recomandată."""
        return max(self.children, key=lambda child: child.visits)

    def expand(self) -> "Node":
        """Adaugă în arbore un copil pentru o mutare neîncercată și îl returnează."""
        move = self.untried_moves.pop()
        next_state = self.state.clone()
        next_state.play(move)
        child = Node(next_state, parent=self, move=move)
        self.children.append(child)
        return child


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
        winner = rollout(node.state)

        # 4. Backpropagation
        backpropagate(node, winner, lambda n: n.player_just_moved)

    return root


def search(state, n_simulations: int, c: float = math.sqrt(2)) -> int:
    """Rulează MCTS din `state` și returnează coloana cu cele mai multe vizite."""
    return build_tree(state, n_simulations, c).most_visited_child().move
