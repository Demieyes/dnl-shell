"""Seven Dead Husbands round logic."""

import random
from game_override import GameStateOverride
from game_events import husbands_event
from src.calculations.statistics import get_random_outcome
from src.events.events import reveal_event


class GameState(GameStateOverride):

    def run_spin(self, sim: int, simulation_seed=None) -> None:
        self.reset_seed(sim)
        self.repeat = True
        while self.repeat:
            self.reset_book()
            self.draw_board(emit_event=False)
            special = self.config.toasts.get(self.betmode)
            mults = self.mults("base")
            if self.take_landed(mults):
                self.paint()
                husbands_event(self, self.husbands)
            reveal_event(self)
            enter = self.check_fs_condition()
            if special:
                self.toast(get_random_outcome(special["count"]), self.mults(self.betmode), spread=special["spread"])
            elif not enter and random.random() < self.config.toast_chance:
                self.toast(get_random_outcome(self.config.toast_count), mults)
            self.evaluate_ways_board()
            self.win_manager.update_gametype_wins(self.gametype)
            if enter and self.check_freespin_entry():
                self.run_freespin_from_base()
            self.evaluate_finalwin()
            self.check_repeat()
            # House rule: the five-coffin bonus never pays less than 1,000x the bet, nor less than twice what the option cost.
            if not self.repeat and self.criteria == "royal":
                if self.final_win < max(self.config.royal_floor, 2 * self.get_current_betmode().get_cost()):
                    self.repeat = True
        self.imprint_wins()

    def mults(self, name: str) -> dict:
        if self.get_current_distribution_conditions().get("force_wincap"):
            return self.config.cap_mults
        return self.config.mults[name]

    def run_freespin(self) -> None:
        """The Funeral: every husband who lands stays where he is to the end. All seven seated: every multiplier doubles, once."""
        tier = self.config.bonus_tiers[min(max(self.count_special_symbols("scatter"), 3), 5)]
        self.reset_fs_spin()
        self.husbands = []
        mults = self.mults("bonus")
        arrivals = self.config.cap_arrivals if self.get_current_distribution_conditions().get("force_wincap") else tier["arrivals"]
        while self.fs < self.tot_fs and not self.wincap_triggered:
            self.update_freespin()
            self.draw_board(emit_event=False)
            self.paint()
            new = self.seat(tier["seated"] if self.fs == 1 else get_random_outcome(arrivals), mults)
            self.paint()
            if self.husbands:
                husbands_event(self, new)
            reveal_event(self)
            self.family_reunion()
            self.evaluate_ways_board()
            self.win_manager.update_gametype_wins(self.gametype)
        self.end_freespin()
