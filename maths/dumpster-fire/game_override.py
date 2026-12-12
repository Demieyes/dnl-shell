from game_executables import *
from src.calculations.statistics import get_random_outcome


class GameStateOverride(GameExecutables):
    def reset_book(self):
        super().reset_book()
        self.tumble_win = 0
        self.trigger_count = 0
        self.global_multiplier = self.get_current_distribution_conditions().get("start_mult", 1) if hasattr(self, "betmode") else 1

    def reset_fs_spin(self):
        super().reset_fs_spin()
        tier = self.config.bonus_tiers.get(min(self.trigger_count, 6))
        self.global_multiplier = tier["start"] if tier else 1

    def assign_special_sym_function(self):
        self.special_symbol_functions = {"M": [self.assign_mult_property]}

    def assign_mult_property(self, symbol):
        value = get_random_outcome(self.get_current_distribution_conditions()["mult_values"][self.gametype])
        symbol.assign_attribute({"multiplier": value})

    def check_game_repeat(self):
        if self.repeat == False:
            win_criteria = self.get_current_betmode_distributions().get_win_criteria()
            if win_criteria is not None and self.final_win != win_criteria:
                self.repeat = True
            # the top bonus never pays less than its floor
            elif win_criteria is None and self.trigger_count >= 6 and self.final_win < self.config.royal_floor:
                self.repeat = True
