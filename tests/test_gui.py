import os
import time
import unittest
from unittest.mock import patch

import pytest

# Testele rulează fără o fereastră reală
os.environ["SDL_VIDEODRIVER"] = "dummy"
pygame = pytest.importorskip("pygame")

from model.connect4 import ConnectFour
from controller.game_controller import GameController
from model.mcts import Node, build_tree
from model.minimax import WIN_SCORE
from model.session import DEFAULT_LIMITS, MAX_LIMITS, MCTS, MINIMAX
from view.theme import CELL
from view.minimax_view import MinimaxView, score_label
from view.tree_view import TreeView


def click(app, pos):
    pos = app.view.canvas.to_screen(pos)
    app.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos))


def click_column(app, col):
    click(app, (col * CELL + 10, 500))


def type_text(app, text):
    for char in text:
        app.handle_event(pygame.event.Event(pygame.KEYDOWN, key=ord(char), unicode=char))


def tree_choosing(col):
    """Înlocuiește căutarea cu un arbore care are o singură mutare, `col`."""
    def fake_build_tree(state, n_simulations):
        root = Node(state)
        root.untried_moves = [col]
        root.visits = root.expand().visits = 1
        return root
    return fake_build_tree


def settle(app):
    """Avansează până când e rândul omului sau jocul s-a terminat."""
    deadline = time.monotonic() + 10
    while app.view.falling is not None or app.session.ai_thinking:
        if time.monotonic() > deadline:
            raise AssertionError("Interfața nu a ajuns într-o stare stabilă.")
        app.update(1 / 60)
        app.view.draw()
        time.sleep(0.0005)


class TestGui(unittest.TestCase):
    def setUp(self):
        pygame.init()
        # Alte dimensiuni și proporții decât cele de proiectare
        self.app = GameController(pygame.display.set_mode((1280, 800)))
        self.app.view.input_text = "20"  # preluat la primul click

    def tearDown(self):
        pygame.quit()

    def test_human_move_then_ai_reply(self):
        click_column(self.app, 3)
        click_column(self.app, 4)  # ignorat: piesa încă este în cădere
        self.assertEqual(self.app.session.game.moves_played, 1)
        settle(self.app)
        self.assertEqual(self.app.session.game.moves_played, 2)
        self.assertTrue(self.app.view.can_move())

    def test_human_win_is_shown(self):
        with patch("model.session.build_tree", side_effect=tree_choosing(1)):
            for _ in range(4):
                click_column(self.app, 0)
                settle(self.app)
        self.assertEqual(self.app.view.status(), "Ai câștigat!")
        self.assertEqual(self.app.view.winning_cells, [(2, 0), (3, 0), (4, 0), (5, 0)])

    def test_ai_starts_after_new_game(self):
        click(self.app, self.app.view.ai_rect.center)
        click(self.app, self.app.view.new_game_rect.center)
        settle(self.app)
        self.assertEqual(self.app.session.game.moves_played, 1)
        self.assertEqual(self.app.session.human, ConnectFour.PLAYER_2)

    def test_restart_ignores_old_ai_result(self):
        def slow_build_tree(state, n_simulations):
            time.sleep(0.05)
            return tree_choosing(6)(state, n_simulations)

        with patch("model.session.build_tree", side_effect=slow_build_tree):
            click_column(self.app, 3)
            while not self.app.session.ai_thinking:
                self.app.update(1 / 60)
            click(self.app, self.app.view.new_game_rect.center)
            time.sleep(0.1)
            for _ in range(5):
                self.app.update(1 / 60)
        self.assertEqual(self.app.session.game.moves_played, 0)
        self.assertIsNone(self.app.view.analysis)
        self.assertTrue(self.app.view.can_move())

    def test_tree_appears_after_ai_move_and_clears_on_restart(self):
        self.assertIsNone(self.app.view.analysis)
        for simulations in ("1", "300"):  # arbore cu un singur nod, apoi unul complet
            self.app.view.input_text = simulations
            click_column(self.app, 3)
            settle(self.app)
            self.assertIsNotNone(self.app.view.analysis)
        click(self.app, self.app.view.new_game_rect.center)
        self.assertIsNone(self.app.view.analysis)

    def test_tree_view_shows_node_statistics(self):
        root = build_tree(ConnectFour(), 100)
        view = TreeView(root, human=ConnectFour.PLAYER_2)
        for shown, child in zip(view.levels[0], root.children):
            self.assertEqual(shown["visits"], child.visits)
            self.assertAlmostEqual(shown["win_rate"], child.wins / child.visits)

    def test_game_against_minimax(self):
        click(self.app, self.app.view.minimax_rect.center)
        for col in (0, 0, 0):
            click_column(self.app, col)
            settle(self.app)
        # Omul are 3 pe coloana 0, iar minimax a blocat deasupra lor
        self.assertEqual(self.app.session.game.board[2][0], ConnectFour.PLAYER_2)
        self.assertEqual(self.app.session.last_search[:2], (MINIMAX, DEFAULT_LIMITS[MINIMAX]))
        self.assertIsInstance(self.app.view.analysis, MinimaxView)
        self.assertEqual(self.app.view.analysis.levels[0].best_move, 0)

    def test_each_algorithm_keeps_its_own_limit(self):
        view, session = self.app.view, self.app.session
        click(self.app, view.minimax_rect.center)  # preia și "20" pentru MCTS
        self.assertEqual(view.input_text, str(DEFAULT_LIMITS[MINIMAX]))
        click(self.app, view.input_rect.center)
        view.input_text = "99"
        click(self.app, view.mcts_rect.center)
        self.assertEqual(view.input_text, "20")
        self.assertEqual(session.limits, {MCTS: 20, MINIMAX: MAX_LIMITS[MINIMAX]})

    def test_switching_algorithm_during_a_game(self):
        for rect, view_type in ((self.app.view.minimax_rect, MinimaxView),
                                (self.app.view.mcts_rect, TreeView)):
            click(self.app, rect.center)
            click_column(self.app, 3)
            settle(self.app)
            self.assertIsInstance(self.app.view.analysis, view_type)

    def test_minimax_tree_at_every_depth(self):
        view, session = self.app.view, self.app.session
        click(self.app, view.minimax_rect.center)
        for depth in (1, 2, 6):
            click(self.app, view.new_game_rect.center)
            click(self.app, view.input_rect.center)
            view.input_text = str(depth)
            click_column(self.app, 3)
            settle(self.app)
            movers = [level.player == session.human for level in view.analysis.levels]
            self.assertEqual(movers, [i % 2 == 1 for i in range(depth)])

    def test_score_labels(self):
        labels = [score_label(s) for s in (7, 0, -4, WIN_SCORE, -WIN_SCORE - 3)]
        self.assertEqual(labels, ["+7", "0", "-4", "câștigă", "pierde"])

    def test_quit_button(self):
        pygame.event.clear()
        click(self.app, self.app.view.quit_rect.center)
        self.assertTrue(pygame.event.peek(pygame.QUIT))

    def test_simulations_field(self):
        for text, expected in (("250", 250), ("0", 1), ("999999", MAX_LIMITS[MCTS]), ("a", MAX_LIMITS[MCTS])):
            click(self.app, self.app.view.input_rect.center)
            self.app.view.input_text = ""
            type_text(self.app, text)
            type_text(self.app, "\r")
            self.assertEqual(self.app.session.limit, expected)
            self.assertEqual(self.app.view.input_text, str(expected))


if __name__ == '__main__':
    unittest.main()
