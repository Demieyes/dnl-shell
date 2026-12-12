from game_calculations import GameCalculations
from src.calculations.scatter import Scatter
from game_events import fire_boost_event
from src.events.events import set_win_event, set_total_event, fs_trigger_event, update_global_mult_event, update_freespin_event


class GameExecutables(GameCalculations):
    def collect_cans(self):
        cans = self.new_cans()
        if cans:
            before = self.global_multiplier
            self.global_multiplier += sum(c["value"] for c in cans)
            fire_boost_event(self, cans, before)

    def set_end_tumble_event(self):
        if self.win_manager.spin_win > 0:
            set_win_event(self)
        set_total_event(self)

    def update_freespin_amount(self, scatter_key: str = "scatter"):
        table = self.config.freespin_triggers[self.gametype]
        count = min(self.count_special_symbols(scatter_key), max(table))
        self.tot_fs = table[count]
        base = self.gametype == self.config.basegame_type
        fs_trigger_event(self, basegame_trigger=base, freegame_trigger=not base)

    def get_scatterpays_update_wins(self):
        self.win_data = Scatter.get_scatterpay_wins(self.config, self.board, global_multiplier=self.global_multiplier)
        Scatter.record_scatter_wins(self)
        self.win_manager.tumble_win = self.win_data["totalWin"]
        self.win_manager.update_spinwin(self.win_data["totalWin"])

    def update_freespin(self) -> None:
        """Before each free spin. The fire multiplier is NOT reset: it carries through the whole bonus."""
        self.fs += 1
        update_freespin_event(self)
        update_global_mult_event(self)
        self.win_manager.reset_spin_win()
        self.tumblewin_mult = 0
        self.win_data = {}

    def play_tumbles(self):
        """One reveal and all its tumbles. The fire multiplier rises by one with every tumble."""
        self.spent_cans = set()
        self.collect_cans()
        self.get_scatterpays_update_wins()
        self.emit_tumble_win_events()
        while self.win_data["totalWin"] > 0 and not self.wincap_triggered:
            self.tumble_game_board()
            self.update_global_mult()
            self.collect_cans()
            self.get_scatterpays_update_wins()
            self.emit_tumble_win_events()
        self.set_end_tumble_event()
        self.win_manager.update_gametype_wins(self.gametype)
