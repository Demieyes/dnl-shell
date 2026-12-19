"""Cauldron Queen round logic."""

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
            if self.betmode in self.config.feature_spins:
                self.run_feature_spin()
            else:
                self.draw_board(emit_event=True)
                self.apply_cauldron()
                self.evaluate_lines_board()
                self.win_manager.update_gametype_wins(self.gametype)
                if self.check_fs_condition() and self.check_freespin_entry():
                    self.run_freespin_from_base()
                elif self.win_manager.running_bet_win > self.get_current_betmode().get_cost():
                    # A plain spin that pays more than it cost (game_optimization.py, "profit").
                    self.record({"profit": "1", "gametype": self.gametype})
            self.evaluate_finalwin()
            self.check_repeat()
            # House rule: the 5-symbol bonus never pays less than 1,000x the bet, nor less than twice the price of the
            # mode it landed in. A round that falls short is drawn again.
            if not self.repeat and self.criteria == "royal":
                floor = max(self.config.royal_floor, 2 * self.get_current_betmode().get_cost())
                if self.final_win < floor:
                    self.repeat = True
        self.imprint_wins()

    def run_feature_spin(self) -> None:
        """The one-spin features: the listed reels fill with potions, sometimes one more reel, maybe a Cauldron."""
        spec = self.config.feature_spins[self.betmode]
        cond = self.get_current_distribution_conditions()
        self.draw_board(emit_event=False)
        reels = list(spec["reels"])
        if cond.get("all_reels"):
            reels = [0, 1, 2, 3, 4]
        elif spec["extra_reel"] is not None and random.random() < spec["extra_chance"]:
            reels.append(spec["extra_reel"])
        # each chosen reel fills with potions top to bottom, every one with its own multiplier
        placed = set()
        for reel in reels:
            for row in range(self.config.num_rows[reel]):
                self.put_potion(reel, row, get_random_outcome(cond["potion_mults"]))
                placed.add((reel, row))
        if cond.get("all_reels") or random.random() < spec["cauldron"]:
            self.put_cauldron_on_free_cell(placed)
        self.get_special_symbols_on_board()
        reveal_event(self)
        self.apply_cauldron()
        self.evaluate_lines_board()
        self.win_manager.update_gametype_wins(self.gametype)

    def run_freespin(self) -> None:
        """The bonus: Brewing (potions collected on an empty shelf), then Pouring (paying symbols spin under them)."""
        self.reset_fs_spin()
        tier = self.config.bonus_tiers[min(max(self.count_special_symbols("scatter"), 3), 5)]
        potions, pour = self.brew(tier)
        self.tot_fs = pour
        while self.fs < self.tot_fs and not self.wincap_triggered:
            self.update_freespin()
            self.draw_board(emit_event=False)
            self.place_potions(potions)
            self.get_special_symbols_on_board()
            reveal_event(self)
            self.evaluate_lines_board()
            self.win_manager.update_gametype_wins(self.gametype)
        self.end_freespin()
