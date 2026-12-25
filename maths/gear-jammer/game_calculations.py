from src.executables.executables import Executables


class GameCalculations(Executables):
    def cells(self, test) -> list:
        """Every cell on the board whose symbol name passes the test."""
        return [(r, w) for r, col in enumerate(self.board) for w, sym in enumerate(col) if test(sym.name)]
