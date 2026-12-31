// Fills every empty image slot of a game with a labelled placeholder, so the
// shell can be run and laid out before any art exists.
//
//   node tools/make-placeholders.mjs [game-id] [--force]
//   node tools/make-placeholders.mjs [game-id] --check     draws nothing; fails if a placeholder is still in the game, phone copies too
//                                                          (Bad Ink's nine menu cards went to Engine as placeholders, Dec 2026)
//
// Placeholders are drawn from the game's two palette colours. They are
// stand-ins, not art: each one carries its slot name. Existing files are left
// alone unless --force is given. Audio and character clips are not generated.
import fs from 'node:fs';
import path from 'node:path';
import sharp from 'sharp';

import { loadGame } from './lib.mjs';

const force = process.argv.includes('--force');
const { gameId, assetsDir, manifest, game } = await loadGame(process.argv.slice(2).find((arg) => !arg.startsWith('--')));
const { primary, secondary } = game.palette;

const GOLD = `<linearGradient id="gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff6d8"/><stop offset=".5" stop-color="${secondary}"/><stop offset="1" stop-color="#7a5418"/></linearGradient>`;
const svg = (w, h, body, defs = '') =>
	`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}"><defs>${GOLD}${defs}</defs>${body}</svg>`;
const text = (x, y, size, value, extra = '') =>
	`<text x="${x}" y="${y}" font-family="DejaVu Serif, serif" font-weight="bold" font-size="${size}" text-anchor="middle" ${extra}>${value}</text>`;

const LOW_COLOURS = ['#4d7fd1', '#3fa37c', '#a05bc4', '#c9743a', '#5aa9b8'];

const symbol = (id) => {
	const [w, h] = [512, 512];
	if (id === 'W' || id === 'S') {
		const label = id === 'W' ? 'WILD' : 'BONUS';
		const fill = id === 'W' ? secondary : primary;
		return svg(w, h, `
			<path d="M256 34 L462 150 V362 L256 478 L50 362 V150 Z" fill="${fill}" stroke="url(#gold)" stroke-width="18"/>
			<path d="M256 84 L420 176 V336 L256 428 L92 336 V176 Z" fill="#000" opacity=".28"/>
			${text(256, 288, label.length > 4 ? 92 : 112, label, 'fill="#fff6d8" stroke="#1a0a05" stroke-width="5" paint-order="stroke"')}`);
	}
	if (id === 'Z') {
		return svg(w, h, `
			<path d="M256 22 L476 144 V368 L256 490 L36 368 V144 Z" fill="url(#gold)" stroke="${primary}" stroke-width="18"/>
			<path d="M256 84 L420 176 V336 L256 428 L92 336 V176 Z" fill="${primary}" opacity=".85"/>
			${text(256, 288, 92, 'SUPER', 'fill="#fff6d8" stroke="#1a0a05" stroke-width="5" paint-order="stroke"')}`);
	}
	if (id === 'M') {
		return svg(w, h, `
			<circle cx="256" cy="290" r="178" fill="#1c1c24" stroke="url(#gold)" stroke-width="16"/>
			<path d="M300 120 Q340 60 392 74" fill="none" stroke="#c9a46a" stroke-width="16" stroke-linecap="round"/>
			<circle cx="398" cy="72" r="22" fill="#ffb21f"/>
			${text(256, 250, 70, 'BOMB', 'fill="#fff6d8" stroke="#10131c" stroke-width="5" paint-order="stroke"')}`);
	}
	const index = Number(id.slice(1));
	if (id.startsWith('H')) {
		return svg(w, h, `
			<circle cx="256" cy="256" r="206" fill="${primary}" stroke="url(#gold)" stroke-width="22"/>
			<circle cx="256" cy="256" r="150" fill="#000" opacity=".3"/>
			<path d="M256 96 L296 216 L420 216 L320 290 L358 410 L256 336 L154 410 L192 290 L92 216 L216 216 Z" fill="url(#gold)" opacity="${1.1 - index * 0.16}"/>
			${text(256, 300, 120, id, 'fill="#fff6d8" stroke="#1a0a05" stroke-width="6" paint-order="stroke"')}`);
	}
	const colour = LOW_COLOURS[(index - 1) % LOW_COLOURS.length];
	return svg(w, h, `
		<path d="M256 60 L428 196 L256 452 L84 196 Z" fill="${colour}" stroke="#fff" stroke-opacity=".7" stroke-width="12"/>
		<path d="M256 60 L330 196 L256 452 L182 196 Z" fill="#fff" opacity=".22"/>
		${text(256, 290, 104, id, 'fill="#fff" stroke="#10131c" stroke-width="6" paint-order="stroke"')}`);
};

