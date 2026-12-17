<script lang="ts">
	import ModelSettingsLabel from './ModelSettingsLabel.svelte';
	import ChevronRight from '$lib/components/icons/ChevronRight.svelte';

	export let label = '';
	export let description = '';
	export let summary = '';
	export let summaryTitle = '';
	export let open = false;
	// Top-level Workspace groups keep the existing editors mounted while collapsed.
	export let group = false;
	export let heading = false;
</script>

<details bind:open class="group/setting min-w-0">
	<summary
		class="cursor-pointer list-none items-center gap-2 rounded-md px-1 py-1.5 focus-visible:outline focus-visible:outline-2 [&::-webkit-details-marker]:hidden {group && !summary
			? 'flex justify-start text-[0.8125rem] font-[450] text-base-900 dark:text-base-100'
			: 'grid grid-cols-[7rem_minmax(0,1fr)_auto] text-xs font-normal sm:grid-cols-[8rem_minmax(0,1fr)_auto]'}"
	>
		<span class="text-base-800 dark:text-base-200 {group ? 'min-w-0 text-[0.8125rem] font-[450]' : ''}"
			><ModelSettingsLabel {label} {description} heading={group || heading} /></span
		>
		{#if !group || summary}
			<slot name="summary">
				<span class="min-w-0 {group ? 'break-words' : 'truncate'} text-base-900 dark:text-base-100" title={summaryTitle || summary}>{summary}</span>
			</slot>
		{/if}
		<ChevronRight
			className="size-3 shrink-0 text-base-400 transition-transform {open ? 'rotate-90' : ''}"
		/>
	</summary>
	{#if open || group}
		<div class="bao-nested pb-2 pt-1 {group ? 'flex flex-col gap-2' : ''}"><slot /></div>
	{/if}
</details>
