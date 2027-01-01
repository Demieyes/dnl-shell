"""Ribbit Ronin round logic."""

import random

from game_override import GameStateOverride
from src.calculations.statistics import get_random_outcome
from src.events.events import reveal_event


class GameState(GameStateOverride):

    def run_spin(self, sim: int, simulation_seed=None) -> None:
        self.reset_seed(sim)
        self.repeat = True
        while self.repeat:
            self.reset_book()
            conditions = self.get_current_distribution_conditions()
            feature = self.config.feature_spins.get(self.betmode)
            self.cut_multi = 1
            self.draw_board(emit_event=False)
            reveal_event(self)
            enter = not feature and self.check_fs_condition()
            if feature:
                self.slash(get_random_outcome(feature["cuts"]), feature["turns"], full=conditions["force_wincap"], gold=random.random() < self.config.golden[self.betmode])
            elif conditions["cut"]:
                self.slash(get_random_outcome(self.config.base_cuts), "base", gold=conditions["gold"])
            self.evaluate_ways_board()
            self.win_manager.update_gametype_wins(self.gametype)
            if enter and self.check_freespin_entry():
                self.run_freespin_from_base()
            self.evaluate_finalwin()
            self.check_repeat()
            # House rule: the five-symbol bonus never pays less than 1,000x the bet, nor less than twice the price of the mode it
            # landed in. A round that falls short is drawn again.
            if not self.repeat and self.criteria == "royal":
                self.repeat = self.final_win < max(self.config.royal_floor, 2 * self.get_current_betmode().get_cost())
            if not self.repeat and self.criteria in self.config.least:
                self.repeat = self.final_win < self.config.least[self.criteria]
        self.imprint_wins()

    def run_freespin(self) -> None:
        """He cuts on every free spin. No bonus symbols land here."""
        self.reset_fs_spin()
        self.bonus_multi = 1
        tier = self.config.bonus_tiers[min(max(self.count_special_symbols("scatter"), 3), 5)]
        full = random.randint(3, self.tot_fs) if self.get_current_distribution_conditions()["force_wincap"] else 0
        while self.fs < self.tot_fs and not self.wincap_triggered:
            self.update_freespin()
            self.draw_board(emit_event=False)
            reveal_event(self)
            self.slash(get_random_outcome(tier["cuts"]), "free", full=self.fs == full, free=True, gold=random.random() < self.config.golden[tier["name"]])
            self.evaluate_ways_board()
            self.win_manager.update_gametype_wins(self.gametype)
        self.end_freespin()
