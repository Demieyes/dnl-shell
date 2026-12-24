"""Simulate, optimise to 96.70% and write the files for Cauldron Queen.

    python games/dnl_cauldron_queen/run.py            dev run (readable books)
    python games/dnl_cauldron_queen/run.py publish    compressed books for upload, then the SDK's format checks
    python games/dnl_cauldron_queen/run.py publish noopt   the same, keeping the weight tables already optimised
                                                       (rounds are seeded, so the books come out identical)
    python games/dnl_cauldron_queen/run.py only=base,boost         just these modes; add nosims to re-optimise from existing books
"""
import sys
from gamestate import GameState
from game_config import GameConfig
from game_optimization import OptimizationSetup
from optimization_program.run_script import OptimizationExecution
from src.state.run_sims import create_books
from src.write_data.write_configs import generate_configs

if __name__ == "__main__":
    publish = "publish" in sys.argv
    skip_sims = "nosims" in sys.argv
    num_threads = 2
    sims = {"base": 100000, "boost": 100000, "blood": 100000, "crown": 100000,
            "attack": 50000, "spins": 50000, "maxh": 50000, "swarm": 50000, "super": 50000, "mystery": 50000}

    scale = next((float(a[6:]) for a in sys.argv if a.startswith("scale=")), 1)
    sims = {m: int(n * scale) for m, n in sims.items()}
    config = GameConfig()
    gamestate = GameState(config)
    only = next((a[5:].split(",") for a in sys.argv if a.startswith("only=")), list(sims))
    if not skip_sims:
        create_books(gamestate, config, {m: n for m, n in sims.items() if m in only}, 50000, num_threads, publish, False)
    generate_configs(gamestate)
    if "noopt" not in sys.argv:
        OptimizationSetup(config)  # reads natural.json, written by measure.py from the books
        generate_configs(gamestate)  # the optimiser reads its targets from the config this writes
        OptimizationExecution().run_all_modes(config, only, num_threads)
        generate_configs(gamestate)
    if publish and "notest" not in sys.argv:
        from utils.rgs_verification import execute_all_tests
        execute_all_tests(config)
