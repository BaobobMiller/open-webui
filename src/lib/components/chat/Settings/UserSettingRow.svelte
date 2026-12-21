<script lang="ts">
	import SettingRow from '$lib/components/common/SettingRow.svelte';

	export let label = '';
	export let description = '';
	export let className = '';
	export let labelClassName = '';
</script>

<SettingRow {label} {description} {className} {labelClassName} idPrefix="user-setting" let:labelId>
	<svelte:fragment slot="label"><slot name="label">{label}</slot></svelte:fragment>
	<slot {labelId} />
</SettingRow>
