<script lang="ts">
	export let title = '';
	export let first = false;
	export let className = '';
</script>

<section class="w-full {first ? '' : 'mt-8'} {className}">
	{#if title}
		<h3 class="mb-3 text-[0.8125rem] font-[450] text-base-900 underline underline-offset-4 dark:text-base-100">
			{title}
			<slot name="badge" />
		</h3>
	{/if}

	<div class="flex flex-col gap-2 {title ? 'bao-nested' : ''}">
		<slot />
	</div>
</section>
