import unittest
from model.connect4 import ConnectFour

class TestConnectFour(unittest.TestCase):
    def test_initial_state(self):
        game = ConnectFour()
        self.assertEqual(game.current_player(), ConnectFour.PLAYER_1)
        self.assertEqual(game.get_legal_moves(), list(range(7)))
        self.assertFalse(game.is_terminal())
        self.assertIsNone(game.winner())

    def test_gravity_and_turn_switch(self):
        game = ConnectFour()
        game.play(3)
        self.assertEqual(game.board[5][3], ConnectFour.PLAYER_1)
        self.assertEqual(game.current_player(), ConnectFour.PLAYER_2)

        game.play(3)
        self.assertEqual(game.board[4][3], ConnectFour.PLAYER_2)
        self.assertEqual(game.current_player(), ConnectFour.PLAYER_1)

    def test_full_column_not_legal(self):
        game = ConnectFour()
        for _ in range(ConnectFour.ROWS):
            game.play(0)
        self.assertNotIn(0, game.get_legal_moves())
        with self.assertRaises(ValueError):
            game.play(0)

    def test_horizontal_win(self):
        game = ConnectFour()
        for col in range(3):
            game.play(col) #tura PLAYER1
            game.play(col) #tura PLAYER2
        game.play(3) #PLAYER1 ar trebui sa castige in randul 5
        self.assertTrue(game.is_terminal())
        self.assertEqual(game.winner(), ConnectFour.PLAYER_1)
        self.assertEqual(game.get_legal_moves(), [])

    def test_vertical_win(self):
        game = ConnectFour()
        for _ in range(3):
            game.play(2)  #PLAYER1
            game.play(3)  #PLAYER2
        game.play(2) #PLAYER1 ar trebui sa castige din coloana 2
        self.assertTrue(game.is_terminal())
        self.assertEqual(game.winner(), ConnectFour.PLAYER_1)

    def test_diagonal_ascending_win(self):
        game = ConnectFour()
        # Construim o diagonala / pentru P1: (5,0), (4,1), (3,2), (2,3)
        moves = [
            0,  # P1: (5,0)
            1,  # P2: (5,1)
            1,  # P1: (4,1)
            2,  # P2: (5,2)
            2,  # P1: (4,2) -> doar umplutura
            3,  # P2: (5,3)
            2,  # P1: (3,2)
            3,  # P2: (4,3)
            3,  # P1: (3,3) -> umplutura
            6,  # P2: (5,6)
            3,  # P1: (2,3) -> victorie!
        ]
        for m in moves:
            game.play(m)
        self.assertTrue(game.is_terminal())
        self.assertEqual(game.winner(), ConnectFour.PLAYER_1)

    def test_clone_independence(self):
        game = ConnectFour()
        game.play(3)
        cloned = game.clone()

        cloned.play(3)
        cloned.play(4)

        self.assertEqual(game.moves_played, 1)
        self.assertEqual(cloned.moves_played, 3)
        self.assertEqual(game.board[4][3], ConnectFour.EMPTY)
        self.assertEqual(game.current_player(), ConnectFour.PLAYER_2)

    def test_draw(self):
        game = ConnectFour()
        # Umplem tabla într-un tipar fără 4 în linie
        pattern = [
            [1, 1, 2, 1, 1, 2, 1],
            [2, 2, 1, 2, 2, 1, 2],
            [1, 1, 2, 1, 1, 2, 1],
            [2, 2, 1, 2, 2, 1, 2],
            [1, 1, 2, 1, 1, 2, 1],
            [2, 2, 1, 2, 2, 1, 2],
        ]
        game.board = [row[:] for row in pattern]
        game.moves_played = 42
        game._winner = None

        self.assertTrue(game.is_terminal())
        self.assertIsNone(game.winner())
        self.assertEqual(game.get_legal_moves(), [])

if __name__=='__main__':
    unittest.main()