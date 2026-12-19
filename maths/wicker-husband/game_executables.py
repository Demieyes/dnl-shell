"""Sticky wild handling and ways evaluation."""

import random
from game_calculations import GameCalculations
from game_events import sticky_wilds_event
from src.calculations.ways import Ways
from src.calculations.statistics import get_random_outcome
from src.events.events import reveal_event


class GameExecutables(GameCalculations):

    def evaluate_ways_board(self):
        self.win_data = Ways.get_ways_data(self.config, self.board)
        if self.win_data["totalWin"] > 0:
            Ways.record_ways_wins(self)
            self.win_manager.update_spinwin(self.win_data["totalWin"])
        Ways.emit_wayswin_events(self)

    # ---- sticky wilds ----------------------------------------------------------
    def add_wild(self, reel: int, row: int, mult: int) -> dict:
        """A wild landing on a sticky wild grows it: the multipliers add, up to the cap."""
        for wild in self.wilds:
            if wild["reel"] == reel and wild["row"] == row:
                wild["mult"] = min(wild["mult"] + mult, self.config.max_wild_mult)
                return wild
        wild = {"reel": reel, "row": row, "mult": min(mult, self.config.max_wild_mult)}
        self.wilds.append(wild)
        return wild

    def place_wilds_on_board(self) -> None:
        for wild in self.wilds:
            self.board[wild["reel"]][wild["row"]] = self.create_symbol("W")
            self.board[wild["reel"]][wild["row"]].assign_attribute({"multiplier": wild["mult"]})

    def reveal_with_wilds(self, new_wilds: list) -> None:
        self.place_wilds_on_board()
        if self.wilds:
            sticky_wilds_event(self, new_wilds)
        reveal_event(self)

    def wild_mult(self, default: dict) -> int:
        return get_random_outcome(self.get_current_distribution_conditions().get("wild_mults", default))

    def random_row(self, reel: int) -> int:
        return random.randrange(self.config.num_rows[reel])
