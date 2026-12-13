"""Dumpster Fire: 7x5 pay-anywhere tumbling game with a fire multiplier (DNL Studios)."""
import os
from src.config.config import Config
from src.config.distributions import Distribution
from src.config.betmode import BetMode

# scatters -> the bonus it starts: spins, and the fire multiplier the bonus starts on
BONUS_TIERS = {
    4: {"name": "freegame", "spins": 10, "start": 1, "reels": "FR0", "cans": "FREE"},
    5: {"name": "super", "spins": 12, "start": 10, "reels": "FR1", "cans": "SUPER"},
    6: {"name": "royal", "spins": 15, "start": 25, "reels": "FR2", "cans": "ROYAL"},
}
# petrol can values (what a can adds to the fire multiplier)
CANS_BASE = {1: 60, 2: 25, 3: 10, 5: 5}
CANS = {
    "FREE": {1: 40, 2: 30, 3: 15, 5: 10, 10: 4, 25: 1},
    "SUPER": {1: 30, 2: 30, 3: 20, 5: 12, 10: 6, 25: 2},
    "ROYAL": {2: 30, 3: 25, 5: 22, 10: 15, 25: 6, 50: 2},
}
CANS_FREE = CANS["FREE"]
CANS_CAP = {10: 30, 25: 40, 50: 25, 100: 5}
# one-spin features: the fire multiplier the spin starts on
CROWN_START = 9
FEATURE_SPINS = {"attack": 330, "spins": 1350, "maxh": 2650}


