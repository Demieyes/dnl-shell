// The pictures of the tide (Tide.svelte), drawn once while the player is on the first screens and kept: the wipe then only slides
// ready-made pictures about, which a phone does without redrawing anything. (28 Dec 2026, Dylan: "the transition lags a little":
// it was nine big live drawings, each redrawn on every frame.)
import { fileUrl } from '../game/assets';
import { game } from '../game/gameConfig';
import { afterTitle } from './preload';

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
export type TideArt = { key: string; wave: number; wide: number; top: number; sea: { tall: number; pics: HTMLCanvasElement[] }; near: { tall: number; pics: HTMLCanvasElement[] }; ship?: HTMLCanvasElement };
let art: TideArt | undefined;
let ship: HTMLCanvasElement | undefined;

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
			const lay = (dy: number, fill: string | null, stroke?: string, width = 0) => {
				c.setTransform(res * unit, 0, 0, res * unit, -row.shift * wave * res, (top + row.y) * res + dy * res * unit);
				c.beginPath();
				const end = crest(c, waves);
				if (fill) { c.lineTo(end, 4000); c.lineTo(0, 4000); c.closePath(); c.fillStyle = fill; c.fill(); }
				else { c.strokeStyle = stroke!; c.lineWidth = width; c.stroke(); }
			};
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
	});
