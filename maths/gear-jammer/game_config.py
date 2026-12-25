"""Gear Jammer (DNL Studios): 6x5, 8 or more anywhere, wins fall away. Loaded wilds carry numbers and the Big Rig wild hitches them
to its own. Any spin can turn special. One bonus, four modes. H1-H4 high, L1-L5 low, W loaded wild, P a wild whose load the rig has
taken, R the Big Rig, S bonus."""
import os
from src.config.config import Config
from src.config.distributions import Distribution
from src.config.betmode import BetMode

LOADS = {2: 340, 3: 240, 4: 150, 5: 100, 7: 70, 10: 50, 15: 26, 25: 14, 50: 7, 100: 3}
RIG = {2: 60, 3: 25, 4: 10, 5: 5}
KINDS = {"horn": 34, "nitro": 26, "hook": 27, "load": 12, "convoy": 1}
SPECIAL = 1 / 8       # a plain spin turns special this often
SPECIAL_FREE = 0.20   # and a free spin this often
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
        pays = {"H1": (3, 9, 36), "H2": (1.5, 4.5, 18), "H3": (.9, 2.4, 9), "H4": (.6, 1.5, 6), "L1": (.3, .7, 3),
                "L2": (.2, .6, 2.4), "L3": (.2, .5, 1.8), "L4": (.2, .4, 1.5), "L5": (.1, .3, 1.2)}
        self.paying = set(pays)
        self.paytable = self.convert_range_table({(b, s): p[i] for s, p in pays.items() for i, b in enumerate(bands)})
        self.include_padding = True
        self.special_symbols = {"wild": ["W", "P", "R"], "scatter": ["S"], "multiplier": ["W", "R"]}
        self.special_kinds, self.load_values, self.rig_values = KINDS, LOADS, RIG
        self.small_load = 10     # the most a tow-hook load carries
        self.rig_chance = 0.025  # a plain spin has the Big Rig this often
        self.rig_grows = 20      # from this number it takes up 2x2 in NIGHT HAUL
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
                p, 0.9, bonus="WCAP", kinds={"nitro": 2, "load": 3, "convoy": 3}, loads={10: 3, 25: 3, 50: 2, 100: 1}, scatter_triggers={5: 1, 6: 2}, force_wincap=True, force_freegame=True))

        def mode(name, cost, d, feature=False, buy=False):
            return BetMode(name=name, cost=cost, rtp=self.rtp, max_win=self.wincap, auto_close_disabled=False, is_feature=feature, is_buybonus=buy, distributions=d)

        def spins(p):
            return [cap(.001, p), bonus(.12, p), Distribution(criteria="0", quota=.35, win_criteria=0.0, conditions=conditions(p)),
                    Distribution(criteria="basegame", quota=.529, conditions=conditions(p))]

        convoy = conditions(1.0, kinds={"convoy": 1}, no_zero=True)
        self.bet_modes = [
            mode("base", 1.0, spins(SPECIAL), feature=True),
            mode("boost", 3.0, spins(SPECIAL_RADIO), feature=True),       # CB RADIO
            mode("attack", 100.0, [Distribution(criteria="wincap", quota=.001, win_criteria=self.wincap, conditions=conditions(
                1.0, base="WCAP", kinds={"convoy": 1}, loads={10: 3, 25: 3, 50: 2, 100: 1}, force_wincap=True)),
                Distribution(criteria="basegame", quota=.999, conditions=convoy)], buy=True),  # CONVOY
            mode("swarm", 85.0, [cap(.002), bonus(.998)], buy=True),      # NIGHT HAUL
        ]
