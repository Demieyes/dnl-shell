"""God of Dice: 6x5, 8 or more of a symbol anywhere pays, winners tumble (cascade).

Main game: when a spin has won, the god's hand may come down at random and roll 2 to 6 dice: the faces added up multiply the
win. Bonus (4 or more S, his dice head): every S that lands is grabbed. It gives a die and one more free spin, and new symbols
fall into its gap. At the end the hand rolls all the dice he holds, once, and the total multiplies everything the round has
won (3 + 5 + 1 is 9x). Every die is fair: each face is 1 in 6. (DiceDad and Dylan, 31 December 2026.)

Symbols: H1-H4 high, L1-L5 low, S bonus and, in the bonus, the die to grab."""
import os
from src.config.config import Config
from src.config.distributions import Distribution
from src.config.betmode import BetMode

MAX_DICE = 10  # what one roll can hold: 10 to 60x
# ---- the main game's random roll: the chance that a winning spin gets one, and how many dice, by weight
ROLLS = {
    "BASE": {"chance": 0.38, "dice": {2: 780, 3: 150, 4: 50, 5: 15, 6: 5}},
    "HAND": {"chance": 1.0, "dice": {4: 550, 5: 300, 6: 115, 7: 20, 8: 9, 9: 4, 10: 2}},  # Hand of God: always
    "CAP": {"chance": 1.0, "dice": {10: 1}},
}
# ---- the bonuses, by number of bonus symbols: free spins, the dice already in his hand as they start, and
# one spin in how many falls from the HOT reels (long runs of the best symbols: where the big ones come from)
BONUS_TIERS = {
    4: {"name": "freegame", "spins": 10, "dice": 0, "reels": "FR0", "hot": 260},
    5: {"name": "super", "spins": 10, "dice": 3, "reels": "FR1", "hot": 90},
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
        self.max_dice = MAX_DICE
        self.max_falls = 24  # no spin cascades longer than this
        spins = {n: BONUS_TIERS[min(n, 5)]["spins"] for n in range(4, 7)}
        self.freespin_triggers = {self.basegame_type: spins, self.freegame_type: {}}
        self.anticipation_triggers = {self.basegame_type: 3, self.freegame_type: 99}

        self.reels = {n: self.read_reels_csv(os.path.join(self.reels_path, f"{n}.csv")) for n in ("BR0", "FR0", "FR1", "HR0", "HOT", "HOTH", "WCAP", "HCAP")}
        self.padding_reels[self.basegame_type] = self.reels["BR0"]
        self.padding_reels[self.freegame_type] = self.reels["FR0"]

        base_reels = {self.basegame_type: {"BR0": 1}, self.freegame_type: {"FR0": 1}}
        plain = {"reel_weights": base_reels, "mult_values": {}, "roll": ROLLS["BASE"], "force_wincap": False, "force_freegame": False}

        def bonus(criteria, quota, scatters):
            t = BONUS_TIERS[scatters]
            return Distribution(criteria=criteria, quota=quota, conditions={
                **plain, "force_freegame": True, "scatter_triggers": {scatters: 1},
                "reel_weights": {self.basegame_type: {"BR0": 1}, self.freegame_type: {t["reels"]: t["hot"], "HOT": 1}},
            })

        def wincap(quota, scatters=5):
            return Distribution(criteria="wincap", quota=quota, win_criteria=self.wincap, conditions={
                **plain, "scatter_triggers": {scatters: 1}, "force_wincap": True, "force_freegame": True,
                "reel_weights": {self.basegame_type: {"BR0": 1}, self.freegame_type: {"WCAP": 1}},
            })

        zero = Distribution(criteria="0", quota=0.4, win_criteria=0.0, conditions=plain)
        basegame = Distribution(criteria="basegame", quota=0.5, conditions=plain)

        def mode(name, cost, distributions, feature=True, buy=False):
            return BetMode(name=name, cost=cost, rtp=self.rtp, max_win=self.wincap, auto_close_disabled=False,
                           is_feature=feature, is_buybonus=buy, distributions=distributions)

        hand = {self.basegame_type: {"HR0": 160, "HOTH": 1}, self.freegame_type: {"FR0": 1}}
        self.bet_modes = [
            mode("base", 1.0, [wincap(0.001), bonus("super", 0.05, 5), bonus("freegame", 0.12, 4), zero, basegame]),
            mode("boost", 3.0, [wincap(0.001), bonus("super", 0.07, 5), bonus("freegame", 0.2, 4), zero, basegame]),
            # Hand of God: one spin that always wins, and always gets a roll of 4 to 10 dice
            mode("hand", 30.0, [
                Distribution(criteria="wincap", quota=0.002, win_criteria=self.wincap, conditions={
                    **plain, "roll": ROLLS["CAP"], "force_wincap": True, "special": True,
                    "reel_weights": {self.basegame_type: {"HCAP": 1}, self.freegame_type: {"FR0": 1}}}),
                Distribution(criteria="basegame", quota=0.998, conditions={**plain, "reel_weights": hand, "special": True, "no_zero": True, "roll": ROLLS["HAND"]}),
            ], feature=False, buy=True),
            mode("bonus", 100.0, [wincap(0.002, 4), bonus("freegame", 0.998, 4)], feature=False, buy=True),
            mode("super", 300.0, [wincap(0.002, 5), bonus("super", 0.998, 5)], feature=False, buy=True),
        ]
