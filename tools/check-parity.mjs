// Checks a game against the studio's finished standard: everything Goat of Valhalla shipped with (it passed
// Engine's rating queue first time), item by item. Each item is OK, MISSING (Goat has it, this game does not)
// or CHECK (present, but something about it is off). The game keeps its own theme: the check is that each kind of
// life is there, not that it looks like Goat's.
//
//   node tools/check-parity.mjs <game-id>        (exit 1 if anything is MISSING or CHECK)
//
// Run it before a game goes to Engine (docs/PLAYBOOK.md step 6), next to check-guidelines and check-wins.
import fs from 'node:fs';
import path from 'node:path';
import { execSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const id = process.argv[2];
if (!id) {
	console.error('usage: node tools/check-parity.mjs <game-id>');
	process.exit(2);
}
const { default: game } = await import(path.join(root, 'games', id, 'game.js'));
const assets = path.join(root, 'games', id, 'assets');
const has = (rel) => fs.existsSync(path.join(assets, rel));
const size = (rel) => (has(rel) ? fs.statSync(path.join(assets, rel)).size : 0);
const seconds = (rel) => {
	try {
		return Number(execSync(`ffprobe -v error -show_entries format=duration -of csv=p=0 "${path.join(assets, rel)}"`).toString().trim());
	} catch {
		return NaN;
	}
};
const symbols = fs.readdirSync(path.join(assets, 'symbols')).filter((f) => /^[A-Z][0-9]?\.png$/.test(f)).map((f) => f.replace('.png', ''));
// a placeholder from tools/make-placeholders.mjs is a small flat picture; painted art is far bigger
const painted = (rel, min = 60_000) => size(rel) >= min;

const rows = [];
const item = (area, name, state, note = '') => rows.push({ area, name, state, note });
const ok = (cond) => (cond ? 'OK' : 'MISSING');

// --- the opening ---
item('opening', 'title screen (logo, character, loading bar, tap to continue)', ok(game.titleScreen));
item('opening', 'entrance after the tap (storm from the sky, rise from the sea)', ok(game.entrance?.style), game.entrance?.style ?? '');
item('opening', 'logo painted (not the placeholder lettering)', ok(painted('titles/logo.png', 150_000)));
item('opening', 'living logo (bolts or logoLife; the shell breathes and shines every logo)', game.bolts?.files?.['title.logo'] || game.logoLife ? 'OK' : 'CHECK', 'only the shell\'s breathing and shine');
const callouts = game.intro?.callouts ?? [];
item('opening', 'intro feature cards play as short films', ok(callouts.length && callouts.every((c) => c.video && has(c.video))), `${callouts.filter((c) => c.video).length} of ${callouts.length} have a film`);

// --- the character ---
const clips = ['idle', 'win', 'bigwin', 'bonus', 'letdown', 'tease'];
for (const clip of clips) {
	const webm = `character/${clip}.webm`;
	const webp = `character/${clip}.webp`;
	if (!has(webm)) {
		item('character', `${clip} clip`, clip === 'bonus' ? 'CHECK' : 'MISSING', clip === 'bonus' ? 'falls back to the win clip' : '');
		continue;
	}
	const fallback = clip === 'bonus' && has('character/win.webp');
	item('character', `${clip} clip (+ iPhone picture)`, has(webp) || fallback ? 'OK' : 'MISSING', has(webp) ? '' : fallback ? 'iPhones play the win picture' : 'no .webp: iPhones show a box');
}
const idleLength = seconds('character/idle.webm');
const reactionLengths = ['win', 'bigwin', 'bonus', 'letdown'].filter((c) => has(`character/${c}.webm`)).map((c) => seconds(`character/${c}.webm`));
const clipMs = game.character?.clipMs ?? 5150;
const longest = Math.max(...reactionLengths) * 1000;
item('character', 'iPhone clip length matches character.clipMs', Math.abs(longest - clipMs) < 400 ? 'OK' : 'CHECK', `clips ${Math.round(longest)} ms, clipMs ${clipMs}${game.character?.clipMs ? '' : ' (default)'}`);
item('character', 'idle clip loops (5-8 s)', idleLength >= 4.5 && idleLength <= 8.5 ? 'OK' : 'CHECK', `${idleLength.toFixed(2)} s`);
item('character', 'poster (first frame of idle)', ok(has('character/poster.png')));

// --- the symbols ---
const live = game.liveSymbols?.clips ?? {};
const deadSymbols = symbols.filter((s) => !(live[s] && has(`symbols/live/${s}.webp`)));
item('symbols', 'living symbols: every symbol plays its own win clip', deadSymbols.length ? 'MISSING' : 'OK', deadSymbols.length ? `no clip: ${deadSymbols.join(' ')}` : `${symbols.length} symbols`);
const noIdle = symbols.filter((s) => !game.idle?.[s]);
item('symbols', 'every symbol has its resting move (idle)', noIdle.length ? 'MISSING' : 'OK', noIdle.join(' '));
const flat = symbols.filter((s) => !painted(`symbols/${s}.png`, 40_000));
item('symbols', 'symbols painted (not placeholders)', flat.length ? 'MISSING' : 'OK', flat.join(' '));
item('symbols', 'high symbols out-rank the lows (plates, or art that does)', game.plates ? 'OK' : 'CHECK', game.plates ? '' : 'no plates: check the highs read as worth more');

// --- the board and scene ---
item('board', 'painted reel frame, its window cut (frameArt)', ok(game.frameArt && painted('frame/reels.png', 200_000)));
item('board', 'symbols clear the frame corners (symbolScale / frameOnTop)', game.symbolScale || game.frameOnTop ? 'OK' : 'CHECK', 'look at a phone screenshot');
item('board', 'scene life (ambient: drifting pieces, rays, lights)', ok(game.ambient || game.life));
item('board', 'bonus scene painted', ok(painted('backgrounds/bonus.jpg', 300_000)));

// --- wins and the bonus ---
const tiers = ['nice', 'amazing', 'epic', 'mega', 'insane', 'max'];
const flatBanners = tiers.filter((t) => !painted(`banners/${t}.png`, 150_000));
item('wins', 'six painted win banners', flatBanners.length ? 'MISSING' : 'OK', flatBanners.join(' '));
item('wins', 'win numbers in the game\'s own face (winFont)', ok(game.winFont), game.winFont ?? '');
item('bonus', 'themed slow-spin tease', game.tease?.style ? 'OK' : 'CHECK', game.tease?.style ?? 'the default glow');
item('bonus', 'themed bonus opening (bonusStart)', game.bonusStart?.style ? 'OK' : 'CHECK', game.bonusStart?.style ?? 'the default start card');
const cards = Array.from({ length: 9 }, (_, i) => `cards/feature-${i + 1}.jpg`);
item('bonus', 'nine painted feature cards', cards.every((c) => painted(c, 50_000)) ? 'OK' : 'MISSING');
item('controls', 'themed control bar and buy coin (hud)', game.hud?.skin ? 'OK' : 'CHECK', game.hud?.skin ?? 'the plain bar');

// --- sound ---
item('sound', 'game sound wired (LLMdB pack, game.audio)', ok(has('audio/music-base.mp3') && has('audio/music-bonus.mp3')));

const width = Math.max(...rows.map((r) => r.name.length));
let area = '';
for (const r of rows) {
	if (r.area !== area) console.log(`\n${(area = r.area).toUpperCase()}`);
	console.log(`  ${r.state.padEnd(8)} ${r.name.padEnd(width)}  ${r.note}`);
}
const missing = rows.filter((r) => r.state === 'MISSING').length;
const check = rows.filter((r) => r.state === 'CHECK').length;
console.log(`\n${id}: ${rows.length - missing - check} OK, ${missing} MISSING, ${check} CHECK (against Goat of Valhalla)`);
process.exit(missing || check ? 1 : 0);
