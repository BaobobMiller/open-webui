<script lang="ts">
	import { createEventDispatcher } from 'svelte';
	import Switch from '$lib/components/common/Switch.svelte';
	import Tooltip from '$lib/components/common/Tooltip.svelte';

	export let label = '';
	export let ariaLabel = '';
	export let description = '';
	export let checked = false;
	export let disabled = false;
	const dispatch = createEventDispatcher<{ change: boolean }>();
	const change = (value: boolean) => {
		if (disabled) return;
		checked = value;
		dispatch('change', checked);
	};
</script>

<div
	class="bao-setting-row"
>
	<Tooltip content={description} placement="top-start">
		<button
			type="button"
			class="bao-setting-label text-start font-normal disabled:opacity-50 {description
				? 'cursor-help underline decoration-dotted decoration-base-400/70 underline-offset-4 dark:decoration-base-500'
				: 'disabled:cursor-default'}"
			{disabled}
			aria-label={ariaLabel || undefined}
			on:click={() => change(!checked)}>{label}</button
		>
	</Tooltip>
	<Switch
		state={checked}
		{disabled}
		ariaLabel={ariaLabel || label}
		on:change={(e) => change(e.detail)}
	/>
</div>
