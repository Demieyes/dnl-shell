<!--
	A frame atlas or cut-out sheet playing in a pixi-svelte tree (runtime/sheet). Keep it mounted and
	change `clip`: by default the new clip starts on the current one's next rest frame (a looping idle
	hands off when it passes its rest pose, a one-shot when it ends), so nothing pops. Callbacks are
	synchronous and guarded; nothing here is awaited.
	Place it with x, y; size it with scale (sheet pixels) or unitScale (skeleton units); anchor is 0..1 of
	the frame (default: the skeleton's origin).
-->
<script lang="ts" module>
	import type { LoadedSheet } from '../sheet/load';
	import type { SheetEvent } from '../sheet/format';

	export type Props = {
		sheet: LoadedSheet;
		clip: string;
		loop?: boolean;
		speed?: number;
		/** Change clips on the next rest frame (default) or at once. */
		handOff?: boolean;
		x?: number;
		y?: number;
		scale?: number | { x: number; y: number };
		/** Size in skeleton units instead of sheet pixels. */
		unitScale?: boolean;
		anchor?: { x: number; y: number };
		alpha?: number;
		visible?: boolean;
		zIndex?: number;
		/** Use your own clock (call getSprite().update) instead of Pixi's shared ticker. */
		autoUpdate?: boolean;
		onevent?: (event: SheetEvent, clip: string) => void;
		onstart?: (clip: string) => void;
		oncomplete?: (clip: string) => void;
	};
</script>

<script lang="ts">
	import { onDestroy } from 'svelte';
	import { Container } from 'pixi.js';
	import { SheetSprite } from '../sheet/SheetSprite';
	import type { PlaybackListener } from '../sheet/playback';
	import { getParentContext } from './context';

	const props: Props = $props();
	// The sheet is read once: give the component a new {#key} to swap sheets.
	const sprite = new SheetSprite(props.sheet, { autoUpdate: props.autoUpdate ?? true });
	const holder = new Container({ label: 'llm2d-sprite' });
	holder.addChild(sprite);

	const parent = getParentContext();
	if (parent) parent.addToParent(holder);

	const guard =
		<A extends unknown[]>(fn: ((...a: A) => void) | undefined) =>
		(...a: A) => {
			try {
				fn?.(...a);
			} catch (e) {
				console.error(e);
			}
		};
	const listener: PlaybackListener = {
		event: (e, clip) => guard(props.onevent)(e, clip),
		start: (clip) => guard(props.onstart)(clip),
		complete: (clip) => guard(props.oncomplete)(clip),
	};
	sprite.playback.addListener(listener);

	let wanted = '';
	$effect(() => {
		const clip = props.clip;
		const opts = { loop: props.loop ?? false, speed: props.speed ?? 1 };
		if (clip !== wanted) {
			if (!props.sheet.clips[clip]) {
				console.error(`llm2d: no clip "${clip}"; have: ${Object.keys(props.sheet.clips).join(', ')}`);
				return;
			}
			wanted = clip;
			if (sprite.playback.clip && (props.handOff ?? true)) sprite.handOff(clip, opts);
			else sprite.play(clip, opts);
		} else if (sprite.playback.clip === clip && !sprite.playback.next) sprite.playback.set(opts);
	});

	$effect(() => {
		const s = props.sheet;
		const k = props.unitScale ? s.scale : 1;
		const sc = props.scale ?? 1;
		const sx = (typeof sc === 'number' ? sc : sc.x) / k;
		const sy = (typeof sc === 'number' ? sc : sc.y) / k;
		sprite.scale.set(sx, sy);
		// Anchor within the frame (sheet pixels from its top-left), relative to the skeleton's origin.
		if (props.anchor) sprite.position.set((s.anchor.x - s.size.w * props.anchor.x) * sx, (s.anchor.y - s.size.h * props.anchor.y) * sy);
		else sprite.position.set(0, 0);
		holder.position.set(props.x ?? 0, props.y ?? 0);
		holder.alpha = props.alpha ?? 1;
		holder.visible = props.visible ?? true;
		holder.zIndex = props.zIndex ?? 0;
	});

	onDestroy(() => {
		sprite.playback.removeListener(listener);
		// As L2DProvider: the sprite leaves the ticker whether or not a parent's cleanup comes after.
		sprite.destroy({ children: true });
		holder.destroy({ children: true });
	});

	export function getSprite(): SheetSprite {
		return sprite;
	}
</script>
