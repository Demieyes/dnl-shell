"""Raw average of one bet mode's distribution, in process: python measure.py <mode> <criteria> <n> [seed0]"""
import sys, time
from gamestate import GameState
from game_config import GameConfig
from src.wins.win_manager import WinManager

def measure(mode, crit, n, seed0=0, cfg=None):
    cfg = cfg or GameConfig()
    gs = GameState(cfg)
    bm = next(b for b in cfg.bet_modes if b.get_name() == mode)
    gs.betmode, gs.criteria = mode, crit
    gs.win_manager = WinManager(cfg.basegame_type, cfg.freegame_type, bm._wincap)
    gs.library, gs._library_lines, gs._event_examples, gs.recorded_events = {}, [], {}, {}
    wins = []
    for sim in range(seed0, seed0 + n):
        gs.run_spin(sim)
        wins.append(gs.final_win)
        gs.library = {}; gs._library_lines = []
    return wins

def report(mode, crit, wins, cost=1):
    w = sorted(wins); n = len(w)
    q = lambda p: w[min(n - 1, int(p * n))]
    print(f"{mode:8} {crit:9} n={n:5} mean {sum(w)/n:9.2f}  zero {sum(x == 0 for x in w)/n:5.1%}  med {q(.5):8.1f}  p90 {q(.9):8.1f}  p99 {q(.99):9.1f}  max {w[-1]:9.1f}  >cost {sum(x > cost for x in w)/n:5.1%}")

if __name__ == "__main__":
    mode, crit, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
    t = time.time(); wins = measure(mode, crit, n, int(sys.argv[4]) if len(sys.argv) > 4 else 0)
    cost = next(b for b in GameConfig().bet_modes if b.get_name() == mode).get_cost()
    report(mode, crit, wins, cost); print(f"  {time.time() - t:.0f}s")
