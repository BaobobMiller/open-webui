<script lang="ts">
	import Tooltip from '$lib/components/common/Tooltip.svelte';

	export let label = '';
	export let description = '';
	export let heading = false;
</script>

{#if description}
	<Tooltip
		as="span"
		className="inline-flex w-fit max-w-full"
		content={description}
		allowHTML={false}
	>
		<span
			class="cursor-help {heading ? 'underline underline-offset-4' : ''}"
			>{label}</span
		>
	</Tooltip>
{:else}
	<span class={heading ? 'underline underline-offset-4' : ''}>{label}</span>
{/if}
