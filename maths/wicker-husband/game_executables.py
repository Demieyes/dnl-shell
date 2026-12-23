"""Sticky wild handling and ways evaluation."""

import random
from game_calculations import GameCalculations
from game_events import move_event, sticky_wilds_event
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

    # ---- moves -----------------------------------------------------------------
    def put_move(self, name: str = None):
        """A move symbol on a free cell of reels 2 to 5 (never on a wild or a bonus symbol). Call before the reveal."""
        name = name or get_random_outcome(self.config.moves)
        free = [(r, row) for r in (1, 2, 3, 4) for row in range(self.config.num_rows[r]) if self.board[r][row].name not in ("W", "S")]
        if not free:
            return None
        reel, row = random.choice(free)
        self.board[reel][row] = self.create_symbol(name)
        return name, (reel, row)

    def play_move(self, move, mults: dict) -> None:
        """Plays the move on the board and tells the front end. Wilds made here join self.wilds, so in the bonus they stick."""
        if move is None:
            return
        name, origin = move
        reels = (1, 2, 3, 4)
        rows = self.config.num_rows
        held = {(w["reel"], w["row"]) for w in self.wilds}
        # wilds that came off the reels count too, so a Belly Flop raises them
        for r in reels:
            for row in range(rows[r]):
                if self.board[r][row].name == "W" and (r, row) not in held:
                    self.wilds.append({"reel": r, "row": row, "mult": self.board[r][row].multiplier})
        cells = [origin]
        changes = []
        open_cells = lambda: [(r, row) for r in reels for row in range(rows[r]) if self.board[r][row].name != "S" and (r, row) not in cells]
        if name == "M1":
            cells += [(r, origin[1]) for r in reels if r != origin[0] and self.board[r][origin[1]].name != "S"]
        elif name == "M2":
            cells += random.sample(open_cells(), random.choice([2, 2, 3, 3, 4]))
        elif name == "M4":
            cells += [(origin[0], row) for row in range(rows[origin[0]]) if row != origin[1] and self.board[origin[0]][row].name != "S"]
        elif name == "M5":
            lows = random.sample(["L1", "L2", "L3", "L4", "L5"], 1)
            high = get_random_outcome({"H1": 8, "H2": 17, "H3": 30, "H4": 45})
            for r in range(self.config.num_reels):
                for row in range(rows[r]):
                    if self.board[r][row].name in lows:
                        self.board[r][row] = self.create_symbol(high)
                        changes.append((r, row, high))
        touched = []
        have = {(w["reel"], w["row"]) for w in self.wilds}
        for r, row in cells:
            if name in ("M1", "M4") and (r, row) in have:
                continue  # already wild: the flare or the mower leaves it as it is
            touched.append(self.add_wild(r, row, 1 if name == "M3" else self.wild_mult(mults)))
        if name == "M3":
            up = random.choice([1, 1, 1, 2])
            for wild in self.wilds:
                wild["mult"] = min(wild["mult"] + up, self.config.max_wild_mult)
            touched = list(self.wilds)
        self.place_wilds_on_board()
        move_event(self, name, origin, touched, changes)

    def wild_mult(self, default: dict) -> int:
        return get_random_outcome(self.get_current_distribution_conditions().get("wild_mults", default))

    def random_row(self, reel: int) -> int:
        return random.randrange(self.config.num_rows[reel])
