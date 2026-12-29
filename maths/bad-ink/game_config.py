"""Bad Ink: 5x4, 1,024 ways, Cover-Up (bottle colours turn wild), the DNL nine-feature ladder."""

import os
from src.config.config import Config
from src.config.distributions import Distribution
from src.config.betmode import BetMode

# Cover-Up: the artist covers bottle colours, cheapest first. A covered colour is wild on reels 2-5 and the tiger on reel 1.
ORDER = ["L5", "L4", "L3", "L2", "L1"]

# The three bonus sizes, by number of bonus symbols: free spins and how many colours are covered from the start.
# In the bonus a wild on reel 3 (the needle, on the FR0 strip) covers the next colour; with all five covered it adds +1
# to the win multiplier instead. Tuned on a quick simulation (averages near 100x, 330x, 2,260x with the Blackout floor).
BONUS_TIERS = {
    3: {"name": "swarm", "spins": 10, "start": 1},
    4: {"name": "super", "spins": 8, "start": 2},
    5: {"name": "royal", "spins": 12, "start": 3},
}

# One-spin features: how many colours are covered, and the chance of one more.
FEATURE_SPINS = {
    "attack": {"covered": 3, "more_chance": 0.75, "strip": "FS0"},
    "spins": {"covered": 5, "more_chance": 0.0, "strip": "FS0"},
    # Max Ink: a chance at the max win; every other spin has four colours covered, sometimes all five
    "maxh": {"covered": 4, "more_chance": 0.23, "strip": "FS0"},
}
# a feature spin's own win multiplier: almost always x1
SPIN_MULTS = {1: 96, 2: 3, 3: 1}
CAP = {25: 1, 50: 2, 100: 1}


class GameConfig(Config):
    """Bad Ink configuration."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        super().__init__()
        self.game_id = "dnl_bad_ink"
        self.provider_number = 0
        self.working_name = "Bad Ink"
        self.wincap = 50000
        self.win_type = "ways"
        self.rtp = 0.967
        self.construct_paths()

        self.num_reels = 5
        self.num_rows = [4] * self.num_reels

        # Pay per way, x bet. H1 tiger, H2 skull, H3 chicken, H4 heart; L1 A ... L5 10 (ink bottles).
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
        # the least a Blackout (5 bonus symbols) pays, in bets (gamestate.run_spin)
        self.royal_floor = 1000
        self.feature_spins = FEATURE_SPINS
        self.cover_order = ORDER
        self.freespin_triggers = {
            self.basegame_type: {count: tier["spins"] for count, tier in BONUS_TIERS.items()},
            self.freegame_type: {3: 0},
        }
        self.anticipation_triggers = {self.basegame_type: 2, self.freegame_type: 99}

        self.reels = {
            name: self.read_reels_csv(os.path.join(self.reels_path, f"{name}.csv"))
            for name in ("BR0", "FR0", "FS0", "CR0")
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
            # the Blackout bonus on the strip where the needle lands most spins: how every mode reaches 50,000x
            return Distribution(
                criteria="wincap",
                quota=quota,
                win_criteria=self.wincap,
                conditions={
                    "reel_weights": {self.basegame_type: {"BR0": 1}, self.freegame_type: {"CR0": 1}},
                    "force_wincap": True,
                    "force_freegame": True,
                    "scatter_triggers": {5: 1},
                    "mult_values": {1: 1},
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
                            "reel_weights": {self.basegame_type: {"FS0": 1}, self.freegame_type: {"FR0": 1}},
                            "force_wincap": True,
                            "force_freegame": False,
                            "mult_values": {1: 1},
                            "ink_mults": CAP,
                            "all_five": True,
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
                            "ink_mults": mults,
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
            spin_mode("attack", 250.0, SPIN_MULTS),
            spin_mode("spins", 1000.0, SPIN_MULTS),
            spin_mode("maxh", 2000.0, {1: 1}, cap_quota=0.05),
            # ladder slots 7-8: bonus buys
            mode("swarm", 100.0, [wincap(0.002), bonus("freegame", 0.998, 3)], feature=False, buy=True),
            mode("super", 300.0, [wincap(0.002), bonus("super", 0.998, 4)], feature=False, buy=True),
            # ladder slot 9: mystery spin, always one of the three bonuses
            mode("mystery", 500.0, [wincap(0.002), bonus("royal", 0.35, 5), bonus("super", 0.35, 4), bonus("freegame", 0.296, 3)], feature=False, buy=True),
        ]
