"""DNL scatter template: 6x5, 8 or more of a symbol anywhere pays, winners tumble, multiplier bombs that add up
and multiply the win when the tumbles end, super scatters that pay an instant prize, the DNL nine-feature ladder.

Symbols: H1-H4 high, L1-L5 low, S bonus (scatter), Z super bonus (counts as a bonus symbol and pays a prize
when the bonus starts), M multiplier bomb (carries a value)."""
import os
from src.config.config import Config
from src.config.distributions import Distribution
from src.config.betmode import BetMode

# ---- bombs: the value each one carries (x), by weight ------------------------------------------------
BOMBS_BASE = {2: 300, 3: 220, 4: 160, 5: 120, 6: 80, 8: 55, 10: 40, 12: 20, 15: 14, 20: 8, 25: 5, 50: 2, 100: 1}
BOMBS = {
    "FREE": {2: 260, 3: 200, 4: 160, 5: 120, 6: 90, 8: 60, 10: 45, 12: 25, 15: 18, 20: 12, 25: 8, 50: 3, 100: 1},
    "SUPER": {2: 200, 3: 180, 4: 150, 5: 130, 6: 100, 8: 75, 10: 60, 12: 35, 15: 25, 20: 16, 25: 11, 50: 5, 100: 2},
    "TOP": {3: 160, 4: 150, 5: 140, 6: 110, 8: 90, 10: 75, 12: 45, 15: 35, 20: 25, 25: 16, 50: 8, 100: 3, 250: 1},
}
BOMBS_CAP = {50: 30, 100: 40, 250: 25, 500: 5}

# ---- the three bonuses, by number of bonus symbols (S or Z). `total` is the bomb total the free spins
# start on; every bomb in a winning tumble sequence adds to it and the sequence's win is multiplied by it.
BONUS_TIERS = {
    4: {"name": "freegame", "spins": 15, "total": 0, "reels": "FR0", "bombs": "FREE"},
    5: {"name": "super", "spins": 15, "total": 35, "reels": "FR1", "bombs": "SUPER"},
    6: {"name": "royal", "spins": 15, "total": 60, "reels": "FR2", "bombs": "TOP"},
}
RETRIGGER = {3: 5, 4: 5, 5: 5, 6: 5}

# ---- super scatters: what a bonus pays at once for the super bonus symbols among its bonus symbols (x bet)
SUPER_PRIZES = {1: 100, 2: 500, 3: 5000, 4: 50000}
# how many of a bonus's bonus symbols are super, by weight (per bonus tier and mode group)
SUPERS_BASE = {0: 2000, 1: 120, 2: 12, 3: 0.3}
SUPERS_BUY = {0: 2000, 1: 150, 2: 15, 3: 0.4}

# ---- the one-spin features (ladder slots 4 to 6): bombs guaranteed, from their own table, on their own reels
FEATURE_SPINS = {
    "attack": {"bombs": (6, 8), "table": {25: 100, 40: 100, 50: 90, 75: 60, 100: 45, 125: 30, 250: 15, 500: 3}, "strip": "AR0"},
    "spins": {"bombs": (9, 11), "table": {100: 100, 150: 90, 200: 80, 250: 60, 500: 30}, "strip": "AR0"},
    "maxh": {"bombs": (9, 11), "table": {50: 100, 100: 100, 150: 80, 200: 60, 250: 40, 500: 15}, "strip": "HR0"},
}


