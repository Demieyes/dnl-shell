// The pictures of the tide (Tide.svelte), drawn once while the player is on the first screens and kept: the wipe then only slides
// ready-made pictures about, which a phone does without redrawing anything. (28 Dec 2026, Dylan: "the transition lags a little":
// it was nine big live drawings, each redrawn on every frame.)
import { assetUrl, fileUrl } from '../game/assets';
import { game } from '../game/gameConfig';
import { afterTitle, noAlphaVideo, ready, soften } from './preload';

type Tones = { back: string; mid: string; front: string; dark: string; ink: string; foam?: string };
const SEA: Tones = { back: '#8be4ee', mid: '#35b9d6', front: '#1583b4', dark: '#0f6a98', ink: '#0c2540' };
const SEA_DUSK: Tones = { back: '#ffb27a', mid: '#c65fb4', front: '#6d3fb0', dark: '#56309a', ink: '#26103f' };
// a game's own liquid (hot sauce): game.wipe.tones, for the main scene and the bonus's
const DAY = game.wipe?.tones?.[0] ?? SEA;
const DUSK = game.wipe?.tones?.[1] ?? SEA_DUSK;
/** one breaking wave is 400 of these units wide */
const crest = (x: CanvasPath, waves: number) => {
	let [px, py] = [0, 90];
	const c = (a: number, b: number, d: number, e: number, f: number, g: number) => { x.bezierCurveTo(px + a, py + b, px + d, py + e, px + f, py + g); px += f; py += g; };
	x.moveTo(0, 90);
	for (let i = 0; i < waves; i++) { c(90, 0, 150, -12, 190, -52); c(16, -16, 42, -21, 67, -13); c(-21, 6, -28, 23, -16, 39); c(22, 27, 90, 26, 159, 26); }
	return px;
};
export type TideArt = { key: string; wave: number; wide: number; top: number; sea: { tall: number; pics: HTMLCanvasElement[] }; near: { tall: number; pics: HTMLCanvasElement[] }; ship?: HTMLElement };
let art: TideArt | undefined;
let ship: HTMLElement | undefined;

/** the sea for this window: sizes in screen pixels, the pictures themselves at most about 1100 across */
export const tideArt = (): TideArt => {
	const [w, h] = [window.innerWidth, window.innerHeight];
	const key = `${w}x${h}`;
	if (art?.key === key) return { ...art, ship };
	const wave = Math.max(w * 0.262, h * 0.2875);
	const wide = w + wave * 1.7;
	const res = Math.min(window.devicePixelRatio || 1, 1100 / Math.max(wide, h * 1.3));
	const unit = wave / 400;
	const top = 80 * unit; // room for the crests of the first row
	const paint = (tones: Tones, tall: number, rows: { y: number; tone: 'back' | 'mid' | 'front'; shift: number }[]) => {
		const pic = document.createElement('canvas');
		pic.width = Math.ceil(wide * res);
		pic.height = Math.ceil(tall * res);
		const c = pic.getContext('2d')!;
		c.lineJoin = 'round';
		const waves = Math.ceil(wide / wave) + 2;
		const under = { back: tones.mid, mid: tones.front, front: tones.dark };
		for (const row of rows) {
			const lay = (dy: number, fill: string | CanvasGradient | null, stroke?: string, width = 0) => {
				c.setTransform(res * unit, 0, 0, res * unit, -row.shift * wave * res, (top + row.y) * res + dy * res * unit);
				c.beginPath();
				const end = crest(c, waves);
				if (fill) { c.lineTo(end, 4000); c.lineTo(0, 4000); c.closePath(); c.fillStyle = fill; c.fill(); }
				else { c.strokeStyle = stroke!; c.lineWidth = width; c.stroke(); }
			};
			if (game.wipe?.painted) {
				// a painted game gets a painted wave: light through the crest, deep below, a soft bright lip, no outline
				// (28 Dec 2026: flat art in a painted game reads as two games, docs/STUDIO-RULES.md)
				c.setTransform(res * unit, 0, 0, res * unit, 0, 0);
				const deep = c.createLinearGradient(0, 20, 0, 620);
				deep.addColorStop(0, tones[row.tone]);
				deep.addColorStop(0.32, under[row.tone]);
				deep.addColorStop(1, tones.ink);
				c.shadowColor = 'rgba(0, 0, 0, 0.55)';
				c.shadowBlur = 40 * unit * res;
				lay(0, deep);
				c.shadowBlur = 0;
				for (const [dy, width, alpha] of [[34, 60, 0.12], [22, 34, 0.2], [10, 15, 0.55], [4, 6, 1]]) {
					c.globalAlpha = alpha;
					lay(dy, null, tones.foam ?? '#fffdf2', width);
				}
				// bubbles in the liquid
				c.setTransform(res * unit, 0, 0, res * unit, 0, (top + row.y) * res);
				for (let i = 0; i < waves * 5; i++) {
					const [bx, by, size] = [(i * 83 + row.shift * 400) % (waves * 400), 130 + ((i * 97) % 230), 5 + ((i * 31) % 17)];
					c.globalAlpha = 0.4;
					c.fillStyle = tones.foam ?? '#fffdf2';
					c.beginPath(); c.arc(bx, by, size, 0, 7); c.globalAlpha = 0.16; c.fill();
					c.globalAlpha = 0.6; c.lineWidth = 2; c.strokeStyle = tones.foam ?? '#fffdf2'; c.stroke();
					c.globalAlpha = 0.9; c.beginPath(); c.arc(bx - size * 0.35, by - size * 0.35, size * 0.2, 0, 7); c.fill();
				}
				c.globalAlpha = 1;
				continue;
			}
			lay(0, tones[row.tone]);
			lay(110, under[row.tone]);
			lay(15, null, tones.foam ?? '#fffdf2', row.tone === 'back' ? 11 : 17);
			lay(0, null, tones.ink, 11);
		}
		return pic;
	};
	const tones = ['back', 'mid', 'front'] as const;
	const seaTall = h * 1.36;
	const nearTall = h * 0.6;
	const sea = Array.from({ length: 7 }, (_, i) => ({ y: h * 0.21 * i - h * 0.07 + h * 0.07, tone: tones[i % 3], shift: (i * 0.37) % 1 }));
	const near = [{ y: 0, tone: 'front' as const, shift: 0.3 }, { y: h * 0.22, tone: 'mid' as const, shift: 0.75 }];
	art = { key, wave, wide, top, sea: { tall: seaTall, pics: [paint(DAY, seaTall, sea), paint(DUSK, seaTall, sea)] }, near: { tall: nearTall, pics: [paint(DAY, nearTall, near), paint(DUSK, nearTall, near)] } };
	return { ...art, ship };
};

