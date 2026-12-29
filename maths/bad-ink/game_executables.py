"""Cover-Up handling and ways evaluation."""

import random
from game_calculations import GameCalculations
from game_events import cover_up_event
from src.calculations.ways import Ways
from src.calculations.statistics import get_random_outcome
from src.events.events import reveal_event


class GameExecutables(GameCalculations):

    def evaluate_ways_board(self):
        # the bonus's win multiplier (and a feature spin's) multiplies every win; wild multipliers are the main game's
        mult = getattr(self, "ink_mult", 1)
        if mult > 1:
            self.win_data = Ways.get_ways_data(self.config, self.board, global_multiplier=mult, multiplier_strategy="global")
        else:
            self.win_data = Ways.get_ways_data(self.config, self.board)
        if self.win_data["totalWin"] > 0:
            Ways.record_ways_wins(self)
            self.win_manager.update_spinwin(self.win_data["totalWin"])
        Ways.emit_wayswin_events(self)

    # ---- cover-up -----------------------------------------------------------
    def cover(self, colours) -> list:
        """Every bottle of these colours on the board turns over: the tiger on reel 1, a wild on reels 2-5."""
        pad = 1 if self.config.include_padding else 0
        changes = []
        for reel in range(self.config.num_reels):
            for row in range(self.config.num_rows[reel]):
                if self.board[reel][row].name in colours:
                    to = "H1" if reel == 0 else "W"
                    self.board[reel][row] = self.create_symbol(to)
                    changes.append({"reel": reel, "row": row + pad, "symbol": to})
        return changes

    def needle_landed(self) -> bool:
        """A wild on reel 3 in the bonus: the needle."""
        return any(sym.name == "W" for sym in self.board[2])

    def ink_mult_roll(self) -> int:
        return get_random_outcome(self.get_current_distribution_conditions().get("ink_mults", {1: 1}))
