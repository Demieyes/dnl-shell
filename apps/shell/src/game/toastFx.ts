// Seven Dead Husbands: the poison. Drops fly from her glass to the symbols that are about to die, each breaks on its symbol, and the symbol wilts.
// Flat painted shapes only: no glow, no smoke, no shader.
import { Container, Graphics, type Ticker } from 'pixi.js';

type Bit = { node: Graphics; step: (k: number) => void; age: number; life: number; done?: () => void };
let layer: Container | undefined;
let bits: Bit[] = [];
const add = (node: Graphics, life: number, step: Bit['step'], done?: () => void, wait = 0) => {
	if (!layer) return done?.();
	node.visible = wait <= 0;
	layer.addChild(node);
	bits.push({ node, life, step, age: -wait, done });
	step(0);
};
/** a fat drop: dark edge, body, one light */
const drop = (r: number, color = 0x9fe81a) => new Graphics().circle(0, 0, r).fill(0x12240a).circle(0, 0, r * 0.8).fill(color).circle(-r * 0.26, -r * 0.3, r * 0.24).fill(0xf4ffd0);

export const toastFx = {
	/** one drop from the glass to a symbol; resolves as it lands */
	throw: (from: { x: number; y: number }, to: { x: number; y: number }, size: number, ms: number) =>
		new Promise<void>((resolve) => {
			const rise = Math.max(size * 0.9, Math.abs(to.x - from.x) * 0.22);
			for (let i = 0; i < 4; i++) {
				const node = drop(size * [0.15, 0.105, 0.08, 0.055][i]);
				add(node, ms, (k) => {
					node.position.set(from.x + (to.x - from.x) * k, from.y + (to.y - from.y) * k - Math.sin(Math.PI * k) * rise);
					node.rotation = Math.atan2(to.y - from.y - Math.cos(Math.PI * k) * Math.PI * rise, to.x - from.x);
					node.scale.set(1.28, 0.84);
				}, i ? undefined : resolve, i * 34);
			}
		}),
	/** it breaks on the symbol */
	splash: (at: { x: number; y: number }, size: number, pace = 1) => {
		for (let i = 0; i < 11; i++) {
			const turn = (i / 11) * Math.PI * 2 + (i % 3) * 0.21;
			const reach = size * (0.46 + 0.16 * (i % 4));
			const node = drop(size * (0.045 + 0.018 * (i % 3)), i % 4 === 3 ? 0xd8ff5a : 0x9fe81a);
			add(node, (420 + 50 * (i % 3)) * pace, (k) => {
				const out = 1 - (1 - k) ** 2.4;
				node.position.set(at.x + Math.cos(turn) * reach * out, at.y + Math.sin(turn) * reach * out * 0.8 + size * 0.5 * k * k);
				node.scale.set(1 - k * k);
			});
		}
	},
	clear: () => { for (const bit of bits) { bit.node.destroy(); bit.done?.(); } bits = []; },
};

export const mountToast = (into: Container, ticker: Ticker) => {
	layer = into;
	const tick = () => {
		if (!bits.length) return;
		const over: Bit[] = [];
		for (const bit of bits) {
			bit.age += ticker.deltaMS;
			if (bit.age < 0) continue;
			bit.node.visible = true;
			bit.step(Math.min(1, bit.age / bit.life));
			if (bit.age >= bit.life) over.push(bit);
		}
		if (!over.length) return;
		bits = bits.filter((bit) => !over.includes(bit));
		for (const bit of over) { bit.node.destroy(); bit.done?.(); }
	};
	ticker.add(tick);
	return () => { ticker.remove(tick); toastFx.clear(); layer = undefined; };
};
