"""Bad Ink round logic."""

import random
from game_override import GameStateOverride
from game_events import cover_up_event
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
                self.evaluate_ways_board()
                self.win_manager.update_gametype_wins(self.gametype)
                if self.check_fs_condition() and self.check_freespin_entry():
                    self.run_freespin_from_base()
                elif self.win_manager.running_bet_win > self.get_current_betmode().get_cost():
                    # A plain spin that pays more than it cost. Marked so the optimiser can set
                    # how often these come up (game_optimization.py, "profit").
                    self.record({"profit": "1", "gametype": self.gametype})
            self.evaluate_finalwin()
            self.check_repeat()
            # House rule: a Blackout (5 bonus symbols) never pays less than 1,000x the bet,
            # nor less than twice the price of the mode it landed in. A round that falls short is drawn again.
            if not self.repeat and self.criteria == "royal":
                floor = max(self.config.royal_floor, 2 * self.get_current_betmode().get_cost())
                if self.final_win < floor:
                    self.repeat = True
        self.imprint_wins()

    def run_feature_spin(self) -> None:
        """Touch-Up, Blackout Spin, Max Ink: one spin on which the artist covers several colours at once."""
        spec = self.config.feature_spins[self.betmode]
        conditions = self.get_current_distribution_conditions()
        self.draw_board(emit_event=False)
        reveal_event(self)
        covered = spec["covered"] + (1 if random.random() < spec["more_chance"] else 0)
        self.covered = 5 if conditions.get("all_five") else min(covered, 5)
        self.ink_mult = self.ink_mult_roll()
        order = self.config.cover_order[: self.covered]
        cover_up_event(self, order, self.cover(order))
        self.evaluate_ways_board()
        self.win_manager.update_gametype_wins(self.gametype)
        if self.win_manager.running_bet_win >= 5000:
            # Marked so the optimiser can hold these under Stake's 5% cap (game_optimization.py, "big").
            self.record({"big": "1", "gametype": self.gametype})

    def run_freespin(self) -> None:
        """Cover-Up. Colours already covered land as wilds (the tiger on reel 1). A wild on reel 3 is the needle: it
        covers the next colour on that spin, or with all five covered adds +1 to the win multiplier."""
        self.reset_fs_spin()
        tier = self.config.bonus_tiers[min(max(self.count_special_symbols("scatter"), 3), 5)]
        order = self.config.cover_order
        self.covered = tier["start"]
        self.ink_mult = 1
        cover_up_event(self, order[: self.covered], [], start=True)

        while self.fs < self.tot_fs and not self.wincap_triggered:
            self.update_freespin()
            self.draw_board(emit_event=False)
            needle = self.needle_landed()
            self.cover(order[: self.covered])
            reveal_event(self)
            if needle:
                if self.covered < len(order):
                    self.covered += 1
                    new = [order[self.covered - 1]]
                    cover_up_event(self, new, self.cover(new))
                else:
                    self.ink_mult += 1
                    cover_up_event(self, [], [])
            self.evaluate_ways_board()
            self.win_manager.update_gametype_wins(self.gametype)
        self.end_freespin()
