// Bad Ink, our own probe (not part of LLM2D): are the "gaps" that LLM2D's bend test counts new holes, or the drawing's
// own see-through gaps that moved with him?
//
//   npx tsx subjects/bad-ink/holecheck.ts subjects/bad-ink/out/rig/artist.l2db <out dir> [size, default 420]
//
// Why: the bend test counts a pixel as torn when it is an enclosed see-through hole in the pose and was covered by art
// at rest. That is right at a joint. But this drawing has see-through gaps of its own (between the hanging hair, the
// neck and the shoulder; between the crossed legs), and when the whole upper body leans they travel across pixels
// that were covered at rest, so the test counts them although nothing opened.
// This probe lists every enclosed hole at rest and at each of the bend test's poses, pairs them by size, and names
// as torn only holes that have no partner at rest and lie where there was art at rest. It writes one picture per flagged pose with the counted pixels in pink.
// It replaces no check: it is evidence to read next to the bend test, and the pictures still have to be looked at.
import { join } from 'node:path';
import { mkdirSync } from 'node:fs';
import { fitView, loadRig, setupSkeleton } from '../../src/see/soft.ts';
import { poseFails, renderSlots, silhouetteHoles } from '../../src/rigbuild/checks.ts';
import { characterBendTest } from '../../templates/character_kit.ts';

const [file, out, sizeArg] = process.argv.slice(2);
if (!file || !out) throw new Error('usage: holecheck.ts <rig.l2db> <out dir> [size]');
mkdirSync(out, { recursive: true });
const rig = loadRig(file);
const view = fitView(rig.data, +(sizeArg ?? 420), 0.2, undefined);
const MIN = 6; // holes smaller than this many pixels are specks between outline pixels

function holesOf(mask: Uint8Array, W: number): number[][] {
	const seen = new Uint8Array(mask.length);
	const out: number[][] = [];
	for (let s = 0; s < mask.length; s++) {
		if (!mask[s] || seen[s]) continue;
		const list = [s];
		seen[s] = 1;
		for (let k = 0; k < list.length; k++) {
			const i = list[k];
			const x = i % W;
			for (const j of [x > 0 ? i - 1 : -1, x < W - 1 ? i + 1 : -1, i - W, i + W])
				if (j >= 0 && j < mask.length && mask[j] && !seen[j]) { seen[j] = 1; list.push(j); }
		}
		if (list.length >= MIN) out.push(list);
	}
	return out.sort((a, b) => b.length - a.length);
}

const restImg = renderSlots(setupSkeleton(rig.data), rig.pages, view);
const rest = holesOf(silhouetteHoles(restImg), restImg.width).map((h) => h.length);
// the bend test allows 30 px at its own view size (420); the same share of the picture at another size
const ALLOW = Math.round(30 * (restImg.width / 420) ** 2);
console.log(`at rest: ${rest.length} see-through gaps of the drawing's own, sizes ${rest.join(', ')} px (view ${restImg.width} px, allowance ${ALLOW} px)`);
const bt = characterBendTest(rig.data, rig.pages, view, () => true);
let torn = 0;
for (const r of bt.reports) {
	const posed = holesOf(silhouetteHoles(r.image), r.image.width);
	// pair each hole of the pose with the nearest-sized unused hole at rest (half to double its size)
	const free = [...rest];
	const tears: number[] = [];
	const closed: number[] = [];
	for (const h of posed) {
		const p = h.length;
		let best = -1;
		for (let k = 0; k < free.length; k++) if (free[k] >= p * 0.5 && free[k] <= p * 2 && (best < 0 || Math.abs(free[k] - p) < Math.abs(free[best] - p))) best = k;
		if (best >= 0) { free.splice(best, 1); continue; }
		// no partner at rest. A tear is a hole where there was art; background that a limb closes off is not
		// (the bend test's own rule: at least nine tenths of it was covered at rest).
		const covered = h.filter((i) => restImg.data[i * 4 + 3] >= 128).length;
		(covered >= p * 0.9 ? tears : closed).push(p);
	}
	const bad = tears.reduce((a, b) => a + b, 0) > ALLOW;
	if (bad) torn++;
	const name = `${r.bone} ${r.degrees > 0 ? '+' : ''}${r.degrees.toFixed(1)}`;
	console.log(`${name.padEnd(17)} bend test ${String(r.gapPixels).padStart(4)} px${poseFails(r) ? ' FAIL' : '     '}  gaps: ${posed.map((h) => h.length).join(', ') || 'none'}  torn open: ${tears.join(', ') || 'none'}${bad ? ' TEAR' : ''}  closed off by a limb: ${closed.join(', ') || 'none'}`);
	if (r.gapPixels > 0) {
		const img = r.image;
		for (let i = 0; i < r.gapMask.length; i++) if (r.gapMask[i]) { img.data[i * 4] = 255; img.data[i * 4 + 1] = 0; img.data[i * 4 + 2] = 255; img.data[i * 4 + 3] = 255; }
		img.write(join(out, `${r.bone}_${r.degrees.toFixed(1)}.png`));
	}
}
restImg.write(join(out, 'rest.png'));
console.log(torn ? `${torn} pose(s) where a hole opened in the art` : 'no pose opens a hole in the art: every gap is one the drawing has at rest, or background a limb closes off');
process.exit(torn ? 1 : 0);
