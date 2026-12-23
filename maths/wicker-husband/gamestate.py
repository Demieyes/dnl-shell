"""Wicker Husband round logic."""

import random
from game_override import GameStateOverride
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
                self.draw_board(emit_event=False)
                move = None
                if self.count_special_symbols("scatter") < 3 and random.random() < self.config.base_move_chance:
                    move = self.put_move()
                reveal_event(self)
                self.play_move(move, {1: 80, 2: 15, 3: 5})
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
            # House rule: the 5-symbol bonus (5 bonus symbols) never pays less than 1,000x the bet,
            # nor less than twice the price of the mode it landed in. A round that falls short is drawn again.
            if not self.repeat and self.criteria == "royal":
                floor = max(self.config.royal_floor, 2 * self.get_current_betmode().get_cost())
                if self.final_win < floor:
                    self.repeat = True
        self.imprint_wins()

    def run_feature_spin(self) -> None:
        """The one-spin features: one spin, a wicker wild guaranteed on each listed reel."""
        spec = self.config.feature_spins[self.betmode]
        conditions = self.get_current_distribution_conditions()
        self.draw_board(emit_event=False)
        reels = list(spec["reels"])
        if conditions.get("all_reels"):
            reels = [1, 2, 3, 4]
        elif spec["extra_reel"] is not None and random.random() < spec["extra_chance"]:
            reels.append(spec["extra_reel"])
        new_wilds = [dict(self.add_wild(reel, self.random_row(reel), self.wild_mult({2: 1}))) for reel in reels]
        self.reveal_with_wilds(new_wilds)
        self.evaluate_ways_board()
        self.win_manager.update_gametype_wins(self.gametype)
        if self.win_manager.running_bet_win >= 5000:
            # Marked so the optimiser can hold these under Stake's 5% cap (game_optimization.py, "big").
            self.record({"big": "1", "gametype": self.gametype})

    def run_freespin(self) -> None:
        """The bonus: wicker wilds land on reels 2 to 5 and stick where they land for every spin after. A wild that
        lands on a sticky one adds its multiplier to it."""
        self.reset_fs_spin()
        tier = self.config.bonus_tiers[min(max(self.count_special_symbols("scatter"), 3), 5)]
        conditions = self.get_current_distribution_conditions()
        land_chance = conditions.get("wild_chance", tier["wild_chance"])
        self.wilds = []
        cells = [(reel, row) for reel in (1, 2, 3, 4) for row in range(self.config.num_rows[reel])]
        move_chance = conditions.get("move_chance", tier["move_chance"])
        new_wilds = [dict(self.add_wild(reel, row, self.wild_mult(tier["mults"]))) for reel, row in random.sample(cells, tier["seed"])]

        while self.fs < self.tot_fs and not self.wincap_triggered:
            self.update_freespin()
            self.draw_board(emit_event=False)
            if self.fs > 1:
                new_wilds = []
                for reel, row in cells:
                    if random.random() < land_chance:
                        new_wilds.append(dict(self.add_wild(reel, row, self.wild_mult(tier["mults"]))))
            self.place_wilds_on_board()
            opens = tier["opens"] if self.fs == 1 else None
            move = self.put_move(opens) if opens or random.random() < move_chance else None
            self.reveal_with_wilds(new_wilds)
            self.play_move(move, self.get_current_distribution_conditions().get("wild_mults", tier["mults"]))
            self.evaluate_ways_board()
            self.win_manager.update_gametype_wins(self.gametype)
        if self.win_manager.running_bet_win >= 1000:
            # Marked so the optimiser can set how often a bonus pays 1,000x (tall) and 5,000x (huge).
            self.record({"huge" if self.win_manager.running_bet_win >= 5000 else "tall": "1"})
        self.end_freespin()
