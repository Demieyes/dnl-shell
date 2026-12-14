"""Thunder hammer (sticky, charging wild) handling and ways evaluation."""

import random
from game_calculations import GameCalculations
from game_events import thunder_event
from src.calculations.ways import Ways
from src.calculations.statistics import get_random_outcome
from src.events.events import reveal_event


class GameExecutables(GameCalculations):

    def thunder_multiplier(self) -> int:
        """The Thunder multiplier: the charges of every hammer on the board added together (1 with none)."""
        return max(1, sum(h["mult"] for h in self.hammers))

    def evaluate_ways_board(self):
        self.win_data = Ways.get_ways_data(
            self.config, self.board, global_multiplier=self.thunder_multiplier(), multiplier_strategy="global"
        )
        if self.win_data["totalWin"] > 0:
            Ways.record_ways_wins(self)
            self.win_manager.update_spinwin(self.win_data["totalWin"])
        Ways.emit_wayswin_events(self)

    # ---- hammers ------------------------------------------------------------
    def add_hammer(self, reel: int, row: int, mult: int) -> dict:
        """A hammer landing on a hammer merges with it: the multipliers add, up to the cap."""
        for hammer in self.hammers:
            if hammer["reel"] == reel and hammer["row"] == row:
                hammer["mult"] = min(hammer["mult"] + mult, self.config.max_hammer_mult)
                return hammer
        hammer = {"reel": reel, "row": row, "mult": min(mult, self.config.max_hammer_mult)}
        self.hammers.append(hammer)
        return hammer

    def charge_hammers(self, charge: int) -> None:
        """Every hammer on the board stays where it is and charges up by `charge`."""
        for hammer in self.hammers:
            hammer["mult"] = min(hammer["mult"] + charge, self.config.max_hammer_mult)

    def land_hammers(self, chance: float, mults: dict) -> list:
        """Each cell of reels 2-6 without a hammer may get a new one."""
        taken = {(h["reel"], h["row"]) for h in self.hammers}
        landed = []
        for reel in range(1, self.config.num_reels):
            for row in range(self.config.num_rows[reel]):
                if (reel, row) not in taken and random.random() < chance:
                    landed.append(dict(self.add_hammer(reel, row, self.hammer_mult(mults))))
        return landed

    def place_hammers_on_board(self) -> None:
        for hammer in self.hammers:
            self.board[hammer["reel"]][hammer["row"]] = self.create_symbol("W")
            self.board[hammer["reel"]][hammer["row"]].assign_attribute({"multiplier": hammer["mult"]})

    def reveal_with_hammers(self, new_hammers: list) -> None:
        self.place_hammers_on_board()
        if self.hammers:
            thunder_event(self, new_hammers)
        reveal_event(self)

    def hammer_mult(self, default: dict) -> int:
        return get_random_outcome(self.get_current_distribution_conditions().get("hammer_mults", default))

    def random_row(self, reel: int) -> int:
        return random.randrange(self.config.num_rows[reel])
