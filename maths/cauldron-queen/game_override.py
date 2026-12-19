from game_executables import GameExecutables
from src.calculations.statistics import get_random_outcome


class GameStateOverride(GameExecutables):

    def assign_special_sym_function(self):
        self.special_symbol_functions = {"W": [self.assign_mult_property]}

    def assign_mult_property(self, symbol):
        """A potion on the reel strips carries a multiplier from the mode's table."""
        multiplier_value = get_random_outcome(self.get_current_distribution_conditions()["mult_values"])
        symbol.assign_attribute({"multiplier": multiplier_value})
