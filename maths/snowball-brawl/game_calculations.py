from src.executables.executables import Executables


class GameCalculations(Executables):
    def board_bombs(self, key: str = "multiplier") -> list:
        """Every multiplier bomb on the board with its value. Bombs never pay or tumble away, so the ones
        on the board when the tumbles end are every bomb that landed in the sequence."""
        return [
            {"reel": reel, "row": row, "value": sym.get_attribute(key)}
            for reel, column in enumerate(self.board)
            for row, sym in enumerate(column)
            if sym.check_attribute(key)
        ]
