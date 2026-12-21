<script lang="ts">
	import ModelSettingsLabel from './ModelSettingsLabel.svelte';
	import ChevronRight from '$lib/components/icons/ChevronRight.svelte';

	export let label = '';
	export let description = '';
	export let summary = '';
	export let open = false;
	export let heading = false;
</script>

<details bind:open class="group/setting min-w-0">
	<summary
		class="bao-setting-disclosure cursor-pointer list-none {heading && !summary ? 'bao-setting-disclosure-heading' : 'bao-setting-disclosure-grid'} [&::-webkit-details-marker]:hidden"
	>
		<span class="text-base-800 dark:text-base-200"
			><ModelSettingsLabel {label} {description} {heading} /></span
		>
		{#if !heading || summary}
			<slot name="summary">
				<span class="min-w-0 break-words text-base-900 dark:text-base-100" title={summary}>{summary}</span>
			</slot>
		{/if}
		<ChevronRight
			className="bao-setting-disclosure-arrow group-open/setting:rotate-90"
		/>
	</summary>
	{#if open}
		<div class="bao-nested pb-2 pt-1"><slot /></div>
	{/if}
</details>
