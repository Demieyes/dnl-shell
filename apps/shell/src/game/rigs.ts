// Live rigs (game.rigs; LLM2D): a symbol is a skeleton that moves at the screen's own rate, not a strip of pictures. Files: assets/rigs/<id>.l2db,
// .atlas and its page. A husband has his own face: W with `who` is drawn by the rig W<who>.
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
export const rigFor = (raw: RawSymbol) => !stateGame.rigsReady ? undefined : loaded.get(raw.who ? `${raw.name}${raw.who}` : raw.name) ?? (raw.name === 'W' ? loaded.get('W1') : undefined);
