// Dice Dad: rig from draw.py's hand-drawn layers.    npx tsx subjects/dad/build.ts
import { mkdirSync, writeFileSync } from 'node:fs'; import { join } from 'node:path';
import { Clip } from '../../src/author/clip.ts'; import { outlineMesh } from '../../src/mesh/mesh.ts'; import { RigBuilder } from '../../src/rigbuild/assemble.ts';
import { composite, readLayers, type Layer } from '../../src/rigbuild/layers.ts'; import { fromL2dJson } from '../../runtime/format/json.ts'; import { dadClips } from './clips.ts';
const HERE = import.meta.dirname, art = readLayers(join(HERE, 'layers')), L = (n: string) => art.layers.find((l) => l.name === n)!;
const OX = 60, OY = 120, rig = new RigBuilder('dad', art, [460 + OX, 1490 + OY]);
const B = (name: string, parent: string | null, x: number, y: number, inherit?: string) => rig.bone({ name, parent, at: [x + OX, y + OY], ...(inherit ? { inherit } : {}) });
B('root', null, 460, 1490); B('foot_l', 'root', 215, 1470); B('foot_r', 'root', 700, 1470); B('hip', 'root', 470, 1080);
B('chest', 'hip', 475, 960); B('belly', 'chest', 580, 900); B('tail_r', 'chest', 720, 760); B('tail_l', 'chest', 360, 860);
B('head', 'chest', 450, 575, 'noScale'); B('face', 'head', 382, 420);
B('shoulder_r', 'chest', 622, 640); B('elbow_r', 'shoulder_r', 764, 650); B('hand_r', 'elbow_r', 812, 505); B('egg', 'hand_r', 846, 340); B('sparks', 'hand_r', 846, 220);
B('shoulder_l', 'chest', 262, 630); B('elbow_l', 'shoulder_l', 60, 890); B('hen', 'elbow_l', 290, 950); B('hen_head', 'hen', 290, 775); B('comb', 'hen_head', 268, 680); B('hen_tail', 'hen', 195, 850); B('hen_wing', 'hen', 262, 800);
type W = Record<string, number>; const ss = (v: number, a: number, b: number) => { const t = Math.min(1, Math.max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
const near = (x: number, y: number, cx: number, cy: number, rx: number, ry: number) => 1 - ss(Math.hypot((x - cx) / rx, (y - cy) / ry), 0, 1);
const give = (w: W, bone: string, k: number) => { for (const b in w) w[b] *= 1 - k; w[bone] = (w[bone] ?? 0) + k; };
function skin(l: Layer, map: (x: number, y: number) => W, budget: number, extra: object = {}) {
	const m = outlineMesh(l.image, { budget }), vb: number[] = [], vv: number[] = [];
	for (const [px, py] of m.points) { const x = px + l.x, y = py + l.y, e = Object.entries(map(x - OX, y - OY)).filter(([, k]) => k > 0.004).sort((a, b) => b[1] - a[1]).slice(0, 5), sum = e.reduce((s, [, k]) => s + k, 0); vb.push(e.length);
		for (const [b, k] of e) { const at = rig.boneAt(b).at; vb.push(rig.bones.findIndex((o) => o.name === b)); vv.push(x - at[0], -(y - at[1]), k / sum); } }
	rig.images.push({ name: l.name, image: l.image, noTrim: true });
	(rig as any).addSlot(l.name, 'root', l.name, { type: 'mesh', vertexCount: m.points.length, bones: vb, vertices: vv, uvs: m.uvs, triangles: m.triangles, hull: m.hull, width: l.image.width, height: l.image.height, path: l.name }, extra);
}
const trunk = (x: number, y: number): W => { const c = ss(-y, -1040, -880); return { chest: c, hip: 1 - c }; };
const leg = (side: 'l' | 'r') => (_: number, y: number): W => { const f = ss(y, 1120, 1330); return { [`foot_${side}`]: f, hip: 1 - f }; };
const MAP: Record<string, [(x: number, y: number) => W, number]> = {
	leg_l: [leg('l'), 90], leg_r: [leg('r'), 90],
	shorts: [(x, y) => { const w: W = { hip: 1 }, k = 0.72 * ss(y, 1060, 1262), r = ss(x, 430, 500); give(w, 'foot_r', k * r); give(w, 'foot_l', k * (1 - r) / Math.max(1 - k * r, 0.01)); return w; }, 160],
	back: [trunk, 60],
	belly: [(x, y) => { const w = trunk(x, y); give(w, 'belly', 0.85 * near(x, y, 590, 900, 210, 190)); return w; }, 200],
	front_r: [(x, y) => { const w = trunk(x, y); give(w, 'tail_r', 0.92 * ss(y, 740, 940)); give(w, 'shoulder_r', 0.35 * near(x, y, 670, 640, 70, 90)); return w; }, 120],
	front_l: [(x, y) => { const w = trunk(x, y); give(w, 'tail_l', 0.8 * ss(y, 860, 1040)); return w; }, 160],
	sleeve_r: [(x) => { const k = ss(x, 596, 690); return { chest: 1 - k, shoulder_r: k }; }, 90], cuff_r: [() => ({ shoulder_r: 1 }), 50],
	palm: [() => ({ hand_r: 1 }), 30], egg: [() => ({ egg: 1 }), 40], fingers_r: [() => ({ hand_r: 1 }), 50], sparks: [() => ({ sparks: 1 }), 30],
	arm_r: [(x, y) => { const d = (x - 764) * 0.31 + (y - 650) * -0.95, h = ss(d, 120, 175), e = ss(d, -40, 30); return { shoulder_r: 1 - e, elbow_r: e * (1 - h), hand_r: e * h }; }, 130],
	sleeve_l: [(x) => { const k = ss(-x, -330, -215); return { chest: 1 - k, shoulder_l: k }; }, 90],
	arm_l: [(x, y) => { const e = ss(y, 810, 950); return { shoulder_l: 1 - e, elbow_l: e }; }, 120], hand_l: [(x, y) => { const e = ss(y, 810, 950); return { shoulder_l: 1 - e, elbow_l: e }; }, 80],
	hen_tail: [(x) => { const k = ss(-x, -200, -140); return { hen: 1 - k, hen_tail: k }; }, 60], hen_far: [() => ({ hen: 1 }), 30],
	hen: [(x, y) => { const k = ss(-y, -830, -735); return { hen: 1 - k, hen_head: k }; }, 130], hen_head: [(x, y) => { const w: W = { hen_head: 1 }; give(w, 'comb', 0.9 * ss(-y, -684, -630)); return w; }, 100], hen_wow: [() => ({ hen_head: 1 }), 50], hen_wing: [() => ({ hen_wing: 1 }), 60],
	head: [() => ({ head: 1 }), 120],
};
for (const l of art.layers) { const m = MAP[l.name] ?? [() => ({ face: 1 }), 50]; skin(l, m[0], m[1], l.hidden ? { color: [1, 1, 1, 0] } : {}); }
const A = dadClips(fromL2dJson(rig.doc([]))), out = join(HERE, 'out/rig'); mkdirSync(out, { recursive: true });
composite({ ...art, layers: art.layers.filter((l) => !l.hidden) }).write(join(out, 'source.png'));
console.log(rig.write(out, [new Clip('static', 0), ...A.map((a) => a.clip)]).summary);
writeFileSync(join(out, 'clips.json'), JSON.stringify(A.map((a) => ({ name: a.name, brief: a.brief, beats: a.beats, snaps: [...a.snaps], folds: [...a.folds] })), null, 1));
