<script lang="ts">
	import { getContext, onMount } from 'svelte';
	import { getAccessToken, hasSession } from '$lib/stores/session';
	import { getOllamaConnectionStatus, type OllamaConnectionStatus } from '$lib/apis/ollama';
	import { socketLost } from '$lib/stores';
	import ExclamationTriangle from '$lib/components/icons/ExclamationTriangle.svelte';

	const i18n: any = getContext('i18n');
	export let webuiDisconnected = false;
	let status: OllamaConnectionStatus | null = null;

	onMount(() => {
		let stopped = false;
		let timer: ReturnType<typeof setTimeout> | undefined;
		let pending: AbortController | null = null;
		const clear = () => { if (timer !== undefined) clearTimeout(timer); timer = undefined; };
		const check = async () => {
			clear();
			if (stopped || document.visibilityState !== 'visible' || pending || !hasSession()) return;
			if (!$socketLost) {
				const controller = new AbortController();
				pending = controller;
				const timeout = setTimeout(() => controller.abort(), 5000);
				try {
					const next = await getOllamaConnectionStatus(getAccessToken(), controller.signal);
					if (!stopped && !controller.signal.aborted) status = next;
				} catch {
					// An unavailable WebUI/API is not proof that its Ollama backend is down.
				} finally {
					clearTimeout(timeout);
					pending = null;
				}
			}
			if (!stopped && document.visibilityState === 'visible') {
				const unavailable = $socketLost || (status?.enabled && status.reachable < status.total);
				timer = setTimeout(check, unavailable ? 5000 : 30000);
			}
		};
		const visibility = () => {
			clear();
			if (document.visibilityState === 'visible') void check();
			else pending?.abort();
		};
		document.addEventListener('visibilitychange', visibility);
		const unsubscribe = socketLost.subscribe((lost) => { if (!lost) void check(); });
		return () => {
			stopped = true;
			clear();
			pending?.abort();
			unsubscribe();
			document.removeEventListener('visibilitychange', visibility);
		};
	});

	$: ollamaUnavailable = !!status?.enabled && status.reachable < status.total;
</script>

{#if webuiDisconnected || (!$socketLost && ollamaUnavailable)}
	<div role="status" aria-live="polite" class="pointer-events-none fixed inset-x-0 top-1 z-[9998] flex justify-center px-2">
		<div class="flex max-w-[min(90vw,32rem)] items-center gap-2 rounded-md border border-amber-500/50 bg-base-0 px-3 py-1.5 text-xs text-base-900 shadow-sm dark:bg-base-900 dark:text-base-100">
			<ExclamationTriangle className="size-4 shrink-0 text-amber-500" strokeWidth="2" />
			{#if webuiDisconnected}
				<span>{$i18n.t('WebUI connection lost. Reconnecting...')}</span>
			{:else if status?.reachable === 0}
				<span>{$i18n.t('Ollama disconnected. Checking for reconnection...')}</span>
			{:else if status}
				<span>{$i18n.t('Ollama connections unavailable')}: {status.total - status.reachable}/{status.total}</span>
			{/if}
			{#if !webuiDisconnected && status?.failed_ports?.length}
				<span class="tabular-nums">· {$i18n.t(status.failed_ports.length === 1 ? 'Port' : 'Ports')}: {status.failed_ports.join(', ')}</span>
			{/if}
		</div>
	</div>
{/if}
