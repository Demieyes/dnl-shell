import random
from game_calculations import GameCalculations
from game_events import special_event, load_event, hook_event, horn_event, hitch_event, rigs_event, _at as cells_at
from src.calculations.scatter import Scatter
from src.calculations.statistics import get_random_outcome
from src.events.events import set_win_event, set_total_event, fs_trigger_event, update_freespin_event, reveal_event, tumble_board_event

LOWS = ["L1", "L2", "L3", "L4", "L5"]
HIGHS = ["H1", "H2", "H3", "H4"]
KEEP = ("S", "W", "P", "R")  # a special never lands on these
ALL = ["horn", "nitro", "hook", "load"]


class GameExecutables(GameCalculations):
    def pick_special(self):
        """Does this spin turn special, and into what? Decided before the board is drawn."""
        c = self.get_current_distribution_conditions()
        p, table = c["special"][self.gametype], c.get("kinds", self.config.special_kinds)
        self.kinds = []
        if random.random() < p:
            kind = get_random_outcome(table)
            self.kinds = list(ALL) if kind == "convoy" else [kind]
            self.record({"special": kind, "gametype": self.gametype})
            special_event(self, self.kinds)

    def place(self, name, count):
        """`count` cells in all hold the symbol afterwards; returns the cells that changed."""
        have = len(self.cells(lambda n: n == name))
        free = self.cells(lambda n: n != name and n not in KEEP)
        cells = random.sample(free, max(0, min(count - have, len(free))))
        for r, w in cells:
            self.board[r][w] = self.create_symbol(name)
        self.get_special_symbols_on_board()
        return cells

    def squares(self, cell=None):
        """2x2 places on the board (each as four cells, the lower two last); with a cell, those that hold it."""
        out = [[(c, r), (c + 1, r), (c, r + 1), (c + 1, r + 1)] for c in range(self.config.num_reels - 1) for r in range(self.config.num_rows[0] - 1)]
        return [q for q in out if cell in q] if cell else out

    def drive_onto(self, rig, cells):
        rig["cells"] = cells
        for r, w in cells:
            self.board[r][w] = self.create_symbol("R")
            self.board[r][w].multiplier = rig["value"]

    def park_rigs(self):
        """The Big Rigs on this board. A bonus keeps the ones it has, somewhere new each spin; NITRO always brings one; any other spin has one now and then."""
        c = self.get_current_distribution_conditions()
        if self.gametype != self.config.freegame_type:
            self.rigs = []
        chance = c.get("rig", self.config.rig_chance if self.gametype != self.config.freegame_type else self.config.rig_chance_free)
        if not self.rigs and ("nitro" in self.kinds or random.random() < chance):
            self.rigs = [self.new_rig(0)]
            if random.random() < c.get("rig2", 0):
                self.rigs.append(self.new_rig(1))
        taken = set(self.cells(lambda n: n == "S"))
        for rig in sorted(self.rigs, key=lambda q: -q["value"]):
            if rig["value"] >= self.grows():
                free = [q for q in self.squares() if not taken & set(q)]
                cells = random.choice(free) if free else [random.choice([q for q in self.cells(lambda n: True) if q not in taken])]
            else:
                cells = [random.choice([q for q in self.cells(lambda n: True) if q not in taken])]
            self.drive_onto(rig, cells)
            taken |= set(cells)
        self.get_special_symbols_on_board()

    def grow(self):
        """A rig that has reached 20 takes up 2x2 where it stands, over whatever is there but a bonus symbol or another rig."""
        for rig in self.rigs:
            if rig["value"] < self.grows() or len(rig["cells"]) == 4:
                continue
            blocked = set(self.cells(lambda n: n in ("S", "R"))) - set(rig["cells"])
            free = [q for q in self.squares(rig["cells"][0]) if not blocked & set(q)]
            if free:
                self.drive_onto(rig, random.choice(free))

    def grows(self):
        """The number at which a rig takes up 2x2 (higher in PEDAL DOWN, where every wild is loaded)."""
        return self.get_current_distribution_conditions().get("grows", self.config.rig_grows)

    def big(self):
        """The 2x2 rigs (none in PEDAL DOWN, which has nothing but wilds to win with)."""
        if not self.get_current_distribution_conditions().get("dump", True):
            return []
        return [rig for rig in self.rigs if len(rig["cells"]) == 4]

    def pile(self):
        """PEDAL DOWN: a rig that has just grown never stands with only eight wilds: ten at least, which pays back the price."""
        wilds = sum(self.config.big_counts if len(rig["cells"]) == 4 else 1 for rig in self.rigs)
        others = self.cells(lambda n: n in ("P", "W"))
        return self.place("P", 10 - wilds) if wilds + len(others) < 10 else []

    def dump(self):
        """A 2x2 Big Rig never stands on a dead board: enough of one symbol for a win with it, now and then a good one."""
        name = random.choice(HIGHS if random.random() < self.config.big_high else LOWS)
        return name, self.place(name, get_random_outcome(self.config.big_load) - self.config.big_counts)

    def hitch(self):
        """The rigs pull in every loaded wild on the board, each the ones nearest to it; NITRO doubles them, once, the first time."""
        if not self.rigs:
            return
        cells = self.cells(lambda n: n == "W")
        if not cells and not self.nitro:
            return
        before = [rig["value"] for rig in self.rigs]
        hooked = []
        for r, w in cells:  # with two rigs each load goes to the nearer one
            rig = min(self.rigs, key=lambda q: (min((r - c) ** 2 + (w - d) ** 2 for c, d in q["cells"]), q["id"]))
            rig["value"] += self.board[r][w].multiplier
            hooked.append(rig["id"])
        if self.nitro:
            for rig in self.rigs:
                rig["value"] *= 2
        values = {q: self.board[q[0]][q[1]] for q in cells}
        self.grow()
        shown = {q: self.board[q[0]][q[1]] for q in cells}
        for (r, w), sym in values.items():  # the event reads the loads' own numbers, also of one the rig has just grown over
            self.board[r][w] = sym
        hitch_event(self, cells, hooked, before, self.nitro)
        self.nitro = False
        for (r, w), sym in shown.items():
            self.board[r][w] = sym if sym.name == "R" else self.create_symbol("P")
        for rig in self.rigs:
            for r, w in rig["cells"]:
                self.board[r][w].multiplier = rig["value"]

    def spin(self):
        """One spin, special or not: the reveal, what the special does, then every drop until nothing wins."""
        self.pick_special()
        self.draw_board(emit_event=False)
        self.guarantee()
        self.park_rigs()
        self.nitro = "nitro" in self.kinds
        if self.big():
            self.dump()
        elif self.nitro and "load" not in self.kinds:  # never fires for nothing: with the rig, 8 of a kind are on the board
            self.place(random.choice(LOWS if random.random() < .87 else HIGHS), 7)
        if self.rigs:
            rigs_event(self)
        reveal_event(self)
        if "load" in self.kinds:
            name = random.choice(HIGHS if random.random() < 0.35 else LOWS)
            cells = self.place(name, random.randint(8, 11))
            if cells:
                load_event(self, name, cells)
        if "hook" in self.kinds:
            have = self.cells(lambda n: n == "W")
            self.small_loads = True
            cells = self.place("W", len(have) + random.randint(1, 2))
            self.small_loads = False
            hook_event(self, cells)
        horns = 3 if "horn" in self.kinds else 0
        blown = False
        self.pay()
        while not self.wincap_triggered:
            if self.win_data["totalWin"] > 0:
                self.tumble_game_board()
            elif horns and not (blown and self.win_manager.spin_win > 0):
                # the horn blows until something wins, three times at most
                horns, blown = horns - 1, True
                names = random.sample(LOWS, random.randint(2, 3))
                cells = self.cells(lambda n: n in names)
                if not cells:
                    continue
                for r, w in cells:
                    self.board[r][w].explode = True
                horn_event(self, names, cells)
                self.tumble_game_board()
            else:
                break
            self.pay()
        if self.win_manager.spin_win > 0:
            set_win_event(self)
        set_total_event(self)
        self.win_manager.update_gametype_wins(self.gametype)

    def guarantee(self):
        """LOADED UP and PEDAL DOWN: this many loaded wilds at least."""
        n = self.get_current_distribution_conditions().get("wilds")
        if n and self.gametype == self.config.basegame_type:
            self.place("W", get_random_outcome(n))

    def tumble_game_board(self):
        """What has exploded goes, the rest falls and new symbols drop in from the strip. The Big Rigs stand still: the others fall past behind them."""
        gone = [(r, w) for r, col in enumerate(self.board) for w, s in enumerate(col) if s.explode]
        parked = {q: self.board[q[0]][q[1]] for rig in self.rigs for q in rig["cells"]}
        self.new_symbols_from_tumble = [[] for _ in self.board]
        for r, col in enumerate(self.board):
            stay = [s for w, s in enumerate(col) if not s.explode and (r, w) not in parked]
            need = len(col) - len(stay) - sum(q[0] == r for q in parked)
            if not need:
                continue
            strip, fresh = self.reelstrip[r], [self.top_symbols[r]]
            for _ in range(need):
                self.reel_positions[r] = (self.reel_positions[r] - 1) % len(strip)
                fresh.insert(0, self.create_symbol(strip[(self.reel_positions[r] - 1) % len(strip)]))
            self.top_symbols[r], falling = fresh[0], fresh[1:] + stay
            self.new_symbols_from_tumble[r] = fresh[:-1]
            self.board[r] = [parked[(r, w)] if (r, w) in parked else falling.pop(0) for w in range(len(col))]
        self.get_special_symbols_on_board()
        tumble_board_event(self)
        self.book.events[-1]["explodingSymbols"] = cells_at(self, gone)

    def pay(self):
        small = [rig["id"] for rig in self.rigs if len(rig["cells"]) == 1]
        self.hitch()
        if not self.get_current_distribution_conditions().get("dump", True) and any(len(rig["cells"]) == 4 and rig["id"] in small for rig in self.rigs):
            cells = self.pile()
            if cells:
                load_event(self, "P", cells)
        self.win_data = self.eight_anywhere()
        if self.win_data["totalWin"] == 0 and any(rig["id"] in small for rig in self.big()):
            # it has just grown, over nothing that wins: it drops its load on the board
            name, cells = self.dump()
            if cells:
                load_event(self, name, cells)
                self.win_data = self.eight_anywhere()
        Scatter.record_scatter_wins(self)
        self.win_manager.tumble_win = self.win_data["totalWin"]
        self.win_manager.update_spinwin(self.win_data["totalWin"])
        self.emit_tumble_win_events()

    def update_freespin_amount(self, scatter_key: str = "scatter"):
        table = self.config.freespin_triggers[self.gametype]
        self.tot_fs = table[min(self.count_special_symbols(scatter_key), max(table))]
        fs_trigger_event(self, basegame_trigger=True, freegame_trigger=False)

    def update_freespin(self) -> None:
        self.fs += 1
        update_freespin_event(self)
        self.win_manager.reset_spin_win()
        self.win_data = {}
