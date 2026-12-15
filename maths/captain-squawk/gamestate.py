"""Captain Squawk round logic."""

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
                self.draw_board(emit_event=True)
                self.evaluate_spin()
                self.win_manager.update_gametype_wins(self.gametype)
                if self.check_fs_condition() and self.check_freespin_entry():
                    self.run_freespin_from_base()
                elif self.win_manager.running_bet_win > self.get_current_betmode().get_cost():
                    # A plain spin that pays more than it cost. Marked so the optimiser can set
                    # how often these come up (game_optimization.py, "profit").
                    self.record({"profit": "1", "gametype": self.gametype})
            self.evaluate_finalwin()
            self.check_repeat()
            # House rule: a Squawk's Fortune (5 bonus symbols) never pays less than 1,000x the bet,
            # nor less than twice the price of the mode it landed in. A round that falls short is drawn again.
            if not self.repeat and self.criteria == "royal":
                floor = max(self.config.royal_floor, 2 * self.get_current_betmode().get_cost())
                if self.final_win < floor:
                    self.repeat = True
        self.imprint_wins()

    def run_feature_spin(self) -> None:
        """Broadside, Full Broadside, Max Squawk: one spin with parrots on fixed reels and gold coins guaranteed."""
        spec = self.config.feature_spins[self.betmode]
        conditions = self.get_current_distribution_conditions()
        table = conditions["coin_values"]
        self.draw_board(emit_event=False)
        reels = [0, 4] if conditions.get("all_parrots") else spec["parrots"]
        parrots = {(reel, random.randrange(self.config.num_rows[reel])) for reel in reels}
        for reel, row in parrots:
            self.put_parrot(reel, row)
        held = set(self.cells_with("C"))
        count = 18 if conditions.get("all_parrots") else random.randint(*spec["coins"])
        for reel, row in self.random_cells(max(0, count - len(held)), parrots | held):
            self.put_coin(reel, row, self.coin(table))
        self.get_special_symbols_on_board()
        reveal_event(self)
        self.evaluate_spin()
        self.win_manager.update_gametype_wins(self.gametype)
        if self.win_manager.running_bet_win >= 5000:
            # Marked so the optimiser can hold these under Stake's 5% cap (game_optimization.py, "big").
            self.record({"big": "1", "gametype": self.gametype})

    def run_freespin(self) -> None:
        """Squawk's Grab. Coins that land stay where they are until the free spins end; every parrot
        that lands grabs all of them, times the grab level, which goes up every few parrots."""
        self.reset_fs_spin()
        tier = self.config.bonus_tiers[min(max(self.count_special_symbols("scatter"), 3), 5)]
        conditions = self.get_current_distribution_conditions()
        self.grab_level = tier["level"]
        self.parrots_seen = 0
        self.coins = {}
        table = conditions.get("bonus_coins")
        seed = self.random_cells(tier["seed"], set())
        seeded = {(reel, row): self.coin(table) for reel, row in seed}

        while self.fs < self.tot_fs and not self.wincap_triggered:
            self.update_freespin()
            self.draw_board(emit_event=False)
            if seeded:
                for cell, prize in seeded.items():
                    self.coins[cell] = prize
                new = self.hold_coins() | set(seeded)
                seeded = {}
            else:
                new = self.hold_coins()
            self.reveal_free_spin(new)
            self.evaluate_spin()
            self.win_manager.update_gametype_wins(self.gametype)
        self.end_freespin()
