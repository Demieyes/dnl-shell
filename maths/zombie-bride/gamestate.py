"""Zombie Bride round logic."""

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
            # House rule: an Outbreak (5 bonus symbols) never pays less than 1,000x the bet,
            # nor less than twice the price of the mode it landed in. A round that falls short is drawn again.
            if not self.repeat and self.criteria == "royal":
                floor = max(self.config.royal_floor, 2 * self.get_current_betmode().get_cost())
                if self.final_win < floor:
                    self.repeat = True
        self.imprint_wins()

    def run_feature_spin(self) -> None:
        """The three single spins: a wild zombie guaranteed on each listed reel."""
        spec = self.config.feature_spins[self.betmode]
        conditions = self.get_current_distribution_conditions()
        self.draw_board(emit_event=False)
        reels = list(spec["reels"])
        if conditions.get("all_reels"):
            reels = [1, 2, 3, 4]
        elif spec["extra_reel"] is not None and random.random() < spec["extra_chance"]:
            reels.append(spec["extra_reel"])
        new_zombies = [dict(self.add_zombie(reel, self.random_row(reel), self.zombie_mult({2: 1}))) for reel in reels]
        self.reveal_with_zombies(new_zombies)
        self.evaluate_ways_board()
        self.win_manager.update_gametype_wins(self.gametype)
        if self.win_manager.running_bet_win >= 5000:
            # Marked so the optimiser can hold these under Stake's 5% cap (game_optimization.py, "big").
            self.record({"big": "1", "gametype": self.gametype})

    def run_freespin(self) -> None:
        """The Bite. Zombies start on reel 3 and never leave. Before each free spin after the
        first, every zombie may bite a neighbour and turn it."""
        self.reset_fs_spin()
        tier = self.config.bonus_tiers[min(max(self.count_special_symbols("scatter"), 3), 5)]
        conditions = self.get_current_distribution_conditions()
        chance = conditions.get("bite_chance", tier["bite_chance"])
        self.zombies = []
        reel = tier["seed_reel"]
        seed_rows = random.sample(range(self.config.num_rows[reel]), tier["seed"])
        new_zombies = [dict(self.add_zombie(reel, row, self.zombie_mult(tier["seed_mults"]))) for row in seed_rows]

        while self.fs < self.tot_fs and not self.wincap_triggered:
            self.update_freespin()
            self.draw_board(emit_event=False)
            if self.fs > 1:
                new_zombies = self.bite(chance, tier["mults"], tier["grow"])
            self.reveal_with_zombies(new_zombies)
            self.evaluate_ways_board()
            self.win_manager.update_gametype_wins(self.gametype)
        self.end_freespin()
