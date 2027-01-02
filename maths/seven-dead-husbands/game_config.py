"""Seven Dead Husbands: 6x4, 4,096 ways. A husband is a wild with a multiplier; in the bonus every husband stays."""

import os
from src.config.config import Config
from src.config.distributions import Distribution
from src.config.betmode import BetMode

# What a husband's multiplier can be (parts), by where he turns up
MULTS = {
    "base": {2: 540, 3: 250, 5: 130, 10: 52, 25: 20, 50: 6, 100: 2},
    "bonus": {2: 680, 3: 215, 5: 78, 10: 19, 25: 5, 50: 2, 100: 1},
    "attack": {2: 430, 3: 280, 5: 180, 10: 75, 25: 25, 50: 8, 100: 2},
    "spins": {5: 560, 10: 290, 25: 100, 50: 35, 100: 15},
}
# The two one-spin options: how many husbands she makes, one to a reel from the left
TOASTS = {"attack": {"count": {2: 74, 3: 26}, "spread": True}, "spins": {"count": {5: 1}, "spread": True}}
# The three bonuses, by number of coffins: free spins, husbands seated on the first, and how many more arrive on each later spin (parts)
BONUS_TIERS = {
    3: {"name": "swarm", "spins": 10, "seated": 1, "arrivals": {0: 76, 1: 21, 2: 3}},
    4: {"name": "super", "spins": 10, "seated": 3, "arrivals": {0: 80, 1: 18, 2: 2}},
    5: {"name": "royal", "spins": 12, "seated": 5, "arrivals": {0: 82, 1: 18}},
}


class GameConfig(Config):
    """Seven Dead Husbands configuration."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        super().__init__()
        self.game_id = "dnl_seven_husbands"
        self.provider_number = 0
        self.working_name = "Seven Dead Husbands"
        self.wincap = 25000
        self.win_type = "ways"
        self.rtp = 0.965
        self.construct_paths()
        self.num_reels = 6
        self.num_rows = [4] * self.num_reels
        # Pay per way, x bet (steps of 0.1). H1 emerald ring, H2 poison, H3 martini, H4 pocket watch; L1 pearls, L2 rose, L3 cigar, L4 letter.
        pays = {
            "H1": (0.3, 0.5, 0.7, 1.0),
            "H2": (0.2, 0.3, 0.5, 0.7),
            "H3": (0.1, 0.2, 0.4, 0.5),
            "H4": (0.1, 0.2, 0.3, 0.4),
            "L1": (0.1, 0.1, 0.2, 0.3),
            "L2": (0.1, 0.1, 0.2, 0.3),
            "L3": (0.1, 0.1, 0.1, 0.2),
            "L4": (0.1, 0.1, 0.1, 0.2),
        }
        self.paytable = {(kind, sym): pay[kind - 3] for sym, pay in pays.items() for kind in (3, 4, 5, 6)}
        self.include_padding = True
        self.special_symbols = {"wild": ["W"], "scatter": ["S"], "multiplier": []}
        self.mults, self.toasts, self.bonus_tiers = MULTS, TOASTS, BONUS_TIERS
        self.toast_chance, self.toast_count = 0.05, {1: 60, 2: 32, 3: 8}
        self.cap_mults, self.cap_arrivals = {10: 3, 25: 4, 50: 3, 100: 1}, {0: 20, 1: 50, 2: 30}
        self.royal_floor = 1000
        self.freespin_triggers = {self.basegame_type: {**{n: t["spins"] for n, t in BONUS_TIERS.items()}, 6: 12}, self.freegame_type: {3: 0}}
        self.anticipation_triggers = {self.basegame_type: 99, self.freegame_type: 99}  # no slow reels in this studio's new games
        self.reels = {name: self.read_reels_csv(os.path.join(self.reels_path, f"{name}.csv")) for name in ("BR0", "FR0", "SR0", "CR0")}
        self.padding_reels[self.basegame_type] = self.reels["BR0"]
        self.padding_reels[self.freegame_type] = self.reels["FR0"]

        normal = {self.basegame_type: {"BR0": 1}, self.freegame_type: {"FR0": 1}}
        plain = {"reel_weights": normal, "force_wincap": False, "force_freegame": False}

        def bonus(criteria, quota, coffins):
            return Distribution(criteria=criteria, quota=quota, conditions={"reel_weights": normal, "force_wincap": False, "force_freegame": True, "scatter_triggers": {coffins: 1}})

        def wincap(quota, coffins=4):  # (a bought Funeral stays a Funeral on its max win too: 3 coffins, 1 husband)
            return Distribution(criteria="wincap", quota=quota, win_criteria=self.wincap, conditions={
                "reel_weights": {self.basegame_type: {"BR0": 1}, self.freegame_type: {"CR0": 1}}, "force_wincap": True, "force_freegame": True, "scatter_triggers": {coffins: 1}})

        def one_spin(quota):
            return [Distribution(criteria="wincap", quota=quota, win_criteria=self.wincap, conditions={
                        "reel_weights": {self.basegame_type: {"CR0": 1}, self.freegame_type: {"FR0": 1}}, "force_freegame": False, "force_wincap": True}),
                    Distribution(criteria="special", quota=1 - quota, conditions={"reel_weights": {self.basegame_type: {"SR0": 1}, self.freegame_type: {"FR0": 1}}, "force_freegame": False, "force_wincap": False})]

        zero = Distribution(criteria="0", quota=0.3, win_criteria=0.0, conditions=plain)
        basegame = Distribution(criteria="basegame", quota=0.5, conditions=plain)

        def mode(name, cost, distributions, feature=True, buy=False):
            return BetMode(name=name, cost=cost, rtp=self.rtp, max_win=self.wincap, auto_close_disabled=False, is_feature=feature, is_buybonus=buy, distributions=distributions)

        self.bet_modes = [
            mode("base", 1.0, [wincap(0.001), bonus("royal", 0.01, 5), bonus("super", 0.03, 4), bonus("freegame", 0.12, 3), zero, basegame]),
            mode("boost", 3.0, [wincap(0.001), bonus("royal", 0.01, 5), bonus("super", 0.04, 4), bonus("freegame", 0.2, 3), zero, basegame]),
            mode("attack", 20.0, one_spin(0.001)),
            mode("swarm", 100.0, [wincap(0.002, 3), bonus("freegame", 0.998, 3)], feature=False, buy=True),
            mode("mystery", 200.0, [wincap(0.002), bonus("royal", 0.05, 5), bonus("super", 0.35, 4), bonus("freegame", 0.598, 3)], feature=False, buy=True),
            mode("super", 300.0, [wincap(0.002), bonus("super", 0.998, 4)], feature=False, buy=True),
            mode("spins", 500.0, one_spin(0.002)),
        ]
