<script lang="ts">
	export let label = '';
	export let description = '';
	export let forId = '';
	export let className = '';
</script>

<div class="bao-setting-item {className}">
	{#if label}
		<label class="text-xs text-base-800 dark:text-base-200" for={forId || undefined}>
			{label}
		</label>
	{/if}

	{#if description}
		<p class="bao-setting-description text-[0.6875rem] text-base-500 dark:text-base-400">
			{description}
		</p>
	{/if}

	<div class={label ? 'bao-nested' : ''}>
		<slot />
	</div>
</div>
