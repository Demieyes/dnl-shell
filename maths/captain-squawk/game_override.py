from game_executables import GameExecutables
from src.calculations.statistics import get_random_outcome


class GameStateOverride(GameExecutables):

    def reset_book(self):
        super().reset_book()
        self.coins = {}
        self.grab_coins = {}
        self.grab_level = 0
        self.parrots_seen = 0

    def assign_special_sym_function(self):
        self.special_symbol_functions = {"C": [self.assign_prize]}

    def assign_prize(self, symbol):
        """A gold coin from the reel strips gets its value: the free spins draw from the bonus table."""
        conditions = self.get_current_distribution_conditions()
        table = conditions.get("bonus_coins") if self.gametype == self.config.freegame_type else None
        symbol.assign_attribute({"prize": get_random_outcome(table or conditions["coin_values"])})
