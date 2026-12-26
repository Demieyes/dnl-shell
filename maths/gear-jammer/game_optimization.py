"""Optimiser targets for Gear Jammer: 96.70% in every mode, each group kept close to what the rules pay on their own.
Raw averages come from natural.json (measure_all.py, from the simulated books); re-run it after any change to reels, pays or rules."""
import json
import os
from optimization_program.optimization_config import ConstructScaling, ConstructParameters, ConstructConditions, verify_optimization_input

WINCAP, RTP = 10000, 0.967
FREE = {"symbol": "scatter", "kind": "4"}
PROFIT = {"profit": "1"}
_f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "natural.json")
NAT = json.load(open(_f)) if os.path.exists(_f) else {}
# mode: cost, share of the return in the max win, bonus 1 in N, spins that profit 1 in N (None: the mode is one group)
# (bonuses of 500x and up, and of 1,000x and up, have groups of their own, 1 in BIG and 1 in HUGE spins, or the optimiser trades them away)
BIG = {"base": 8000, "boost": 3500}
HUGE = {"base": 18000, "boost": 8000}
PLAN = {"base": (1, .01, 320, 19), "boost": (3, .01, 100, 14.5), "attack": (100, .005, None, None), "spins": (1000, .02, None, None),
        "swarm": (100, .01, None, None), "super": (300, .01, None, None), "ultra": (500, .01, None, None)}
M2M = {"base": (3, 12), "boost": (3, 12), "attack": (2.2, 6), "spins": (1.6, 3), "swarm": (2.2, 7), "super": (1.5, 6), "ultra": (1.2, 6)}


def groups(mode):
    cost, cap, fs, pr = PLAN[mode]
    c = {"wincap": ConstructConditions(rtp=cap, av_win=WINCAP, search_conditions=WINCAP).return_dict()}
    if fs is None:
        c["freegame" if mode in ("swarm", "super", "ultra") else "basegame"] = ConstructConditions(rtp=round(RTP - cap, 6), hr="x").return_dict()
        return c
    c["0"] = ConstructConditions(rtp=0, av_win=0, search_conditions=0).return_dict()
    n = NAT.get(mode, {"huge": 1600, "big": 700, "freegame": 60, "profit": 6, "basegame": .4})
    left = RTP - cap
    for name, hr, search in (("huge", HUGE[mode], {"huge": "1"}), ("big", BIG[mode], {"big": "1"}), ("freegame", fs, {"symbol": "scatter"}), ("profit", pr, PROFIT)):
        rtp = round(n[name] / (hr * cost), 6); left -= rtp
        c[name] = ConstructConditions(rtp=rtp, hr=hr, search_conditions=search).return_dict()
    assert left > 0.02, (mode, left)
    c["basegame"] = ConstructConditions(rtp=round(left, 6), hr=round(n["basegame"] / (left * cost), 4)).return_dict()
    return c


class OptimizationSetup:
    def __init__(self, game_config):
        params = {}
        for mode in PLAN:
            cost = PLAN[mode][0]; c = groups(mode); last = list(c)[-1]
            assert abs(sum(x["rtp"] for x in c.values()) - RTP) < 1e-5
            scaling = [{"criteria": last, "scale_factor": 1.3, "win_range": (cost * .5, cost * 2), "probability": 1.0}]
            # keep the big ones: left alone the optimiser trades 500x-and-up rounds for middling ones (Dylan wants to see big wins)
            top = "freegame" if "freegame" in c else last
            if 20 <= cost < 300:
                scaling += [{"criteria": top, "scale_factor": 4.0, "win_range": (300, 1000), "probability": 1.0},
                            {"criteria": top, "scale_factor": 8.0, "win_range": (1000, 9999), "probability": 1.0}]
            elif cost >= 300:
                scaling += [{"criteria": top, "scale_factor": 3.0 if mode == "spins" else 3.0, "win_range": ((1000, 3500) if mode == "spins" else (cost * 3, 9999)), "probability": 1.0}]
            params[mode] = {"conditions": c, "scaling": ConstructScaling(scaling).return_dict(), "parameters": ConstructParameters(
                num_show=5000, num_per_fence=10000, min_m2m=M2M[mode][0], max_m2m=M2M[mode][1], pmb_rtp=1.0, sim_trials=5000,
                test_spins=[50, 100, 200] if cost < 20 else [10, 20, 50], test_weights=[.3, .4, .3] if cost < 20 else [.6, .2, .2], score_type="rtp").return_dict()}
        game_config.opt_params = params
        verify_optimization_input(game_config, params)
