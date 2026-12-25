import random
from game_calculations import GameCalculations
from game_events import special_event, load_event, hook_event, horn_event
from src.calculations.scatter import Scatter
from src.calculations.statistics import get_random_outcome
from src.events.events import set_win_event, set_total_event, fs_trigger_event, update_freespin_event, update_global_mult_event, reveal_event

LOWS = ["L1", "L2", "L3", "L4", "L5"]
HIGHS = ["H1", "H2", "H3", "H4"]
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

    def shift_to(self, gear):
        gear = min(gear, len(self.config.gears) - 1)
        if gear != self.gear:
            self.gear = gear
            self.global_multiplier = self.config.gears[gear]
            update_global_mult_event(self)

    def place(self, name, count, over):
        """`count` cells in all hold the symbol afterwards; returns the cells that changed."""
        have = len(self.cells(lambda n: n == name))
        free = self.cells(over)
        cells = random.sample(free, max(0, min(count - have, len(free))))
        for r, w in cells:
            self.board[r][w] = self.create_symbol(name)
        self.get_special_symbols_on_board()
        return cells

    def spin(self):
        """One spin, special or not: the reveal, what the special does, then every drop with its gear."""
        self.pick_special()
        self.draw_board(emit_event=False)
        if "nitro" in self.kinds:  # never fires for nothing: 8 of a kind are on the board
            low = random.random() < 0.87
            name = random.choice(LOWS if low else HIGHS)
            if "load" not in self.kinds:
                self.place(name, 8, lambda n: n not in (name, "S"))
        reveal_event(self)
        if "nitro" in self.kinds:
            self.shift_to(max(self.gear, random.randint(1, 3)))
        if "load" in self.kinds:
            name = random.choice(HIGHS if random.random() < 0.35 else LOWS)
            cells = self.place(name, random.randint(8, 11), lambda n: n not in (name, "S"))
            if cells:
                load_event(self, name, cells)
        if "hook" in self.kinds:
            cells = self.place("W", random.randint(2, 4), lambda n: n not in ("W", "S"))
            hook_event(self, cells)
        horns = 3 if "horn" in self.kinds else 0
        blown = False
        self.pay()
        while not self.wincap_triggered:
            if self.win_data["totalWin"] > 0:
                self.tumble_game_board()
                self.shift_to(self.gear + 1)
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

    def pay(self):
        self.win_data = Scatter.get_scatterpay_wins(self.config, self.board, global_multiplier=self.global_multiplier)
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
