import type { LifeLook } from '../shell/sceneLife';
export type FeatureKind = 'chance' | 'spin' | 'buy' | 'mystery';

export type FeatureDefinition = {
	/** what the menu treats it as, when it is not what its ladder slot is (King of the Road: a straight buy in the mystery slot) */
	kind?: FeatureKind;
	/** Slot in the DNL feature ladder (manifest/ladder.js), 1 to 9. Fixes the kind, the cost and the card art. */
	slot: 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9;
	/** Bet mode name in the maths. */
	mode: string;
	/** The feature's name in this game's theme. */
	name: string;
	/** One or two plain sentences. Shown on the confirm card. */
	line: string;
	/** Two or three words for the card menu's strip and check sheet, e.g. '10 free spins' (game.hud.deck). */
	tag?: string;
	/** Volatility, 1 to 5 bolts. */
	rating: 1 | 2 | 3 | 4 | 5;
	/** A mystery buy's odds: which bonus it gives and how often, in percent, measured from the published
	 *  maths (weighted by the mode's lookup table). Shown on its card, its confirm card and in the info. */
	chances?: [string, number][];
};

export type WinTier = 'nice' | 'amazing' | 'epic' | 'mega' | 'insane' | 'max';

// live: the card's circle is a small moving scene of real game pieces instead of a still picture.
// flame is a 6-frame flame strip; count makes a multiplier tick up; symbol pops a game symbol out of the circle.
export type IntroCallout = { title: string; line: string; featureSlot?: number;
	/** a looping clip of the card's own art (a file in the game folder), shown whole in place of the picture */
	video?: string;
	live?: {
	flame?: string;
	/** a fire strip by its name in life.strips, burning behind the pieces (it grows with the count) */
	strip?: string;
	count?: number[];
	symbol?: string;
	tag?: string;
	/** the small word over the count, as on the board's plaque */
	label?: string;
} };

