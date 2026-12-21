<script lang="ts">
	import { getContext } from 'svelte';
	import SettingSection from './SettingSection.svelte';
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
		<div class="bao-setting-item-list">
			<slot />
		</div>
	</ModelSettingsSection>
{:else}
	<!-- Shared structural presentation. -->
	<SettingSection {title} first {headingClass}><slot /></SettingSection>
{/if}
