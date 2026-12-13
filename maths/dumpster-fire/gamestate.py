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
            if not self.repeat:
                conditions = self.get_current_distribution_conditions()
                cost = self.get_current_betmode().get_cost()
                fixed = self.get_current_betmode_distributions().get_win_criteria() is not None
                # the one-spin features never pay nothing
                if conditions.get("no_zero") and self.final_win == 0:
                    self.repeat = True
                # house rule: the top bonus (6+ bonus symbols) never pays less than 1,000x, nor less than twice the price
                elif not fixed and self.config.royal_floor and self.trigger_count >= 6 and self.final_win < max(self.config.royal_floor, 2 * cost):
                    self.repeat = True
                # house rule: no bonus pays nothing (at least 1x the bet)
                elif not fixed and self.trigger_count >= 4 and self.final_win < 1:
                    self.repeat = True
                elif not self.repeat and not fixed:
                    if self.trigger_count == 0 and not conditions.get("start_mult") and self.final_win > cost:
                        self.record({"profit": "1", "gametype": self.gametype})
                    if self.final_win >= 5000:
                        self.record({"big": "1", "gametype": self.gametype})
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
