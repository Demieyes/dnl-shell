"""Pressure Wash and the ways it pays."""

import random

from game_calculations import GameCalculations
from game_events import wash_event
from src.calculations.ways import Ways
from src.calculations.statistics import get_random_outcome


class GameExecutables(GameCalculations):

    def place_washers(self) -> None:
        """A special spin (config.SPECIALS): a washer stands on each reel she is sure to wash, on a row of its own."""
        self.special = self.config.specials.get(self.get_current_betmode().get_name())
        if not self.special or self.gauge_level is not None:
            return
        for reel in get_random_outcome(self.special["reels"]):
            self.board[reel][random.randrange(self.config.num_rows[reel])] = self.create_symbol("W")

    def wash_reels(self) -> None:
        """Every washer on the board turns its whole reel wild, with a multiplier. In the bonus a wash is never below the
        gauge, and each one turns the gauge up a step before the next."""
        pad = 1 if self.config.include_padding else 0
        self.washed, washes = {}, []
        for reel in range(self.config.num_reels):
            row = next((r for r, sym in enumerate(self.board[reel]) if sym.name == "W"), None)
            if row is None:
                continue
            least = 0
            if self.gauge_level is not None:
                least = self.config.gauge[self.gauge_level]
                self.gauge_level = min(self.gauge_level + 1, len(self.config.gauge) - 1)
            table = self.special["mults"] if self.special and self.gauge_level is None else self.config.wash_mults
            if self.special and self.get_current_distribution_conditions().get("force_wincap"):
                table = {50: 1, 100: 2}  # the rounds that reach the max win are looked for where they are
            mult = get_random_outcome({m: w for m, w in table.items() if m >= least})
            for r in range(self.config.num_rows[reel]):
                self.board[reel][r] = self.create_symbol("W")
            self.washed[reel] = mult
            washes.append({"reel": reel, "row": row + pad, "multiplier": mult})
        if washes:
            wash_event(self, washes)

    def evaluate_ways_board(self):
        """1,024 ways. The multipliers of the washed reels a win runs through are ADDED together, then multiply it."""
        self.win_data = Ways.get_ways_data(self.config, self.board)
        total = 0
        for win in self.win_data["wins"]:
            mult = sum(m for reel, m in self.washed.items() if reel < win["kind"]) or 1
            win["meta"]["winWithoutMult"] = win["win"]
            win["meta"]["symbolMult"] = mult
            win["win"] = round(win["win"] * mult, 2)
            total += win["win"]
        self.win_data["totalWin"] = round(total, 2)
        if total > 0:
            Ways.record_ways_wins(self)
            self.win_manager.update_spinwin(self.win_data["totalWin"])
        Ways.emit_wayswin_events(self)
