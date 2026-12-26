from src.executables.executables import Executables


class GameCalculations(Executables):
    def cells(self, test) -> list:
        """Every cell on the board whose symbol name passes the test."""
        return [(r, w) for r, col in enumerate(self.board) for w, sym in enumerate(col) if test(sym.name)]

    def multiplier_now(self) -> int:
        """What a win is multiplied by: the Big Rigs' numbers added up, or without one the loaded wilds' numbers."""
        return sum(rig["value"] for rig in self.rigs) or max(1, sum(self.board[r][w].multiplier for r, w in self.cells(lambda n: n == "W")))

    def eight_anywhere(self) -> dict:
        """8 or more of a kind anywhere, wilds counting for every kind. A Big Rig is one wild, two at 2x2. It is never cleared."""
        rig = [c for each in self.rigs for c in each["cells"][-(self.config.big_counts if len(each["cells"]) == 4 else 1):]]
        wild = self.cells(lambda n: n in ("W", "P")) + rig
        mult, wins = self.multiplier_now(), []
        names = sorted({s.name for col in self.board for s in col} & self.config.paying)
        if not names and len(wild) >= 8:  # PEDAL DOWN: nothing but wilds and blanks, so the wilds are their own win
            names = ["H1"]
        for name in names:
            at = self.cells(lambda n: n == name) + wild
            if (len(at), name) not in self.config.paytable:
                continue
            for r, w in at:
                if self.board[r][w].name != "R":
                    self.board[r][w].explode = True
            pay = self.config.paytable[(len(at), name)]
            mid = min(at, key=lambda c: (c[0] - 2.5) ** 2 + (c[1] - 2) ** 2)
            wins.append({"symbol": name, "win": round(pay * mult, 2), "positions": [{"reel": r, "row": w} for r, w in at],
                         "meta": {"globalMult": mult, "clusterMult": 1, "winWithoutMult": pay, "overlay": {"reel": mid[0], "row": mid[1]}}})
        return {"totalWin": round(sum(w["win"] for w in wins), 2), "wins": wins}
