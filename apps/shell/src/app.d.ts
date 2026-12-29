declare module 'virtual:dnl-assets' {
	export const gameId: string;
	export const studioName: string;
	export const files: string[];
	/** pictures a build renamed (.png, .jpg -> .webp) and the smaller copies phones get (tools/shrink-assets.mjs) */
	export const renamed: Record<string, string>;
	export const phone: Record<string, string>;
}

declare module '$manifest' {
	export type Slot = {
		id: string;
		path: string;
		kind: 'image' | 'video' | 'audio';
		size?: [number, number];
		required: boolean;
		mobile?: boolean;
		use: string;
	};
	export const SYMBOL_IDS: string[];
	export const WIN_TIERS: string[];
	export const buildManifest: (game: { symbolIds: string[]; featureSlots: number[]; rows?: number }) => Slot[];
}

declare module '$game' {
	const game: import('./game/gameTypes').GameDefinition;
	export default game;
}

declare module '$ladder' {
	export type LadderSlot = { slot: number; kind: 'chance' | 'spin' | 'buy' | 'mystery'; cost: number; role: string };
	export const LADDER: LadderSlot[];
}
