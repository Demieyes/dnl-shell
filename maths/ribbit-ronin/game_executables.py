"""The Cut, and the ways it pays."""

import random

from game_calculations import GameCalculations
from game_events import slash_event
from src.calculations.statistics import get_random_outcome
from src.calculations.ways import Ways

REELS, ROWS = 6, 5
NICK = 0.3  # a line that only nicks a cell's corner (under 0.3 of its width) does not cut it


def line_cells(left: float, right: float) -> list:
    """The cells a straight line from (0, left) to (REELS, right) runs through, in rows from the top of the window."""
    cells, steps = [], 200
    for reel in range(REELS):
        seen = {}
        for k in range(steps):
            row = int(left + (right - left) * (reel + (k + 0.5) / steps) / REELS)
            seen[row] = seen.get(row, 0) + 1 / steps
        cells += [(reel, row) for row, share in sorted(seen.items()) if share >= NICK]
    return cells


MIDS = [r + 0.5 for r in range(ROWS)]
LINES = {(a, b): line_cells(a, b) for a in MIDS for b in MIDS}
LINE_PARTS = {line: 1 if line[0] == line[1] else 2 for line in LINES}  # slanted cuts twice as likely as flat ones
FLAT = [(a, a) for a in MIDS]  # five flat cuts take in every cell of the board


class GameExecutables(GameCalculations):

    def slash(self, count: int, turns: str, full: bool = False, gold: bool = False, free: bool = False) -> None:
        """He makes `count` different cuts. Every cut symbol turns into one symbol, picked once for the spin. A wild on the line
        stays wild (it counts as that symbol anyway). He never cuts through a bonus symbol: he picks a line that misses them all, so a cut
        always runs through all six reels and always pays. With `gold` the last cut is golden: some of its symbols carry a multiplier."""
        table, self.cut_multi = self.config.bonus_multis if free else self.config.multis, 1
        if full:
            lines, symbol = random.sample(FLAT, len(FLAT)), "H1"
        else:
            lines, clear = [], {line: part for line, part in LINE_PARTS.items() if all(self.board[x][y].name != "S" for x, y in LINES[line])}
            count = min(count, len(clear))
            while len(lines) < count:
                line = get_random_outcome(clear)
                if line not in lines:
                    lines.append(line)
            symbol = get_random_outcome(self.config.turns[turns])
        done, cuts = set(), []
        for left, right in lines:
            cells = [c for c in LINES[(left, right)] if self.board[c[0]][c[1]].name != "W"]
            for reel, row in cells:
                if (reel, row) not in done:
                    self.board[reel][row] = self.create_symbol(symbol)
                    done.add((reel, row))
            cuts.append({"left": left, "right": right, "cells": cells})
        multis = []
        if gold and not full and cuts and cuts[-1]["cells"]:
            cuts[-1]["gold"] = True
            reels = sorted({x for x, _ in cuts[-1]["cells"]})
            for reel in sorted(random.sample(reels, min(len(reels), get_random_outcome(table["count"])))):
                row = random.choice([y for x, y in cuts[-1]["cells"] if x == reel])
                multis.append((reel, row, get_random_outcome(table["value"])))
                self.cut_multi *= multis[-1][2]
        total = self.cut_multi
        if free:
            # the bonus's multiplier starts at x1 and every golden cut is added to it (the first takes its place)
            if multis:
                self.bonus_multi = total if self.bonus_multi == 1 else self.bonus_multi + total
            self.cut_multi = self.bonus_multi
        slash_event(self, cuts, symbol, multis, total, self.bonus_multi if free else 0)

    def evaluate_ways_board(self):
        self.win_data = Ways.get_ways_data(self.config, self.board, global_multiplier=self.cut_multi, multiplier_strategy="global")
        if self.win_data["totalWin"] > 0:
            Ways.record_ways_wins(self)
            self.win_manager.update_spinwin(self.win_data["totalWin"])
        Ways.emit_wayswin_events(self)
