<script lang="ts">
	import SettingSection from '$lib/components/common/SettingSection.svelte';

	export let title = '';
	export let first = false;
	export let className = '';
</script>

<SettingSection {title} {first} {className}>
	<svelte:fragment slot="badge"><slot name="badge" /></svelte:fragment>
	<slot />
</SettingSection>
