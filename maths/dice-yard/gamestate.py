from game_override import GameStateOverride
from src.events.events import fs_trigger_event


class GameState(GameStateOverride):
    def run_spin(self, sim: int, simulation_seed=None):
        self.reset_seed(sim)
        self.repeat = True
        while self.repeat:
            self.reset_book()
            self.draw_with_eggs()
            conditions = self.get_current_distribution_conditions()
            hens = conditions.get("tier") == "run"
            crop = conditions.get("tier") == "crop"
            if crop:
                self.run_crop(conditions["force_wincap"])
            elif hens:
                self.run_hens(conditions["force_wincap"])
            else:
                self.evaluate_ways_board()
            self.win_manager.update_gametype_wins(self.gametype)
            if conditions["force_freegame"]:
                kind = "8" if conditions["tier"] != "freegame" else "6"
                self.record({"kind": kind, "symbol": "scatter", "gametype": self.gametype})
                self.tot_fs = 6
                fs_trigger_event(self, basegame_trigger=True, freegame_trigger=False)
                self.run_yard()
            self.evaluate_finalwin()
            self.check_repeat()
        if not conditions["force_freegame"] and not hens and not crop and self.final_win > self.get_current_betmode().get_cost():
            self.record({"profit": "1", "gametype": self.gametype})
        self.imprint_wins()

    def run_freespin(self):
        self.run_yard()
