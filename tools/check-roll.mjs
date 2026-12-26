// Do turning reels (board.roll) always stop on the round's own symbols, however slow the device? (DNL, 26 Dec 2026: Gear
// Jammer in Engine's hidden pane showed a wrench where the round had a bonus symbol: one slow frame moved a column 3 rows.)
// Runs the shell's own `turn` from 8 to 144 frames a second.   node tools/check-roll.mjs
import fs from 'node:fs';
const source = fs.readFileSync(new URL('../apps/shell/src/game/stateTumble.svelte.ts', import.meta.url), 'utf8');
const from = source.indexOf('const turn = ');
const code = source.slice(from, source.indexOf('let turning = 0;', from)).replace(/\(roll: Roll, rows: number\)(: boolean)?/, '(roll, rows)');
const SYMBOL_SIZE = 120, numRows = 5, cellY = (row) => (row - 0.5) * SYMBOL_SIZE, filler = () => ({ name: 'F' });
const turn = new Function('SYMBOL_SIZE', 'numRows', 'cellY', 'filler', `${code}; return turn;`)(SYMBOL_SIZE, numRows, cellY, filler);
let [bad, runs] = [0, 0];
for (const pace of [1, 0.62])
	for (let fps = 8; fps <= 144; fps += 1)
		for (let k = 0; k < 200; k += 1) {
			const roll = { cells: Array.from({ length: 6 }, (_, row) => ({ y: cellY(row), symbol: { name: 'F' } })), left: null, placed: [] };
			const rows = () => Math.min(90, (1000 / fps) * (0.7 + Math.random() * 0.6)) / (40 * pace);
			for (let i = 0; i < 3 + Math.random() * 9; i += 1) turn(roll, rows());
			roll.left = ['5', '4', '3', '2', '1'].map((name) => ({ name }));
			for (let guard = 0; guard < 500 && !turn(roll, rows()); guard += 1);
			runs += 1;
			if (roll.placed.map((cell) => cell.symbol.name).join('') !== '54321') bad += 1;
		}
console.log(`${bad ? 'FAIL' : 'PASS'}  ${runs} landings, ${bad} on the wrong symbols`);
process.exit(bad ? 1 : 0);