const scene = (w, h, night, label) => {
	const sky = night ? ['#070a1f', '#1a1440', '#3a1d52'] : ['#1c0d1a', '#5b1f33', '#c9743a'];
	const arches = Array.from({ length: 5 }, (_, i) => {
		const aw = w / 5;
		const x = i * aw + aw * 0.14;
		const width = aw * 0.72;
		const top = h * 0.2;
		return `<path d="M${x} ${h} V${top + width / 2} A${width / 2} ${width / 2} 0 0 1 ${x + width} ${top + width / 2} V${h} Z" fill="#000" opacity=".5"/>
			<path d="M${x + width * 0.2} ${h * 0.78} V${top + width * 0.55} A${width * 0.3} ${width * 0.3} 0 0 1 ${x + width * 0.8} ${top + width * 0.55} V${h * 0.78} Z" fill="${night ? '#6f7fd8' : secondary}" opacity=".32"/>`;
	}).join('');
	return svg(w, h, `
		<rect width="${w}" height="${h}" fill="url(#sky)"/>
		<circle cx="${w * 0.78}" cy="${h * 0.16}" r="${Math.min(w, h) * 0.07}" fill="${night ? '#dfe6ff' : '#ffe2a8'}" opacity=".85"/>
		${arches}
		<rect y="${h * 0.86}" width="${w}" height="${h * 0.14}" fill="#000" opacity=".6"/>
		${text(w / 2, h * 0.965, Math.min(w, h) * 0.022, `PLACEHOLDER · ${label}`, 'fill="#fff" opacity=".45"')}`,
		`<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${sky[0]}"/><stop offset=".6" stop-color="${sky[1]}"/><stop offset="1" stop-color="${sky[2]}"/></linearGradient>`);
};

const frame = (size = [1400, 900]) => {
	// 1400 wide, with a 100 px side and 90 px top and bottom border round a transparent reel
	// window of 240 px a row (900 tall for three rows, 1140 for four)
	const [w, h, ix, iy, iw, ih] = [size[0], size[1], 100, 90, size[0] - 200, size[1] - 180];
	const corner = (x, y) => `<circle cx="${x}" cy="${y}" r="46" fill="url(#gold)" stroke="#3b2608" stroke-width="5"/><circle cx="${x}" cy="${y}" r="20" fill="${primary}"/>`;
	return svg(w, h, `
		<path fill-rule="evenodd" fill="url(#gold)" stroke="#3b2608" stroke-width="6"
			d="M40 30 H${w - 40} V${h - 30} H40 Z M${ix} ${iy} V${iy + ih} H${ix + iw} V${iy} Z"/>
		<rect x="${ix - 14}" y="${iy - 14}" width="${iw + 28}" height="${ih + 28}" fill="none" stroke="${primary}" stroke-width="8"/>
		${corner(70, 60)}${corner(w - 70, 60)}${corner(70, h - 60)}${corner(w - 70, h - 60)}
		${[1, 2, 3, 4].map((i) => `<rect x="${ix + (iw / 5) * i - 2}" y="${iy}" width="4" height="${ih}" fill="url(#gold)" opacity=".35"/>`).join('')}`);
};

const poster = () =>
	svg(900, 1400, `
		<ellipse cx="450" cy="1340" rx="330" ry="46" fill="#000" opacity=".45"/>
		<path d="M450 150 C560 150 620 240 610 350 C604 420 570 470 520 500 C640 540 720 640 740 800 L800 1330 H100 L160 800 C180 640 260 540 380 500 C330 470 296 420 290 350 C280 240 340 150 450 150 Z"
			fill="${primary}" stroke="url(#gold)" stroke-width="12"/>
		<path d="M450 520 L560 1330 H340 Z" fill="#000" opacity=".28"/>
		${text(450, 900, 54, 'CHARACTER', 'fill="#fff6d8" opacity=".85"')}
		${text(450, 960, 34, 'placeholder poster', 'fill="#fff6d8" opacity=".65"')}`);

