"""Optimiser targets for the DNL scatter template. Every mode is set to 96.70%.

Each group is written as (raw average win, one in this many rounds). Its share of the return follows from
those (average / (hit rate x cost)), so it always sits where the reels put it and the optimiser converges.
The last group of each mode takes whatever share is left, and its hit rate follows from its average.

Raw averages (measure.py / quick.py, 15 December 2026): Free Spins 101x, Super Free Spins 268x, Top Free
Spins 1,447x (floored at 1,000x), plain spins that profit 5.01x / 10.2x / 15.3x in the main game / chance 1 /
chance 2, other plain wins 0.53x / 0.99x / 1.30x, chance 3's plain spins (2-3 bombs at double value) 15.7x,
the feature spins 257x / 891x / 1,823x, Max feature spins of 5,000x or more 6,702x (3.2% of them).

Re-measure and update these after any change to reels, pays or bombs.
"""

from optimization_program.optimization_config import (
    ConstructScaling,
    ConstructParameters,
    ConstructConditions,
    verify_optimization_input,
)

WINCAP = 50000
RTP = 0.967
FREE, SUPER, TOP = 101.0, 268.0, 1447.0


def tier(n):
    return {"symbol": "scatter", "kind": str(n)}


PROFIT = {"profit": "1"}
BIG = {"big": "1"}

# mode: cost, wincap share, [(group, raw average, one in N rounds or None for the remainder, search)]
PLAN = {
    "base": (1, 0.002, [("royal", TOP, 100000, tier(6)), ("super", SUPER, 3500, tier(5)), ("freegame", FREE, 500, tier(4)),
                        ("profit", 5.01, 9.4, PROFIT), ("basegame", 0.53, None, None)]),
    "boost": (3, 0.0023, [("royal", TOP, 12000, tier(6)), ("super", SUPER, 500, tier(5)), ("freegame", FREE, 70, tier(4)),
                          ("profit", 10.16, 20, PROFIT), ("basegame", 0.99, None, None)]),
    "blood": (6, 0.0037, [("royal", TOP, 750, tier(6)), ("super", SUPER, 85, tier(5)), ("profit", 15.34, 45, PROFIT),
                          ("basegame", 1.30, None, None)]),
    "crown": (20, 0.007, [("royal", TOP, 85, tier(6)), ("basegame", 15.7, None, None)]),
    "attack": (250, 0.01, [("basegame", None, "x", None)]),
    "spins": (1000, 0.01, [("basegame", None, "x", None)]),
    "maxh": (2000, 0.01, [("big", 6702.0, 31, BIG), ("basegame", None, "x", None)]),
    "swarm": (100, 0.01, [("freegame", None, "x", None)]),
    "super": (300, 0.01, [("super", None, "x", None)]),
    "mystery": (500, 0.0102, [("royal", TOP, 1 / 0.24, tier(6)), ("super", SUPER, 1 / 0.33, tier(5)), ("freegame", None, "x", None)]),
}

TRIM_BIG_WINS = ("spins", "maxh", "mystery")
M2M = {"swarm": (1.05, 1.9), "super": (1.05, 1.9), "mystery": (1.2, 2.4), "attack": (1.2, 2.4), "spins": (1.2, 2.4), "maxh": (1.1, 2.2)}


def build(cost, cap, groups):
    conditions = {"wincap": ConstructConditions(rtp=cap, av_win=WINCAP, search_conditions=WINCAP).return_dict()}
    if cost < 50:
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
            if cost >= 50:
                scaling = [{"criteria": last, "scale_factor": 2.0, "win_range": (cost, cost * 2.4), "probability": 1.0}]
                if name in TRIM_BIG_WINS:
                    scaling += [{"criteria": c, "scale_factor": 0.5, "win_range": (5000, WINCAP - 1), "probability": 1.0} for c in conditions if c not in ("wincap", "big")]
                else:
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
                    test_spins=[50, 100, 200] if cost < 50 else [10, 20, 50],
                    test_weights=[0.3, 0.4, 0.3] if cost < 50 else [0.6, 0.2, 0.2],
                    score_type="rtp",
                ).return_dict(),
            }
        self.game_config.opt_params = params
        verify_optimization_input(self.game_config, params)
