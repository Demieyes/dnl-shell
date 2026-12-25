"""Gear Jammer (DNL Studios): 6x5, 8 or more anywhere, wins fall away, every winning drop shifts up a gear. Any spin can turn
special. One bonus, four modes. H1-H4 high, L1-L5 low, W wild (only the tow hook brings it), S bonus."""
import os
from src.config.config import Config
from src.config.distributions import Distribution
from src.config.betmode import BetMode

GEARS = [1, 2, 3, 5, 8, 15, 30, 60, 100]
KINDS = {"horn": 33, "nitro": 27, "hook": 25, "load": 13, "convoy": 2}
SPECIAL = 1 / 8       # a plain spin turns special this often
SPECIAL_FREE = 0.24   # and a free spin this often
SPECIAL_RADIO = 0.68  # and a spin with the CB radio on


class GameConfig(Config):
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        super().__init__()
        self.game_id = "dnl_gear_jammer"
        self.game_name = "gear_jammer"
        self.provider_numer = 0
        self.working_name = "Gear Jammer"
        self.wincap = 10000.0
        self.win_type = "scatter"
        self.rtp = 0.967
        self.construct_paths()
        self.num_reels = 6
        self.num_rows = [5] * self.num_reels
        bands = ((8, 9), (10, 11), (12, 30))
        pays = {"H1": (5, 15, 60), "H2": (2.5, 7.5, 30), "H3": (1.5, 4, 15), "H4": (1, 2.5, 10), "L1": (.5, 1.2, 5),
                "L2": (.4, 1, 4), "L3": (.3, .8, 3), "L4": (.3, .6, 2.5), "L5": (.2, .5, 2)}
        self.paytable = self.convert_range_table({(b, s): p[i] for s, p in pays.items() for i, b in enumerate(bands)})
        self.include_padding = True
        self.special_symbols = {"wild": ["W"], "scatter": ["S"], "multiplier": []}
        self.gears, self.special_kinds = GEARS, KINDS
        self.freespin_triggers = {self.basegame_type: {4: 8, 5: 8, 6: 8}, self.freegame_type: {7: 0}}
        self.anticipation_triggers = {self.basegame_type: 3, self.freegame_type: 6}
        self.reels = {n: self.read_reels_csv(os.path.join(self.reels_path, f"{n}.csv")) for n in ("BR0", "FR0", "WCAP")}
        self.padding_reels[self.basegame_type] = self.reels["BR0"]
        self.padding_reels[self.freegame_type] = self.reels["FR0"]

        B, F = self.basegame_type, self.freegame_type

        def conditions(p, free=SPECIAL_FREE, base="BR0", bonus="FR0", **more):
            return {"reel_weights": {B: {base: 1}, F: {bonus: 1}}, "special": {B: p, F: free}, "force_wincap": False, "force_freegame": False, **more}

        def bonus(quota, p=SPECIAL):
            return Distribution(criteria="freegame", quota=quota, conditions=conditions(p, scatter_triggers={4: 100, 5: 10, 6: 1}, **{"force_freegame": True}))

        def cap(quota, p=SPECIAL):
            return Distribution(criteria="wincap", quota=quota, win_criteria=self.wincap, conditions=conditions(
                p, 0.9, bonus="WCAP", kinds={"nitro": 2, "load": 3, "convoy": 3}, scatter_triggers={5: 1, 6: 2}, force_wincap=True, force_freegame=True))

        def mode(name, cost, d, feature=False, buy=False):
            return BetMode(name=name, cost=cost, rtp=self.rtp, max_win=self.wincap, auto_close_disabled=False, is_feature=feature, is_buybonus=buy, distributions=d)

        def spins(p):
            return [cap(.001, p), bonus(.12, p), Distribution(criteria="0", quota=.35, win_criteria=0.0, conditions=conditions(p)),
                    Distribution(criteria="basegame", quota=.529, conditions=conditions(p))]

        convoy = conditions(1.0, kinds={"convoy": 1}, no_zero=True)
        self.bet_modes = [
            mode("base", 1.0, spins(SPECIAL), feature=True),
            mode("boost", 3.0, spins(SPECIAL_RADIO), feature=True),       # CB RADIO
            mode("attack", 30.0, [Distribution(criteria="wincap", quota=.001, win_criteria=self.wincap, conditions=conditions(
                1.0, 0.9, bonus="WCAP", kinds={"convoy": 1}, scatter_triggers={5: 1, 6: 2}, force_wincap=True, force_freegame=True)),
                Distribution(criteria="basegame", quota=.999, conditions=convoy)], buy=True),  # CONVOY
            mode("swarm", 65.0, [cap(.002), bonus(.998)], buy=True),      # NIGHT HAUL
        ]
