<script lang="ts">
	import { getContext } from 'svelte';
	import ModelSettingsSection from '$lib/components/workspace/Models/ModelSettingsSection.svelte';

	const i18n: any = getContext('i18n');

	export let title = '';
	export let headingClass = '';
	// Embedded in the admin defaults, each section collapses like a model editor row.
	export let collapsible = false;
	export let configured = 0;
</script>

{#if collapsible}
	<ModelSettingsSection
		label={title}
		summary={configured ? `${configured} ${$i18n.t('settings configured')}` : ''}
	>
		<div class="flex flex-col gap-2">
			<slot />
		</div>
	</ModelSettingsSection>
{:else}
	<!-- Shared structural presentation. -->
	<section class="min-w-0">
		<h3 class="{headingClass} underline underline-offset-4">{title}</h3>
		<div class="flex flex-col gap-2 {title ? 'bao-nested' : ''}"><slot /></div>
	</section>
{/if}
