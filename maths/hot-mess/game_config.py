"""Hot Mess: 6x5, 8 or more of a symbol anywhere pays, winners tumble. Pepper bombs land only in free spins and
in the Pepper Spin: when the tumbles end they add up and multiply the win. No retriggers: bonus symbols never land
in a bonus. Five options: one chance booster, one special spin, three bonuses.

Symbols: H1-H4 high, L1-L5 low, S bonus (scatter), M pepper bomb (carries a value)."""
import os
from src.config.config import Config
from src.config.distributions import Distribution
from src.config.betmode import BetMode

# ---- bombs: the value each one carries (x), by weight. No bomb is ever on the main game's reels.
BOMBS_BASE = {2: 1}
BOMBS = {
    "FREE": {2: 260, 3: 220, 4: 170, 5: 140, 6: 100, 8: 80, 10: 60, 12: 36, 15: 26, 20: 18, 25: 12, 50: 6, 100: 2.5, 250: 0.5, 500: 0.12, 1000: 0.04, 2500: 0.01},
    "SUPER": {2: 220, 3: 200, 4: 160, 5: 140, 6: 100, 8: 80, 10: 55, 12: 30, 15: 20, 20: 13, 25: 8, 50: 3, 100: 1, 250: 0.2, 500: 0.05, 1000: 0.02, 2500: 0.005},
    "TOP": {10: 300, 12: 200, 15: 150, 20: 100, 25: 60, 50: 20, 100: 6, 250: 1, 500: 0.25, 1000: 0.08, 2500: 0.02},
}
BOMBS_CAP = {100: 30, 250: 40, 500: 25, 1000: 8, 2500: 3}

# ---- the three bonuses, by number of bonus symbols. `keep`: the bombs add to a total that never resets.
BONUS_TIERS = {
    4: {"name": "freegame", "spins": 10, "total": 0, "keep": False, "reels": "FR0", "bombs": "FREE"},
    5: {"name": "super", "spins": 10, "total": 0, "keep": True, "reels": "FR1", "bombs": "SUPER"},
    6: {"name": "royal", "spins": 10, "total": 0, "keep": True, "reels": "FR2", "bombs": "TOP"},
}

# ---- the special spin: one spin with bombs guaranteed, from their own table, on their own reels
FEATURE_SPINS = {
    "attack": {"bombs": (3, 6), "table": {2: 100, 3: 100, 5: 100, 8: 70, 10: 50, 15: 30, 25: 20, 50: 9, 100: 3, 250: 0.6, 500: 0.15, 1000: 0.04, 2500: 0.01}, "strip": "AR0"},
}


class GameConfig(Config):
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        super().__init__()
        self.game_id = "dnl_hot_mess"
        self.game_name = "hot_mess"
        self.provider_numer = 0
        self.working_name = "Hot Mess"
        self.wincap = 25000.0
        self.win_type = "scatter"
        self.rtp = 0.967
        self.construct_paths()

        self.num_reels = 6
        self.num_rows = [5] * self.num_reels
        bands = ((8, 9), (10, 11), (12, 14), (15, 30))
        pays = {  # x bet for 8-9, 10-11, 12-14, 15 or more of a symbol anywhere
            "H1": (8.0, 20.0, 50.0, 100.0),
            "H2": (3.0, 8.0, 20.0, 50.0),
            "H3": (2.0, 5.0, 12.0, 30.0),
            "H4": (1.2, 2.5, 8.0, 20.0),
            "L1": (0.7, 1.5, 4.0, 10.0),
            "L2": (0.5, 1.0, 2.5, 6.0),
            "L3": (0.4, 0.8, 2.0, 5.0),
            "L4": (0.3, 0.6, 1.5, 4.0),
            "L5": (0.2, 0.5, 1.2, 3.0),
        }
        self.paytable = self.convert_range_table({(band, sym): p[i] for sym, p in pays.items() for i, band in enumerate(bands)})

        self.include_padding = True
        self.special_symbols = {"wild": [], "scatter": ["S"], "multiplier": ["M"]}
        self.bonus_tiers = BONUS_TIERS
        self.feature_spins = FEATURE_SPINS
        spins = {n: BONUS_TIERS[min(n, 6)]["spins"] for n in range(4, 7)}
        self.freespin_triggers = {self.basegame_type: spins, self.freegame_type: {}}
        self.anticipation_triggers = {self.basegame_type: 3, self.freegame_type: 99}

        self.reels = {n: self.read_reels_csv(os.path.join(self.reels_path, f"{n}.csv")) for n in ("BR0", "FR0", "FR1", "FR2", "AR0", "WCAP")}
        self.padding_reels[self.basegame_type] = self.reels["BR0"]
        self.padding_reels[self.freegame_type] = self.reels["FR0"]

        base_reels = {self.basegame_type: {"BR0": 1}, self.freegame_type: {"FR0": 1}}
        bombs = {self.basegame_type: BOMBS_BASE, self.freegame_type: BOMBS["FREE"]}
        plain = {"reel_weights": base_reels, "mult_values": bombs, "force_wincap": False, "force_freegame": False}

        def bonus(criteria, quota, scatters):
            t = BONUS_TIERS[scatters]
            return Distribution(criteria=criteria, quota=quota, conditions={
                **plain, "force_freegame": True, "scatter_triggers": {scatters: 1},
                "reel_weights": {self.basegame_type: {"BR0": 1}, self.freegame_type: {t["reels"]: 1}},
                "mult_values": {self.basegame_type: BOMBS_BASE, self.freegame_type: BOMBS[t["bombs"]]},
            })

        def wincap(quota, scatters=6):
            # the top bonus on the max-win reels with the biggest bombs
            return Distribution(
                criteria="wincap", quota=quota, win_criteria=self.wincap,
                conditions={
                    "reel_weights": {self.basegame_type: {"BR0": 1}, self.freegame_type: {"WCAP": 1}},
                    "mult_values": {self.basegame_type: BOMBS_BASE, self.freegame_type: BOMBS_CAP},
                    "scatter_triggers": {scatters: 1}, "force_wincap": True, "force_freegame": True,
                },
            )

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
            mode("base", 1.0, [wincap(0.001), bonus("royal", 0.02, 6), bonus("super", 0.05, 5), bonus("freegame", 0.12, 4), zero, basegame]),
            mode("boost", 3.0, [wincap(0.001), bonus("royal", 0.02, 6), bonus("super", 0.07, 5), bonus("freegame", 0.2, 4), zero, basegame]),
            spin_mode("attack", 30.0),
            mode("swarm", 100.0, [wincap(0.002, 4), bonus("freegame", 0.998, 4)], feature=False, buy=True),
            mode("super", 250.0, [wincap(0.002, 5), bonus("super", 0.998, 5)], feature=False, buy=True),
            mode("ultra", 500.0, [wincap(0.002, 6), bonus("royal", 0.998, 6)], feature=False, buy=True),
        ]
