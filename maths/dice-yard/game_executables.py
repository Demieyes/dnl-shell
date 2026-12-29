import random
from game_calculations import GameCalculations
from game_config import TIERS, WHEEL, TOP_STEP, MAX_SPINS, RUN_WILDS, RUN_GOLD, CROP_MULT, CROP_COINS, CROP_CAP
from game_events import yard_start, yard_spin, yard_wheel, yard_coins, yard_hens, yard_full
from src.calculations.statistics import get_random_outcome
from src.calculations.ways import Ways
from src.events.events import reveal_event, set_win_event, set_total_event


class GameExecutables(GameCalculations):
    def all_cells(self):
        return [(r, w) for r in range(self.config.num_reels) for w in range(self.config.num_rows[r])]

    def draw_with_eggs(self):
        """A board off the reels (they hold no eggs), then this round's number of eggs on random cells."""
        self.create_board_reelstrips()
        count = get_random_outcome(self.get_current_distribution_conditions()["eggs"])
        for r, w in random.sample(self.all_cells(), count):
            self.board[r][w] = self.create_symbol("S")
        self.get_special_symbols_on_board()
        # from the fifth egg on, the reels still to stop slow down
        seen, slow = 0, 0
        self.anticipation = [0] * self.config.num_reels
        for r in range(self.config.num_reels):
            if seen >= self.config.anticipation_triggers[self.config.basegame_type]:
                slow += 1
                self.anticipation[r] = slow
            seen += sum(s.name == "S" for s in self.board[r])
        # Bumper Crop pays its coins only: the dice under them never show a win
        if self.get_current_distribution_conditions().get("tier") == "crop":
            while Ways.get_ways_data(self.config, self.board)["totalWin"] > 0:
                self.create_board_reelstrips()
            self.get_special_symbols_on_board()
        reveal_event(self)

    def evaluate_ways_board(self):
        self.win_data = Ways.get_ways_data(self.config, self.board)
        if self.win_data["totalWin"] > 0:
            self.win_manager.update_spinwin(round(self.win_data["totalWin"], 1))
        Ways.emit_wayswin_events(self)

    def land(self, cells):
        for r, w in cells:
            self.steps[r][w] = min(self.steps[r][w] + 1, TOP_STEP)

    def run_yard(self):
        tier_name = self.get_current_distribution_conditions()["tier"]
        tier = TIERS[tier_name]
        eggs = [(r, w) for r, w in self.all_cells() if self.board[r][w].name == "S"]
        self.steps = [[0] * n for n in self.config.num_rows]
        for r, w in eggs:
            self.steps[r][w] = tier["start"]
        self.reset_fs_spin()
        self.tot_fs = tier["spins"]
        yard_start(self, eggs, self.tot_fs, "super" if tier["start"] > 1 else "bonus")
        while self.fs < self.tot_fs:
            self.fs += 1
            cells = [c for c in self.all_cells() if random.random() < tier["egg"]]
            self.land(cells)
            added = int(len(cells) >= 3 and self.tot_fs < MAX_SPINS)
            self.tot_fs += added
            yard_spin(self, cells, added)
            if random.random() < tier["wheel"]:
                prize = get_random_outcome(WHEEL)
                while prize == "spins" and self.tot_fs >= MAX_SPINS - 1:      # never an empty prize
                    prize = get_random_outcome(WHEEL)
                changed = []
                if prize == "spins":
                    self.tot_fs = min(self.tot_fs + 2, MAX_SPINS)
                else:
                    changed = random.sample(self.all_cells(), 5) if prize == "eggs" else [(r, w) for r, w in self.all_cells() if self.steps[r][w]]
                    self.land(changed)
                yard_wheel(self, prize, changed)
        coins = []
        for r, w in self.all_cells():
            if self.steps[r][w]:
                coin, mult = get_random_outcome(tier["coins"]), self.tile_value(self.steps[r][w])
                coins.append({"reel": r, "row": w + 1, "mult": mult, "coin": int(round(coin * 100)), "win": int(round(coin * mult * 100))})
        coins.sort(key=lambda c: (c["win"], c["reel"], c["row"]))
        yard_coins(self, coins)
        self.win_manager.update_spinwin(round(sum(c["win"] for c in coins) / 100, 1))
        self.evaluate_wincap()
        set_win_event(self)
        set_total_event(self)
        self.win_manager.update_gametype_wins(self.gametype)
        self.end_freespin()

    def run_crop(self, cap):
        """Bumper Crop: every nest x64 and a coin on each, smallest pay first."""
        coins = []
        for r, w in self.all_cells():
            coin = get_random_outcome(CROP_CAP if cap else CROP_COINS)
            coins.append({"reel": r, "row": w + 1, "mult": CROP_MULT, "coin": int(round(coin * 100)), "win": int(round(coin * CROP_MULT * 100))})
        random.shuffle(coins)
        coins.sort(key=lambda c: c["win"])
        yard_full(self, CROP_MULT)
        yard_coins(self, coins)
        self.win_manager.update_spinwin(round(sum(c["win"] for c in coins) / 100, 1))
        self.evaluate_wincap()
        set_win_event(self)
        set_total_event(self)

    def run_hens(self, cap):
        """Hen Stampede: white dice on reels 2 to 4, one at least on each, then the win times the golden hen."""
        count = 12 if cap else get_random_outcome(RUN_WILDS)
        cells = {(r, random.randrange(4)) for r in (1, 2, 3)}
        rest = [(r, w) for r in (1, 2, 3) for w in range(4) if (r, w) not in cells]
        cells = sorted(cells | set(random.sample(rest, count - 3)))
        mult = 10 if cap else get_random_outcome(RUN_GOLD)
        for r, w in cells:
            self.board[r][w] = self.create_symbol("W")
        self.get_special_symbols_on_board()
        yard_hens(self, cells, mult)
        self.win_data = Ways.get_ways_data(self.config, self.board, global_multiplier=mult, multiplier_strategy="global")
        self.win_manager.update_spinwin(round(self.win_data["totalWin"], 1))
        Ways.emit_wayswin_events(self)
