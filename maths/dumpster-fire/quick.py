"""Quick raw check of one mode before the optimiser: python quick.py base 4000"""
import sys
from gamestate import GameState
from game_config import GameConfig
from src.state.run_sims import create_books
mode, n = sys.argv[1], int(sys.argv[2])
config = GameConfig(); gs = GameState(config)
create_books(gs, config, {mode: n}, n, 1, False, False)
