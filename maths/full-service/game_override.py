from game_executables import GameExecutables


class GameStateOverride(GameExecutables):

    def reset_book(self):
        super().reset_book()
        self.gauge_level = None  # no gauge in the main game
        self.washed = {}

    def assign_special_sym_function(self):
        self.special_symbol_functions = {}
