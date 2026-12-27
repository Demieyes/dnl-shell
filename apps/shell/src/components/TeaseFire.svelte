<script lang="ts">
	// The slow-spin tease as a fire (game.tease.style 'blaze', tumbling boards): one bonus symbol short of the trigger,
	// the columns still to drop. The columns already down sink into a smoky shadow; each waiting column glows hot
	// orange with bright edges, and real fire (game.tease.fire, a tools/fx/realfire.py strip) climbs up from its
	// bottom, higher the longer the wait, throwing embers up the column. A ring of fire breathes round each bonus
	// symbol already on the board.
	import { onMount } from 'svelte';
	import { Assets, Rectangle as PixiRect, Texture } from 'pixi.js';
	import { AnimatedSprite, Container, Graphics, Rectangle } from 'pixi-svelte';

	import { SYMBOL_SIZE } from '../game/constants';
	import { game, numReels } from '../game/gameConfig';
	import { fileUrl } from '../game/assets';

	type Props = { reels: number[]; height: number; bonus: { x: number; y: number }[]; color?: number; /** shade cell by cell and leave the bonus symbols lit (a reel board, where they lie under this) */ rows?: number };
	const props: Props = $props();
	const color = $derived(props.color ?? 0xff7a1a);

	let time = $state(0);
	onMount(() => {
		let frame = 0;
		const start = performance.now();
		const tick = (now: number) => {
			time = (now - start) / 1000;
			frame = requestAnimationFrame(tick);
		};
		frame = requestAnimationFrame(tick);
		return () => cancelAnimationFrame(frame);
	});
	// the bright edges, the embers, the outer ring and its shine (game.tease.tones; fire colours when unset)
	const [edge, ember, ring, shine] = game.tease?.tones ?? [0xffd27a, 0xffc04a, 0xff4a10, 0xfff0b0];
	const pulse = $derived(0.5 + 0.5 * Math.sin(time * 4.2));
	// the fire climbs over the first 2.2 s of the wait
	const build = $derived(Math.min(1, time / 2.2));

	// a column that leaves the list (game.tease.clears: its symbols have landed) lets its fire sink away in a third of a second
	const seen = new Map<number, number>();
	const burning = $derived.by(() => {
		for (const reel of props.reels) seen.set(reel, time);
		return [...seen].map(([reel, last]) => ({ reel, left: Math.max(0, 1 - Math.max(0, time - last - 0.05) / 0.3) })).filter((each) => each.left > 0);
	});

	// the realistic fire strip, cut into frames
	const strip = game.tease?.fire;
	let frames = $state<Texture[] | null>(null);
	const src = strip ? fileUrl(strip.src) : undefined;
	if (strip && src)
		Assets.load<Texture>(src)
			.then((sheet) => {
				const [fw, fh] = strip.size;
				const cols = strip.cols ?? strip.frames;
				frames = Array.from({ length: strip.frames }, (_, i) => new Texture({ source: sheet.source, frame: new PixiRect((i % cols) * fw, Math.floor(i / cols) * fh, fw, fh) }));
			})
			.catch(() => (frames = null));
	const aspect = strip ? strip.size[0] / strip.size[1] : 0.5;
</script>

<!-- the columns already down sink into a smoky shadow, so the eye goes to the waiting ones -->
{#each Array.from({ length: numReels }, (_, reel) => reel).filter((reel) => !props.reels.includes(reel)) as reel (reel)}
	{#if props.rows}
		{#each Array.from({ length: props.rows }, (_, row) => row).filter((row) => !props.bonus.some((cell) => Math.floor(cell.x / SYMBOL_SIZE) === reel && Math.floor(cell.y / SYMBOL_SIZE) === row)) as row (row)}
			<Rectangle x={reel * SYMBOL_SIZE} y={row * SYMBOL_SIZE} width={SYMBOL_SIZE} height={SYMBOL_SIZE} backgroundColor={0x120604} backgroundAlpha={0.5 * build} />
		{/each}
	{:else}
		<Rectangle x={reel * SYMBOL_SIZE} width={SYMBOL_SIZE} height={props.height} backgroundColor={0x120604} backgroundAlpha={0.42 * build} />
	{/if}
{/each}

<!-- each waiting column: a breathing hot glow with bright edges -->
{#each props.reels as reel (reel)}
	<Rectangle x={reel * SYMBOL_SIZE} width={SYMBOL_SIZE} height={props.height} backgroundColor={color} backgroundAlpha={0.07 + 0.09 * pulse * (0.4 + 0.6 * build)} />
	<Rectangle x={reel * SYMBOL_SIZE} width={SYMBOL_SIZE * 0.05} height={props.height} backgroundColor={edge} backgroundAlpha={0.35 + 0.3 * pulse} />
	<Rectangle x={(reel + 1) * SYMBOL_SIZE - SYMBOL_SIZE * 0.05} width={SYMBOL_SIZE * 0.05} height={props.height} backgroundColor={edge} backgroundAlpha={0.35 + 0.3 * pulse} />
{/each}

<!-- real fire climbing from the bottom of each waiting column: two flames a column, out of step -->
{#if frames}
	{#each burning as { reel, left } (reel)}
		{#each [0, 1] as k (k)}
			{@const h = props.height * (0.35 + 0.45 * build) * (k ? 0.85 : 1) * (0.25 + 0.75 * left)}
			<AnimatedSprite
				textures={frames}
				animationSpeed={((strip?.fps ?? 24) / 60) * (k ? 0.9 : 1)}
				loop
				play
				alpha={0.85 * left}
				anchor={{ x: 0.5, y: 1 }}
				x={(reel + (props.rows ? (k ? 0.58 : 0.46) : k ? 0.68 : 0.32)) * SYMBOL_SIZE}
				y={props.height + SYMBOL_SIZE * 0.05}
				width={props.rows ? SYMBOL_SIZE * (k ? 1 : 1.15) : h * aspect}
				height={h}
			/>
		{/each}
	{/each}
{/if}

<Container>
	<!-- embers thrown up the waiting columns -->
	<Graphics
		draw={(graphics) => {
			const t = time;
			for (const reel of props.reels) {
				for (let i = 0; i < 9; i += 1) {
					const phase = (t * 0.45 + i / 9 + reel * 0.17) % 1;
					const x = (reel + 0.12 + ((i * 0.37 + reel * 0.21) % 0.76)) * SYMBOL_SIZE + Math.sin(t * 3 + i) * SYMBOL_SIZE * 0.06;
					const y = props.height * (1 - phase);
					const r = SYMBOL_SIZE * (0.016 + 0.01 * Math.sin(t * 7 + i * 2)) * (1 - phase * 0.6);
					graphics.circle(x, y, Math.max(1, r));
				}
			}
			graphics.fill({ color: ember, alpha: 0.85 });
		}}
	/>
</Container>

<!-- a ring of fire round each bonus symbol already on the board -->
<Graphics
	draw={(graphics) => {
		const r = SYMBOL_SIZE * 0.5;
		for (const cell of props.bonus) {
			graphics.circle(cell.x, cell.y, r * (1.05 + 0.04 * pulse));
			graphics.stroke({ width: SYMBOL_SIZE * 0.1, color: ring, alpha: 0.3 + 0.3 * pulse });
			graphics.circle(cell.x, cell.y, r);
			graphics.stroke({ width: SYMBOL_SIZE * 0.05, color, alpha: 0.55 + 0.35 * pulse });
			graphics.circle(cell.x, cell.y, r);
			graphics.stroke({ width: SYMBOL_SIZE * 0.016, color: shine, alpha: 0.7 + 0.3 * pulse });
		}
	}}
/>
