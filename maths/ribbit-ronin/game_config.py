"""Ribbit Ronin: 6x5, 15,625 ways. The Cut: the frog slashes a straight line across the board and every symbol on the line turns
into the same symbol. In the free spins he cuts on every spin. The Golden Cut (Dylan, 1 Jan 2027: "can you add in a slice that adds multis too?"):
one cut of a spin may be golden, and then some of the symbols on it carry a multiplier. They multiply each other, and the total multiplies all
the spin wins. The DNL nine-feature ladder, ten modes."""

import os
from src.config.config import Config
from src.config.distributions import Distribution
from src.config.betmode import BetMode

# What the cut symbols turn into (parts), by where the cut is made.
LOWS = {"L1": 15, "L2": 18, "L3": 21, "L4": 22, "L5": 24}
TURNS = {
    "base": {"H1": 1, "H2": 2, "H3": 4, "H4": 6, **LOWS},
    "bonus": {"H1": 1.2, "H2": 3, "H3": 5, "H4": 7, **LOWS},
    "free": {"H1": 0.5, "H2": 1.5, "H3": 3, "H4": 5, "L1": 12, "L2": 15, "L3": 22, "L4": 24, "L5": 26},
    "high": {"H1": 10, "H2": 20, "H3": 32, "H4": 38},
}
# A regular spin with a cut: how many.
BASE_CUTS = {1: 96, 2: 4}

# The Golden Cut: how many of its symbols carry a multiplier (never two on one reel), and what each one is.
MULTIS = {"count": {1: 50, 2: 29, 3: 14, 4: 5, 5: 1.6, 6: 0.4}, "value": {2: 56, 3: 27, 5: 13, 10: 4}}
# In the free spins a golden cut is added to the bonus's own multiplier, which stays and multiplies every win until they end (Dylan, 1 Jan 2027: the
# bonus "feels a bit off"; each spin started from nothing). So a golden cut comes more often there, and is smaller.
BONUS_MULTIS = {"count": {1: 74, 2: 22, 3: 4}, "value": {2: 64, 3: 25, 5: 9, 10: 2}}
# The chance that the last cut of a spin is golden. (Main game: a group of its own, "gold", weighed in weigh.py.)
GOLDEN = {"swarm": 0.11, "super": 0.13, "royal": 0.11, "attack": 0.14, "spins": 0.12, "maxh": 0.10}

# The three bonus sizes, by number of bonus symbols: free spins, and how many cuts he makes on each of them.
BONUS_TIERS = {
    3: {"name": "swarm", "spins": 10, "cuts": {1: 94.5, 2: 5.2, 3: 0.3}},
    4: {"name": "super", "spins": 12, "cuts": {1: 82, 2: 16.6, 3: 1.3, 4: 0.1}},
    5: {"name": "royal", "spins": 15, "cuts": {2: 95.5, 3: 4.3, 4: 0.2}},
}
# The one-spin features.
FEATURE_SPINS = {
    "attack": {"cuts": {3: 85, 4: 15}, "turns": "bonus", "strip": "FR0"},
    "spins": {"cuts": {5: 1}, "turns": "bonus", "strip": "FR0"},
    "maxh": {"cuts": {3: 50, 4: 50}, "turns": "high", "strip": "HR0"},
}