class GameConfig(Config):
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        super().__init__()
        self.game_id = "dnl_dumpster_fire"
        self.game_name = "dumpster_fire"
        self.provider_numer = 0
        self.working_name = "Dumpster Fire"
        self.wincap = 50000.0
        self.win_type = "scatter"
        self.rtp = 0.967
        self.construct_paths()

        self.num_reels = 7
        self.num_rows = [5] * self.num_reels
        t1, t2, t3, t4 = (8, 9), (10, 11), (12, 14), (15, 35)
        pays = {  # golden bin, donut, fish, pizza, caps A K Q J 10
            "H1": (2.0, 5.0, 12.0, 50.0),
            "H2": (1.2, 3.0, 8.0, 25.0),
            "H3": (0.8, 2.0, 5.0, 15.0),
            "H4": (0.5, 1.2, 3.0, 10.0),
            "L1": (0.3, 0.8, 2.0, 5.0),
            "L2": (0.2, 0.6, 1.5, 4.0),
            "L3": (0.2, 0.5, 1.2, 3.0),
            "L4": (0.1, 0.4, 1.0, 2.5),
            "L5": (0.1, 0.3, 0.8, 2.0),
        }
        self.paytable = self.convert_range_table({(t, s): p[i] for s, p in pays.items() for i, t in enumerate((t1, t2, t3, t4))})

        self.include_padding = True
        self.special_symbols = {"wild": [], "scatter": ["S"], "multiplier": ["M"]}
        self.bonus_tiers = BONUS_TIERS
        self.feature_spins = FEATURE_SPINS
        self.royal_floor = 1000
        self.freespin_triggers = {
            self.basegame_type: {4: BONUS_TIERS[4]["spins"], 5: BONUS_TIERS[5]["spins"], 6: BONUS_TIERS[6]["spins"], 7: BONUS_TIERS[6]["spins"]},
            self.freegame_type: {3: 3, 4: 5, 5: 8, 6: 10, 7: 10},
        }
        self.anticipation_triggers = {self.basegame_type: 3, self.freegame_type: 2}

        self.reels = {n: self.read_reels_csv(os.path.join(self.reels_path, f"{n}.csv")) for n in ("BR0", "FR0", "FR1", "FR2", "WCAP")}
        self.padding_reels[self.basegame_type] = self.reels["BR0"]
        self.padding_reels[self.freegame_type] = self.reels["FR0"]

        reels = {self.basegame_type: {"BR0": 1}, self.freegame_type: {"FR0": 1}}
        cans = {self.basegame_type: CANS_BASE, self.freegame_type: CANS_FREE}
        plain = {"reel_weights": reels, "mult_values": cans, "force_wincap": False, "force_freegame": False}

        def bonus(criteria, quota, scatters):
            # each tier plays on its own reels with its own petrol cans
            t = BONUS_TIERS[scatters]
            return Distribution(criteria=criteria, quota=quota, conditions={
                **plain, "force_freegame": True, "scatter_triggers": {scatters: 1},
                "reel_weights": {self.basegame_type: {"BR0": 1}, self.freegame_type: {t["reels"]: 1}},
                "mult_values": {self.basegame_type: CANS_BASE, self.freegame_type: CANS[t["cans"]]},
            })

        def wincap(quota):
            return Distribution(
                criteria="wincap", quota=quota, win_criteria=self.wincap,
                conditions={
                    "reel_weights": {self.basegame_type: {"BR0": 1}, self.freegame_type: {"FR0": 1, "WCAP": 4}},
                    "mult_values": {self.basegame_type: CANS_BASE, self.freegame_type: CANS_CAP},
                    "scatter_triggers": {6: 1}, "force_wincap": True, "force_freegame": True,
                },
            )

        zero = Distribution(criteria="0", quota=0.4, win_criteria=0.0, conditions=plain)
        basegame = Distribution(criteria="basegame", quota=0.5, conditions=plain)

        # Inferno Hunt: every spin's fire starts on x9 (its plain spins carry the share Stake's tail check asks for)
        hunt = Distribution(criteria="basegame", quota=0.5, conditions={**plain, "start_mult": CROWN_START})
        hunt_zero = Distribution(criteria="0", quota=0.4, win_criteria=0.0, conditions={**plain, "start_mult": CROWN_START})

        def mode(name, cost, distributions, feature=True, buy=False):
            return BetMode(name=name, cost=cost, rtp=self.rtp, max_win=self.wincap, auto_close_disabled=False,
                           is_feature=feature, is_buybonus=buy, distributions=distributions)

        def spin_mode(name, cost):
            start = FEATURE_SPINS[name]
            return mode(name, cost, [
                Distribution(criteria="wincap", quota=0.002, win_criteria=self.wincap,
                             conditions={"reel_weights": {self.basegame_type: {"WCAP": 1}, self.freegame_type: {"FR0": 1}},
                                         "mult_values": {self.basegame_type: CANS_CAP, self.freegame_type: CANS_FREE},
                                         "start_mult": start * 4, "force_wincap": True, "force_freegame": False}),
                Distribution(criteria="basegame", quota=0.998, conditions={**plain, "start_mult": start, "no_zero": True}),
            ], feature=False, buy=True)

        self.bet_modes = [
            mode("base", 1.0, [wincap(0.001), bonus("royal", 0.005, 6), bonus("super", 0.02, 5), bonus("freegame", 0.1, 4), zero, basegame]),
            mode("boost", 3.0, [wincap(0.001), bonus("royal", 0.01, 6), bonus("super", 0.04, 5), bonus("freegame", 0.2, 4), zero, basegame]),
            mode("blood", 6.0, [wincap(0.001), bonus("royal", 0.05, 6), bonus("super", 0.25, 5), zero, basegame]),
            mode("crown", 20.0, [wincap(0.002), bonus("royal", 0.3, 6), hunt_zero, hunt]),
            spin_mode("attack", 250.0),
            spin_mode("spins", 1000.0),
            spin_mode("maxh", 2000.0),
            mode("swarm", 100.0, [wincap(0.002), bonus("freegame", 0.998, 4)], feature=False, buy=True),
            mode("super", 300.0, [wincap(0.002), bonus("super", 0.998, 5)], feature=False, buy=True),
            mode("mystery", 500.0, [wincap(0.002), bonus("royal", 0.35, 6), bonus("super", 0.35, 5), bonus("freegame", 0.296, 4)], feature=False, buy=True),
        ]
