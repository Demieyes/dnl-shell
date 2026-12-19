"""Wicker Husband: 5x4, 1,024 ways, sticky wicker wilds with multipliers in the bonus, the DNL nine-feature ladder."""

import os
from src.config.config import Config
from src.config.distributions import Distribution
from src.config.betmode import BetMode

# Wild multiplier tables. A wild counts as that many ways on its reel.
BLUE = {2: 60, 3: 40}
SILVER = {2: 55, 3: 35, 5: 10}
MIXED = {2: 50, 3: 30, 5: 12, 10: 6, 15: 2}
RICH = {2: 25, 3: 25, 5: 20, 10: 15, 15: 8, 25: 5, 50: 2}
ROYAL = {3: 20, 5: 25, 10: 25, 15: 15, 25: 10, 50: 5}
CAP = {25: 1, 50: 2, 100: 1}

# The three bonus tiers, by number of bonus symbols.
BONUS_TIERS = {
    3: {"name": "swarm", "spins": 10, "seed": 2, "wild_chance": 0.013, "mults": {1: 55, 2: 35, 3: 10}},
    4: {"name": "super", "spins": 10, "seed": 2, "wild_chance": 0.019, "mults": {1: 40, 2: 40, 3: 20}},
    5: {"name": "royal", "spins": 10, "seed": 2, "wild_chance": 0.016, "mults": {2: 55, 3: 35, 5: 10}},
}

# One-spin features: which reels (0-based) always get a wild, and how rich the wilds are.
FEATURE_SPINS = {
    "attack": {"reels": [1, 2], "extra_reel": 3, "extra_chance": 0.35, "strip": "FR0"},
    "spins": {"reels": [1, 2, 3], "extra_reel": 4, "extra_chance": 0.25, "strip": "FR0"},
    # Max Husband (Dec 2026, like the Bride's Max Bride): a chance at max win; the other spins pay a high-symbol spin
    "maxh": {"reels": [1, 2, 3], "extra_reel": 4, "extra_chance": 0.4, "strip": "HR0"},
}


class GameConfig(Config):
    """Wicker Husband configuration."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        super().__init__()
        self.game_id = "dnl_wicker_husband"
        self.provider_number = 0
        self.working_name = "Wicker Husband"
        self.wincap = 50000
        self.win_type = "ways"
        self.rtp = 0.967
        self.construct_paths()

        self.num_reels = 5
        self.num_rows = [4] * self.num_reels

        # Pay per way, x bet. H1 ring, H2 chalice, H3 top hat, H4 pocket watch; L1 A ... L5 10.
        # Stake Engine only accepts payouts in steps of 0.1x, so every pay is a multiple of 0.1.
        pays = {
            "H1": (0.4, 1.0, 3.0),
            "H2": (0.3, 0.7, 2.0),
            "H3": (0.2, 0.5, 1.5),
            "H4": (0.2, 0.4, 1.0),
            "L1": (0.1, 0.3, 0.6),
            "L2": (0.1, 0.3, 0.6),
            "L3": (0.1, 0.2, 0.5),
            "L4": (0.1, 0.2, 0.4),
            "L5": (0.1, 0.2, 0.4),
        }
        self.paytable = {(kind, sym): pay[kind - 3] for sym, pay in pays.items() for kind in (3, 4, 5)}

        self.include_padding = True
        self.special_symbols = {"wild": ["W"], "scatter": ["S"], "multiplier": ["W"]}

        self.bonus_tiers = BONUS_TIERS
        # the least the 5-symbol bonus pays, in bets (gamestate.run_spin)
        self.royal_floor = 1000
        self.feature_spins = FEATURE_SPINS
        self.max_wild_mult = 100
        self.freespin_triggers = {
            self.basegame_type: {count: tier["spins"] for count, tier in BONUS_TIERS.items()},
            self.freegame_type: {3: 0},
        }
        self.anticipation_triggers = {self.basegame_type: 2, self.freegame_type: 99}

        self.reels = {
            name: self.read_reels_csv(os.path.join(self.reels_path, f"{name}.csv"))
            for name in ("BR0", "FR0", "HR0")
        }

        # what the reels show while they spin
        self.padding_reels[self.basegame_type] = self.reels["BR0"]
        self.padding_reels[self.freegame_type] = self.reels["FR0"]

        base_reels = {self.basegame_type: {"BR0": 1}, self.freegame_type: {"FR0": 1}}
        plain = {"reel_weights": base_reels, "force_wincap": False, "force_freegame": False, "mult_values": {1: 85, 2: 12, 3: 3}}

        def bonus(criteria, quota, scatters, **extra):
            return Distribution(
                criteria=criteria,
                quota=quota,
                conditions={
                    "reel_weights": base_reels,
                    "force_wincap": False,
                    "force_freegame": True,
                    "scatter_triggers": {scatters: 1},
                    "mult_values": {1: 1},
                    **extra,
                },
            )

        def wincap(quota):
            # the 5-symbol bonus with the richest wilds: how every mode reaches 50,000x
            return Distribution(
                criteria="wincap",
                quota=quota,
                win_criteria=self.wincap,
                conditions={
                    "reel_weights": {self.basegame_type: {"BR0": 1}, self.freegame_type: {"HR0": 1}},
                    "force_wincap": True,
                    "force_freegame": True,
                    "scatter_triggers": {5: 1},
                    "mult_values": {1: 1},
                    "wild_mults": CAP,
                    "wild_chance": 0.2,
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
                            "wild_mults": CAP,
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
                            "wild_mults": mults,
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
            spin_mode("attack", 250.0, {2: 10, 3: 25, 5: 35, 10: 22, 15: 8}),
            spin_mode("spins", 1000.0, {2: 18, 3: 30, 5: 30, 10: 18, 15: 4}),
            spin_mode("maxh", 2000.0, {2: 52, 3: 40, 5: 8}, cap_quota=0.05),
            # ladder slots 7-8: bonus buys
            mode("swarm", 100.0, [wincap(0.002), bonus("freegame", 0.998, 3)], feature=False, buy=True),
            mode("super", 300.0, [wincap(0.002), bonus("super", 0.998, 4)], feature=False, buy=True),
            # ladder slot 9: mystery spin, always one of the three bonuses
            mode("mystery", 500.0, [wincap(0.002), bonus("royal", 0.35, 5), bonus("super", 0.35, 4), bonus("freegame", 0.296, 3)], feature=False, buy=True),
        ]
