"""Dice Yard (Dice Studios): 5x4, 1,024 ways, left to right. 6 or more eggs start the egg hold and win.

Bonus: only eggs land. Each egg doubles the multiplier of its tile (x2, x4 ... x128). 3 or more eggs in a spin add a
spin, up to 15 in all. A wagon wheel may turn after a spin: +2 spins, 5 more eggs, or every marked tile doubles. At the end every
marked tile flips a coin and pays coin x tile. Built for lower volatility (client's choice, 28 Dec 2026).

Symbols: H1-H4 and L1-L5 coloured dice, W wild (reels 2-4), S egg (bonus)."""
import os
from src.config.config import Config
from src.config.distributions import Distribution
from src.config.betmode import BetMode

# (29 Dec 2026: the buys went from 50x and 150x to 100x and 300x, so every coin is worth about twice as much)
COINS = {0.5: 32.0, 1: 34.0, 2: 21.0, 4: 9.2, 10: 2.9, 20: 1.0, 50: 0.25, 100: 0.05}
COINS_SUPER = {0.5: 25.0, 1: 33.0, 2: 25.0, 4: 11.8, 10: 4.5, 20: 1.7, 50: 0.45, 100: 0.1}
COINS_CAP = {10: 20, 20: 40, 50: 40, 100: 40}
WHEEL = {"spins": 40, "eggs": 35, "double": 25}
TOP_STEP = 7                     # x128
MAX_SPINS = 15                  # a bonus never plays more than this
TIERS = {                        # start: multiplier step each egg starts on (1 = x2, 2 = x4)
    "freegame": {"start": 1, "spins": 6, "egg": 0.06, "wheel": 0.15, "coins": COINS},
    "super": {"start": 2, "spins": 6, "egg": 0.06, "wheel": 0.20, "coins": COINS_SUPER},
    "wincap": {"start": 2, "spins": 6, "egg": 0.16, "wheel": 0.40, "coins": COINS_CAP},
}
# Max or Nothing: 20 eggs land, then a wheel with 2 golden fields out of 10 stops on the max win or on nothing. The price
# (2,070x) makes 1 in 5 come out at 96.70%: a cheaper spin would have to hit less often (Engine: RTP 96.0 to 96.7%).
MAX_FIELDS = (0, 5)
MAX_COST = 2070.0
# eggs on a main game spin that does not start the bonus
EGGS = {0: 34, 1: 30, 2: 19, 3: 11, 4: 4.5, 5: 1.5}


class GameConfig(Config):
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        super().__init__()
        self.game_id = "dice_yard"
        self.game_name = "dice_yard"
        self.provider_numer = 0
        self.working_name = "Dice Yard"
        self.wincap = 10000.0
        self.win_type = "ways"
        self.rtp = 0.967
        self.construct_paths()
        self.num_reels = 5
        self.num_rows = [4] * self.num_reels
        pays = {  # x bet per way for 3, 4, 5 reels
            "H1": (0.5, 1.5, 5.0), "H2": (0.4, 1.0, 3.0), "H3": (0.3, 0.8, 2.0), "H4": (0.2, 0.6, 1.5),
            "L1": (0.2, 0.4, 1.0), "L2": (0.1, 0.3, 0.8), "L3": (0.1, 0.3, 0.7), "L4": (0.1, 0.2, 0.6), "L5": (0.1, 0.2, 0.5),
        }
        self.paytable = {(k + 3, s): p for s, v in pays.items() for k, p in enumerate(v)}
        self.include_padding = True
        self.special_symbols = {"wild": ["W"], "scatter": ["S"]}
        self.freespin_triggers = {self.basegame_type: {n: 6 for n in range(6, 21)}, self.freegame_type: {}}
        self.anticipation_triggers = {self.basegame_type: 5, self.freegame_type: 99}
        self.reels = {"BR0": self.read_reels_csv(os.path.join(self.reels_path, "BR0.csv"))}
        self.padding_reels[self.basegame_type] = self.reels["BR0"]
        self.padding_reels[self.freegame_type] = self.reels["BR0"]

        reels = {self.basegame_type: {"BR0": 1}, self.freegame_type: {"BR0": 1}}
        plain = {"reel_weights": reels, "force_wincap": False, "force_freegame": False}

        def bonus(tier, quota):
            return Distribution(criteria=tier, quota=quota, conditions={
                **plain, "force_freegame": True, "tier": tier, "eggs": {6: 80, 7: 20} if tier == "freegame" else {8: 80, 9: 20}})

        def cap(quota):
            return Distribution(criteria="wincap", quota=quota, win_criteria=self.wincap, conditions={
                **plain, "force_freegame": True, "force_wincap": True, "tier": "wincap", "eggs": {8: 80, 9: 20}})

        zero = Distribution(criteria="0", quota=0.35, win_criteria=0.0, conditions={**plain, "eggs": EGGS})
        basegame = Distribution(criteria="basegame", quota=0.45, conditions={**plain, "eggs": EGGS})

        def mode(name, cost, d, buy=False):
            return BetMode(name=name, cost=cost, rtp=self.rtp, max_win=self.wincap, auto_close_disabled=False,
                           is_feature=not buy, is_buybonus=buy, distributions=d)

        flip = {**plain, "tier": "max", "eggs": {20: 1}}
        self.bet_modes = [
            mode("base", 1.0, [cap(0.001), bonus("super", 0.05), bonus("freegame", 0.149), zero, basegame]),
            mode("boost", 3.0, [cap(0.001), bonus("super", 0.05), bonus("freegame", 0.149), zero, basegame]),
            mode("bonus", 100.0, [cap(0.002), bonus("freegame", 0.998)], buy=True),
            mode("super", 300.0, [cap(0.002), bonus("super", 0.998)], buy=True),
            mode("max", MAX_COST, [
                Distribution(criteria="wincap", quota=0.4, win_criteria=self.wincap, conditions={**flip, "force_wincap": True}),
                Distribution(criteria="0", quota=0.6, win_criteria=0.0, conditions=flip)], buy=True),
        ]
