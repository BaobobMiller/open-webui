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
		<span class="bao-setting-disclosure-label">
			<ModelSettingsLabel {label} {description} {heading} />
			<ChevronRight className="bao-setting-disclosure-arrow group-open/setting:rotate-90" />
		</span>
		{#if !heading || summary}
			<span class="bao-setting-disclosure-summary">
				<slot name="summary">
					<span class="bao-settings-text" title={summary}>{summary}</span>
				</slot>
			</span>
		{/if}
	</summary>
	{#if open}
		<div class="bao-nested pb-2 pt-1"><slot /></div>
	{/if}
</details>
