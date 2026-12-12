from src.executables.executables import Executables


class GameCalculations(Executables):
    def new_cans(self, key: str = "multiplier") -> list:
        """Petrol cans on the board that have not been counted yet; marks them counted."""
        found = []
        for reel, column in enumerate(self.board):
            for row, sym in enumerate(column):
                if sym.check_attribute(key) and id(sym) not in self.spent_cans:
                    self.spent_cans.add(id(sym))
                    found.append({"reel": reel, "row": row, "value": sym.get_attribute(key)})
        return found
