from game_override import GameStateOverride


class GameState(GameStateOverride):
    def run_spin(self, sim: int, simulation_seed=None):
        self.reset_seed(sim)
        self.repeat = True
        while self.repeat:
            self.reset_book()
            conditions = self.get_current_distribution_conditions()
            self.spin()
            if self.check_fs_condition() and self.check_freespin_entry():
                self.trigger_count = min(self.count_special_symbols("scatter"), 6)
                self.record({"kind": str(self.trigger_count), "symbol": "scatter", "gametype": self.gametype})
                self.update_freespin_amount()
                self.run_freespin()
            self.evaluate_finalwin()
            self.check_repeat()
            if not self.repeat and self.get_current_betmode_distributions().get_win_criteria() is None:
                if conditions.get("no_zero") and self.final_win == 0:
                    self.repeat = True
                elif self.trigger_count and self.final_win < 5:  # house rule: the bonus never fizzles out completely
                    self.repeat = True
                elif self.trigger_count and self.final_win >= 1000:
                    self.record({"huge": "1", "gametype": self.gametype})
                elif self.trigger_count and self.final_win >= 500:
                    self.record({"big": "1", "gametype": self.gametype})
                elif not self.trigger_count and self.final_win > self.get_current_betmode().get_cost():
                    self.record({"profit": "1", "gametype": self.gametype})
        self.imprint_wins()

    def run_freespin(self):
        """The bonuses: a Big Rig that has landed stays to the end, parks somewhere new each spin and never loses its number."""
        self.reset_fs_spin()
        while self.fs < self.tot_fs and not self.wincap_triggered:
            self.update_freespin()
            self.spin()
        self.end_freespin()