class GameConfig(Config):
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        super().__init__()
        self.game_id = "dnl_snowball_brawl"
        self.game_name = "sample_scatter"
        self.provider_numer = 0
        self.working_name = "Snowball Brawl"
        self.wincap = 50000.0
        self.win_type = "scatter"
        self.rtp = 0.967
        self.construct_paths()

        self.num_reels = 6
        self.num_rows = [5] * self.num_reels
        bands = ((8, 9), (10, 11), (12, 14), (15, 30))
        pays = {  # x bet for 8-9, 10-11, 12-14, 15 or more of a symbol anywhere
            "H1": (4.0, 10.0, 25.0, 60.0),
            "H2": (2.0, 5.0, 12.0, 30.0),
            "H3": (1.5, 3.0, 8.0, 20.0),
            "H4": (1.0, 2.0, 5.0, 12.0),
            "L1": (0.6, 1.2, 3.0, 8.0),
            "L2": (0.5, 1.0, 2.5, 6.0),
            "L3": (0.4, 0.8, 2.0, 5.0),
            "L4": (0.3, 0.6, 1.5, 4.0),
            "L5": (0.2, 0.5, 1.2, 3.0),
        }
        self.paytable = self.convert_range_table({(band, sym): p[i] for sym, p in pays.items() for i, band in enumerate(bands)})

        self.include_padding = True
        self.special_symbols = {"wild": [], "scatter": ["S", "Z"], "super": ["Z"], "multiplier": ["M"]}
        self.bonus_tiers = BONUS_TIERS
        self.super_prizes = SUPER_PRIZES
        self.feature_spins = FEATURE_SPINS
        self.royal_floor = 1000
        spins = {n: BONUS_TIERS[min(n, 6)]["spins"] for n in range(4, 7)}
        self.freespin_triggers = {self.basegame_type: spins, self.freegame_type: RETRIGGER}
        self.anticipation_triggers = {self.basegame_type: 3, self.freegame_type: 2}

        self.reels = {n: self.read_reels_csv(os.path.join(self.reels_path, f"{n}.csv")) for n in ("BR0", "FR0", "FR1", "FR2", "AR0", "HR0", "WCAP")}
        self.padding_reels[self.basegame_type] = self.reels["BR0"]
        self.padding_reels[self.freegame_type] = self.reels["FR0"]

        base_reels = {self.basegame_type: {"BR0": 1}, self.freegame_type: {"FR0": 1}}
        bombs = {self.basegame_type: BOMBS_BASE, self.freegame_type: BOMBS["FREE"]}
        plain = {"reel_weights": base_reels, "mult_values": bombs, "force_wincap": False, "force_freegame": False}

        def bonus(criteria, quota, scatters, supers=SUPERS_BASE):
            t = BONUS_TIERS[scatters]
            return Distribution(criteria=criteria, quota=quota, conditions={
                **plain, "force_freegame": True, "scatter_triggers": {scatters: 1}, "supers": supers,
                "reel_weights": {self.basegame_type: {"BR0": 1}, self.freegame_type: {t["reels"]: 1}},
                "mult_values": {self.basegame_type: BOMBS_BASE, self.freegame_type: BOMBS[t["bombs"]]},
            })

        def wincap(quota):
            # the top bonus on the max-win reels with the biggest bombs; now and then four super bonus symbols
            return Distribution(
                criteria="wincap", quota=quota, win_criteria=self.wincap,
                conditions={
                    "reel_weights": {self.basegame_type: {"BR0": 1}, self.freegame_type: {"WCAP": 1}},
                    "mult_values": {self.basegame_type: BOMBS_BASE, self.freegame_type: BOMBS_CAP},
                    "scatter_triggers": {6: 3, 4: 1}, "supers": {0: 3, 4: 1}, "force_wincap": True, "force_freegame": True,
                },
            )

        crown_bombs = {"feature_bombs": (2, 3), "bomb_table": {v * 2: w for v, w in BOMBS_BASE.items()}}
        zero = Distribution(criteria="0", quota=0.4, win_criteria=0.0, conditions=plain)
        basegame = Distribution(criteria="basegame", quota=0.5, conditions=plain)

        def mode(name, cost, distributions, feature=True, buy=False):
            return BetMode(name=name, cost=cost, rtp=self.rtp, max_win=self.wincap, auto_close_disabled=False,
                           is_feature=feature, is_buybonus=buy, distributions=distributions)

        def spin_mode(name, cost):
            spec = FEATURE_SPINS[name]
            strip = {self.basegame_type: {spec["strip"]: 1}, self.freegame_type: {"FR0": 1}}
            return mode(name, cost, [
                Distribution(criteria="wincap", quota=0.002, win_criteria=self.wincap,
                             conditions={"reel_weights": {self.basegame_type: {"WCAP": 1}, self.freegame_type: {"FR0": 1}},
                                         "mult_values": bombs, "feature_bombs": (6, 8), "bomb_table": BOMBS_CAP,
                                         "force_wincap": True, "force_freegame": False}),
                Distribution(criteria="basegame", quota=0.998,
                             conditions={**plain, "reel_weights": strip, "feature_bombs": spec["bombs"], "bomb_table": spec["table"], "no_zero": True}),
            ], feature=False, buy=True)

        self.bet_modes = [
            mode("base", 1.0, [wincap(0.001), bonus("royal", 0.004, 6), bonus("super", 0.02, 5), bonus("freegame", 0.1, 4), zero, basegame]),
            # ladder slots 1-3: chance features
            mode("boost", 3.0, [wincap(0.001), bonus("royal", 0.01, 6), bonus("super", 0.04, 5), bonus("freegame", 0.2, 4), zero, basegame]),
            mode("blood", 6.0, [wincap(0.001), bonus("royal", 0.05, 6), bonus("super", 0.25, 5), zero, basegame]),
            # every plain spin starts with 2 or 3 bombs of twice the usual values
            mode("crown", 20.0, [wincap(0.002), bonus("royal", 0.3, 6),
                                 Distribution(criteria="0", quota=0.4, win_criteria=0.0, conditions={**plain, **crown_bombs}),
                                 Distribution(criteria="basegame", quota=0.5, conditions={**plain, **crown_bombs})]),
            # ladder slots 4-6: one spin with bombs guaranteed
            spin_mode("attack", 250.0),
            spin_mode("spins", 1000.0),
            spin_mode("maxh", 2000.0),
            # ladder slots 7-8: bonus buys
            mode("swarm", 100.0, [wincap(0.002), bonus("freegame", 0.998, 4, SUPERS_BUY)], feature=False, buy=True),
            mode("super", 300.0, [wincap(0.002), bonus("super", 0.998, 5, SUPERS_BUY)], feature=False, buy=True),
            # ladder slot 9: mystery spin, always one of the three bonuses
            mode("mystery", 500.0, [wincap(0.002), bonus("royal", 0.35, 6, SUPERS_BUY), bonus("super", 0.35, 5, SUPERS_BUY),
                                    bonus("freegame", 0.296, 4, SUPERS_BUY)], feature=False, buy=True),
        ]
