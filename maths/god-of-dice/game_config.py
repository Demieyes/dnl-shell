"""God of Dice: 6x5, 8 or more of a symbol anywhere pays, winners tumble. When a spin has won, the god may throw 1 to 4
dice: the faces are read side by side (2 and 5 is x25, up to x6666) and multiply the win. In the bonuses every roll is
added to a total that never resets. No retriggers. Every die is fair: each face is 1 in 6.

Symbols: H1-H4 high, L1-L5 low, S bonus (scatter). No multiplier symbol: the dice are thrown over the board."""
import os
from src.config.config import Config
from src.config.distributions import Distribution
from src.config.betmode import BetMode

# ---- the roll: the chance that a winning spin gets one, and how many dice are thrown, by weight
ROLLS = {
    "BASE": {"chance": 0.09, "dice": {1: 900, 2: 95, 3: 4.7, 4: 0.3}},
    "FREE": {"chance": 0.42, "dice": {1: 860, 2: 132, 3: 7.5, 4: 0.5}},
    "SUPER": {"chance": 0.36, "dice": {2: 955, 3: 42, 4: 3}},      # never fewer than 2 dice
    "HAND": {"chance": 1.0, "dice": {1: 560, 2: 425, 3: 14.5, 4: 0.5}},  # always
    "CAP": {"chance": 1.0, "dice": {3: 60, 4: 40}},
}

# ---- the bonuses, by number of bonus symbols. `keep`: rolls add to a total that never resets
BONUS_TIERS = {
    4: {"name": "freegame", "spins": 10, "total": 0, "keep": True, "reels": "FR0", "roll": "FREE"},
    5: {"name": "super", "spins": 10, "total": 0, "keep": True, "reels": "FR1", "roll": "SUPER"},
}


class GameConfig(Config):
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        super().__init__()
        self.game_id = "dnl_god_of_dice"
        self.game_name = "god_of_dice"
        self.provider_numer = 0
        self.working_name = "God of Dice"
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
        self.special_symbols = {"wild": [], "scatter": ["S"], "multiplier": []}
        self.bonus_tiers = BONUS_TIERS
        spins = {n: BONUS_TIERS[min(n, 5)]["spins"] for n in range(4, 7)}
        self.freespin_triggers = {self.basegame_type: spins, self.freegame_type: {}}
        self.anticipation_triggers = {self.basegame_type: 3, self.freegame_type: 99}

        self.reels = {n: self.read_reels_csv(os.path.join(self.reels_path, f"{n}.csv")) for n in ("BR0", "FR0", "FR1", "HR0", "WCAP")}
        self.padding_reels[self.basegame_type] = self.reels["BR0"]
        self.padding_reels[self.freegame_type] = self.reels["FR0"]

        base_reels = {self.basegame_type: {"BR0": 1}, self.freegame_type: {"FR0": 1}}
        plain = {"reel_weights": base_reels, "mult_values": {}, "roll": ROLLS["BASE"], "force_wincap": False, "force_freegame": False}

        def bonus(criteria, quota, scatters):
            t = BONUS_TIERS[scatters]
            return Distribution(criteria=criteria, quota=quota, conditions={
                **plain, "force_freegame": True, "scatter_triggers": {scatters: 1}, "bonus_roll": ROLLS[t["roll"]],
                "reel_weights": {self.basegame_type: {"BR0": 1}, self.freegame_type: {t["reels"]: 1}},
            })

        def wincap(quota, scatters=5):
            return Distribution(criteria="wincap", quota=quota, win_criteria=self.wincap, conditions={
                **plain, "scatter_triggers": {scatters: 1}, "force_wincap": True, "force_freegame": True, "bonus_roll": ROLLS["CAP"],
                "reel_weights": {self.basegame_type: {"BR0": 1}, self.freegame_type: {"WCAP": 1}},
            })

        zero = Distribution(criteria="0", quota=0.4, win_criteria=0.0, conditions=plain)
        basegame = Distribution(criteria="basegame", quota=0.5, conditions=plain)

        def mode(name, cost, distributions, feature=True, buy=False):
            return BetMode(name=name, cost=cost, rtp=self.rtp, max_win=self.wincap, auto_close_disabled=False,
                           is_feature=feature, is_buybonus=buy, distributions=distributions)

        hand = {self.basegame_type: {"HR0": 1}, self.freegame_type: {"FR0": 1}}
        self.bet_modes = [
            mode("base", 1.0, [wincap(0.001), bonus("super", 0.05, 5), bonus("freegame", 0.12, 4), zero, basegame]),
            mode("boost", 3.0, [wincap(0.001), bonus("super", 0.07, 5), bonus("freegame", 0.2, 4), zero, basegame]),
            # Hand of God: one spin that always wins and always gets a roll
            mode("hand", 30.0, [
                Distribution(criteria="wincap", quota=0.002, win_criteria=self.wincap, conditions={
                    **plain, "roll": ROLLS["CAP"], "force_wincap": True, "special": True,
                    "reel_weights": {self.basegame_type: {"WCAP": 1}, self.freegame_type: {"FR0": 1}}}),
                Distribution(criteria="basegame", quota=0.998, conditions={**plain, "reel_weights": hand, "roll": ROLLS["HAND"], "special": True, "no_zero": True}),
            ], feature=False, buy=True),
            mode("bonus", 100.0, [wincap(0.002, 4), bonus("freegame", 0.998, 4)], feature=False, buy=True),
            mode("super", 300.0, [wincap(0.002, 5), bonus("super", 0.998, 5)], feature=False, buy=True),
        ]
