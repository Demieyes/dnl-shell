# New game brief

Dylan answers these before anything is built. One line each is enough. Everything not asked
here is already decided for every DNL game (see `docs/STUDIO-RULES.md`) and is not asked again.

## The game

1. **Name of the game:**
2. **The character** (who stands beside the reels; what they wear; one line on their attitude):
3. **Which side they stand on** (the Bride stands left, the Husband right):
4. **The setting** (where it happens, time of day, mood):
5. **Two colours for the game** (the main colour of the buttons and a second, usually gold):

## The art (must be answered before any is drawn)

- Who is the character, and what is his attitude?
- The five low symbols: what family are they, and what makes each one different (shape, prop, expression)? Not gems, letters or icons.
- What are the win numbers made of (sauce, gold, wicker, chrome)?

## The reels

6. **Board size** (default 5 reels x 4 rows, 1,024 ways):
7. **The four high symbols** (four objects from the theme, best to worst):
8. **Low symbols** stay 10, J, Q, K, A, redrawn in the theme. Say only if this game should differ.

## The bonus

9. **The bonus mechanic in one sentence** (what is special in the free spins; it must not be a
   copy of another DNL game's):
10. **Names for the three bonus sizes** (3, 4 and 5 bonus symbols):
11. **What the wild looks like and what the bonus symbol looks like:**

## The nine features (same kinds and prices in every game; this game only names them)

| Slot | Kind | Price | This game's name | What it does in this game |
|---|---|---|---|---|
| 1 | chance | 3x | | bonus lands more often |
| 2 | chance | 6x | | every bonus is the middle or top size |
| 3 | chance | 20x | | every bonus is the top size |
| 4 | single spin | 250x | | the mechanic, guaranteed once |
| 5 | single spin | 1,000x | | the mechanic, guaranteed in strength |
| 6 | single spin | 2,000x | | only top symbols; the route to the max win |
| 7 | bonus buy | 100x | | |
| 8 | bonus buy | 300x | | |
| 9 | mystery | 500x | | always a bonus, size unknown |

## Sound

12. **Main-game music in a few words** (instrumental only):
13. **Bonus music:** a faster version of the main music unless said otherwise.

## The show (the Captain Squawk standard, docs/STUDIO-RULES.md; must be answered before any is drawn)

- What does the character do to enter (a rope swing, a jump, a drive-by), and what does he land into?
- What crosses the screen between the game and the bonus (a ship on a wave, a swarm, a fire)? Which one picture is it made of?
- Which symbol is the star, what piece of the theme does it sit in, and what does it do when it acts?
- What do the wild and the bonus symbol look like with their raised words on them?
- What makes the bonus song sound different (instruments, speed)?

## Anything this game must do differently from Vampire Husband

14.

---

# Answers and decisions (Dylan, 29 Dec 2026)

- **Why this game:** Cauldron Queen failed review again; Dylan wants funny / raunchy (crude adult humour, nothing sexual), pointing at Dead Beat Dads (6ix Studios) passing. Every symbol is a joke.
- **Look:** illustrated bold-outline cartoon. Code-drawn flat art was judged NOT good enough ("It is not"). The art is Layer **Muse Image 2.0 at 0.3 units a picture** (7 pictures, 2.1 units), cut off green by `source/tools/key.py`. Layer had 0.16 units left afterwards.
- **Character:** the shaky tattoo artist, left of the board, facing it. Two drawn poses (idle, lunge); his six clips are filmed from them in code (`source/tools/make_clips.mjs`). More poses (sad, cheering) would be 0.3 units each.
- **Symbols:** H1 tiger labelled LION, H2 skull BORN TO LOOSE, H3 chicken-eagle FREEDUM (it came with a US flag; Dylan has not said whether to keep it), H4 heart with a scribbled-out name and MOM; L1-L5 ink bottles A K Q J 10; W tattoo machine; S upside-down horseshoe FREE SPINS. Spare: a dragon (source/art/sym/H5.png). The tiger has four faces (source/art/tiger) for its win.
- **UI:** "Fix the UI like have for studio": the shell's own bar, buy coin and menus, themed; no drawn stand-ins.
- **Bonus: Cover-Up** (Dylan: bottles turn WILD, not into the tiger; "create it in a way where they feel they only need one more symbol turned into a wild for a huge win"):
  - A covered bottle colour is wild on reels 2-5 and the tiger on reel 1, for the rest of the bonus. Order 10, J, Q, K, A.
  - In free spins a wild on reel 3 is the needle: it covers the next colour that spin; with all five covered it adds +1 to the win multiplier.
  - 3 / 4 / 5 bonus symbols: Cover-Up 10 spins 1 colour, Super Cover-Up 8 spins 2 colours, Blackout 12 spins 3 colours (at least 1,000x).
  - No bonus symbols land in the bonus (his standing rule). The "one more" feeling must be honest: a meter of the five bottles with the next one marked, and the real steep ladder (one spin averages about 5x, 29x, 111x, 283x, 928x with 1 to 5 colours covered). No faked near-misses.
  - Feature spins: Touch-Up (250x, 3 colours, a 4th on 3 in 4), Full Sleeve (1,000x, all five), Max Ink (2,000x, chance at max win).
- **Process:** build pattern as always: media, Engine test version, never submit without his yes. "Bad Ink" is a working name (a US TV show used it; Stake not checked).
