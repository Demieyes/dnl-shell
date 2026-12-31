"""Full Service round logic."""

from game_override import GameStateOverride
from game_events import wash_event
from src.events.events import reveal_event


class GameState(GameStateOverride):

    def run_spin(self, sim: int, simulation_seed=None) -> None:
        self.reset_seed(sim)
        self.repeat = True
        while self.repeat:
            self.reset_book()
            self.draw_board(emit_event=False)
            self.place_washers()
            reveal_event(self)
            enter = self.check_fs_condition()  # tickets are counted before anything is washed
            self.wash_reels()
            self.evaluate_ways_board()
            self.win_manager.update_gametype_wins(self.gametype)
            if enter and self.check_freespin_entry():
                self.run_freespin_from_base()
            elif self.win_manager.running_bet_win > self.get_current_betmode().get_cost():
                # A plain spin that pays more than it cost. Marked so the optimiser can set how often these come up.
                self.record({"profit": "1", "gametype": self.gametype})
            self.evaluate_finalwin()
            self.check_repeat()
            # House rule: the five-ticket bonus never pays less than 1,000x the bet. A round that falls short is drawn again.
            if not self.repeat and self.criteria == "royal" and self.final_win < self.config.royal_floor:
                self.repeat = True
        self.imprint_wins()

    def run_freespin(self) -> None:
        """Midnight Wash: every wash turns the pressure gauge up, and no wash gives less than the gauge shows."""
        self.reset_fs_spin()
        tier = self.config.bonus_tiers[min(max(self.count_special_symbols("scatter"), 3), 5)]
        self.gauge_level = tier["start"]
        wash_event(self, [], start=True)
        while self.fs < self.tot_fs and not self.wincap_triggered:
            self.update_freespin()
            self.draw_board(emit_event=False)
            reveal_event(self)
            self.wash_reels()
            self.evaluate_ways_board()
            self.win_manager.update_gametype_wins(self.gametype)
        self.end_freespin()
