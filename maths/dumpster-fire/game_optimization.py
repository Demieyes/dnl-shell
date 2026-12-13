"""Optimiser targets for Dumpster Fire. Every mode is set to 96.70%.

Groups are filled in the order written: max win, zero, the bonus tiers by their number of bonus
symbols (4 Dumpster Fire, 5 Grease Fire, 6 or 7 Inferno), "profit" (plain spins paying more than the
mode costs), "big" (feature spins paying 5,000x or more), then whatever is left.

A group's average win is rtp x hr x mode cost, and each one must sit near what the reels give for
those rounds on their own (measure.py), or the optimiser stops with "failed to converge". The raw
averages these were sized to (12 December 2026): Dumpster Fire 95.5x, Grease Fire 300x, Inferno
1,490x (floored at 1,000x), plain spins that profit 3.81x / 7.54x / 12.3x in the base game / Bonus
Boost / Hot Streak, small plain wins 0.41x / 0.81x / 1.14x, Inferno Hunt plain wins (fire on x9)
7.5x, Max Burn spins of 5,000x or more 7,157x.

Stake's tail check (no more than 90% of a mode's return from wins of 40x its cost or more) is why
Inferno Hunt's plain spins start the fire on x9: every Inferno pays 1,000x, which is 50x its cost.
Stake's caps on 5,000x+ (5% of rounds) and 10,000x+ (1%) are why Max Burn has its "big" group.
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


def tier(*counts):
    return {"symbol": "scatter", "kind": [str(c) for c in counts]} if len(counts) > 1 else {"symbol": "scatter", "kind": str(counts[0])}


PROFIT = {"profit": "1"}
BIG = {"big": "1"}
ZERO = ConstructConditions(rtp=0, av_win=0, search_conditions=0).return_dict()

# rtp shares per mode, hr = one in this many rounds. Each row adds up to 0.967.
MODES = {
    "base": {"wincap": wincap(0.002), "0": ZERO, "royal": cond(0.0248, 60000, tier(6)), "super": cond(0.10, 3000, tier(5)),
             "freegame": cond(0.281, 340, tier(4)), "profit": cond(0.4742, 8.03, PROFIT), "basegame": cond(0.085, 4.83)},
    "boost": {"wincap": wincap(0.0023), "0": ZERO, "royal": cond(0.09, 5519, tier(6)), "super": cond(0.16, 625, tier(5)),
              "freegame": cond(0.50, 63.7, tier(4)), "profit": cond(0.1384, 18.2, PROFIT), "basegame": cond(0.0763, 3.52)},
    "blood": {"wincap": wincap(0.0037), "0": ZERO, "royal": cond(0.31, 801, tier(6)), "super": cond(0.5534, 90.4, tier(5)),
              "profit": cond(0.0404, 50.8, PROFIT), "basegame": cond(0.0595, 3.18)},
    "crown": {"wincap": wincap(0.007), "0": ZERO, "royal": cond(0.835, 89.2, tier(6)), "basegame": cond(0.125, 2.99)},
    "attack": {"wincap": wincap(0.01), "basegame": cond(0.957, "x")},
    "spins": {"wincap": wincap(0.01), "basegame": cond(0.957, "x")},
    "maxh": {"wincap": wincap(0.01), "big": cond(0.1627, 22, BIG), "basegame": cond(0.7943, "x")},
    "swarm": {"wincap": wincap(0.01), "freegame": cond(0.957, "x")},
    "super": {"wincap": wincap(0.01), "super": cond(0.957, "x")},
    "mystery": {"wincap": wincap(0.0102), "royal": cond(0.6651, 4.48, tier(6)), "super": cond(0.21, 2.857, tier(5)), "freegame": cond(0.0817, "x")},
}

# the dearest modes sit close to Stake's 5,000x+ and 10,000x+ caps, so their biggest wins are leaned down
TRIM_BIG_WINS = ("spins", "maxh", "mystery")

# mean / median each mode may have. The bonuses and the feature spins come off the reels at 1.1 to 1.9;
# forcing them up to the main game's 4 to 8 would only make them harsher.
M2M = {"swarm": (1.05, 1.8), "super": (1.05, 1.8), "mystery": (1.2, 2.4), "attack": (1.3, 2.4), "spins": (1.3, 2.4), "maxh": (1.2, 2.2)}


class OptimizationSetup:
    def __init__(self, game_config):
        self.game_config = game_config
        params = {}
        costs = {bm.get_name(): bm.get_cost() for bm in game_config.bet_modes}
        for name, conditions in MODES.items():
            assert abs(sum(c["rtp"] for c in conditions.values()) - 0.967) < 1e-6, name
            last = list(conditions)[-1]
            cost = costs[name]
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
                    num_show=5000,
                    num_per_fence=10000,
                    min_m2m=M2M.get(name, (4, 8))[0],
                    max_m2m=M2M.get(name, (4, 8))[1],
                    pmb_rtp=1.0,
                    sim_trials=5000,
                    test_spins=[50, 100, 200] if cost < 50 else [10, 20, 50],
                    test_weights=[0.3, 0.4, 0.3] if cost < 50 else [0.6, 0.2, 0.2],
                    score_type="rtp",
                ).return_dict(),
            }
        self.game_config.opt_params = params
        verify_optimization_input(self.game_config, params)
