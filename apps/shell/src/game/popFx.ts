// The snap win (board.calmWin): a winning symbol crouches, jumps with a white flash, a shine sweeps across it, and rays, a ring
// and a few sparkles in its own colour come out from behind. All moved by the game itself, so it is as sharp as the symbol's
// own picture and costs no film. (Dylan, Dec 26 2026: "these are the quality of symbols and animation we are going after")
import { Texture, type Graphics } from 'pixi.js';
import { assetUrl } from './assets';

const SIZE = 256;
const STEPS = 10;
type Lights = { white: Texture; shine: Texture[]; shadow: Texture };
const lights = new Map<string, Lights>();
export const lightsOf = (id: string) => lights.get(id);

const sheet = (img: HTMLImageElement, paint: (c: CanvasRenderingContext2D) => void) => {
	const canvas = document.createElement('canvas');
	canvas.width = canvas.height = SIZE;
	const c = canvas.getContext('2d')!;
	c.drawImage(img, 0, 0, SIZE, SIZE);
	c.globalCompositeOperation = 'source-in';
	paint(c);
	return Texture.from(canvas);
};

/** Soft rays over a round glow, white, fading to nothing: tinted in the symbol's colour and laid behind it as light. */
let rays: Texture | undefined;
export const lightRays = () => {
	if (rays) return rays;
	const canvas = document.createElement('canvas');
	canvas.width = canvas.height = SIZE;
	const c = canvas.getContext('2d')!;
	const mid = SIZE / 2;
	const glow = c.createRadialGradient(mid, mid, 0, mid, mid, mid);
	glow.addColorStop(0, 'rgba(255,255,255,0.75)');
	glow.addColorStop(0.45, 'rgba(255,255,255,0.32)');
	glow.addColorStop(1, 'rgba(255,255,255,0)');
	c.fillStyle = glow;
	c.fillRect(0, 0, SIZE, SIZE);
	c.filter = 'blur(2px)';
	for (let i = 0; i < 12; i += 1) {
		const a = (i / 12) * Math.PI * 2 + (i % 3) * 0.09;
		const long = mid * [0.98, 0.74, 0.86][i % 3];
		const wide = [0.075, 0.05, 0.06][i % 3];
		const beam = c.createRadialGradient(mid, mid, 0, mid, mid, long);
		beam.addColorStop(0, 'rgba(255,255,255,0.9)');
		beam.addColorStop(0.5, 'rgba(255,255,255,0.55)');
		beam.addColorStop(1, 'rgba(255,255,255,0)');
		c.fillStyle = beam;
		c.beginPath();
		c.moveTo(mid, mid);
		c.lineTo(mid + Math.cos(a - wide) * long, mid + Math.sin(a - wide) * long);
		c.lineTo(mid + Math.cos(a + wide) * long, mid + Math.sin(a + wide) * long);
		c.fill();
	}
	return (rays = Texture.from(canvas));
};
/** how far the light has opened `t` seconds into the win, 0 to 1; it swells past 1 on the jump */
export const lightAt = (t: number) => {
	const s = t - JUMP;
	return s <= 0 ? 0 : (1 - (1 - part(s, 0, 0.16)) ** 3) * (1 + 0.22 * Math.exp(-s * 7));
};

/** Each symbol's own white shape and the ten steps of the shine crossing it, made once from its picture. */
export const preloadLights = async (ids: string[]) => {
	for (const id of ids) {
		const url = assetUrl(`symbol.${id}`);
		if (!url || lights.has(id)) continue;
		try {
			const img = new Image();
			img.src = url;
			await img.decode();
			const white = sheet(img, (c) => {
				c.fillStyle = '#fff';
				c.fillRect(0, 0, SIZE, SIZE);
			});
			const shine = Array.from({ length: STEPS }, (_, i) =>
				sheet(img, (c) => {
					const at = -0.35 + (1.7 * (i + 0.5)) / STEPS;
					const band = c.createLinearGradient(0, 0, SIZE, SIZE * 0.55);
					const stop = (x: number, a: number) => band.addColorStop(Math.max(0, Math.min(1, x)), `rgba(255,255,255,${a})`);
					stop(at - 0.14, 0);
					stop(at - 0.05, 0.85);
					stop(at + 0.02, 0.85);
					stop(at + 0.06, 0);
					stop(at + 0.09, 0.4);
					stop(at + 0.13, 0);
					c.fillStyle = band;
					c.fillRect(0, 0, SIZE, SIZE);
				}),
			);
			// its shadow: the same shape in soft black, in a picture a quarter wider for the blur
			const soft = document.createElement('canvas');
			soft.width = soft.height = SIZE;
			const c = soft.getContext('2d')!;
			c.filter = 'brightness(0) blur(7px)';
			c.drawImage(img, SIZE * 0.1, SIZE * 0.1, SIZE * 0.8, SIZE * 0.8);
			lights.set(id, { white, shine, shadow: Texture.from(soft) });
		} catch {
			// without them the symbol still jumps
		}
		await new Promise((r) => setTimeout(r, 0));
	}
};

