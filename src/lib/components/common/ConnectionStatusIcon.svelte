<script lang="ts">
	import { getContext } from 'svelte';
	import { socketLost, ollamaConnectionStatus } from '$lib/stores';
	import { describeOllamaOutage, isOllamaUnavailable } from '$lib/utils/connection-status';
	import ArrowPath from '$lib/components/icons/ArrowPath.svelte';
	import Tooltip from './Tooltip.svelte';

	const i18n: any = getContext('i18n');
	$: message = $socketLost
		? $i18n.t('Connection lost. Reconnecting...')
		: isOllamaUnavailable($ollamaConnectionStatus)
			? describeOllamaOutage($ollamaConnectionStatus, (key) => $i18n.t(key))
			: '';
</script>

{#if message}
	<Tooltip content={message}>
		<span role="img" aria-label={message} class="flex size-6 shrink-0 items-center justify-center rounded-lg text-base-500 dark:text-base-400">
			<ArrowPath className="size-4 motion-safe:animate-spin" strokeWidth="1.5" />
		</span>
	</Tooltip>
{/if}
