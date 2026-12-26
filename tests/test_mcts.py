import unittest
from connect4 import ConnectFour
from mcts import Node
from mcts_helpers import backpropagate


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


if __name__ == '__main__':
    unittest.main()
