from game_executables import GameExecutables


class GameStateOverride(GameExecutables):

    def assign_special_sym_function(self):
        self.special_symbol_functions = {}
