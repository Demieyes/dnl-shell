// Car wash foam as one big picture (game.foam): a curtain a little taller than the screen, stamped once from the game's own painted
// clumps (decor/foam-1..3.png) and kept, so a flood only slides ready-made pictures, which a phone does without redrawing.
import { fileUrl } from '../game/assets';
import { game } from '../game/gameConfig';
import { afterTitle } from './preload';

const noise = (n: number) => { const v = Math.sin(n * 91.7 + 4.3) * 43758.5453; return v - Math.floor(v); };
let clumps: Promise<HTMLImageElement[]> | undefined;
const load = () => (clumps ??= Promise.all([1, 2, 3].map((i) => fileUrl(`decor/foam-${i}.png`)).filter((src): src is string => Boolean(src)).map(async (src) => { const im = new Image(); im.src = src; await im.decode(); return im; })));
let made: { key: string; back: HTMLCanvasElement; front: HTMLCanvasElement } | undefined;

/** screen px: how far the lumpy edges reach past the solid middle */
export const foamEdge = () => Math.max(window.innerWidth, window.innerHeight) * 0.23;
const paint = (pics: HTMLImageElement[], seed: number, base: string) => {
	const [w, h, edge] = [window.innerWidth, window.innerHeight, foamEdge()];
	const res = Math.min(window.devicePixelRatio || 1, 1400 / Math.max(w, h * 1.4));
	const [W, H] = [w, h * 1.12 + edge * 2];
	const pic = document.createElement('canvas');
	pic.width = Math.ceil(W * res); pic.height = Math.ceil(H * res);
	const c = pic.getContext('2d')!;
	c.scale(res, res);
	c.fillStyle = base; c.fillRect(0, edge * 1.15, W, H - edge * 2.3); // (well inside the clumps, so its straight sides never show)
	const size = Math.max(w, h) * 0.3;
	const cols = Math.ceil(W / (size * 0.42)) + 1;
	// (the first and last rows keep their whole clumps inside the picture: cut, they ended in a straight line)
	const rows = Math.ceil((H - size * 1.5) / (size * 0.3)) + 1;
	const step = (H - size * 1.5) / (rows - 1);
	for (let r = 0; r < rows; r += 1) for (let i = 0; i < cols; i += 1) {
		const n = seed + r * 37 + i;
		const s = size * (0.8 + 0.5 * noise(n));
		const im = pics[Math.floor(noise(n * 3) * pics.length)];
		c.save();
		c.translate((i - 0.3 + noise(n * 5) * 0.5) * size * 0.42, size * 0.75 + r * step + (noise(n * 7) - 0.5) * size * 0.16);
		if (noise(n * 11) > 0.5) c.scale(-1, 1);
		c.drawImage(im, -s / 2, -s / 2, s, s);
		c.restore();
	}
	// the three-colour foam of a car wash: pink, turquoise and yellow in broad slanting bands, laid into the white (plain white
	// foam filled the screen with grey half-way through the change: tools/check-polish.mjs, 31 Dec 2026)
	const shape = document.createElement('canvas');
	shape.width = pic.width; shape.height = pic.height;
	shape.getContext('2d')!.drawImage(pic, 0, 0);
	const bands = c.createLinearGradient(0, 0, W * 0.75, H);
	const tones = ['#ff69b4', '#3fd2ea', '#ffcf4a'];
	const turns = 5;
	for (let i = 0; i < turns; i += 1) {
		bands.addColorStop((i + 0.12) / turns, tones[(i + seed) % 3]);
		bands.addColorStop((i + 0.88) / turns, tones[(i + seed) % 3]);
	}
	c.globalCompositeOperation = 'multiply';
	c.fillStyle = bands; c.fillRect(0, 0, W, H);
	c.setTransform(1, 0, 0, 1, 0, 0);
	// (its own lights back on top, so it stays wet and glossy)
	c.globalCompositeOperation = 'overlay';
	c.globalAlpha = 0.32;
	c.drawImage(shape, 0, 0);
	c.globalAlpha = 1;
	c.globalCompositeOperation = 'destination-in';
	c.drawImage(shape, 0, 0);
	return pic;
};
export const foamCurtains = async () => {
	const key = `${window.innerWidth}x${window.innerHeight}`;
	if (made?.key === key) return made;
	const pics = await load();
	if (!pics.length) return undefined;
	made = { key, back: paint(pics, 1, '#cfeef4'), front: paint(pics, 500, '#e9f8fb') };
	return made;
};
if (game.foam && typeof window !== 'undefined') { load().then(() => foamCurtains()).catch(() => undefined); afterTitle.then(foamCurtains).catch(() => undefined); }
