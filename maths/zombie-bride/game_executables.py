"""Zombie (spreading wild) handling and ways evaluation."""

import random
from game_calculations import GameCalculations
from game_events import bite_event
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

    # ---- zombies ------------------------------------------------------------
    def add_zombie(self, reel: int, row: int, mult: int) -> dict:
        """A zombie landing on a zombie merges with it: the multipliers add, up to the cap."""
        for zombie in self.zombies:
            if zombie["reel"] == reel and zombie["row"] == row:
                zombie["mult"] = min(zombie["mult"] + mult, self.config.max_zombie_mult)
                return zombie
        zombie = {"reel": reel, "row": row, "mult": min(mult, self.config.max_zombie_mult)}
        self.zombies.append(zombie)
        return zombie

    def bite(self, chance: float, mults: dict, grow: int) -> list:
        """The Bite. Every zombie stays where it is. Before a free spin each one may bite a
        symbol next to it (above, below, left or right, on reels 2 to 5) and turn it into a new
        zombie. A zombie that bites gains `grow` on its multiplier. Returns the new zombies,
        each with the cell it was bitten from."""
        taken = {(z["reel"], z["row"]) for z in self.zombies}
        bitten = []
        for biter in list(self.zombies):
            if random.random() >= chance:
                continue
            reel, row = biter["reel"], biter["row"]
            free = [
                (r, w)
                for r, w in ((reel - 1, row), (reel + 1, row), (reel, row - 1), (reel, row + 1))
                if 1 <= r < self.config.num_reels and 0 <= w < self.config.num_rows[r] and (r, w) not in taken
            ]
            if not free:
                continue
            target = random.choice(free)
            taken.add(target)
            new = self.add_zombie(target[0], target[1], self.zombie_mult(mults))
            biter["mult"] = min(biter["mult"] + grow, self.config.max_zombie_mult)
            bitten.append({**new, "from": {"reel": reel, "row": row}})
        return bitten

    def place_zombies_on_board(self) -> None:
        for zombie in self.zombies:
            self.board[zombie["reel"]][zombie["row"]] = self.create_symbol("W")
            self.board[zombie["reel"]][zombie["row"]].assign_attribute({"multiplier": zombie["mult"]})

    def reveal_with_zombies(self, new_zombies: list) -> None:
        self.place_zombies_on_board()
        if self.zombies:
            bite_event(self, new_zombies)
        reveal_event(self)

    def zombie_mult(self, default: dict) -> int:
        return get_random_outcome(self.get_current_distribution_conditions().get("zombie_mults", default))

    def random_row(self, reel: int) -> int:
        return random.randrange(self.config.num_rows[reel])