class GameConfig(Config):
    """Ribbit Ronin configuration."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        super().__init__()
        self.game_id = "dnl_ribbit_ronin"
        self.provider_number = 0
        self.working_name = "Ribbit Ronin"
        self.wincap = 50000
        self.win_type = "ways"
        self.rtp = 0.967
        self.construct_paths()

        self.num_reels = 6
        self.num_rows = [5] * self.num_reels

        # Pay per way, x bet. H1 helmet, H2 katana, H3 war fan, H4 sake gourd; L1 paper fox, L2 crane, L3 carp, L4 rabbit, L5 turtle.
        # Engine only accepts payouts in steps of 0.1x, so every pay is a multiple of 0.1.
        # A board full of helmets is 15,625 ways x 3.2 = 50,000x, the most the game pays.
        pays = {
            "H1": (0.2, 0.5, 1.2, 3.2),
            "H2": (0.2, 0.4, 0.8, 1.6),
            "H3": (0.1, 0.3, 0.5, 0.9),
            "H4": (0.1, 0.2, 0.3, 0.6),
            "L1": (None, 0.2, 0.2, 0.3),
            "L2": (None, 0.1, 0.2, 0.3),
            "L3": (None, 0.1, 0.1, 0.2),
            "L4": (None, 0.1, 0.1, 0.2),
            "L5": (None, 0.1, 0.1, 0.2),
        }
        self.paytable = {(kind, sym): pay[kind - 3] for sym, pay in pays.items() for kind in (3, 4, 5, 6) if pay[kind - 3] is not None}

        self.include_padding = True
        self.special_symbols = {"wild": ["W"], "scatter": ["S"], "multiplier": []}

        self.turns = TURNS
        self.base_cuts = BASE_CUTS
        self.bonus_tiers = BONUS_TIERS
        self.feature_spins = FEATURE_SPINS
        self.multis = MULTIS
        self.bonus_multis = BONUS_MULTIS
        self.least = {"cut": 1.0, "gold": 3.0}  # a main-game cut that pays less is drawn again: a big swing is never for nothing
        self.golden = GOLDEN
        self.royal_floor = 1000  # the least the five-symbol bonus pays, in bets (gamestate.run_spin)
        self.freespin_triggers = {
            self.basegame_type: {**{count: tier["spins"] for count, tier in BONUS_TIERS.items()}, 6: BONUS_TIERS[5]["spins"]},
            self.freegame_type: {3: 0},
        }
        self.anticipation_triggers = {self.basegame_type: 2, self.freegame_type: 99}

        self.reels = {name: self.read_reels_csv(os.path.join(self.reels_path, f"{name}.csv")) for name in ("BR0", "FR0", "FG0", "HR0")}
        # what the reels show while they spin
        self.padding_reels[self.basegame_type] = self.reels["BR0"]
        self.padding_reels[self.freegame_type] = self.reels["FG0"]

        reels = {self.basegame_type: {"BR0": 1}, self.freegame_type: {"FG0": 1}}

        def group(criteria, quota, win=None, **conditions):
            extra = {} if win is None else {"win_criteria": win}
            return Distribution(criteria=criteria, quota=quota, **extra,
                                conditions={"reel_weights": reels, "force_wincap": False, "force_freegame": False, "cut": False, "gold": False, **conditions})

        def bonus(criteria, quota, scatters):
            return group(criteria, quota, force_freegame=True, scatter_triggers={scatters: 1})

        def wincap(quota):
            # a bonus in which one free spin is cut five times, every cell, into helmets
            return group("wincap", quota, win=self.wincap, force_wincap=True, force_freegame=True, scatter_triggers={5: 1})

        zero, plain, cut, gold = group("0", 0.12, win=0.0), group("basegame", 0.33), group("cut", 0.2, cut=True), group("gold", 0.2, cut=True, gold=True)

        def mode(name, cost, distributions, feature=True, buy=False):
            return BetMode(name=name, cost=cost, rtp=self.rtp, max_win=self.wincap, auto_close_disabled=False,
                           is_feature=feature, is_buybonus=buy, distributions=distributions)

        def spin_mode(name, cost):
            strips = {self.basegame_type: {FEATURE_SPINS[name]["strip"]: 1}, self.freegame_type: {"FG0": 1}}
            return mode(name, cost, [group("wincap", 0.001, win=self.wincap, force_wincap=True, reel_weights=strips),
                                     group("special", 0.999, reel_weights=strips)], feature=False, buy=True)

        self.bet_modes = [
            mode("base", 1.0, [wincap(0.001), bonus("royal", 0.02, 5), bonus("super", 0.05, 4), bonus("freegame", 0.1, 3), cut, gold, zero, plain]),
            # ladder slots 1-3: chance features
            mode("boost", 3.0, [wincap(0.001), bonus("royal", 0.03, 5), bonus("super", 0.07, 4), bonus("freegame", 0.2, 3), cut, gold, zero, plain]),
            mode("blood", 6.0, [wincap(0.001), bonus("royal", 0.05, 5), bonus("super", 0.25, 4), cut, gold, zero, plain]),
            mode("crown", 20.0, [wincap(0.002), bonus("royal", 0.3, 5), cut, gold, zero, plain]),
            # ladder slots 4-6: one-spin features
            spin_mode("attack", 250.0),
            spin_mode("spins", 1000.0),
            spin_mode("maxh", 2000.0),
            # ladder slots 7-8: bonus buys
            mode("swarm", 100.0, [wincap(0.002), bonus("freegame", 0.998, 3)], feature=False, buy=True),
            mode("super", 300.0, [wincap(0.002), bonus("super", 0.998, 4)], feature=False, buy=True),
            # ladder slot 9: always one of the three bonuses
            mode("mystery", 500.0, [wincap(0.002), bonus("royal", 0.35, 5), bonus("super", 0.35, 4), bonus("freegame", 0.296, 3)], feature=False, buy=True),
        ]
