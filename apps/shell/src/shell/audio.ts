// Twelve named sounds, one file each (manifest/slots.js, AUDIO_SLOTS).
// An empty slot is silent, so the shell runs before a game has its audio.
import { Howl, Howler } from 'howler';

import { assetUrl, fileUrl } from '../game/assets';
import { game } from '../game/gameConfig';

export type SoundId =
	| 'music.base'
	| 'music.bonus'
	| 'stinger.bigwin'
	| 'stinger.maxwin'
	| 'sfx.reelstop'
	| 'sfx.win'
	| 'sfx.bonusland'
	| 'sfx.wildland'
	| 'sfx.bonustrigger'
	| 'sfx.transition'
	| 'sfx.click'
	| 'sfx.confirm';

const LOOPS: SoundId[] = ['music.base', 'music.bonus'];
const VOLUME: Partial<Record<SoundId, number>> = { 'music.base': 0.5, 'music.bonus': 0.5 };

const howls = new Map<SoundId, Howl>();
/** the last play of each sound, so a sound can cut its own last play (game.audio.cuts) */
const lastPlay = new Map<SoundId, number>();
let music: SoundId | undefined;

// A game can add more (game.audio): named effects with variants, music in 4 intensity levels that play
// in sync and cross-fade, and an ambience bed under the music. Each file is given without its extension;
// a .webm (gapless) and an .mp3 of it are expected.
const cfg = game.audio;
const srcs = (base: string) => [`${base}.webm`, `${base}.mp3`].map((path) => fileUrl(path)).filter((url): url is string => Boolean(url));
const extras = new Map<string, Howl[]>();
const lastTake = new Map<string, number>();
const extra = (name: string) => {
	if (extras.has(name)) return extras.get(name)!;
	const entry = cfg?.fx?.[name];
	const list = (Array.isArray(entry) ? entry : entry ? [entry] : [])
		.map((base) => srcs(base))
		.filter((src) => src.length)
		.map((src) => new Howl({ src }));
	extras.set(name, list);
	return list;
};
type Mode = 'base' | 'bonus';
const levelHowls = new Map<Mode, Howl[]>();
let level = 0;
const floorFor = (mode: Mode) => cfg?.levelFloor?.[mode] ?? 0;
let ambience: Howl | undefined;
const MUSIC_VOLUME = cfg?.musicVolume ?? 0.5;
const levelsFor = (mode: Mode) => {
	if (levelHowls.has(mode)) return levelHowls.get(mode)!;
	const list = (cfg?.levels?.[mode] ?? []).map((base) => srcs(base)).filter((src) => src.length).map((src) => new Howl({ src, loop: true, volume: 0 }));
	levelHowls.set(mode, list);
	return list;
};
const startAmbience = () => {
	if (ambience || !cfg?.ambience) return;
	const src = srcs(cfg.ambience);
	if (!src.length) return;
	ambience = new Howl({ src, loop: true, volume: 0 });
	ambience.play();
	ambience.fade(0, cfg.ambienceVolume ?? 0.6, 1500);
};

const get = (id: SoundId) => {
	if (howls.has(id)) return howls.get(id);
	const src = assetUrl(id);
	if (!src) return undefined;
	// a game can turn one of the shell's own sounds down or up (game.audio.volumes, keyed by slot id, e.g. 'sfx.reelstop')
	const howl = new Howl({ src: [src], loop: LOOPS.includes(id), volume: cfg?.volumes?.[id] ?? VOLUME[id] ?? 1 });
	howls.set(id, howl);
	return howl;
};

// game.audio.duck: dips the playing music (and the ambience) to a share of its level for a while, then brings it back.
// A later dip replaces an earlier one, so overlapping effects never leave the music stuck low.
let duckToken = 0;
const duckFor = (share: number, ms: number) => {
	const token = ++duckToken;
	const mode: Mode = music === 'music.bonus' ? 'bonus' : 'base';
	const layer = levelsFor(mode)[level];
	const single = music ? howls.get(music) : undefined;
	const targets: [Howl, number][] = [];
	if (layer?.playing()) targets.push([layer, MUSIC_VOLUME]);
	else if (single?.playing()) targets.push([single, VOLUME[music!] ?? 1]);
	if (ambience?.playing()) targets.push([ambience, cfg?.ambienceVolume ?? 0.6]);
	for (const [howl, full] of targets) howl.fade(howl.volume() as number, full * share, 180);
	setTimeout(() => {
		if (token !== duckToken) return;
		// the song changed meanwhile (into or out of a bonus): the old one is fading out, so it is not lifted again
		if (mode !== (music === 'music.bonus' ? 'bonus' : 'base')) return;
		for (const [howl, full] of targets) if (howl.playing()) howl.fade(howl.volume() as number, full, 700);
	}, Math.max(300, ms - 500));
};

