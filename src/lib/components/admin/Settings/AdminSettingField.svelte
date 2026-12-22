<script lang="ts">
	import SettingField from '$lib/components/common/SettingField.svelte';

	export let label = '';
	export let description = '';
	export let forId = '';
	export let className = '';
</script>

<SettingField {label} {description} {forId} {className}>
	<slot />
</SettingField>
