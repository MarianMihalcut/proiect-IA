from model.connect4 import ConnectFour

THREE_SCORE = 5
TWO_SCORE = 2
CENTER_SCORE = 3

CENTER = ConnectFour.COLS // 2

# Toate cele 69 de grupuri de 4 celule în care se poate câștiga
LINES = [
    [(row + i * dr, col + i * dc) for i in range(4)]
    for row in range(ConnectFour.ROWS)
    for col in range(ConnectFour.COLS)
    for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1))
    if row + 3 * dr < ConnectFour.ROWS and 0 <= col + 3 * dc < ConnectFour.COLS
]


def opponent_of(player: int) -> int:
    return ConnectFour.PLAYER_2 if player == ConnectFour.PLAYER_1 else ConnectFour.PLAYER_1


def evaluate(state, player: int) -> int:
    """
    Estimează cât de bună este o poziție neterminată pentru `player`.
    Un scor pozitiv înseamnă avantaj pentru `player`, unul negativ pentru adversar.
    """
    board = state.board
    opponent = opponent_of(player)
    score = 0

    for row in board:
        if row[CENTER] == player:
            score += CENTER_SCORE
        elif row[CENTER] == opponent:
            score -= CENTER_SCORE

    for line in LINES:
        cells = [board[row][col] for row, col in line]
        own = cells.count(player)
        other = cells.count(opponent)
        # Un grup cu piese de la ambii jucători nu mai poate fi câștigat de nimeni
        if other == 0:
            score += THREE_SCORE if own == 3 else TWO_SCORE if own == 2 else 0
        elif own == 0:
            score -= THREE_SCORE if other == 3 else TWO_SCORE if other == 2 else 0

    return score
