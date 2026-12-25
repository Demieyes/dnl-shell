import random
from game_calculations import GameCalculations
from game_events import special_event, load_event, hook_event, horn_event, hitch_event, _at as cells_at
from src.calculations.scatter import Scatter
from src.calculations.statistics import get_random_outcome
from src.events.events import set_win_event, set_total_event, fs_trigger_event, update_freespin_event, reveal_event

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

    def park_rig(self):
        """The Big Rig on this board: always in NIGHT HAUL, always with NITRO, now and then in any other spin."""
        free = self.gametype == self.config.freegame_type
        if not free:
            self.rig = 0
            if "nitro" not in self.kinds and random.random() >= self.config.rig_chance:
                return
            self.rig = get_random_outcome(self.config.rig_values)
        if self.rig >= self.config.rig_grows:
            c = random.randrange(self.config.num_reels - 1)
            at = [(c, 3), (c, 4), (c + 1, 3), (c + 1, 4)]
        else:
            at = [random.choice(self.cells(lambda n: n != "S"))]
        for r, w in at:
            self.board[r][w] = self.create_symbol("R")
            self.board[r][w].multiplier = self.rig
        self.get_special_symbols_on_board()

    def hitch(self):
        """The rig pulls in every loaded wild on the board; NITRO doubles it, once, the first time."""
        if not self.rig:
            return
        cells = self.cells(lambda n: n == "W")
        if not cells and not self.nitro:
            return
        start = self.rig
        self.rig = (self.rig + sum(self.board[r][w].multiplier for r, w in cells)) * (2 if self.nitro else 1)
        rig = self.cells(lambda n: n == "R")
        hitch_event(self, cells, rig, start, self.nitro)
        self.nitro = False
        for r, w in cells:
            self.board[r][w] = self.create_symbol("P")
        for r, w in rig:
            self.board[r][w].multiplier = self.rig

    def spin(self):
        """One spin, special or not: the reveal, what the special does, then every drop until nothing wins."""
        self.pick_special()
        self.draw_board(emit_event=False)
        self.park_rig()
        self.nitro = "nitro" in self.kinds
        if self.nitro and "load" not in self.kinds:  # never fires for nothing: with the rig, 8 of a kind are on the board
            self.place(random.choice(LOWS if random.random() < .87 else HIGHS), 7)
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

    def tumble_game_board(self):
        """The SDK lists the winning cells as cleared; the horn's cells have no win and the Big Rig is never cleared, so list what really goes."""
        gone = [(r, w) for r, col in enumerate(self.board) for w, s in enumerate(col) if s.explode]
        super().tumble_game_board()
        self.book.events[-1]["explodingSymbols"] = cells_at(self, gone)

    def pay(self):
        self.hitch()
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
