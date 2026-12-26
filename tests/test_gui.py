import os
import time
import unittest
from unittest.mock import patch

import pytest

# Testele rulează fără o fereastră reală
os.environ["SDL_VIDEODRIVER"] = "dummy"
pygame = pytest.importorskip("pygame")

from connect4 import ConnectFour
import gui


def click(app, pos):
    app.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos))


def click_column(app, col):
    click(app, (col * gui.CELL + 5, 300))


def type_text(app, text):
    for char in text:
        app.handle_event(pygame.event.Event(pygame.KEYDOWN, key=ord(char), unicode=char))


def settle(app):
    """Avansează până când e rândul omului sau jocul s-a terminat."""
    deadline = time.monotonic() + 10
    while app.falling is not None or app.ai_thinking:
        if time.monotonic() > deadline:
            raise AssertionError("Interfața nu a ajuns într-o stare stabilă.")
        app.update(1 / 60)
        app.draw()
        time.sleep(0.0005)


class TestGui(unittest.TestCase):
    def setUp(self):
        pygame.init()
        self.app = gui.App()
        self.app.input_text = "20"  # preluat la primul click

    def tearDown(self):
        pygame.quit()

    def test_human_move_then_ai_reply(self):
        click_column(self.app, 3)
        click_column(self.app, 4)  # ignorat: piesa încă este în cădere
        self.assertEqual(self.app.game.moves_played, 1)
        settle(self.app)
        self.assertEqual(self.app.game.moves_played, 2)
        self.assertTrue(self.app.human_can_move())

    def test_human_win_is_shown(self):
        with patch("gui.search", return_value=1):
            for _ in range(4):
                click_column(self.app, 0)
                settle(self.app)
        self.assertEqual(self.app.status(), "Ai câștigat!")
        self.assertEqual(self.app.winning, [(2, 0), (3, 0), (4, 0), (5, 0)])

    def test_ai_starts_after_new_game(self):
        click(self.app, self.app.ai_rect.center)
        click(self.app, self.app.new_game_rect.center)
        settle(self.app)
        self.assertEqual(self.app.game.moves_played, 1)
        self.assertEqual(self.app.human, ConnectFour.PLAYER_2)

    def test_restart_ignores_old_ai_result(self):
        def slow_search(state, n_simulations):
            time.sleep(0.05)
            return 6

        with patch("gui.search", side_effect=slow_search):
            click_column(self.app, 3)
            while not self.app.ai_thinking:
                self.app.update(1 / 60)
            click(self.app, self.app.new_game_rect.center)
            time.sleep(0.1)
            for _ in range(5):
                self.app.update(1 / 60)
        self.assertEqual(self.app.game.moves_played, 0)
        self.assertTrue(self.app.human_can_move())

    def test_simulations_field(self):
        for text, expected in (("250", 250), ("0", 1), ("999999", gui.MAX_SIMULATIONS), ("a", gui.MAX_SIMULATIONS)):
            click(self.app, self.app.input_rect.center)
            self.app.input_text = ""
            type_text(self.app, text)
            type_text(self.app, "\r")
            self.assertEqual(self.app.simulations, expected)
            self.assertEqual(self.app.input_text, str(expected))


if __name__ == '__main__':
    unittest.main()
