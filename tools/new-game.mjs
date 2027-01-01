// Starts a new DNL game from the studio's standing choices, so it runs on day one.
//
//   node tools/new-game.mjs <game-id> "<Game Title>"                     5x4, 1,024 ways (from Vampire Husband)
//   node tools/new-game.mjs <game-id> "<Game Title>" --template scatter  6x5, 8+ anywhere pays, tumbles, multiplier
//                                                                        bombs, super bonus symbols (from Sample Scatter)
//   e.g. node tools/new-game.mjs voodoo-king "Voodoo King"
//
// What it makes:
//   games/<id>/game.js      the game definition, copied from Vampire Husband with the name changed.
//                           Every themed line in it (features, rules, bonus names) is a stand-in to rewrite.
//   games/<id>/BRIEF.md     the questions Dylan answers for this game (docs/NEW-GAME-BRIEF.md)
//   games/<id>/math, dev-books   Vampire Husband's maths as a stand-in, so the shell plays at once
//   games/<id>/assets       the studio's shared files (DNL intro film and logo, painted numbers,
//                           the approved sound effects) plus a labelled placeholder in every other picture slot
//   maths/<id>/             Vampire Husband's Math SDK game, renamed: the starting point for this game's maths
//
// Nothing here is final art, final sound or final maths. docs/PLAYBOOK.md says what replaces what, in order.
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';

import { root } from './lib.mjs';

const args = process.argv.slice(2);
const template = args.includes('--template') ? args[args.indexOf('--template') + 1] : 'ways';
const [id, title] = args.filter((arg, i) => !arg.startsWith('--') && args[i - 1] !== '--template');
const TEMPLATES = { ways: { source: 'vampire-husband', title: 'Vampire Husband' }, scatter: { source: 'sample-scatter', title: 'Sample Scatter' } };
if (!TEMPLATES[template]) {
	console.error(`unknown template "${template}": use ${Object.keys(TEMPLATES).join(' or ')}`);
	process.exit(1);
}
if (!id || !title || !/^[a-z][a-z0-9]*(-[a-z0-9]+)*$/.test(id)) {
	console.error('usage: node tools/new-game.mjs <game-id in-lower-case-with-dashes> "<Game Title>"');
	process.exit(1);
}
const SOURCE = TEMPLATES[template].source;
const SOURCE_TITLE = TEMPLATES[template].title;
const from = path.join(root, 'games', SOURCE);
const to = path.join(root, 'games', id);
const mathsFrom = path.join(root, 'maths', SOURCE);
const mathsTo = path.join(root, 'maths', id);
if (fs.existsSync(to) || fs.existsSync(mathsTo)) {
	console.error(`games/${id} or maths/${id} already exists. Nothing was changed.`);
	process.exit(1);
}
const sdkId = (name) => `dnl_${name.replaceAll('-', '_')}`;
const copy = (a, b) => fs.cpSync(a, b, { recursive: true });

// 1. the definition
fs.mkdirSync(path.join(to, 'assets'), { recursive: true });
let definition = fs.readFileSync(path.join(from, 'game.js'), 'utf8');
if (template === 'scatter') definition = definition
	.replace(/^\/\/ Sample Scatter on the DNL shell:.*\n/, `// ${title} on the DNL shell, started from the scatter template (Sample Scatter) by tools/new-game.mjs.\n`)
	.replace(`id: '${SOURCE}'`, `id: '${id}'`)
	.replace(`title: '${SOURCE_TITLE}'`, `title: ${JSON.stringify(title).replaceAll('"', "'")}`)
	.replace(/version: '[^']*'/, "version: '0.1.0'")
	.replace(`maths/${SOURCE}`, `maths/${id}`);
