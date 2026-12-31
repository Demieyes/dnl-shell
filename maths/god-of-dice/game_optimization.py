"""Optimiser targets for God of Dice. Every mode is set to 96.70%.

Each group is written as (raw average win, one in this many rounds). Its share of the return follows from those
(average / (hit rate x cost)). The last group of each mode takes whatever share is left.

Raw averages (31 December 2026, his change): Free Spins 120x, Super 330x, plain spins that profit 6.7x (main game) and 11x
(chance booster), other plain wins 0.52x and 1.07x, the Hand of God spin 31.5x.
Re-measure and update these after any change to reels, pays or rolls.
"""

from optimization_program.optimization_config import (
    ConstructScaling,
    ConstructParameters,
    ConstructConditions,
    verify_optimization_input,
)

WINCAP = 25000
RTP = 0.967
FREE, SUPER = 120.0, 330.0


def tier(n):
    return {"symbol": "scatter", "kind": str(n)}


PROFIT = {"profit": "1"}

# mode: cost, wincap share, [(group, raw average, one in N rounds or None for the remainder, search)]
PLAN = {
    "base": (1, 0.004, [("super", SUPER, 3000, tier(5)), ("freegame", FREE, 400, tier(4)),
                        ("profit", 6.69, 17, PROFIT), ("basegame", 0.518, None, None)]),
    "boost": (3, 0.004, [("super", SUPER, 550, tier(5)), ("freegame", FREE, 75, tier(4)),
                         ("profit", 11.18, 30, PROFIT), ("basegame", 1.07, None, None)]),
    "hand": (30, 0.01, [("basegame", None, "x", None)]),
    "bonus": (100, 0.01, [("freegame", None, "x", None)]),
    "super": (300, 0.012, [("super", None, "x", None)]),
}

M2M = {"hand": (1.2, 3.0), "bonus": (1.05, 2.4), "super": (1.05, 2.4)}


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
