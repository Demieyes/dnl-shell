# Engine's 52-item approval checklist, and how every DNL game meets it

Engine's reviewers tick these 52 items after a game passes the rating queue (Approval -> Guidelines).
Every game from Captain Squawk on must meet all of them **before** it is submitted. The shell does
most of the work; the checks below prove it for each game.

**Run before every submission** (dev server on 3001 with `DNL_GAME=<game>`):

```
DNL_GAME=<game> node tools/check-guidelines.mjs        # browser checks (ONLY=<pattern> for some)
python3 tools/check-wins.py <game> <maths library>      # 5 wins per mode vs the rules; mystery odds
DNL_GAME=<game> node tools/check-sizes.mjs              # every Stake preview size
DNL_GAME=<game> node tools/check-bonus-play.mjs         # bonus play at the main sizes
```

How: **auto** = a check above proves it; **shell** = built into the shared shell for every game;
**game** = each game must supply it (its game.js, art or maths); **Engine** = Engine's own step.

Status on 15 Dec 2026: the shell passes every auto check (tested with Goat's assets, read-only).
Goat of Valhalla is frozen at v20 (see GOAT-OF-VALHALLA-FINAL.md); the shell fixes listed at the end
reach the games after it.

## PreChecks
| # | Item | How |
|---|---|---|
| 1 | Game authenticates with RGS on launch | auto (`Game authenticates`) |
| 2 | Authentication fails correctly with an invalid rgs_url | auto: an error panel says what went wrong |
| 3 | Clicking the bet button sends a play request | auto |
| 4 | No Stake Engine Loader | auto: the shipped bundle is searched; the DNL loading screen is ours |

## Compliance
| 5 | Title unique, no restricted terms | game: names never contain stake/pay/cash/buy/casino/sugar/rush, nor "Gates of", "Bonanza" or a real brand; check Stake before naming |
| 6 | No offensive or inappropriate imagery | game: art review at the style test |
| 7 | Sufficiently distinct from existing titles | game: a new mechanic per game (not a copy of another studio's or of another DNL game's) |
| 8 | Thumbnail meets Stake artwork guidelines | game: Media Editor tile with the Game Title inside the guides, brightness check passed (playbook 4a) |

## RGS requirements
| 9 | Bet levels from the authenticate response | auto: levels, min, max **and the default bet** (fixed 15 Dec: the SDK ignored `defaultBetLevel`) |
| 10 | Active rounds restore the bet amount | auto |
| 11 | Currencies displayed correctly | auto: EUR, JPY, BRL, XSC, XGC |
| 12 | Sub-cent payouts displayed | auto: 0.004 reads 0.004 (fixed 15 Dec: was rounded to 0.00) |
| 13 | Zero-win bets send no end-round | auto (plus: a winning round does send one) |
| 14 | Insufficient balance sends no play request | auto |

## Front end
| 15 | Main frame not scrollable | auto |
| 16 | Space bar bound to the bet button | auto |

## Game rules (INFO page)
| 17 | RTP and max win stated | auto (shell reads both from the maths) |
| 18 | Payout per symbol | auto: the rules page reads the maths' own paytable |
| 19 | Win combinations shown | auto |
| 20 | Modes with description and cost | auto: every mode card has Cost, Return, Max win (+ the mystery odds) |
| 21 | Free game and retrigger conditions | auto: tiers listed; **the retrigger rule is now always stated** (`game.bonus.retrigger`, default "cannot be retriggered"; added 15 Dec) |
| 22 | General disclaimer | auto: Engine's exact text |

## Responsive
| 23-25 | Desktop/Laptop, Popout S/L, Mobile | auto: `check-sizes.mjs` and `check-bonus-play.mjs`; buy coin stays on screen at popout sizes |
| 26 | Double tap to zoom disabled | auto: viewport tag plus `touch-action: manipulation` on html/body from the first paint (iOS ignores the tag alone; fixed 15 Dec) |
| 27 | High-cost modes need confirmation | auto: choose -> confirm -> press spin |
| 28 | Autoplay needs a confirmation step | auto: autoplay opens a panel with START |
| 29 | User interaction guide in the info | auto: the Controls section |
| 30 | Option to disable sounds | auto: volume control in the menu |

## Languages
| 31 | English supported | auto |
| 32 | Invalid language does not break the game | auto (`lang=zz`) |

## Maths against the rules
| 33 | 5 wins per mode match the rules | auto: `check-wins.py` recomputes 5 rounds per mode from the rules' paytable |
| 34 | Mystery odds accurate | auto: `check-wins.py` compares game.js `chances` with the maths' lookup table (Goat: 50.2/40.0/9.8 matches) |

## Stake.US (social)
| 35 | Social translations | auto: every visible word and label scanned in social mode (`social=true` from the link also turns it on) |
| 36 | SC and GC with no "$" | auto |
| 37 | Mode names follow social terminology | game: feature names must avoid the banned words; auto scan catches them |
| 38 | Replay window has no restricted words | auto |
| 39 | English only in social mode | auto (`lang=de` with social stays English) |

## Replay
| 40 | Replay links load and play the event | auto |
| 41 | Optional parameters: currency, language, amount | auto (EUR, en, 2.00) |
| 42 | Replay again after completion | auto: the REPLAY button |
| 43 | Bet cost and multiplier shown | auto: start screen and bar show bet x multiplier and the amount spent |
| 44 | Replay works in Popout S | auto (400x225, social) |

## Final approval checklist (Engine's side, after the above)
| 45 | Game name and provider name | Engine; we keep the title exact on Engine, tile and title screen |
| 46 | Bet-level templates applied | Engine (the maths' max base bet sets the ceiling) |
| 47 | Provably fair and replay enabled | Engine |
| 48 | Front and maths requests approved | Engine |
| 49 | Posted in the approved channel | Engine |
| 50 | Works on older phones (Android, iOS) | shell: animated WebP for Safari (no video alpha); test on a real older phone before submitting when one is to hand |
| 51 | Approval request closed after go-live | Engine |
| 52 | Game released | Engine |

## Shell fixes made on 15 Dec 2026 (games after Goat)

- Default bet taken from the authenticate response's `defaultBetLevel` (nearest level), unless an unfinished round sets its own.
- Sub-cent amounts keep their real digits (up to 4).
- Double tap to zoom off on iOS: `touch-action: manipulation` on html and body in `app.html`.
- Rules page always states the retrigger rule.
- Local test server: test switches (`dev_currency`, `dev_balance`, `dev_levels`, `dev_default`, `dev_resume`) and a request log, for `check-guidelines.mjs`. Dev only; never in a shipped game.
