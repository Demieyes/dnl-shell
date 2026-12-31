"""Try reel settings for one bonus: python tune.py <mode> <criteria> <reel set> <n> bombs:clump ..."""
import sys
import make_reels as mr
from measure import measure, report
from game_config import GameConfig
mode, crit, reel, n = sys.argv[1:4] + [int(sys.argv[4])]
cfg = GameConfig()
for a in sys.argv[5:]:
    b, c = a.split(":")
    spec = dict(mr.SETS[reel], bombs=int(b), clump=float(c))
    cfg.reels[reel] = mr.reels(reel, spec)
    print(a, end="  "); report(mode, crit, measure(mode, crit, n, 0, cfg), next(m for m in cfg.bet_modes if m.get_name() == mode).get_cost()); sys.stdout.flush()
