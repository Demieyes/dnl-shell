import random
from game_calculations import GameCalculations
from game_events import bomb_event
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
        and multiplies its win (in Super and Top free spins they add to a total that never resets, and the total multiplies)."""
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
            keep = self.gametype == self.config.freegame_type and self.config.bonus_tiers[min(max(self.trigger_count, 4), 6)]["keep"]
            self.bomb_total = self.bomb_total + add if keep else add
            mult = self.bomb_total
            after = round(before * mult, 1)
            self.win_manager.set_spin_win(after)
            bomb_event(self, bombs, before, add, mult, after, keep)
            update_tumble_win_event(self)
            self.evaluate_wincap()
        if self.win_manager.spin_win > 0:
            set_win_event(self)
        set_total_event(self)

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
        """A feature spin: bombs on random cells that hold a paying symbol."""
        cells = [(r, w) for r in range(self.config.num_reels) for w in range(self.config.num_rows[r])
                 if self.board[r][w].name not in ("S", "M")]
        have = len(self.board_bombs())
        for r, w in random.sample(cells, max(0, min(count - have, len(cells)))):
            sym = self.create_symbol("M")
            sym.assign_attribute({"multiplier": get_random_outcome(table)})
            self.board[r][w] = sym
        self.get_special_symbols_on_board()
