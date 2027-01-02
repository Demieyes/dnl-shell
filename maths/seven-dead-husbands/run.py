"""Simulate, optimise to 96.50% and write the files for Seven Dead Husbands.

    python games/dnl_seven_husbands/run.py            dev run (readable books)
    python games/dnl_seven_husbands/run.py publish    compressed books for upload, then the SDK's format checks
    python games/dnl_seven_husbands/run.py publish noopt   the same, keeping the weight tables already optimised
                                                       (rounds are seeded, so the books come out identical)
    python games/dnl_seven_husbands/run.py only=base,boost         just these modes; add nosims to re-optimise from existing books
"""
import sys
from gamestate import GameState
from game_config import GameConfig


from src.state.run_sims import create_books
from src.write_data.write_configs import generate_configs

if __name__ == "__main__":
    publish = "publish" in sys.argv
    skip_sims = "nosims" in sys.argv
    num_threads = 2
    sims = {"base": 100000, "boost": 100000, "attack": 100000, "swarm": 50000, "mystery": 50000, "super": 50000, "spins": 50000}

    import os
    scale = float(os.environ.get("SIMS_SCALE", 1))  # a quick trial run: SIMS_SCALE=0.02
    sims = {m: int(n * scale) for m, n in sims.items()}

    config = GameConfig()
    gamestate = GameState(config)

    only = next((a[5:].split(",") for a in sys.argv if a.startswith("only=")), list(sims))
    if not skip_sims:
        create_books(gamestate, config, {m: n for m, n in sims.items() if m in only}, 50000, num_threads, publish, False)
    generate_configs(gamestate)
    if publish and "notest" not in sys.argv:
        from utils.rgs_verification import execute_all_tests
        execute_all_tests(config)
