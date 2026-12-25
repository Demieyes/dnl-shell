"""Captain Squawk: 5x4, 1,024 ways, Squawk's Grab (gold coins with values, collected by the parrot), the DNL nine-feature ladder."""

import os
from src.config.config import Config
from src.config.distributions import Distribution
from src.config.betmode import BetMode

# Gold coin values, x bet. A coin that lands shows its value; a parrot grabs every coin on the board.
# Every value is a multiple of 0.1, as Stake Engine requires of every payout.
COINS_BASE = {0.2: 300, 0.5: 260, 1: 200, 2: 110, 3: 60, 5: 35, 10: 15, 15: 8, 25: 4, 50: 1}
COINS_BONUS = {0.5: 220, 1: 260, 2: 200, 3: 120, 5: 90, 10: 50, 15: 25, 25: 15, 50: 6, 100: 2}
COINS_RICH = {10: 150, 15: 150, 25: 200, 50: 150, 100: 60, 250: 15, 500: 2}
# the feature spins' max-win route: every free cell gets a coin from this table
COINS_TOP = {500: 1, 1000: 2, 2500: 1}
# Squawk's Call plain spins (richer, so less of the mode's return sits in its top bonus)
COINS_CALL = {0.5: 200, 1: 250, 2: 200, 3: 120, 5: 90, 10: 50, 15: 25, 25: 15, 50: 6}
COINS_CAP = {100: 3, 250: 3, 500: 2, 1000: 1}

# Squawk's grab levels in the free spins: every `per_level` parrots the grab goes up one level.
GRAB_LEVELS = [1, 2, 3, 5, 10]
PER_LEVEL = 3

# The three bonus tiers, by number of bonus symbols (treasure chests). `level` is the grab level the
# free spins start on (0 = x1). `seed` coins start on the board. Coins that land stay where they are
# until the free spins end; every parrot that lands grabs all of them, times the grab level.
BONUS_TIERS = {
    3: {"name": "freegame", "spins": 10, "level": 0, "seed": 2},
    4: {"name": "super", "spins": 12, "level": 1, "seed": 6},
    5: {"name": "royal", "spins": 15, "level": 2, "seed": 4},
}

# One-spin features: parrots guaranteed on these reels (0-based), and how many coins are guaranteed.
FEATURE_SPINS = {
    "attack": {"parrots": [4], "coins": (5, 8), "strip": "FR0"},
    "spins": {"parrots": [0, 4], "coins": (5, 8), "strip": "FR0"},
    # Max Squawk (Dec 2026, like Max Husband): a chance at max win; the other spins pay a high-symbol spin with one parrot
    "maxh": {"parrots": [4], "coins": (4, 7), "strip": "HR0"},
}


class GameConfig(Config):
    """Captain Squawk configuration."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        super().__init__()
        self.game_id = "dnl_captain_squawk"
        self.provider_number = 0
        self.working_name = "Captain Squawk"
        self.wincap = 25000  # Dylan, 24 Dec 2026: down from 50,000x
        self.win_type = "ways"
        self.rtp = 0.967
        self.construct_paths()

        self.num_reels = 5
        self.num_rows = [4] * self.num_reels

        # Pay per way, x bet. H1 treasure map, H2 spyglass, H3 rum barrel, H4 cutlass; L1 A ... L5 10.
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
        # W wild (the Jolly Roger), S bonus (treasure chest), C gold coin (carries a prize), P Squawk the parrot
        self.special_symbols = {"wild": ["W"], "scatter": ["S"], "prize": ["C"], "collector": ["P"]}

        self.bonus_tiers = BONUS_TIERS
        self.grab_levels = GRAB_LEVELS
        self.per_level = PER_LEVEL
        # the least a Squawk's Fortune (5 bonus symbols) pays, in bets (gamestate.run_spin)
        self.royal_floor = 1000
        self.feature_spins = FEATURE_SPINS
        self.freespin_triggers = {
            self.basegame_type: {count: tier["spins"] for count, tier in BONUS_TIERS.items()},
            self.freegame_type: {3: 0},
        }
        self.anticipation_triggers = {self.basegame_type: 2, self.freegame_type: 99}

        self.reels = {name: self.read_reels_csv(os.path.join(self.reels_path, f"{name}.csv")) for name in ("BR0", "BR1", "FR0", "HR0", "CR0")}
        self.padding_reels[self.basegame_type] = self.reels["BR0"]
        self.padding_reels[self.freegame_type] = self.reels["FR0"]

        base_reels = {self.basegame_type: {"BR0": 1}, self.freegame_type: {"FR0": 1}}
        plain = {"reel_weights": base_reels, "force_wincap": False, "force_freegame": False, "coin_values": COINS_BASE}

        def bonus(criteria, quota, scatters, **extra):
            return Distribution(
                criteria=criteria,
                quota=quota,
                conditions={
                    "reel_weights": base_reels,
                    "force_wincap": False,
                    "force_freegame": True,
                    "scatter_triggers": {scatters: 1},
                    "coin_values": COINS_BASE,
                    "bonus_coins": COINS_BONUS,
                    **extra,
                },
            )

        def wincap(quota):
            # the top bonus with rich coins and parrots landing often: how every mode reaches the 25,000x max win
            return Distribution(
                criteria="wincap",
                quota=quota,
                win_criteria=self.wincap,
                conditions={
                    "reel_weights": {self.basegame_type: {"BR0": 1}, self.freegame_type: {"CR0": 1}},
                    "force_wincap": True,
                    "force_freegame": True,
                    "scatter_triggers": {5: 1},
                    "coin_values": COINS_BASE,
                    "bonus_coins": COINS_CAP,
                },
            )

        zero = Distribution(criteria="0", quota=0.3, win_criteria=0.0, conditions=plain)
        basegame = Distribution(criteria="basegame", quota=0.5, conditions=plain)
        call = {**plain, "reel_weights": {self.basegame_type: {"BR1": 1}, self.freegame_type: {"FR0": 1}}, "coin_values": COINS_CALL}
        call_zero = Distribution(criteria="0", quota=0.3, win_criteria=0.0, conditions=call)
        call_basegame = Distribution(criteria="basegame", quota=0.5, conditions=call)

        def spin_mode(name, cost, coins, cap_quota=0.002):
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
                            "coin_values": COINS_TOP,
                            "all_parrots": True,
                        },
                    ),
                    Distribution(
                        criteria="basegame",
                        quota=1 - cap_quota,
                        conditions={
                            "reel_weights": reels,
                            "force_wincap": False,
                            "force_freegame": False,
                            "coin_values": coins,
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
            mode("crown", 20.0, [wincap(0.002), bonus("royal", 0.3, 5), call_zero, call_basegame]),
            # ladder slots 4-6: feature spins
            spin_mode("attack", 250.0, COINS_RICH),
            spin_mode("spins", 1000.0, {25: 100, 50: 150, 100: 150, 250: 60, 500: 10}),
            spin_mode("maxh", 2000.0, {20: 100, 50: 200, 100: 150, 250: 40, 500: 5}, cap_quota=0.05),
            # ladder slots 7-8: bonus buys
            mode("swarm", 100.0, [wincap(0.002), bonus("freegame", 0.998, 3)], feature=False, buy=True),
            mode("super", 300.0, [wincap(0.002), bonus("super", 0.998, 4)], feature=False, buy=True),
            # ladder slot 9: mystery spin, always one of the three bonuses
            mode("mystery", 500.0, [wincap(0.002), bonus("royal", 0.35, 5), bonus("super", 0.35, 4), bonus("freegame", 0.296, 3)], feature=False, buy=True),
        ]
