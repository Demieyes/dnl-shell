// The Widow: rig from cut.py's layers. Weights are written by hand as smooth maps of the picture (not solved), because they decide what is
// allowed to move: shoe and hem by the leg belong to the floor, the hips carry the cloth, the gown's two sides and the soft parts swing on their own.
//   npx tsx subjects/widow/build.ts
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { Clip } from '../../src/author/clip.ts';
import { outlineMesh } from '../../src/mesh/mesh.ts';
import { RigBuilder } from '../../src/rigbuild/assemble.ts';
import { composite, readLayers, type Layer } from '../../src/rigbuild/layers.ts';
import { fromL2dJson } from '../../runtime/format/json.ts';
import { widowClips, LIMIT, used } from './clips.ts';

const HERE = import.meta.dirname;
const art = readLayers(join(HERE, 'layers'));
const L = (n: string) => art.layers.find((l) => l.name === n)!;
const rig = new RigBuilder('widow', art, [560, 1570]);
const B = (name: string, parent: string | null, at: [number, number], inherit?: string) => rig.bone({ name, parent, at, ...(inherit ? { inherit } : {}) });
B('root', null, [560, 1570]);
B('hip', 'root', [600, 730]);
B('sk_l', 'hip', [450, 760]); B('sk_l2', 'sk_l', [350, 1120]);
B('sk_r', 'hip', [710, 800]); B('sk_r2', 'sk_r', [740, 1180]);
B('chest', 'hip', [595, 610]);
B('bust', 'chest', [640, 440]); B('pearls', 'chest', [668, 440]);
B('head', 'chest', [572, 372], 'noScale');
B('face', 'head', [600, 250]); B('hat', 'head', [480, 185]); B('hair_l', 'head', [470, 230]); B('hair_r', 'head', [655, 170]); B('ear', 'head', [513, 300]);
B('shoulder_l', 'chest', [470, 428]); B('elbow_l', 'shoulder_l', [392, 596]); B('hand_l', 'elbow_l', [264, 762]);
B('shoulder_r', 'chest', [690, 430]); B('elbow_r', 'shoulder_r', [786, 566]); B('hand_r', 'elbow_r', [868, 418]);

type W = Record<string, number>;
const ss = (v: number, a: number, b: number) => { const t = Math.min(1, Math.max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
const near = (x: number, y: number, cx: number, cy: number, rx: number, ry: number) => 1 - ss(Math.hypot((x - cx) / rx, (y - cy) / ry), 0, 1);
/** part of every weight handed to another bone */
const give = (w: W, bone: string, k: number) => { for (const b in w) w[b] *= 1 - k; w[bone] = (w[bone] ?? 0) + k; };
function skin(slot: string, l: Layer, map: (x: number, y: number) => W, budget: number, extra: object = {}) {
	const m = outlineMesh(l.image, { budget });
	const vb: number[] = [], vv: number[] = [];
	for (const [px, py] of m.points) {
		const x = px + l.x, y = py + l.y;
		const e = Object.entries(map(x, y)).filter(([, k]) => k > 0.004).sort((a, b) => b[1] - a[1]).slice(0, 6);
		const sum = e.reduce((s, [, k]) => s + k, 0);
		vb.push(e.length);
		for (const [b, k] of e) { const at = rig.boneAt(b).at; vb.push(rig.bones.findIndex((o) => o.name === b)); vv.push(x - at[0], -(y - at[1]), k / sum); }
	}
	rig.images.push({ name: slot, image: l.image, noTrim: true });
	(rig as any).addSlot(slot, 'root', slot, { type: 'mesh', vertexCount: m.points.length, bones: vb, vertices: vv, uvs: m.uvs, triangles: m.triangles, hull: m.hull, width: l.image.width, height: l.image.height, path: slot }, extra);
	console.log(`  ${slot}: ${m.points.length} points`);
}
const body = (x: number, y: number): W => {
	const floor = ss(y, 800, 1500), up = ss(-y, -745, -520);
	const w: W = { hip: (1 - floor) * (1 - up), root: floor * (1 - up), chest: up };
	const left = ss(-x, -560, -330) * ss(y, 740, 1150), right = ss(x, 690, 850) * ss(y, 780, 1250);
	const low = ss(y, 1000, 1420);
	if (left) { give(w, 'sk_l', left * (1 - low) * 0.9); give(w, 'sk_l2', left * low * 0.9); }
	if (right) { give(w, 'sk_r', right * (1 - low) * 0.9); give(w, 'sk_r2', right * low * 0.9); }
	give(w, 'bust', 0.8 * near(x, y, 622, 470, 110, 80));
	give(w, 'pearls', 0.85 * near(x, y, 668, 560, 34, 75));
	return w;
};
/** the face sits on its own bone, fading to the head at the hairline: it can turn a little inside the head */
const head = (x: number, y: number): W => {
	const w: W = { head: 1 };
	give(w, 'face', near(x, y, 597, 245, 118, 125) ** 0.6);
	give(w, 'hat', 0.95 * ss(-y, -262, -190) * ss(-x, -585, -520));
	give(w, 'hair_l', 0.9 * ss(-x, -500, -410) * ss(y, 245, 320));
	give(w, 'hair_r', 0.85 * ss(x, 640, 672) * ss(y, 170, 260));
	give(w, 'ear', 0.9 * near(x, y, 513, 330, 22, 40));
	return w;
};
/** along an arm: how far past a joint a point lies, measured on the line through it */
const past = (x: number, y: number, j: [number, number], d: [number, number], r: number) => ss(((x - j[0]) * d[0] + (y - j[1]) * d[1]) / Math.hypot(...d), -r, r);
const armL = (x: number, y: number): W => { const e = past(x, y, [392, 596], [-206, 334], 34), h = past(x, y, [264, 762], [-120, 160], 26); return { shoulder_l: 1 - e, elbow_l: e * (1 - h), hand_l: e * h }; };
const armR = (x: number, y: number): W => { const e = past(x, y, [786, 566], [178, -12], 34), h = past(x, y, [868, 418], [82, -148], 30); return { shoulder_r: 1 - e, elbow_r: e * (1 - h), hand_r: e * h }; };
skin('arm_r', L('arm_r'), armR, 150);
skin('body', L('body'), body, 620);
skin('arm_l', L('arm_l'), armL, 150);
skin('head', L('head'), head, 330);
for (const f of ['half', 'blink', 'wink', 'laugh', 'pout']) skin(f, L(f), head, 60, { color: [1, 1, 1, 0] });

const authored = widowClips(fromL2dJson(rig.doc([])));
const out = join(HERE, 'out/rig');
mkdirSync(out, { recursive: true });
composite({ ...art, layers: art.layers.filter((l) => !l.hidden) }).write(join(out, 'source.png'));
console.log(rig.write(out, [new Clip('static', 0), ...authored.map((a) => a.clip)]).summary);
writeFileSync(join(out, 'template.json'), JSON.stringify({ template: 'character', origin: rig.origin, roles: [] }, null, 1));
writeFileSync(join(out, 'clips.json'), JSON.stringify(authored.map((a) => ({ name: a.name, brief: a.brief, beats: a.beats, snaps: [...a.snaps], folds: [...a.folds] })), null, 1));
for (const [b, [lo, hi]] of Object.entries(used)) console.log(`  ${b.padEnd(11)} ${lo.toFixed(1).padStart(6)} to ${hi.toFixed(1).padStart(5)}   allowed ${LIMIT[b]}`);
