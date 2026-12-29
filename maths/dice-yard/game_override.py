from game_executables import GameExecutables


class GameStateOverride(GameExecutables):
    def reset_book(self):
        super().reset_book()
        self.steps = [[0] * n for n in self.config.num_rows]

    def assign_special_sym_function(self):
        self.special_symbol_functions = {}
