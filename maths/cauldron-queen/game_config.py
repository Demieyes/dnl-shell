"""Cauldron Queen: 5x4, 10 paylines, potion wilds with multipliers that add up along a line, the Cauldron that brings
every potion up to the highest one, and a two-part bonus (Brewing, then Pouring), on the DNL nine-feature ladder.

Studio design, Dec 2026 (Dylan: "a different theme but the gameplay style" of a collect-then-pay wild bonus). Code and
numbers are our own.
"""

import os
from src.config.config import Config
from src.config.distributions import Distribution
from src.config.betmode import BetMode

# Potion multiplier tables (a potion in a winning line adds its multiplier to the line's)
BASE_MULTS = {2: 40, 3: 25, 4: 15, 5: 10, 8: 6, 10: 3, 12: 1}
BREW_MULTS = {2: 30, 3: 25, 4: 18, 5: 12, 8: 8, 10: 5, 12: 2}
RICH_MULTS = {3: 15, 5: 25, 8: 25, 10: 20, 12: 15}
CAP_MULTS = {12: 1, 15: 1, 20: 1}  # the forced max-win bonus
CAP_SPIN_MULTS = {20: 1, 25: 1}  # the forced max-win feature spin: every reel full of strong potions
# what an ingredient adds to each potion next to it
BOOSTS = {1: 60, 2: 30, 3: 10}

# The three bonus tiers, by number of bonus symbols: how many Brewing spins, the chance a potion lands in an empty spot
# on each, the potions it starts with, the chance of an ingredient in an empty spot, and of a Cauldron on a spin.
BONUS_TIERS = {
    3: {"name": "freegame", "brew": 5, "potion": 0.030, "start": 1, "ingredient": 0.012, "cauldron": 0.10, "mults": BREW_MULTS},
    4: {"name": "super", "brew": 6, "potion": 0.040, "start": 1, "ingredient": 0.016, "cauldron": 0.14, "mults": BREW_MULTS},
    5: {"name": "royal", "brew": 7, "potion": 0.040, "start": 2, "ingredient": 0.020, "cauldron": 0.18, "mults": RICH_MULTS},
}
POUR_SPINS = 3  # Pouring spins every bonus starts with; ingredients with no potion beside them add one each
MAX_POUR = 10
MAX_POTIONS = 15

# One-spin features: these reels (0-based) fill with potions, sometimes one more, and a Cauldron chance.
FEATURE_SPINS = {
    "attack": {"reels": [1, 2], "extra_reel": 3, "extra_chance": 0.25, "cauldron": 0.25, "strip": "FR0"},
    "spins": {"reels": [1, 2, 3], "extra_reel": 4, "extra_chance": 0.20, "cauldron": 0.30, "strip": "FR0"},
    # Max feature (like Max Husband): a chance at max win; the other spins pay a high-symbol spin with potions
    "maxh": {"reels": [1, 2], "extra_reel": 3, "extra_chance": 0.45, "cauldron": 0.15, "strip": "HR0"},
}

PAYLINES = {
    1: [0, 0, 0, 0, 0],
    2: [1, 1, 1, 1, 1],
    3: [2, 2, 2, 2, 2],
    4: [3, 3, 3, 3, 3],
    5: [0, 1, 2, 1, 0],
    6: [3, 2, 1, 2, 3],
    7: [1, 0, 0, 0, 1],
    8: [2, 3, 3, 3, 2],
    9: [1, 2, 3, 2, 1],
    10: [2, 1, 0, 1, 2],
}