// Lettering is sized to fit its slot with a margin, whatever the word.
const lettering = (w, h, value, wanted) => {
	const size = Math.min(wanted, h * 0.62, (w * 0.86) / (value.length * 0.8));
	return svg(w, h, text(w / 2, h / 2 + size * 0.36, size, value.toUpperCase(), `fill="url(#gold)" stroke="#1a0a05" stroke-width="${size * 0.06}" paint-order="stroke" letter-spacing="${size * 0.04}"`));
};

const card = (w, h, label, n) =>
	svg(w, h, `
		<rect width="${w}" height="${h}" fill="url(#bg)"/>
		<circle cx="${w * 0.5}" cy="${h * 0.46}" r="${h * 0.26}" fill="none" stroke="url(#gold)" stroke-width="10"/>
		${text(w / 2, h * 0.46 + 40, 110, n, 'fill="url(#gold)"')}
		${text(w / 2, h * 0.92, 26, `PLACEHOLDER · ${label}`, 'fill="#fff" opacity=".6"')}`,
		`<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${primary}"/><stop offset="1" stop-color="#120a14"/></linearGradient>`);

const draw = (slot) => {
	const [group, a, b] = slot.id.split('.');
	if (group === 'ui') return null; // the DNL mark is real art, never a placeholder
	const [w, h] = slot.size || [0, 0];
	if (group === 'symbol') return b ? null : symbol(a); // layer slots stay empty
	if (group === 'background') return scene(w, h, a === 'bonus', slot.id);
	if (slot.id === 'frame.reels') return frame(slot.size);
	if (slot.id === 'character.poster') return poster();
	if (slot.id === 'title.logo') return lettering(w, h, game.title, 150);
	if (slot.id === 'title.studio') return lettering(w, h, 'DNL Studios', 70);
	if (slot.id === 'title.totalwin') return lettering(w, h, 'Total win', 130);
	if (group === 'title' && a === 'feature') {
		const feature = game.features.find((item) => item.slot === Number(b));
		return feature ? lettering(w, h, feature.name, 120) : null;
	}
	if (group === 'card') return card(w, h, slot.id, b);
	if (group === 'banner') return lettering(w, h, a === 'max' ? 'Max win' : a, a === 'amazing' ? 200 : 230);
	return null;
};

if (process.argv.includes('--check')) {
	// the same drawing whatever its colours (the palette may have changed since): small, grey, and compared by shape
	const shape = async (source) => {
		const grey = [...(await sharp(source).resize(48, 48, { fit: 'fill' }).flatten({ background: '#808080' }).greyscale().raw().toBuffer())];
		const mean = grey.reduce((a, b) => a + b, 0) / grey.length;
		const spread = Math.sqrt(grey.reduce((a, b) => a + (b - mean) ** 2, 0)) || 1;
		return grey.map((v) => (v - mean) / spread);
	};
	const found = [];
	for (const slot of manifest) {
		if (slot.kind !== 'image') continue;
		const source = draw(slot);
		if (!source) continue;
		const files = [slot.path, `mobile/${slot.path}`].filter((file) => fs.existsSync(path.join(assetsDir, file)));
		if (!files.length) continue;
		const drawn = await shape(Buffer.from(source));
		for (const file of files) {
			const have = await shape(path.join(assetsDir, file));
			if (drawn.reduce((sum, v, k) => sum + v * have[k], 0) > 0.9) found.push(file);
		}
	}
	console.log(found.length ? `${gameId}: STILL PLACEHOLDERS\n  ${found.join('\n  ')}` : `${gameId}: no placeholders left`);
	process.exit(found.length ? 1 : 0);
}

let written = 0;
for (const slot of manifest) {
	if (slot.kind !== 'image') continue;
	const target = path.join(assetsDir, slot.path);
	if (fs.existsSync(target) && !force) continue;
	const source = draw(slot);
	if (!source) continue;
	fs.mkdirSync(path.dirname(target), { recursive: true });
	const image = sharp(Buffer.from(source));
	await (slot.path.endsWith('.jpg') ? image.jpeg({ quality: 82 }) : image.png()).toFile(target);
	written += 1;
}

console.log(`${gameId}: wrote ${written} placeholder images`);
