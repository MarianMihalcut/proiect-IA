class ConnectFour:
    ROWS = 6
    COLS = 7
    EMPTY = 0
    PLAYER_1 = 1
    PLAYER_2 = 2

    def __init__(self):
        self.board = [[self.EMPTY for _ in range(self.COLS)] for _ in range(self.ROWS)]
        self._current_player = self.PLAYER_1
        self._winner = None
        self.moves_played = 0
        self.last_move = None #tuplu (linie, coloana) - initial None

    def current_player(self) -> int:
        """Returnează jucătorul care urmează să mute (1 sau 2)."""
        return self._current_player

    def get_legal_moves(self) -> list[int]:
        """Returnează indicii coloanelor (0..6) care mai au cel puțin o poziție liberă."""
        if self._winner is not None:
            return []
        return [col for col in range(self.COLS) if self.board[0][col] == self.EMPTY]

    def play(self, move: int) -> None:
        """
        Plasează o piesă în coloana `move`, verifică dacă mutarea a dus la victorie
        și predă rândul celuilalt jucător.
        """
        if move < 0 or move >= self.COLS:
            raise ValueError(f"Coloana {move} este în afara tablei (0-{self.COLS - 1}).")
        if self.is_terminal():
            raise ValueError("Jocul s-a încheiat deja; nu se mai pot face mutări.")
        if self.board[0][move] != self.EMPTY:
            raise ValueError(f"Coloana {move} este deja plină.")

        # cauta cel mai jos rand liber din coloana
        target_row = -1
        for row in range(self.ROWS - 1, -1, -1):
            if self.board[row][move] == self.EMPTY:
                target_row = row
                break

        self.board[target_row][move] = self._current_player
        self.last_move = (target_row, move)
        self.moves_played += 1

        #verificam victoria doar in jurul ultimei piese plasate
        if self._check_win_from(target_row, move, self._current_player):
            self._winner = self._current_player
        else:
            self._current_player = (
                self.PLAYER_2 if self._current_player == self.PLAYER_1 else self.PLAYER_1
            )

    def _check_win_from(self, row: int, col: int, player: int) -> bool:
        """Verifică 4 piese consecutive ale lui `player` trecând prin (row, col)."""
        directions = [
            (0, 1),   # orizontal
            (1, 0),   # vertical
            (1, 1),   # diagonala principala (\)
            (1, -1),  # diagonala secundara (/)
        ]

        for dr, dc in directions:
            count = 1
            # Număram în directia pozitiva (+dr, +dc) si negativa (-dr, -dc)
            for sign in (1, -1):
                r, c = row + sign * dr, col + sign * dc
                while 0 <= r < self.ROWS and 0 <= c < self.COLS and self.board[r][c] == player:
                    count += 1
                    r += sign * dr
                    c += sign * dc
            if count >= 4:
                return True
        return False

    def winner(self) -> int | None:
        """Returnează 1 sau 2 dacă există un câștigător, altfel None."""
        return self._winner

    def is_terminal(self) -> bool:
        """Returnează True dacă jocul s-a terminat (victorie sau remiză)."""
        return self._winner is not None or self.moves_played == self.ROWS * self.COLS

    def clone(self) -> "ConnectFour":
        """Creează o copie independentă și rapidă a stării curente (pentru MCTS)."""
        new_game = ConnectFour.__new__(ConnectFour)
        new_game.board = [row[:] for row in self.board]
        new_game._current_player = self._current_player
        new_game._winner = self._winner
        new_game.moves_played = self.moves_played
        new_game.last_move = self.last_move
        return new_game

    def __str__(self) -> str:
        """Afișare în consolă pentru debugging"""
        symbols = {self.EMPTY: ".", self.PLAYER_1: "X", self.PLAYER_2: "O"}
        lines = [" ".join(symbols[cell] for cell in row) for row in self.board]
        lines.append(" ".join(str(c) for c in range(self.COLS)))
        return "\n".join(lines)