class GameConfig(Config):
    """Cauldron Queen configuration."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        super().__init__()
        self.game_id = "dnl_cauldron_queen"
        self.provider_number = 0
        self.working_name = "Cauldron Queen"
        self.wincap = 50000
        self.win_type = "lines"
        self.rtp = 0.967
        self.construct_paths()

        self.num_reels = 5
        self.num_rows = [4] * self.num_reels

        # Pay per line win, x the bet (10 lines). Stake Engine only accepts payouts in steps of 0.1x.
        pays = {
            "W": (5.0, 12.5, 50.0),
            "H1": (2.5, 6.0, 25.0),
            "H2": (2.0, 5.0, 18.0),
            "H3": (1.5, 4.0, 12.5),
            "H4": (1.2, 3.0, 10.0),
            "L1": (0.8, 1.5, 5.0),
            "L2": (0.7, 1.5, 4.0),
            "L3": (0.5, 1.2, 3.0),
            "L4": (0.5, 1.0, 2.5),
            "L5": (0.3, 0.8, 2.0),
        }
        self.paytable = {(kind, sym): pay[kind - 3] for sym, pay in pays.items() for kind in (3, 4, 5)}
        self.paylines = PAYLINES

        self.include_padding = True
        # X: an empty shelf spot (Brewing only), C: the Cauldron, I: an ingredient (Brewing only)
        self.special_symbols = {"wild": ["W"], "scatter": ["S"], "multiplier": ["W"], "cauldron": ["C"], "ingredient": ["I"], "blank": ["X"]}

        self.bonus_tiers = BONUS_TIERS
        self.pour_spins = POUR_SPINS
        self.max_pour = MAX_POUR
        self.max_potions = MAX_POTIONS
        self.boosts = BOOSTS
        # the least the 5-symbol bonus pays, in bets (gamestate.run_spin)
        self.royal_floor = 1000
        self.feature_spins = FEATURE_SPINS
        self.freespin_triggers = {
            self.basegame_type: {3: POUR_SPINS, 4: POUR_SPINS, 5: POUR_SPINS},
            self.freegame_type: {3: 0},
        }
        self.anticipation_triggers = {self.basegame_type: 2, self.freegame_type: 99}

        self.reels = {name: self.read_reels_csv(os.path.join(self.reels_path, f"{name}.csv")) for name in ("BR0", "FR0", "HR0")}
        self.padding_reels[self.basegame_type] = self.reels["BR0"]
        self.padding_reels[self.freegame_type] = self.reels["FR0"]

        base_reels = {self.basegame_type: {"BR0": 1}, self.freegame_type: {"FR0": 1}}
        plain = {"reel_weights": base_reels, "force_wincap": False, "force_freegame": False, "mult_values": BASE_MULTS}

        def bonus(criteria, quota, scatters, **extra):
            return Distribution(
                criteria=criteria,
                quota=quota,
                conditions={
                    "reel_weights": base_reels,
                    "force_wincap": False,
                    "force_freegame": True,
                    "scatter_triggers": {scatters: 1},
                    "mult_values": BASE_MULTS,
                    **extra,
                },
            )

        def wincap(quota):
            # the 5-symbol bonus brewed rich: how every bonus mode reaches 50,000x
            return Distribution(
                criteria="wincap",
                quota=quota,
                win_criteria=self.wincap,
                conditions={
                    "reel_weights": {self.basegame_type: {"BR0": 1}, self.freegame_type: {"HR0": 1}},
                    "force_wincap": True,
                    "force_freegame": True,
                    "scatter_triggers": {5: 1},
                    "mult_values": BASE_MULTS,
                    "brew_mults": CAP_MULTS,
                    "brew_potion": 0.28,
                    "brew_cauldron": 0.6,
                },
            )

        zero = Distribution(criteria="0", quota=0.3, win_criteria=0.0, conditions=plain)
        basegame = Distribution(criteria="basegame", quota=0.5, conditions=plain)

        def spin_mode(name, cost, mults, cap_quota=0.002):
            strip = FEATURE_SPINS[name]["strip"]
            reels = {self.basegame_type: {strip: 1}, self.freegame_type: {"FR0": 1}}
            return BetMode(
                name=name,
                cost=cost,
                rtp=self.rtp,
                max_win=self.wincap,
                auto_close_disabled=False,
                is_feature=False,
                is_buybonus=True,
                distributions=[
                    Distribution(
                        criteria="wincap",
                        quota=cap_quota,
                        win_criteria=self.wincap,
                        conditions={
                            "reel_weights": {self.basegame_type: {"HR0": 1}, self.freegame_type: {"FR0": 1}},
                            "force_wincap": True,
                            "force_freegame": False,
                            "mult_values": {1: 1},
                            "potion_mults": CAP_SPIN_MULTS,
                            "all_reels": True,
                        },
                    ),
                    Distribution(
                        criteria="basegame",
                        quota=1 - cap_quota,
                        conditions={
                            "reel_weights": reels,
                            "force_wincap": False,
                            "force_freegame": False,
                            "mult_values": {1: 1},
                            "potion_mults": mults,
                        },
                    ),
                ],
            )

        def mode(name, cost, distributions, feature=True, buy=False):
            return BetMode(
                name=name,
                cost=cost,
                rtp=self.rtp,
                max_win=self.wincap,
                auto_close_disabled=False,
                is_feature=feature,
                is_buybonus=buy,
                distributions=distributions,
            )

        self.bet_modes = [
            mode("base", 1.0, [wincap(0.001), bonus("royal", 0.01, 5), bonus("super", 0.03, 4), bonus("freegame", 0.1, 3), zero, basegame]),
            # ladder slots 1-3: chance features
            mode("boost", 3.0, [wincap(0.001), bonus("royal", 0.01, 5), bonus("super", 0.04, 4), bonus("freegame", 0.2, 3), zero, basegame]),
            mode("blood", 6.0, [wincap(0.001), bonus("royal", 0.05, 5), bonus("super", 0.25, 4), zero, basegame]),
            mode("crown", 20.0, [wincap(0.002), bonus("royal", 0.3, 5), zero, basegame]),
            # ladder slots 4-6: feature spins
            spin_mode("attack", 250.0, {3: 25, 4: 25, 5: 25, 8: 15, 10: 10}),
            spin_mode("spins", 1000.0, {4: 20, 5: 30, 8: 25, 10: 17, 12: 8}),
            spin_mode("maxh", 2000.0, {2: 30, 3: 40, 5: 30}, cap_quota=0.05),
            # ladder slots 7-8: bonus buys
            mode("swarm", 100.0, [wincap(0.002), bonus("freegame", 0.998, 3)], feature=False, buy=True),
            mode("super", 300.0, [wincap(0.002), bonus("super", 0.998, 4)], feature=False, buy=True),
            # ladder slot 9: mystery buy, always one of the three bonuses
            mode("mystery", 500.0, [wincap(0.002), bonus("royal", 0.35, 5), bonus("super", 0.35, 4), bonus("freegame", 0.296, 3)], feature=False, buy=True),
        ]
