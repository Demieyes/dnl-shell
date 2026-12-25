from game_executables import *


class GameStateOverride(GameExecutables):
    def reset_book(self):
        super().reset_book()
        self.tumble_win = 0
        self.trigger_count = 0
        self.gear = 0
        self.kinds = []
        self.global_multiplier = self.config.gears[0]

    def reset_fs_spin(self):
        super().reset_fs_spin()
        self.gear = min(max(self.trigger_count, 4), 6) - 4
        self.global_multiplier = self.config.gears[self.gear]

    def assign_special_sym_function(self):
        self.special_symbol_functions = {}
