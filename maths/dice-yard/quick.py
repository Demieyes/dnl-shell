"""Raw averages of every mode's groups: python quick.py [mode ...]"""
import sys
from measure import measure, report
from game_config import GameConfig
cfg = GameConfig()
N = {"0": 200, "basegame": 40000, "freegame": 10000, "super": 10000, "wincap": 0}
for bm in cfg.bet_modes:
    if len(sys.argv) > 1 and bm.get_name() not in sys.argv[1:]:
        continue
    for d in bm._distributions:
        c = d._criteria
        n = N.get(c, 0) if bm.get_cost() < 50 else (20000 if c != "wincap" else 0)
        if n:
            report(bm.get_name(), c, measure(bm.get_name(), c, n, 0, cfg), bm.get_cost())
