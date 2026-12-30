// Bad Ink: the tattoo artist rigged from his one flat drawing (cut.py makes the layers, no paid split).
// His legs are crossed and planted, so they are one still piece ("stand") on the root and he moves from the hips up;
// the template's own leg split (at the hips' middle) cannot read crossed legs. Joints are measured on the picture.
//   npx tsx subjects/bad-ink/build.ts
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { Clip } from '../../src/author/clip.ts';
import { composite, readLayers } from '../../src/rigbuild/layers.ts';
import { bipedTemplate } from '../../templates/character_biped.ts';
import { artistClips, LIMIT, used } from './clips.ts';

const HERE = import.meta.dirname;
const all = readLayers(join(HERE, 'layers'));
const stand = all.layers.find((l) => l.name === 'stand')!;
const art = { ...all, layers: all.layers.filter((l) => l !== stand) };
const biped = bipedTemplate(art, {
	name: 'artist',
	caps: false, // cut.py already paints each part on under the part in front of it
	joints: {
		neck: [461, 504], hip: [456, 898],
		shoulder_l: [296, 518], elbow_l: [104, 732], wrist_l: [213, 843], hand_tip_l: [182, 1008],
		shoulder_r: [555, 540], elbow_r: [741, 696], wrist_r: [816, 492], hand_tip_r: [869, 379],
	},
});
biped.rig.region('stand', stand, 'root'); // legs and boots: planted, in front of the belly at the belt
const authored = artistClips(biped);
const clips = [new Clip('static', 0), ...authored.map((a) => a.clip)];
const out = join(HERE, 'out/rig');
mkdirSync(out, { recursive: true });
composite(all).write(join(out, 'source.png'));
const { summary } = biped.rig.write(out, clips);
writeFileSync(join(out, 'template.json'), JSON.stringify({ template: 'character', source: join(HERE, 'layers'), origin: biped.rig.origin, roles: biped.roles }, null, 1));
// each clip's brief, where LLM2D's character check (tools/charcheck.ts) looks for it to lint the clips
writeFileSync(join(out, 'clips.json'), JSON.stringify(authored.map((a) => ({ name: a.name, brief: a.brief, beats: a.beats, snaps: [...a.snaps], folds: [...a.folds] })), null, 1));
console.log(summary);
for (const r of biped.roles) console.log(`  ${r.role.padEnd(6)} ${r.layer} -> ${r.bone}`);
console.log('how far each joint goes from the drawn pose (degrees), against what a person can do:');
for (const [bone, [lo, hi]] of Object.entries(used)) console.log(`  ${bone.padEnd(11)} ${lo.toFixed(1).padStart(6)} to ${hi.toFixed(1).padStart(5)}   allowed ${LIMIT[bone][0]} to ${LIMIT[bone][1]}`);
