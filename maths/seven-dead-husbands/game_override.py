from game_executables import GameExecutables


class GameStateOverride(GameExecutables):

    def reset_book(self):
        super().reset_book()
        self.husbands = []      # who is on the board: reel, row, mult, who (1 to 7)
        self.family = False     # all seven have been at the table in this bonus

    def assign_special_sym_function(self):
        self.special_symbol_functions = {}
