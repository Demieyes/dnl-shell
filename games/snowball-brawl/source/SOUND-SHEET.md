# Sound sheet: snowball-brawl

Board: tumble. Built from tools/audio-lab/events.json against games/snowball-brawl. Required = the shell plays it; recommended = top slots have it; optional = only if the game has the feature.

## Core gameplay

| event | need | have | role | length | variants | plugs into | notes |
|---|---|---|---|---|---|---|---|
| Board drops in | recommended | no | whoosh | 0.2-0.8 s | 2 | game.audio.fx.drop | A tumble board falls in. Soft, -44 to -51 dB in the mix. |
| Reel stop / column lands | required | yes: sfx.reelstop | land | 0.14-0.4 s | 4 | sfx.reelstop, game.audio.fx.land | Each reel or column lands. Short, very quiet in the game, themed material, 3-5 variants so a board never repeats one sample. |
| Losing spin | optional | no | ui | silent | 0 | - | Nothing. A losing spin stays silent; a sound here gets irritating fast. |
| Near miss | optional | no | build | 0.4-1.5 s | 1 | (needs shell code) | One bonus symbol short. Usually the anticipation build simply stops; a soft fall-off at most. |

## Wins

| event | need | have | role | length | variants | plugs into | notes |
|---|---|---|---|---|---|---|---|
| Winning combination | required | yes: sfx.win | win | 0.2-1.0 s | 2 | sfx.win | Symbols connect / cluster wins. Solid, short; scales with win size through the count-up, not by getting longer. |
| Symbols clear (tumble) | recommended | no | impact | 0.1-1.2 s | 3 | game.audio.fx.pop | Winning symbols burst. Themed (shatter, splat, pop). |
| Count-up tick | recommended | no | tick | 0.03-0.12 s | 2 rising | game.audio.fx.tick, game.audio.fx.countup, game.audio.fx.countupEnd | The win amount counts up. Tiny, repeated, rising. |
| Small win end (under bet) | recommended | no | win | 0.3-0.8 s | 1 | game.audio.fx.winlow | Count-up ends below the bet. |
| Medium win end (over bet) | recommended | no | win | 0.6-1.5 s | 1 | game.audio.fx.winover | Count-up ends over the bet. |
| Big / Mega win | required | yes: stinger.bigwin | stinger | 2-8 s | 1 rising | stinger.bigwin | Nice to Mega banners. Layered (hit + band + tail), escalating with the tier. |
| Epic / Insane / Max win | required | yes: stinger.maxwin | stinger | 4-16 s | 1 rising | stinger.maxwin | Insane and Max banners. Bigger than win.big: more layers, longer tail. |
| Jackpot celebration | optional | yes: stinger.maxwin | stinger | 4-16 s | 1 | stinger.maxwin | Only for games with a jackpot; reuses win.epic. |

## Bonus features

| event | need | have | role | length | variants | plugs into | notes |
|---|---|---|---|---|---|---|---|
| Scatter / bonus symbol lands | required | yes: sfx.bonusland | land | 0.3-2.8 s | 5 rising | sfx.bonusland, game.audio.fx.scatter | Each bonus symbol landing; rises as more land (2, 3, 4, 5). Short, quieter each repeat; one cuts the last. |
| Scatter anticipation | recommended | no | build | 1.0-3.0 s | 1 rising | game.audio.fx.anticipation | One symbol short with reels to go: slow spin + zoom. A rising build that stops if it misses. |
| Bonus activation | required | yes: sfx.bonustrigger | impact | 1.0-5.5 s | 1 | sfx.bonustrigger | Bonus won. The biggest one-shot in the base game; must feel significant. |
| Into / out of the bonus | required | yes: sfx.transition | whoosh | 1.5-3.5 s | 1 | sfx.transition, game.audio.fx.transitionOut | Scene change into and out of the bonus. |
| Free spins introduction | recommended | no | stinger | 3-8 s | 1 | (needs shell code) | Under the bonus intro card. |
| Free spins retrigger | recommended | no | impact | 1.0-3.0 s | 1 | (needs shell code) | More spins won inside the bonus. Can reuse bonus.trigger, shorter. |
| Bonus ending / total win | recommended | no | stinger | 4-11 s | 1 | (needs shell code) | Total-win card at the end of the bonus. |
| Multiplier activation | required | yes: sfx.wildland | impact | 0.3-1.5 s | 2 rising | sfx.wildland, game.audio.fx.multup | A multiplier lands or hits (snowball splat, hammer strike). Pitch up each step. |
| Mystery symbol reveal | optional | no | impact | 0.4-1.5 s | 1 | (needs shell code) | Only for games with mystery symbols. |
| Collect feature | optional | no | impact | 0.3-1.2 s | 2 rising | game.audio.fx.petrol | Values fly to a collector (Squawk's coins). Game sounds, not money sounds. |

## Atmosphere

| event | need | have | role | length | variants | plugs into | notes |
|---|---|---|---|---|---|---|---|
| Background music | required | yes: music.base | music | 20-90 s | 1 | music.base | Main game loop. Instrumental, must loop cleanly, must sit under the effects. |
| Bonus background music | required | yes: music.bonus | music | 20-90 s | 1 | music.bonus | Bonus loop: its own piece, faster or in a new key, never the base track again. |
| Music intensity levels | optional | no | music | 20-50 s | 4 rising | game.audio.levels | 4 levels of the same piece that cross-fade as the round heats up. |
| Ambient loop | recommended | no | ambience | 20-100 s | 1 | game.audio.ambience | A quiet place sound under the music (snowy village, tavern, harbour). |
| Character sounds | optional | no | impact | 0.3-2.0 s | 3 | (needs shell code) | Non-voice character sounds (throw grunt-free whoosh, stomp). No voices unless Dylan asks. |

## Interface

| event | need | have | role | length | variants | plugs into | notes |
|---|---|---|---|---|---|---|---|
| Button click | required | yes: sfx.click | ui | 0.03-0.3 s | 1 | sfx.click | Any button. Short and dry. |
| Confirm / toggle | required | yes: sfx.confirm | ui | 0.05-0.6 s | 1 | sfx.confirm | Confirm on a feature card, toggles. |