// game.audio.limiter: holds the whole mix under full level when a voice, a roll and several hits meet, so it never crackles
let limited = false;
const limit = () => {
	if (limited || !cfg?.limiter || !Howler.ctx || !Howler.masterGain) return;
	limited = true;
	const hold = Howler.ctx.createDynamicsCompressor();
	hold.threshold.value = -6;
	hold.knee.value = 3;
	hold.ratio.value = 20;
	hold.attack.value = 0.001;
	hold.release.value = 0.12;
	// the browser's compressor lifts the level by itself (by about 0.6 of what it can take off): this takes the lift back out
	const trim = Howler.ctx.createGain();
	trim.gain.value = 0.72;
	Howler.masterGain.disconnect();
	Howler.masterGain.connect(hold);
	hold.connect(trim);
	trim.connect(Howler.ctx.destination);
	(window as unknown as { __mix?: AudioNode }).__mix = trim;
};

// game.audio.lane: win and bonus sounds that take turns. When one of them starts, whatever still rings of the others fades out
// first, whichever kind it is (a slot sound or one of the game's own effects), so there is never more than one over the music.
// (Captain Squawk, 28 Dec 2026: "too many overlaps for wins and bonus": long stingers rang on into the next wins)
const lane = new Set<string>(cfg?.lane ?? []);
let ringing: { howl: Howl; playing: number; name: string }[] = [];
const clearLane = (ms = 160) => {
	for (const { howl, playing } of ringing) {
		// (one still loading has not sounded yet: it is called off, so it never comes in late over the next)
		if (!howl.playing(playing)) {
			howl.stop(playing);
			continue;
		}
		howl.fade(howl.volume(playing) as number, 0, ms, playing);
		setTimeout(() => howl.stop(playing), ms + 20);
	}
	ringing = [];
};
const takeLane = (name: string, howl: Howl, playing: number) => {
	if (!lane.has(name)) return;
	clearLane();
	ringing = [{ howl, playing, name }];
	under(howl, playing);
};
// While he speaks, a fanfare or a drum roll keeps low under his words and comes back up when he is done (Hot Mess, 28 Dec 2026).
const UNDER = 0.25;
let speakingTill = 0;
let low: { howl: Howl; playing: number; level: number }[] = [];
const under = (howl: Howl, playing: number) => {
	if (performance.now() >= speakingTill) return;
	// (its own volume is set right after it starts)
	setTimeout(() => {
		if (!howl.playing(playing) || low.some((each) => each.howl === howl && each.playing === playing)) return;
		const level = howl.volume(playing) as number;
		low.push({ howl, playing, level });
		howl.fade(level, level * UNDER, 120, playing);
	}, 110);
};
let rolls: { howl: Howl; playing: number }[] = [];
const speak = (ms: number) => {
	if (!lane.size) return;
	speakingTill = performance.now() + ms;
	const till = speakingTill;
	rolls = rolls.filter(({ howl, playing }) => howl.playing(playing));
	for (const { howl, playing } of [...ringing, ...rolls]) under(howl, playing);
	setTimeout(() => {
		if (till !== speakingTill) return;
		hushed();
	}, ms);
};
const hushed = () => {
	speakingTill = 0;
	for (const { howl, playing, level } of low) if (howl.playing(playing)) howl.fade(howl.volume(playing) as number, level, 300, playing);
	low = [];
};

