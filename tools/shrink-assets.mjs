// The build's own copy of a game's assets, made small (DNL, Dec 2026: Wicker Husband went out at 90 MB because nothing
// watched for it). Runs by itself in every `pnpm build`; games/<id>/assets keeps the full-quality files.
//
//   node tools/shrink-assets.mjs <game-id>
//
// Writes out/shrunk/<id>/files (what the build serves) and out/shrunk/<id>/names.json, which the shell reads through
// virtual:dnl-assets: `renamed` (a picture's new name) and `phone` (the smaller copy a phone gets). Work is kept in
// out/shrunk-cache by content, so only new or changed files are done again.
//   pictures   PNG, JPG -> WebP (data maps such as life.png stay as they are)
//   clips      character/*.webm (see-through VP9) at a calmer setting, and an 800 px high copy for phones
//   films      cards/*.mp4 768 px wide, titles/*.mp4; both with a small copy for phones
//   stills     character/*.webp (the moving pictures iPhones play)
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';
import sharp from 'sharp';

import { root } from './lib.mjs';

const id = process.argv[2] || process.env.DNL_GAME || 'sample-lines';
const from = path.join(root, 'games', id, 'assets');
const to = path.join(root, 'out', 'shrunk', id);
const cache = path.join(root, 'out', 'shrunk-cache');
fs.mkdirSync(cache, { recursive: true });
fs.rmSync(path.join(to, 'files'), { recursive: true, force: true });
fs.mkdirSync(path.join(to, 'files'), { recursive: true });

const run = (args) =>
	new Promise((resolve, reject) => {
		const child = spawn('ffmpeg', ['-v', 'error', '-y', ...args], { stdio: ['ignore', 'inherit', 'inherit'] });
		child.on('error', reject);
		child.on('exit', (code) => (code ? reject(new Error(`ffmpeg failed: ${args.join(' ')}`)) : resolve()));
	});
const DATA = /(^|\/)(life|sky|sea|mask)[^/]*\.png$/;
const vp9 = (height, crf) => (input, out) =>
	run(['-c:v', 'libvpx-vp9', '-i', input, '-vf', `scale=-2:'min(${height},ih)':flags=lanczos`, '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', String(crf), '-deadline', 'good', '-cpu-used', '2', '-row-mt', '1', '-auto-alt-ref', '0', out]);
const h264 = (width, crf) => (input, out) =>
	run(['-i', input, '-vf', `scale='min(${width},iw)':-2:flags=lanczos`, '-c:v', 'libx264', '-preset', 'slow', '-crf', String(crf), '-pix_fmt', 'yuv420p', '-an', '-movflags', '+faststart', out]);
const moving = (quality) => async (input, out) => void (await sharp(input, { animated: true }).webp({ quality, effort: 4, loop: 0 }).toFile(out));
const still = (quality) => async (input, out) => void (await sharp(input).webp({ quality, alphaQuality: 95, effort: 5, smartSubsample: true }).toFile(out));

