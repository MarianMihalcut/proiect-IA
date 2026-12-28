import unittest
from model.connect4 import ConnectFour
from model.mcts.backpropagation import backpropagate
from model.mcts.random_playout import random_playout

class MockNode:
    def __init__(self, state, parent = None):
        self.state = state
        self.parent = parent
        self.visits = 0
        self.wins = 0.0

class TestMCTSHelpers(unittest.TestCase):
    def test_random_playout_does_not_mutate_original_state(self):
        game = ConnectFour()
        game.play(3)
        original_moves = game.moves_played

        winner = random_playout(game)

        self.assertIn(winner, (ConnectFour.PLAYER_1, ConnectFour.PLAYER_2, None))
        self.assertEqual(game.moves_played, original_moves)

    def test_random_playout_from_terminal_state(self):
        game = ConnectFour()
        for _ in range(3):
            game.play(0) #PLAYER1
            game.play(1) #PLAYER2
        game.play(0) #PLAYER1 castiga
        self.assertEqual(random_playout(game), ConnectFour.PLAYER_1)

    def test_backpropagate_alternating_perspective(self):
        # Rădacina: urmeaza sa mute P1
        s0 = ConnectFour()
        root = MockNode(s0, parent=None)

        # Dupa mutarea lui P1: in s1 urmeaza sa mute P2
        s1 = s0.clone()
        s1.play(3)
        child_p1 = MockNode(s1, parent=root)

        # Dupa mutarea lui P2: in s2 urmează sa mute P1
        s2 = s1.clone()
        s2.play(2)
        grandchild_p2 = MockNode(s2, parent=child_p1)

        # Daca castiga P1:
        backpropagate(grandchild_p2, winner=ConnectFour.PLAYER_1)

        self.assertEqual(grandchild_p2.visits, 1)
        self.assertEqual(grandchild_p2.wins, 0.0)  # mutarea a fost a lui P2

        self.assertEqual(child_p1.visits, 1)
        self.assertEqual(child_p1.wins, 1.0)       # mutarea a fost a lui P1

        self.assertEqual(root.visits, 1)
        self.assertEqual(root.wins, 0.0)           # la rădăcină nu e câștig pentru P2

    def test_backpropagate_draw_gives_half_point(self):
        s0 = ConnectFour()
        root = MockNode(s0)
        s1 = s0.clone()
        s1.play(0)
        child = MockNode(s1, parent=root)

        backpropagate(child, winner=None)

        self.assertEqual(child.visits, 1)
        self.assertEqual(child.wins, 0.5)
        self.assertEqual(root.visits, 1)
        self.assertEqual(root.wins, 0.5)

    def test_backpropagate_from_winning_position(self):
        s0 = ConnectFour()
        # P1 castiga pe coloana 0 (4 piese verticale)
        for _ in range(3):
            s0.play(0)
            s0.play(1)
        root = MockNode(s0)

        s1 = s0.clone()
        s1.play(0)  # mutare castigatoare pentru P1
        winning_node = MockNode(s1, parent=root)

        backpropagate(winning_node, winner=s1.winner())

        self.assertEqual(winning_node.wins, 1.0)
        self.assertEqual(winning_node.visits, 1)
        self.assertEqual(root.wins, 0.0)
        self.assertEqual(root.visits, 1)

if __name__=='__main__':
    unittest.main()