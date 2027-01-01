"""Simulate Ribbit Ronin and write its files. The weights come from weigh.py, not from the SDK's optimiser.

    python games/dnl_ribbit_ronin/run.py               simulate every mode, compressed books
    python games/dnl_ribbit_ronin/run.py only=base     just these modes
    python games/dnl_ribbit_ronin/run.py finish        after weigh.py: configs and the SDK's upload checks
SIMS_SCALE=0.02 gives a quick trial run.
"""
import os
import sys

from gamestate import GameState
from game_config import GameConfig
from src.state.run_sims import create_books
from src.write_data.write_configs import generate_configs

if __name__ == "__main__":
    scale = float(os.environ.get("SIMS_SCALE", 1))
    sims = {"base": 100000, "boost": 100000, "blood": 100000, "crown": 100000, "attack": 50000, "spins": 50000, "maxh": 50000,
            "swarm": 50000, "super": 50000, "mystery": 50000}
    config = GameConfig()
    gamestate = GameState(config)
    config.opt_params = {m: {"conditions": {}, "scaling": [], "parameters": {}} for m in sims}
    only = next((a[5:].split(",") for a in sys.argv if a.startswith("only=")), list(sims))
    if "finish" not in sys.argv:
        create_books(gamestate, config, {m: int(n * scale) for m, n in sims.items() if m in only}, 50000, 2, True, False)
    generate_configs(gamestate)
    if "finish" in sys.argv:
        from utils.rgs_verification import execute_all_tests
        execute_all_tests(config)
