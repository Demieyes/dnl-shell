"""Cauldron Queen: 6x5, 15,625 ways, five named spells that grow stronger through the bonus, the DNL ladder."""

import os
from src.config.config import Config
from src.config.distributions import Distribution
from src.config.betmode import BetMode

# Her five spells (Dec 24 2026). A spell symbol lands on reels 2 to 6, she casts it, the symbol turns wild. What each does
# at power 1 to 5:
#   M1 Frog Rain    (fewest, most) frogs, each turns a symbol wild
#   M2 Broom Crash  3, 4 or all 5 cells of her row on reels 2 to 6, then a row and 3 more, then 2 whole rows
#   M3 Cat Attack   added to the multiplier of every wild on the board
#   M4 Boil Over    the goo rises 3, 4 or all 5 cells up the reel, then a reel and 3 more, then 2 whole reels
#   M5 Oops!        kinds of low symbol turned into one high symbol
SPELL_POWER = {
    "M1": [(3, 3), (3, 4), (4, 5), (5, 6), (6, 7)],
    "M2": [4, 5, 7, 8, 10],
    "M3": [1, 1, 2, 2, 3],
    "M4": [3, 5, 7, 8, 10],
    "M5": [2, 3, 3, 4, 5],
}
SPELLS = {"M1": 32, "M2": 16, "M3": 16, "M4": 14, "M5": 22}
BASE_SPELL_CHANCE = 0.08

# The three bonus tiers, by number of bonus symbols: the power her first spell has, and how often a spin brings one.
# Every spell she casts makes the next one a step stronger, up to 5. Power never drops during a bonus.
BONUS_TIERS = {
    3: {"name": "swarm", "spins": 8, "power": 1, "chance": 0.33, "mults": {1: 100}},
    4: {"name": "super", "spins": 8, "power": 2, "chance": 0.44, "mults": {1: 100}},
    5: {"name": "royal", "spins": 8, "power": 3, "chance": 0.55, "mults": {1: 100}},
}
CAP = {5: 1, 10: 2, 25: 1}  # the wilds of a max win round

# One-spin features: how many spells, and how often they come at each power.
FEATURE_SPINS = {
    "attack": {"spells": 2, "power": {2: 50, 3: 50}, "strip": "FR0"},
    "spins": {"spells": 2, "power": {4: 100}, "strip": "FR0"},
    "maxh": {"spells": 2, "power": {2: 75, 3: 25}, "strip": "HR0"},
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
        self.win_type = "ways"
        self.rtp = 0.967
        self.construct_paths()

        self.num_reels = 6
        self.num_rows = [5] * self.num_reels

        # Pay per way, x bet, for 3, 4, 5 and 6 reels. Stake Engine takes payouts in steps of 0.1x only. The board is big
        # (15,625 ways) and the spells fill it, so high symbols pay from 3 reels, the lowest from 4.
        pays = {
            "H1": (0.3, 0.4, 0.5, 0.6),
            "H2": (0.2, 0.3, 0.4, 0.5),
            "H3": (0.2, 0.2, 0.3, 0.3),
            "H4": (0.1, 0.2, 0.2, 0.2),
            "L1": (0.1, 0.1, 0.1, 0.1),
            "L2": (0.1, 0.1, 0.1, 0.1),
            "L3": (0, 0.1, 0.1, 0.1),
            "L4": (0, 0.1, 0.1, 0.1),
            "L5": (0, 0.1, 0.1, 0.1),
        }
        self.paytable = {(kind, sym): pay[kind - 3] for sym, pay in pays.items() for kind in (3, 4, 5, 6) if pay[kind - 3]}

        self.include_padding = True
        self.special_symbols = {"wild": ["W"], "scatter": ["S"], "multiplier": ["W"], "spell": list(SPELLS)}
        self.wild_reels = (1, 2, 3, 4, 5)
        self.spells = SPELLS
        self.spell_power = SPELL_POWER
        self.base_spell_chance = BASE_SPELL_CHANCE

        self.bonus_tiers = BONUS_TIERS
        # the least the 5-symbol bonus pays, in bets (gamestate.run_spin)
        self.royal_floor = 1000
        self.feature_spins = FEATURE_SPINS
        self.max_wild_mult = 50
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
        plain = {"reel_weights": base_reels, "force_wincap": False, "force_freegame": False, "mult_values": {1: 74, 2: 18, 3: 8}}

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
            # the 5-symbol bonus at full power with the richest wilds: how every mode reaches 50,000x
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
                    "chance": 1.0,
                    "power": 5,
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
                            "spells": ["M4", "M1", "M3"],
                            "power": 5,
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
            mode("base", 1.0, [wincap(0.001), bonus("royal", 0.03, 5), bonus("super", 0.08, 4), bonus("freegame", 0.15, 3), zero, basegame]),
            # ladder slots 1-3: chance features
            mode("boost", 3.0, [wincap(0.001), bonus("royal", 0.03, 5), bonus("super", 0.08, 4), bonus("freegame", 0.2, 3), zero, basegame]),
            mode("blood", 6.0, [wincap(0.001), bonus("royal", 0.05, 5), bonus("super", 0.25, 4), zero, basegame]),
            mode("crown", 20.0, [wincap(0.002), bonus("royal", 0.3, 5), zero, basegame]),
            # ladder slots 4-6: feature spins
            spin_mode("attack", 250.0, {1: 100}),
            spin_mode("spins", 1000.0, {1: 88, 2: 12}),
            spin_mode("maxh", 2000.0, {1: 100}, cap_quota=0.05),
            # ladder slots 7-8: bonus buys
            mode("swarm", 100.0, [wincap(0.002), bonus("freegame", 0.998, 3)], feature=False, buy=True),
            mode("super", 300.0, [wincap(0.002), bonus("super", 0.998, 4)], feature=False, buy=True),
            # ladder slot 9: mystery spin, always one of the three bonuses
            mode("mystery", 500.0, [wincap(0.002), bonus("royal", 0.35, 5), bonus("super", 0.35, 4), bonus("freegame", 0.296, 3)], feature=False, buy=True),
        ]
