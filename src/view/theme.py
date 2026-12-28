"""Dimensiuni, fonturi și culori folosite de toate componentele vizuale."""

from model.connect4 import ConnectFour

# Dimensiunile sunt gândite pentru un ecran de 1920x1080.
# Clasa Canvas le transformă în pixeli reali, pentru orice rezoluție.
WIDTH = 1920
HEIGHT = 1080
CELL = 130
RADIUS = 54
BOARD_WIDTH = ConnectFour.COLS * CELL
PANEL_WIDTH = 380
TREE_WIDTH = WIDTH - BOARD_WIDTH - PANEL_WIDTH
HEADER = 220  # zona de deasupra tablei, unde apare piesa înainte de mutare
HOVER_Y = HEADER - CELL // 2 - 5

FONT_LABEL = 18
FONT_SMALL = 21
FONT = 26
FONT_STATUS = 31

TREE_LEVELS = 3  # câte mutări în adâncime se desenează
NODE_RADIUS = 30

BACKGROUND = (241, 243, 247)
PANEL = (255, 255, 255)
BOARD = (38, 84, 168)
TEXT = (28, 33, 43)
MUTED = (98, 106, 121)
BORDER = (196, 202, 213)
ACCENT = (38, 84, 168)
HUMAN_COLOR = (214, 48, 57)
AI_COLOR = (250, 196, 40)
