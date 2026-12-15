import random
from game_calculations import GameCalculations
from game_events import bomb_event, super_event
from src.calculations.scatter import Scatter
from src.calculations.statistics import get_random_outcome
from src.events.events import set_win_event, set_total_event, fs_trigger_event, update_freespin_event, reveal_event, update_tumble_win_event


class GameExecutables(GameCalculations):
    def get_scatterpays_update_wins(self):
        self.win_data = Scatter.get_scatterpay_wins(self.config, self.board, global_multiplier=1)
        Scatter.record_scatter_wins(self)
        self.win_manager.tumble_win = self.win_data["totalWin"]
        self.win_manager.update_spinwin(self.win_data["totalWin"])

    def play_tumbles(self):
        """One reveal and all its tumbles, then the bombs: if the sequence won, every bomb on the board adds up
        and multiplies its win (in the free spins they add to the bomb total, and the total multiplies)."""
        self.get_scatterpays_update_wins()
        self.emit_tumble_win_events()
        while self.win_data["totalWin"] > 0 and not self.wincap_triggered:
            self.tumble_game_board()
            self.get_scatterpays_update_wins()
            self.emit_tumble_win_events()
        bombs = self.board_bombs()
        before = self.win_manager.spin_win
        if before > 0 and bombs and not self.wincap_triggered:
            add = sum(b["value"] for b in bombs)
            if self.gametype == self.config.freegame_type:
                self.bomb_total += add
                mult = self.bomb_total
            else:
                mult = add
            after = round(before * mult, 1)
            self.win_manager.set_spin_win(after)
            bomb_event(self, bombs, before, add, self.bomb_total if self.gametype == self.config.freegame_type else mult, after)
            update_tumble_win_event(self)
            self.evaluate_wincap()
        if self.win_manager.spin_win > 0:
            set_win_event(self)
        set_total_event(self)

    def reveal(self):
        """Draw the board; on a bonus trigger in the main game, some of its bonus symbols may be super ones."""
        self.draw_board(emit_event=False)
        supers = self.get_current_distribution_conditions().get("supers")
        scatters = self.special_syms_on_board.get("scatter", [])
        if supers and self.gametype == self.config.basegame_type and len(scatters) >= 4:
            n = min(int(get_random_outcome(supers)), len(scatters))
            for p in random.sample(scatters, n):
                self.board[p["reel"]][p["row"]] = self.create_symbol("Z")
            self.get_special_symbols_on_board()
        reveal_event(self)

    def pay_supers(self):
        """At a bonus trigger: the super bonus symbols among the bonus symbols pay their prize at once."""
        supers = self.special_syms_on_board.get("super", [])
        if not supers:
            return
        prize = self.config.super_prizes[min(len(supers), 4)]
        self.win_manager.reset_spin_win()  # the spin's own win is already counted
        self.win_manager.update_spinwin(prize)
        self.win_manager.update_gametype_wins(self.gametype)
        self.win_manager.reset_spin_win()
        self.record({"supers": str(len(supers)), "gametype": self.gametype})
        super_event(self, supers, prize)
        self.evaluate_wincap()

    def update_freespin_amount(self, scatter_key: str = "scatter"):
        table = self.config.freespin_triggers[self.gametype]
        count = min(self.count_special_symbols(scatter_key), max(table))
        self.tot_fs = table[count]
        base = self.gametype == self.config.basegame_type
        fs_trigger_event(self, basegame_trigger=base, freegame_trigger=not base)

    def update_freespin(self) -> None:
        self.fs += 1
        update_freespin_event(self)
        self.win_manager.reset_spin_win()
        self.win_data = {}

    def place_bombs(self, count: int, table: dict):
        """A feature spin: bombs on random cells that are not bonus symbols."""
        cells = [(r, w) for r in range(self.config.num_reels) for w in range(self.config.num_rows[r])
                 if self.board[r][w].name not in ("S", "Z", "M")]
        have = len(self.board_bombs())
        for r, w in random.sample(cells, max(0, min(count - have, len(cells)))):
            sym = self.create_symbol("M")
            sym.assign_attribute({"multiplier": get_random_outcome(table)})
            self.board[r][w] = sym
        self.get_special_symbols_on_board()