const part = (t: number, from: number, to: number) => Math.max(0, Math.min(1, (t - from) / (to - from)));
const hump = (t: number) => (t <= 0 || t >= 1 ? 0 : Math.sin(t * Math.PI));
/** seconds from the start of the win to the jump: everything else is timed from it */
const JUMP = 0.13;

/** The symbol's pose `t` seconds into its win. `lean` is 1 or -1, so neighbours do not all lean the same way. */
export const snapPose = (t: number, lean: number) => {
	const crouch = hump(part(t, 0, JUMP * 1.5));
	const up = 1 - (1 - part(t, JUMP, JUMP + 0.1)) ** 3;
	const left = Math.max(0, t - JUMP - 0.1);
	// a spring let go at the top of the jump: swings and dies away
	const ring = left > 0 ? Math.cos(left * 21) * Math.exp(-left * 6.5) : up;
	const size = 1 + 0.07 * up + 0.13 * (left > 0 ? ring : up);
	const stretch = left > 0 ? Math.sin(left * 21) * Math.exp(-left * 7) * 0.07 : 0.09 * hump(part(t, JUMP, JUMP + 0.12));
	return {
		x: 0,
		y: 0.07 * crouch - 0.09 * hump(part(t, JUMP, JUMP + 0.3)),
		scaleX: size * (1 + 0.15 * crouch - stretch),
		scaleY: size * (1 - 0.19 * crouch + stretch),
		rotation: lean * (-0.05 * crouch + (left > 0 ? 0.13 * Math.sin(left * 17) * Math.exp(-left * 5) : 0)),
	};
};
/** how white it is, and which step of the shine crosses it */
export const flashAt = (t: number) => (t < JUMP ? 0 : 0.78 * (1 - part(t, JUMP + 0.03, JUMP + 0.2)));
export const shineAt = (t: number) => {
	const k = part(t, JUMP + 0.17, JUMP + 0.47);
	return k <= 0 || k >= 1 ? -1 : Math.min(STEPS - 1, Math.floor(k * STEPS));
};

const mix = (color: number, to: number, k: number) => {
	const ch = (s: number) => Math.round(((color >> s) & 255) * (1 - k) + ((to >> s) & 255) * k) << s;
	return ch(16) | ch(8) | ch(0);
};
/** What comes out from behind it: one ring and four-pointed sparkles (the light itself is lightRays). `cell` is the cell's size. */
export const drawBehind = (g: Graphics, x: number, y: number, color: number, t: number, seed: number, cell: number, out = 1) => {
	const s = t - JUMP;
	if (s <= 0) return;
	const pale = mix(color, 0xffffff, 0.55);
	const r = part(s, 0, 0.34);
	if (r < 1) g.circle(x, y, cell * (0.24 + 0.42 * (1 - (1 - r) ** 2))).stroke({ width: cell * 0.05 * (1 - r), color: pale, alpha: 0.9 * (1 - r) * out });
	for (let i = 0; i < 5; i += 1) {
		const k = part(s, 0.04 + i * 0.06, 0.4 + i * 0.06);
		if (k <= 0 || k >= 1) continue;
		const a = seed * 2.4 + i * 2.4;
		const [px, py] = [x + Math.cos(a) * cell * (0.4 + 0.12 * k), y + Math.sin(a) * cell * (0.4 + 0.12 * k)];
		const z = cell * 0.075 * hump(k);
		g.poly([px, py - z, px + z * 0.24, py - z * 0.24, px + z, py, px + z * 0.24, py + z * 0.24, px, py + z, px - z * 0.24, py + z * 0.24, px - z, py, px - z * 0.24, py - z * 0.24]).fill({ color: 0xffffff, alpha: 0.95 * out });
	}
};
