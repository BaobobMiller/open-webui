<script lang="ts">
	export let title = '';
	export let first = false;
	export let className = '';
	export let headingClass = '';
</script>

<section class="bao-setting-section {first ? '' : 'bao-setting-section-spaced'} {className}">
	{#if title}
		<h3 class="bao-setting-section-heading {headingClass}">
			{title}
			<slot name="badge" />
		</h3>
	{/if}
	<div class="bao-setting-item-list {title ? 'bao-nested' : ''}">
		<slot />
	</div>
</section>
