<script lang="ts">
	import { v4 as uuidv4 } from 'uuid';

	export let label = '';
	export let description = '';
	export let className = '';
	export let labelClassName = '';
	export let idPrefix = 'setting';
	export let wrap = false;

	const labelId = `${idPrefix}-${uuidv4()}`;
</script>

<div class="bao-setting-item">
	<div class="bao-setting-item-row bao-setting-row group/setting-row {wrap ? 'bao-setting-row-wrap' : ''} {className}">
		<label id={labelId} for={`${labelId}-control`} class="bao-setting-label {labelClassName}">
			<slot name="label">{label}</slot>
		</label>
		<div class="min-w-0 {wrap ? 'max-w-full shrink-0' : ''}">
			<slot {labelId} />
		</div>
	</div>
	{#if description}
		<p class="bao-setting-description bao-setting-help">{description}</p>
	{/if}
</div>
