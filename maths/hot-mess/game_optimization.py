"""Optimiser targets for Hot Mess. Every mode is set to 96.70%.

Each group is written as (raw average win, one in this many rounds). Its share of the return follows from those
(average / (hit rate x cost)). The last group of each mode takes whatever share is left.

Raw averages (26 December 2026): Free Spins 94x, Super 242x, Top 495x, plain spins that profit 2.34x (main
game) and 4.71x (chance booster), other plain wins 0.50x and 0.90x, the special spin 29.4x.
Re-measure and update these after any change to reels, pays or bombs.
"""

from optimization_program.optimization_config import (
    ConstructScaling,
    ConstructParameters,
    ConstructConditions,
    verify_optimization_input,
)

WINCAP = 25000
RTP = 0.967
FREE, SUPER, TOP = 94.0, 242.0, 495.0


def tier(n):
    return {"symbol": "scatter", "kind": str(n)}


PROFIT = {"profit": "1"}

# mode: cost, wincap share, [(group, raw average, one in N rounds or None for the remainder, search)]
PLAN = {
    "base": (1, 0.004, [("royal", TOP, 12000, tier(6)), ("super", SUPER, 2200, tier(5)), ("freegame", FREE, 330, tier(4)),
                        ("profit", 2.34, 6.2, PROFIT), ("basegame", 0.50, None, None)]),
    "boost": (3, 0.004, [("royal", TOP, 3500, tier(6)), ("super", SUPER, 450, tier(5)), ("freegame", FREE, 60, tier(4)),
                         ("profit", 5.5, 22, PROFIT), ("basegame", 0.90, None, None)]),
    "attack": (30, 0.01, [("basegame", None, "x", None)]),
    "swarm": (100, 0.01, [("freegame", None, "x", None)]),
    "super": (250, 0.012, [("super", None, "x", None)]),
    "ultra": (500, 0.015, [("royal", None, "x", None)]),
}

M2M = {"attack": (1.2, 2.4), "swarm": (1.05, 1.9), "super": (1.05, 1.9), "ultra": (1.05, 1.9)}


def build(cost, cap, groups):
    conditions = {"wincap": ConstructConditions(rtp=cap, av_win=WINCAP, search_conditions=WINCAP).return_dict()}
    if cost < 10:
        conditions["0"] = ConstructConditions(rtp=0, av_win=0, search_conditions=0).return_dict()
    left = RTP - cap
    for name, av, hr, search in groups:
        if hr == "x":
            conditions[name] = ConstructConditions(rtp=round(left, 6), hr="x", search_conditions=search).return_dict()
        elif hr is None:
            assert left > 0, (name, left)
            conditions[name] = ConstructConditions(rtp=round(left, 6), hr=round(av / (left * cost), 4), search_conditions=search).return_dict()
        else:
            rtp = round(av / (hr * cost), 6)
            left -= rtp
            conditions[name] = ConstructConditions(rtp=rtp, hr=round(hr, 4), search_conditions=search).return_dict()
    return conditions


class OptimizationSetup:
    def __init__(self, game_config):
        self.game_config = game_config
        params = {}
        for name, (cost, cap, groups) in PLAN.items():
            conditions = build(cost, cap, groups)
            assert abs(sum(c["rtp"] for c in conditions.values()) - RTP) < 1e-5, (name, sum(c["rtp"] for c in conditions.values()))
            last = list(conditions)[-1]
            if cost >= 10:
                scaling = [{"criteria": last, "scale_factor": 2.0, "win_range": (cost, cost * 2.4), "probability": 1.0}]
                scaling += [{"criteria": last, "scale_factor": 1.5, "win_range": (cost * 3, cost * 10), "probability": 1.0}]
            else:
                scaling = [{"criteria": "basegame", "scale_factor": 1.5, "win_range": (0.5, cost), "probability": 1.0}]
            params[name] = {
                "conditions": conditions,
                "scaling": ConstructScaling(scaling).return_dict(),
                "parameters": ConstructParameters(
                    num_show=5000, num_per_fence=10000,
                    min_m2m=M2M.get(name, (4, 8))[0], max_m2m=M2M.get(name, (4, 8))[1],
                    pmb_rtp=1.0, sim_trials=5000,
                    test_spins=[50, 100, 200] if cost < 10 else [10, 20, 50],
                    test_weights=[0.3, 0.4, 0.3] if cost < 10 else [0.6, 0.2, 0.2],
                    score_type="rtp",
                ).return_dict(),
            }
        self.game_config.opt_params = params
        verify_optimization_input(self.game_config, params)
