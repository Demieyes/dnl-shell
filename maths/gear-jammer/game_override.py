import random
from game_executables import *


class GameStateOverride(GameExecutables):
    def reset_book(self):
        super().reset_book()
        self.tumble_win = 0
        self.trigger_count = 0
        self.kinds = []
        self.rig = 0          # the Big Rig's number, 0 while there is none
        self.nitro = False
        self.small_loads = False

    def reset_fs_spin(self):
        super().reset_fs_spin()
        self.rig = get_random_outcome(self.config.rig_values)

    def assign_special_sym_function(self):
        self.special_symbol_functions = {"W": [self.load_wild]}

    def load_wild(self, symbol):
        table = self.get_current_distribution_conditions().get("loads", self.config.load_values)
        value = get_random_outcome(table)
        while self.small_loads and value > self.config.small_load:
            value = get_random_outcome(table)
        symbol.assign_attribute({"multiplier": value})
