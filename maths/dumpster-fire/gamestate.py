from game_override import GameStateOverride
from src.events.events import update_global_mult_event


class GameState(GameStateOverride):
    def run_spin(self, sim: int, simulation_seed=None):
        self.reset_seed(sim)
        self.repeat = True
        while self.repeat:
            self.reset_book()
            self.draw_board()
            if self.global_multiplier > 1:
                update_global_mult_event(self)
            self.play_tumbles()
            if self.check_fs_condition() and self.check_freespin_entry():
                self.trigger_count = self.count_special_symbols("scatter")
                self.run_freespin_from_base()
            self.evaluate_finalwin()
            self.check_repeat()
        self.imprint_wins()

    def run_freespin(self):
        self.reset_fs_spin()
        while self.fs < self.tot_fs:
            self.update_freespin()
            self.draw_board()
            self.play_tumbles()
            if self.check_fs_condition():
                self.update_fs_retrigger_amt()
        self.end_freespin()
