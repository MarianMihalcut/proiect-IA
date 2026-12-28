"""Minimax cu retezare alfa-beta: evaluarea, căutarea și drumul anticipat."""

from model.minimax.evaluation import evaluate
from model.minimax.path import Level, best_path, score_moves
from model.minimax.search import WIN_SCORE, minimax, minimax_search
