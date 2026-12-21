<script lang="ts">
	export let label = '';
	export let description = '';
	export let forId = '';
	export let className = '';
</script>

<div class="bao-setting-item {className}">
	{#if label}
		<label class="bao-setting-label" for={forId || undefined}>
			{label}
		</label>
	{/if}

	{#if description}
		<p class="bao-setting-description bao-setting-help">
			{description}
		</p>
	{/if}

	<div class={label ? 'bao-nested' : ''}>
		<slot />
	</div>
</div>
