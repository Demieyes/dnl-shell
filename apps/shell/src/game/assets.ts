// Turns the manifest slots into URLs. The game's asset folder is served next to
// index.html, so every URL is relative and the build works from any folder.
import { files, renamed, phone } from 'virtual:dnl-assets';
import { buildManifest, type Slot } from '$manifest';

import { game, symbolIds, numRows } from './gameConfig';

const present = new Set(files);

export const manifest: Slot[] = buildManifest({
	symbolIds,
	featureSlots: game.features.map((feature) => feature.slot),
	rows: numRows,
});

const slotById = new Map(manifest.map((slot) => [slot.id, slot]));

// Phones get the half-size copies when the art pipeline has exported them.
const useMobile =
	typeof window !== 'undefined' && Math.min(window.innerWidth, window.innerHeight) <= 480;

const baseUrl = () => (typeof document === 'undefined' ? '/' : document.baseURI);

/** where a file of the asset folder really is: a build has smaller copies, some under a new name */
const url = (path: string) => new URL((useMobile && phone[path]) || renamed[path] || path, baseUrl()).href;

/** True when the slot's file is in the game's asset folder. */
export const hasAsset = (id: string) => {
	const slot = slotById.get(id);
	return Boolean(slot && present.has(slot.path));
};

/** URL of a slot's file, or undefined when the slot is empty. */
export const assetUrl = (id: string) => {
	const slot = slotById.get(id);
	if (!slot || !present.has(slot.path)) return undefined;
	const path =
		useMobile && slot.mobile && present.has(`mobile/${slot.path}`) ? `mobile/${slot.path}` : slot.path;
	return url(path);
};

/** A file in the game's asset folder that no slot names (a bonus outfit's clips), or undefined when it is not there. */
export const fileUrl = (path: string) => (present.has(path) ? url(path) : undefined);

export const missingRequired = manifest.filter((slot) => slot.required && !present.has(slot.path) && !present.has(slot.path.replace('cards/feature-', 'cards/deck-')));

const pixiSlots = manifest.filter(
	(slot) => (slot.id.startsWith('symbol.') || slot.id.startsWith('frame.')) && present.has(slot.path),
);

/** Assets drawn on the Pixi canvas: symbols and the reel frame. Everything else is HTML. */
export const pixiAssets = Object.fromEntries(
	pixiSlots.map((slot) => [slot.id, { type: 'sprite' as const, src: assetUrl(slot.id)!, preload: false }]),
);

// Loading in two parts (DNL, Dec 2026: a phone fetched 22 MB before the first spin). Before the title screen: only what
// it and the first spin show. The rest comes quietly behind the title screen (shell/preload.ts), in the order it is needed.
const upright = typeof window !== 'undefined' && window.innerHeight > window.innerWidth;
const FIRST = [upright ? 'background.base.portrait' : 'background.base', 'title.logo', 'title.studio', 'character.poster'];
const LATER = [upright ? 'background.bonus.portrait' : 'background.bonus', 'decor.', 'banner.', 'card.', 'title.', 'background.'];
const htmlSlots = manifest.filter((slot) => slot.kind === 'image' && !slot.id.startsWith('symbol.') && !slot.id.startsWith('frame.'));
const urls = (slots: Slot[]) => slots.map((slot) => assetUrl(slot.id)).filter((found): found is string => Boolean(found));
const isFirst = (slot: Slot) => FIRST.includes(slot.id) || slot.id.startsWith('ui.');
const rank = (id: string) => {
	const at = LATER.findIndex((start) => id.startsWith(start));
	return at < 0 ? LATER.length : at;
};

// a computer is not turned on its side: it leaves the upright scenes alone (one is fetched on the spot if its window is made tall)
const turns = typeof navigator === 'undefined' || navigator.maxTouchPoints > 0;
const wanted = (slot: Slot) => turns || !slot.id.startsWith('background.') || slot.id.endsWith('.portrait') === upright;

/** Images the HTML layer needs before the title screen can show. */
export const htmlPreloadUrls = urls(htmlSlots.filter(isFirst));
/** Images fetched behind the title screen. (The scene for the other way of holding the phone comes last of all.) */
export const htmlLaterUrls = urls(htmlSlots.filter((slot) => !isFirst(slot) && wanted(slot)).sort((a, b) => rank(a.id) - rank(b.id)));
