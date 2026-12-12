"""Dumpster Fire. Dev books (no optimiser yet): python games/dnl_dumpster_fire/run.py dev"""
import sys
from gamestate import GameState
from game_config import GameConfig
from src.state.run_sims import create_books
from src.write_data.write_configs import generate_configs

if __name__ == "__main__":
    n = int(next((a[2:] for a in sys.argv if a.startswith("n=")), 3000))
    config = GameConfig()
    gamestate = GameState(config)
    modes = [bm.get_name() for bm in config.bet_modes]
    create_books(gamestate, config, {m: n for m in modes}, n, 2, False, False)
    generate_configs(gamestate)
