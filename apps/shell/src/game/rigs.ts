// Live rigs (game.rigs; LLM2D): a symbol is a skeleton that moves at the screen's own rate, not a strip of pictures. Files: assets/rigs/<id>.l2db,
// .atlas and its page.
import { bindAtlas } from '../l2d/runtime/core/bind';
import type { SkeletonData } from '../l2d/runtime/core/data';
import { fetchSkeleton } from '../l2d/runtime/format/load';
import { loadAtlas } from '../l2d/runtime/pixi/load';
import { fileUrl } from './assets';
import { game } from './gameConfig';
import type { RawSymbol } from './gameConfig';
import { stateGame } from './stateGame.svelte';

const loaded = new Map<string, SkeletonData>();
export const loadRig = async (id: string): Promise<SkeletonData | undefined> => {
	const file = fileUrl(`rigs/${id}.l2db`);
	const atlas = fileUrl(`rigs/${id}.atlas`);
	if (!file || !atlas) return undefined;
	const data = await fetchSkeleton(file);
	bindAtlas(data, (await loadAtlas(atlas)) as never);
	return data;
};
/** every symbol's rig, before the title screen: the first board is already alive */
export const preloadRigs = async () => {
	await Promise.all((game.rigs?.symbols ?? []).map((id) => loadRig(id).then((data) => data && loaded.set(id, data)).catch((error) => console.warn('rig', id, error))));
	stateGame.rigsReady = true;
};
export const rigFor = (raw: RawSymbol) => !stateGame.rigsReady ? undefined : loaded.get(raw.name);

/** One face is never half another: as one clip runs into the next the eyes and mouths are swapped, not faded through each other. */
export const wholeFaces = (view: { state: { apply: (skeleton: never) => unknown }; skeleton: { slots: { data: { name: string }; color: Float32Array }[] } }) => {
	const faces = view.skeleton.slots.filter((slot) => /^(eyes|mouth)_|_wow$/.test(slot.data.name));
	const apply = view.state.apply.bind(view.state);
	view.state.apply = (skeleton) => {
		const done = apply(skeleton);
		for (const slot of faces) slot.color[3] = slot.color[3] >= 0.5 ? 1 : 0;
		return done;
	};
};
