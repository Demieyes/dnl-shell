"""Cauldron Queen round logic."""

import random
from game_override import GameStateOverride
from game_events import power_event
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
                self.draw_board(emit_event=False)
                spell = None
                if self.count_special_symbols("scatter") < 3 and random.random() < self.config.base_spell_chance:
                    spell = self.put_spell()
                reveal_event(self)
                # now and then one gets away from her: a main game spell at power 2 or 3
                self.cast(spell, random.choices([1, 2, 3], [80, 15, 5])[0], {1: 74, 2: 18, 3: 8})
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
        """The one-spin features: one spin with her spells guaranteed, at the power the feature names."""
        spec = self.config.feature_spins[self.betmode]
        conditions = self.get_current_distribution_conditions()
        self.draw_board(emit_event=False)
        names = conditions.get("spells")
        if names is None:
            # Oops! alone makes few wilds and Cat Attack needs wilds to claw, so the first spell always fills the board
            names = [get_random_outcome({"M1": 45, "M2": 28, "M4": 27})]
            names += [n for n in random.sample(list(self.config.spells), 5) if n not in names][: spec["spells"] - 1]
        # Cat Attack goes last: it claws everything the others made
        spells = [self.put_spell(n) for n in sorted(names, key=lambda n: n == "M3")]
        reveal_event(self)
        power = conditions.get("power") or get_random_outcome(spec["power"])
        for spell in spells:
            self.cast(spell, power, {1: 1})
        self.evaluate_ways_board()
        self.win_manager.update_gametype_wins(self.gametype)
        if self.win_manager.running_bet_win >= 5000:
            # Marked so the optimiser can hold these under Stake's 5% cap (game_optimization.py, "big").
            self.record({"big": "1", "gametype": self.gametype})

    def run_freespin(self) -> None:
        """The bonus: every spell she casts makes the next one a step stronger, and every spot a wild stood on keeps
        its multiplier for the next wild there. The board is fresh on every spin."""
        self.reset_fs_spin()
        tier = self.config.bonus_tiers[min(max(self.count_special_symbols("scatter"), 3), 5)]
        conditions = self.get_current_distribution_conditions()
        power = conditions.get("power", tier["power"])
        chance = conditions.get("chance", tier["chance"])
        power_event(self, power, power)
        while self.fs < self.tot_fs and not self.wincap_triggered:
            self.update_freespin()
            self.draw_board(emit_event=False)
            # her first spin always has a spell, so a bonus never opens quietly
            self.charge_wilds()
            spell = self.put_spell() if self.fs == 1 or random.random() < chance else None
            reveal_event(self)
            self.cast(spell, power, tier["mults"])
            if spell and power < 5:
                power += 1
                power_event(self, power, power - 1)
            self.keep_spots()
            self.evaluate_ways_board()
            self.win_manager.update_gametype_wins(self.gametype)
        if self.win_manager.running_bet_win >= 1000:
            # Marked so the optimiser can set how often a bonus pays 1,000x (tall) and 5,000x (huge).
            self.record({"huge" if self.win_manager.running_bet_win >= 5000 else "tall": "1"})
        self.end_freespin()
