<script lang="ts">
	import { type Snippet } from 'svelte';
	import { Authenticate } from 'components-shared';
	import { stateMeta, stateUrlDerived } from 'state-shared';

	import { setContext } from '../game/context';
	import { modes } from '../game/gameConfig';
	import Shell from '../shell/Shell.svelte';

	type Props = { children: Snippet };
	const props: Props = $props();

	setContext();

	// The SDK's bet and autoplay checks read each mode's cost from here.
	stateMeta.betModeMeta = Object.fromEntries(
		modes.map((mode) => [
			mode.key.toUpperCase(),
			{
				mode: mode.key.toUpperCase(),
				costMultiplier: mode.cost,
				maxWin: mode.maxWin,
				type: mode.cost === 1 ? 'default' : 'activate',
				parent: '',
				children: '',
				assets: { icon: '', volatility: '', button: '', dialogImage: '', dialogVolatility: '' },
				text: {
					title: mode.feature?.name ?? 'Main game',
					dialog: '',
					button: '',
					tickerIdle: '',
					tickerSpin: '',
				},
			},
		]),
	);

	// Dev server only: ?rgs_url=local plays from games/<id>/dev-books instead of Stake Engine.
	let rgsReady = $state(!import.meta.env.DEV);
	if (import.meta.env.DEV) {
		(async () => {
			if (!stateUrlDerived.rgsUrl()) {
				const url = new URL(location.href);
				url.searchParams.set('rgs_url', 'local');
				url.searchParams.set('sessionID', 'dev');
				location.replace(url);
				return;
			}
			if (stateUrlDerived.rgsUrl() === 'local') {
				const { installLocalRgs } = await import('../dev/localRgs');
				installLocalRgs();
			}
			rgsReady = true;
		})();
	}
</script>

{#if rgsReady}
	<Authenticate>
		<Shell />
	</Authenticate>
{/if}

{@render props.children()}
