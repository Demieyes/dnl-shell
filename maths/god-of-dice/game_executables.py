import random
from game_calculations import GameCalculations
from game_events import dice_grab_event, dice_roll_event
from src.calculations.scatter import Scatter
from src.calculations.statistics import get_random_outcome
from src.events.events import set_win_event, set_total_event, fs_trigger_event, update_freespin_event, reveal_event, update_tumble_win_event


class GameExecutables(GameCalculations):
    def get_scatterpays_update_wins(self):
        self.win_data = Scatter.get_scatterpay_wins(self.config, self.board, global_multiplier=1)
        Scatter.record_scatter_wins(self)
        self.win_manager.tumble_win = self.win_data["totalWin"]
        self.win_manager.update_spinwin(self.win_data["totalWin"])

    def grab_dice(self):
        """In a bonus every S on the settled board goes into his hand: a die and one more spin. It leaves its cell with the winners."""
        spots = [{"reel": r, "row": i} for r, reel in enumerate(self.board) for i, sym in enumerate(reel) if sym.name == "S"]
        if not spots or self.gametype != self.config.freegame_type:
            return False
        for p in spots:
            self.board[p["reel"]][p["row"]].explode = True
        self.held += len(spots)
        self.tot_fs += len(spots)
        dice_grab_event(self, spots, self.held, self.tot_fs)
        self.win_data["wins"].append({"positions": spots})
        return True

    def play_tumbles(self):
        """One reveal and all its tumbles: winners and grabbed dice leave together, new symbols fall in."""
        falls = 0
        while True:
            self.get_scatterpays_update_wins()
            self.emit_tumble_win_events()
            if self.wincap_triggered:
                break
            grabbed = self.grab_dice()
            if not grabbed and self.win_data["totalWin"] == 0:
                break
            self.tumble_game_board()
            falls += 1
            self.longest = max(self.longest, falls)
            if self.longest > self.config.max_falls:
                break  # the round is drawn again (gamestate.py)
        base = self.gametype == self.config.basegame_type
        if base and self.win_manager.spin_win > 0 and not self.wincap_triggered and not self.check_scatters():
            spec = self.get_current_distribution_conditions()["roll"]
            if random.random() < spec["chance"]:
                self.roll_spin(get_random_outcome(spec["dice"]))
        if self.win_manager.spin_win > 0:
            set_win_event(self)
        set_total_event(self)

    def check_scatters(self):
        return self.count_special_symbols("scatter") >= 4

    def faces(self, count):
        return [random.randint(1, 6) for _ in range(count)]

    def roll_spin(self, count):
        dice, before = self.faces(count), self.win_manager.spin_win
        after = min(round(before * sum(dice), 1), self.config.wincap)
        self.win_manager.set_spin_win(after)
        dice_roll_event(self, dice, before, after, False)
        update_tumble_win_event(self)
        self.evaluate_wincap()

    def roll_bonus(self):
        """The end of a bonus: one roll over everything the round has won."""
        before = self.win_manager.running_bet_win
        if not self.held or before <= 0 or self.wincap_triggered:
            return
        dice = self.faces(self.held)
        after = min(round(before * sum(dice), 1), self.config.wincap)
        self.win_manager.reset_spin_win()
        self.win_manager.update_spinwin(after - before)
        self.win_manager.update_gametype_wins(self.gametype)
        dice_roll_event(self, dice, before, after, True)
        self.evaluate_wincap()
        set_total_event(self)

    def update_freespin_amount(self, scatter_key: str = "scatter"):
        table = self.config.freespin_triggers[self.gametype]
        count = min(self.count_special_symbols(scatter_key), max(table))
        self.tot_fs = table[count]
        base = self.gametype == self.config.basegame_type
        fs_trigger_event(self, basegame_trigger=base, freegame_trigger=not base)

    def update_freespin(self) -> None:
        self.fs += 1
        update_freespin_event(self)
        self.win_manager.reset_spin_win()
        self.win_data = {}
