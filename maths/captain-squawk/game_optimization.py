"""Optimiser targets. Every mode is set to 96.70%.

Groups are filled in the order written: max win, zero, then each bonus tier by its number of
bonus symbols, then "profit" (plain spins that pay more than the mode costs), then whatever is left.
A group's average win is hr x rtp x mode cost, so each hr is chosen from what the reels give on
their own (measured 14 Dec 2026): Treasure Spins about 97x, Golden Haul about 290x (324x when bought,
6 coins seeded), Squawk's Fortune about 1,850x (floored at 1,000x in gamestate.py); plain spins over
the cost average 3.0x (main game), 6.1x (3x), 11.5x (6x); the rest of the plain wins 0.43x, 0.74x, 0.96x, 1.13x.
`hr` is "one in this many rounds"; "x" means "all remaining rounds".
"""

from optimization_program.optimization_config import (
    ConstructScaling,
    ConstructParameters,
    ConstructConditions,
    verify_optimization_input,
)

WINCAP = 25000  # must match game_config.wincap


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
    # main game, very volatile (Dylan, Dec 2026: "a lot of 1000x plus wins ... very volatile but some players can hit big wins"):
    # Squawk's Fortune (1,000x or more) about 1 in 8,700 spins instead of 1 in 42,200, max win about 1 in 4 million instead
    # of 1 in 25 million; the return comes from the small wins, so more spins pay nothing
    "base": {"wincap": wincap(0.0125), "0": ZERO, "royal": cond(0.2125, 8706, tier(5)), "super": cond(0.10, 2900, tier(4)), "freegame": cond(0.22, 441, tier(3)), "profit": cond(0.33, 9.09, PROFIT), "basegame": cond(0.092, 4.67)},
    # Parrot Lure the same way: Squawk's Fortune about 1 in 3,000 rounds, max win about 1 in 1.5 million
    "boost": {"wincap": wincap(0.0111), "0": ZERO, "royal": cond(0.2056, 3000, tier(5)), "super": cond(0.16, 604, tier(4)), "freegame": cond(0.40, 81, tier(3)), "profit": cond(0.12, 20.8, PROFIT), "basegame": cond(0.0703, 3.5)},
    "blood": {"wincap": wincap(0.0037), "0": ZERO, "royal": cond(0.31, 996, tier(5)), "super": cond(0.54, 86, tier(4)), "profit": cond(0.0479, 35, PROFIT), "basegame": cond(0.0654, 2.44)},
    # Squawk's Call: every bonus is Squawk's Fortune (1,000x or more, 50x the cost); plain spins carry 7.5% (their own richer reels, BR1), keeping the share from wins of 40x the cost or more under Stake's 90%.
    "crown": {"wincap": wincap(0.007), "0": ZERO, "royal": cond(0.885, 104.6, tier(5)), "basegame": cond(0.075, 2.34)},
    "attack": {"wincap": wincap(0.01), "basegame": cond(0.957, "x")},
    "spins": {"wincap": wincap(0.01), "basegame": cond(0.957, "x")},
    # Max Squawk (Dec 2026), like Max Husband: max win about 1 in 16.5 at its 2,000x ladder price
    # (25,000x / 16.5 / 2,000 = 75.76% of the return: 6% of rounds); every other round pays. Fails Stake's big-win frequency check.
    "maxh": {"wincap": wincap(0.757576), "basegame": cond(0.209424, "x")},
    "swarm": {"wincap": wincap(0.01), "freegame": cond(0.957, "x")},
    "super": {"wincap": wincap(0.01), "super": cond(0.957, "x")},
    # Mystery Chest: Squawk's Fortune about 1 in 5.4, Golden Haul 1 in 3.3, Treasure Spins the rest
    "mystery": {"wincap": wincap(0.0102), "royal": cond(0.6815, 5.43, tier(5)), "super": cond(0.1668, 3.33, tier(4)), "freegame": cond(0.1085, "x")},
}

# Stake's risk checks cap how often a mode may pay 5,000x or more (5%) and 10,000x or more (1%).
# The dearest modes sit close to those caps, so their biggest wins are leaned down.
TRIM_BIG_WINS = ("spins", "mystery")

# How far the average win may sit above the middle win (mean / median). The optimiser's usual
# 4 to 8 suits the main game; the bonuses and feature spins come off the reels much flatter.
M2M = {"swarm": (1.2, 4), "super": (1.2, 4), "mystery": (1.5, 4.5), "attack": (1.05, 2.5), "spins": (1.02, 2), "maxh": (1.0, 3.0)}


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
