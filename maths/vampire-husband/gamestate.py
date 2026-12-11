"""Vampire Husband round logic."""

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
            # House rule: a Royal Bat Swarm (5 bonus symbols) never pays less than 1,000x the bet,
            # nor less than twice the price of the mode it landed in. A round that falls short is drawn again.
            if not self.repeat and self.criteria == "royal":
                floor = max(self.config.royal_floor, 2 * self.get_current_betmode().get_cost())
                if self.final_win < floor:
                    self.repeat = True
        self.imprint_wins()

    def run_feature_spin(self) -> None:
        """Bat Attack, Bat Swarm Spins, Max Husband: one spin, a bat guaranteed on each listed reel."""
        spec = self.config.feature_spins[self.betmode]
        conditions = self.get_current_distribution_conditions()
        self.draw_board(emit_event=False)
        reels = list(spec["reels"])
        if conditions.get("all_reels"):
            reels = [1, 2, 3, 4]
        elif spec["extra_reel"] is not None and random.random() < spec["extra_chance"]:
            reels.append(spec["extra_reel"])
        new_bats = [dict(self.add_bat(reel, self.random_row(reel), self.bat_mult({2: 1}))) for reel in reels]
        self.reveal_with_bats(new_bats)
        self.evaluate_ways_board()
        self.win_manager.update_gametype_wins(self.gametype)
        if self.win_manager.running_bet_win >= 5000:
            # Marked so the optimiser can hold these under Stake's 5% cap (game_optimization.py, "big").
            self.record({"big": "1", "gametype": self.gametype})

    def run_freespin(self) -> None:
        """Bat Swarm. Bats start on reel 5, step one reel left before each spin, and more land as it goes."""
        self.reset_fs_spin()
        tier = self.config.bonus_tiers[min(max(self.count_special_symbols("scatter"), 3), 5)]
        conditions = self.get_current_distribution_conditions()
        bat_chance = conditions.get("bat_chance", tier["bat_chance"])
        self.bats = []
        seed_rows = random.sample(range(self.config.num_rows[4]), tier["seed"])
        new_bats = [dict(self.add_bat(4, row, self.bat_mult(tier["mults"]))) for row in seed_rows]

        while self.fs < self.tot_fs and not self.wincap_triggered:
            self.update_freespin()
            self.draw_board(emit_event=False)
            if self.fs > 1:
                self.walk_bats()
                new_bats = []
                for reel in (2, 3, 4):
                    for row in range(self.config.num_rows[reel]):
                        if random.random() < bat_chance:
                            new_bats.append(dict(self.add_bat(reel, row, self.bat_mult(tier["mults"]))))
            self.reveal_with_bats(new_bats)
            self.evaluate_ways_board()
            self.win_manager.update_gametype_wins(self.gametype)
        self.end_freespin()
