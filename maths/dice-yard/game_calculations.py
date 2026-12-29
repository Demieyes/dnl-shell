from src.executables.executables import Executables


class GameCalculations(Executables):
    def tile_value(self, step: int) -> int:
        """The multiplier behind a tile: nothing, x2, x4 ... x128."""
        return 2 ** step if step else 0
