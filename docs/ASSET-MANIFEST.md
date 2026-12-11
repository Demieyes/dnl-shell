# DNL asset manifest

Generated from `manifest/slots.js` for `sample-lines`. Files go in `games/<game-id>/assets/`. Symbol slots follow the game's own symbol list; feature slots follow its feature count (up to nine, see `manifest/ladder.js`).

Images are PNG with transparency unless the path ends in .jpg. Character clips are WebM (VP9 with alpha), 60 fps. Audio is MP3.

## Symbols

| File | Size | Required | Use |
| --- | --- | --- | --- |
| `symbols/H1.png` | 512 x 512 | Yes | Symbol H1: the whole painting, transparent background. Used on the reels and in the paytable. |
| `symbols/H1.mid.png` | 512 x 512 | No | Symbol H1, optional middle layer of the same painting. Moves a little more than the base when the symbol wins. |
| `symbols/H1.front.png` | 512 x 512 | No | Symbol H1, optional front layer (highlights, gems). Moves the most when the symbol wins. |
| `symbols/H2.png` | 512 x 512 | Yes | Symbol H2: the whole painting, transparent background. Used on the reels and in the paytable. |
| `symbols/H2.mid.png` | 512 x 512 | No | Symbol H2, optional middle layer of the same painting. Moves a little more than the base when the symbol wins. |
| `symbols/H2.front.png` | 512 x 512 | No | Symbol H2, optional front layer (highlights, gems). Moves the most when the symbol wins. |
| `symbols/H3.png` | 512 x 512 | Yes | Symbol H3: the whole painting, transparent background. Used on the reels and in the paytable. |
| `symbols/H3.mid.png` | 512 x 512 | No | Symbol H3, optional middle layer of the same painting. Moves a little more than the base when the symbol wins. |
| `symbols/H3.front.png` | 512 x 512 | No | Symbol H3, optional front layer (highlights, gems). Moves the most when the symbol wins. |
| `symbols/H4.png` | 512 x 512 | Yes | Symbol H4: the whole painting, transparent background. Used on the reels and in the paytable. |
| `symbols/H4.mid.png` | 512 x 512 | No | Symbol H4, optional middle layer of the same painting. Moves a little more than the base when the symbol wins. |
| `symbols/H4.front.png` | 512 x 512 | No | Symbol H4, optional front layer (highlights, gems). Moves the most when the symbol wins. |
| `symbols/L1.png` | 512 x 512 | Yes | Symbol L1: the whole painting, transparent background. Used on the reels and in the paytable. |
| `symbols/L1.mid.png` | 512 x 512 | No | Symbol L1, optional middle layer of the same painting. Moves a little more than the base when the symbol wins. |
| `symbols/L1.front.png` | 512 x 512 | No | Symbol L1, optional front layer (highlights, gems). Moves the most when the symbol wins. |
| `symbols/L2.png` | 512 x 512 | Yes | Symbol L2: the whole painting, transparent background. Used on the reels and in the paytable. |
| `symbols/L2.mid.png` | 512 x 512 | No | Symbol L2, optional middle layer of the same painting. Moves a little more than the base when the symbol wins. |
| `symbols/L2.front.png` | 512 x 512 | No | Symbol L2, optional front layer (highlights, gems). Moves the most when the symbol wins. |
| `symbols/L3.png` | 512 x 512 | Yes | Symbol L3: the whole painting, transparent background. Used on the reels and in the paytable. |
| `symbols/L3.mid.png` | 512 x 512 | No | Symbol L3, optional middle layer of the same painting. Moves a little more than the base when the symbol wins. |
| `symbols/L3.front.png` | 512 x 512 | No | Symbol L3, optional front layer (highlights, gems). Moves the most when the symbol wins. |
| `symbols/L4.png` | 512 x 512 | Yes | Symbol L4: the whole painting, transparent background. Used on the reels and in the paytable. |
| `symbols/L4.mid.png` | 512 x 512 | No | Symbol L4, optional middle layer of the same painting. Moves a little more than the base when the symbol wins. |
| `symbols/L4.front.png` | 512 x 512 | No | Symbol L4, optional front layer (highlights, gems). Moves the most when the symbol wins. |
| `symbols/L5.png` | 512 x 512 | Yes | Symbol L5: the whole painting, transparent background. Used on the reels and in the paytable. |
| `symbols/L5.mid.png` | 512 x 512 | No | Symbol L5, optional middle layer of the same painting. Moves a little more than the base when the symbol wins. |
| `symbols/L5.front.png` | 512 x 512 | No | Symbol L5, optional front layer (highlights, gems). Moves the most when the symbol wins. |
| `symbols/S.png` | 512 x 512 | Yes | Symbol S: the whole painting, transparent background. Used on the reels and in the paytable. |
| `symbols/S.mid.png` | 512 x 512 | No | Symbol S, optional middle layer of the same painting. Moves a little more than the base when the symbol wins. |
| `symbols/S.front.png` | 512 x 512 | No | Symbol S, optional front layer (highlights, gems). Moves the most when the symbol wins. |
| `symbols/W.png` | 512 x 512 | Yes | Symbol W: the whole painting, transparent background. Used on the reels and in the paytable. |
| `symbols/W.mid.png` | 512 x 512 | No | Symbol W, optional middle layer of the same painting. Moves a little more than the base when the symbol wins. |
| `symbols/W.front.png` | 512 x 512 | No | Symbol W, optional front layer (highlights, gems). Moves the most when the symbol wins. |

