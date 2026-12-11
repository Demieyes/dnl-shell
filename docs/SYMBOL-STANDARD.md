# DNL symbol standard

How every DNL symbol set is designed, checked and animated. It is the brief
for whoever (or whatever) makes the art, and the checklist a set must pass
before it enters a build. Sources are listed at the end; where a rule is
DNL's own choice rather than something a source states, it says so.

## 1. Before any symbol is drawn

- Lock the style guide first: palette, outline weight, light direction, level of detail. Do not start the set before it is locked.
- Know the background. The area behind the reels is the quietest part of the scene; the set is designed against it, not on white.
- Decide the tiers: low (the card ranks), high, special (wild, bonus). Brief each tier separately.

## 2. Design rules

| Rule | What it means |
| --- | --- |
| Silhouette first | Each symbol must be recognisable as a solid black shape. |
| Two or three dominant colours per symbol | They read faster than many. |
| One key colour per symbol | No two symbols in the set share a key colour and a similar shape. |
| Visual weight follows value | High symbols: richer colour, more detail, larger in the cell. Low symbols: simpler, still polished. |
| One exaggerated trait per character symbol | A hat, a beard, a colour. |
| One family | Same outline weight and light direction across the set. |
| Specials stand apart | Wild and bonus must be recognisable in any reel position, at a glance. |
| No baked-in text | Lettering such as WILD is a separate layer, so it can change by language. |
| Low symbols get the same care | They are on screen most often and set the tone. |

## 2a. Low symbols are the card ranks

DNL games use 10, J, Q, K, A as the five low symbols (L5 = 10 up to L1 = A),
because players already know their order from low to high. High symbols and
specials carry the theme.

| Rule | What it means |
| --- | --- |
| The letter is the symbol | No backing plate or shared frame. The outline of the symbol is the outline of the letter, so the five silhouettes differ by themselves. |
| One lettering face for all five | Thick, with enough body to hold a bevel and a gem inlay at phone size. |
| One key colour each | Five colours that stay apart in grayscale too: vary lightness, not only hue. Cooler and quieter than the high symbols. |
| Themed trim, not themed shape | The game's motif (a bat wing, a rose, a stitch) decorates the letter in one small place and never changes its outline. |
| Ornament rises with rank | 10 is the plainest, A the richest, so the order can be seen without the paytable. |
| Fills the cell | The letter takes about 80% of the cell height. "10" is drawn as one condensed shape. |
| Less than a high symbol | Fewer colours, less detail and a smaller highlight than any high symbol. |

## 3. Checks a set must pass

Run `node tools/check-symbols.mjs <game-id>`. It writes one sheet with the
whole set at reel size on the game's background, in grayscale, and as
silhouettes, and reports which pairs are too alike.

1. Whole set together at actual reel size (150 px desktop, about 70 px on a phone).
2. Grayscale: every symbol still distinct.
3. Silhouette: every symbol still distinct.
4. On the base background and the bonus background.
5. In the running game while the reels settle, not only on the sheet.

## 4. Layers (what makes a still painting animate)

Each symbol is one painting cut into the parts that move, with the area
behind each part painted in so no hole shows.

| Slot | Content |
| --- | --- |
| `symbols/<ID>.png` | Whole painting. The rest pose. Must match the first frame of every animation. |
| `symbols/<ID>.mid.png` | Middle depth: the main subject without its backing plate. |
| `symbols/<ID>.front.png` | Nearest parts: highlights, gems, a raised hand, lettering. |

Low symbols may ship with the base layer only. High and special symbols need
all three.

## 5. Animation states

| State | Who gets it | Length | Rule |
| --- | --- | --- | --- |
| Idle | Every symbol, each with its own small action | loop, 2 to 4 s | Subtle. Must not distract. Kept cheap. |
| Land | Specials only (wild, bonus) | under 0.4 s | One beat as the reel stops. |
| Win, low | Low symbols | about 1.3 s | Simple pop and glow. |
| Win, high | High and special symbols | about 2 s | The main moment. Stronger than low, so value is felt without the paytable. |
| Dim | Non-winning symbols during a win | while the win plays | Lets the winners read. |

- Not every symbol celebrates equally: if all do, none feels like a win.
- A win loop must return to the rest pose.
- The symbol stays inside its cell unless it is a special.
- Glow and sparkle are separate effect layers, so they can be tuned or switched off on slow phones.
- Only winning cells animate; every other cell is a still image.
- Test a full board of animating symbols on a mid-range phone.

## 6. AI-generated sets

Stake Engine names generic AI-generated art among its common rejection
reasons, and bonushunt.gg publishes an AI-art check per game. So:

- Generate the whole set in one session from one style reference, never symbol by symbol from separate prompts.
- Generate on a flat background colour and cut out; do not ask for transparency.
- Repaint or regenerate anything that fails section 3 rather than adding detail.
- Every set is approved by Dylan before it enters a build.

## Sources

- Twin Win Games, "A Practical Guide to 2D Game Art": https://twinwingames.com/guide-to-2d-game-art/
- Gamix Labs, "Spine Symbol Animations for Slot Games": https://gamixlabs.com/blog/creating-symbol-animations-in-spine-for-slot-games/
- Dribbble, "Slot machine design: a guide to game art and visual states": https://dribbble.com/resources/guides/slot-machine-design
- Matt Butler (NetEnt art director), "The Art of Slots": https://gitnation.com/contents/the-art-of-slots
- Spine forum, 2.5D depth-map rig tool: https://en.esotericsoftware.com/forum/d/29934-scripts-for-spine

Lengths in section 5 follow the Gamix Labs figures. The three-layer cut, the
"every symbol idles" rule, section 2a and section 6 are DNL choices.
