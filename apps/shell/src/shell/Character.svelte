<script lang="ts">
	// One full-figure character beside the reels, same scale and placement in
	// every game. Clips are video with transparency; with no clips the poster
	// stands in so the layout can be judged before the character is animated.
	import { untrack } from 'svelte';
	import { assetUrl, fileUrl } from '../game/assets';
	import { game } from '../game/gameConfig';
	import { getContext } from '../game/context';
	import { stateShell, stateShellDerived, characterThrow, clipClock, moveClock, sprayClock, isSpoken, type MoveClip } from './stateShell.svelte';
	import CharacterLlm2d from './CharacterLlm2d.svelte';
	import CharacterRig from './CharacterRig.svelte';
	import { later, noAlphaVideo } from './preload';
	import { audio } from './audio';
	import { diceStage } from '../game/diceStage.svelte';

	const context = getContext();
	// on a phone held upright (game.character.portrait) he stands smaller, bottom-left, between the board and the bar
	// room: the free width beside the board on his side (px), so a seat can shrink to it instead of covering symbols
	const { portrait = false, room = Infinity }: { portrait?: boolean; room?: number } = $props();

	// A game can give its character on LLM2D's player; the video clips below stay as the fallback.
	// game.character.llm2dDesktopOnly: on a phone held upright he plays his plain video clips (proven on phones, as Goat's)
	// instead of the frame player, except where video loses its see-through edge (WebKit), which keeps the player
	const webkitOnly = typeof navigator !== 'undefined' && (/iPhone|iPad|iPod/.test(navigator.userAgent) || (/Safari\//.test(navigator.userAgent) && !/Chrome|Chromium|CriOS|FxiOS|Edg|Android/.test(navigator.userAgent)));
	let llm2d = $state(Boolean(game.character.llm2d) && !(portrait && game.character.llm2dDesktopOnly && !webkitOnly));
	// until the player has its first frame, the poster (the rest clip's first frame) stands in
	let llm2dReady = $state(false);

	// he is posed live on a rig (game.character.rig): no clip is ever loaded
	const rigged = Boolean(game.character.rig);
	let rigReady = $state(false);

	const poster = assetUrl('character.poster');
	// his named moves (game.moves with a clip of their own): fetched whole ahead of time, so a move starts on the spot
	const moveIds = Object.entries(game.moves ?? {}).filter(([, look]) => look.windMs).map(([id]) => id as MoveClip);
	const moveFiles = (kind: 'webm' | 'webp') => Object.fromEntries(moveIds.map((id) => [id, fileUrl(`character/${id}.${kind}`)])) as Partial<Record<MoveClip, string>>;
	const moveClips = moveFiles('webm');
	const handOver = Boolean(game.character.handOver);
	// a clip's own zoom and shift. A video goes by the clip it holds: his rest video, mounted while a move played, kept that
	// move's zoom for good and stood 30% bigger than in every reaction (Cauldron Queen, Dec 2026)
	const zoomClip = (node: HTMLElement, holds?: string) => {
		const clip = holds ?? stateShell.characterClip;
		const zoom = game.character.clipZoom?.[clip];
		const shift = game.character.clipShift?.[clip];
		if (shift) node.style.translate = `${shift * 100}% 0`;
		if (zoom) node.style.cssText += `;scale:${zoom};transform-origin:50% 100%`;
	};
	// Each move's video waits in place, loaded with the game, and only starts when its move does: nothing is fetched
	// mid-spin. It must be the file's own address: Engine's site refuses a video made from a blob (its media-src), which
	// left him standing frozen through every move there (Dec 2026). A move keeps step with the turbo: its clip plays
	// faster by as much as the game's waits are shortened, and the hit is read off the clip's own clock
	// (bookEventHandlerMap.move), so the effect never drifts from him.
	// game.character.handOver: every other reaction waits loaded in the same way, so no clip is ever fetched as it is needed
	const extras = game.character.extras ?? [];
	const REACTIONS = ['win', 'bigwin', 'bonus', 'letdown', 'tease', ...extras];
	const waitingClips = [...moveIds, ...(handOver ? REACTIONS : [])];
	// They come in one after another once the title screen is up, his opening move first (DNL, Dec 2026: all of them at once,
	// before the title screen, were half of what a phone had to fetch before the first spin). One wanted sooner loads there and then.
	const opening = game.entrance?.style === 'move' ? game.entrance.move : undefined;
	// (what he does as a spin starts, game.character.spinBeats, is wanted from the first spin on: next after the opening)
	const early = (id: string) => (id === opening ? 2 : game.character.spinBeats?.includes(id) ? 1 : 0);
	const clipOrder = [...waitingClips].sort((a, b) => early(b) - early(a));
	let arrived = $state<Record<string, boolean>>({});
	let turn = $state(0);
	$effect(() => {
		if (rigged || stateShell.screen === 'loading' || turn >= clipOrder.length) return;
		const video = moveVideos[clipOrder[turn]];
		const step = () => (turn += 1);
		if (!video || video.readyState >= 3 || video.error) return void untrack(step);
		video.preload = 'auto';
		if (video.readyState === 0) video.load();
		video.addEventListener('canplaythrough', step, { once: true });
		video.addEventListener('error', step, { once: true });
		const patience = setTimeout(step, 6000);
		return () => {
			clearTimeout(patience);
			video.removeEventListener('canplaythrough', step);
			video.removeEventListener('error', step);
		};
	});
	/** the waiting clip for a reaction (a small win is his win, a look-up his lean-in) */
	// (only the tease itself goes round. A look-up played on the tease's film never ended: he stayed in it for good and answered to
	// nothing any more. Measured on Engine, God of Dice front v6, 1 Jan 2027; tools/check-stuck.mjs)
	const clipFor = (clip: string) => (!handOver || (extras as string[]).includes(clip) ? clip : clip === 'smallwin' ? 'win' : clip === 'anticipate' ? 'tease' : clip);
	let moveVideos = $state<Partial<Record<string, HTMLVideoElement>>>({});
	let idleVideo = $state<HTMLVideoElement>();
	if (!rigged) moveClock.ready = (id) => (moveVideos[id] ? moveVideos[id]!.readyState >= 3 || Boolean(moveVideos[id]!.error) : undefined);
	let lastId = '';
	$effect(() => {
		if (rigged) return;
		const id = clipFor(stateShell.characterClip);
		const goesOn = id === lastId; // (a look-up that turns into the tease: one film, played on)
		lastId = id;
		const video = waitingClips.includes(id) ? moveVideos[id] : undefined;
		if (video?.error && handOver) {
			// a clip that will not play must not hold up the ones after it
			const timer = setTimeout(backToIdle, 1200);
			return () => clearTimeout(timer);
		}
		if (!video || video.error) return;
		const isMove = moveIds.includes(id as MoveClip);
		video.playbackRate = !isMove || isSpoken(id as typeof stateShell.characterClip) ? 1 : handOver ? (untrack(() => stateShell.turbo) ? 1 / 0.85 : 1) : Math.min(3, 1 / Math.max(0.35, untrack(() => stateShellDerived.pace())));
		// (a waiting clip has already been wound back to its first frame, so it starts without a seek)
		if (video.currentTime > 0.02 && !goesOn) video.currentTime = 0;
		video.play().catch(() => undefined);
		const hurrying = handOver && untrack(() => hurry(video, isMove ? (game.moves?.[id]?.windMs ?? 0) : 0));
		if (!isMove)
			return () => {
				if (hurrying) hurrying();
				windBack(id, video);
			};
		const now = () => (video.isConnected && !video.error ? video.currentTime * 1000 : undefined);
		moveClock.now = now;
		moveClock.id = id;
		return () => {
			if (moveClock.now === now) moveClock.now = undefined;
			if (hurrying) hurrying();
			windBack(id, video);
		};
	});
	// game.character.teaseHold: as long as the tease lasts he stays in the middle of its film (two frames of it that match, s), and only gets up out of it at the end
	$effect(() => {
		const [from, to] = game.character?.teaseHold ?? [];
		const video = to && stateShell.characterClip === 'tease' ? moveVideos.tease : undefined;
		if (!video || video.error || from === undefined || to === undefined) return;
		let frame = 0;
		const step = () => {
			frame = requestAnimationFrame(step);
			if (video.loop && video.currentTime >= to && video.currentTime < to + 0.2) video.currentTime = from;
		};
		frame = requestAnimationFrame(step);
		return () => cancelAnimationFrame(frame);
	});
	// Full Service (game.nozzle): she keeps spraying for as long as there is water. The middle of the clip starts and ends in the same
	// place, so it goes round; with the water off she goes straight on to stepping back.
	$effect(() => {
		const track = game.nozzle;
		const video = track && clipFor(stateShell.characterClip) === 'spray' ? moveVideos.spray : undefined;
		if (!track || !video || video.error) return;
		const [from, to] = track.hold;
		let frame = 0;
		const step = () => {
			frame = requestAnimationFrame(step);
			const at = video.currentTime;
			if (stateShell.spraying && at > to - 0.05) video.currentTime = from;
			else if (!stateShell.spraying && at > from && at < to - 0.05) video.currentTime = to;
		};
		frame = requestAnimationFrame(step);
		sprayClock.now = () => video.currentTime;
		return () => {
			cancelAnimationFrame(frame);
			sprayClock.now = undefined;
		};
	});
	// stateShell.clipRush: something else is due, so the rest of this clip (a move only once its hit is past) is played
	// faster, up to 2.4 times, eased in so it reads as him hurrying and not as a skip
	const hurry = (video: HTMLVideoElement, from: number) => {
		const base = video.playbackRate;
		let rate = base;
		let frame = 0;
		const step = () => {
			frame = requestAnimationFrame(step);
			const left = (video.duration - video.currentTime) * 1000;
			if (!stateShell.clipRush || !(left > 0) || video.currentTime * 1000 < from) return;
			const need = Math.max(base, Math.min(2.4, left / Math.max(80, stateShell.clipRush - performance.now())));
			rate += (need - rate) * 0.14;
			const wanted = Math.round(rate * 8) / 8;
			if (Math.abs(wanted - video.playbackRate) > 0.1) video.playbackRate = wanted;
		};
		frame = requestAnimationFrame(step);
		return () => cancelAnimationFrame(frame);
	};
	// a swap between two poses that do not match happens inside a squash and bounce, as a cartoon does it
	let figure = $state<HTMLElement>();
	$effect(() => {
		if (rigged || !stateShell.clipSquash || !figure) return;
		untrack(() => figure)?.animate([{ transform: 'scale(1.07, 0.9)' }, { transform: 'scale(0.965, 1.045)', offset: 0.45 }, { transform: 'scale(1.012, 0.988)', offset: 0.75 }, { transform: 'scale(1, 1)' }], { duration: 300, easing: 'ease-out', composite: 'add' });
	});
	// (He used to hop in code on every spin and every win with game.polish.bigWins. Dylan, 1 Jan 2027: "Why is he moving with every spin". He rests, and his
	// filmed clips answer what matters, as on Goat; tools/check-calm.mjs watches it.)
	// where the clip on screen is, for the hand-over (stateShell gapAt); a picture's own clock is the time it has shown
	let shownAt = performance.now();
	$effect(() => {
		void stateShell.characterClip;
		shownAt = performance.now();
	});
	if (!rigged) {
		clipClock.canHold = !(noAlphaVideo && Boolean(fileUrl('character/idle.webp')));
		clipClock.now = () => {
			if (!clipClock.canHold) return performance.now() - shownAt;
			const video = moving ? moveVideos[clipFor(stateShell.characterClip)] : idleVideo;
			return video && !video.error ? video.currentTime * 1000 : undefined;
		};
	}
	clipClock.restRate = (rate) => { if (idleVideo) idleVideo.playbackRate = rate; };
	const leanRest = game.character.clipRest?.tease ?? [];
	clipClock.straighten = (done) => {
		const video = moveVideos.tease;
		const last = leanRest.findLastIndex((gap) => gap > Math.min(30, 0.8 * Math.max(...leanRest)));
		if (!video || video.error || last < 0) return false;
		const step = 1000 / 12;
		const upright = leanRest.findIndex((gap, i) => i > last && gap <= 10) * step;
		const now = video.currentTime * 1000;
		// (not leaning yet, or already back up)
		if ((leanRest[Math.floor(now / step)] ?? 0) <= 12) { setTimeout(done); return true; }
		video.loop = false;
		if (now < last * step) video.currentTime = (last * step) / 1000;
		const until = performance.now() + 900;
		const watch = () => {
			if (video.currentTime * 1000 < upright && !video.ended && performance.now() < until) return void requestAnimationFrame(watch);
			video.loop = true;
			done();
		};
		requestAnimationFrame(watch);
		return true;
	};
	// once a clip has faded out it stops and goes back to its first frame, ready for the next time
	const windBack = (id: string, video: HTMLVideoElement) =>
		void setTimeout(() => {
			if (clipFor(stateShell.characterClip) === id) return;
			video.pause();
			video.currentTime = 0;
		}, 760);
	// game.character.quiet: his rest film has big acts in it (polishing the egg, a yawn). While spins are going he only breathes: the film goes back to its
	// start where an act would begin (the same pose, to the pixel), and an act already begun is finished a little quicker. They come back once the player has
	// paused (Dylan, 1 Jan 2027: "Why is he moving with every spin"; Ribbit Ronin's quietMs, for plain clips).
	$effect(() => {
		const acts = game.character.quiet;
		if (!acts || !idleVideo) return;
		const video = idleVideo;
		let frame = 0;
		let busy = performance.now();
		let hurried = false;
		const step = (now: number) => {
			frame = requestAnimationFrame(step);
			if (untrack(() => !context.stateXstateDerived.isIdle() || stateShell.overlay)) busy = now;
			const quiet = now - busy < 4000;
			if (video.paused || video.seeking) return;
			const at = video.currentTime;
			if (quiet && acts.some(([from]) => at >= from && at < from + 0.12)) return void (video.currentTime = 0);
			const acting = quiet && acts.some(([from, to]) => at >= from + 0.12 && at < to);
			if (acting !== hurried && (video.playbackRate === 1 || hurried)) video.playbackRate = acting ? 1.35 : 1;
			hurried = acting;
		};
		frame = requestAnimationFrame(step);
		return () => cancelAnimationFrame(frame);
	});
	// hidden under another clip his rest clip stands still, and it starts from its first frame as he comes back to rest
	$effect(() => {
		if (!handOver || !idleVideo) return;
		const video = idleVideo;
		if (!moving) {
			video.play().catch(() => undefined);
			return;
		}
		const timer = setTimeout(() => {
			video.pause();
			video.currentTime = 0;
		}, 420);
		return () => clearTimeout(timer);
	});
	const baseClips = {
		idle: assetUrl('character.idle'),
		win: assetUrl('character.win'),
		bonus: assetUrl('character.bonus') ?? assetUrl('character.win'),
		bigwin: assetUrl('character.bigwin') ?? assetUrl('character.win'),
		// disappointed: after a run of dead spins, a tease that missed, or a bonus that paid little
		letdown: assetUrl('character.letdown'),
		// game.polish: a short reaction to every small win, and a look of surprise as the bonus symbols build up
		smallwin: fileUrl('character/smallwin.webm') ?? assetUrl('character.win'),
		anticipate: fileUrl('character/anticipate.webm') ?? assetUrl('character.tease'),
		// leaning in while a reel spins on for the last bonus symbol (looped until it lands)
		tease: assetUrl('character.tease'),
		// his throw plays from its own video below (it is kept loaded, never swapped in)
		throw: undefined as string | undefined,
		...Object.fromEntries(extras.map((id) => [id, fileUrl(`character/${id}.webm`)])),
	};
	const clips: Partial<Record<typeof stateShell.characterClip, string>> = { ...baseClips, ...moveClips };

	// A bonus outfit (game.character.bonusOutfit): its own clips, shown from the scene change into free spins
	// until the scene changes back. The main character stays loaded underneath, so coming back is instant.
	const outfitFolder = game.character.bonusOutfit;
	const outfit = outfitFolder
		? {
				idle: fileUrl(`${outfitFolder}/idle.webm`),
				win: fileUrl(`${outfitFolder}/win.webm`),
				smallwin: fileUrl(`${outfitFolder}/smallwin.webm`) ?? fileUrl(`${outfitFolder}/win.webm`),
				anticipate: fileUrl(`${outfitFolder}/anticipate.webm`) ?? fileUrl(`${outfitFolder}/tease.webm`),
				bonus: fileUrl(`${outfitFolder}/tease.webm`),
				bigwin: fileUrl(`${outfitFolder}/bigwin.webm`),
				letdown: fileUrl(`${outfitFolder}/letdown.webm`),
				tease: fileUrl(`${outfitFolder}/tease.webm`),
			}
		: null;
	const outfitPoster = outfitFolder ? fileUrl(`${outfitFolder}/poster.png`) : undefined;
	const inOutfit = $derived(Boolean(outfit?.idle) && stateShell.scene === 'bonus');
	const outfitSrc = $derived(outfit ? (outfit[stateShell.characterClip as keyof typeof outfit] ?? outfit.idle) : undefined);
	const outfitLooping = $derived(['idle', 'tease'].includes(stateShell.characterClip) || outfitSrc === outfit?.idle);

	// A seat (game.character.seat): he sits in something, so he stands higher on the screen.
	// The back of it is drawn behind him and its front panel over his lower body.
	const seat = game.character.seat;
	// On squarer screens the gap beside the board is narrower than the seat: the seat and he shrink together (about the
	// seat's bottom) to fit it, so he never stands over the symbols (Dec 2026: he covered the last column at 1024x676)
	let vh = $state(typeof window === 'undefined' ? 8 : window.innerHeight / 100);
	$effect(() => {
		const onResize = () => (vh = window.innerHeight / 100);
		window.addEventListener('resize', onResize);
		return () => window.removeEventListener('resize', onResize);
	});
	const fit = $derived(seat ? Math.max(0.5, Math.min(1, (room * 0.95) / (seat.width * vh))) : 1);
	const seatVars = $derived.by(() => {
		if (!seat) return '';
		const h = seat.width / seat.aspect;
		// his feet keep the same place in the shrunken seat: their depth below the seat's top shrinks with it
		const feetBelowTop = 115 - seat.lift - (100 - seat.bottom - h);
		const lift = 115 - (100 - seat.bottom - h * fit + feetBelowTop * fit);
		return `--seat-w:${seat.width * fit}vh;--seat-h:${h * fit}vh;--seat-bottom:${seat.bottom}vh;--lift:${lift}vh;--sit-scale:${(seat.scale ?? 1) * fit};--shift:${(seat.shift ?? 0) * fit}vh`;
	});

	// Safari and every iPhone browser (all WebKit) play the clips but drop their see-through background, so
	// they would show him in a solid box. There he plays the same moves as animated WebP pictures instead
	// (character/<clip>.webp, made from the clips' own frames), which WebKit draws with transparency.
	const pictures: Partial<Record<typeof stateShell.characterClip, string>> = {
		...moveFiles('webp'),
		...Object.fromEntries(extras.map((id) => [id, fileUrl(`character/${id}.webp`)])),
		idle: fileUrl('character/idle.webp'),
		win: fileUrl('character/win.webp'),
		bonus: fileUrl('character/bonus.webp') ?? fileUrl('character/win.webp'),
		bigwin: fileUrl('character/bigwin.webp') ?? fileUrl('character/win.webp'),
		letdown: fileUrl('character/letdown.webp'),
		smallwin: fileUrl('character/smallwin.webp') ?? fileUrl('character/win.webp'),
		anticipate: fileUrl('character/anticipate.webp') ?? fileUrl('character/tease.webp'),
		tease: fileUrl('character/tease.webp'),
		throw: game.character.throw?.clip ? fileUrl(`character/${game.character.throw.clip}.webp`) : undefined,
	};
	const usePictures = noAlphaVideo && Boolean(pictures.idle);
	// the pictures of his moves only have to be in the browser's cache
	$effect(() => {
		if (llm2d || rigged || !usePictures) return;
		later([...clipOrder, 'win', 'bigwin', 'bonus', 'letdown', 'tease'].map((id) => pictures[id as MoveClip]));
	});
	// a small win or anticipation without its own picture plays the win or tease picture, at that clip's length
	const usedPicture = (clip: string) =>
		(clip === 'smallwin' && !fileUrl('character/smallwin.webp')) ? 'win' : (clip === 'anticipate' && !fileUrl('character/anticipate.webp')) ? 'tease' : clip;
	// each showing restarts the picture's animation from its first frame
	let showing = 0;
	// a clip with no picture (a game without a tease clip) keeps the idle playing on, rather than restarting it
	// from its first frame (which showed as a jump on every slow spin)
	let lastPicture: string | undefined;
	const picture = $derived.by(() => {
		const own = pictures[stateShell.characterClip];
		if (!own && lastPicture?.startsWith(`${pictures.idle}#idle`)) return lastPicture;
		const clip = own ? stateShell.characterClip : 'idle';
		const url = own ?? pictures.idle;
		showing += 1;
		lastPicture = url ? `${url}#${clip}-${showing}` : undefined;
		return lastPicture;
	});
	// a reaction picture loops by itself: it is sent back to idle after one play. Its length is the game's clip
	// length (game.character.clipMs; Goat's clips are 62 frames at 12 a second, 5.15 s): cutting a longer clip
	// short made him jump back to idle mid-move.
	$effect(() => {
		if (rigged || !usePictures) return;
		const clip = stateShell.characterClip;
		if (clip === 'idle' || clip === 'tease' || !pictures[clip]) return;
		const timeout = setTimeout(() => {
			if (stateShell.characterClip === clip) backToIdle();
		}, game.character.clipLengths?.[usedPicture(clip)] ?? game.character.clipMs ?? 5150);
		return () => clearTimeout(timeout);
	});

	// On a phone held upright he stands in the open space between the reel frame and the control bar,
	// measured on the screen itself (it differs a lot between phones and browser windows): he fills it,
	// feet just behind the top of the bar; where it is small he keeps his size and stands behind the bar.
	let portH = $state(0);
	let portTop = $state(0);
	$effect(() => {
		if (!portrait) return;
		const fit = () => {
			const root = document.querySelector('.dnl');
			const bar = document.querySelector('.hud .bar');
			if (!root || !bar) return;
			const css = getComputedStyle(root);
			const boardBottom = parseFloat(css.getPropertyValue('--board-top')) + parseFloat(css.getPropertyValue('--board-height'));
			const frameBottom = boardBottom + parseFloat(css.getPropertyValue('--board-height')) * 0.12;
			// the bar's resting place (offsets ignore the entrance's slide-in), not where it is mid-animation
			let barTop = 0;
			for (let el = bar as HTMLElement | null; el; el = el.offsetParent as HTMLElement | null) barTop += el.offsetTop;
			// at least 160 px tall: where the gap is smaller he starts just under the frame and his legs go
			// behind the control bar (it is drawn over him), so he is always on screen and never on the reels
			// game.character.portraitScale: a bigger mascot on a phone; the extra height goes down behind the bar, never up
			// onto the reels (Engine reviewer, Dec 2026: the mascot read too small on a phone)
			const grow = game.character.portraitScale ?? 1;
			portH = Math.min(Math.max((barTop - frameBottom) * 1.15 * grow, 160 * grow), window.innerHeight * (grow > 1 ? 0.4 : 0.31));
			// on short phones a bigger mascot shrinks to the room there is rather than hiding behind the buttons
			if (grow > 1) portH = Math.max(Math.min(portH, (barTop - frameBottom) * (game.character.portraitRise ? 2.15 : 2.5)), 160);
			// a bigger mascot may rise into the board's bottom edge by his headroom, so more of him clears the bar (Dylan Dec 2026)
			// (a game that asks for less rise gets more of it where the room is short: seven tenths of her stay above the buttons)
			const rise = game.character.portraitRise ? Math.min(0.3, Math.max(game.character.portraitRise, 0.73 - (barTop - frameBottom) / portH)) : 0.3;
			portTop = grow > 1 ? Math.max(barTop - portH * 0.92, frameBottom - portH * rise) : Math.max(barTop - portH * 0.97, frameBottom - 4);
		};
		const frame = requestAnimationFrame(fit);
		const later = setTimeout(fit, 400);
		window.addEventListener('resize', fit);
		return () => {
			cancelAnimationFrame(frame);
			clearTimeout(later);
			window.removeEventListener('resize', fit);
		};
	});

	// while a move plays from its own waiting video, his rest clip runs on under it
	const moving = $derived(!usePictures && waitingClips.includes(clipFor(stateShell.characterClip)) && Boolean(moveVideos[clipFor(stateShell.characterClip)]) && Boolean(arrived[clipFor(stateShell.characterClip)]));
	const rest = (node: HTMLVideoElement) => {
		if (!handOver) return;
		idleVideo = node;
		return { destroy: () => idleVideo === node && (idleVideo = undefined) };
	};
	// (handOver: a clip still on its way never takes the rest clip's place: he was gone from the screen until it came, and the
	// rest clip came back with that clip's zoom. He rests until it is there)
	const src = $derived((moving || (handOver && waitingClips.includes(clipFor(stateShell.characterClip))) ? undefined : clips[stateShell.characterClip]) ?? clips.idle);
	const looping = $derived(['idle', 'tease'].includes(stateShell.characterClip) || src === clips.idle);
	// one clip hands over to the next with a short cross-fade, so a reaction that cuts in on another never jumps
	// A clip change is a true cross-fade: the new clip fades in on top while the old one stays solid underneath
	// until it is covered, so he never turns see-through (both half-faded let the scene show through him).
	const CROSS_MS = game.character.cut ? 0 : (game.character.crossMs ?? 220);
	const fadeIn = (_node: Element, { duration }: { duration: number }) => ({ duration, css: (t: number) => `opacity:${t};z-index:2` });
	const holdOut = (_node: Element, { duration }: { duration: number }) => ({ duration, css: () => 'z-index:1' });
	let reacting = $state(false);

	const backToIdle = () => {
		if (handOver) return stateShellDerived.clipEnded();
		stateShell.characterClip = 'idle';
	};
	// a clip that ends while it is fading out (another has already taken over) must not send him back to idle
	const endedFor = (clipSrc: string | undefined) => () => {
		if (clipSrc === src || (inOutfit && clipSrc === outfitSrc)) backToIdle();
	};

	// His throw (game.character.throw.clip) is its own video, loaded with the game and kept in place, so a throw starts on
	// the spot: no new video to fetch and decode mid-spin (that made the throw stutter). It plays over his clip, which
	// is hidden while he throws, and the release is read off the video's own clock, not a timer.
	const throwSrc = game.character.throw?.clip ? fileUrl(`character/${game.character.throw.clip}.webm`) : undefined;
	let throwVideo: HTMLVideoElement | undefined = $state();
	let throwing = $state(false);
	$effect(() => {
		if (!throwSrc || usePictures || llm2d) return;
		characterThrow.run = (releaseMs) =>
			new Promise<void>((resolve) => {
				const video = throwVideo;
				if (!video) {
					setTimeout(resolve, releaseMs);
					return;
				}
				let done = false;
				const release = () => {
					if (done) return;
					done = true;
					resolve();
				};
				video.currentTime = 0;
				throwing = true;
				video.play().catch(release);
				const watch = () => {
					if (done) return;
					if (video.currentTime * 1000 >= releaseMs) return release();
					requestAnimationFrame(watch);
				};
				requestAnimationFrame(watch);
				setTimeout(release, releaseMs + 900);
			});
		return () => (characterThrow.run = undefined);
	});

	// a tap on him (game.character.tap): if he is standing idle between spins he plays a reaction
	// (the tap goes on to the scene: his clip's empty box lies over part of the board on a phone, and kept every tap there
	// from stopping the reels. Dylan, Cauldron Queen, Dec 2026)
	const tap = () => {
		if (!context.stateXstateDerived.isIdle()) return;
		if (stateShell.characterClip === 'idle' && !stateShell.canStop && !stateShell.overlay) stateShell.characterClip = pastimes.length > 3 && Math.random() < 0.75 ? nextPastime() : 'win';
	};

	// His voice goes with the picture: it starts as the clip's first frame shows (off the clip's own clock) and stops when he is
	// cut off or hurried
	$effect(() => {
		const clip = stateShell.characterClip;
		if (!isSpoken(clip)) return;
		let stop: (() => void) | undefined;
		let frame = 0;
		let over = false;
		const watch = () => {
			const video = moveVideos[clip];
			if (!stop && (usePictures || (video && video.currentTime > 0))) stop = audio.say(clip, usePictures ? 0 : video!.currentTime) ?? (() => undefined);
			if (stop && stateShell.clipRush && !over) {
				over = true;
				stop();
			}
			if (!over) frame = requestAnimationFrame(watch);
		};
		frame = requestAnimationFrame(watch);
		return () => {
			cancelAnimationFrame(frame);
			stop?.();
		};
	});
	// he greets the player as the game opens, once
	let greeted = false;
	let wasEntering = false;
	$effect(() => {
		if (stateShell.entering) return void (wasEntering = true);
		if (!wasEntering || greeted || !(extras as string[]).includes('sayhi')) return;
		greeted = true;
		const timer = setTimeout(() => stateShell.characterClip === 'idle' && context.stateXstateDerived.isIdle() && !stateShell.overlay && stateShellDerived.react('sayhi'), 250);
		return () => clearTimeout(timer);
	});

	// left alone a while, he finds something to do (extras idle2, idle3), a different one each time
	const pastimes = extras.filter((id) => id.startsWith('idle')) as (typeof extras)[number][];
	// in a new order each round, never the same one twice running
	let queue: typeof pastimes = [];
	let lastPastime: string | undefined;
	let talkedAt = -1;
	let talkedWhen = -60000;
	const nextPastime = (): (typeof pastimes)[number] => {
		if (!queue.length) {
			queue = [...pastimes].sort(() => Math.random() - 0.5);
			if (queue.length > 1 && queue[0] === lastPastime) queue.push(queue.shift()!);
		}
		// his waiting line is spoken once after a spin at most, and never twice inside a minute and a half
		if (queue[0] === 'idle7') {
			if (queue.length === 1 || talkedAt === stateShell.spins || performance.now() - talkedWhen < 90000) {
				queue.shift();
				if (!queue.length) return nextPastime();
			} else {
				talkedAt = stateShell.spins;
				talkedWhen = performance.now();
			}
		}
		return (lastPastime = queue.shift()!) as (typeof pastimes)[number];
	};
	$effect(() => {
		if (!pastimes.length || stateShell.characterClip !== 'idle' || stateShell.screen !== 'game') return;
		const timer = setInterval(() => {
			if (stateShell.overlay || stateShell.panel || stateShell.canStop || !context.stateXstateDerived.isIdle()) return;
			stateShellDerived.react(nextPastime());
		}, game.polish?.restless ? 1300 + Math.random() * 1500 : pastimes.length > 3 ? 3200 + Math.random() * 2600 : 6500 + Math.random() * 5000);
		return () => clearInterval(timer);
	});

	// While the reels turn he does not just stand there (game.character.spinBeats: short clips of his own, each about a
	// spin long, named in extras): one starts with the spin, a different one each time. They rank with his pastimes, so a
	// win, a tease or a move hurries him out of one. Not in turbo (the spin is over before he has moved), not in the
	// bonus (his moves fill it), and not on the heels of the last one.
	// (Dylan, Wicker Husband, 29 Dec 2026: "the husband has 0 animation while spinning". He stood on his rest clip through
	// every spin and only moved for a win.)
	const beats = extras.filter((id) => game.character.spinBeats?.includes(id)).sort((a, b) => game.character.spinBeats!.indexOf(a) - game.character.spinBeats!.indexOf(b));
	let beat = -1;
	let beatOver = 0;
	let spinsSeen = stateShell.spins;
	$effect(() => {
		const spins = stateShell.spins;
		if (spins === spinsSeen) return;
		spinsSeen = spins;
		untrack(() => {
			if (!beats.length || stateShell.turbo || stateShell.characterClip !== 'idle' || stateShell.overlay || (stateShell.scene === 'bonus' && !game.character.beatsInBonus) || performance.now() < beatOver) return;
			// (one that has not loaded yet is left for a later spin: asked for early it showed him twice, the beat over his rest
			// clip. The other one goes in its place if it is there.)
			// (a character whose clips are not kept waiting, no handOver, loads a beat as he does any reaction)
			const ready = [1, 2].map((step) => (beat + step) % beats.length).find((index) => usePictures || !handOver || arrived[beats[index]]);
			if (ready === undefined) return;
			beat = ready;
			beatOver = performance.now() + (game.character.clipLengths?.[beats[beat]] ?? 1700) + 300;
			stateShellDerived.react(beats[beat]);
		});
	});

	// Without a reaction clip the poster gives a short bounce instead.
	$effect(() => {
		if (llm2d || rigged) return;
		if (stateShell.characterClip === 'idle') return;
		if (clips[stateShell.characterClip]) return;
		// there is no stand-in for the let-down: a happy bounce would be the wrong reaction; without a tease
		// clip he simply waits on idle (the tease ends itself)
		if (stateShell.characterClip === 'letdown') return backToIdle();
		if (stateShell.characterClip === 'tease') return;
		reacting = true;
		const timeout = setTimeout(() => {
			reacting = false;
			backToIdle();
		}, 700);
		return () => clearTimeout(timeout);
	});
</script>

{#if seat && !portrait}<span class="seat-shadow" data-side={game.character.side} style={seatVars}></span>{/if}
{#if seat && !portrait}<img class="seat" data-side={game.character.side} style={seatVars} src={fileUrl(seat.back)} alt="" draggable="false" />{/if}
{#if seat?.fire && !portrait && stateShell.scene === 'bonus'}
	<div class="seat-fire" data-side={game.character.side} style="{seatVars};background-image:url({fileUrl(seat.fire)})"></div>
{/if}
<!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_static_element_interactions -->
<div bind:this={figure} onclick={game.character.tap ? tap : undefined} class:tappable={Boolean(game.character.tap)} class="character" class:rigged class:cut={Boolean(game.character.cut)} class:port={portrait} class:cropped={Boolean(game.character.cropped)} class:gutter={Boolean(game.character.fitGutter)} data-side={game.character.side} class:flip={Boolean(game.character.flip)} class:reacting class:rolls={Boolean(game.diceRoll)} class:handup={diceStage.hand} class:seated={Boolean(seat) && !portrait} style="{seatVars ?? ''};--fade:{stateShell.clipFade}ms;--leave:{stateShell.clipFade < 100 ? 30 : stateShell.clipFade + 10}ms;--char-scale:{game.character.scale ?? 1};--gap-fit:{game.character.gapFit ?? 99};--gutter:{game.character.fitGutter ?? 9};--inset:{game.character.inset ?? 0};--push:{game.character.shift ?? 0};--port-in:{game.character.portraitIn ?? 0}vw;--port-h:{portH}px;--port-top:{portTop}px">
	{#if inOutfit && outfitSrc}
		{#key outfitSrc}
			<video src={outfitSrc} poster={outfitPoster} autoplay muted playsinline loop={outfitLooping} onended={endedFor(outfitSrc)} in:fadeIn={{ duration: CROSS_MS }} out:holdOut={{ duration: CROSS_MS }}></video>
		{/key}
	{/if}
	{#if llm2d}
		{#if !llm2dReady && poster && !inOutfit}<img class="still" src={poster} alt="" draggable="false" />{/if}
		<div class="layer" class:hidden={inOutfit}><CharacterLlm2d onfail={() => (llm2d = false)} onready={() => (llm2dReady = true)} /></div>
	{:else if rigged}
		{#if !rigReady && poster}<img class="still" src={poster} alt="" draggable="false" />{/if}
		<CharacterRig onready={() => (rigReady = true)} />
	{:else if inOutfit}
		<!-- the outfit above stands in -->
	{:else if usePictures && picture}
		{#key picture}
			<img use:zoomClip class="moving" src={picture} alt="" draggable="false" in:fadeIn={{ duration: handOver ? stateShell.clipFade : CROSS_MS }} out:holdOut={{ duration: handOver ? stateShell.clipFade : CROSS_MS }} />
		{/key}
	{:else if src}
		{#key src}
			<video use:zoomClip={src === clips.idle ? 'idle' : undefined} use:rest class:away={throwing || moving} class:slow={handOver} {src} {poster} autoplay muted playsinline loop={looping} onended={endedFor(src)} in:fadeIn={{ duration: CROSS_MS }} out:holdOut={{ duration: CROSS_MS }}></video>
		{/key}
	{:else if poster}
		<img src={poster} alt="" draggable="false" />
	{/if}
	{#if !usePictures && !llm2d && !rigged && !inOutfit}
		{#each waitingClips as id (id)}
			<video class="throwclip" class:handover={handOver} class:on={clipFor(stateShell.characterClip) === id} loop={id === 'tease' && stateShell.characterClip === 'tease'} style={`${game.character.clipZoom?.[id] ? `scale:${game.character.clipZoom[id]};transform-origin:50% 100%;` : ''}${game.character.clipShift?.[id] ? `translate:${game.character.clipShift[id] * 100}% 0` : ''}` || undefined} bind:this={moveVideos[id]} src={moveClips[id as MoveClip] ?? baseClips[id as 'win']} muted playsinline preload="none" onloadeddata={() => (arrived[id] = true)} onended={() => clipFor(stateShell.characterClip) === id && backToIdle()}></video>
		{/each}
	{/if}
	{#if throwSrc && !usePictures && !llm2d && !inOutfit}
		<video class="throwclip" class:on={throwing} bind:this={throwVideo} src={throwSrc} muted playsinline preload="auto" onended={() => (throwing = false)}></video>
	{/if}
</div>
{#if seat && !portrait}<img class="seat front" class:hot={stateShell.scene === 'bonus'} data-side={game.character.side} style={seatVars} src={fileUrl(seat.front)} alt="" draggable="false" />{/if}

<style>
	/* He stands on the floor in front of the reels, large enough that his feet are below
	   the bottom of the screen and behind the foreground bushes, so he never floats.
	   Sideways he is centred in the space between the reel frame and the edge of the screen. */
	.character {
		position: absolute;
		--frame: calc(var(--board-width) / 12);
		/* game.character.gapFit: never taller than this many times the room beside the board, so on a squarer screen he shrinks instead of covering symbols */
		--h: min(calc(100vh * var(--char-scale, 1)), calc((100vw - var(--board-left) - var(--board-width) - var(--frame)) * var(--gap-fit, 99)));
		--w: calc(var(--h) * 900 / 1400);
		height: var(--h);
		width: var(--w);
		/* his feet stay the same distance below the screen edge whatever his size */
		top: calc(115vh - var(--h));
		pointer-events: none;
		/* his clips' cross-fade layers (z-index 1 to 3) stay inside him: without this, the clip fading in at the
		   bonus jumped above the rose bushes in front of him and they vanished (Dylan, Vampire Husband, Dec 2026) */
		isolation: isolate;
	}

	/* on his rig he stands whole, feet on the ground at the foot of the screen */
	.character.rigged:not(.port) { top: calc(101vh - var(--h)); }

	/* God of Dice: while the giant hand is on the screen he is not beside the board: he drops out of sight, and comes back up as the
	   dice land */
	.character.rolls { transition: translate 260ms cubic-bezier(0.2, 0.9, 0.3, 1.08), opacity 120ms linear; }
	.character.rolls.handup { translate: 0 112vh; opacity: 0; transition: translate 200ms cubic-bezier(0.6, 0, 0.9, 0.5), opacity 40ms linear 170ms; }

	/* tappable (game.character.tap): his clip takes the tap, the empty box around it does not */
	.character.tappable {
		transform-origin: 50% 100%;
	}
	.character.tappable :global(canvas),
	.character.tappable video,
	.character.tappable img {
		pointer-events: auto;
		cursor: pointer;
	}

	/* the throw clip waits loaded and hidden; while he throws it shows and his clip steps aside */
	video.throwclip {
		opacity: 0;
		transition: opacity 90ms linear;
		z-index: 3;
	}
	video.throwclip.on {
		opacity: 1;
	}
	video.away {
		visibility: hidden;
		transition: visibility 0s 90ms;
	}
	/* game.character.handOver: the new clip fades in on top while the old one stays solid under it, then the old one goes,
	   so he is never see-through and never jumps */
	video.throwclip.handover {
		transition: opacity 50ms linear var(--leave, 140ms);
	}
	video.throwclip.handover.on {
		z-index: 4;
		transition: opacity var(--fade, 130ms) linear;
	}
	video.away.slow {
		transition: visibility 0s var(--leave, 140ms);
	}

	/* game.character.cut: never two of him at once */
	.character.cut video, .character.cut video.throwclip.handover, .character.cut video.throwclip.handover.on, .character.cut video.away.slow { transition: none; }
	/* (the one that leaves stands a moment longer, in the same pose, until the new one is painted: on a slow device he blinked away) */
	.character.cut video.away.slow { transition: visibility 0s 60ms; }
	.character.cut video.throwclip.handover:not(.on) { transition: opacity 0s 60ms; }

	/* turned to face the board: mirrored about his own centre (the scale property sits on top of any
	   transform his clips or a seat use) */
	.character.flip {
		scale: -1 1;
	}

	/* game.character.fitGutter: on a squarer screen she is drawn no larger than the room beside the board takes */
	.character.gutter:not(.port) { --h: min(calc(100vh * var(--char-scale, 1)), calc(var(--board-left) * var(--gutter))); }

	.character[data-side='left'] {
		left: max(calc((var(--board-left) - var(--frame)) / 2 - var(--w) / 2), calc(var(--w) * var(--inset) * -1));
	}

	/* never past the screen edge: what he holds (a hammer behind his head) stays whole */
	.character[data-side='right'] {
		left: calc(min(calc((var(--board-left) + var(--board-width) + var(--frame) + 100vw) / 2 - var(--w) / 2), calc(100vw - var(--w) * (1 - var(--inset)))) + var(--w) * var(--push, 0));
	}

	/* clips cut at the knees with big moves (game.character.cropped): he is no wider than the room beside the board, so a
	   raised arm or a swing stays on the screen, and his cut edge sits just under the bottom of it */
	.character.cropped:not(.port) {
		--h: min(calc(100vh * var(--char-scale, 1)), calc(var(--board-left) * 1400 / 900));
		top: calc(103vh - var(--h));
	}

	/* seated: centred on his seat (the screen-edge rule above is for what a standing character holds; a seat shrinks
	   to the gap beside the board instead, and he must stay in it) */
	.character.seated[data-side='right'] {
		left: calc((var(--board-left) + var(--board-width) + var(--frame) + 100vw) / 2 - var(--w) / 2);
	}
	.character.seated[data-side='left'] {
		left: calc((var(--board-left) - var(--frame)) / 2 - var(--w) / 2);
	}

	/* seated: lifted by the seat's height and scaled about his feet */
	.character.seated {
		top: calc(15vh - var(--lift));
		transform: translateX(var(--shift)) scale(var(--sit-scale));
		transform-origin: 50% 100%;
	}

	.seat {
		position: absolute;
		width: var(--seat-w);
		height: var(--seat-h);
		bottom: var(--seat-bottom);
		pointer-events: none;
		animation: none;
		object-fit: fill;
	}

	.seat[data-side='right'] {
		left: calc((var(--board-left) + var(--board-width) + var(--board-width) / 12 + 100vw) / 2 - var(--seat-w) / 2 + var(--shift));
	}

	.seat[data-side='left'] {
		left: calc((var(--board-left) - var(--board-width) / 12) / 2 - var(--seat-w) / 2);
	}

	/* the seat stands on the ground: a soft contact shadow under it */
	.seat-shadow {
		position: absolute;
		width: calc(var(--seat-w) * 1.08);
		height: calc(var(--seat-w) * 0.14);
		bottom: calc(var(--seat-bottom) - var(--seat-w) * 0.05);
		border-radius: 50%;
		background: radial-gradient(ellipse at 50% 50%, rgba(10, 4, 16, 0.62), rgba(10, 4, 16, 0.35) 45%, rgba(10, 4, 16, 0) 72%);
		pointer-events: none;
	}
	.seat-shadow[data-side='right'] {
		left: calc((var(--board-left) + var(--board-width) + var(--board-width) / 12 + 100vw) / 2 - var(--seat-w) * 0.54 + var(--shift));
	}
	.seat-shadow[data-side='left'] {
		left: calc((var(--board-left) - var(--board-width) / 12) / 2 - var(--seat-w) * 0.54);
	}

	/* in free spins the bin burns behind him: a 6-frame flame strip rising from the rim */
	.seat-fire {
		position: absolute;
		width: calc(var(--seat-w) * 0.95);
		height: calc(var(--seat-w) * 0.95 * 225 / 277);
		bottom: calc(var(--seat-bottom) + var(--seat-h) * 0.5);
		background-size: 600% 100%;
		background-repeat: no-repeat;
		animation: seat-burn 0.6s steps(6) infinite;
		pointer-events: none;
		filter: drop-shadow(0 0 2vh rgba(255, 110, 20, 0.6));
	}

	.seat-fire[data-side='right'] {
		left: calc((var(--board-left) + var(--board-width) + var(--board-width) / 12 + 100vw) / 2 - var(--seat-w) * 0.475 + var(--shift));
	}

	.seat-fire[data-side='left'] {
		left: calc((var(--board-left) - var(--board-width) / 12) / 2 - var(--seat-w) * 0.475);
	}

	@keyframes seat-burn {
		from {
			background-position: 0 0;
		}
		to {
			background-position: 120% 0;
		}
	}

	.seat.front.hot {
		filter: drop-shadow(0 0 1.5vh rgba(255, 120, 30, 0.55));
	}

	.layer {
		position: absolute;
		inset: 0;
	}

	img.still {
		position: absolute;
		inset: 0;
		animation: none;
	}

	.hidden {
		visibility: hidden;
	}

	/* A clip is as wide as the box and stands on its bottom edge. A clip taller than 900 x 1400
	   (a hammer raised overhead) reaches above the box instead of shrinking him. */
	video,
	img {
		position: absolute;
		inset: auto 0 0 0;
	}

	img,
	video {
		width: 100%;
		height: 100%;
		object-fit: contain;
		object-position: bottom;
	}

	video,
	img {
		height: auto;
	}

	img {
		animation: breathe 4.5s ease-in-out infinite;
		transform-origin: 50% 100%;
	}

	.reacting video,
	.reacting img {
		animation: react 700ms ease;
	}

	@keyframes breathe {
		0%,
		100% {
			transform: scale(1);
		}
		50% {
			transform: scale(1.012, 1.02);
		}
	}

	@keyframes react {
		0%,
		100% {
			transform: none;
		}
		35% {
			transform: translateY(-3%) scale(1.04);
		}
	}

	/* on a phone held upright: smaller, standing in the open scene under the board, right, above the bar */
	.character.port,
	.character.port[data-side='left'],
	.character.port[data-side='right'] {
		/* sized and placed by fitPortrait(): he fills the open space between the frame and the bar */
		--h: var(--port-h, 0px);
		top: var(--port-top, 100vh);
		bottom: auto;
		left: auto;
		right: calc(-3vw + var(--port-in, 0vw));
	}
	/* clips cropped at the knees: on a phone their lower edge can clear the bar, so it melts away */
	.character.port.cropped video,
	.character.port.cropped img {
		-webkit-mask-image: linear-gradient(180deg, #000 86%, transparent 99%);
		mask-image: linear-gradient(180deg, #000 86%, transparent 99%);
	}
	/* on the left he faces the board and the open side of the screen from there too */
	.character.port[data-side='left'] {
		left: calc(var(--port-h, 0px) * 900 / 1400 * var(--inset) * -1);
		right: auto;
	}
</style>
