"""Squawk's Grab: gold coins with values, collected by the parrot; ways evaluation."""

import random
from game_calculations import GameCalculations
from game_events import grab_event, coins_held_event
from src.calculations.ways import Ways
from src.calculations.statistics import get_random_outcome
from src.events.events import reveal_event, win_info_event, set_win_event, set_total_event


class GameExecutables(GameCalculations):

    # ---- one spin's wins: ways first, then the parrot's grab --------------------------------
    def evaluate_spin(self) -> None:
        self.win_data = Ways.get_ways_data(self.config, self.board)
        if self.win_data["totalWin"] > 0:
            Ways.record_ways_wins(self)
            self.win_manager.update_spinwin(self.win_data["totalWin"])
            win_info_event(self)
        self.squawk_grab()
        if self.win_manager.spin_win > 0:
            self.evaluate_wincap()
            set_win_event(self)
        set_total_event(self)

    def cells_with(self, name: str) -> list:
        return [(reel, row) for reel in range(self.config.num_reels) for row in range(self.config.num_rows[reel]) if self.board[reel][row].name == name]

    def coins_on_board(self) -> dict:
        """The coins a parrot takes: those held (free spins), or those showing (any other spin)."""
        if self.gametype == self.config.freegame_type:
            return dict(self.coins)
        return {(reel, row): self.board[reel][row].prize for reel, row in self.cells_with("C")}

    def squawk_grab(self) -> None:
        """Every parrot on the board grabs every coin, one parrot after another, times the grab level.
        In the free spins every `per_level` parrots lift the grab one level (x1, x2, x3, x5, x10)."""
        parrots = self.cells_with("P")
        coins = self.coins_on_board()
        if not parrots or not coins:
            if parrots and self.gametype == self.config.freegame_type:
                self.count_parrots(len(parrots))
            return
        total = round(sum(coins.values()), 1)
        level_from = self.grab_level
        grabs, amount = [], 0.0
        for reel, row in parrots:
            mult = self.config.grab_levels[self.grab_level] if self.gametype == self.config.freegame_type else 1
            take = round(total * mult, 1)
            grabs.append({"reel": reel, "row": row, "mult": mult, "amount": take})
            amount += take
            if self.gametype == self.config.freegame_type:
                self.count_parrots(1)
        amount = round(amount, 1)
        self.grab_coins = coins
        self.record({"grab": str(len(parrots)), "gametype": self.gametype})
        self.win_manager.update_spinwin(amount)
        grab_event(self, grabs, level_from, self.grab_level, amount)

    def count_parrots(self, n: int) -> None:
        for _ in range(n):
            self.parrots_seen += 1
            if self.parrots_seen % self.config.per_level == 0:
                self.grab_level = min(self.grab_level + 1, len(self.config.grab_levels) - 1)

    # ---- coins --------------------------------------------------------------------------
    def coin(self, table: dict) -> float:
        return get_random_outcome(table)

    def put_coin(self, reel: int, row: int, prize: float) -> None:
        self.board[reel][row] = self.create_symbol("C")
        self.board[reel][row].assign_attribute({"prize": prize})

    def put_parrot(self, reel: int, row: int) -> None:
        self.board[reel][row] = self.create_symbol("P")

    def hold_coins(self) -> set:
        """A free spin: coins already held stay on their cells (a parrot landing on one stands over it);
        coins that land on empty cells are held from now on. Returns the cells that are new."""
        new = set()
        for reel in range(self.config.num_reels):
            for row in range(self.config.num_rows[reel]):
                name = self.board[reel][row].name
                if (reel, row) in self.coins:
                    if name != "P":
                        self.put_coin(reel, row, self.coins[(reel, row)])
                elif name == "C":
                    self.coins[(reel, row)] = self.board[reel][row].prize
                    new.add((reel, row))
        return new

    def reveal_free_spin(self, new: set) -> None:
        self.get_special_symbols_on_board()
        if self.coins:
            coins_held_event(self, new)
        reveal_event(self)

    def random_cells(self, count: int, avoid: set) -> list:
        cells = [(reel, row) for reel in range(self.config.num_reels) for row in range(self.config.num_rows[reel]) if (reel, row) not in avoid]
        return random.sample(cells, min(count, len(cells)))
