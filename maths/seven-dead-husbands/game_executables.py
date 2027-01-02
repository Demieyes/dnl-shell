"""The husbands and the ways they pay."""

import random
from game_calculations import GameCalculations
from game_events import husbands_event, toast_event
from src.calculations.ways import Ways
from src.calculations.statistics import get_random_outcome


class GameExecutables(GameCalculations):

    def evaluate_ways_board(self):
        """4,096 ways. A husband stands in for any paying symbol. The multipliers of the husbands a win runs through are ADDED together
        and the win is multiplied by the sum."""
        self.win_data = Ways.get_ways_data(self.config, self.board, multiplier_strategy="global")
        total = 0
        for win in self.win_data["wins"]:
            mult = sum(h["mult"] for h in self.husbands if h["reel"] < win["kind"]) or 1
            win["meta"]["winWithoutMult"] = win["win"]
            win["meta"]["symbolMult"] = mult
            win["win"] = round(win["win"] * mult, 2)
            total += win["win"]
        self.win_data["totalWin"] = round(total, 2)
        if total > 0:
            Ways.record_ways_wins(self)
            self.win_manager.update_spinwin(self.win_data["totalWin"])
        Ways.emit_wayswin_events(self)

    def seat(self, count: int, mults: dict, spread: bool = False) -> list:
        """`count` more husbands on free cells of reels 2 to 6 (never on a coffin); each of the seven is on the board once at most.
        `spread`: each on a reel of his own, from the left, so they work together."""
        made = []
        for _ in range(count):
            left = [w for w in range(1, 8) if w not in {h["who"] for h in self.husbands}]
            taken = {(h["reel"], h["row"]) for h in self.husbands}
            free = [(r, row) for r in range(1, 6) for row in range(4) if (r, row) not in taken and self.board[r][row].name not in ("W", "S")]
            if spread:
                used = {h["reel"] for h in self.husbands}
                first = next((r for r in range(1, 6) if r not in used), None)
                free = [c for c in free if c[0] == first] or free
            if not left or not free:
                break
            reel, row = random.choice(free)
            h = {"reel": reel, "row": row, "mult": get_random_outcome(mults), "who": random.choice(left)}
            self.husbands.append(h)
            made.append(h)
        return made

    def take_landed(self, mults: dict) -> list:
        """Husbands that came down on the reels: each gets a name and a multiplier before the board is shown."""
        made = []
        for r in range(1, 6):
            for row in range(4):
                if self.board[r][row].name == "W":
                    left = [w for w in range(1, 8) if w not in {h["who"] for h in self.husbands}]
                    h = {"reel": r, "row": row, "mult": get_random_outcome(mults), "who": random.choice(left)}
                    self.husbands.append(h)
                    made.append(h)
        return made

    def paint(self) -> None:
        for h in self.husbands:
            self.board[h["reel"]][h["row"]] = self.create_symbol("W")
            self.board[h["reel"]][h["row"]].assign_attribute({"multiplier": h["mult"]})

    def toast(self, count: int, mults: dict, spread: bool = False) -> None:
        made = self.seat(count, mults, spread)
        if made:
            self.paint()
            toast_event(self, made)

    def family_reunion(self) -> None:
        if len(self.husbands) == 7 and not self.family:
            self.family = True
            for h in self.husbands:
                h["mult"] *= 2
            self.paint()
            husbands_event(self, [], family=True)
