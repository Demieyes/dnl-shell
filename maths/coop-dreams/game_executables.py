"""Bat (walking wild) handling and ways evaluation."""

import random
from game_calculations import GameCalculations
from game_events import bat_swarm_event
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

    # ---- bats ---------------------------------------------------------------
    def add_bat(self, reel: int, row: int, mult: int) -> dict:
        """A bat landing on a bat merges with it: the multipliers add, up to the cap."""
        for bat in self.bats:
            if bat["reel"] == reel and bat["row"] == row:
                bat["mult"] = min(bat["mult"] + mult, self.config.max_bat_mult)
                return bat
        bat = {"reel": reel, "row": row, "mult": min(mult, self.config.max_bat_mult)}
        self.bats.append(bat)
        return bat

    def walk_bats(self) -> None:
        """Every bat steps one reel left and gains +1. A bat on reel 2 flies off."""
        walked = []
        for bat in self.bats:
            if bat["reel"] > 1:
                walked.append({"reel": bat["reel"] - 1, "row": bat["row"], "mult": min(bat["mult"] + 1, self.config.max_bat_mult)})
        self.bats = []
        for bat in walked:
            self.add_bat(bat["reel"], bat["row"], bat["mult"])

    def place_bats_on_board(self) -> None:
        for bat in self.bats:
            self.board[bat["reel"]][bat["row"]] = self.create_symbol("W")
            self.board[bat["reel"]][bat["row"]].assign_attribute({"multiplier": bat["mult"]})

    def reveal_with_bats(self, new_bats: list) -> None:
        self.place_bats_on_board()
        if self.bats:
            bat_swarm_event(self, new_bats)
        reveal_event(self)

    def bat_mult(self, default: dict) -> int:
        return get_random_outcome(self.get_current_distribution_conditions().get("bat_mults", default))

    def random_row(self, reel: int) -> int:
        return random.randrange(self.config.num_rows[reel])