export type GameDefinition = {
	id: string;
	title: string;
	/** whose game it is: a folder in studios/ (default 'dnl') */
	studio?: string;
	version: string;
	questionnaire: {
		character: string;
		setting: string;
		mathsModel: string;
		twist: string;
		maxWin: number;
	};
	palette: { primary: string; secondary: string };
	/** the look of the slow-spin tease (a reel spinning on with the bonus one symbol away): 'glow' (the default,
	 *  a tinted column) or 'storm' (lightning crawls down the waiting reel and arcs to the bonus symbols already down) */
	/** symbols that sit on a rimmed plate so they read as the prizes (the high symbols) */
	plates?: { symbols: string[]; fill: number; rim: number; glow: number; size?: number; /** a plain coloured tile with a thin edge, no inner rim */ flat?: boolean; sets?: { symbols: string[]; fill: number; rim: number; glow: number; flat?: boolean }[] };
	/** a symbol drawn larger or smaller than its cell (the wild and the bonus stand out, the lows are quiet) */
	symbolSize?: Record<string, number>;
	/** the scene darker and calmer behind the board, a colour laid over it: [main scene, bonus scene], e.g. 'rgba(12, 10, 16, 0.38)' */
	sceneShade?: [string, string];
	/** the control bar's own look: 'viking' carved wood and gold trim; buyCoin puts the buy bonus on its own big coin */
	hud?: { /** the bottom bar as a painted board: ui/<name>.webp and ui/<name>-up.webp */ plank?: string; /** colour of the bar's lit figures (wins, free spins); without it a tint of the primary */ accent?: string; /** the bonus menu as one big card at a time with BONUS and SPINS tabs (FeatureDeck), its heading in two lines and its colours: [panel, raised, accent, small text] */ deck?: { title: [string, string]; tones?: [string, string, string, string]; /** the card frames, light to dark, in place of timber */ frame?: [string, string, string] }; /** during a bonus the buy coin's place holds SKIP BONUS, so it can never lie over the board or the bar */ skipCoin?: boolean; /** the bonus menu's small cards show the top of each picture (lettering along the foot left out) */ menuArt?: 'top'; skin?: 'viking' | 'pirate' | 'snow' | 'witch' | /** one plain glass panel, round buttons, no hanging parts; coloured by tone */ 'clean'; /** 'clean': [panel, edge, button face] */ tone?: [string, string, string, string?]; buyCoin?: boolean; /** a white-on-clear mark (e.g. 'ui/dnl-mark.png') struck in gold into the buy coin */ buyMark?: string; /** a round picture (e.g. 'ui/dnl-emblem.png', the DNL crest) used as the whole coin face */ buyFace?: string; /** skip button under the first reels, clear of a sign centred under the board */ skipAside?: boolean; /** skip button in the gutter left of the board on wide screens, and smaller on phones */ skipGutter?: boolean; /** a picture of a ship's wheel (e.g. 'fx/wheel.png', hub open in the middle) set round the spin button in place of the drawn one */ wheel?: string };
	/** how the bonus opens: 'storm' strikes lightning across the screen and lands a bigger, rimmed start card */
	/** 'broadside' (a sea game): three cannons fire across the screen, then the card lands in an oak-and-gold panel */
	/** a wild's multiplier on a bold round badge in its corner, in place of plain lettering across it */
	wildBadge?: boolean;
	/** the bonus's start and total cards show the bonus scene in full colour with the character in it (decor/card-start.webp, card-end.webp) */
	cardScene?: { /** no character on the Free Spins card of an upright screen: the card fills it and hid his head (God of Dice, Dylan, 1 Jan 2027: "He shouldn't be there") */ startAlone?: boolean; /** uprightHeight on the Free Spins card, where the words come lower */ uprightStart?: string; /** she stands on the left of the words and faces them */ left?: boolean; /** his film's height on an upright card (52vh when unset): what he throws up stays under the words */ uprightHeight?: string; /** the Total Win hangs on this painted sign (its plank is the lowest part of the picture) */ sign?: string; /** the cards' scene is drawn sharp, only darker: a flat cartoon goes to mush in a blur */ crisp?: boolean; /** how tall her film stands on a lying screen (118vh): just over 100vh for one who jumps to the top of it */ filmHeight?: string; /** her clips on the two cards (character/<name>), so she acts there and does not stand still */ clips?: { start?: string; end?: string }; /** colour of the light behind the words */ glow: string; /** a scene that is already dark: shown nearly at its full brightness */ bright?: boolean; /** how far the character stands from the right edge, lying screens (default 3vw) */ figureRight?: string; /** the same on upright screens (default -4vw) */ uprightRight?: string };
	bonusStart?: { style?: 'storm' | 'broadside' | 'blizzard' | 'sauce'; /** 'sauce': the colour of what runs over the card's top edge (hot sauce red unless set) */ drip?: string };
	/** realistic effects: blast, a see-through cannon-blast clip (e.g. 'fx/cannon-blast', .webm with a .webp beside it), fire to the right,
	 *  played in place of the drawn flash and smoke wherever a cannon fires */
	fx?: { blast?: string };
	/** the face of the title screen's lines and the buy coin (default Germania One, made for Goat of Valhalla) */
	labelFont?: string;
	/** a reel game's own spin feel, over the shell's (game/constants.ts, SPIN_OPTIONS); measured by tools/check-timing.mjs */
	spin?: Partial<Record<'normal' | 'turbo' | 'super', Partial<{ reelPreSpinSpeed: number; reelSpinSpeed: number; reelSpinSpeedBeforeBounce: number; reelBounceBackSpeed: number; reelBounceSizeMulti: number; reelSpinDelay: number; reelPaddingMultiplierNormal: number; reelPaddingMultiplierAnticipated: number }>>>;
	/** Full Service: a show of its own for every win tier (shell/washShow.ts); its sounds are audio.fx 'tier-nice' to 'tier-max' */
	washShow?: boolean;
	/** God of Dice: the god's hand throws dice over a winning board (shell/DiceRoll.svelte, dice/*) */
	diceRoll?: boolean;
	/** 'gold': the storm entrance, the bonus card, the dice landing, the big win titles and the bonus sky strike with a god's forked gold bolts (game/lightning.ts) */
	lightning?: 'gold';
	/** a fontsource package drawn wherever the shell says 'Titan One' (vite.config.js) */
	uiFont?: string;
	/** 'anime': slashed shapes and split colours on the bar, the bonus menu and the cards (shell/anime.css) */
	skin?: 'anime';
	/** the show behind a big win (WinShow.svelte): fire, fireworks and these symbols thrown about; hero: his clips for the max win */
	winShow?: { /** how big he stands in the middle, 1 as usual: smaller for a character who jumps (sizeUp: on an upright screen) */ size?: number; sizeUp?: number; /** how far he is raised off the bottom, lying screens (the title then hides his feet) */ lift?: string; toss: string[]; hero?: string[]; /** from this banner up he steps into the middle for a big win too, with these clips */ step?: { from: 'epic' | 'mega' | 'insane'; clips: string[] }; /** 'green': witch fire instead of orange */ /** the light and fire drawn sharp on a big screen */ fine?: boolean; /** she stands higher and the max win's title goes under her face */ raised?: boolean; /** a character drawn small in his clips (room for his wings) stands this much larger there */ grow?: number; fire?: 'green'; /** a flat cartoon's own show in place of the realistic fire: a turning sunburst in these two tones, and drawn confetti for the sparks */ flat?: [string, string]; /** what flies about in the flat show in place of paper scraps */ bits?: 'straw' };
	/** open on one full-scene title screen (logo, character, loading bar, tap to continue) instead of the
	 *  feature-card intro; maxWin false hides the "win up to" line under the logo */
	titleScreen?: {
		/** painted labels in place of outlined pills: the "win up to" sign and one for each film (tools: the game's own make_signs.py); the films wear ui/deck-frame.webp */
		signs?: { max: string; films: string[]; /** how far the hanging sign is lifted behind the logo, in title units */ lift?: number };
		/** the loading bar's ends: round shields unless 'bubble' (glossy potion bubbles) */
		caps?: 'bubble' | `symbol:${string}`;
		maxWin?: boolean;
		/** show the intro films (intro.callouts[].video) as two small framed cards on the title screen */
		films?: boolean;
		/** on a phone, stand the two films in a column at the left so they never cover the character's face */
		/** the films' shape, '16 / 10' when unset: Dice Yard's show the square of nests alone */ filmsAspect?: string; /** their width on a wide screen, e.g. '21vw' */ filmsWide?: string; filmsColumn?: boolean; /** on a phone: how far down the column starts, in title units (59 as usual): clear of the "win up to" sign */ filmsTop?: number;
		/** on upright screens: how far he stands from the right edge */
		heroRight?: string;
		/** on upright screens: his size, 1 as usual, so the films clear his face */
		heroScale?: number;
		/** how the title screen gives way to the board: 'sail', a ship (decor/ship.png, bow to the right, main mast
		 *  at mastAt of its width) crosses the screen and the board shows behind it. Without it the screen cuts. */
		exit?: { style: 'sail'; mastAt?: number; ms?: number };
	};
	/** the entrance after the title screen: 'storm' darkens the sky, drops the board in, slams the logo, strikes
	 *  the character in with lightning and raises the controls; 'rise' (a sea game) brings the board up out of the
	 *  water with spray, fires a cannon, swings the logo down on its ropes and slides the character in; 'snowball' (a snow game) throws snowballs that
	 *  splat on the screen, drops the board in and pops the character up out of a burst of snow; 'sauce' (a hot sauce game) floods the screen with sauce that drains away */
	entrance?: { /** he swings in on a rope (shell/HeroSwing.svelte): his picture in his clips' canvas, where his fist is in it, the clip he goes into as he lands */ hero?: { art: string; grip: [number, number]; flourish?: 'dance' | 'win' | 'bigwin' | 'max' }; /** style 'barrow': the picture of the wheelbarrow he rides in on */ barrow?: string; style?: 'barrow' | 'storm' | 'rise' | 'snowball' | 'blaze' | 'bats' | 'move' | 'sauce'; /** 'sauce': the liquid's six colours, back sheet then front sheet (dark, mid, light); ink for Bad Ink */ tones?: string[]; /** 'move': the board rises, he strolls in and plays this named move of his with its effect and sound (Wicker Husband burps) */ move?: string; /** 'bats': a flapping bat strip (frames in one row) for the swarm and the burst */ bat?: Strip; /** 'blaze': realistic fire strip for the flare-ups */ fire?: Strip; /** 'blaze': fireball strip played once where the character appears */ burst?: Strip & { ms?: number } }; /* 'blaze' (a fire game): flare-ups and embers, the character pops out of a fireball */
	/** every symbol drawn at this share of its cell (1 = the whole cell); below 1 leaves room for frame corners */
	symbolScale?: number;
	/** symbols on live LLM2D rigs (game/rigs.ts): the rigs to load, and how wide a rig's picture is against a cell */
	rigs?: { symbols: string[]; scale: number };
	/** draw the frame art over the spinning symbols (for frames whose bars reach into the window) */
	frameOnTop?: boolean;
	/** style: the look of the tease. teaseAt: for a bought mode where fewer bonus symbols can never give a bonus,
	 *  how many bonus symbols must be down before the slow spin and the lean-in start (by mode key, lower case);
	 *  the usual start is one short of bonus.triggerCount. */
	tease?: { /** the owner wants it only one symbol short, however seldom that is (tools/check-teases.py) */ rare?: boolean; /** how long a waiting reel spins on (5 when unset, about a second; 11 is two) */ long?: number; /** 'blaze': a column's fire goes out as its symbols land, so it never hides them */ clears?: boolean; style?: 'glow' | /** an anime power-up: flat inked flames, speed lines and gold bolts up the waiting columns (TeaseAura, tumbling boards) */ 'aura' | /** hay pours down the waiting reels, each in a thumping frame (shell/TeaseHay.svelte) */ 'hay' | 'storm' | 'frost' | 'blaze' | /** the brew boils up the waiting reels (TeaseBrew); tones: foam, light, mid, deep */ 'brew'; color?: number; /** 'blaze': bright edges, embers, outer ring, its shine */ tones?: [number, number, number, number]; /** 'blaze': realistic fire strip climbing the waiting columns */ fire?: Strip; teaseAt?: Record<string, number> };
	character: {
		/** all his clips start and end in the same pose: each is played to its end and the next follows on, all kept loaded */
		handOver?: boolean;
		/** clips of his own beyond the usual set (character/<id>.webm + .webp; needs handOver): grab as he takes the coins, max for
		 *  the max win, idle2 to idle6 to pass the time between spins, boom as bombs go off, dance on a 4th tumble win in one spin, and
		 *  smallwin and anticipate when he has clips of his own for them (else his win and tease stand in) */
		/** with a small-win clip of his own: his full win clip from this win up (100 = 1x the bet); else board.calmWin.below */ fullWinFrom?: number;
		/** short clips (named in extras) he plays as a spin starts, one each spin in turn, so he is never just standing while the
		 *  reels turn. Each should be about a spin long (1.4 to 1.8 s); a win or a move hurries him out of one. */
		spinBeats?: string[];
		/** he does them in the bonus too (a character without moves of his own stood still through the free spins) */
		beatsInBonus?: boolean;
		/** he holds the middle of his tease for as long as it lasts: from and to in its film, s (shell/Character.svelte) */
		teaseHold?: [number, number];
		extras?: ('grab' | 'max' | 'idle2' | 'idle3' | 'idle4' | 'idle5' | 'idle6' | 'honk' | 'boom' | 'dance' | 'smallwin' | 'anticipate' | /* Full Service: she fires the pressure washer */ 'spray' | /* his lines, each with its voice in audio.fx under the same name */ 'idle7' | 'sayhi' | 'sayone' | 'sayshucks' | 'saybonus' | 'saybig' | 'saymore' | 'saymax')[];
		/** a clip's own length in ms when it is not clipMs long (the moves' clips too) (the iPhone pictures are sent back to idle after it) */
		/** the big acts in his rest film, [from, to] in seconds, each starting in the film's first pose: left out while spins are going */ quiet?: [number, number][]; /** how far each frame of each clip is from their common pose (tools/make-clip-rest.py), for the hand-over */ clipRest?: Record<string, number[]>; clipLengths?: Record<string, number>; /** on a phone: this much further in from the right edge, in vw */ portraitIn?: number; /** his height is at most this many times the room between the board's frame and the screen's edge */ gapFit?: number;
		/** a clip filmed with him smaller in the picture (room for wide arms): how much to grow it, about his feet, to his usual size */
		clipZoom?: Record<string, number>;
		/** a clip that leans over the reels is moved off them by this share of his picture's width (minus = left) */
		clipShift?: Record<string, number>;
		/** mirror the clips so the character faces the board (studio rule: the mascot always faces the reels) */
		flip?: boolean;
		/** also show him on a phone held upright (smaller, under the board, left) */
		portrait?: boolean;
		/** on a phone held upright: grow him by this much (1.5 = half as big again); the extra goes down behind the bar */
		portraitScale?: number;
		/** how much of that bigger picture may rise over the board's bottom edge (default 0.3): his empty headroom, no more */
		portraitRise?: number;
		/** her tallest, in widths of the room left of the board (for squarer screens, where she would stand over the reels) */
		fitGutter?: number;
		/** the empty share of his picture on each side (clips shrunk inside it): that much may pass the screen edge */
		inset?: number;
		/** moves a mascot on the right further from the board, by this share of her clip's width (a clip with empty room at its sides) */
		shift?: number;
		/** his height against the screen's (1 = full height); smaller so what he holds fits beside the board */
		scale?: number;
		/** he is a live LLM2D rig (shell/CharacterRig.svelte): assets/rigs/<file>, its clip for each thing the shell asks for, the part of its picture to show, and for a clip that lasts as long as its moment, the seconds of it that go round */
		rig?: { file: string; clips: Record<string, string>; frame: [number, number, number, number]; hold?: Record<string, [number, number]> };
		/** how long one play of a reaction clip lasts, in ms (default 5150, Goat's); the iPhone pictures go back to idle after it */
		clipMs?: number; /** one clip cuts straight to the next, with no fade between them: a flat cartoon whose clips all start and end in one pose showed two bodies (a third arm) while they crossed (Dylan, 29 Dec 2026) */ cut?: boolean;
		/** he throws at the board (Snowball Brawl): a bomb that falls in stays hidden until a snowball from `from` (his
		 *  hand, as fractions of the clip canvas) hits its cell, and the bomb splats in where it lands (like Goat's zap) */
		throw?: { from: [number, number]; /** his throw clip (character/<clip>.webm + .webp) and the ms into it the ball leaves his hand */ clip?: string; releaseMs?: number };
		/** a tap on him makes him react (reviewers: the character should be more interactive) */
		tap?: boolean;
		/** his clips stop at the knees: on a phone the cut melts away instead of showing as a line */
		cropped?: boolean;
		/** how long one clip takes to fade in over the last (ms, default 220) */
		crossMs?: number;
		/** the clips' canvas in pixels (the poster has the same size) */
		canvas?: [number, number];
		/** a folder of clips (idle, win, bigwin, letdown, tease .webm and poster.png) worn in the bonus scene */
		bonusOutfit?: string;
		// something he sits in (sizes in vh): back drawn behind him, front over him; lift raises him, scale sizes him
		seat?: { back: string; front: string; aspect: number; width: number; bottom: number; lift: number; scale?: number; shift?: number; fire?: string };
		side: 'left' | 'right';
		/**
		 * The character on LLM2D's FlipStage player (files in assets/<folder>: clips.json, packs, blockstream.json,
		 * morphs.bin, transcode.js, basis/). `frame` is the rectangle [x, y, width, height], in still pixels, that the
		 * video version's picture covers, so both stand in the same place; `stillHeight` the still's height in pixels;
		 * `cues` maps the shell's reactions (win, bonus, bigwin, letdown) to this character's cues.
		 */
		/** phones held upright play the video clips instead of the llm2d player (not on WebKit, where the player stays) */
		llm2dDesktopOnly?: boolean;
		llm2d?: {
			folder: string;
			/** playback speed (1: as cut) */
			speed?: number;
			frame: [number, number, number, number];
			stillHeight: number;
			graph: { rest: string; accents?: string[]; reactions?: Record<string, { clip: string; over?: string[]; lagMs?: number }>; holds?: Record<string, unknown> };
			cues: Record<string, string>;
		};
	};
	intro: {
		/** Volatility shown on the start screen, 1 to 5. */
		volatility?: number;
		/** Two features to show off. `featureSlot` gives the callout that feature's lettering and picture. */
		callouts: [IntroCallout, IntroCallout];
	};
	/** Each symbol's own small movement at rest: tick, tip, bob, beat, flap, rock or breathe. */
	/** 'tumble': a pay-anywhere board whose symbols drop in and tumble (no spinning reels). symbolScale draws a symbol smaller or larger than its cell. */
	/** frame/reels.png drawn at any size: its pixel size and the board window inside it [x, y, width, height] */
	/** how wide the corner logo is on wide screens, in layout units (300 when unset); less when the board leaves less room */
	logoWide?: number;
	/** false: a bonus lights the frame's edge in its colour but leaves the painted frame's own colours alone */
	frameDye?: boolean;
	/** bleed: a published game whose frame may run a little past a phone's edge, kept at the size it passed review with */
	frameArt?: { size: [number, number]; window: [number, number, number, number]; bleed?: boolean };
	/** The character's named moves (the maths' `move` event): move symbol -> its name card, colour and drawn effect */
	moves?: Record<string, { name: string; color: string; effect: 'fire' | 'splash' | 'quake' | 'mow' | 'burp' | 'frogs' | 'broom' | 'claws' | 'goo' | 'poof';
		/** his own clip for it, character/<move>.webm + .webp: ms into it the move lands (the effect starts there) */
		windMs?: number;
		/** where on that clip's picture it comes from (his mouth, his cup), as fractions of its width and height */
		source?: [number, number] }>;
	/** Where the board sits and how big it is, per layout, over the standard placement (game/constants.ts) */
	placement?: Partial<Record<'desktop' | 'landscape' | 'tablet' | 'portrait', Partial<{ x: number; y: number; scale: number }>>>;
	/** Gear Jammer: the running highway behind the board with the cab driving at the player (shell/Road.svelte), in place of a
	 *  character. Files in the game folder: the day and night paintings (1536 x 1024, vanishing point at the middle, 519 down), a
	 *  sheet of three roadside things (768 x 512: pole, cactus, rocks) and the cab, under the trailer and on its own. */
	road?: { day: string; night: string; roadside: string; cab: string; cabSolo: string; /** him, cut out of the cab: a still and character/<clip>.webm|webp of the same square; `driverBox` is its left, top, width and height as shares of the cab */ driver?: string; driverBox?: [number, number, number, number] };
	board?: { kind: 'reels' | 'tumble'; /** loaded wilds (W) carry numbers and the Big Rig (R) hitches them to its own; P is a wild whose load is gone */ hitch?: boolean; /** the columns turn, always full, from the press until they land; `blanksIn`: the mode whose reels hold only wilds and blanks */ roll?: { blanksIn?: string }; symbolScale?: Record<string, number>;
		/** the scatter template's multiplier bombs: M symbols show `x<value>`, light up when a winning sequence ends and fly
		 *  into the win, which multiplies; the sign over the board shows the bomb total in free spins only. `label` names it
		 *  (default 'TOTAL MULTI'). `superSymbol`: the super bonus symbol (pays a prize when a bonus starts). */
		bombs?: { label?: string; superSymbol?: string };
		/** upright screens: how far the multiplier sign moves sideways, in cells, to stay clear of the character */ signShift?: number;
		/** wide screens: how far the sign stands above the board, in cells (0.5), and its size (1), for a slimmer frame */ signUp?: number; signSize?: number;
		/** falling symbols run this far past their place as they land, in cells, and spring back */ landBounce?: number;
		/** the colour of the numbers that fly to the multiplier sign (pink) */ flyColor?: number;
		/** 'snow': a win throws a frost ring off each winner and the winners hop; as they clear they burst into lumps of
		 *  snow (Snowball Brawl: reviewers marked plain win animations down) */
		/** how long a win stays lit before it bursts, ms (520): longer lets the symbols' own clips be seen */ winHold?: number;
		/** most wins are small, so they stay calm: a win of less than `below` (hundredths of the bet) keeps its symbols in their cells,
		 *  each making its own small move (game.react) for `hold` ms, with the board only a little dimmed and a smaller amount; the
		 *  symbols' filmed clips play from `below` up. Either way the winners go in a small puff of their own colour (`pop`). The
		 *  character sits out wins under 1x. (Hot Mess: Dylan found full effects on every win overwhelming, Dec 2026) */
		/** a soft shadow under every symbol, thrown on the board (made from its own picture) */ shadows?: boolean;
		signLines?: string[];
		calmWin?: { /** the winners blow up instead of puffing away (game/sauceBlast.ts): symbol name -> the bits it throws */ blast?: Record<string, import('./sauceBlast').Bit>; /** the winners play their filmed act (liveSymbols) instead of the shell's jump */ acts?: boolean; /** what the burst leaves behind it: 'sauce' (default), 'smoke', or 'shock', an anime impact of streaks and a ring */ ground?: 'sauce' | 'smoke' | 'shock'; below: number; hold: number; dim?: number; amount?: number; pop?: Record<string, number>;
			/** the wins from `below` up, and the bonus symbols of a trigger, make the same jump again and again (every `beat` seconds)
			 *  over bigger light, instead of a filmed clip */
			strong?: { hold: number; beat: number; dim?: number; trigger?: number } };
		winFx?: 'snow' | 'potion' | 'straw' | 'fire' | /* Bad Ink: pink and violet splashes as a bottle is inked over */ 'ink';
		/** tumbling boards: the winners blow up as in calmWin.blast, with any way of showing the win: symbol name -> [bits, colour] */
		winBlast?: { symbols: Record<string, [import('./sauceBlast').Bit, number]>; ground?: 'sauce' | 'smoke' };
		/** reel boards, where winners stay put: each winner goes off in a flash with its own bits flying (game/sauceBlast.ts), reel by
		 * reel: symbol name -> [bits, colour of the ground and of tintable bits]; `ground` is what spreads under it, `jolt` a small shake */
		winBurst?: { symbols: Record<string, [import('./sauceBlast').Bit, number]>; ground?: 'sauce' | 'smoke' | 'none' };
		/** one bonus symbol short of the trigger with columns still to fall: the rest drops slowly with the camera zoom */
		tease?: boolean; /** with tease: the board is also held two bonus symbols short, while the columns still to come outnumber the symbols still needed by at least this many (stateTumble heldFor) */ teaseEarly?: number; /** an exported LLM2D symbol set (src/l2d), ids = symbol names in lower case */ l2d?: string; l2dFit?: Record<string, [number, number, number]>; /** symbols drawn without their rig (new art, no rig yet) */ l2dSkip?: string[]; /** the rig is the symbol at rest, landing and in a small win only; the game's drawn sheets (liveSymbols) still play a big win, a trigger, a boost and a glance, and the shell keeps its own squash and win timing (rule 21) */ l2dRest?: boolean; /** a plate behind each symbol: symbol name -> image (opt-in) */ tiles?: Record<string, string>; /** tile size as a share of a cell (default 0.96) */ tileSize?: number; /** the plate a winning (lit) symbol shows instead */ tileLit?: string;
		/** a smooth fire strip over the bonus symbol's own fire: `at` its bottom centre and `w` its width, in parts of the symbol */
		scatterFire?: Strip & { at: [number, number]; w: number; /** follow a bone of the symbol's skeleton, so the fire grows and moves with it: bone-space bottom centre [x, y up] and width, in skeleton units */ bone?: { name: string; at: [number, number]; w: number } } };
	/** how each symbol reacts when it wins, drawn in code (game/react.ts); a symbol with its own clip plays that instead */
	react?: Record<string, import('./react').ReactKind>;
	/** how each symbol arrives as its reel stops (game/land.ts) */
	landing?: Record<string, import('./land').LandKind>;
	/** at rest every symbol plays its second clip (liveSymbols.clips '<id>2') now and then, and its small movement is bigger */
	liveIdle?: boolean;
	idle?: Record<string, import('./idle.svelte').IdleKind>;
	/** 0 to 1: how much of the drawn-in-code idle is kept on top of the symbols' own films */
	idleGain?: number;
	/** every so often a hop runs across the resting board from left to right, one symbol after the other */
	idleWave?: boolean;
	/** the farmyard behind the board moves (shell/FarmLife.svelte) */
	farm?: boolean;
	/**
	 * Living symbols: each symbol's hand-drawn win clip, a sheet of frames in a grid (symbols/live/<id>.webp).
	 * The clip starts and ends on the symbol's own picture. `scale` is the clip frame's size against the
	 * symbol's cell (the drawing sits smaller in its frame to leave room for flashes); `ms` is each clip's length.
	 */
	/**
	 * Reviewer polish (Engine review, Dec 2026: "games feel dead except the mascot"), for every game made or changed
	 * from now on. spinZoom: the board pushes in a little as each spin's symbols arrive. backgroundBlur: the scene
	 * behind the board is softly blurred (in vmin), so the board stands out. livingBoard: between spins the symbols take
	 * turns playing their own clip, so the board never sits still. smallWin: the character plays his short small-win
	 * clip (character/smallwin) on every win below the banners. anticipation: he plays his anticipation clip
	 * (character/anticipate) as the bonus symbols build up, two short of the trigger.
	 */
	polish?: { /** false: no handful of coins and eggs out of the board at a louder win (shell/WinPunch.svelte): Dylan, 1 Jan 2027, "random every once in a while. Looks bad" */ throwCoins?: boolean; /** false: the symbols do not squash as their reel lands */ landSquash?: boolean; /** every win is bigger (Dylan, 29 Dec 2026: "the wins need to be more exaggerated"): the winners swell, coins are thrown out over the board, the amount grows with the win and counts up, the board jolts, the banners start louder */ /** a special spin stays chosen, spin after spin, until the player turns it off */ keepSpins?: boolean; bigWins?: boolean; /** the character is never still for long between spins */ restless?: boolean; /** the big win screen darkens the board but not the character (right-hand side games) */ litCharacter?: boolean; /** the camera never pushes in for the tease or the bonus trigger (Dylan, Dec 2026: far too much, and it made the game stutter) */ stillCamera?: boolean; spinZoom?: boolean; backgroundBlur?: number; livingBoard?: boolean; smallWin?: boolean; anticipation?: boolean };
	liveSymbols?: { frame: number; cols: number; scale?: number; clips: Record<string, { frames: number; ms: number; /** its own frame size, scale and middle, for a clip filmed with room for fire round it */ frame?: number; scale?: number; anchorY?: number; /** false: never played between spins (livingBoard), for an effect so big it would read as a win */ glance?: boolean; /** it climbs out of its cell: drawn over every neighbour while it plays */ front?: boolean }> };
	/** Scene life: how many petals (or leaves, embers, snow) drift down, and their colour. */
	ambient?: {
		petals?: number;
		petalColor?: string;
		/** Slanted beams of light across the scene. */
		rays?: number;
		/** Warm flicker over each candle: [x, y] as fractions of the background picture. */
		candles?: { wide: [number, number][]; tall: [number, number][] };
		/** Small flocks of decor/flyer.png cross the top of the scene now and then. */
		/** 'natural' leaves the flyers their own colours (a white gull), true dims them into the distance (bats) */
		flocks?: boolean | 'natural';
		/** Sparkles twinkling on the painted sea: the band [x0, y0, x1, y1] in fractions of the background, per crop. */
		glints?: { count?: number; wide?: [number, number, number, number]; tall?: [number, number, number, number] };
		/** Soft clouds drifting across the sky band [y0, y1] (fractions of the screen), per crop. */
		clouds?: { count?: number; wide?: [number, number]; tall?: [number, number] };
	};
	/** Scene life (shell/Life.svelte): positions are [x, y] fractions of the background picture, per crop. */
	// extra sound (files without extension; .webm and .mp3 of each): effects with variants, music in levels, ambience
	audio?: { /** win and bonus sounds that take turns: a new one fades out the last (names of slots or fx) */ lane?: string[]; fx?: Record<string, string | string[]>; levels?: { base?: string[]; bonus?: string[] }; ambience?: string; ambienceVolume?: number; musicVolume?: number; volumes?: Record<string, number>; silence?: string[]; /** the tease sound ends as the last column lands: it starts as far from its own end as the tease is long */ teaseEnds?: boolean; /** holds the whole mix under full level */ limiter?: boolean; /** a sound that, as it starts, fades out what still rings of others (e.g. the trigger cuts the bonus landing) */ cuts?: Record<string, string[]>; /** the lowest music level each piece plays at (0 = muffled) */ levelFloor?: { base?: number; bonus?: number }; /** effects that dip the music and ambience while they play: effect name -> share of full level kept (e.g. 0.3) */ duck?: Record<string, number> };
	// the bonus wipe as a fire wave: a 6-frame flame strip and the symbols tossed up in it
	wipe?: { /** one of the game's giant dice rolls across with the next scene behind it (shell/DiceWipe.svelte) */ dice?: boolean; /** hens run across the screen pushing a wall of straw (shell/Stampede.svelte) */ stampede?: { wall: string; hens: string }; flame?: string; debris?: string[]; /** false: no swarm of decor/flyer.png in the wipe (the fade alone) */ flyers?: boolean; /** a picture of a ship: the sea rises with it over the screen (shell/Tide.svelte) */ tide?: string; /** the tide's rider filmed: a see-through clip that goes round, and the same as moving WebP for Safari */ rider?: { clip: string; still: string }; /** painted waves (shaded, no outline) for a game in painted art */ painted?: boolean; /** the liquid's colours, main scene and bonus */ tones?: { back: string; mid: string; front: string; dark: string; ink: string; foam?: string }[] };
	life?: {
		/** a horizontal strip of six fire frames, played as a flipbook */
		flame?: string;
		/** a soft steam puff */
		steam?: string;
		/** the sprite strips the `burns` of each crop use, by name */
		strips?: Record<string, Strip>;
		/** embers rising over the board */
		embers?: number;
		/** flames on the board frame: [x, y, width] in frame-art pixels, at each flame's bottom centre */
		boardFlames?: [number, number, number][];
		wide: LifeSet;
		tall: LifeSet;
	};
	/** The background picture itself moves (shell/sceneLife.ts): its life map is backgrounds/life.png and life.portrait.png
	 *  (red: sky, green: leaves and grass, blue: bulbs). `smoke` is [x, y, size] of a grill or chimney, as shares of the
	 *  picture (size of its height); `same`: the bonus scene uses the same picture, so it plays on through the change. */
	sceneLife?: { same?: boolean; wide: LifeLook; tall: LifeLook; /** the bonus scene's own, where its picture is another one */ bonusWide?: LifeLook; bonusTall?: LifeLook };
	/** The logo's own life (shell/LogoArt.svelte), on top of the breathing and shine every logo has: a fire strip
	 *  behind it, its box given in fractions of the logo picture, and sparks that rise from points of it. */
	/** Live lightning over painted art: the bolts cut out of each image (asset key: title.logo, banner.nice, ...)
	 *  by tools/make-bolts.py; they rest dim and a band of light travels round them once every `period` seconds. */
	bolts?: { period?: number; files: Record<string, string> };
	logoLife?: { /** the sign swings gently from its top edge, as if hung on ropes */ sway?: boolean; /** four-point star glints that twinkle in turn at these spots, [x, y] in fractions of the logo */ glints?: [number, number][]; flames?: Strip & { box: [number, number, number, number] }; sparks?: [number, number][]; /** flame crowns cut from the logo, each [x0, y0, x1, y1] in fractions of it, flickering up from their base */ tips?: { src: string; box: [number, number, number, number] }[] };
	/** The cuts of ui/digits.png: sheet size, and [x, y, width, height] for each character. */
	/** The game's win-number font: the money counting up on the board. A face bundled in shell/theme.css,
	 *  drawn in gold with a dark bronze edge. Picked by Dylan for each game. */
	winFont?: string;
	/** symbols that play their living clip on their own now and then while they rest (every 4 to 9 s, each
	 *  on its own timer), as well as on a win: Captain Squawk's gold coins */
	liveAtRest?: string[];
	/** how long such a symbol rests between two of its clips, in ms: at least, at most (3500, 14000) */
	liveRest?: [number, number];
	/** how large the resting movements (`idle`) are: 1 is barely seen, 2 reads as alive */
	idleLevel?: number;
	/** Bad Ink's Cover-Up: the bottle colours in the order they are covered, for the meter under the board (shell/CoverMeter.svelte);
	 *  clip: what he plays as he covers one (default 'win'); label: the meter's word */
	coverUp?: { order: string[]; clip?: 'win' | 'bonus' | 'bigwin'; label?: string };
	/** Full Service: her spraying clip's middle (seconds), and the washer's tip through it every `step` seconds: x, y as fractions of her
	 *  picture and the way it points. Written by the game's make_clips.py */
	nozzle?: { hold: [number, number]; step: number; tips: number[][] };
	/** painted car wash foam (decor/foam-1..3.png) covers the screen in the entrance and in every change of scene (shell/FoamFlood.svelte) */
	foam?: boolean;
	/** Full Service's Pressure Wash (game/washFx.ts, shell/GaugeMeter.svelte): the gauge's multipliers, how many washes lift it a step,
	 *  and what she plays as she hoses (default 'win') */
	wash?: { gauge: number[]; perStep: number; clip?: 'win' | 'bonus' | 'bigwin' | 'spray' };
	/** symbols that play their living clip as they land */
	liveOnLand?: string[];
	/** symbols that play their living clip at each grab (stateGame.coinShine), with the coins: the parrot */
	grabbers?: string[];
	digits?: { width: number; height: number; glyphs: Record<string, [number, number, number, number]> };
	/** The tint of the reel window, which the scene shows through. */
	glass?: { color: string; alpha: number };
	features: FeatureDefinition[];
	/** False only for test games whose maths was not built to the ladder's prices. */
	strictLadder?: boolean;
	/** `tiers` names the bonus by how many trigger symbols landed, when more of them gives a better bonus. */
	/** Captain Squawk: Squawk's Grab. levels are the grab multipliers; every perLevel parrots in the
	 *  free spins lift the grab one level; startLevel is the level each bonus size starts on, by the
	 *  number of bonus symbols that started it. */
	grab?: { levels: number[]; perLevel: number; startLevel: Record<number, number> };
	/** Dice Yard's egg bonus: hold and win on a board of nests in place of free spins on the reels (game/yard.svelte.ts, shell/Yard.svelte) */
	yard?: boolean;
	bonus: { name: string; triggerSymbol: string; triggerCount: number; tiers?: Record<number, string>;
		/** For each tier: the ladder slot whose card art and title lettering its start card shows. */
		/** God of Dice: dice already in his hand as this bonus starts */ startDice?: Record<number, number>;
		tierSlots?: Record<number, number>;
		/** For each tier: the line under the title on its start card. */
		tierLines?: Record<number, string>;
		/** The retrigger rule as the rules page states it. Left out: free spins cannot be retriggered. */
		retrigger?: string;
		/** A bonus in parts (Cauldron Queen): the first part's spins per tier, and what its start card calls them */
		tierSpins?: Record<number, number>;
		/** Where several counts of bonus symbols start the same bonus: which tier each count is (6 and 7 eggs: tier 4) */
		tierOf?: Record<number, number>;
		spinsLabel?: string;
		/** Each bonus's own look, by number of bonus symbols: `light` is laid over the scene (any CSS background), `color`
		 *  dyes the frame, `air` drifts about, and its start card is a big slammed-in title with `tag` over it and `opens` under it */
		/** the start card writes the bonus's name in the same big slammed-in letters as the spins, not its lettering picture */
		boldTitles?: boolean;
		looks?: Record<number, { color: string; accent: string; light: string; air: 'straw' | 'fireflies' | 'embers'; stringLights?: boolean; tag: string; opens?: string }>;
	};
	rules: string[];
	winTiers: Record<Exclude<WinTier, 'max'>, number>;
};