else definition = definition
	.replace(/^\/\/ Vampire Husband on the DNL shell\.[\s\S]*?(?=\n\/\*\* @type)/, `// ${title} on the DNL shell.\n//\n// STAND-IN: started by tools/new-game.mjs from Vampire Husband. The id, title and version are this\n// game's; every feature name, rule, bonus name and tier line below still describes Vampire Husband\n// and its maths. Rewrite them as BRIEF.md is answered and the maths in maths/${id} is built.\n`)
	.replace(`id: '${SOURCE}'`, `id: '${id}'`)
	.replace("title: 'Vampire Husband'", `title: ${JSON.stringify(title).replaceAll('"', "'")}`)
	.replace(/version: '[^']*'/, "version: '0.1.0'")
	// every new game opens the way Goat of Valhalla does (studio standard since 15 Dec 2026): one full-scene title
	// screen, then an animated entrance. Pick the entrance that fits the theme: 'storm' (the board drops out of a
	// lightning sky) or 'rise' (it comes up out of the sea with a cannon shot). The skip button sits aside.
	.replace("\tcharacter: { side: 'right' },", "\tcharacter: { side: 'right', scale: 0.88, canvas: [900, 1600], portrait: true },\n\t// the Goat intro: a full-scene title screen, then the entrance (storm: from the sky; rise: from the sea)\n\ttitleScreen: {},\n\tentrance: { style: 'storm' },\n\thud: { skipAside: true },\n\t// the painting moves (docs/STUDIO-RULES.md rule 26): source/scene-life.json -> tools/make-scene-life.py; say here where the water starts and the lights hang\n\tsceneLife: { title: true, wide: { glow: true, drift: true }, tall: { glow: true, drift: true }, bonusWide: { glow: true, drift: true, flies: 10 }, bonusTall: { glow: true, drift: true, flies: 8 } },");
// each symbol's own move when it wins (game/react.ts): stand-ins, picked again once the symbols are drawn
if (!/\n\treact: /.test(definition)) definition = definition.replace(/\n\tidle: /, "\n\t// STAND-IN: how each symbol moves when it wins (apps/shell/src/game/react.ts); pick what suits the art\n\treact: { H1: 'nod', H2: 'pop', H3: 'hop', H4: 'swing', L1: 'flip', L2: 'roll', L3: 'hop', L4: 'swing', L5: 'pop', W: 'flare', S: 'jump' },\n\tidle: ");
fs.writeFileSync(path.join(to, 'game.js'), definition);
fs.mkdirSync(path.join(to, 'source'), { recursive: true });
fs.writeFileSync(path.join(to, 'source', 'scene-life.json'), '{\n "base": {"sky_to": 0.5, "still": [], "glow": []},\n "base.portrait": {"sky_to": 0.5, "still": [], "glow": []},\n "bonus": {"sky_to": 0.5, "still": [], "glow": []},\n "bonus.portrait": {"sky_to": 0.5, "still": [], "glow": []}\n}\n');
fs.copyFileSync(path.join(root, 'docs', 'NEW-GAME-BRIEF.md'), path.join(to, 'BRIEF.md'));

// 2. stand-in maths so the shell plays
copy(path.join(from, 'math'), path.join(to, 'math'));
copy(path.join(from, 'dev-books'), path.join(to, 'dev-books'));

// 3. the studio's shared files: the same in every game
const SHARED = [
	'titles/studio.png', 'titles/studio-intro.mp4', 'ui/dnl-mark.png', 'ui/digits.png',
	'audio/sfx-reelstop.mp3', 'audio/sfx-win.mp3', 'audio/sfx-click.mp3', 'audio/sfx-confirm.mp3',
	'audio/sfx-bonusland.mp3', 'audio/sfx-wildland.mp3', 'audio/sfx-bonustrigger.mp3', 'audio/sfx-transition.mp3',
	'audio/stinger-bigwin.mp3', 'audio/stinger-maxwin.mp3',
];
const shared = [];
for (const file of SHARED) {
	const source = path.join(from, 'assets', file);
	if (!fs.existsSync(source)) continue;
	fs.mkdirSync(path.dirname(path.join(to, 'assets', file)), { recursive: true });
	fs.copyFileSync(source, path.join(to, 'assets', file));
	shared.push(file);
}

// 4. a labelled placeholder in every other picture slot
const made = spawnSync('node', [path.join(root, 'tools', 'make-placeholders.mjs'), id], { cwd: root, encoding: 'utf8' });
if (made.status !== 0) console.error(`Placeholders were not made:\n${made.stderr}`);

// 5. the Math SDK game, renamed
copy(mathsFrom, mathsTo);
for (const file of fs.readdirSync(mathsTo)) {
	const full = path.join(mathsTo, file);
	if (!fs.statSync(full).isFile() || !/\.(py|sh|md)$/.test(file)) continue;
	fs.writeFileSync(full, fs.readFileSync(full, 'utf8').replaceAll(sdkId(SOURCE), sdkId(id)).replaceAll(SOURCE_TITLE, title));
}

console.log(`Made games/${id} and maths/${id}.
Shared studio files copied: ${shared.length}. Music is not copied: each game gets its own.
Run it:      DNL_GAME=${id} pnpm dev
Check slots: node tools/validate-assets.mjs ${id}
Check art:   python3 tools/check-art.py ${id}   (nothing is packed until this passes)
Next:        answer games/${id}/BRIEF.md, then follow docs/PLAYBOOK.md from step 2.`);
