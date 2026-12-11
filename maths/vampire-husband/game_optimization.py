"""Optimiser targets. Every mode is set to 96.70%.

Groups are filled in the order written: max win, zero, then each bonus tier by its
number of bonus symbols, then "profit" (plain spins that pay more than the mode costs),
then whatever is left. Giving "profit" its own group is what sets the profit chance of
the main game and the cheaper chance features.

A "profit" group's average win (hr x rtp x cost) must stay within about 20% of what the
reels give for those spins, or the optimiser stops with "failed to converge". Royal Hunt
has no such group: plain spins paying over 20x are too rare to build one from. `hr` is "one in this many rounds";
"x" means "all remaining rounds". A group's average win is hr x rtp x mode cost, so
each hr below is chosen to sit close to what the reels produce on their own.
"""

from optimization_program.optimization_config import (
    ConstructScaling,
    ConstructParameters,
    ConstructConditions,
    verify_optimization_input,
)

WINCAP = 50000


def cond(rtp, hr=None, search=None):
    return ConstructConditions(rtp=rtp, hr=hr, search_conditions=search).return_dict()


def wincap(rtp):
    return ConstructConditions(rtp=rtp, av_win=WINCAP, search_conditions=WINCAP).return_dict()


def tier(count):
    return {"symbol": "scatter", "kind": str(count)}


PROFIT = {"profit": "1"}  # plain spins paying more than the mode costs
ZERO = ConstructConditions(rtp=0, av_win=0, search_conditions=0).return_dict()

# rtp shares per mode. Each row adds up to 0.967.
MODES = {
    "base": {"wincap": wincap(0.002), "0": ZERO, "royal": cond(0.065, 15400, tier(5)), "super": cond(0.10, 2300, tier(4)), "freegame": cond(0.30, 390, tier(3)), "profit": cond(0.44, 6.8, PROFIT), "basegame": cond(0.06, 5.5)},
    "boost": {"wincap": wincap(0.0023), "0": ZERO, "royal": cond(0.108, 3086, tier(5)), "super": cond(0.19, 403, tier(4)), "freegame": cond(0.50, 78, tier(3)), "profit": cond(0.14, 14, PROFIT), "basegame": cond(0.0267, 4.5)},
    "blood": {"wincap": wincap(0.0037), "0": ZERO, "royal": cond(0.33, 505, tier(5)), "super": cond(0.55, 70, tier(4)), "profit": cond(0.0583, 30, PROFIT), "basegame": cond(0.025, 4)},
    "crown": {"wincap": wincap(0.007), "0": ZERO, "royal": cond(0.935, 53.5, tier(5)), "basegame": cond(0.025, 3.2)},
    "attack": {"wincap": wincap(0.01), "basegame": cond(0.957, "x")},
    "spins": {"wincap": wincap(0.01), "basegame": cond(0.957, "x")},
    "maxh": {"wincap": wincap(0.01), "basegame": cond(0.957, "x")},
    "swarm": {"wincap": wincap(0.01), "freegame": cond(0.957, "x")},
    "super": {"wincap": wincap(0.01), "super": cond(0.957, "x")},
    "mystery": {"wincap": wincap(0.0102), "royal": cond(0.7186, 2.7778, tier(5)), "super": cond(0.1632, 2.9412, tier(4)), "freegame": cond(0.075, "x")},
}


class OptimizationSetup:
    def __init__(self, game_config):
        self.game_config = game_config
        params = {}
        COSTS = {bm.get_name(): bm.get_cost() for bm in game_config.bet_modes}
        for name, conditions in MODES.items():
            assert abs(sum(c["rtp"] for c in conditions.values()) - 0.967) < 1e-6, name
            last = list(conditions)[-1]
            params[name] = {
                "conditions": conditions,
                # Lean each mode towards rounds that pay back more than they cost, at the expense
                # of the smallest wins. This is what raises the "profit chance".
                "scaling": ConstructScaling(
                    [
                        {"criteria": last, "scale_factor": 2.0, "win_range": (COSTS[name], COSTS[name] * 3), "probability": 1.0},
                        {"criteria": last, "scale_factor": 1.5, "win_range": (COSTS[name] * 3, COSTS[name] * 10), "probability": 1.0},
                    ]
                    if COSTS[name] >= 50
                    else [
                        {"criteria": "basegame", "scale_factor": 1.5, "win_range": (0.5, COSTS[name]), "probability": 1.0},
                    ]
                ).return_dict(),
                "parameters": ConstructParameters(
                    num_show=5000,
                    num_per_fence=10000,
                    min_m2m=4,
                    max_m2m=8,
                    pmb_rtp=1.0,
                    sim_trials=5000,
                    test_spins=[50, 100, 200] if name in ("base", "boost", "blood", "crown") else [10, 20, 50],
                    test_weights=[0.3, 0.4, 0.3] if name in ("base", "boost", "blood", "crown") else [0.6, 0.2, 0.2],
                    score_type="rtp",
                ).return_dict(),
            }
        self.game_config.opt_params = params
        verify_optimization_input(self.game_config, params)