export const audio = {
	/** Fades out the win or bonus sound that is ringing (a banner closed, a card was tapped away) and brings the music back up. */
	hush: (ms = 350) => {
		if (!lane.size) return;
		clearLane(ms);
		duckFor(1, 0);
	},
	/** `rate` above 1 plays the sound higher and a little shorter (1.12 is about two notes up). */
	play: (id: SoundId, rate = 1) => {
		if (cfg?.silence?.includes(id)) return;
		// a sound that takes over from others (game.audio.cuts): what still rings of them fades out quickly first, so a
		// bonus landing, the trigger and the scene change follow one another instead of piling up
		for (const other of cfg?.cuts?.[id] ?? []) {
			// cutting itself (several bonus symbols landing): only the last play fades, the new one starts clean
			if (other === id) {
				const self = howls.get(id);
				const previous = lastPlay.get(id);
				if (self && previous !== undefined && self.playing(previous)) {
					self.fade(self.volume(previous) as number, 0, 120, previous);
					setTimeout(() => self.stop(previous), 140);
				}
				continue;
			}
			const ringing = howls.get(other as SoundId);
			if (!ringing?.playing()) continue;
			const level = ringing.volume();
			ringing.fade(level, 0, 160);
			setTimeout(() => {
				ringing.stop();
				ringing.volume(level);
			}, 180);
		}
		const howl = get(id);
		if (!howl) return;
		const playing = howl.play();
		lastPlay.set(id, playing);
		takeLane(id, howl, playing);
		howl.rate(rate, playing);
		// game.audio.duck works for the shell's own sounds too (a win stinger over the song)
		const dip = cfg?.duck?.[id];
		if (dip !== undefined) duckFor(dip, (howl.duration() || 3) * 1000 / rate);
	},
	/** A short tap of a sound: its first fifth of a second, faded out. Used for the rising count-up notes. */
	tap: (id: SoundId, rate = 1, volume = 0.5) => {
		const howl = get(id);
		if (!howl) return;
		const playing = howl.play();
		howl.rate(rate, playing);
		howl.volume(volume, playing);
		setTimeout(() => howl.fade(volume, 0, 130, playing), 70);
		setTimeout(() => howl.stop(playing), 220);
	},
	/** One of a game's own effects (game.audio.fx); with variants, a random one plays. */
	fx: (name: string, rate = 1, volume = 1) => {
		const list = extra(name);
		if (!list.length) return false;
		// (of several takes, never the same one twice running)
		const pick = list.length < 2 ? 0 : (((lastTake.get(name) ?? Math.floor(Math.random() * list.length)) + 1 + Math.floor(Math.random() * (list.length - 1))) % list.length);
		lastTake.set(name, pick);
		const howl = list[pick];
		const playing = howl.play();
		takeLane(name, howl, playing);
		// game.audio.duck: the music and the street dip under this effect while it plays, so the two never fight
		const dip = cfg?.duck?.[name];
		if (dip !== undefined) duckFor(dip, (howl.duration() || 3) * 1000 / rate);
		howl.rate(rate, playing);
		howl.volume(volume * (cfg?.volumes?.[name] ?? 1), playing);
		return true;
	},
	/** A line he speaks (game.audio.fx under his clip's name). `at` starts it part-way, to stay with his mouth. Returns a stop that
	 *  fades it out, for when he is cut off. */
	say: (name: string, at = 0) => {
		const howl = extra(name)[0];
		if (!howl) return undefined;
		const playing = howl.play();
		if (at > 0.05) howl.seek(at, playing);
		const level = cfg?.volumes?.[name] ?? 1;
		howl.volume(level, playing);
		duckFor(cfg?.duck?.[name] ?? 0.4, (howl.duration() || 4) * 1000);
		speak(Math.max(400, ((howl.duration() || 4) - at) * 1000));
		return () => {
			if (!howl.playing(playing)) return;
			hushed();
			howl.fade(level, 0, 140, playing);
			setTimeout(() => howl.stop(playing), 160);
		};
	},
	/** One of a game's effects picked by number (1 = the first file): a rising set, such as each bonus symbol landing. */
	fxAt: (name: string, index: number, volume = 1) => {
		const list = extra(name);
		if (!list.length) return false;
		const howl = list[Math.max(0, Math.min(list.length - 1, index - 1))];
		const playing = howl.play();
		takeLane(name, howl, playing);
		const dip = cfg?.duck?.[name];
		if (dip !== undefined) duckFor(dip, (howl.duration() || 2) * 1000);
		howl.volume(volume * (cfg?.volumes?.[name] ?? 1), playing);
		return true;
	},
	/** One of a game's effects played as a loop until the returned stop is called (it fades out). */
	fxLoop: (name: string, volume = 1) => {
		const list = extra(name);
		if (!list.length) return undefined;
		const howl = list[0];
		const level = volume * (cfg?.volumes?.[name] ?? 1);
		const playing = howl.play();
		howl.loop(true, playing);
		howl.volume(level, playing);
		return () => {
			howl.fade(level, 0, 120, playing);
			setTimeout(() => howl.stop(playing), 140);
		};
	},
	/** One of a game's effects timed by its end: it starts `ms` before it is over (a drum roll that peaks as the last column
	 *  lands). Returns what cuts it off with a short fade. */
	fxEnding: (name: string, ms: number) => {
		const howl = extra(name)[0];
		if (!howl) return undefined;
		const level = cfg?.volumes?.[name] ?? 1;
		const playing = howl.play();
		const from = Math.max(0, (howl.duration() || 0) - ms / 1000);
		if (from > 0.05) howl.seek(from, playing);
		howl.volume(0, playing);
		howl.fade(0, level, 90, playing);
		rolls.push({ howl, playing });
		under(howl, playing);
		return () => {
			if (!howl.playing(playing)) return;
			howl.fade(howl.volume(playing) as number, 0, 140, playing);
			setTimeout(() => howl.stop(playing), 160);
		};
	},
	/** Loads a game's effects ahead of their first use, so nothing is fetched or decoded mid-spin. */
	warm: () => {
		for (const name of Object.keys(cfg?.fx ?? {})) extra(name);
		for (const name of lane) if (!cfg?.fx?.[name]) get(name as SoundId);
	},
	/** Sets the music intensity level, 0 (calm) to 3 (full), cross-fading within the playing piece. */
	level: (next: number) => {
		const mode: Mode = music === 'music.bonus' ? 'bonus' : 'base';
		const list = levelsFor(mode);
		if (!list.length) return;
		next = Math.max(floorFor(mode), Math.min(list.length - 1, Math.round(next)));
		if (next === level) return;
		list[level]?.fade(list[level].volume(), 0, 700);
		list[next]?.fade(list[next].volume(), MUSIC_VOLUME, 700);
		level = next;
	},
	stop: (id: SoundId) => {
		howls.get(id)?.stop();
	},
	/** Cross-fades to a music loop. */
	music: (id: 'music.base' | 'music.bonus') => {
		if (music === id) return;
		limit();
		startAmbience();
		audio.warm();
		const mode: Mode = id === 'music.bonus' ? 'bonus' : 'base';
		const levels = levelsFor(mode);
		if (levels.length) {
			// stop whatever plays now, then start every level of the new piece together, only level 0 heard
			const prevMode: Mode = mode === 'bonus' ? 'base' : 'bonus';
			// The other piece fades out, then stops, unless it has been asked for again meanwhile. (A stop
			// queued on a fade's end could fire later, on that piece's next fade-in, and silence it: the
			// bonus music never played because of that.)
			for (const howl of levelsFor(prevMode)) {
				howl.off('fade');
				if (howl.playing()) howl.fade(howl.volume(), 0, 600);
			}
			setTimeout(() => {
				const now: Mode = music === 'music.bonus' ? 'bonus' : 'base';
				if (now !== prevMode) for (const howl of levelsFor(prevMode)) howl.stop();
			}, 650);
			const previous = music && howls.get(music);
			if (previous) previous.fade(previous.volume(), 0, 600);
			music = id;
			level = Math.min(levels.length - 1, floorFor(mode));
			levels.forEach((howl, i) => {
				howl.off('fade');
				howl.stop();
				howl.volume(0);
				howl.play();
				if (i === level) howl.fade(0, MUSIC_VOLUME, 600);
			});
			return;
		}
		const previous = music && howls.get(music);
		if (previous) {
			previous.fade(previous.volume(), 0, 600);
			previous.once('fade', () => previous.stop());
		}
		music = id;
		const next = get(id);
		if (next) {
			next.volume(0);
			next.play();
			next.fade(0, VOLUME[id] ?? 1, 600);
		}
	},
	setMuted: (muted: boolean) => Howler.mute(muted),
	/** Master volume, 0 to 1. */
	setVolume: (volume: number) => Howler.volume(volume),
};
