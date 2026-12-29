# Maths rules every DNL game is built to

Learned building Vampire Husband. `tools/check-maths.py` tests the ones marked (checked).

## Stake Engine will not accept the upload unless

- Every payout is a multiple of 0.1x the bet, and the smallest win is 0.1x. So every pay in the paytable is a multiple of 0.1. (checked)
- Every mode's RTP is between 96.0% and 96.7%. DNL builds every mode to 96.70%. (checked)
- One mode costs exactly 1x.
- The Math SDK's upload checks pass: `run.py publish` runs them after the compressed books are written.

## Stake's risk checks (failing one lowers the bet limits the game is given)

- A mode pays 5,000x or more on at most 5% of rounds, 10,000x or more on at most 1%, 25,000x or more on at most 0.5%, 50,000x on at most 0.1%. This bites on the 1,000x and 2,000x feature spins. (checked for 5,000x and 10,000x)
- Standard deviation at most 60; at most 90% of a mode's RTP from wins of 40x its cost or more.

- A max-or-nothing spin always fails two of the six (tail liability, big win frequency). That is allowed, but it lowers the top bet: two
  failed checks cap a round's price at $250,000, so at 2,070x the bet can be at most about $120. Engine also wants a paying round at
  least 1 in 50 (its math-verification page, 29 Dec 2026). Tried in Dice Yard (1 in 5 for 2,070x) and taken out by Dylan the same day.

## DNL's own

- The nine ladder features and prices in `manifest/ladder.js`, plus the main game. 50,000x max win, reachable in every mode. (checked)
- No buy pays nothing on half its rounds or more. (checked)
- Profit chance (rounds paying more than they cost) is set on purpose, not left to the reels: plain spins that beat their cost are marked in the books and given their own optimiser group. Vampire Husband: main game 15%, buys 23 to 41%.
- Bonuses keep the spread the reels give them (average win 2 to 4 times the middle win), not the optimiser's default of 4 to 8, which makes them harsher.
- Rounds are seeded, so re-running the simulation gives identical books. A mode can be re-optimised on its own without touching the others.
