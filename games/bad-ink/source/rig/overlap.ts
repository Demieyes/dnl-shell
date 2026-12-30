// Bad Ink, our own probe (not part of LLM2D), for studio rule 19: "a hand, a prop or the head never passes behind a
// part it was drawn in front of".
//
//   npx tsx subjects/bad-ink/overlap.ts subjects/bad-ink/out/rig/artist.l2db [size, default 420]
//
// The machine fist is drawn beside his head and the mug beside his hip: in the picture they hide nothing and nothing
// hides them. In the rig each arm is a layer behind the body, the head and the legs, so if a move carries the fist
// into the face or the mug into the thigh, it slides behind them, which no person can do.
// For every frame of every clip this counts the pixels of each arm that a part in front hides, and compares with the
// rest pose (where only the shoulder is hidden). It prints the worst frame per clip and exits 1 past the allowance.
import { fitView, loadRig, setupSkeleton } from '../../src/see/soft.ts';
import { renderSlots } from '../../src/rigbuild/checks.ts';
import { Skeleton } from '../../runtime/core/skeleton.ts';

const [file, sizeArg] = process.argv.slice(2);
if (!file) throw new Error('usage: overlap.ts <rig.l2db> [size]');
const rig = loadRig(file);
const data = rig.data;
const view = fitView(data, +(sizeArg ?? 420), 0.2, undefined);
const ALLOW = Math.round(40 * (view.width / 420) ** 2); // more hidden than at rest, in pixels of a 420 px view
const slot = (part: string) => data.slots.map((s) => s.name).find((n) => n === part || n.endsWith('_' + part))!;
const PAIRS: [behind: string, front: string][] = [['arm_r', 'head'], ['arm_r', 'body'], ['arm_l', 'body'], ['arm_l', 'stand'], ['arm_l', 'head']];
const mask = (sk: Skeleton, part: string) => {
	const img = renderSlots(sk, rig.pages, view, (n) => n === slot(part));
	const m = new Uint8Array(img.width * img.height);
	for (let i = 0; i < m.length; i++) m[i] = img.data[i * 4 + 3] >= 128 ? 1 : 0;
	return m;
};
const hidden = (sk: Skeleton) => {
	const cache = new Map<string, Uint8Array>();
	const get = (p: string) => cache.get(p) ?? (cache.set(p, mask(sk, p)), cache.get(p)!);
	return PAIRS.map(([a, b]) => { const A = get(a), B = get(b); let n = 0; for (let i = 0; i < A.length; i++) n += A[i] & B[i]; return n; });
};
const rest = hidden(setupSkeleton(data));
console.log('hidden at rest: ' + PAIRS.map(([a, b], k) => `${a} behind ${b} ${rest[k]}`).join(', ') + ` px (allowance +${ALLOW})`);
let bad = 0;
for (const anim of data.animations) {
	if (!anim.duration) continue;
	const n = Math.round(anim.duration * 30);
	const sk = new Skeleton(data);
	const worst = PAIRS.map(() => ({ more: 0, frame: 0 }));
	let last = -1;
	for (let f = 0; f <= n; f++) {
		sk.setToSetupPose();
		anim.apply(sk, last, f / 30, false, null, 1);
		sk.updateWorldTransform(f === 0 ? 'reset' : 'update');
		sk.update(1 / 30);
		last = f / 30;
		hidden(sk).forEach((v, k) => { if (v - rest[k] > worst[k].more) worst[k] = { more: v - rest[k], frame: f }; });
	}
	const over = worst.some((w) => w.more > ALLOW);
	if (over) bad++;
	console.log(`${anim.name.padEnd(10)} ` + PAIRS.map(([a, b], k) => `${a}>${b} +${worst[k].more}${worst[k].more ? ' (f' + worst[k].frame + ')' : ''}${worst[k].more > ALLOW ? ' OVER' : ''}`).join('   '));
}
console.log(bad ? `${bad} clip(s) carry an arm behind a part it was drawn clear of` : 'no clip carries an arm behind a part it was drawn clear of');
process.exit(bad ? 1 : 0);