export type LifeSet = {
	/** painted bulbs that twinkle: [x, y, size] */
	lights?: [number, number, number?][];
	/** the lamp that glows and stutters */
	lamp?: [number, number];
	/** vents that steam: [x, y, size] */
	steam?: [number, number, number?][];
	fires?: { x: number; y: number; w: number; scene?: 'base' | 'bonus' | 'both' }[];
	/** fires drawn as looping sprite strips (tools/fx/flames.py), over the background's own painted fires:
	 *  `at` is the fire's bottom centre, `w` its width in hundredths of the picture's height */
	burns?: { strip: string; at: [number, number]; w: number; flip?: boolean; /** firelight round it (default true) */ light?: boolean; /** drawn with a screen blend, so a realistic fire's dark edges vanish into the scene */ screen?: boolean; scene?: 'base' | 'bonus' | 'both' }[];
	/** a piece of the painting lifted out as its own layer (rubbish in a bin) that hops when a spin starts: its box in the picture */
	jiggle?: { img: string; box: [number, number, number, number]; scene?: 'base' | 'bonus' | 'both' }[];
	/** painted smoke lifted out of the background (and filled in behind), set drifting: its box in the picture */
	smoke?: { img: string; box: [number, number, number, number]; scene?: 'base' | 'bonus' | 'both' }[];
};

/** A sprite strip made by tools/fx/flames.py: one row of frames. */
export type Strip = { src: string; frames: number; size: [number, number]; fps?: number; /** frames per row when laid out in rows (canvas strips: at most 4096 px a side) */ cols?: number };
