"""Gear Jammer (DNL Studios): 6x5, 8 or more anywhere, wins fall away. Loaded wilds carry numbers and the Big Rig wild hitches them
to its own. Any spin can turn special. Three bonuses, seven modes. H1-H4 high, L1-L5 low, W loaded wild, P a wild whose load the rig
has taken, R the Big Rig, S bonus, X blank (PEDAL DOWN only)."""
import os
from src.config.config import Config
from src.config.distributions import Distribution
from src.config.betmode import BetMode

LOADS = {2: 340, 3: 240, 4: 150, 5: 100, 7: 70, 10: 50, 15: 26, 25: 14, 50: 7, 100: 3}
# in the bonuses and LOADED UP: fewer of them, but fat ones, so a truck jumps to 30 and up instead of creeping there
FAT = {2: 300, 3: 200, 4: 110, 5: 80, 7: 60, 10: 110, 15: 90, 25: 60, 50: 14, 100: 3}
RIG = {2: 60, 3: 25, 4: 10, 5: 5}
KINDS = {"horn": 34, "nitro": 26, "hook": 27, "load": 12, "convoy": 1}
SPECIAL = 1 / 8       # a plain spin turns special this often
SPECIAL_FREE = 0.20   # and a free spin this often
SPECIAL_RADIO = 0.40  # and a spin with the CB radio on
START = {5: {5: 1}, 6: {2: 1}}  # what the Big Rigs of LONG HAUL and KING OF THE ROAD start on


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
        pays = {"H1": (3, 12, 60), "H2": (1.5, 6, 30), "H3": (.9, 4, 20), "H4": (.6, 2.5, 12), "L1": (.3, 1.5, 8),
                "L2": (.2, 1.2, 6), "L3": (.2, 1, 5), "L4": (.2, .8, 4), "L5": (.1, .7, 3)}
        self.paying = set(pays)
        self.paytable = self.convert_range_table({(b, s): p[i] for s, p in pays.items() for i, b in enumerate(bands)})
        self.include_padding = True
        self.special_symbols = {"wild": ["W", "P", "R"], "scatter": ["S"], "multiplier": ["W", "R"], "blank": ["X"]}
        self.special_kinds, self.load_values, self.rig_values = KINDS, LOADS, RIG
        self.small_load = 10     # the most a tow-hook load carries
        self.rig_chance = 0.025  # a plain spin has the Big Rig this often
        self.rig_chance_free = 0.24  # a free spin without one yet brings it this often, and then it stays
        self.rig_start = START
        self.rig_grows = 30      # from this number it takes up 2x2, there and then
        self.big_counts = 2      # wilds it is then worth
        self.big_load = {8: 30, 9: 20, 10: 30, 11: 12, 12: 8}  # of one symbol, itself counted, whenever it stands on the board
        self.big_high = .55
        self.freespin_triggers = {self.basegame_type: {4: 8, 5: 8, 6: 8}, self.freegame_type: {7: 0}}
        self.anticipation_triggers = {self.basegame_type: 3, self.freegame_type: 6}
        self.reels = {n: self.read_reels_csv(os.path.join(self.reels_path, f"{n}.csv")) for n in ("BR0", "FR4", "FR5", "FR6", "WCAP", "LOAD", "HELL")}
        self.padding_reels[self.basegame_type] = self.reels["BR0"]
        self.padding_reels[self.freegame_type] = self.reels["FR4"]

        B, F = self.basegame_type, self.freegame_type

        def conditions(p, free=SPECIAL_FREE, base="BR0", bonus="FR0", **more):
            return {"reel_weights": {B: {base: 1}, F: {bonus: 1}}, "special": {B: p, F: free}, "force_wincap": False, "force_freegame": False, **more}

        def bonus(quota, p=SPECIAL, tiers={4: 100, 5: 10, 6: 2}):
            return Distribution(criteria="freegame", quota=quota, conditions=conditions(p, loads=FAT, scatter_triggers=tiers, **{"force_freegame": True}))

        def cap(quota, p=SPECIAL, tiers={5: 1, 6: 2}):
            return Distribution(criteria="wincap", quota=quota, win_criteria=self.wincap, conditions=conditions(
                p, 0.9, bonus="WCAP", kinds={"nitro": 2, "load": 3, "convoy": 3}, loads={10: 3, 25: 3, 50: 2, 100: 1}, scatter_triggers=tiers, force_wincap=True, force_freegame=True))

        def mode(name, cost, d, feature=False, buy=False):
            return BetMode(name=name, cost=cost, rtp=self.rtp, max_win=self.wincap, auto_close_disabled=False, is_feature=feature, is_buybonus=buy, distributions=d)

        def spins(p, fs):
            return [cap(.001, p), bonus(fs, p), Distribution(criteria="0", quota=.35, win_criteria=0.0, conditions=conditions(p)),
                    Distribution(criteria="basegame", quota=round(.649 - fs, 3), conditions=conditions(p))]

        def one_spin(name, cost, **c):
            """One priced spin: no bonus symbols on its strips."""
            rich = {"loads": {10: 3, 25: 3, 50: 2, 100: 1}, "rig": 1.0, "force_wincap": True}
            return mode(name, cost, [Distribution(criteria="wincap", quota=.001, win_criteria=self.wincap, conditions=conditions(0.0, **{**c, **rich})),
                                     Distribution(criteria="basegame", quota=.999, conditions=conditions(0.0, **c))], buy=True)

        def buy_bonus(name, cost, tier):
            return mode(name, cost, [cap(.002, tiers={tier: 1}), bonus(.998, tiers={tier: 1})], buy=True)

        self.bet_modes = [
            mode("base", 1.0, spins(SPECIAL, .12), feature=True),
            mode("boost", 3.0, spins(SPECIAL_RADIO, .16), feature=True),       # CB RADIO
            one_spin("attack", 100.0, base="LOAD", loads=FAT, wilds={2: 27, 3: 34, 4: 24, 5: 11, 6: 4}, rig=.4, no_zero=True),  # LOADED UP
            one_spin("spins", 1000.0, dump=False, grows=100, base="HELL", rig=.7, rig2=.25, no_zero=True),          # PEDAL DOWN
            buy_bonus("swarm", 100.0, 4),   # NIGHT HAUL
            buy_bonus("super", 300.0, 5),   # LONG HAUL
            buy_bonus("ultra", 500.0, 6),   # KING OF THE ROAD
        ]
