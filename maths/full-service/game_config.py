"""Full Service: 5x4, 1,024 ways, Pressure Wash (a washer turns its whole reel wild with a multiplier), six modes."""

import os
from src.config.config import Config
from src.config.distributions import Distribution
from src.config.betmode import BetMode

# What a washed reel's multiplier can be, and how often each comes up (parts). In the bonus nothing below the gauge comes up.
MULTS = {2: 700, 3: 210, 5: 65, 10: 18, 20: 5, 50: 1.5, 100: 0.5}
# The special spins: how many reels she is sure to wash, which reels those are (parts; reel 0 never has a washer), and what each
# multiplier comes to there: nothing under the first one listed.
SPECIALS = {
    "double": {"reels": {(1, 2): 62, (1, 3): 22, (2, 3): 10, (1, 4): 6}, "mults": {3: 420, 5: 300, 10: 160, 20: 80, 50: 28, 100: 12}},
    "triple": {"reels": {(1, 2, 3): 70, (1, 2, 4): 20, (1, 3, 4): 10}, "mults": {2: 550, 3: 260, 5: 110, 10: 46, 20: 20, 50: 10, 100: 4}},
}
# The pressure gauge: the least multiplier a wash can give, by its step. Every wash in the bonus turns it up one step,
# so every third wash raises the least multiplier: 2x, 3x, 5x, 10x, 20x.
GAUGE = [2, 2, 2, 3, 3, 3, 5, 5, 5, 10, 10, 10, 20]

# The three bonus sizes, by number of tickets: free spins and the gauge's step at the start.
BONUS_TIERS = {
    3: {"name": "swarm", "spins": 10, "start": 0},
    4: {"name": "super", "spins": 10, "start": 6},
    5: {"name": "royal", "spins": 12, "start": 9},
}


class GameConfig(Config):
    """Full Service configuration."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        super().__init__()
        self.game_id = "dnl_full_service"
        self.provider_number = 0
        self.working_name = "Full Service"
        self.wincap = 25000
        self.win_type = "ways"
        self.rtp = 0.967
        self.construct_paths()

        self.num_reels = 5
        self.num_rows = [4] * self.num_reels

        # Pay per way, x bet. H1 sports car, H2 chrome engine, H3 racing helmet, H4 diamond key ring;
        # L1 heart sunglasses, L2 fuzzy dice, L3 motor oil, L4 air freshener, L5 sponge.
        # Engine only accepts payouts in steps of 0.1x, so every pay is a multiple of 0.1.
        pays = {
            "H1": (0.6, 0.8, 1.0),
            "H2": (0.4, 0.6, 0.8),
            "H3": (0.3, 0.5, 0.6),
            "H4": (0.3, 0.4, 0.5),
            "L1": (0.2, 0.2, 0.3),
            "L2": (0.2, 0.2, 0.3),
            "L3": (0.2, 0.2, 0.3),
            "L4": (0.1, 0.2, 0.2),
            "L5": (0.1, 0.2, 0.2),
        }
        self.paytable = {(kind, sym): pay[kind - 3] for sym, pay in pays.items() for kind in (3, 4, 5)}

        self.include_padding = True
        self.special_symbols = {"wild": ["W"], "scatter": ["S"], "multiplier": []}

        self.wash_mults = MULTS
        self.specials = SPECIALS
        self.gauge = GAUGE
        self.bonus_tiers = BONUS_TIERS
        self.royal_floor = 1000  # the least the five-ticket bonus pays, in bets (gamestate.run_spin)
        self.freespin_triggers = {
            self.basegame_type: {count: tier["spins"] for count, tier in BONUS_TIERS.items()},
            self.freegame_type: {3: 0},
        }
        self.anticipation_triggers = {self.basegame_type: 2, self.freegame_type: 99}

        self.reels = {name: self.read_reels_csv(os.path.join(self.reels_path, f"{name}.csv")) for name in ("BR0", "FR0", "CR0", "SR0", "SC0")}
        # what the reels show while they spin
        self.padding_reels[self.basegame_type] = self.reels["BR0"]
        self.padding_reels[self.freegame_type] = self.reels["FR0"]

        base_reels = {self.basegame_type: {"BR0": 1}, self.freegame_type: {"FR0": 1}}
        plain = {"reel_weights": base_reels, "force_wincap": False, "force_freegame": False}

        def bonus(criteria, quota, scatters):
            return Distribution(criteria=criteria, quota=quota, conditions={
                "reel_weights": base_reels, "force_wincap": False, "force_freegame": True, "scatter_triggers": {scatters: 1}})

        def wincap(quota):
            return Distribution(criteria="wincap", quota=quota, win_criteria=self.wincap, conditions={
                "reel_weights": {self.basegame_type: {"BR0": 1}, self.freegame_type: {"CR0": 1}},
                "force_wincap": True, "force_freegame": True, "scatter_triggers": {5: 1}})

        zero = Distribution(criteria="0", quota=0.3, win_criteria=0.0, conditions=plain)
        basegame = Distribution(criteria="basegame", quota=0.5, conditions=plain)

        def mode(name, cost, distributions, feature=True, buy=False):
            return BetMode(name=name, cost=cost, rtp=self.rtp, max_win=self.wincap, auto_close_disabled=False,
                           is_feature=feature, is_buybonus=buy, distributions=distributions)

        # one spin with a set number of washed reels; no tickets on these reels
        spin_reels = {"reel_weights": {self.basegame_type: {"SR0": 1}, self.freegame_type: {"FR0": 1}}, "force_freegame": False}
        def special(quota):
            return [Distribution(criteria="wincap", quota=quota, win_criteria=self.wincap, conditions={
                        "reel_weights": {self.basegame_type: {"SC0": 1}, self.freegame_type: {"FR0": 1}}, "force_freegame": False, "force_wincap": True}),
                    Distribution(criteria="special", quota=1 - quota, conditions={**spin_reels, "force_wincap": False})]

        self.bet_modes = [
            mode("base", 1.0, [wincap(0.001), bonus("royal", 0.01, 5), bonus("super", 0.03, 4), bonus("freegame", 0.1, 3), zero, basegame]),
            # Extra Suds: tickets land far more often, the reels are the same
            mode("boost", 3.0, [wincap(0.001), bonus("royal", 0.01, 5), bonus("super", 0.04, 4), bonus("freegame", 0.2, 3), zero, basegame]),
            # the two bonus buys
            mode("swarm", 100.0, [wincap(0.002), bonus("freegame", 0.998, 3)], feature=False, buy=True),
            mode("super", 300.0, [wincap(0.002), bonus("super", 0.998, 4)], feature=False, buy=True),
            # the two special spins: two reels washed for certain, and three
            mode("double", 250.0, special(0.001)),
            mode("triple", 1000.0, special(0.002)),
        ]
