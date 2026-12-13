"""Try reel and bonus settings in memory: python exp.py"""
import sys, json
import make_reels as mr
import game_config as gc
from measure import measure, report

def run(cfg_patch, jobs):
    for k, v in cfg_patch.get("tiers", {}).items(): gc.BONUS_TIERS[int(k)].update(v)
    for k, v in cfg_patch.get("cans", {}).items(): gc.CANS[k] = {int(a): b for a, b in v.items()}
    for k, v in cfg_patch.get("spins", {}).items(): gc.FEATURE_SPINS[k] = v
    cfg = gc.GameConfig()
    if "floor" in cfg_patch: cfg.royal_floor = cfg_patch["floor"]
    for name, spec in cfg_patch.get("reels", {}).items():
        cfg.reels[name] = mr.reels(name, spec)
    cfg.padding_reels[cfg.basegame_type] = cfg.reels["BR0"]
    cfg.padding_reels[cfg.freegame_type] = cfg.reels["FR0"]
    for mode, crit, n in jobs:
        report(mode, crit, measure(mode, crit, n, cfg=cfg))

if __name__ == "__main__":
    patch = json.loads(sys.argv[1]); jobs = [tuple(j) for j in json.loads(sys.argv[2])]
    run(patch, jobs)
