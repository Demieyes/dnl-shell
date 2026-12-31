from game_executables import *


class GameStateOverride(GameExecutables):
    def reset_book(self):
        super().reset_book()
        self.tumble_win = 0
        self.trigger_count = 0
        self.held = 0
        self.longest = 0
        self.global_multiplier = 1

    def reset_fs_spin(self):
        super().reset_fs_spin()
        self.held += self.config.bonus_tiers[min(max(self.trigger_count, 4), 5)]["dice"]

    def assign_special_sym_function(self):
        self.special_symbol_functions = {}
