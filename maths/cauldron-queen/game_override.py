from game_executables import GameExecutables
from src.calculations.statistics import get_random_outcome


class GameStateOverride(GameExecutables):

    def reset_book(self):
        super().reset_book()
        self.spots = {}  # the bonus: what each spot remembers (keep_spots)

    def assign_special_sym_function(self):
        self.special_symbol_functions = {"W": [self.assign_mult_property]}

    def assign_mult_property(self, symbol):
        """Wilds on the reel strips carry a multiplier too (1 in the main game)."""
        multiplier_value = get_random_outcome(self.get_current_distribution_conditions()["mult_values"])
        symbol.assign_attribute({"multiplier": multiplier_value})
