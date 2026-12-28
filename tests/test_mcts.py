import random
import unittest
from model.connect4 import ConnectFour
from model.mcts import Node, build_tree, search
from model.mcts.backpropagation import backpropagate


def game_after(moves):
    game = ConnectFour()
    for move in moves:
        game.play(move)
    return game


class TestNode(unittest.TestCase):
    def test_expand_adds_child_without_changing_parent_state(self):
        root = Node(ConnectFour())
        child = root.expand()

        self.assertIs(child.parent, root)
        self.assertEqual(root.children, [child])
        self.assertNotIn(child.move, root.untried_moves)
        self.assertEqual(root.state.moves_played, 0)
        self.assertEqual(child.state.moves_played, 1)
        self.assertEqual(child.player_just_moved, ConnectFour.PLAYER_1)

    def test_best_child_balances_win_rate_and_exploration(self):
        root = Node(ConnectFour())
        strong, rare = root.expand(), root.expand()
        root.visits = 101
        strong.visits, strong.wins = 100, 70
        rare.visits, rare.wins = 1, 0

        self.assertIs(root.best_child(c=0), strong)
        self.assertIs(root.best_child(c=1.4), rare)

    def test_winning_move_is_credited_to_the_winner(self):
        root = Node(game_after([0, 1, 0, 1, 0, 1]))
        root.untried_moves = [0]
        child = root.expand()
        backpropagate(child, child.state.winner(), lambda n: n.player_just_moved)

        self.assertEqual(child.wins, 1.0)
        self.assertEqual(root.wins, 0.0)


class TestSearch(unittest.TestCase):
    def setUp(self):
        random.seed(42)

    def test_takes_immediate_win(self):
        # Ambii au câte 3 pe verticală; P1 este la mutare
        self.assertEqual(search(game_after([0, 1, 0, 1, 0, 1]), 500), 0)

    def test_player_2_takes_immediate_win(self):
        self.assertEqual(search(game_after([0, 1, 0, 1, 6, 1, 6]), 500), 1)

    def test_blocks_immediate_loss(self):
        # P1 are 3 pe coloana 0; P2 trebuie să blocheze
        self.assertEqual(search(game_after([0, 1, 0, 1, 0]), 1000), 0)

    def test_tree_counts_every_simulation(self):
        root = build_tree(ConnectFour(), 200)
        self.assertEqual(root.visits, 200)
        self.assertEqual(sum(child.visits for child in root.children), 200)

    def test_does_not_modify_state(self):
        game = game_after([3])
        before = str(game)
        self.assertIn(search(game, 50), game.get_legal_moves())
        self.assertEqual(str(game), before)
        self.assertEqual(game.moves_played, 1)

    def test_rejects_invalid_input(self):
        with self.assertRaises(ValueError):
            search(ConnectFour(), 0)
        with self.assertRaises(ValueError):
            search(game_after([0, 1, 0, 1, 0, 1, 0]), 10)


if __name__ == '__main__':
    unittest.main()