/** what becomes of a file: [recipe name (part of the cache key), new extension, the work], and the phone's copy */
const recipe = (file) => {
	if (DATA.test(file)) return {};
	if (/\.png$/.test(file)) return { main: ['png88', 'webp', still(88)] };
	if (/\.jpe?g$/.test(file)) return { main: ['jpg84', 'webp', still(84)] };
	// a character's films for the canvas player (shell/CharacterFilm.svelte) go out as they were made: coded once, from the take. A phone, which
	// draws her smaller, gets three quarters of the size
	if (/^character\/film\/.*\.mp4$/.test(file)) return { main: ['copy', 'mp4', async (input, out) => fs.copyFileSync(input, out)], phone: ['film-1080-23', 'mp4', (input, out) => run(['-i', input, '-vf', 'scale=1080:-2:flags=lanczos', '-c:v', 'libx264', '-preset', 'slow', '-crf', '23', '-bf', '0', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-an', '-movflags', '+faststart', out])] };
	if (/^character\/film\//.test(file)) return {};
	// her clips for the big-win screen stand nearly as tall as the screen: a desktop gets them as they were made
	if (/^character\/hero-.*\.webm$/.test(file)) return { main: ['copy', 'webm', async (input, out) => fs.copyFileSync(input, out)], phone: ['vp9-1280-42', 'webm', vp9(1280, 42)] };
	if (/^character\/hero-.*\.webp$/.test(file)) return {};
	if (/^character\/.*\.webm$/.test(file)) return { main: ['vp9-1280-49', 'webm', vp9(1280, 49)], phone: ['vp9-800-46', 'webm', vp9(800, 46)] };
	if (/^character\/.*\.webp$/.test(file)) return { main: ['webp66', 'webp', moving(66)] };
	if (/^cards\/.*\.mp4$/.test(file)) return { main: ['h264-768-28', 'mp4', h264(768, 28)], phone: ['h264-480-28', 'mp4', h264(480, 28)] };
	if (/\.mp4$/.test(file)) return { main: ['h264-1920-26', 'mp4', h264(1920, 26)], phone: ['h264-1280-28', 'mp4', h264(1280, 28)] };
	return {};
};

const names = { renamed: {}, phone: {} };
const files = fs.readdirSync(from, { recursive: true, withFileTypes: true }).filter((entry) => entry.isFile()).map((entry) => path.relative(from, path.join(entry.parentPath, entry.name)).split(path.sep).join('/'))
	// a rigged set (l2d/) comes with every atlas page twice; the player loads the WebP, so its PNG twin is not shipped
	.filter((file, _, all) => !(/^l2d\/.*\.png$/.test(file) && all.includes(file.replace(/\.png$/, '.webp'))));
const size = (file) => fs.statSync(file).size;
let before = 0;
let after = 0;
const place = (source, name) => {
	const target = path.join(to, 'files', name);
	fs.mkdirSync(path.dirname(target), { recursive: true });
	fs.copyFileSync(source, target);
	after += size(target);
};
const make = async (input, hash, [name, ext, work]) => {
	const out = path.join(cache, `${hash}-${name}.${ext}`);
	if (!fs.existsSync(out)) {
		const part = path.join(cache, `part-${process.pid}-${hash}-${name}.${ext}`);
		await work(input, part);
		fs.renameSync(part, out);
	}
	return out;
};
const one = async (file) => {
	const input = path.join(from, file);
	before += size(input);
	const { main, phone } = recipe(file);
	if (!main) return place(input, file);
	const hash = crypto.createHash('sha1').update(fs.readFileSync(input)).digest('hex');
	let small;
	try {
		small = await make(input, hash, main);
	} catch (error) {
		console.warn(`${file}: kept as it is (${String(error).split('\n')[0]})`);
		return place(input, file);
	}
	// a file that hardly shrinks keeps its own quality
	const kept = size(small) > size(input) * 0.9 ? input : small;
	const name = kept === small ? file.replace(/\.[^.]+$/, `.${main[1]}`) : file;
	if (name !== file) {
		if (files.includes(name)) throw new Error(`${file} and ${name} would end up as the same file`);
		names.renamed[file] = name;
	}
	place(kept, name);
	if (phone) {
		const copy = await make(input, hash, phone);
		if (size(copy) < size(kept) * 0.9) {
			const phoneName = `mobile/${file.replace(/\.[^.]+$/, `.${phone[1]}`)}`;
			place(copy, phoneName);
			names.phone[file] = phoneName;
		}
	}
};
const queue = [...files];
await Promise.all([0, 1].map(async () => {
	for (let file = queue.shift(); file; file = queue.shift()) await one(file);
}));
fs.writeFileSync(path.join(to, 'names.json'), JSON.stringify(names));
console.log(`${id}: assets ${(before / 1e6).toFixed(1)} MB -> ${(after / 1e6).toFixed(1)} MB (${Object.keys(names.renamed).length} pictures to WebP, ${Object.keys(names.phone).length} phone copies)`);
