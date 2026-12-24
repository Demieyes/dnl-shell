"""Her five spells, and the ways evaluation."""

import random
from game_calculations import GameCalculations
from game_events import move_event, spots_event
from src.calculations.ways import Ways
from src.calculations.statistics import get_random_outcome


class GameExecutables(GameCalculations):

    def evaluate_ways_board(self):
        self.win_data = Ways.get_ways_data(self.config, self.board)
        if self.win_data["totalWin"] > 0:
            Ways.record_ways_wins(self)
            self.win_manager.update_spinwin(self.win_data["totalWin"])
        Ways.emit_wayswin_events(self)

    def wild_mult(self, default: dict) -> int:
        return get_random_outcome(self.get_current_distribution_conditions().get("wild_mults", default))

    def put_spell(self, name: str = None):
        """A spell symbol on a free cell of reels 2 to 6 (never on a wild, a bonus symbol or another spell)."""
        name = name or get_random_outcome(self.config.spells)
        taken = ("W", "S", *self.config.spells)
        free = [(r, row) for r in self.config.wild_reels for row in range(self.config.num_rows[r]) if self.board[r][row].name not in taken]
        if not free:
            return None
        reel, row = random.choice(free)
        self.board[reel][row] = self.create_symbol(name)
        return name, (reel, row)

    def cast(self, spell, power: int, mults: dict) -> None:
        """Casts a spell on the board as it stands and tells the front end. Bonus symbols and spells still waiting to be
        cast are never covered. A wild that lands on a wild adds its multiplier to it (Dylan, Dec 2026: x2, x3 ...), and in
        the bonus one that lands where a wild stood on an earlier spin adds to what that spot remembers."""
        if spell is None:
            return
        name, origin = spell
        reels, rows, power = self.config.wild_reels, self.config.num_rows, max(1, min(5, power))
        level = self.config.spell_power[name][power - 1]
        safe = ("S", *self.config.spells)
        open_cell = lambda r, row: (r, row) == origin or self.board[r][row].name not in safe
        cells, changes, swept = [origin], [], []
        if name == "M1":  # Frog Rain
            low, high = level
            pool = [(r, row) for r in reels for row in range(rows[r]) if (r, row) != origin and open_cell(r, row)]
            cells += random.sample(pool, min(len(pool), random.randint(low, high)))
        elif name == "M2":  # Broom Crash
            # her row first; at low power she only gets part of the way across, always through the spell itself
            other = random.sample([row for row in range(rows[0]) if row != origin[1]], 1)[0]
            for row, wide in ((origin[1], min(level, len(reels))), (other, level - len(reels))):
                if wide <= 0:
                    continue
                lefts = [i for i in range(len(reels) - wide + 1) if row == other or origin[0] in reels[i : i + wide]]
                left = random.choice(lefts)
                swept.append(row)
                cells += [(r, row) for r in reels[left : left + wide] if (r, row) != origin and open_cell(r, row)]
        elif name == "M4":  # Boil Over
            # the goo rises from the bottom of the reel; the spell itself always turns wild
            other = random.choice([r for r in reels if r != origin[0]])
            for r, tall in ((origin[0], min(level, rows[origin[0]])), (other, level - rows[origin[0]])):
                if tall <= 0:
                    continue
                swept.append(r)
                cells += [(r, row) for row in range(rows[r] - tall, rows[r]) if (r, row) != origin and open_cell(r, row)]
        elif name == "M5":  # Oops!
            high = get_random_outcome({"H1": 10, "H2": 20, "H3": 30, "H4": 40})
            lows = random.sample(["L1", "L2", "L3", "L4", "L5"], level)
            for r in range(self.config.num_reels):
                for row in range(rows[r]):
                    if self.board[r][row].name in lows:
                        self.board[r][row] = self.create_symbol(high)
                        changes.append((r, row, high))
        touched = []
        for r, row in cells:
            mult = 1 if name == "M3" else self.wild_mult(mults)
            mult += self.board[r][row].multiplier if self.board[r][row].name == "W" else self.spots.get((r, row), 0)
            touched.append(self.set_wild(r, row, mult))
        if name == "M3":  # Cat Attack: every wild on the board, the spell's own included
            touched = [
                self.set_wild(r, row, self.board[r][row].multiplier + level)
                for r in reels for row in range(rows[r]) if self.board[r][row].name == "W"
            ]
        if name == "M2":
            swept = [row + (1 if self.config.include_padding else 0) for row in swept]
        move_event(self, name, origin, touched, changes, power, swept)

    def charge_wilds(self) -> None:
        """The bonus: a wild that came in on the reels adds what its spot remembers."""
        for r in self.config.wild_reels:
            for row in range(self.config.num_rows[r]):
                if self.board[r][row].name == "W" and (r, row) in self.spots:
                    self.set_wild(r, row, self.board[r][row].multiplier + self.spots[(r, row)])

    def keep_spots(self) -> None:
        """The bonus: every wild on the board leaves its multiplier in its spot for the next wild that lands there."""
        new = {(r, row): self.board[r][row].multiplier for r in self.config.wild_reels for row in range(self.config.num_rows[r]) if self.board[r][row].name == "W"}
        if new:
            self.spots.update(new)
            spots_event(self, self.spots)

    def set_wild(self, reel: int, row: int, mult: int) -> dict:
        mult = min(int(mult), self.config.max_wild_mult)
        self.board[reel][row] = self.create_symbol("W")
        self.board[reel][row].assign_attribute({"multiplier": mult})
        return {"reel": reel, "row": row, "mult": mult}
