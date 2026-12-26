import random
from game_override import GameStateOverride
from src.events.events import reveal_event


class GameState(GameStateOverride):
    def run_spin(self, sim: int, simulation_seed=None):
        self.reset_seed(sim)
        self.repeat = True
        while self.repeat:
            self.reset_book()
            conditions = self.get_current_distribution_conditions()
            if conditions.get("feature_bombs"):
                self.draw_board(emit_event=False)
                self.place_bombs(random.randint(*conditions["feature_bombs"]), conditions["bomb_table"])
                reveal_event(self)
            else:
                self.draw_board()
            self.play_tumbles()
            self.win_manager.update_gametype_wins(self.gametype)
            if self.check_fs_condition() and self.check_freespin_entry():
                self.trigger_count = self.count_special_symbols("scatter")
                self.record({"kind": str(min(self.trigger_count, 6)), "symbol": "scatter", "gametype": self.gametype})
                self.update_freespin_amount()
                self.run_freespin()
            self.evaluate_finalwin()
            self.check_repeat()
            if not self.repeat:
                cost = self.get_current_betmode().get_cost()
                fixed = self.get_current_betmode_distributions().get_win_criteria() is not None
                if conditions.get("no_zero") and self.final_win == 0:
                    self.repeat = True
                # house rule: no bonus pays less than 1x the bet
                elif not fixed and self.trigger_count >= 4 and self.final_win < 1:
                    self.repeat = True
                elif not fixed:
                    if self.trigger_count == 0 and not conditions.get("feature_bombs") and self.final_win > cost:
                        self.record({"profit": "1", "gametype": self.gametype})
                    if self.final_win >= 2500:
                        self.record({"big": "1", "gametype": self.gametype})
        self.imprint_wins()

    def run_freespin(self):
        self.reset_fs_spin()
        while self.fs < self.tot_fs and not self.wincap_triggered:
            self.update_freespin()
            self.draw_board()
            self.play_tumbles()
            self.win_manager.update_gametype_wins(self.gametype)
        self.end_freespin()
