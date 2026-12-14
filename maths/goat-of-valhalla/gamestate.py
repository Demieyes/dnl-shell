"""Goat of Valhalla round logic."""

import random
from game_override import GameStateOverride


class GameState(GameStateOverride):

    def run_spin(self, sim: int, simulation_seed=None) -> None:
        self.reset_seed(sim)
        self.repeat = True
        while self.repeat:
            self.reset_book()
            if self.betmode in self.config.feature_spins:
                self.run_feature_spin()
            else:
                self.draw_board(emit_event=False)
                self.goat_zap()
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
            # House rule: a Valhalla Storm (5 or more bonus symbols) never pays less than 1,000x the bet,
            # nor less than twice the price of the mode it landed in. A round that falls short is drawn again.
            if not self.repeat and self.criteria == "royal":
                floor = max(self.config.royal_floor, 2 * self.get_current_betmode().get_cost())
                if self.final_win < floor:
                    self.repeat = True
        self.imprint_wins()

    def run_feature_spin(self) -> None:
        """The three single spins: a thunder hammer guaranteed on each listed reel."""
        spec = self.config.feature_spins[self.betmode]
        conditions = self.get_current_distribution_conditions()
        self.draw_board(emit_event=False)
        reels = list(spec["reels"])
        if conditions.get("all_reels"):
            reels = [1, 2, 3, 4, 5]
        elif spec["extra_reel"] is not None and random.random() < spec["extra_chance"]:
            reels.append(spec["extra_reel"])
        new_hammers = [dict(self.add_hammer(reel, self.random_row(reel), self.hammer_mult({2: 1}))) for reel in reels]
        self.reveal_with_hammers(new_hammers)
        self.evaluate_ways_board()
        self.win_manager.update_gametype_wins(self.gametype)
        if self.win_manager.running_bet_win >= 5000:
            # Marked so the optimiser can hold these under Stake's 5% cap (game_optimization.py, "big").
            self.record({"big": "1", "gametype": self.gametype})

    def run_freespin(self) -> None:
        """Thunder Hammers. Hammers that land stick where they are until the free spins end, and
        before every spin after the first each one charges up. New hammers can land on reels 2-6."""
        self.reset_fs_spin()
        self.zap_mult = 1
        tier = self.config.bonus_tiers[min(max(self.count_special_symbols("scatter"), 3), 5)]
        conditions = self.get_current_distribution_conditions()
        chance = conditions.get("land_chance", tier["land_chance"])
        self.hammers = []
        cells = [(reel, row) for reel in range(1, self.config.num_reels) for row in range(self.config.num_rows[reel])]
        new_hammers = [dict(self.add_hammer(reel, row, self.hammer_mult(tier["seed_mults"]))) for reel, row in random.sample(cells, tier["seed"])]

        while self.fs < self.tot_fs and not self.wincap_triggered:
            self.update_freespin()
            self.draw_board(emit_event=False)
            if self.fs > 1:
                self.charge_hammers(tier["charge"])
                new_hammers = self.land_hammers(chance, tier["mults"])
            new_hammers += self.zap_hammer(tier["mults"])
            self.reveal_with_hammers(new_hammers)
            self.evaluate_ways_board()
            self.win_manager.update_gametype_wins(self.gametype)
        self.end_freespin()
