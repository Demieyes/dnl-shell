"""Optimiser targets. Every mode is set to 96.70%.

Groups are filled in the order written: max win, zero, then each bonus tier by its
number of bonus symbols, then "profit" (plain spins that pay more than the mode costs),
then whatever is left. Giving "profit" its own group is what sets the profit chance of
the main game and the cheaper chance features.

A "profit" group's average win (hr x rtp x cost) must stay within about 20% of what the
reels give for those spins, or the optimiser stops with "failed to converge". Royal Hunt
has no such group: plain spins paying over 20x are too rare to build one from. `hr` is "one in this many rounds";
"x" means "all remaining rounds". A Royal Bat Swarm is floored at 1,000x (gamestate.py), which
puts its average near 2,690x; the royal groups are sized to that. A group's average win is hr x rtp x mode cost, so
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

# What each bonus size pays on average straight off the reels (measured from the books by measure.py), and from it how
# often each must come up for its share of a mode's return: hr = average / (share x cost).
AVG = {3: 97.0, 4: 298.0, 5: 2200.0}
SHARE = {"base": (1, {5: 0.045, 4: 0.08, 3: 0.27}), "boost": (3, {5: 0.09, 4: 0.16, 3: 0.50}), "blood": (6, {5: 0.31, 4: 0.54}),
         "crown": (20, {5: 0.88}), "mystery": (500, {5: 0.6188, 4: 0.2419})}
HR = {mode: {n: round(AVG[n] / (share * cost), 3) for n, share in shares.items()} for mode, (cost, shares) in SHARE.items()}

# rtp shares per mode. Each row adds up to 0.967.
MODES = {
    "base": {"wincap": wincap(0.002), "0": ZERO, "royal": cond(0.045, HR["base"][5], tier(5)), "super": cond(0.08, HR["base"][4], tier(4)), "freegame": cond(0.27, HR["base"][3], tier(3)), "profit": cond(0.501, 6.5, PROFIT), "basegame": cond(0.069, 5.5)},
    "boost": {"wincap": wincap(0.0023), "0": ZERO, "royal": cond(0.09, HR["boost"][5], tier(5)), "super": cond(0.16, HR["boost"][4], tier(4)), "freegame": cond(0.50, HR["boost"][3], tier(3)), "profit": cond(0.1595, 14, PROFIT), "basegame": cond(0.0552, 4)},
    "blood": {"wincap": wincap(0.0037), "0": ZERO, "royal": cond(0.31, HR["blood"][5], tier(5)), "super": cond(0.54, HR["blood"][4], tier(4)), "profit": cond(0.0628, 30, PROFIT), "basegame": cond(0.0505, 3.7)},
    # Royal Hunt: every Royal pays 1,000x or more, which is 50x the cost, so Stake's tail check (no more
    # than 90% of the return from wins of 40x cost or more) caps the royal share; plain spins carry 8%.
    "crown": {"wincap": wincap(0.007), "0": ZERO, "royal": cond(0.88, HR["crown"][5], tier(5)), "basegame": cond(0.08, 2.0)},
    "attack": {"wincap": wincap(0.01), "basegame": cond(0.957, "x")},
    "spins": {"wincap": wincap(0.01), "basegame": cond(0.957, "x")},
    # Max Husband (Dec 2026), like the Bride's Max Bride: a 2,000x buy (its ladder price) that hits max win about 1 in 33
    # (50,000x / 33 / 2,000 = 75.76% of the return); every other round pays a high-symbol spin with bats.
    # Like Max Bride, this fails Stake's big-win frequency check, which lowers the template.
    "maxh": {"wincap": wincap(0.757576), "basegame": cond(0.209424, "x")},
    "swarm": {"wincap": wincap(0.01), "freegame": cond(0.957, "x")},
    "super": {"wincap": wincap(0.01), "super": cond(0.957, "x")},
    "mystery": {"wincap": wincap(0.0102), "royal": cond(0.6188, HR["mystery"][5], tier(5)), "super": cond(0.2419, HR["mystery"][4], tier(4)), "freegame": cond(0.0961, "x")},
}

# Stake's risk checks cap how often a mode may pay 5,000x or more (5%) and 10,000x or more (1%).
# The dearest modes sit close to those caps, so their biggest wins are leaned down.
TRIM_BIG_WINS = ("spins", "mystery")


# How far the average win may sit above the middle win (mean / median). The optimiser's usual
# 4 to 8 suits the main game. The bonuses come off the reels at 2.5 to 3 and Max Husband at 1.2;
# forcing those up to 4 only makes them harsher and fattens the top end, so they keep their own.
M2M = {"swarm": (1.5, 4), "super": (1.2, 3), "mystery": (1.5, 4.5), "maxh": (1.0, 3.0), "attack": (1.5, 4), "spins": (1.0, 2.5)}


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
