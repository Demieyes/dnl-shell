// Twelve named sounds, one file each (manifest/slots.js, AUDIO_SLOTS).
// An empty slot is silent, so the shell runs before a game has its audio.
import { Howl, Howler } from 'howler';

import { assetUrl } from '../game/assets';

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
let music: SoundId | undefined;

const get = (id: SoundId) => {
	if (howls.has(id)) return howls.get(id);
	const src = assetUrl(id);
	if (!src) return undefined;
	const howl = new Howl({ src: [src], loop: LOOPS.includes(id), volume: VOLUME[id] ?? 1 });
	howls.set(id, howl);
	return howl;
};

export const audio = {
	/** `rate` above 1 plays the sound higher and a little shorter (1.12 is about two notes up). */
	play: (id: SoundId, rate = 1) => {
		const howl = get(id);
		if (!howl) return;
		const playing = howl.play();
		howl.rate(rate, playing);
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
	stop: (id: SoundId) => {
		howls.get(id)?.stop();
	},
	/** Cross-fades to a music loop. */
	music: (id: 'music.base' | 'music.bonus') => {
		if (music === id) return;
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
