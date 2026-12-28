import pygame

from model.session import MCTS, MINIMAX, GameSession
from view.game_view import GameView


class GameController:
    """
    Leagă modelul de interfață: transformă click-urile și tastele în acțiuni
    și decide când mută AI-ul.
    """

    def __init__(self, screen):
        self.session = GameSession()
        self.view = GameView(screen, self.session)

    # --- Desfășurarea jocului ---

    def new_game(self) -> None:
        self.session.new_game()
        self.view.reset()
        if self.session.is_ai_turn():
            self.session.start_ai()

    def play(self, col: int) -> None:
        """Joacă mutarea și pornește animația piesei."""
        self.session.game.play(col)
        self.view.start_drop()

    def update(self, dt: float) -> None:
        """Avansează animația și preia mutarea AI-ului când este gata."""
        if self.view.falling is not None:
            if self.view.advance_drop(dt) and self.session.is_ai_turn():
                self.session.start_ai()
        elif self.session.ai_thinking:
            result = self.session.take_ai_result()
            if result is not None:
                self.view.show_analysis(result)
                self.play(result.move)

    # --- Evenimente ---

    def handle_event(self, event) -> None:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.handle_click(self.view.canvas.from_screen(event.pos))
        elif event.type == pygame.KEYDOWN and self.view.input_active:
            self.handle_key(event)

    def handle_click(self, pos) -> None:
        view = self.view
        if view.input_rect.collidepoint(pos):
            view.input_active = True
            return
        self.finish_input()

        if view.mcts_rect.collidepoint(pos):
            self.choose_algorithm(MCTS)
        elif view.minimax_rect.collidepoint(pos):
            self.choose_algorithm(MINIMAX)
        elif view.human_rect.collidepoint(pos):
            self.session.human_starts = True
        elif view.ai_rect.collidepoint(pos):
            self.session.human_starts = False
        elif view.new_game_rect.collidepoint(pos):
            self.new_game()
        elif view.quit_rect.collidepoint(pos):
            pygame.event.post(pygame.event.Event(pygame.QUIT))
        elif view.can_move():
            col = view.column_at(pos)
            if col in self.session.game.get_legal_moves():
                self.play(col)

    def choose_algorithm(self, algorithm: str) -> None:
        """Schimbă algoritmul începând cu următoarea mutare a AI-ului."""
        self.session.algorithm = algorithm
        self.view.input_text = str(self.session.limit)

    def handle_key(self, event) -> None:
        view = self.view
        if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self.finish_input()
        elif event.key == pygame.K_BACKSPACE:
            view.input_text = view.input_text[:-1]
        elif event.unicode in tuple("0123456789") and len(view.input_text) < 6:
            view.input_text += event.unicode

    def finish_input(self) -> None:
        """Validează simulările sau adâncimea; un câmp gol păstrează valoarea veche."""
        self.view.input_active = False
        if self.view.input_text:
            self.session.set_limit(int(self.view.input_text))
        self.view.input_text = str(self.session.limit)
