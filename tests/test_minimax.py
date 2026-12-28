import math
import random
import unittest
from model.connect4 import ConnectFour
from model.minimax.evaluation import LINES
from model.minimax import (
    WIN_SCORE, best_path, evaluate, minimax, minimax_search, score_moves,
)

P1, P2 = ConnectFour.PLAYER_1, ConnectFour.PLAYER_2


def game_after(moves):
    game = ConnectFour()
    for move in moves:
        game.play(move)
    return game


def random_position(rng, n_moves):
    """O poziție neterminată, după cel mult `n_moves` mutări aleatoare."""
    game = ConnectFour()
    for _ in range(n_moves):
        next_game = game.clone()
        next_game.play(rng.choice(game.get_legal_moves()))
        if next_game.is_terminal():
            break
        game = next_game
    return game


def plain_minimax(state, depth, player):
    """Minimax fără retezare, folosit ca reper pentru varianta alfa-beta."""
    if state.is_terminal():
        if state.winner() is None:
            return 0
        return (WIN_SCORE + depth) * (1 if state.winner() == player else -1)
    if depth == 0:
        return evaluate(state, player)
    scores = []
    for move in state.get_legal_moves():
        child = state.clone()
        child.play(move)
        scores.append(plain_minimax(child, depth - 1, player))
    return max(scores) if state.current_player() == player else min(scores)


class TestEvaluate(unittest.TestCase):
    def test_empty_board_is_balanced(self):
        self.assertEqual(len(LINES), 69)
        self.assertEqual(evaluate(ConnectFour(), P1), 0)

    def test_score_is_opposite_for_the_other_player(self):
        rng = random.Random(1)
        for _ in range(50):
            game = random_position(rng, 15)
            self.assertEqual(evaluate(game, P1), -evaluate(game, P2))

    def test_known_scores(self):
        self.assertEqual(evaluate(game_after([3]), P1), 3)  # o piesă în centru
        # P1 are 3 piese pe coloana 0: un grup cu 3 (+5) și unul cu 2 (+2)
        # P2 are 2 piese pe coloana 6: un grup cu 2 (-2)
        self.assertEqual(evaluate(game_after([0, 6, 0, 6, 0]), P1), 5)


class TestMinimax(unittest.TestCase):
    def test_pruning_does_not_change_the_score(self):
        rng = random.Random(2)
        for _ in range(25):
            game = random_position(rng, rng.randrange(30))
            player = game.current_player()
            for depth in (1, 2, 3):
                self.assertEqual(
                    minimax(game, depth, -math.inf, math.inf, player),
                    plain_minimax(game, depth, player),
                )

    def test_search_returns_a_move_with_the_best_score(self):
        rng = random.Random(3)
        for _ in range(25):
            game = random_position(rng, rng.randrange(30))
            player = game.current_player()
            chosen = game.clone()
            chosen.play(minimax_search(game, 3))
            self.assertEqual(plain_minimax(chosen, 2, player), plain_minimax(game, 3, player))

    def test_score_moves_gives_exact_scores_and_the_same_move(self):
        rng = random.Random(4)
        for _ in range(25):
            game = random_position(rng, rng.randrange(30))
            scores = score_moves(game, 3, game.current_player())
            self.assertEqual(sorted(scores), game.get_legal_moves())
            for move, score in scores.items():
                child = game.clone()
                child.play(move)
                self.assertEqual(score, plain_minimax(child, 2, game.current_player()))
            self.assertEqual(max(scores, key=scores.get), minimax_search(game, 3))

    def test_best_path_carries_the_same_score_to_the_top(self):
        rng = random.Random(5)
        for _ in range(25):
            game = random_position(rng, rng.randrange(35))
            player = game.current_player()
            levels = best_path(game, 4)
            self.assertEqual(levels[0].best_move, minimax_search(game, 4))

            end = game.clone()
            for level in levels:
                self.assertEqual(level.player, end.current_player())
                self.assertEqual(level.scores[level.best_move],
                                 levels[0].scores[levels[0].best_move])
                end.play(level.best_move)
            # Drumul se oprește la adâncimea maximă sau la finalul jocului,
            # iar scorul lui este chiar scorul ultimei poziții
            self.assertTrue(len(levels) == 4 or end.is_terminal())
            self.assertEqual(plain_minimax(end, 4 - len(levels), player),
                             levels[0].scores[levels[0].best_move])

    def test_path_stops_at_a_win(self):
        levels = best_path(game_after([0, 1, 0, 1, 0, 1]), 5)
        self.assertEqual([level.best_move for level in levels], [0])

    def test_takes_immediate_win(self):
        for depth in (1, 2, 5):  # și la adâncime mare alege victoria cea mai rapidă
            self.assertEqual(minimax_search(game_after([0, 1, 0, 1, 0, 1]), depth), 0)
            self.assertEqual(minimax_search(game_after([0, 1, 0, 1, 6, 1, 6]), depth), 1)

    def test_blocks_immediate_loss(self):
        for depth in (2, 5):
            self.assertEqual(minimax_search(game_after([0, 1, 0, 1, 0]), depth), 0)

    def test_stops_an_open_three_before_it_forms(self):
        # P1 are 2 și 3 pe rândul de jos; dacă ajunge la trei cu ambele capete
        # libere, nu mai poate fi oprit
        self.assertIn(minimax_search(game_after([3, 3, 2]), 4), (1, 4))

    def test_does_not_modify_state(self):
        game = game_after([3, 2])
        before = str(game)
        minimax_search(game, 3)
        self.assertEqual(str(game), before)
        self.assertEqual(game.moves_played, 2)

    def test_rejects_invalid_input(self):
        with self.assertRaises(ValueError):
            minimax_search(ConnectFour(), 0)
        with self.assertRaises(ValueError):
            minimax_search(game_after([0, 1, 0, 1, 0, 1, 0]), 3)


if __name__ == '__main__':
    unittest.main()
