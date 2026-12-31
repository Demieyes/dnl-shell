"""How often dice land, how many he holds, by mode group: python look.py <mode> <criteria> <n>"""
import sys, collections
import measure as m
from gamestate import GameState
mode, crit, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
held, rolls, roll = collections.Counter(), collections.Counter(), GameState.imprint_wins
def spy(self):
    held[self.held] += 1; rolls[sum(e["type"] == "diceRoll" for e in self.book.events)] += 1; return roll(self)
GameState.imprint_wins = spy
m.report(mode, crit, m.measure(mode, crit, n)); print("held", {k: round(v / n, 3) for k, v in sorted(held.items())}, "rolled", rolls[1] / n)
