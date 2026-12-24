"""Optimiser targets. Every mode is set to 96.70%.

Groups are filled in the order written: max win, zero, then each bonus tier by its
number of bonus symbols, then "profit" (plain spins that pay more than the mode costs),
then whatever is left. Giving "profit" its own group is what sets the profit chance of
the main game and the cheaper chance features.

A "profit" group's average win (hr x rtp x cost) must stay within about 20% of what the
reels give for those spins, or the optimiser stops with "failed to converge". Royal Hunt
has no such group: plain spins paying over 20x are too rare to build one from. `hr` is "one in this many rounds";
"x" means "all remaining rounds". The 5-symbol bonus is floored at 1,000x (gamestate.py), which
puts its average near 2,690x; the royal groups are sized to that. A group's average win is hr x rtp x mode cost, so
each hr below is chosen to sit close to what the reels produce on their own.
"""

import json
import os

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

TALL = {"tall": "1"}  # bonuses paying 1,000x to 5,000x
HUGE = {"huge": "1"}  # bonuses paying 5,000x or more

# Big-win maths (Dylan, Dec 2026: "a lot of big wins"). rtp shares per mode, each row adding up to 0.967. The groups are
# filled in the order written, so "huge" and "tall" take the big bonuses out of the tiers after them. How often a group
# comes up follows from its share and its natural average, measured from the books by measure.py (natural.json).
SHARES = {
    "base": {"wincap": 0.0125, "huge": 0.04, "royal": 0.16, "tall": 0.10, "super": 0.08, "freegame": 0.16, "profit": 0.32, "basegame": 0.0945},
    "boost": {"wincap": 0.0111, "huge": 0.05, "royal": 0.18, "tall": 0.16, "super": 0.12, "freegame": 0.28, "profit": 0.10, "basegame": 0.0659},
    "blood": {"wincap": 0.0037, "huge": 0.06, "royal": 0.33, "tall": 0.25, "super": 0.25, "profit": 0.03, "basegame": 0.0433},
    # Stake's tail check: no more than 90% of the return from wins of 40x the cost or more
    "crown": {"wincap": 0.007, "huge": 0.05, "royal": 0.80, "basegame": 0.11},
    "attack": {"wincap": 0.01, "basegame": 0.957},
    "spins": {"wincap": 0.01, "basegame": 0.957},
    # a 3% (1 in 33) chance at max win: 50,000 / 33 / 2,000 = 75.76% of the return
    "maxh": {"wincap": 0.757576, "basegame": 0.209424},
    "swarm": {"wincap": 0.01, "huge": 0.04, "tall": 0.18, "freegame": 0.737},
    "super": {"wincap": 0.01, "huge": 0.05, "tall": 0.37, "super": 0.537},
    "mystery": {"wincap": 0.0102, "huge": 0.07, "royal": 0.48, "tall": 0.15, "super": 0.23, "freegame": 0.0268},
}
SEARCH = {"royal": tier(5), "super": tier(4), "freegame": tier(3), "tall": TALL, "huge": HUGE, "profit": PROFIT, "basegame": None}


def build(cost, natural):
    """The optimiser's conditions for every mode. The last group takes all remaining rounds in the bought modes."""
    modes = {}
    for name, shares in SHARES.items():
        always_pays = name in ("attack", "spins", "maxh", "swarm", "super", "mystery")
        rows = {}
        for group, share in shares.items():
            if group == "wincap":
                rows["wincap"] = wincap(share)
                if not always_pays:
                    rows["0"] = ZERO
            elif always_pays and group == list(shares)[-1]:
                rows[group] = cond(share, "x", SEARCH[group])
            else:
                rows[group] = cond(share, round(natural[name][group] / (share * cost[name]), 3), SEARCH[group])
        modes[name] = rows
    return modes


# Stake's risk checks cap how often a mode may pay 5,000x or more (5%) and 10,000x or more (1%).
# The dearest modes sit close to those caps, so their biggest wins are leaned down.
TRIM_BIG_WINS = ("spins", "mystery")


# How far the average win may sit above the middle win (mean / median). The optimiser's usual
# 4 to 8 suits the main game. The bonuses come off the reels at 2.5 to 3 and Max Husband at 1.2;
# forcing those up to 4 only makes them harsher and fattens the top end, so they keep their own.
M2M = {"swarm": (2, 12), "super": (1.5, 8), "mystery": (2, 8), "maxh": (1.0, 3.0)}


class OptimizationSetup:
    def __init__(self, game_config):
        self.game_config = game_config
        params = {}
        COSTS = {bm.get_name(): bm.get_cost() for bm in game_config.bet_modes}
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "natural.json")) as f:
            MODES = build(COSTS, json.load(f))
        for name, conditions in MODES.items():
            assert abs(sum(c["rtp"] for c in conditions.values()) - 0.967) < 1e-6, name
            last = list(conditions)[-1]
            params[name] = {
                "conditions": conditions,
                # Lean each buy towards rounds that pay back more than they cost.
                "scaling": ConstructScaling(
                    (
                        [
                            {"criteria": last, "scale_factor": 2.0, "win_range": (COSTS[name], COSTS[name] * 2.4), "probability": 1.0},
                        ]
                        + (
                            [{"criteria": c, "scale_factor": 0.5, "win_range": (5000, WINCAP - 1), "probability": 1.0} for c in conditions if c != "wincap"]
                            if name in TRIM_BIG_WINS
                            else [{"criteria": last, "scale_factor": 1.5, "win_range": (COSTS[name] * 3, COSTS[name] * 10), "probability": 1.0}]
                        )
                    )
                    if COSTS[name] >= 50 and name != "maxh"
                    else [] if name == "maxh"
                    else [
                        {"criteria": "basegame", "scale_factor": 1.5, "win_range": (0.5, COSTS[name]), "probability": 1.0},
                    ]
                ).return_dict(),
                "parameters": ConstructParameters(
                    num_show=5000,
                    num_per_fence=10000,
                    min_m2m=M2M.get(name, (4, 8))[0],
                    max_m2m=M2M.get(name, (4, 8))[1],
                    pmb_rtp=1.0,
                    sim_trials=5000,
                    test_spins=[50, 100, 200] if name in ("base", "boost", "blood", "crown") else [10, 20, 50],
                    test_weights=[0.3, 0.4, 0.3] if name in ("base", "boost", "blood", "crown") else [0.6, 0.2, 0.2],
                    score_type="rtp",
                ).return_dict(),
            }
        self.game_config.opt_params = params
        verify_optimization_input(self.game_config, params)
