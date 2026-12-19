"""Potions, the Cauldron, the Brewing shelf and line wins."""

import random
from game_calculations import GameCalculations
from game_events import cauldron_sync_event, brew_spin_event, brew_end_event
from src.calculations.lines import Lines
from src.calculations.statistics import get_random_outcome
from src.events.events import reveal_event


class GameExecutables(GameCalculations):

    def evaluate_lines_board(self):
        self.win_data = Lines.get_lines(self.board, self.config, multiplier_method="symbol")
        if self.win_data["totalWin"] > 0:
            Lines.record_lines_wins(self)
            self.win_manager.update_spinwin(self.win_data["totalWin"])
        Lines.emit_linewin_events(self)

    # ---- potions and the Cauldron ------------------------------------------
    def put_potion(self, reel: int, row: int, mult: int) -> None:
        self.board[reel][row] = self.create_symbol("W")
        self.board[reel][row].assign_attribute({"multiplier": mult})

    def cells_with(self, name: str) -> list:
        return [(r, c) for r in range(self.config.num_reels) for c in range(self.config.num_rows[r]) if self.board[r][c].name == name]

    def apply_cauldron(self) -> None:
        """A Cauldron on the board brings every potion up to the highest multiplier showing."""
        cauldrons = self.cells_with("C")
        potions = self.cells_with("W")
        if not cauldrons or len(potions) < 2:
            return
        top = max(self.board[r][c].get_attribute("multiplier") for r, c in potions)
        for r, c in potions:
            self.board[r][c].assign_attribute({"multiplier": top})
        cauldron_sync_event(self, cauldrons[0], top, potions)

    def put_cauldron_on_free_cell(self, avoid: set) -> None:
        free = [(r, c) for r in range(self.config.num_reels) for c in range(self.config.num_rows[r]) if (r, c) not in avoid and self.board[r][c].name != "S"]
        if free:
            r, c = random.choice(free)
            self.board[r][c] = self.create_symbol("C")

    # ---- the bonus: Brewing, then Pouring ----------------------------------
    def brew(self, tier: dict) -> tuple:
        """Brewing: an empty shelf; potions that land stay; ingredients boost the potions beside them (or add a Pouring
        spin when none is beside them); a Cauldron brings every potion up to the highest. Returns (potions, pour)."""
        cond = self.get_current_distribution_conditions()
        p_potion = cond.get("brew_potion", tier["potion"])
        p_cauldron = cond.get("brew_cauldron", tier["cauldron"])
        mults = cond.get("brew_mults", tier["mults"])
        rows, reels = self.config.num_rows[0], self.config.num_reels
        potions = {}
        for r, c in random.sample([(r, c) for r in range(reels) for c in range(rows)], tier["start"]):
            potions[(r, c)] = get_random_outcome(mults)
        pour = self.config.pour_spins
        total = tier["brew"]
        for spin in range(1, total + 1):
            new, ingredients = set(), []
            empty = [(r, c) for r in range(reels) for c in range(rows) if (r, c) not in potions]
            random.shuffle(empty)
            landed_ing = []
            for cell in empty:
                if len(potions) < self.config.max_potions and random.random() < p_potion:
                    potions[cell] = get_random_outcome(mults)
                    new.add(cell)
                elif random.random() < tier["ingredient"]:
                    landed_ing.append(cell)
            for r, c in landed_ing:
                beside = [(r + dr, c + dc) for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (r + dr, c + dc) in potions]
                boost = get_random_outcome(self.config.boosts)
                if beside:
                    for cell in beside:
                        potions[cell] = min(potions[cell] + boost, 100)
                    ingredients.append({"reel": r, "row": c, "boost": boost, "boosted": beside, "extraSpin": False})
                else:
                    extra = pour < self.config.max_pour
                    pour += 1 if extra else 0
                    ingredients.append({"reel": r, "row": c, "boost": 0, "boosted": [], "extraSpin": extra})
            cauldron = None
            if len(potions) >= 2 and random.random() < p_cauldron:
                free = [(r, c) for r in range(reels) for c in range(rows) if (r, c) not in potions and (r, c) not in landed_ing]
                if free:
                    cauldron = random.choice(free)
                    top = max(potions.values())
                    for cell in potions:
                        potions[cell] = top
            brew_spin_event(self, spin, total, potions, new, ingredients, cauldron, pour)
        brew_end_event(self, pour, potions)
        return potions, pour

    def place_potions(self, potions: dict) -> None:
        for (r, c), m in potions.items():
            self.put_potion(r, c, m)
