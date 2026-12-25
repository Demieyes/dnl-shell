from src.executables.executables import Executables


class GameCalculations(Executables):
    def cells(self, test) -> list:
        """Every cell on the board whose symbol name passes the test."""
        return [(r, w) for r, col in enumerate(self.board) for w, sym in enumerate(col) if test(sym.name)]

    def multiplier_now(self) -> int:
        """What a win is multiplied by: the Big Rig's number, or without one the loaded wilds' numbers added up."""
        return self.rig or max(1, sum(self.board[r][w].multiplier for r, w in self.cells(lambda n: n == "W")))

    def eight_anywhere(self) -> dict:
        """8 or more of a kind anywhere, wilds counting for every kind. A 2x2 Big Rig counts as two wilds. The rig is never cleared."""
        rig = self.cells(lambda n: n == "R")
        if len(rig) == 4:
            rig = [c for c in rig if c[1] == self.config.num_rows[0] - 1]
        wild = self.cells(lambda n: n in ("W", "P")) + rig
        mult, wins = self.multiplier_now(), []
        names = sorted({s.name for col in self.board for s in col} & self.config.paying)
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