// the cards that open and close a bonus: their backdrop and figure made ready behind the title screen
if (typeof window !== 'undefined' && game.cardScene)
	afterTitle.then(async () => {
		const upright = window.innerHeight > window.innerWidth;
		const [b, s, k] = game.cardScene!.bright ? [2, 0.92, 1.12] : [2.6, 0.62, 1.05];
		for (const scene of ['bonus', 'base']) await soften(assetUrl(`background.${scene}${upright ? '.portrait' : ''}`), b, s, k);
		await ready(fileUrl('decor/card-start.webp'));
		await ready(fileUrl('decor/card-end.webp'));
		for (const clip of Object.values(game.cardScene!.clips ?? {})) {
			const url = fileUrl(`character/${clip}.${noAlphaVideo ? 'webp' : 'webm'}`);
			if (url) await fetch(url).then((file) => file.blob()).catch(() => undefined);
		}
	});

if (typeof window !== 'undefined' && game.wipe?.tide)
	afterTitle.then(async () => {
		const image = new Image();
		image.src = fileUrl(game.wipe!.tide!) ?? '';
		await image.decode().catch(() => undefined);
		if (image.naturalWidth) {
			const wide = Math.min(640, image.naturalWidth);
			const pic = document.createElement('canvas');
			pic.width = wide;
			pic.height = Math.round((wide * image.naturalHeight) / image.naturalWidth);
			pic.getContext('2d')!.drawImage(image, 0, 0, pic.width, pic.height);
			ship = pic;
		}
		setTimeout(tideArt, 400);
		// a rider who really rides (game.wipe.rider): her filmed clip takes the still picture's place as soon as it is all here
		const film = game.wipe!.rider;
		const src = film && fileUrl(noAlphaVideo ? film.still : film.clip);
		if (!src) return;
		if (noAlphaVideo) {
			const live = new Image();
			live.src = src;
			await live.decode().catch(() => undefined);
			if (live.naturalWidth) ship = live;
		} else {
			const live = document.createElement('video');
			Object.assign(live, { src, muted: true, loop: true, playsInline: true, preload: 'auto' });
			live.addEventListener('canplaythrough', () => (ship = live), { once: true });
			live.load();
		}
	});
