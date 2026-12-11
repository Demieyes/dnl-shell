<script lang="ts">
	// Volatility rating: five pips, filled to the feature's rating.
	type Props = { value: number };
	const props: Props = $props();
</script>

<span class="rating" role="img" aria-label="Volatility {props.value} of 5">
	{#each [1, 2, 3, 4, 5] as pip}
		<i class:on={pip <= props.value}></i>
	{/each}
</span>

<style>
	.rating {
		display: inline-flex;
		gap: calc(5 * var(--u));
	}

	i {
		width: calc(13 * var(--u));
		height: calc(13 * var(--u));
		transform: rotate(45deg);
		border: calc(1.5 * var(--u)) solid var(--secondary);
	}

	i.on {
		background: var(--secondary);
	}
</style>
