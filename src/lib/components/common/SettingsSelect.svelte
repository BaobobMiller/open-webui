<script lang="ts">
	import ChevronDown from '$lib/components/icons/ChevronDown.svelte';

	export let value: string | number | boolean = '';
	export let id = '';
	export let name = '';
	export let ariaLabel = '';
	export let placeholder = '';
	export let required = false;
	export let disabled = false;
	export let className = 'w-fit max-w-full';
	export let selectClassName = '';
</script>

<div class="relative inline-flex {className}">
	<select
		{...$$restProps}
		bind:value
		id={id || undefined}
		name={name || undefined}
		aria-label={ariaLabel || undefined}
		title={placeholder || undefined}
		{required}
		{disabled}
		class="bao-setting-select max-w-full appearance-none truncate !bg-base-50/40 text-start ![background-image:none] [appearance:none] [field-sizing:content] [-webkit-appearance:none] disabled:opacity-50 dark:!bg-base-0/[0.03] {selectClassName}"
		on:change
		on:keydown
		on:blur
		on:pointerdown
	>
		<slot />
	</select>
	<ChevronDown
		className="pointer-events-none absolute end-2 top-1/2 size-3.5 -translate-y-1/2 text-base-400 dark:text-base-500"
		strokeWidth="2"
	/>
</div>
