// Attach atlas regions to a skeleton's regions, meshes and sequences by image name.

import type { TextureAtlas } from './atlas';
import { EmitterAttachment, MeshAttachment, RegionAttachment } from './attachments';
import type { SkeletonData } from './data';

export interface BindReport {
	missing: string[];
}

export function bindAtlas(data: SkeletonData, atlas: TextureAtlas): BindReport {
	const missing = new Set<string>();
	for (const skin of data.skins) {
		for (const [, , att] of skin.entries()) {
			if (!(att instanceof RegionAttachment) && !(att instanceof MeshAttachment) && !(att instanceof EmitterAttachment)) continue;
			if (att.sequence) {
				const seq = att.sequence;
				for (let i = 0; i < seq.count; i++) {
					const name = seq.frameName(att.path, i);
					const r = atlas.find(name) ?? null;
					if (!r) missing.add(name);
					seq.regions[i] = r;
				}
			} else {
				const r = atlas.find(att.path) ?? null;
				if (!r) missing.add(att.path);
				att.region = r;
			}
		}
	}
	return { missing: [...missing].sort() };
}
