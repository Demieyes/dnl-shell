"""Optimiser targets. Every mode is set to 96.70%.

Groups are filled in the order written: max win, zero, then each bonus size by its number of tickets, then "profit"
(plain spins that pay more than the mode costs), then whatever is left. `hr` is "one in this many rounds"; "x" means
"all remaining rounds". A group's average win is hr x rtp x mode cost and must stay near what the reels give.
"""

from optimization_program.optimization_config import (
    ConstructScaling,
    ConstructParameters,
    ConstructConditions,
    verify_optimization_input,
)

WINCAP = 25000


def cond(rtp, hr=None, search=None):
    return ConstructConditions(rtp=rtp, hr=hr, search_conditions=search).return_dict()


def wincap(rtp):
    return ConstructConditions(rtp=rtp, av_win=WINCAP, search_conditions=WINCAP).return_dict()


def tier(count):
    return {"symbol": "scatter", "kind": str(count)}


PROFIT = {"profit": "1"}  # plain spins paying more than the mode costs
ZERO = ConstructConditions(rtp=0, av_win=0, search_conditions=0).return_dict()

# What each bonus size should average in the main game (the reels alone give 142x, 423x and 2,900x: measure.py), and from
# it how often each comes up for its share of a mode's return: hr = average / (share x cost).
AVG = {3: 120.0, 4: 350.0, 5: 2700.0}
SHARE = {"base": (1, {5: 0.04, 4: 0.08, 3: 0.38}), "boost": (3, {5: 0.06, 4: 0.13, 3: 0.52})}
HR = {mode: {n: round(AVG[n] / (share * cost), 3) for n, share in shares.items()} for mode, (cost, shares) in SHARE.items()}

# rtp shares per mode. Each row adds up to 0.967.
MODES = {
    "base": {"wincap": wincap(0.002), "0": ZERO, "royal": cond(0.04, HR["base"][5], tier(5)), "super": cond(0.08, HR["base"][4], tier(4)), "freegame": cond(0.38, HR["base"][3], tier(3)), "profit": cond(0.395, 9, PROFIT), "basegame": cond(0.07, 5.5)},
    "boost": {"wincap": wincap(0.0023), "0": ZERO, "royal": cond(0.06, HR["boost"][5], tier(5)), "super": cond(0.13, HR["boost"][4], tier(4)), "freegame": cond(0.52, HR["boost"][3], tier(3)), "profit": cond(0.20, 18, PROFIT), "basegame": cond(0.0547, 4)},
    "swarm": {"wincap": wincap(0.005), "freegame": cond(0.962, "x")},
    "super": {"wincap": wincap(0.008), "super": cond(0.959, "x")},
}

# Stake's risk checks cap how often a mode may pay 5,000x or more (5%) and 10,000x or more (1%).
# The dearest modes sit close to those caps, so their biggest wins are leaned down.
TRIM_BIG_WINS = ("super",)


# How far the average win may sit above the middle win (mean / median).
M2M = {"swarm": (1.5, 4), "super": (1.5, 4)}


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
                    if COSTS[name] >= 50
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
                    test_spins=[50, 100, 200] if name in ("base", "boost") else [10, 20, 50],
                    test_weights=[0.3, 0.4, 0.3] if name in ("base", "boost") else [0.6, 0.2, 0.2],
                    score_type="rtp",
                ).return_dict(),
            }
        self.game_config.opt_params = params
        verify_optimization_input(self.game_config, params)
