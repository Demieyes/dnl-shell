import random
from game_calculations import GameCalculations
from game_events import dice_roll_event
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
        """One reveal and all its tumbles; if the sequence won, the god may throw the dice."""
        self.get_scatterpays_update_wins()
        self.emit_tumble_win_events()
        while self.win_data["totalWin"] > 0 and not self.wincap_triggered:
            self.tumble_game_board()
            self.get_scatterpays_update_wins()
            self.emit_tumble_win_events()
        before = self.win_manager.spin_win
        if before > 0 and not self.wincap_triggered:
            self.throw_dice(before)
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

    def throw_dice(self, before):
        """One fair die to four, read side by side. A spin's win is multiplied by the roll; in a bonus by the running total."""
        conditions = self.get_current_distribution_conditions()
        free = self.gametype == self.config.freegame_type
        spec = conditions["bonus_roll"] if free else conditions["roll"]
        if random.random() >= spec["chance"]:
            return
        dice = [random.randint(1, 6) for _ in range(get_random_outcome(spec["dice"]))]
        value = int("".join(map(str, dice)))
        self.roll_total = self.roll_total + value if free else value
        after = round(before * self.roll_total, 1)
        self.win_manager.set_spin_win(after)
        dice_roll_event(self, dice, before, self.roll_total, after, free)
        update_tumble_win_event(self)
        self.evaluate_wincap()