## Backgrounds

| File | Size | Required | Use |
| --- | --- | --- | --- |
| `backgrounds/base.jpg` | 2560 x 1440 | Yes | Main game scene behind the reels (desktop and landscape). |
| `backgrounds/bonus.jpg` | 2560 x 1440 | Yes | Bonus scene: the same setting at a different time or place. |
| `backgrounds/base.portrait.jpg` | 1440 x 2560 | Yes | Main game scene for phones held upright. |
| `backgrounds/bonus.portrait.jpg` | 1440 x 2560 | Yes | Bonus scene for phones held upright. |

## Reel frame

| File | Size | Required | Use |
| --- | --- | --- | --- |
| `frame/reels.png` | 1400 x 900 | Yes | Ornate frame around the reels. The centre must be transparent; the reel window is the inner 1200 x 720. |
| `frame/backing.png` | 1200 x 720 | No | Panel behind the symbols. Without it the shell draws a dark translucent panel. |

## Character

| File | Size | Required | Use |
| --- | --- | --- | --- |
| `character/poster.png` | 900 x 1400 | Yes | Still of the character. Shown while clips load and wherever video cannot play. |
| `character/idle.webm` | 900 x 1400 | No | Looping idle clip beside the reels. |
| `character/win.webm` | 900 x 1400 | No | Reaction to a win banner (Nice and above). Plays once, then back to idle. |
| `character/bonus.webm` | 900 x 1400 | No | Reaction when a bonus triggers. Falls back to the win clip. |
| `character/bigwin.webm` | 900 x 1400 | No | Reaction to Epic and above. Falls back to the win clip. |

## Titles

| File | Size | Required | Use |
| --- | --- | --- | --- |
| `titles/logo.png` | 1200 x 600 | Yes | Game logo. Intro card and the top corner of the main game. |
| `titles/studio.png` | 600 x 300 | Yes | DNL Studios logo. Loading screen and intro card. Same file in every game. |
| `titles/feature-1.png` | 1000 x 300 | No | Lettered name of feature 1 for its title card. Without it the shell sets the name in the display font. |
| `titles/feature-2.png` | 1000 x 300 | No | Lettered name of feature 2 for its title card. Without it the shell sets the name in the display font. |
| `titles/total-win.png` | 1000 x 300 | No | Lettering for the bonus summary card. Without it the shell sets "Total win" in the display font. |

## Cards

| File | Size | Required | Use |
| --- | --- | --- | --- |
| `cards/feature-1.jpg` | 640 x 400 | Yes | Art for feature 1: features menu card and its confirm card. Required for every feature the game defines. |
| `cards/feature-2.jpg` | 640 x 400 | Yes | Art for feature 2: features menu card and its confirm card. Required for every feature the game defines. |
| `cards/callout-1.jpg` | 640 x 400 | Yes | Art for intro card callout 1. |
| `cards/callout-2.jpg` | 640 x 400 | Yes | Art for intro card callout 2. |

## Win banners

| File | Size | Required | Use |
| --- | --- | --- | --- |
| `banners/nice.png` | 1400 x 500 | Yes | Lettered "nice" win banner. |
| `banners/amazing.png` | 1400 x 500 | Yes | Lettered "amazing" win banner. |
| `banners/epic.png` | 1400 x 500 | Yes | Lettered "epic" win banner. |
| `banners/mega.png` | 1400 x 500 | Yes | Lettered "mega" win banner. |
| `banners/insane.png` | 1400 x 500 | No | Lettered "insane" win banner. |
| `banners/max.png` | 1400 x 500 | Yes | Lettered "max" win banner. |

## Audio

| File | Size | Required | Use |
| --- | --- | --- | --- |
| `audio/music-base.mp3` |  | To ship | Main game music loop. Instrumental. |
| `audio/music-bonus.mp3` |  | To ship | Bonus music loop. Instrumental. |
| `audio/stinger-bigwin.mp3` |  | To ship | Plays under Nice to Mega win banners. |
| `audio/stinger-maxwin.mp3` |  | To ship | Plays under Insane and Max win banners. |
| `audio/sfx-spin.mp3` |  | To ship | Spin pressed. Short; not a continuous spinning sound. |
| `audio/sfx-reelstop.mp3` |  | To ship | A reel lands. A soft thud. |
| `audio/sfx-win.mp3` |  | To ship | Symbols connect. A soft thud with a mellow note. |
| `audio/sfx-bonusland.mp3` |  | To ship | A bonus symbol lands. |
| `audio/sfx-wildland.mp3` |  | To ship | A wild lands. |
| `audio/sfx-bonustrigger.mp3` |  | To ship | Bonus triggered. |
| `audio/sfx-transition.mp3` |  | To ship | Scene change into and out of the bonus. |
| `audio/sfx-countup.mp3` |  | To ship | Loop while a win amount counts up. |
| `audio/sfx-countend.mp3` |  | To ship | The count-up lands on its total. |
| `audio/sfx-click.mp3` |  | To ship | Any button. |
| `audio/sfx-confirm.mp3` |  | To ship | Confirm on a feature card. |

## Control bar

| File | Size | Required | Use |
| --- | --- | --- | --- |
| `ui/dnl-mark.png` | 320 x 320 | Yes | DNL mark, white on transparent. Drawn on the bonus menu button in the control bar. |
