from game_executables import *
from src.calculations.statistics import get_random_outcome


class GameStateOverride(GameExecutables):
    def reset_book(self):
        super().reset_book()
        self.tumble_win = 0
        self.trigger_count = 0
        self.bomb_total = 0
        self.global_multiplier = 1

    def reset_fs_spin(self):
        super().reset_fs_spin()
        tier = self.config.bonus_tiers.get(min(max(self.trigger_count, 4), 6))
        self.bomb_total = tier["total"]

    def assign_special_sym_function(self):
        self.special_symbol_functions = {"M": [self.assign_mult_property]}

    def assign_mult_property(self, symbol):
        value = get_random_outcome(self.get_current_distribution_conditions()["mult_values"][self.gametype])
        symbol.assign_attribute({"multiplier": value})
